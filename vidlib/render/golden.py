"""PHẦN F5 — bộ video mẫu chống thụt lùi: `python scripts/visual_regression.py --golden [--update] [--cases=a,b]`.

4 storyboard mẫu của KIỂM A–E nằm ở tests/fixtures/golden/<tên>.json. Mỗi lần chạy: render bản nháp (cùng đường F2:
540×960, vật liệu thật, không nhoè/mô phỏng/path tracer) → đo frame_fill, shot_match (từng shot), static_share,
dead_air, lightcheck → so với tests/fixtures/golden/baselines.json theo ngưỡng lệch. Không commit video; chỉ số đo và
một khung hook nhỏ (270×480 JPEG ≤ 200 KB) để soi bằng mắt + so SSIM.
"""
import copy
import json
import os
import shutil
import subprocess

from ..core.common import ROOT

GOLDEN_DIR = os.path.join(ROOT, "tests", "fixtures", "golden")
BASELINES = os.path.join(GOLDEN_DIR, "baselines.json")
CASES = ("side_stitch", "honeybees", "hex_pencil_part_c", "soap_film_part_e")
TOLERANCE = {
    "void_ratio": 0.06, "hero_area": 0.06, "static_share": 0.06, "dead_air_share": 0.05, "bg_luma_median": 12.0,
    "hero_bg_contrast": 12.0, "shot_match_score": 0.10, "hook_ssim_min": 0.80,
}
MAX_FRAME_BYTES = 200 * 1024


def load_case(name):
    with open(os.path.join(GOLDEN_DIR, f"{name}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def measure(name, log=print, render_fn=None):
    """Render bản nháp của một mẫu → số đo + đường dẫn khung hook (trong thư mục tạm projects/_tmp_golden_<tên>)."""
    from ..pipeline import preview_gate  # noqa: PLC0415
    from ..plan import storyboard  # noqa: PLC0415
    from ..qa import lightcheck  # noqa: PLC0415
    from ..qa.checks import shot_match, static_share  # noqa: PLC0415
    sb = load_case(name)
    csb = storyboard.normalize(copy.deepcopy(sb))
    proj = os.path.join(ROOT, "projects", f"_tmp_golden_{name}")
    os.makedirs(proj, exist_ok=True)
    try:
        pv = preview_gate.render_preview(proj, csb, csb.get("style") or "cinema3d-night",
                                         os.path.join(proj, "work", "preview"), log=lambda *_a: None, render_fn=render_fn)
        video, segs = pv["video"], pv["segments"]
        if not video:
            raise RuntimeError(f"{name}: không có shot code nào để render nháp")
        lc = lightcheck.measure_video(video, style=csb.get("style"), segments=segs) or {}
        frames = shot_match.frames_from_video(video, segs, os.path.join(proj, "sm"), fps=preview_gate.FPS)
        rows = shot_match.score_shots(csb, frames)
        ss = static_share.measure_video(video, sample_fps=4.0, dead_air_sec=1.5)
        hook = os.path.join(proj, "hook.jpg")
        if segs:
            t = (segs[0]["start_f"] + segs[0]["n"] * 0.5) / preview_gate.FPS
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                            "-vf", "scale=270:480", "-q:v", "4", hook], check=False)
        m = {
            "shots": [s["sid"] for s in segs],
            "void_ratio": lc.get("void_ratio"), "hero_area": lc.get("hero_area"),
            "bg_luma_median": lc.get("bg_luma_median"), "hero_bg_contrast": lc.get("hero_bg_contrast"),
            "static_share": round(float(ss.get("static_share") or 0), 4),
            "dead_air_share": round(float(ss.get("dead_air_share") or 0), 4),
            "shot_match": {r["sid"]: {"score": r["score"], "level": r["level"],
                                      "hits": [h["what"] for h in r["hits"]]} for r in rows},
        }
        hook_bytes = None
        if os.path.exists(hook):
            with open(hook, "rb") as fh:
                hook_bytes = fh.read()
        return m, hook_bytes
    finally:
        shutil.rmtree(proj, ignore_errors=True)


def _ssim(a_bytes, b_path):
    import cv2  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415

    from . import visreg  # noqa: PLC0415
    a = cv2.imdecode(np.frombuffer(a_bytes, np.uint8), cv2.IMREAD_COLOR)
    b = cv2.imread(b_path, cv2.IMREAD_COLOR)
    if a is None or b is None:
        return None
    return float(visreg.ssim(cv2.resize(a, visreg.SIZE), cv2.resize(b, visreg.SIZE)))


def compare(base, cur, tol=None, hook_ssim=None):
    """Lệch so với chuẩn → danh sách mô tả tiếng Việt (rỗng = đạt)."""
    tol = {**TOLERANCE, **(tol or {})}
    out = []
    if base.get("shots") != cur.get("shots"):
        out.append(f"danh sách shot đổi: {base.get('shots')} → {cur.get('shots')}")
    for k in ("void_ratio", "hero_area", "static_share", "dead_air_share", "bg_luma_median", "hero_bg_contrast"):
        a, b = base.get(k), cur.get(k)
        if a is None or b is None:
            if a != b:
                out.append(f"{k}: {a} → {b}")
            continue
        if abs(float(b) - float(a)) > tol[k]:
            out.append(f"{k}: {a} → {b} (lệch {abs(float(b) - float(a)):.3f} > {tol[k]})")
    for sid, bs in (base.get("shot_match") or {}).items():
        cs = (cur.get("shot_match") or {}).get(sid)
        if not cs:
            out.append(f"shot_match {sid}: mất shot")
            continue
        if abs(cs["score"] - bs["score"]) > tol["shot_match_score"]:
            out.append(f"shot_match {sid}: điểm {bs['score']} → {cs['score']}")
        if cs["level"] != bs["level"] and "red" in (cs["level"], bs["level"]):
            out.append(f"shot_match {sid}: mức {bs['level']} → {cs['level']}")
        if sorted(cs["hits"]) != sorted(bs["hits"]):
            out.append(f"shot_match {sid}: thứ cấm {bs['hits']} → {cs['hits']}")
    if hook_ssim is not None and hook_ssim < tol["hook_ssim_min"]:
        out.append(f"khung hook SSIM {hook_ssim:.3f} < {tol['hook_ssim_min']}")
    return out


def run(update=False, cases=None, log=print, render_fn=None):
    """Chạy cả bộ; update=True ghi chuẩn mới (sau khi đã soi khung bằng mắt). Trả [{case, ok, issues}]."""
    base_all = {}
    if os.path.exists(BASELINES):
        with open(BASELINES, encoding="utf-8") as fh:
            base_all = json.load(fh)
    rows = []
    for name in cases or CASES:
        cur, hook = measure(name, log=log, render_fn=render_fn)
        frame_path = os.path.join(GOLDEN_DIR, "frames", f"{name}_hook.jpg")
        if update:
            base_all[name] = cur
            if hook and len(hook) <= MAX_FRAME_BYTES:
                os.makedirs(os.path.dirname(frame_path), exist_ok=True)
                with open(frame_path, "wb") as fh:
                    fh.write(hook)
            rows.append({"case": name, "ok": True, "issues": [], "updated": True})
            log(f"  ↻ {name}: ghi chuẩn mới ({len(cur['shots'])} shot)")
            continue
        base = base_all.get(name)
        if not base:
            rows.append({"case": name, "ok": False, "issues": ["chưa có chuẩn — chạy --golden --update sau khi soi"]})
        else:
            ss = _ssim(hook, frame_path) if hook and os.path.exists(frame_path) else None
            issues = compare(base, cur, hook_ssim=ss)
            rows.append({"case": name, "ok": not issues, "issues": issues, "hook_ssim": ss})
        r = rows[-1]
        log(f"  {'OK  ' if r['ok'] else 'LỆCH'} {name}" + ("" if r["ok"] else ": " + "; ".join(r["issues"])))
    if update:
        with open(BASELINES, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({k: base_all[k] for k in sorted(base_all)}, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
    return rows
