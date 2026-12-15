"""PHẦN F2 (cờ `preview_first`) — xem nháp trước, render đủ sau.

Render bản nháp nhỏ (540×960, vật liệu thật, không motion blur / mô phỏng / path tracer, mỗi 2 frame lấy 1)
cho mọi shot code → ghép work/preview/preview.mp4 → chạy QA hình: frame_fill + hook_frame_fill, shot_match, static_share,
dead_air, verb_motion, beat_coverage. Có ĐỎ → dừng, in rõ shot lỗi; chỉ render đủ khi hết ĐỎ hoặc chủ kênh `--force`.
Khi chưa có giọng đọc, mốc từ (`at: {word}`) được căn tạm bằng cách rải đều các từ của câu đọc trên thời lượng shot.
"""
import copy
import json
import os
import shutil
import subprocess
import time

from ..core.common import ROOT

FPS = 30
_HEAVY_JOB_KEYS = ("shutter_blur", "motion_blur_subframes", "sim_kinds", "sim_fx", "sim_reuse_bake", "pathtrace",
                   "pathtrace_module", "pathtrace_denoise", "pathtrace_tiles")
_HEAVY_PARAM_KEYS = ("shutter_blur", "sim_fx", "pathtrace", "pathtrace_shot")


def _ms():
    with open(os.path.join(ROOT, "brand", "motion_system.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _cfg():
    ms = _ms()
    pv = dict(ms.get("preview") or {})
    return {"size": pv.get("size") or [540, 960], "step": int(pv.get("frame_step") or 2)}


def draft_marks(shot, dur):
    """Mốc từ tạm (chưa có VO): rải đều các từ của câu đọc trên thời lượng shot, tương đối theo shot."""
    words = [w for w in str(shot.get("vo") or "").split() if w.strip()]
    if not words:
        return []
    span = max(0.3, float(dur)) / len(words)
    return [{"w": w.strip(".,!?;:\"'()"), "start": round(i * span, 3), "end": round((i + 0.85) * span, 3)}
            for i, w in enumerate(words)]


def make_draft_job(job, size=(540, 960)):
    """Job đầy đủ → job nháp: cỡ nhỏ, vật liệu thật, bỏ nhoè/mô phỏng/path tracer. Trả bản sao."""
    j = copy.deepcopy(job)
    j["width"], j["height"] = int(size[0]), int(size[1])
    # Không bật JOB.animatic: vật liệu phẳng Lambert xoá mất đúng lỗi cần bắt (cửa sổ phát sáng, cơ quan xray trong suốt —
    # đã thử ở KIỂM F). Bản nháp giữ vật liệu thật; rẻ nhờ cỡ 540×960 (270×480 làm vạch mảnh răng cưa),
    # bỏ nhoè/mô phỏng/path tracer và mỗi 2 frame lấy 1.
    j["preview_draft"] = True
    for k in _HEAVY_JOB_KEYS:
        j.pop(k, None)
    prm = j.get("params") or {}
    for k in _HEAVY_PARAM_KEYS:
        prm.pop(k, None)
    return j


def shot_frames(csb):
    return {s["id"]: max(1, int(round(float(s.get("target_sec") or 3.0) * FPS)))
            for s in (csb or {}).get("shots") or [] if isinstance(s, dict) and s.get("id")}


def render_preview(proj, csb, style, out_dir, log=print, render_fn=None):
    """Render bản nháp → {video, segments, skipped, frames_dir, sec}. `render_fn(jp, fdir, frames)` thay engine khi test."""
    from engines import adapter  # noqa: PLC0415

    from ..render import codeshot  # noqa: PLC0415
    cfg = _cfg()
    step = max(1, cfg["step"])
    os.makedirs(out_dir, exist_ok=True)
    tmp_proj = os.path.join(out_dir, "_proj")
    segs, skipped, t0 = [], [], time.time()
    seq = os.path.join(out_dir, "seq")
    shutil.rmtree(seq, ignore_errors=True)
    os.makedirs(seq, exist_ok=True)
    k_out = 0
    nf = shot_frames(csb)
    try:
        for sh in csb.get("shots") or []:
            sid = sh.get("id")
            if not codeshot.is_3d(sh):                       # shot clip ngoài (Flow…) không có bản nháp code
                skipped.append(sid)
                continue
            n = nf[sid]
            jp = codeshot.job_for(tmp_proj, csb, sh, n, style, vo=draft_marks(sh, n / FPS))
            with open(jp, encoding="utf-8") as fh:
                job = make_draft_job(json.load(fh), cfg["size"])
            with open(jp, "w", encoding="utf-8") as fh:
                json.dump(job, fh)
            fdir = os.path.join(out_dir, "frames", sid)
            frames = list(range(0, n, step))
            if render_fn:
                render_fn(jp, fdir, frames)
            else:
                eng = adapter.get(sh["code"].get("engine") or job.get("engine") or "three")
                eng.render(jp, fdir, frames, log=lambda *_a: None)
            start = k_out
            for f in frames:
                src = os.path.join(fdir, f"f{f:04d}.jpg")
                if not os.path.exists(src):
                    src = os.path.join(fdir, f"f{f:04d}.png")
                if os.path.exists(src):
                    for _r in range(step):
                        dst = os.path.join(seq, f"s{k_out:06d}.jpg")
                        if src.endswith(".jpg"):
                            shutil.copyfile(src, dst)
                        else:
                            from PIL import Image  # noqa: PLC0415
                            Image.open(src).convert("RGB").save(dst, quality=90)
                        k_out += 1
            segs.append({"sid": sid, "start_f": start, "n": k_out - start, "dur": (k_out - start) / FPS})
            log(f"  · nháp {sid}: {len(frames)} frame ({cfg['size'][0]}×{cfg['size'][1]})")
    finally:
        shutil.rmtree(tmp_proj, ignore_errors=True)
    video = os.path.join(out_dir, "preview.mp4")
    if k_out:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(seq, "s%06d.jpg"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", video], check=True)
    shutil.rmtree(seq, ignore_errors=True)
    return {"video": video if k_out else None, "segments": segs, "skipped": skipped,
            "frames_dir": os.path.join(out_dir, "frames"), "sec": round(time.time() - t0, 2)}


def run_preview_qa(csb, pv, manifest=None, work_dir=None, style=None):
    """QA hình trên bản nháp → danh sách Check (mức đã xếp theo cổng chặn)."""
    from ..plan.beat_director import check_beat_coverage, check_dead_air_visual  # noqa: PLC0415
    from ..qa import lightcheck, qagate  # noqa: PLC0415
    from ..qa.checks import shot_match  # noqa: PLC0415
    from ..qa.checks.static_share import check_static_share  # noqa: PLC0415
    from ..qa.checks.verb_motion import check_verb_motion  # noqa: PLC0415
    from ..qa.runner import to_checks  # noqa: PLC0415
    video, segs = pv.get("video"), pv.get("segments") or []
    items = []
    if video:
        lc = lightcheck.measure_video(video, style=style, segments=segs)
        if lc:
            items.append(lightcheck.frame_fill_check(lc))
            ms = _ms()
            vfa_on = bool(csb.get("visual_fix_a") or ms.get("visual_fix_a", False))   # cùng luật với cổng QA cuối
            items.append(lightcheck.hook_frame_fill_check(lc, csb=csb, blocking=vfa_on))
        frames = shot_match.frames_from_video(video, segs, os.path.join(work_dir or pv["frames_dir"], "shot_match"),
                                              fps=FPS)
        items.append(shot_match.check_shot_match(csb, frames, manifest, work_dir=work_dir))
        items.append(check_static_share(video))
        items.append(check_dead_air_visual(video))
    items.append(check_verb_motion(csb))
    items.append(check_beat_coverage(csb))
    return to_checks(items, qagate.level)


def gate(proj, csb, style="cinema3d-night", manifest=None, force=False, log=print, render_fn=None):
    """Bản nháp + QA. Trả {ok, reds, rows, preview} — ok=False khi có ĐỎ và không --force."""
    work = os.path.join(proj, "work", "preview")
    pv = render_preview(proj, csb, style, work, log=log, render_fn=render_fn)
    checks = run_preview_qa(csb, pv, manifest=manifest, work_dir=work, style=style)
    rows = [c.to_row() for c in checks]
    reds = [r for r in rows if r["level"] == "red"]
    res = {"ok": not reds or bool(force), "forced": bool(reds and force), "reds": reds, "rows": rows,
           "preview": {k: v for k, v in pv.items() if k != "frames_dir"}}
    with open(os.path.join(work, "preview_qa.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)
    log(f"Bản nháp: {len(pv['segments'])} shot code · {pv['sec']} s render"
        + (f" · bỏ qua {len(pv['skipped'])} shot không phải code ({', '.join(pv['skipped'])})" if pv["skipped"] else ""))
    for r in rows:
        mark = {"red": "⛔", "yellow": "⚠", "green": "✔"}[r["level"]]
        log(f"  {mark} {r['label']}: {r['value']}")
    if reds and not force:
        log("⛔ Bản nháp có ĐỎ — DỪNG, chưa render đủ. Sửa storyboard rồi chạy lại, hoặc thêm --force để vẫn render.")
    elif reds:
        log("⚠ Bản nháp có ĐỎ nhưng chủ kênh dùng --force → vẫn render đủ.")
    return res
