"""PHẦN U2 (cờ `shot_cache`) — ghép theo đoạn có cache thay cho ghép cả video.

Timeline được cắt thành: thân từng shot (`work/shots/<SID>/v<NNN>.mkv`), đoạn chuyển cảnh giữa hai shot và đoạn cầu nối
cuối video (`work/shots/_cuts/`). Mỗi đoạn có hash riêng gồm đúng những gì vẽ nên nó; đoạn nào hash không đổi thì dùng lại.
Bản cuối = nối các đoạn rồi encode giao hàng đúng một lần. Clip trung gian không mất chất lượng và đã ở yuv420p như đường
cũ, nên bản nối ra giống hệt bản ghép một lượt.
"""
import hashlib
import io
import json
import os
import pickle
import subprocess
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool

import numpy as np
from PIL import Image

from .. import encode, lang
from ..common import FPS, H, W, StudioError, channel, ffbin, load_json, replace_retry, save_json
from . import composer as composer_mod
from . import grade_lut, shotdeps, shotstore
from .compose import _gray_small

FORMAT = 1                     # đổi khi cách lưu đoạn thay đổi


def enabled(sb=None):
    if isinstance(sb, dict) and "shot_cache" in sb:
        return bool(sb["shot_cache"])
    return shotdeps.enabled()


def _h(obj):
    return hashlib.sha1(json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode()).hexdigest()[:16]


def _r(x, k=4):
    return None if x is None else round(float(x), k)


# ------------------------------------------------------------------------------------------------ hash đầu vào
def source_id(s, lo=None, hi=None):
    """Dấu vân tay nội dung của khung nguồn trong [lo, hi) — vẽ lại ra đúng hình cũ thì clip ghép vẫn dùng được."""
    what = s.src[0]
    if what == "frames":
        d, hi = s.src[1], s.n if hi is None else hi
        stale = s.src[2] if len(s.src) > 2 else ()             # chỉ `studio.py dirty` điền: khung sẽ vẽ lại
        fs = [(f, os.path.join(d, f"f{f:04d}.jpg")) for f in range(lo or 0, hi)]
        return ["frames", _h([shotdeps.file_sha(p) if f not in stale and os.path.exists(p) else f for f, p in fs])]
    if what in ("clip", "image"):
        return [what, shotdeps.file_sha(s.src[1]), *s.src[2:]]
    return [what]


def job_id(s):
    """Hash job của shot code (để biết bản dựng này có đúng nội dung đã duyệt không)."""
    return shotdeps.job_mark(s.src[1]) if s.src[0] == "frames" else None


def _cam_id(s):
    if s.cam is None or s.kind not in ("clip", "image", "placeholder"):
        return None
    c = s.cam
    return [_r(c.creep, 6), _r(c.base, 6), c.punches, c.kicks, c.carry, c.payoff, c.c, c.p_push, c.p_roll, c.p_frames]


def _event_id(e, t0, lo, hi):
    """Một chữ text_fx, thời gian tính theo đầu shot. `boil` rung theo số khung tuyệt đối nên kèm vị trí shot."""
    boil = float((e.st.get("boil") or {}).get("px", 0)) > 0
    return [e.fx, e.style, e.st, _r(e.t_in - t0), _r(e.t_out - t0), _r(e.t_end - t0), _r(e.blast_at and e.blast_at - t0),
            [_r(x - t0) for x in e.impacts], _r(e.size), e.stage, e.weight_split,
            [_r(x - t0) if isinstance(x, (int, float)) else x for x in e.word_times or []], e.idx,
            round(t0 * FPS) if boil else 0]


def _captions_id(comp, s, lo, hi):
    c = comp.captions
    if c is None or s.is_outro:
        return None
    t0, out = s.seg["start_f"] / FPS, []
    layers = getattr(c, "layers", [c])
    for ly in layers:
        if hasattr(ly, "chunks"):
            from . import autocaptions  # noqa: PLC0415
            if ly.preset == "off" or (ly.suppress_on_text_beats and autocaptions.should_suppress(s.shot)):
                continue
            a, b = t0 + lo / FPS - 1e-3, t0 + hi / FPS + 1e-3
            use = [ch for ch in ly.chunks if ch["end"] >= a and ch["start"] <= b]
            order = ly._shot_order
            out.append([ly.preset, ly.font_file, ly.base_px, ly.cy, ly.zone_c, ly.smart_nudge, ly.upper, ly.hi_rgb,
                        ly.ink_rgb, ly.dim_rgb, ly.pill_rgb, getattr(ly, "pre_hi_rgb", None), sorted(ly._punch_keywords),
                        order.get(s.sid, -1) >= order.get(ly._answer_shot, 1 << 30),
                        [[_r(ch["start"] - t0), _r(ch["end"] - t0),
                          [[w["w"], _r(w["start"] - t0), _r(w["end"] - t0)] for w in ch["words"]],
                          [(b := ly.subject_map.band(ch["start"], ch["end"])), ly.subject_map.bands[b]["cap"]]
                          if ly.subject_map else None] for ch in use]])
        elif getattr(ly, "on", False):                         # pill chương
            from .hud import resolve_chapter_step  # noqa: PLC0415
            out.append(["pill", resolve_chapter_step(ly.sb, ly.hud, s.sid), ly.layout_grid, ly._is_html(s.shot),
                        s.shot.get("story_hud")])
    return out


def _cite_id(comp, s):
    text = comp.cite.first.get(s.sid)
    if not text:
        return None
    c, t0, sm = comp.cite, s.seg["start_f"] / FPS, comp.cite.subject_map
    s0 = max(6, c.hook_at) if s.sid == c.hook else 6
    end = min(s.n - 1, s0 + c.dur)
    return [text, s0, end, c.cy, sm.band(t0 + s0 / FPS, t0 + end / FPS) if sm else None]


def _look_id(comp, s):
    return [comp.grade and [grade_lut.cfg(), bool(comp.sb.get("film_day_look")), s.seg.get("segment_look")],
            shotstore.cfg().get("clip_args"), encode.RGB_TO_YUV, W, H, FPS, FORMAT, lang.language()]


def window_id(comp, k, lo, hi):
    """Mọi thứ ảnh hưởng tới khung [lo, hi) của đoạn k."""
    s = comp.segs[k]
    warm = comp.caption_warm(s, lo)
    start = 0 if (lo and comp.layer.by_shot.get(s.sid)) else min(lo, warm)     # khung chạy mồi cũng là đầu vào
    out = {"src": source_id(s, start, hi), "n": s.n, "at": [lo, hi], "cam": _cam_id(s), "look": _look_id(comp, s)}
    if warm < s.head:
        p = comp.segs[k - 1] if k else None
        out["in"] = [s.trans, s.zt_in, channel()["transitions"], p and [source_id(p, p.n - 1, p.n), p.n, _cam_id(p)]]
    if hi > s.n - s.tail and s.tail:
        out["out"] = [s.next_trans, s.zt_out]
    if s.kind == "outro":
        out["outro"] = [comp.outro_cfg, channel().get("outro"), channel().get("copy")]
    if hi > s.n - s.end and s.end or s.kind == "outro":
        out["loop"] = [s.bridge, s.loop, window_id(comp, 0, 0, 1) if k else "self"]
    if s.shot and not s.is_outro:
        t0 = s.seg["start_f"] / FPS
        evs = comp.layer.by_shot.get(s.sid) or []
        out["text"] = [_event_id(e, t0, lo, hi) for e in evs]
        if evs:
            from . import textfx  # noqa: PLC0415
            out["objects"] = textfx.shot_objects(comp.sb, s.shot)
        out["cite"], out["captions"] = _cite_id(comp, s), _captions_id(comp, s, min(lo, warm), hi)
    return out


def inputs_of(comp, piece, code):
    """{phần: hash} của một đoạn — để `studio.py dirty` nói phần nào đổi."""
    out = {"code": code}
    for w in piece.windows:
        for key, v in window_id(comp, *w).items():
            out[key] = _h([out.get(key), v])
    return out


# ------------------------------------------------------------------------------------------------ các đoạn
class Piece:
    def __init__(self, name, kind, windows):
        self.name, self.kind, self.windows = name, kind, [w for w in windows if w[2] > w[1]]
        self.hash = self.path = None

    @property
    def frames(self):
        return sum(hi - lo for _, lo, hi in self.windows)


def plan(comp):
    """Timeline → danh sách đoạn theo thứ tự phát."""
    out, segs = [], comp.segs
    for k, s in enumerate(segs):
        a, b = s.head, s.n - max(s.tail, s.end)
        out.append(Piece(s.sid, "body", [(k, a, b)]))
        if s.end:
            out.append(Piece(f"{s.sid}-end", "cut", [(k, b, s.n)]))
        if k + 1 < len(segs):
            nx = segs[k + 1]
            out.append(Piece(f"{s.sid}-{nx.sid}", "cut", [(k, s.n - s.tail, s.n), (k + 1, 0, nx.head)]))
    return [p for p in out if p.frames]


def apply_pin(work, sid, job, frames_dir, log=print):
    """`--keep-others`: shot ghim giữ `engine_rev` cũ nên frame cũ vẫn dùng được. Params đã đổi thì hết ghim được
    (mã cũ không còn để vẽ params mới) → bỏ ghim và báo. Trả True nếu job đổi."""
    from .coderender import job_hash  # noqa: PLC0415
    held = shotstore.pins(work).get(sid)
    if not held or job.get("engine_rev") == held["engine_rev"]:
        return False
    new, job["engine_rev"] = job["engine_rev"], held["engine_rev"]
    if shotdeps.job_mark(frames_dir) == job_hash(job):
        return True
    job["engine_rev"] = new
    shotstore.unpin(work, sid)
    log(f"  ⚠ {sid}: params đã đổi nên không giữ được bản cũ — bỏ ghim, dựng lại bằng mã hiện tại")
    return False


def stamp(comp, pieces, work, code):
    """Gắn hash + chỗ lưu cho từng đoạn. Shot ghim giữ mã ghép cũ (`compose_rev`)."""
    held = shotstore.pins(work)
    for p in pieces:
        sids = [comp.segs[k].sid for k, _, _ in p.windows]
        old = {held[x]["compose_rev"] for x in sids if x in held}
        rev = old.pop() if len(old) == 1 and all(x in held for x in sids) else code
        p.hash = _h([rev, [window_id(comp, *w) for w in p.windows]])
        if p.kind == "body":
            v = shotstore.find(work, p.name, p.hash)
            p.path = shotstore.clip(work, p.name, v) if v else None
        else:
            f = os.path.join(shotstore.cuts_dir(work), f"{p.name}.{p.hash}.mkv")
            p.path = f if os.path.exists(f) and os.path.exists(f[:-4] + ".npz") else None
    return pieces


# ------------------------------------------------------------------------------------------------ dựng một đoạn
_COMP = None


def _init(path, language):
    global _COMP
    lang.set_project_language(language)
    with open(path, "rb") as fh:                               # file tạm do chính tiến trình cha vừa ghi
        _COMP = pickle.load(fh)


def _jpg(im):
    b = io.BytesIO()
    im.convert("RGB").save(b, "PNG", compress_level=1)
    return np.frombuffer(b.getvalue(), np.uint8)


def _unjpg(a):
    return Image.open(io.BytesIO(a.tobytes())).convert("RGB")


def build_piece(windows, dst, comp=None):
    """Dựng một đoạn → dst (.mkv) + mẫu cho QA (.npz). Trả (số khung, giây)."""
    comp, t0, n = comp or _COMP, time.time(), 0
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst[:-4] + ".part.mkv"
    enc = subprocess.Popen([ffbin("ffmpeg"), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-vf", encode.RGB_TO_YUV, *shotstore.cfg()["clip_args"],
                            "-x264-params", encode.VUI, *encode.TAGS, tmp], stdin=subprocess.PIPE)
    arrays, meta = {}, {"windows": []}
    try:
        for wi, (k, lo, hi) in enumerate(windows):
            s, rows = comp.segs[k], []
            for i, clean, img in comp.frames(k, lo, hi):
                enc.stdin.write(comp.graded(s, img).tobytes())
                n += 1
                if i < 3 or i >= s.n - 3:
                    key = f"w{wi}_{i}"
                    arrays[key + "c"], arrays[key + "f"] = _gray_small(clean), np.asarray(composer_mod.thumb(img))
                    rows.append(i)
            evs = []
            for ei, e in enumerate(comp.layer.by_shot.get(s.sid) or [] if s.shot else []):
                start = s.seg["start_f"] / FPS
                for j, (_, im, _b) in enumerate(e.qa["frames"]):
                    arrays[f"w{wi}_e{ei}_f{j}"] = _jpg(im)
                for j, (_, im) in enumerate(e.qa["crops"]):
                    arrays[f"w{wi}_e{ei}_c{j}"] = _jpg(im)
                evs.append({"overlap": e.qa["overlap"], "occluded": e.qa["occluded"], "bboxes": e.qa["bboxes"],
                            "frames": [[t - start, b] for t, _, b in e.qa["frames"]],
                            "crops": [t - start for t, _ in e.qa["crops"]]})
                e.qa = {q: [] for q in e.qa}
            meta["windows"].append({"k": k, "sid": s.sid, "samples": rows, "events": evs})
    finally:
        enc.stdin.close()
        rc = enc.wait()
    if rc:
        raise StudioError(f"Lỗi khi encode đoạn {os.path.basename(dst)}.")
    arrays["meta"] = np.frombuffer(json.dumps(meta, default=float).encode(), np.uint8)
    np.savez(dst[:-4] + ".part.npz", **arrays)
    replace_retry(dst[:-4] + ".part.npz", dst[:-4] + ".npz")
    replace_retry(tmp, dst)
    return n, time.time() - t0


def _run_pieces(comp, todo, workers, log):
    """Dựng các đoạn bẩn song song; không gửi được sang tiến trình con thì dựng lần lượt."""
    jobs = [(p, p.windows, p.path) for p in sorted(todo, key=lambda p: -p.frames)]
    workers = min(workers, len(jobs))
    if workers > 1:
        # gửi qua file tạm, không qua initargs: con chết lúc khởi động thì ống dữ liệu lớn làm tiến trình cha treo mãi
        fd, tmp = tempfile.mkstemp(prefix="fwd_comp_", suffix=".pkl")
        try:
            with os.fdopen(fd, "wb") as fh:
                pickle.dump(comp, fh)
            with ProcessPoolExecutor(workers, initializer=_init, initargs=(tmp, lang.language())) as ex:
                fut = {p.name: ex.submit(build_piece, w, d) for p, w, d in jobs}
                return {k: f.result() for k, f in fut.items()}
        except (BrokenProcessPool, pickle.PicklingError, TypeError, AttributeError) as ex:
            log(f"  ⚠ ghép lần lượt, chậm hơn (không chia tiến trình được: {ex})")
        finally:
            os.remove(tmp)
    return {p.name: build_piece(w, d, comp) for p, w, d in jobs}


# ------------------------------------------------------------------------------------------------ nối + QA
def join(pieces, out_video):
    """Nối các đoạn rồi encode giao hàng một lần. Số khung phải đúng bằng timeline."""
    lst = out_video + ".txt"
    with open(lst, "w", encoding="utf-8") as fh:
        fh.writelines("file '{}'\n".format(os.path.abspath(p.path).replace("\\", "/").replace("'", "'\\''")) for p in pieces)
    tmp = out_video + ".part.mp4"
    r = subprocess.run([ffbin("ffmpeg"), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-an",
                        "-vf", f"setpts=N/({FPS}*TB)", *encode.video_args("master", FPS), "-r", str(FPS),
                        *encode.mux_args(), tmp], capture_output=True, text=True, encoding="utf-8", errors="replace")
    os.remove(lst)
    if r.returncode:
        raise StudioError("Lỗi khi nối các đoạn: " + r.stderr[-400:])
    want = sum(p.frames for p in pieces)
    q = subprocess.run([ffbin("ffprobe"), "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames",
                        "-of", "csv=p=0", tmp], capture_output=True, text=True)
    if q.stdout.strip().strip(",") != str(want):
        raise StudioError(f"Bản nối có {q.stdout.strip()} khung, timeline cần {want}.")
    replace_retry(tmp, out_video)


def _collect(comp, pieces):
    """Gộp mẫu QA đã lưu cạnh từng đoạn → đúng dạng mà `compose.render` trả về."""
    per, evs = {}, {}
    for p in pieces:
        with np.load(p.path[:-4] + ".npz", allow_pickle=False) as z:
            meta = json.loads(z["meta"].tobytes().decode())
            for wi, ((k, _, _), w) in enumerate(zip(p.windows, meta["windows"])):
                for i in w["samples"]:
                    per.setdefault(k, {})[i] = (z[f"w{wi}_{i}c"], Image.fromarray(z[f"w{wi}_{i}f"]))
                start = comp.segs[k].seg["start_f"] / FPS
                for ei, e in enumerate(w["events"]):
                    q = evs.setdefault((k, ei), {"overlap": [], "occluded": [], "frames": [], "crops": [], "bboxes": []})
                    for key in ("overlap", "occluded", "bboxes"):
                        q[key] += e[key]
                    q["frames"] += [(t + start, _unjpg(z[f"w{wi}_e{ei}_f{j}"]), b) for j, (t, b) in enumerate(e["frames"])]
                    q["crops"] += [(t + start, _unjpg(z[f"w{wi}_e{ei}_c{j}"])) for j, t in enumerate(e["crops"])]
    for (k, ei), q in evs.items():
        q["frames"] = q["frames"][:3]
        comp.layer.by_shot[comp.segs[k].sid][ei].qa = q
    samples = []
    for k, s in enumerate(comp.segs):
        got = per.get(k, {})
        hd, tl = [i for i in sorted(got) if i < 3], [i for i in sorted(got) if i >= s.n - 3]
        samples.append({"sid": s.sid, "start_f": s.seg["start_f"], "transition": s.seg["transition"],
                        "head_clean": [got[i][0] for i in hd], "head_final": [got[i][1] for i in hd],
                        "tail_clean": [got[i][0] for i in tl], "tail_final": [got[i][1] for i in tl]})
    return samples


def _caption_report(comp):
    """`subject_report` (phụ đề đè vật chính) chỉ phụ thuộc bản đồ vật → tính lại cho cả video, không cần vẽ."""
    for c in getattr(comp.captions, "layers", [comp.captions]):
        if not getattr(c, "subject_map", None) or c.preset == "punch_center":
            continue
        from . import autocaptions  # noqa: PLC0415
        blank = Image.new("RGB", (W, H))
        for s in comp.segs:
            if s.is_outro or (c.suppress_on_text_beats and autocaptions.should_suppress(s.shot)):
                continue
            for i in range(s.n):
                idx, ch = c._active_chunk_with_idx((s.seg["start_f"] + i) / FPS)
                if ch and idx not in c.subject_report:
                    c._choose_cy(blank, idx, shot_id=s.sid)


def render(proj, sb, tl, layer, trims, ingested, cams, out_video, captions=None, log=print):
    """Như `compose.render` nhưng chỉ dựng lại đoạn có đầu vào đổi."""
    from ..pipeline.helpers import code_rev  # noqa: PLC0415
    work = os.path.join(proj, "work")
    comp = composer_mod.Composer(proj, sb, tl, layer, trims, ingested, cams, captions)
    code = code_rev("compose")
    pieces = stamp(comp, plan(comp), work, code)
    todo = [p for p in pieces if p.path is None]
    for p in todo:
        p.path = (shotstore.clip(work, p.name, shotstore.next_version(work, p.name)) if p.kind == "body" else
                  os.path.join(shotstore.cuts_dir(work), f"{p.name}.{p.hash}.mkv"))
    comp.prime()
    t0 = time.time()
    done = _run_pieces(comp, todo, int(shotstore.cfg().get("workers", 4)), log) if todo else {}
    sec_pieces = time.time() - t0
    for p in pieces:
        if p.kind == "body":
            v, job = os.path.basename(p.path)[:-4], job_id(comp.segs[p.windows[0][0]])
            if p.name in done:
                shotstore.commit(work, p.name, v, p.hash, done[p.name][1], code, job=job)
            else:
                shotstore.use(work, p.name, v, job=job)
    keep = {os.path.basename(p.path)[:-4] for p in pieces if p.kind == "cut"}
    cd = shotstore.cuts_dir(work)
    for f in os.listdir(cd) if os.path.isdir(cd) else []:      # chuyển cảnh cũ không còn dùng
        if f.rsplit(".", 1)[0] not in keep:
            os.remove(os.path.join(cd, f))
    jp = os.path.join(shotstore.root(work), "_join.json")
    key = _h([[p.hash for p in pieces], encode.video_args("master", FPS)])
    t1 = time.time()
    fresh = os.path.exists(out_video) and (load_json(jp, {}) or {}).get("hash") == key
    if not fresh:
        join(pieces, out_video)
        os.makedirs(shotstore.root(work), exist_ok=True)
        save_json(jp, {"hash": key, "pieces": [{"name": p.name, "hash": p.hash, "frames": p.frames,
                                                "inputs": inputs_of(comp, p, code)} for p in pieces]})
    _caption_report(comp)
    log(f"  · ghép {len(todo)}/{len(pieces)} đoạn ({sec_pieces:.1f}s: "
        f"{', '.join(p.name for p in todo[:8]) or 'không đoạn nào đổi'}{'…' if len(todo) > 8 else ''}) · "
        + ("bản nối giữ nguyên" if fresh else f"nối + encode {time.time() - t1:.1f}s"))
    kinds = {}
    for s in comp.segs:
        kinds[s.kind] = kinds.get(s.kind, 0) + 1
    return {"kinds": kinds, "samples": _collect(comp, pieces), "first_frame": comp.first_clean, "stills": [],
            "redone": sorted({comp.segs[k].sid for p in todo for k, _, _ in p.windows}), "pieces": len(pieces),
            "built": [p.name for p in todo]}
