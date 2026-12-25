"""PHẦN U3/U4/U6 — lệnh làm việc theo từng shot: dirty (shot nào phải làm lại, vì sao) · redo (chỉ làm lại vài shot) ·
shot (xem/duyệt/ghi lỗi) · nháp nửa độ phân giải."""
import argparse
import os
import shutil
import subprocess
import tempfile
import time

from ..common import ROOT, StudioError, ffbin, load_json, save_json, save_text
from ..render import coderender, codeshot, shotcomp, shotdeps, shotstore
from .helpers import Stop, code_rev, project_for
from .run import Run

INPUTS = "_inputs.json"
WHY = {"src": "khung nguồn đổi", "text": "chữ text_fx đổi", "objects": "vật neo chữ đổi", "captions": "phụ đề đổi",
       "cite": "chip nguồn đổi", "look": "màu chung / cấu hình encode đổi", "in": "chuyển cảnh vào đổi",
       "out": "chuyển cảnh ra đổi", "loop": "cầu nối về đầu video đổi", "cam": "camera ảo đổi", "n": "số khung đổi",
       "at": "vị trí cắt đoạn đổi", "outro": "thẻ kết đổi", "code": "mã ghép hình đổi"}


def _project(slug):
    proj, _, new = project_for(slug)
    if new or not os.path.exists(os.path.join(proj, "storyboard.json")):
        raise StudioError(f"Không có dự án '{slug}' (hoặc chưa có storyboard.json).")
    return proj, os.path.join(proj, "work")


def record_inputs(run):
    """Gọi sau khi dựng: nhớ lời đọc + mốc âm thanh của bản này để lần sau `dirty` so được."""
    save_json(os.path.join(shotstore.root(run.work), INPUTS),
              {"vo": {s["id"]: s.get("vo") or "" for s in run.csb["shots"]},
               "sfx": [[x["t"], x["name"]] for x in (getattr(run, "mix", None) or {}).get("sfx") or []]})


class _Sim(Run):
    """Chạy các bước lập kế hoạch trong bản sao tạm: không gọi giọng đọc, không mở trình duyệt, không đụng dự án thật."""

    real_work = ""

    def _code_meta(self, sid, job, browser=None):
        return load_json(os.path.join(self.real_work, "code", sid, "meta.json"), {}) or {}


def _copy_small(proj, dst):
    os.makedirs(os.path.join(dst, "work", "code"), exist_ok=True)
    for f in os.listdir(proj):
        p = os.path.join(proj, f)
        if os.path.isfile(p):
            shutil.copy2(p, dst)
        elif f in ("audio", "clips", "refs", "frames"):
            shutil.copytree(p, os.path.join(dst, f))
    work = os.path.join(proj, "work")
    for f in os.listdir(work) if os.path.isdir(work) else []:
        p = os.path.join(work, f)
        if os.path.isfile(p) and f.endswith(".json") and f != "state.json":
            shutil.copy2(p, os.path.join(dst, "work"))
        elif f == "ingest":
            shutil.copytree(p, os.path.join(dst, "work", f))


def _diff(a, b, path="", out=None):
    """Đường dẫn các giá trị khác nhau giữa hai job (vd params.labels[0].text)."""
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            _diff(a.get(k), b.get(k), f"{path}.{k}" if path else str(k), out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _diff(x, y, f"{path}[{i}]", out)
    elif a != b:
        out.append(path)
    return out


def _why_render(old_job, job, old_deps, deps):
    why = [f"file {f} đổi" for f in shotdeps.changed_files(old_deps, deps)] if old_deps else []
    if old_job:
        if old_job.get("frames") != job.get("frames"):
            why.append(f"thời lượng {old_job.get('frames')} → {job.get('frames')} khung")
        keys = [p for p in _diff(old_job, job) if p not in ("engine_rev", "frames")]
        if keys:
            why.append("đổi " + ", ".join(keys[:4]) + (f" (+{len(keys) - 4})" if len(keys) > 4 else ""))
    return why or ["job đổi"]


def analyse(slug):
    """→ {shots: {sid: {render, compose, why, pinned, status}}, cuts: [...], vo_changed, all_compose}. Không ghi gì vào
    dự án thật và không bao giờ gọi giọng đọc."""
    from . import helpers  # noqa: PLC0415,F401
    proj, work = _project(slug)
    tmp = tempfile.mkdtemp(prefix="fwd_dirty_")
    try:
        dst = os.path.join(tmp, os.path.basename(proj))
        os.makedirs(dst)
        _copy_small(proj, dst)
        saved = load_json(os.path.join(shotstore.root(work), INPUTS), {}) or {}
        sb = load_json(os.path.join(dst, "storyboard.json"))
        vo_changed = []
        for s in sb.get("shots") or []:                        # lời mới chưa có giọng → tính phần hình theo lời đã đọc
            was = (saved.get("vo") or {}).get(s.get("id"))
            if was is not None and (s.get("vo") or "").strip() != was.strip():
                vo_changed.append(s["id"])
                s["vo"] = was
        save_json(os.path.join(dst, "storyboard.json"), sb)
        r = _Sim(dst, yes=True, no_open=True, look_ok=True, log=lambda _m: None)
        r.real_work = work
        try:
            for step in (r.s_idea, r.s_storyboard, r.s_prompts, lambda: r.s_page(quiet=True), r.s_clips, r.s_ingest,
                         r.s_trim, r.s_assemble, r.s_text):
                step()
        except Stop as e:
            bad = "; ".join(f"{i.get('where')}: {i.get('msg')}" for i in getattr(r, "issues", None) or []
                            if i.get("level") == "error")
            raise StudioError(f"Chưa so được: storyboard đang bị chặn ở bước {e.stage} — {bad[:600] or e}") from e
        held, shots, keep = shotstore.pins(work), {}, {}
        old_deps = (load_json(shotdeps.path_of(work), {}) or {}).get("shots") or {}
        new_deps = (load_json(shotdeps.path_of(r.work), {}) or {}).get("shots") or {}
        seg_n = {s["sid"]: s["n"] for s in r.tl["segments"]}
        for sid, jp in r.code_jobs.items():
            job, fdir = load_json(jp), codeshot.frames_dir(proj, sid)
            real = load_json(os.path.join(fdir, "_job.json"), {})
            old_hash = shotdeps.job_mark(fdir)
            h = coderender.job_hash(job)
            if sid in held:
                h_old = coderender.job_hash({**job, "engine_rev": held[sid]["engine_rev"]})
                h = h_old if h_old == old_hash else h
            full = all(os.path.exists(os.path.join(fdir, f"f{f:04d}.jpg")) for f in range(seg_n[sid]))
            why = []
            if old_hash is None:
                why = ["chưa có khung nào"]
            elif h != old_hash:
                why = _why_render(real, job, old_deps.get(sid), new_deps.get(sid))
            elif not full:
                why = ["thiếu khung"]
            shots[sid] = {"render": bool(why), "compose": False, "why": why, "pinned": sid in held,
                          "status": shotstore.load(work, sid)["status"]}
            part = coderender.edge_frames(real, job) if why and real and h != old_hash else None
            if part is not None:
                shots[sid]["why"] = [f"shot bên cạnh đổi → chỉ {len(part)} khung lúc máy bay qua"]
            keep[sid] = [f for f in range(seg_n[sid]) if not why or (part is not None and f not in part)]
        cuts = _compose_state(r, work, shots, saved, proj, keep)
        return {"proj": proj, "shots": shots, "cuts": cuts, "vo_changed": vo_changed}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def _compose_state(r, work, shots, saved, proj, keep):
    """Đoạn ghép nào phải dựng lại. `keep`: khung cũ còn dùng được của từng shot; khung sẽ vẽ lại coi như nội dung mới."""
    from .. import vcam  # noqa: PLC0415
    from ..render import composer  # noqa: PLC0415
    r.cams = vcam.plan(r.tl, r.csb, [tuple(x) for x in saved.get("sfx") or []], r.directions())
    layer, cap = r.compose_layers(code_dir_of=os.path.dirname(work))
    comp = composer.Composer(r.proj, r.csb, r.tl, layer, r.trims, r.ingested, r.cams, cap, code_dir_of=proj)
    for s in comp.segs:
        if s.src[0] == "frames":                               # khung bẩn không tính theo nội dung cũ
            s.src = (*s.src, frozenset(range(s.n)) - frozenset(keep.get(s.sid, ())))
    code = code_rev("compose")
    pieces = shotcomp.stamp(comp, shotcomp.plan(comp), work, code)
    old = {p["name"]: p for p in (load_json(os.path.join(shotstore.root(work), "_join.json"), {}) or {}).get("pieces") or []}
    cuts = []
    for p in pieces:
        if p.path:
            continue
        was, now = (old.get(p.name) or {}).get("inputs") or {}, shotcomp.inputs_of(comp, p, code)
        keys = [k for k in now if was.get(k) != now[k]] if was else []
        why = [WHY.get(k, k) for k in keys] or ["chưa có clip"]
        if p.kind == "cut":
            cuts.append({"name": p.name, "why": why})
        else:
            st = shots.setdefault(p.name, {"render": False, "why": [], "pinned": False,
                                           "status": shotstore.load(work, p.name)["status"]})
            st["compose"] = True
            if not st["render"]:
                st["why"] = why
    return cuts


def cmd_dirty(argv, log=print):
    ap = argparse.ArgumentParser(prog="studio.py dirty", description="Shot nào phải làm lại và vì sao")
    ap.add_argument("slug")
    a = ap.parse_args(argv)
    t0 = time.time()
    res = analyse(a.slug)
    ren = [k for k, v in res["shots"].items() if v["render"]]
    com = [k for k, v in res["shots"].items() if v["compose"] and not v["render"]]
    for sid, v in res["shots"].items():
        what = "vẽ lại + ghép lại" if v["render"] else "chỉ ghép lại" if v["compose"] else "giữ nguyên"
        tag = (" · ghim mã cũ" if v["pinned"] else "") + ("" if v["status"] == "draft" else f" · {v['status']}")
        log(f"  {'●' if v['render'] else '○' if v['compose'] else '·'} {sid:<6} {what:<18}{'; '.join(v['why'][:4])}{tag}")
    for c in res["cuts"]:
        log(f"  ○ {c['name']:<14} đoạn chuyển cảnh: {', '.join(c['why'][:3])}")
    if res["vo_changed"]:
        log(f"  ⚠ lời đọc đã sửa ở {', '.join(res['vo_changed'])}: phải tạo lại giọng, thời lượng các shot này có thể đổi")
    log(f"Tổng: {len(ren)} shot vẽ lại · {len(com)} shot chỉ ghép lại · {len(res['cuts'])} chuyển cảnh · "
        f"{len(res['shots']) - len(ren) - len(com)} giữ nguyên ({time.time() - t0:.1f}s)")
    return 0


def _frames_arg(spec, n):
    if not spec:
        return list(range(n))
    out = [f for f in coderender.parse_frames(spec) if 0 <= f < n]
    if not out:
        raise StudioError(f"--frames {spec}: shot này chỉ có khung 0–{n - 1}.")
    return out


def cmd_redo(argv, log=print):
    ap = argparse.ArgumentParser(prog="studio.py redo", description="Chỉ làm lại các shot nêu tên rồi nối lại bản cuối")
    ap.add_argument("slug")
    ap.add_argument("shots", nargs="+", help="vd C05 C07")
    ap.add_argument("--frames", default=None, help="chỉ vẽ lại khoảng khung, vd 30-60 (đếm từ đầu shot)")
    ap.add_argument("--draft", action="store_true", help="chỉ dựng nháp 540×960 để xem, không đụng bản cuối")
    ap.add_argument("--keep-others", action="store_true", help="các shot khác giữ bản dựng bằng mã cũ (ghim)")
    ap.add_argument("--accept-qa", action="store_true")
    a = ap.parse_args(argv)
    proj, work = _project(a.slug)
    want = [x.upper() for x in a.shots]
    have = {d for d in os.listdir(os.path.join(work, "code"))} if os.path.isdir(os.path.join(work, "code")) else set()
    ids = {s["id"] for s in load_json(os.path.join(proj, "storyboard.json"))["shots"]} | {"OUTRO"}
    bad = [x for x in want if x not in ids]
    if bad:
        raise StudioError(f"Không có shot {', '.join(bad)} (có: {', '.join(sorted(ids))}).")
    if a.draft:
        return draft(a.slug, want, log=log)
    if not shotcomp.enabled(load_json(os.path.join(proj, "storyboard.json"))):
        raise StudioError("`redo` cần cờ shot_cache (brand/motion_system.json). Tạm dùng: studio.py rerender <slug> <SID>.")
    if a.keep_others:
        rev = code_rev("compose")
        done = [sid for sid in sorted(have - set(want)) if _pin_now(proj, work, sid, rev)]
        log(f"  ⚠ ghim {len(done)} shot ở bản dựng hiện có: {', '.join(done)}")
    for sid in want:
        shotstore.unpin(work, sid)
        d = codeshot.frames_dir(proj, sid)
        n = int((load_json(os.path.join(codeshot.code_dir(proj, sid), "job.json"), {}) or {}).get("frames") or 0)
        gone = 0
        for f in _frames_arg(a.frames, n) if n else []:
            p = os.path.join(d, f"f{f:04d}.jpg")
            if os.path.exists(p):
                os.remove(p)
                gone += 1
        os.makedirs(d, exist_ok=True)
        log(f"▶ redo {sid}: bỏ {gone}/{n} khung cũ")
    return Run(a.slug, frm="code", yes=True, no_open=True, look_ok=True, accept_qa=a.accept_qa, log=log).run()


def _pin_now(proj, work, sid, rev):
    job = load_json(os.path.join(codeshot.frames_dir(proj, sid), "_job.json"), {})
    rec = shotstore.load(work, sid)
    ver = next((v for v in rec["versions"] if v["v"] == rec["current"]), None)
    if not job or not job.get("engine_rev"):
        return False
    if not rec.get("pinned"):
        shotstore.pin(work, sid, job["engine_rev"], (ver or {}).get("compose_rev") or rev)
    return True


# ------------------------------------------------------------------------------------------------ U6: nháp từng shot
def draft(slug, sids, log=print):
    """Nháp nửa độ phân giải, mỗi 2 khung lấy 1, không nhoè chuyển động. Khung nháp nằm riêng ở work/code_draft/."""
    from engines import adapter  # noqa: PLC0415
    from .preview_gate import make_draft_job  # noqa: PLC0415
    proj, work = _project(slug)
    c = shotstore.cfg().get("draft") or {}
    size, step = c.get("size") or [540, 960], max(1, int(c.get("frame_step") or 2))
    r = Run(slug, yes=True, no_open=True, look_ok=True, log=lambda _m: None)
    for fn in (r.s_idea, r.s_storyboard, r.s_prompts, lambda: r.s_page(quiet=True), r.s_clips, r.s_ingest, r.s_trim,
               r.s_voice, r.s_assemble, r.s_text):
        fn()
    for sid in sids:
        if sid not in r.code_jobs:
            raise StudioError(f"{sid} không phải shot code, không có bản nháp.")
        t0, job = time.time(), make_draft_job(load_json(r.code_jobs[sid]), size)
        d = os.path.join(work, "code_draft", sid)
        os.makedirs(d, exist_ok=True)
        jp, fd = os.path.join(d, "job.json"), os.path.join(d, "frames")
        save_json(jp, job)
        fr = list(range(0, int(job["frames"]), step))
        adapter.get(job.get("engine") or "three").render(jp, fd, fr, log=lambda *_a: None)
        out = os.path.join(shotstore.shot_dir(work, sid), "draft.mp4")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        lst = os.path.join(d, "list.txt")
        save_text(lst, "".join(f"file 'frames/f{f:04d}.jpg'\nduration {step / 30:.5f}\n" for f in fr))
        subprocess.run([ffbin("ffmpeg"), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-r", "30", "-c:v",
                        "libx264", "-crf", "23", "-pix_fmt", "yuv420p", out], check=True)
        shotstore.mark(work, sid, status="draft")
        log(f"  ◐ {sid}: nháp {len(fr)} khung · {time.time() - t0:.1f}s · {os.path.relpath(out, ROOT)}")
    log(f"Xem xong thì duyệt: python studio.py shot {slug} {' '.join(sids)} --approve")
    return 0


def cmd_shot(argv, log=print):
    ap = argparse.ArgumentParser(prog="studio.py shot", description="Trạng thái, duyệt và ghi lỗi theo shot")
    ap.add_argument("slug")
    ap.add_argument("shots", nargs="*")
    ap.add_argument("--approve", action="store_true")
    ap.add_argument("--fix", metavar="LỖI", default=None, help="ghi lỗi và chuyển sang needs_fix")
    ap.add_argument("--unpin", action="store_true", help="bỏ ghim mã cũ (lần dựng sau sẽ vẽ lại bằng mã mới)")
    a = ap.parse_args(argv)
    proj, work = _project(a.slug)
    ids = [s["id"] for s in load_json(os.path.join(proj, "storyboard.json"))["shots"]] + ["OUTRO"]
    want = [x.upper() for x in a.shots] or ids
    bad = [x for x in want if x not in ids]
    if bad:
        raise StudioError(f"Không có shot {', '.join(bad)}.")
    if a.fix is not None and not a.shots:
        raise StudioError("--fix cần tên shot, vd: studio.py shot <slug> C05 --fix \"nhãn đè lên mặt\"")
    def job_of(sid):                                           # duyệt đúng nội dung đang có trong job.json
        j = load_json(os.path.join(codeshot.code_dir(proj, sid), "job.json"), {})
        return coderender.job_hash(j) if j else None

    for sid in want:
        if a.unpin and shotstore.unpin(work, sid):
            log(f"  {sid}: đã bỏ ghim")
        rec = (shotstore.mark(work, sid, status="needs_fix", note=a.fix) if a.fix is not None else
               shotstore.mark(work, sid, status="approved", job=job_of(sid)) if a.approve else shotstore.load(work, sid))
        if a.shots or rec["versions"]:
            last = f" · lỗi: {rec['notes'][-1]['text']}" if rec["notes"] and rec["status"] == "needs_fix" else ""
            log(f"  {sid:<6} {rec['status']:<10} {rec['current'] or 'chưa có clip'}"
                f" ({len(rec['versions'])} bản){' · ghim mã cũ' if rec.get('pinned') else ''}{last}")
    return 0


COMMANDS = {"dirty": cmd_dirty, "redo": cmd_redo, "shot": cmd_shot}
