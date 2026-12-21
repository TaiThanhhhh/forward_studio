"""PHẦN B1 — Một lệnh từ prompt tới video: `python studio.py make "<prompt>" [--slug X] [--review] [--resume <slug>]`.

Chuỗi bước:
  1. Ý tưởng → lời đọc (hoặc đọc storyboard/vo có sẵn trong dự án).
  2. Manifest (B2): lập `projects/<slug>/manifest.json` từ lời đọc.
  3. Resolver (B6): chọn cách dựng 7 bước cố định, ghi vào `manifest.build`.
  4. Sheet (B9): dựng `qa/manifest/<slug>.jpg`. Nếu `--review` hoặc `manifest_review: true` → dừng cho chủ kênh sửa.
  5. Storyboard + Render: biên dịch ref từ manifest (B9) rồi chạy pipeline video (hoặc chuẩn bị xong nếu chưa render).
Cuối mỗi bước in đúng 1 dòng tiếng Việt tóm tắt số lượng nhân vật/vật/nơi chốn, dùng lại kho, dựng mới, giấy cắt dự phòng.
"""

import os
import re

from ..common import ROOT, load_json, save_json, slugify
from ..plan import asset_resolve, manifest as manifest_mod, manifest_compile


def _motion_flags():
    return load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}


def _default_vo_lines_for_prompt(prompt):
    """Sinh khung lời đọc sơ bộ bằng tiếng Anh từ prompt khi chưa có storyboard.json (chế độ không cần API)."""
    p = str(prompt or "").strip()
    low = p.lower()
    if "side stitch" in low or ("runner" in low and "stitch" in low):
        return [
            "Why do runners suddenly get a sharp side stitch mid-run?",
            "A runner sprints along a park track holding a water bottle.",
            "Even a horseback rider bouncing on a horse can feel the exact same pain.",
            "Your lungs inflate hard while your diaphragm pumps up and down.",
            "Water sloshing inside your stomach tugs downward on every stride.",
            "Two layers of peritoneum rub together and trigger that sharp stabbing pain.",
            "Slow your breath, sip less before running, and the stitch fades away.",
        ]
    if "honeybee" in low or "hexagon" in low or "bee" in low:
        return [
            "How do honeybees build perfect hexagon combs without a ruler?",
            "Inside the beehive, worker honeybees chew warm beeswax into soft rings.",
            "A beekeeper watches rows of cylindrical wax cells pack side by side.",
            "Body heat warms the wax until surface tension pulls every circle into a hexagon.",
            "Hexagons store the most honey using the least wax of any repeating shape.",
            "Nature lets physics finish what the honeybee starts.",
        ]
    q = p if p.endswith("?") else f"{p}?"
    return [
        q,
        f"Look closely at what actually happens with {p.rstrip('?')}.",
        "At first, everyone assumes the obvious explanation is right.",
        "Zoom inside and the hidden physical mechanism tells a different story.",
        "Turns out, simple physics explains the whole surprise.",
    ]


def _build_draft_storyboard_from_manifest(slug, prompt, vo_lines, man, style="cinema3d-night"):
    """Lập storyboard cơ bản tham chiếu trực tiếp char:/obj:/loc: từ manifest đã giải."""
    chars = man.get("characters") or []
    objs = man.get("objects") or []
    locs = man.get("locations") or []
    default_loc = f"loc:{locs[0]['id']}" if locs else None
    inside_loc = next((f"loc:{lc['id']}" for lc in locs if lc.get("shell") in ("inside_body", "inside_object")), default_loc)

    shots = []
    for idx, line in enumerate(vo_lines):
        sid = f"C{idx + 1:02d}"
        low = line.lower()
        props = []
        chosen_loc = default_loc
        is_inside = False

        # Chọn cơ quan/vật nhắc trong câu VO
        for o in objs:
            oid = o["id"]
            if oid.replace("_", " ") in low or oid in low or (o.get("name") and o["name"].lower() in low):
                b = (man.get("build") or {}).get(f"obj:{oid}") or {}
                pr = {"ref": f"obj:{oid}", "id": oid, "at": [0, 0, 0]}
                if b.get("source") == "body":
                    pr["pose"] = "run" if any(w in low for w in ("run", "stride", "stitch", "slosh", "rub")) else "stand"
                    is_inside = True
                    chosen_loc = inside_loc or chosen_loc
                props.append(pr)

        # Chọn nhân vật nhắc trong câu VO (hoặc nhân vật đầu cho shot hook)
        for ci, ch in enumerate(chars):
            cid = ch["id"]
            role_tok = str(ch.get("role") or "").lower().split()
            sp = str(ch.get("species") or "").lower()
            matched = (
                cid.replace("_", " ") in low
                or sp in low
                or any(len(t) > 3 and t in low for t in role_tok)
                or (idx == 0 and ci == 0 and not props)
            )
            if matched and not is_inside:
                props.append({"ref": f"char:{cid}", "id": cid, "at": [ci * 0.9 - 0.3, 0, 0]})

        if not props:
            if objs:
                props.append({"ref": f"obj:{objs[0]['id']}", "id": objs[0]["id"], "at": [0, 0, 0]})
            elif chars:
                props.append({"ref": f"char:{chars[0]['id']}", "id": chars[0]["id"], "at": [0, 0, 0]})

        if not is_inside and locs:
            for lc in locs:
                if lc["id"].replace("_", " ") in low or lc["id"] in low:
                    chosen_loc = f"loc:{lc['id']}"
                    if lc.get("shell") in ("inside_body", "inside_object"):
                        is_inside = True
                    break

        sh = {
            "id": sid,
            "beat": "hook" if idx == 0 else ("payoff" if idx == len(vo_lines) - 1 else "escalate"),
            "vo": line,
            "target_sec": 3.5,
            "mode": "code",
            "location": chosen_loc,
            "code": {
                "engine": "three",
                "scene": "stage",
                "params": {
                    "props": props,
                    **({"inside_view": True} if is_inside else {}),
                },
            },
        }
        shots.append(sh)

    sb = {
        "topic": prompt,
        "title": prompt,
        "language": "en",
        "style": style,
        "scene_manifest": True,
        "visual_fix_a": True,
        "shots": shots,
    }
    sb = manifest_compile.compile_manifest_refs(sb, man)
    from ..plan import verb_motion  # noqa: PLC0415
    return verb_motion.apply_verb_motion(sb)


def _counts_line(step_vi, man):
    build = man.get("build") or {}
    n_c = len(man.get("characters") or [])
    n_o = len(man.get("objects") or [])
    n_l = len(man.get("locations") or [])
    reused = sum(1 for v in build.values() if v.get("source") == "registry")
    fb = sum(1 for v in build.values() if v.get("source") == "card2d_fallback")
    new_cnt = max(0, len(build) - reused - fb)
    return (
        f"[{step_vi}] {n_c} nhân vật, {n_o} vật, {n_l} nơi chốn | "
        f"dùng lại kho kênh: {reused} | dựng mới/thư viện: {new_cnt} | giấy cắt dự phòng: {fb}"
    )


def format_resolution_table(man):
    """Bảng chữ mô tả từng id → cách dựng (kho kênh / hero / body / thuộc tính / thư viện / recipe / giấy cắt)."""
    rows = []
    for ref, b in sorted((man.get("build") or {}).items()):
        src = b.get("source", "?")
        detail = b.get("type", "")
        if src == "library":
            detail = f"{b.get('model')} (điểm {b.get('score', 0):.2f})"
        elif src == "body":
            detail = f"body(focus={b.get('organ', '')})"
        elif src == "location_preset":
            detail = f"preset:{b.get('preset', '')}"
        flags = []
        if b.get("asset_fallback"):
            flags.append("asset_fallback")
        if b.get("species_approx"):
            flags.append("species_approx")
        if b.get("location_approx"):
            flags.append("location_approx")
        rows.append({
            "ref": ref,
            "step": b.get("step"),
            "source": src,
            "detail": detail,
            "license": b.get("license", ""),
            "warnings": flags,
        })
    return rows


PREVIEW_BLOCKED_EXIT = 15


def _render(slug_val, proj_dir, sb, man, style, dry_run, fl, force, log, brief_output=False):
    """F2: cờ preview_first → bản nháp + QA hình trước; có ĐỎ (không --force) thì dừng với mã 15, không render đủ."""
    if fl.get("preview_first"):
        import copy  # noqa: PLC0415

        from ..plan import storyboard as sb_mod  # noqa: PLC0415
        from . import preview_gate  # noqa: PLC0415
        sb_pv = copy.deepcopy(sb)
        for k in ("preview_first", "shot_match"):
            if fl.get(k):
                sb_pv.setdefault(k, True)
        csb = sb_mod.normalize(sb_pv)
        res = preview_gate.gate(proj_dir, csb, style=style, manifest=man, force=force, log=log)
        from ..render import budget  # noqa: PLC0415
        budget.write_production(proj_dir, "preview", {"ok": res["ok"], "forced": res["forced"],
                                                      "reds": [f"{r['label']}: {r['value']}" for r in res["reds"]],
                                                      "sec": res["preview"]["sec"]})
        if not res["ok"]:
            return PREVIEW_BLOCKED_EXIT
    from .run import Run  # noqa: PLC0415
    return Run(slug_val, dry=dry_run, style=style, no_open=True, look_ok=True, brief_output=brief_output).run()


def load_profile(name):
    """PHẦN V6: đọc hồ sơ cờ từ brand/motion_system.json → profiles[name] (không đổi mặc định baseline)."""
    if not name:
        return {}
    ms = _motion_flags()
    profs = ms.get("profiles") or {}
    if name not in profs:
        avail = ", ".join(sorted(profs)) or "—"
        raise ValueError(f"Không có profile '{name}' trong brand/motion_system.json (có: {avail}).")
    return dict(profs[name])


def run_make(prompt=None, slug=None, review=False, resume=None, style="cinema3d-night",
             dry_run=False, render_video=False, fast_sheet=False, flags=None, ai_provider=None, log=print,
             preview_first=None, force=False, brief_output=False, profile=None):
    """Chạy luồng `studio.py make` đầy đủ hoặc `--resume <slug>`."""
    fl = dict(_motion_flags())
    if profile:
        fl.update(load_profile(profile))
    if flags:
        fl.update(flags)
    if preview_first is not None:
        fl["preview_first"] = bool(preview_first)
    need_review = bool(review or fl.get("manifest_review", False))

    if resume:
        slug_val = str(resume)
        proj_dir = os.path.join(ROOT, "projects", slug_val)
        man = manifest_mod.load_manifest(proj_dir)
        if not man:
            raise FileNotFoundError(f"Không tìm thấy projects/{slug_val}/manifest.json để --resume")
        topic = man.get("topic") or slug_val.replace("-", " ")
        # Re-resolve sau khi chủ kênh có thể đã sửa manifest.json
        asset_resolve.resolve_manifest(man, style=style, flags=fl)
        manifest_mod.save_manifest(proj_dir, man)
        log(_counts_line("Bước 3/5 Resolver (resume)", man))
        sheet_path = manifest_compile.render_manifest_sheet(proj_dir, manifest=man, fast_only=fast_sheet)
        log(_counts_line("Bước 4/5 Sheet duyệt", man) + f" → {os.path.relpath(sheet_path, ROOT)}")
        sb_path = os.path.join(proj_dir, "storyboard.json")
        if os.path.exists(sb_path):
            sb = load_json(sb_path, {})
            sb = manifest_compile.compile_manifest_refs(sb, man)
        else:
            vo_lines = man.get("vo_lines") or _default_vo_lines_for_prompt(topic)
            sb = _build_draft_storyboard_from_manifest(slug_val, topic, vo_lines, man, style=style)
        save_json(sb_path, sb)
        log(_counts_line("Bước 5/5 Biên dịch storyboard", man) + f" → {os.path.relpath(sb_path, ROOT)}")
        rc = 0
        if render_video:
            rc = _render(slug_val, proj_dir, sb, man, style, dry_run, fl, force, log, brief_output=brief_output)
        return {"slug": slug_val, "proj": proj_dir, "manifest": man, "sheet": sheet_path, "storyboard": sb_path,
                "paused_for_review": False, "exit_code": rc, "table": format_resolution_table(man)}

    if not prompt:
        raise ValueError("Cần nhập prompt hoặc --resume <slug>.")
    slug_val = slug or slugify(re.sub(r"[^a-zA-Z0-9\s-]+", "", prompt))[:48] or "project"
    proj_dir = os.path.join(ROOT, "projects", slug_val)
    os.makedirs(proj_dir, exist_ok=True)

    # Bước 1: Ý tưởng → lời đọc
    sb_path = os.path.join(proj_dir, "storyboard.json")
    existing_sb = load_json(sb_path, None) if os.path.exists(sb_path) else None
    if isinstance(existing_sb, dict) and existing_sb.get("shots"):
        vo_lines = [str(s.get("vo") or "").strip() for s in existing_sb["shots"] if s.get("vo")]
    else:
        vo_lines = _default_vo_lines_for_prompt(prompt)

    # Bước 2: Lập manifest tự động từ lời đọc (B2)
    man = manifest_mod.extract_from_vo(prompt, vo_lines, slug_val, ai_provider=ai_provider)
    man["topic"] = prompt
    man["vo_lines"] = vo_lines
    manifest_mod.save_manifest(proj_dir, man)
    log(_counts_line("Bước 2/5 Manifest", man))

    # Bước 3: Giải cách dựng 7 bước cố định (B6)
    asset_resolve.resolve_manifest(man, style=style, flags=fl)
    manifest_mod.save_manifest(proj_dir, man)
    log(_counts_line("Bước 3/5 Resolver", man))

    # Bước 4: Trang duyệt manifest (B9)
    sheet_path = manifest_compile.render_manifest_sheet(proj_dir, manifest=man, fast_only=fast_sheet)
    log(_counts_line("Bước 4/5 Sheet duyệt", man) + f" → {os.path.relpath(sheet_path, ROOT)}")

    if need_review:
        log(f"⏸ Dừng duyệt manifest. Sửa projects/{slug_val}/manifest.json rồi chạy: "
            f"python studio.py make --resume {slug_val}")
        return {"slug": slug_val, "proj": proj_dir, "manifest": man, "sheet": sheet_path, "storyboard": None,
                "paused_for_review": True, "exit_code": 0, "table": format_resolution_table(man)}

    # Bước 5: Biên dịch storyboard (+ render nếu yêu cầu)
    if isinstance(existing_sb, dict) and existing_sb.get("shots"):
        sb = manifest_compile.compile_manifest_refs(existing_sb, man)
    else:
        sb = _build_draft_storyboard_from_manifest(slug_val, prompt, vo_lines, man, style=style)
    if profile:
        for fk, fv in load_profile(profile).items():
            sb.setdefault(fk, fv)
        sb["profile"] = profile
    save_json(sb_path, sb)
    log(_counts_line("Bước 5/5 Biên dịch storyboard", man) + f" → {os.path.relpath(sb_path, ROOT)}")

    rc = 0
    if render_video:
        rc = _render(slug_val, proj_dir, sb, man, style, dry_run, fl, force, log)

    return {"slug": slug_val, "proj": proj_dir, "manifest": man, "sheet": sheet_path, "storyboard": sb_path,
            "paused_for_review": False, "exit_code": rc, "table": format_resolution_table(man)}
