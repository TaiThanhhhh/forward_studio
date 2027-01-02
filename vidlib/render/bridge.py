"""D-055 — phim dựng bằng Blender: three.js làm khung xương (dáng, vật lý, máy quay, mốc từ), Blender vẽ hình.

Bật cho một phim bằng `takes.T1.blender` (dict). `coderender.render_many` gọi `render` cho các cảnh có cờ này; khung ra
vẫn là `frames/fNNNN.jpg` nên phụ đề, tiêu đề, âm thanh, QA và đăng bài phía sau giữ nguyên."""

import base64
import copy
import glob
import hashlib
import io
import json
import math
import os
import queue
import shutil
import subprocess
import threading
import time

from ..common import ROOT, StudioError, load_json, save_json
from . import bigwords, gpuslot

ENGINE = os.path.join(ROOT, "engines", "closeup", "film.py")
CHIP_H, CHIP_W = 0.062, 0.62  # nhãn của phim nhiều góc máy: cao, rộng nhất theo phần khung
CHANNELS = (
    "wave",
    "knee",
    "signal",
    "beat",
    "cut",
    "noise",
    "brain",
    "numb",
    "prick",
    "pinch",
    "open",
    "hold",
    "fstop",
    "press",
    "door",
)


def wanted(job):
    return bool((job.get("params") or {}).get("blender"))


def blender():
    exe = os.environ.get("BLENDER") or shutil.which("blender")
    found = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender *\blender.exe"))
    if not (exe or found):
        raise StudioError("Chưa có Blender. Cài bằng: winget install --id BlenderFoundation.Blender.LTS.4.5 -e")
    return exe or found[-1]


def spec_of(params):
    """`takes.T1.blender` với mỗi kênh đổi từ mốc {shot, word|u, v} sang (khung của cảnh đang dựng, giá trị)."""
    spec, clock = copy.deepcopy(params["blender"]), params.get("clock") or {}
    shots, base = clock.get("shots") or {}, int(clock.get("offset") or 0)
    soul = params.get("soul") if isinstance(params.get("soul"), dict) else {}
    spec["hero"] = {**{k: soul[k] for k in ("skin", "hair", "shirt") if soul.get(k)}, **(spec.get("hero") or {})}
    # nhịp tim, xung thần kinh, ánh TV đếm theo cả phim nên không nhảy ở ranh giới câu
    spec["start"], spec["total"] = base, max([a + n for a, n in shots.values()], default=0) or None
    for name in CHANNELS:
        rows = []
        for k in spec.get(name) or []:
            a, n = shots.get(k["shot"], (0, 1))
            rows.append((round(a + float(k["u"]) * max(1, n - 1) - base, 2), float(k["v"])))
        if rows:
            spec[name] = sorted(rows)
    if spec.get("cams"):  # người diễn và máy quay đếm theo khung của cả phim
        whole = lambda k: round(
            shots.get(k["shot"], (0, 1))[0] + float(k["u"]) * max(1, shots.get(k["shot"], (0, 1))[1] - 1), 2
        )  # noqa: E731
        spec["cams"] = [
            {
                **c,
                "keys": [
                    {"f": whole(k), **{q: v for q, v in k.items() if q not in ("shot", "word", "u")}} for k in c["keys"]
                ],
            }
            for c in spec["cams"]
        ]
        act = spec.get("act") or {}
        if act:
            act["keys"] = [[int(whole(k)) + int(k.get("late", 0)), k["pose"], k["dur"]] for k in act["keys"]]
            act["dangle"] = [[d["side"], whole(d["from"]), whole(d["to"])] for d in act.get("dangle") or []]
    if spec.get("film"):  # D-057: sân khấu riêng của phim tự tra khung của từng từ
        said = {sid: {"at": a, "n": n, "words": []} for sid, (a, n) in shots.items()}
        for k in spec.pop("marks", []):
            if k["shot"] in said:
                said[k["shot"]]["words"].append([_plain(k["word"]), whole(k)])
        spec["marks"] = said
    return spec


def _plain(word):
    return "".join(c for c in word.lower() if c.isalnum())


def version(film=None):
    """Đổi code dựng hình thì khung cũ hết hạn. Phim có mã riêng (D-057) chỉ tính mã của chính nó: bộ đồ nghề chung được
    luồng khác sửa thêm không làm phim đã dựng xong phải dựng lại (muốn dựng lại: `scripts/films/make.py redo`)."""
    h = hashlib.sha1()
    if film:   # phim lớn tách thành <key>.py + <key>_*.py
        home = os.path.join(ROOT, "engines", "closeup", "films")
        for fn in [f"{film}.py", *sorted(n for n in os.listdir(home) if n.startswith(f"{film}_") and n.endswith(".py"))]:
            with open(os.path.join(home, fn), "rb") as fh:
                h.update(fh.read())
        return h.hexdigest()[:12]
    for fn in (
        "film.py",
        "figure.py",
        "anatomy.py",
        "inside.py",
        "inner.py",
        "sets.py",
        "rig.py",
        "act.py",
        "shoot.py",
        "tunnel.py",
    ):
        with open(os.path.join(ROOT, "engines", "closeup", fn), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:12]


def own_part(spec, n):
    """Phần kịch bản hình thật sự ảnh hưởng tới câu này (dài n khung): sửa góc máy câu khác thì câu này giữ nguyên."""
    a, b = spec["start"], spec["start"] + n
    cams = spec["cams"]
    first = max((i for i, c in enumerate(cams) if c["keys"][0]["f"] <= a + 0.01), default=0)
    out = {**spec, "frames": n, "cams": [c for i, c in enumerate(cams) if i >= first and c["keys"][0]["f"] <= b + 1]}
    for c in range(len(out["cams"])):
        out["cams"][c] = {k: v for k, v in out["cams"][c].items() if k != "chip"}
    out.pop("bigs", None)  # chữ dán sau: đổi chữ thì khung Blender vẫn dùng được
    if spec.get("act"):
        out["act"] = {**spec["act"], "keys": [k for k in spec["act"]["keys"] if k[0] <= b + 2]}
    if spec.get("film"):
        out["marks"] = {k: v for k, v in spec["marks"].items() if v["at"] <= b + 2}
    for name in CHANNELS:
        rows = spec.get(name)
        if rows:
            lo = sum(f <= -1 for f, _v in rows)
            hi = sum(f < n + 1 for f, _v in rows)
            out[name] = rows[max(0, lo - 2) : hi + 2]
    return out


def _shot_stages(shot):
    """Khoá gom các câu dùng chung sân khấu cho phim D-068+ (`real`): tránh dựng lại cảnh và tóc con cho từng câu."""
    spec = shot["spec"]
    if not (spec.get("film") and spec.get("real") is not None and spec.get("cams")):
        return None
    cams = sorted(spec["cams"], key=lambda c: c["keys"][0]["f"])
    start = int(spec.get("start") or 0)
    live = lambda f: max((i for i, c in enumerate(cams) if c["keys"][0]["f"] <= f + start + 0.01), default=0)  # noqa: E731
    stages = tuple(sorted({cams[live(f)]["stage"] for f in shot["frames"]}))
    return (spec["film"], shot.get("scale"), shot.get("samples"), stages)


def _group_shots(shots, workers):
    """Gom các câu cùng sân khấu vào một lượt dựng Blender; tách đôi nếu một nhóm quá lớn để giữ cân tải giữa các worker."""
    groups, order, solo = {}, [], []
    total = sum(len(s["frames"]) for s in shots)
    cap = max(180, total // max(1, workers) + 60)
    for s in shots:
        key = _shot_stages(s)
        if key is None:
            solo.append([s])
            continue
        if key not in groups:
            groups[key] = []
            order.append(key)
        groups[key].append(s)
    parts = list(solo)
    for key in order:
        items = groups[key]
        if len(items) > 1 and sum(len(s["frames"]) for s in items) > cap:
            half, cur, size = max(1, sum(len(s["frames"]) for s in items) // 2), [], 0
            for s in items:
                if cur and size + len(s["frames"]) > half:
                    parts.append(cur)
                    cur, size = [], 0
                cur.append(s)
                size += len(s["frames"])
            if cur:
                parts.append(cur)
        else:
            parts.append(items)
    return sorted(parts, key=lambda p: -sum(len(s["frames"]) for s in p))


def split(shots, n):
    """Chia khung cho n tiến trình, giữ các khung liền nhau: ít phải dựng lại cảnh."""
    total = sum(len(s["frames"]) for s in shots)
    out, room = [[] for _ in range(n)], [total // n + (i < total % n) for i in range(n)]
    i = 0
    for s in shots:
        left = s["frames"]
        while left:
            while i < n - 1 and room[i] <= 0:
                i += 1
            take = left if i == n - 1 else left[: room[i]]
            out[i].append({**s, "frames": take})
            room[i] -= len(take)
            left = left[len(take) :]
    return [q for q in out if q]


def label(im, tags, pics, at=None):
    """Dán nhãn số, chữ của cảnh lên khung Blender: đúng ảnh nhãn và đúng chỗ engine three.js đã tính.

    at = (x, y) phần khung: phim có góc máy riêng thì nhãn đứng yên ở chỗ này, cỡ cố định."""
    from PIL import Image  # noqa: PLC0415

    k = im.width / 1080
    for t in sorted(tags, key=lambda q: q["z"]):
        x0, y0, x1, y1 = (v * k for v in t["box"])
        w, h = round(x1 - x0), round(y1 - y0)
        if at and t["pic"] in pics:
            pic = pics[t["pic"]]
            h = round(im.height * CHIP_H)
            w = round(h * pic.width / pic.height)
            if w > im.width * CHIP_W:
                w, h = round(im.width * CHIP_W), round(im.width * CHIP_W * pic.height / pic.width)
            x0, y0 = im.width * at[0] - w / 2, im.height * at[1] - h / 2
        if t["pic"] not in pics or w < 2 or h < 2:
            continue
        chip = pics[t["pic"]].resize((w, h), Image.LANCZOS)
        if t["a"] < 0.999:
            chip.putalpha(chip.getchannel("A").point(lambda v, a=t["a"]: int(v * a)))
        im.paste(chip, (round(x0), round(y0)), chip)
    return im


def chip_at(spec, f):
    """Chỗ đặt nhãn của góc máy đang quay; None = phim theo máy three.js, nhãn đứng đúng chỗ engine đã tính."""
    if not spec.get("cams"):
        return None
    on = [c for c in spec["cams"] if c["keys"][0]["f"] <= f + spec["start"] + 0.01]
    return (on[-1] if on else spec["cams"][0]).get("chip") or [0.5, 0.29 if spec.get("bigs") else 0.18]


def grab(job_path, frames, dst, browser):
    """Mở cảnh three.js, ghi hình khối và chuyển động của các khung cần (thêm một khung hai đầu cho nhoè chuyển động)."""
    from .coderender import _page  # noqa: PLC0415

    n = int(load_json(job_path)["frames"])
    need = sorted({g for f in frames for g in (f - 1, f, f + 1) if 0 <= g < n})
    with _page(job_path, browser) as pg:
        d = pg.evaluate("(f) => window.bridgeGrab(f)", need)
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump(d, fh)
    return {"tags": dict(zip(d["frames"], d["tags"], strict=True)), "pics": {k: v["url"] for k, v in d["pics"].items()}}


def cuts(params, n):
    """Khung (trong cảnh dài n) mà phim nhiều góc máy cắt sang góc khác; cắt là chủ đích, không phải giật."""
    spec = spec_of(params)
    at = [math.ceil(c["keys"][0]["f"] - spec["start"] - 0.01) for c in spec.get("cams") or []]
    return sorted({f for f in at if 0 < f < n})


def clean(home, stills):
    """[(khung, ảnh, điểm neo)] của three.js → cùng khung do Blender vẽ, chưa dán nhãn (dùng làm bìa)."""
    from PIL import Image  # noqa: PLC0415

    out = []
    for f, im, anchors in stills:
        p = os.path.join(home, "blend", f"f{f:04d}.jpg")
        if os.path.exists(p):
            with Image.open(p) as raw:
                im = raw.convert("RGB").resize(im.size, Image.LANCZOS)
        out.append((f, im, anchors))
    return out


def faces(job_path, rows):
    """`subject_boxes` của phim nhiều góc máy: mặt người đúng như Blender thấy, nhãn đúng chỗ `label` sẽ dán.

    Hộp three.js đo theo máy quay không còn dùng nên chỉ mượn chữ và tỉ lệ của nhãn. Cảnh trong cơ thể không có mặt."""
    job = load_json(job_path)
    spec, n = spec_of(job["params"]), int(job["frames"])
    if not spec.get("cams"):
        return rows
    film = {k: spec[k] for k in ("cams", "act", "total", "film", "marks") if spec.get(k)}
    key = hashlib.sha1((json.dumps(film, sort_keys=True) + version(spec.get("film"))).encode()).hexdigest()
    store = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(job_path))), "faces.json")
    got = load_json(store, {}) or {}
    if got.get("key") != key:
        src, out = store + ".spec.json", store + ".out.json"
        save_json(src, film)
        script = os.path.join(ROOT, "engines", "closeup", "faces.py")
        r = subprocess.run(
            [blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", script, "--", src, out],
            capture_output=True, text=True, encoding="utf-8", errors="replace", check=False,
        )  # fmt: skip
        if r.returncode:
            raise StudioError("Không tính được chỗ của mặt người:\n" + "\n".join((r.stdout + r.stderr).splitlines()[-12:]))
        got = {"key": key, "faces": load_json(out)}
        save_json(store, got)
        for f in (src, out):
            os.remove(f)
    tags = {int(r["f"]): r.get("labels") or [] for r in rows}
    out = []
    for g, box in sorted(got["faces"].items(), key=lambda q: int(q[0])):
        f = int(g) - spec["start"]
        if not 0 <= f < n:
            continue
        near = tags[min(tags, key=lambda q: abs(q - f))] if tags else []
        at, labels = chip_at(spec, f), []
        for t in near:
            x0, y0, x1, y1 = t["box"]
            h = 1920 * CHIP_H
            w = min(1080 * CHIP_W, h * (x1 - x0) / max(1, y1 - y0))
            cx, cy = 1080 * at[0], 1920 * at[1]
            labels.append({"text": t["text"], "box": [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]})
        labels += bigwords.boxes(spec, f + spec["start"])
        out.append({"f": f, "box": box, "parts": [box], "labels": labels, "solid": True})
    return out


def stamp(job, spec, scale, samples):
    """Dấu của một cảnh: đổi lời, góc máy hay mã của phim thì khung cũ hết hạn."""
    what = own_part(spec, int(job["frames"])) if spec.get("cams") else job
    made = json.dumps(what, sort_keys=True) + f"{version(spec.get('film'))}|{scale}|{samples}"
    return hashlib.sha1(made.encode()).hexdigest()


def quality(scale=None, samples=None):
    cfg = (load_json(os.path.join(ROOT, "config", "closeups.json"), {}) or {}).get("film") or {}
    return scale or cfg.get("scale", 75), samples or cfg.get("samples", 10), int(cfg.get("workers", 2))


def finer(spec, scale, samples, full):
    """Phim bật `real` (D-068): bản thật vẽ đủ cỡ, nhiều mẫu hơn nên sợi tóc còn nguyên. Bản thử giữ nhanh."""
    real = spec.get("real")
    return (real.get("scale", 100), real.get("samples", 16)) if real is not None and full else (scale, samples)


def render(batch, log=print, *, scale=None, samples=None, fresh=False):
    """batch = [(job.json, thư mục khung, [khung cần])] → số giây.

    Khung thô nằm ở `<cảnh>/blend`, dán nhãn xong mới sang `frames`. Bản thật dựng ở 75 % rồi phóng lên đúng cỡ:
    ảnh đã khử nhiễu nên mắt không thấy khác, thời gian dựng chỉ còn quá nửa."""
    from PIL import Image  # noqa: PLC0415

    from .coderender import Browser  # noqa: PLC0415

    full, t0 = scale is None, time.time()
    scale, samples, workers = quality(scale, samples)
    shots, seen = [], {}
    with Browser() as b:
        for job_path, out, frames in batch:
            job, sid = load_json(job_path), os.path.basename(os.path.dirname(os.path.abspath(job_path)))
            home = os.path.join(os.path.dirname(os.path.abspath(job_path)), "blend")
            spec = spec_of(job["params"])
            size_, dots = finer(spec, scale, samples, full)
            mark = stamp(job, spec, size_, dots)
            old = (load_json(os.path.join(home, "stamp.json"), {}) or {}).get("stamp")
            if fresh or old not in (mark, "keep"):  # "keep" = người làm bảo cảnh này không đổi (scripts/films/make.py redo)
                shutil.rmtree(home, ignore_errors=True)
            os.makedirs(home, exist_ok=True)
            save_json(os.path.join(home, "stamp.json"), {"stamp": mark})
            size = (job["width"], job["height"])
            seen[sid] = (grab(job_path, frames, os.path.join(home, "grab.json"), b), home, out, frames, spec, size)
            todo = [f for f in frames if not os.path.exists(os.path.join(home, f"f{f:04d}.jpg"))]
            if todo:
                shots.append(
                    {
                        "id": sid,
                        "grab": os.path.join(home, "grab.json"),
                        "out": home,
                        "frames": todo,
                        "spec": spec,
                        "scale": size_,
                        "samples": dots,
                    }
                )
    log(f"    lấy {len(batch)} cảnh từ three.js · {time.time() - t0:.1f}s")
    if shots:
        if any(_shot_stages(s) is not None for s in shots):
            parts = _group_shots(shots, workers)
        else:
            parts = [[s] for s in sorted(shots, key=lambda s: -len(s["frames"]))] if full else split(shots, workers)
        _blend(parts, scale, samples, log, "render" if full else "still", workers)
    for meta, home, out, frames, spec, size in seen.values():
        pics = {
            k: Image.open(io.BytesIO(base64.b64decode(u.split(",", 1)[1]))).convert("RGBA")
            for k, u in meta["pics"].items()
            if any(t["pic"] == k for q in meta["tags"].values() for t in q)
        }
        os.makedirs(out, exist_ok=True)
        for f in frames:
            with Image.open(os.path.join(home, f"f{f:04d}.jpg")) as raw:
                im = raw.convert("RGB")
                if full and im.size != size:
                    im = im.resize(size, Image.LANCZOS)
                label(im, meta["tags"].get(f) or [], pics, chip_at(spec, f))
                bigwords.draw(im, spec, f + int(spec.get("start") or 0)).save(
                    os.path.join(out, f"f{f:04d}.jpg"), quality=95, subsampling=0
                )
    return time.time() - t0


GENTLE = getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)  # lượt thử nhường CPU cho bản thật
GPU_FAULT = ("Illegal address in", "CUDA queue", "OPTIX_ERROR", "Launch exceeded timeout", "CUDA_ERROR")


def missing(shots):
    """Các cảnh còn khung chưa vẽ, chỉ giữ đúng những khung đó."""
    left = [
        {**q, "frames": [f for f in q["frames"] if not os.path.exists(os.path.join(q["out"], f"f{f:04d}.jpg"))]}
        for q in shots
    ]
    return [q for q in left if q["frames"]]


def _blend(parts, scale, samples, log, kind="render", workers=2):
    """Mỗi phần một lần chạy Blender, `workers` cái cùng lúc; cái nào xong thì nhận phần kế."""
    total, done, tail, lock = sum(len(s["frames"]) for p in parts for s in p), [0], [], threading.Lock()
    bad, live, stop, warm = [], [], threading.Event(), threading.Event()
    todo = queue.SimpleQueue()
    for q in enumerate(parts):
        todo.put(q)
    t0 = time.time()

    def watch(pr):
        for line in pr.stdout:
            if line.startswith("KHUNG "):
                warm.set()
                with lock:
                    done[0] += 1
                    if done[0] % 50 == 0 or done[0] == total:
                        log(f"    Blender {done[0]}/{total} khung · {(time.time() - t0) / done[0]:.1f}s mỗi khung")
            elif "modifier.cc" in line:  # cảnh báo lúc sắp lại lớp lưới, từng che mất lỗi thật
                continue
            elif "Error" in line or "error" in line or line.startswith("  File"):
                tail.append(line.rstrip())

    def run(i, p, env):
        """Card đôi khi ngã giữa chừng (lỗi trình điều khiển): vẽ tiếp khung còn thiếu, tối đa 3 lượt."""
        for turn in range(3):
            code, said = once(i, p, env)
            p = missing(p)
            fault = any(w in line for line in said for w in GPU_FAULT)
            if not code or not p or stop.is_set() or turn == 2 or not fault:
                bad.append(code if p else 0)
                return
            log(f"    card ngã ở phần {i}, vẽ tiếp {sum(len(q['frames']) for q in p)} khung còn thiếu (lượt {turn + 2}/3)")
            time.sleep(4)

    def once(i, p, env):
        man = os.path.join(p[0]["out"], f"manifest{i}.json")
        save_json(man, {"scale": scale, "samples": samples, "shots": p})
        pr = subprocess.Popen(
            [blender(), "-b", "--factory-startup", "--python-exit-code", "1", "-P", ENGINE, "--", man],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            env={**os.environ, **env},
            creationflags=0 if kind == "render" else GENTLE,
        )
        live.append(pr)
        if stop.is_set():
            pr.kill()
        at = len(tail)
        watch(pr)
        code = pr.wait()
        if code and not stop.is_set():
            tail.append(f"Blender {i} thoát mã {code} (0x{code & 0xFFFFFFFF:08X}) lúc {time.strftime('%H:%M:%S')}")
        warm.set()
        return code, tail[at:]

    def work(k):
        if k:  # chờ Blender đầu dựng xong cảnh để đo RAM trống cho đúng
            warm.wait(120)
        with gpuslot.slot(kind) as env:
            while not stop.is_set() and not any(bad):
                try:
                    i, p = todo.get_nowait()
                except queue.Empty:
                    return
                gpuslot.room(kind)
                run(i, p, env)

    ths = [threading.Thread(target=work, args=(k,), daemon=True) for k in range(min(workers, len(parts)))]
    for th in ths:
        th.start()
    try:
        for th in ths:
            while th.is_alive():
                th.join(timeout=1)
    finally:
        stop.set()
        for pr in live:
            if pr.poll() is None:
                pr.kill()
    if any(bad) or done[0] < total:
        raise StudioError(f"Blender dừng ở {done[0]}/{total} khung (chạy lại để làm tiếp):\n" + "\n".join(tail[-8:]))
