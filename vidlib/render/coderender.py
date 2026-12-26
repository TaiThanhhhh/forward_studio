"""Render shot code bằng engine three.js (engines/three/) trong Edge/Chromium headless qua Playwright — không cần Node.

Sửa lỗ hổng "render chậm" của cartoon-short-kit (CPU WebGL swiftshader 3–10 s/frame, một tiến trình):
- N worker song song (mặc định 2 — đo trên máy thật: nhiều hơn chỉ tranh GPU), mỗi worker mở trình duyệt MỘT lần cho
  mọi shot của lượt render;
- RESUME: frame đã có (cùng hash job) được bỏ qua — chạy lại sau khi bị ngắt không mất gì;
- GPU: "high" ép card rời (RTX…), "auto" dùng GPU mặc định (ANGLE/D3D11), "off" ép swiftshader; ghi renderer GL;
- chỉ render shot có mode "code" (không render cả video).
Engine lấy file qua một HTTP server cục bộ phục vụ thư mục repo.
"""
import argparse
import contextlib
import functools
import hashlib
import http.server
import json
import os
import subprocess
import sys
import tempfile
import threading
import time

from ..common import ROOT, StudioError, channel, load_json, save_json

GPU_ARGS = {"on": ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--enable-gpu-rasterization"],
            "high": ["--use-angle=d3d11", "--ignore-gpu-blocklist", "--force_high_performance_gpu"],
            "off": ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]}


class _Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript",
                      ".mjs": "text/javascript", ".json": "application/json", ".ttf": "font/ttf", ".otf": "font/otf",
                      ".wasm": "application/wasm", ".riv": "application/octet-stream", ".lottie": "application/zip"}

    def log_message(self, *a):  # im lặng
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


class _Server(http.server.ThreadingHTTPServer):
    request_queue_size = 256  # mặc định 5: nhiều trình duyệt mở cùng lúc làm tràn backlog → trang treo không lỗi
    daemon_threads = True


@contextlib.contextmanager
def serve(root=ROOT):
    srv = _Server(("127.0.0.1", 0), functools.partial(_Handler, directory=root))
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    try:
        yield srv.server_address[1]
    finally:
        srv.shutdown()
        srv.server_close()


def url_for(port, job_path):
    rel = os.path.relpath(os.path.abspath(job_path), ROOT).replace(os.sep, "/")
    page = "engines/three/index.html"   # job["page"]: engine khác dùng chung harness (engines/html/index.html)
    with contextlib.suppress(OSError, ValueError), open(job_path, encoding="utf-8") as fh:
        page = json.load(fh).get("page") or page
    return f"http://127.0.0.1:{port}/{page}?job=/{rel}"


def cfg():
    c = channel().get("code_render", {})
    # đo (docs/PERF.md): 2 worker nhanh nhất trên GPU; nhiều hơn chỉ tranh GPU (> 8 Edge còn làm trang tải quá hạn)
    w = int(c.get("workers") or 0) or 2
    return {"channel": c.get("browser_channel", "msedge"), "workers": w, "gpu": c.get("gpu", "auto"),
            "resume": c.get("resume", True), "quality": float(c.get("jpeg_quality", 0.95))}


def _launch(p, channel_name, gpu):
    args = GPU_ARGS["off" if gpu == "off" else ("high" if gpu == "high" else "on")]
    try:
        return p.chromium.launch(channel=channel_name or None, headless=True, args=args)
    except Exception:  # noqa: BLE001 — không có Edge: dùng Chromium của Playwright nếu đã cài
        return p.chromium.launch(headless=True, args=args)


def _load(b, url, gpu):
    """Mở một trang engine trong trình duyệt `b`, chờ dựng xong cảnh → (trang, renderer GL)."""
    pg = b.new_page(viewport={"width": 540, "height": 960})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.text.startswith("ERR") else None)
    pg.goto(url, timeout=180000)
    try:
        pg.wait_for_function("window.ready || window.err", timeout=90000)
    except Exception as ex:  # noqa: BLE001
        st = pg.evaluate("window.stage || '(chưa chạy module)'")
        pg.close()
        raise StudioError(f"Engine không sẵn sàng sau 90s (kẹt ở bước '{st}'): {' | '.join(errs[:3])}") from ex
    err = pg.evaluate("window.err || null")
    if err:
        pg.close()
        raise StudioError(f"Engine lỗi: {err} {' | '.join(errs[:3])}")
    return pg, pg.evaluate("window.glInfo || ''")


def _open(p, url, channel_name, gpu):
    b = _launch(p, channel_name, gpu)
    try:
        pg, gl = _load(b, url, gpu)
    except StudioError:
        b.close()
        raise
    return b, pg, gl


class Browser:
    """MỘT trình duyệt dùng chung cho nhiều job đọc/soi cảnh (mở khi cần lần đầu). Mở trình duyệt mới cho từng shot tốn
    vài giây mỗi lần, trang mới trong trình duyệt đang mở chỉ ~0,4 giây."""

    def __init__(self):
        self._stack, self._b = contextlib.ExitStack(), None

    def __enter__(self):
        return self

    def __exit__(self, *ex):
        return self._stack.__exit__(*ex)

    @contextlib.contextmanager
    def page(self, job_path):
        c = cfg()
        if self._b is None:
            from playwright.sync_api import sync_playwright  # noqa: PLC0415
            self._port = self._stack.enter_context(serve())
            self._b = _launch(self._stack.enter_context(sync_playwright()), c["channel"], c["gpu"])
            self._stack.callback(self._b.close)
        pg, _gl = _load(self._b, url_for(self._port, job_path), c["gpu"])
        try:
            yield pg
        finally:
            pg.close()


@contextlib.contextmanager
def _page(job_path, browser=None):
    if browser is not None:
        with browser.page(job_path) as pg:
            yield pg
    else:
        with Browser() as b, b.page(job_path) as pg:
            yield pg


def parse_frames(spec):
    out = []
    for part in str(spec).split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = (int(x) for x in part.split("-"))
            out += list(range(a, b + 1))
        else:
            out.append(int(part))
    return out


BLACK_BYTES = 60_000   # khung 1080×1920 đen tuyền nén còn ~13 KB; khung có hình luôn trên mức này nhiều lần
BLACK_RETRY = 6


def all_black(jpg):
    """Khung đen tuyền (GPU chưa kịp vẽ lúc trang vừa mở) → True. Chỉ giải nén khi tệp nhỏ bất thường."""
    if len(jpg) > BLACK_BYTES:
        return False
    import io  # noqa: PLC0415

    from PIL import Image  # noqa: PLC0415
    return Image.open(io.BytesIO(jpg)).convert("L").getextrema()[1] <= 4


def _draw(b, task, quality, gpu):
    """Vẽ một phần việc {url, out, frames} → out/fNNNN.jpg. In 'F n' sau mỗi frame, 'DONE n giây' khi xong."""
    import base64  # noqa: PLC0415
    t0, n, out_dir = time.time(), 0, task["out"]
    pg, gl = _load(b, task["url"], gpu)
    print(f"GL {gl}", flush=True)
    reopened = False
    for f in task["frames"]:
        dst = os.path.join(out_dir, f"f{f:04d}.jpg")
        for k in range(BLACK_RETRY):
            d = pg.evaluate("([f, q]) => { window.renderFrame(f); "
                            "return (window.outCanvas || document.getElementById('c')).toDataURL('image/jpeg', q); }",
                            [f, quality])
            jpg = base64.b64decode(d.split(",", 1)[1])
            if not (dark := all_black(jpg)) or k == BLACK_RETRY - 1:   # mở lại trang rồi mà vẫn đen = cảnh đen thật
                reopened = reopened and dark
                break
            if k == BLACK_RETRY // 2 and not reopened:          # trang mất ngữ cảnh đồ hoạ: phải mở trang mới
                pg.close()
                pg, gl = _load(b, task["url"], gpu)
                reopened = True
            pg.wait_for_timeout(150)
        with open(dst + ".tmp", "wb") as fh:
            fh.write(jpg)
        os.replace(dst + ".tmp", dst)
        n += 1
        print(f"F {f}", flush=True)
    rs = pg.evaluate("window.renderStats || null")                 # E3/E7: thống kê nhoè chuyển động của phần việc này
    if rs:
        print("STATS " + json.dumps(rs), flush=True)
    pg.close()
    print(f"DONE {n} {time.time() - t0:.3f}", flush=True)


def worker(quality, channel_name, gpu):
    """Tiến trình con: giữ MỘT trình duyệt, nhận từng phần việc (JSON một dòng) từ stdin cho tới khi stdin đóng."""
    from playwright.sync_api import sync_playwright  # noqa: PLC0415
    with sync_playwright() as p:
        b = _launch(p, channel_name, gpu)
        for line in sys.stdin:
            if line.strip():
                _draw(b, json.loads(line), quality, gpu)
        b.close()


def merge_render_stats(parts):
    """Gộp thống kê của các worker (nhoè chuyển động) — chỉ những khoá thật sự có."""
    out = {}
    for rs in parts:
        for k, v in (rs or {}).items():
            if k in ("motion_blur_frames", "motion_blur_sec"):
                out[k] = round(out.get(k, 0) + float(v or 0), 3) if k.endswith("_sec") else int(out.get(k, 0) + int(v or 0))
            elif k == "motion_blur_degraded":
                out[k] = bool(out.get(k)) or bool(v)
            elif k == "motion_blur_subframes":
                out[k] = min(int(v), out.get(k, int(v)))
    return out


def job_hash(job):
    return hashlib.sha1(json.dumps(job, sort_keys=True).encode()).hexdigest()[:12]


def edge_frames(old, new):
    """Hai job html chỉ khác nhau ở ô HÀNG XÓM của cú máy liền (`spine.prev/next`) → tập khung nhìn thấy ô đó (chặng bay
    đầu/cuối, engines/html/core.js spineCam), phần giữa shot giữ nguyên. Khác chỗ nào khác → None (vẽ lại hết)."""
    a, b = old.get("spine"), new.get("spine")
    if new.get("engine") != "html" or not a or not b or old.get("qa_frames") != new.get("qa_frames"):
        return None
    if {**old, "spine": 0} != {**new, "spine": 0}:
        return None
    if any(a.get(k) != b.get(k) for k in set(a) | set(b) if k not in ("prev", "next")):
        return None
    n, span, out = int(new["frames"]), max(4, int(b.get("L") or 9)) + 4, set()      # +4: nhịp giữ khung (hold) của look
    for side, fr in (("prev", range(min(n, span))), ("next", range(max(0, n - span), n))):
        if bool(a.get(side)) != bool(b.get(side)):
            return None
        if a.get(side) != b.get(side):
            out |= set(fr)
    return out


def _pending(job_path, out_dir, frames, resume):
    """(các frame của job, frame còn thiếu trong out_dir) — job đổi thì bỏ frame cũ trước."""
    with open(job_path, encoding="utf-8") as fh:
        job = json.load(fh)
    frames = frames if frames is not None else list(range(int(job["frames"])))
    h = job_hash(job)
    os.makedirs(out_dir, exist_ok=True)
    stamp = os.path.join(out_dir, "_job.hash")
    if not os.path.exists(stamp) or open(stamp).read().strip() != h:  # job đổi → bỏ frame cũ
        only = edge_frames(load_json(os.path.join(out_dir, "_job.json"), {}), job) if os.path.exists(stamp) else None
        for fn in os.listdir(out_dir):
            if fn.endswith(".jpg") and (only is None or int(fn[1:5]) in only):
                os.remove(os.path.join(out_dir, fn))
        with open(stamp, "w") as fh:
            fh.write(h)
        save_json(os.path.join(out_dir, "_job.json"), job)            # U3: `dirty` nói được params nào đã đổi
    if (job.get("params") or {}).get("closeups"):
        from .closeups import fill  # noqa: PLC0415
        fill(job, out_dir, frames)
    return frames, [f for f in frames if not (resume and os.path.exists(os.path.join(out_dir, f"f{f:04d}.jpg")))]


def render(job_path, out_dir, frames=None, workers=None, log=print, gpu=None):
    """Render các frame của một job (mặc định tất cả) → {frames, rendered, sec, sec_per_frame, workers, gl}."""
    return render_many([(job_path, out_dir, frames)], workers, log, gpu)[0]


def render_many(jobs, workers=None, log=print, gpu=None):
    """Render nhiều job [(job.json, thư mục frame, frames | None)] bằng một nhóm worker dùng chung: mỗi worker mở trình
    duyệt MỘT lần rồi nhận lần lượt từng job. Ít job hơn worker → chia khung của job. Trả thống kê theo thứ tự jobs."""
    c = cfg()
    want = workers or c["workers"]
    from . import bridge  # noqa: PLC0415
    stats, tasks, blend = [], [], []
    for i, (job_path, out_dir, frames) in enumerate(jobs):
        frames, todo = _pending(job_path, out_dir, frames, c["resume"])
        stats.append({"frames": len(frames), "rendered": len(todo), "sec": 0.0, "sec_per_frame": None, "workers": 0,
                      "gl": "(resume)", "_left": 0, "_blur": []})
        if todo and bridge.wanted(load_json(job_path)):                   # D-055: phim dựng bằng Blender
            blend.append((i, (job_path, out_dir, todo)))
        elif todo:
            tasks.append((i, job_path, out_dir, todo))
    if blend:
        sec, n = bridge.render([b for _i, b in blend], log), sum(len(b[2]) for _i, b in blend)
        for i, b in blend:
            stats[i].update(sec=round(sec * len(b[2]) / n, 2), gl="Blender Cycles", workers=1)
    if len(tasks) < want:
        k = -(-want // max(1, len(tasks)))
        tasks = [(i, j, o, t[a * len(t) // k:(a + 1) * len(t) // k]) for i, j, o, t in tasks for a in range(k)]
        tasks = [t for t in tasks if t[3]]
    nw = max(1, min(want, len(tasks), 16))
    for i, *_ in tasks:
        stats[i]["_left"] += 1
    queue, lock, errs, procs, last = list(tasks), threading.Lock(), [], [], [time.time()]
    stall = float((channel().get("timeouts") or {}).get("render_stall", 240))
    done = [0]

    def feed(pr, port):
        """Đưa việc cho một worker, đọc kết quả tới khi hết hàng đợi."""
        try:
            while not errs:
                with lock:
                    if not queue:
                        break
                    i, job_path, out_dir, todo = queue.pop(0)
                st = stats[i]
                pr.stdin.write(json.dumps({"url": url_for(port, job_path), "out": out_dir, "frames": todo}) + "\n")
                pr.stdin.flush()
                for line in pr.stdout:
                    last[0] = time.time()
                    if line.startswith("GL "):
                        st["gl"] = line[3:].strip()
                    elif line.startswith("STATS "):
                        with contextlib.suppress(ValueError):
                            st["_blur"].append(json.loads(line[6:]))
                    elif line.startswith("F "):
                        done[0] += 1
                    elif line.startswith("DONE "):
                        break
                else:
                    raise OSError("worker dừng giữa chừng")
                with lock:
                    st["sec"] = round(st["sec"] + float(line.split()[2]), 2)
                    st["workers"] += 1
                    st["_left"] -= 1
                    if not st["_left"]:
                        log(f"    {os.path.basename(os.path.dirname(os.path.abspath(job_path)))}: {st['rendered']} khung · "
                            f"{st['sec']:.1f}s · còn {sum(1 for s in stats if s['_left'])} shot")
            pr.stdin.close()
            rc = pr.wait()
        except OSError as ex:
            rc = pr.wait() or str(ex)
        if rc:
            pr.errf.seek(0)
            errs.append(pr.errf.read()[-800:] or f"worker thoát {rc}")

    if tasks:
        with contextlib.ExitStack() as stack:
            port = stack.enter_context(serve())
            for _ in range(nw):
                errf = stack.enter_context(tempfile.TemporaryFile("w+", encoding="utf-8", errors="replace"))
                pr = subprocess.Popen([sys.executable, "-m", "vidlib.render.coderender", "worker", "--quality",
                                       str(c["quality"]), "--channel", c["channel"], "--gpu", gpu or c["gpu"]],
                                      cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errf, text=True,
                                      encoding="utf-8", errors="replace")
                pr.errf = errf
                procs.append(pr)
            ths = [threading.Thread(target=feed, args=(pr, port), daemon=True) for pr in procs]
            for th in ths:
                th.start()
            while any(th.is_alive() for th in ths):        # canh treo (AUD-204/808): không frame mới quá lâu → dừng
                time.sleep(0.1)
                if time.time() - last[0] > stall:
                    for pr in procs:
                        with contextlib.suppress(OSError):
                            pr.kill()
                    for th in ths:
                        th.join(timeout=5)
                    raise StudioError(f"Render code-shot đứng {stall:.0f}s không ra frame mới (Edge/GPU treo?) — đã dừng "
                                      f"worker. Chạy lại để RESUME (đã xong {done[0]} frame).")
    if errs:
        raise StudioError("Render code-shot lỗi (chạy lại để RESUME):\n" + "\n".join(errs))
    for (_job, out_dir, _f), st in zip(jobs, stats, strict=True):
        st.pop("_left")
        st.update(merge_render_stats(st.pop("_blur")))
        if st["rendered"]:
            st["sec_per_frame"] = st["sec_per_frame_per_worker"] = round(st["sec"] / st["rendered"], 3)
            save_json(os.path.join(out_dir, "_stats.json"), st)
    return stats


def text_audit(job_path, frames, browser=None):
    """Render các frame và trả về {crops, overlaps, boxes} — cho QA OCR, cổng ĐỎ chống chồng chữ & Zone C clearance."""
    import base64  # noqa: PLC0415
    import io  # noqa: PLC0415

    from PIL import Image  # noqa: PLC0415
    crops, overlaps, boxes, on_object = [], [], [], []
    with _page(job_path, browser) as pg:
        for f in frames:
            d = pg.evaluate("(f) => { window.renderFrame(f); "
                            "return [(window.outCanvas || document.getElementById('c')).toDataURL('image/png'), "
                            "window.textBoxes(), "
                            "typeof window.overlapPairs === 'function' ? window.overlapPairs() : []]; }", f)
            im = Image.open(io.BytesIO(base64.b64decode(d[0].split(",", 1)[1]))).convert("RGB")
            for pair in d[2] or []:
                overlaps.append({"frame": int(f), "a": str(pair.get("a", "")), "b": str(pair.get("b", "")),
                                 "ratio": float(pair.get("ratio", 0.0))})
            for t in d[1] or []:
                bx = t.get("box") or []
                if len(bx) != 4:
                    continue
                x0, y0, x1, y1 = bx
                try:
                    fx0, fy0, fx1, fy1 = float(x0), float(y0), float(x1), float(y1)
                except (TypeError, ValueError):
                    continue
                if not (fx0 == fx0 and fy0 == fy0 and fx1 == fx1 and fy1 == fy1):
                    continue
                boxes.append({"frame": int(f), "text": str(t.get("text", "")),
                              "box": [fx0, fy0, fx1, fy1]})
                pad = 10
                box = (max(0, int(fx0) - pad), max(0, int(fy0) - pad),
                       min(im.width, int(fx1) + pad), min(im.height, int(fy1) + pad))
                if box[2] - box[0] > 8 and box[3] - box[1] > 8:
                    tex = None
                    if t.get("tex"):  # texture phẳng của chữ, nền trong suốt → đặt lên nền đen
                        ti = Image.open(io.BytesIO(base64.b64decode(t["tex"].split(",", 1)[1]))).convert("RGBA")
                        tex = Image.new("RGB", ti.size, (0, 0, 0))
                        tex.paste(ti, (0, 0), ti)
                    crops.append((f, t["text"], im.crop(box), tex))
        if frames:   # vòng 23: phần chữ còn đè hình (beat tự báo sau khi đã vẽ ít nhất một frame)
            on_object = pg.evaluate("typeof window.labelReport === 'function' ? window.labelReport() : []") or []
    return {"crops": crops, "overlaps": overlaps, "boxes": boxes, "on_object": on_object}


def text_crops(job_path, frames):
    """Render các frame và trả về [(frame, chữ khai báo, ảnh PIL cắt quanh chữ, texture)] — cho QA OCR chữ trong cảnh."""
    return text_audit(job_path, frames)["crops"]


def stills(job_path, frames):
    """Dựng vài frame trong MỘT lần mở trang → [(frame, ảnh PIL RGB, điểm neo {id | id.bộ_phận: [X, Y, R]} toạ độ
    màn hình)]. Engine không có điểm neo (three) → dict rỗng. Dùng cho bìa: biết người/vật nằm đâu ở frame đó."""
    import base64  # noqa: PLC0415
    import io  # noqa: PLC0415

    from PIL import Image  # noqa: PLC0415
    out = []
    with _page(job_path) as pg:
        for f in frames:
            d = pg.evaluate("(f) => { window.renderFrame(f); "
                            "return [(window.outCanvas || document.getElementById('c')).toDataURL('image/png'), "
                            "typeof window.anchorsNow === 'function' ? window.anchorsNow() : {}]; }", int(f))
            im = Image.open(io.BytesIO(base64.b64decode(d[0].split(",", 1)[1]))).convert("RGB")
            out.append((int(f), im, {k: [float(q) for q in v] for k, v in (d[1] or {}).items()}))
    if ((load_json(job_path, {}) or {}).get("params") or {}).get("blender"):   # D-055: bìa lấy khung Blender đã dựng
        home = os.path.join(os.path.dirname(os.path.abspath(job_path)), "frames")
        shot = [os.path.join(home, f"f{f:04d}.jpg") for f, _im, _a in out]
        out = [
            (f, Image.open(p).convert("RGB") if os.path.exists(p) else im, a)
            for p, (f, im, a) in zip(shot, out, strict=True)
        ]
    return out


def meta(job_path, browser=None):
    """Đọc metadata cảnh (cues SFX, chữ diegetic) mà không render."""
    with _page(job_path, browser) as pg:
        m = pg.evaluate("window.meta")
        # story_film (S5): hộp bao vật chính theo khung để phụ đề né vật — chỉ engine three khi cờ bật
        boxes = pg.evaluate("typeof window.subjectBoxes === 'function' ? window.subjectBoxes(3) : null")
        if boxes:
            # D-051: lúc cận cảnh phủ khung thì vật 3D không lên hình
            wins = ((load_json(job_path, {}) or {}).get("params") or {}).get("closeups") or []
            m["subject_boxes"] = [b for b in boxes if not any(w["a"] <= b["f"] < w["b"] for w in wins)]
            m["cap_safe"] = pg.evaluate("window.capSafe || null")
    params = (load_json(job_path, {}) or {}).get("params") or {}
    if (params.get("blender") or {}).get("cams"):                          # D-055: máy quay riêng của Blender
        from . import bridge  # noqa: PLC0415
        m["subject_boxes"] = bridge.faces(job_path, m.get("subject_boxes") or [])
    return m


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m vidlib.coderender")
    sub = ap.add_subparsers(dest="cmd", required=True)
    w = sub.add_parser("worker")
    w.add_argument("--quality", type=float, default=0.95)
    w.add_argument("--channel", default="msedge")
    w.add_argument("--gpu", default="auto")
    r = sub.add_parser("render", help="render một job.json")
    r.add_argument("job")
    r.add_argument("out")
    r.add_argument("--frames")
    r.add_argument("--workers", type=int)
    r.add_argument("--gpu")
    a = ap.parse_args(argv)
    if a.cmd == "worker":
        worker(a.quality, a.channel, a.gpu)
        return 0
    st = render(a.job, a.out, parse_frames(a.frames) if a.frames else None, a.workers, gpu=a.gpu)
    print(json.dumps(st, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
