"""PHẦN B9 — Biên dịch ref từ manifest, dựng trang duyệt qa/manifest/<slug>.jpg, và approve vào kho kênh."""

import copy
import os
import shutil
import tempfile

from PIL import Image, ImageDraw, ImageFont

from ..common import ROOT, save_json
from . import asset_resolve, locations, manifest as manifest_mod

REGISTRY_DIR = os.path.join(ROOT, "assets", "registry")
LOCKED_CHAR_KEYS = ("species", "skin", "hair", "outfit", "height_m", "seed", "build", "age_band")
LOCKED_OBJ_KEYS = ("type", "material", "size_m", "model", "organ")


def compile_manifest_refs(sb, manifest):
    """Thay mọi ref (`char:<id>`, `obj:<id>`, `loc:<id>`) trong storyboard bằng đúng 1 bộ tham số khoá
    từ `manifest['build']`. Seed nhân vật luôn từ hash id, không từ toạ độ."""
    if not isinstance(sb, dict) or not isinstance(manifest, dict):
        return sb
    if not manifest.get("build"):
        asset_resolve.resolve_manifest(manifest, style=sb.get("style") or "cinema3d-night")
    build = manifest.get("build") or {}

    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        code = sh.get("code")
        if not isinstance(code, dict):
            continue
        params = code.setdefault("params", {})

        # 1. Nơi chốn shot (location: "loc:<id>")
        loc_ref = sh.get("location") or params.get("location")
        if loc_ref:
            key = loc_ref if str(loc_ref).startswith("loc:") else f"loc:{loc_ref}"
            lb = build.get(key)
            if isinstance(lb, dict):
                lparams = copy.deepcopy(lb.get("params") or {})
                params["location_spec"] = lparams
                if lparams.get("shell"):
                    params["shell"] = lparams["shell"]
                if lb.get("preset") and not params.get("set"):
                    params["set"] = lb["preset"]
                elif not params.get("set"):
                    params["set"] = "black" if lparams.get("shell") == "inside_body" else (lparams.get("id") or "black")
                if lb.get("location_approx"):
                    params["location_approx"] = True

        # 2. Actor riêng ở mức shot (nếu viết {"actor": {"ref": "char:<id>"}})
        props = list(params.get("props") or [])
        actor = sh.get("actor") or params.get("actor")
        if isinstance(actor, dict) and actor.get("ref"):
            props.insert(0, copy.deepcopy(actor))

        # 3. Thay từng prop có `ref` bằng bộ tham số khoá trong manifest.build
        compiled_props = []
        for pr in props:
            if not isinstance(pr, dict):
                continue
            ref = pr.get("ref")
            if ref and ref in build:
                b = build[ref]
                bp = copy.deepcopy(b.get("params") or {})
                merged = dict(bp)
                # Giữ nguyên toạ độ/keyframe/biểu cảm/động tác cục bộ của shot, nhưng khoá ngoại hình từ manifest
                for k, v in pr.items():
                    if k == "ref":
                        continue
                    if ref.startswith("char:") and k in LOCKED_CHAR_KEYS and bp.get(k) not in (None, "", [], {}):
                        # Nếu shot cố tình ghi đè màu/outfit khác manifest thì lưu vào _drift_overrides để QA bắt
                        if v != bp.get(k):
                            merged.setdefault("_drift_overrides", {})[k] = {"manifest": bp.get(k), "shot": v}
                        continue
                    merged[k] = copy.deepcopy(v)
                merged["manifest_ref"] = ref
                if ref.startswith("char:"):
                    cid = ref.split(":", 1)[1]
                    merged["seed"] = manifest_mod.seed_for_id(cid)
                compiled_props.append(merged)
            else:
                compiled_props.append(pr)
        params["props"] = compiled_props
        params["scene_manifest"] = True

    locations.assign_location_takes(sb, manifest)
    sb["manifest_build"] = copy.deepcopy(build)
    sb["_manifest_compiled"] = True
    return sb


def _render_three_angles(stage_params, y_angles_deg, w=260, h=260, tmp_parent=None, tag="item"):
    """Render nhiều góc của 1 thực thể trong CÙNG 1 phiên trình duyệt (xoay prop theo y_angles_deg)."""
    from engines.adapter import ShotSpec, ThreeEngine  # noqa: PLC0415

    n = max(1, len(y_angles_deg))
    params = copy.deepcopy(stage_params)
    if n > 1 and params.get("props"):
        pr0 = params["props"][0]
        pr0["keys"] = [
            {"u": idx / max(1, n - 1), "rot": [0, float(ang), 0], "ease": "linear"}
            for idx, ang in enumerate(y_angles_deg)
        ]
    eng = ThreeEngine()
    work = os.path.join(tmp_parent, tag)
    os.makedirs(work, exist_ok=True)
    spec = ShotSpec(
        sid=tag, engine="three", scene="stage",
        params={**params, "scene_manifest": True, "place_layers": False, "frame_fill": False},
        frames=n, fps=30, width=w, height=h, style="cinema3d-night", work=work,
    )
    job_path = eng.job(spec)
    fdir = os.path.join(work, "frames")
    os.makedirs(fdir, exist_ok=True)
    try:
        eng.render(job_path, fdir, list(range(n)), log=lambda *_a: None)
        imgs = []
        for idx in range(n):
            p = os.path.join(fdir, f"f{idx:04d}.jpg")
            imgs.append(Image.open(p).convert("RGB") if os.path.exists(p) else None)
        return imgs
    except Exception:  # noqa: BLE001
        return [None] * n


def _sheet_font(size):
    """Font có đủ dấu tiếng Việt cho nhãn trang duyệt (font mặc định của PIL làm vỡ dấu: "NH N VẬT")."""
    for name in ("BeVietnamPro-SemiBold.ttf", "Inter-Bold.otf"):
        p = os.path.join(ROOT, "assets", "fonts", name)
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _placeholder_tile(w, h, title, subtitle="", bg=(28, 32, 42)):
    im = Image.new("RGB", (w, h), bg)
    dr = ImageDraw.Draw(im)
    dr.rectangle([4, 4, w - 5, h - 5], outline=(110, 130, 170), width=2)
    dr.text((14, h // 2 - 18), str(title)[:28], fill=(242, 244, 248), font=_sheet_font(13))
    if subtitle:
        dr.text((14, h // 2 + 6), str(subtitle)[:32], fill=(242, 163, 58), font=_sheet_font(13))
    return im


def render_manifest_sheet(slug_or_dir, manifest=None, out_path=None, fast_only=False):
    """Dựng trang duyệt `qa/manifest/<slug>.jpg`:
    mỗi nhân vật (trước + nghiêng), mỗi vật (4 góc), mỗi nơi chốn (1 khung rộng)."""
    if os.path.isdir(slug_or_dir):
        proj_dir = slug_or_dir
        slug = os.path.basename(os.path.normpath(proj_dir))
    else:
        slug = str(slug_or_dir)
        proj_dir = os.path.join(ROOT, "projects", slug)

    if manifest is None:
        manifest = manifest_mod.load_manifest(proj_dir)
    if not manifest:
        raise FileNotFoundError(f"Không tìm thấy manifest.json trong {proj_dir}")
    if not manifest.get("build"):
        asset_resolve.resolve_manifest(manifest)

    out_jpg = out_path or os.path.join(ROOT, "qa", "manifest", f"{slug}.jpg")
    os.makedirs(os.path.dirname(out_jpg), exist_ok=True)

    tw, th = 240, 240
    rows_imgs = []
    build = manifest.get("build") or {}

    tmp_root = os.path.join(ROOT, "projects", f"_manifest_sheet_tmp_{slug}")
    os.makedirs(tmp_root, exist_ok=True)
    try:
        def _label_tiles(raw_imgs, labels, tag):
            out = []
            for im, lbl in zip(raw_imgs, labels):
                tile = im if im is not None else _placeholder_tile(tw, th, lbl, tag)
                dr = ImageDraw.Draw(tile)
                dr.rectangle([0, th - 24, tw, th], fill=(10, 12, 18))
                dr.text((6, th - 20), lbl[:32], fill=(242, 244, 248), font=_sheet_font(12))
                out.append(tile)
            return out

        # 1. Nhân vật: trước (0°) + nghiêng (58°) trong 1 lần mở browser
        for idx, ch in enumerate(manifest.get("characters") or []):
            cid = ch.get("id", f"char{idx}")
            b = build.get(f"char:{cid}") or {}
            pr = copy.deepcopy(b.get("params") or {"type": "creature", "species": "adult"})
            pr["at"] = [0, 0, 0]
            sp = {"set": "black", "void_ok": True, "props": [pr], "frame": {"azim": 0, "elev": 8, "margin": 1.15}}
            raw = (
                [None, None]
                if fast_only
                else _render_three_angles(sp, [0, 58], w=tw, h=th, tmp_parent=tmp_root, tag=f"c_{idx}")
            )
            tiles = _label_tiles(raw, [f"char:{cid} [front]", f"char:{cid} [side]"], f"c_{idx}")
            rows_imgs.append((f"NHÂN VẬT: char:{cid} ({b.get('source', '?')})", tiles))

        # 2. Vật: 4 góc (0°, 90°, 180°, 270°) trong 1 lần mở browser
        for idx, obj in enumerate(manifest.get("objects") or []):
            oid = obj.get("id", f"obj{idx}")
            b = build.get(f"obj:{oid}") or {}
            pr = copy.deepcopy(b.get("params") or {"type": "card2d", "draw": "text", "text": oid})
            pr["at"] = [0, 0, 0]
            sp = {"set": "black", "void_ok": True, "props": [pr], "frame": {"azim": 0, "elev": 14, "margin": 1.18}}
            raw = (
                [None] * 4
                if fast_only
                else _render_three_angles(sp, [0, 90, 180, 270], w=tw, h=th, tmp_parent=tmp_root, tag=f"o_{idx}")
            )
            tiles = _label_tiles(raw, [f"obj:{oid} [{a}deg]" for a in (0, 90, 180, 270)], f"o_{idx}")
            rows_imgs.append((f"VẬT: obj:{oid} ({b.get('source', '?')})", tiles))

        # 3. Nơi chốn: 1 khung rộng
        for idx, loc in enumerate(manifest.get("locations") or []):
            lid = loc.get("id", f"loc{idx}")
            b = build.get(f"loc:{lid}") or {}
            lspec = copy.deepcopy(b.get("params") or {"shell": loc.get("shell", "interior")})
            sp = {
                "set": b.get("preset") or "black",
                "location_spec": lspec,
                "shell": lspec.get("shell", "interior"),
                "props": [{"id": "_ref", "type": "ball", "r": 0.05, "at": [0, 0.8, 0], "visible": False}],
                "camera": [{"u": 0, "pos": [0, 1.65, 4.2], "look": [0, 1.1, -1.0], "fov": 48}],
            }
            raw = [None] if fast_only else _render_three_angles(sp, [0], w=tw, h=th, tmp_parent=tmp_root, tag=f"l_{idx}")
            tiles = _label_tiles(raw, [f"loc:{lid} [{lspec.get('shell', '?')}]"], f"l_{idx}")
            rows_imgs.append((f"NƠI CHỐN: loc:{lid} ({b.get('source', '?')})", tiles))
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)

    if not rows_imgs:
        im = _placeholder_tile(640, 200, f"Manifest trống: {slug}")
        im.save(out_jpg, quality=90)
        return out_jpg

    pad = 14
    header_h = 34
    intents = []
    sb_p = os.path.join(proj_dir, "storyboard.json")
    if os.path.isfile(sb_p):
        from ..common import load_json  # noqa: PLC0415
        sb_data = load_json(sb_p, {}) or {}
        intents = list(sb_data.get("visual_intents") or [])
    intent_h = (header_h + len(intents[:16]) * 20 + pad) if intents else 0
    cols = max(len(imgs) for _hdr, imgs in rows_imgs)
    W = max(720 if intents else 0, pad + cols * (tw + pad))
    H = pad + len(rows_imgs) * (header_h + th + pad) + intent_h
    sheet = Image.new("RGB", (W, H), (16, 18, 24))
    dr = ImageDraw.Draw(sheet)
    y = pad
    for hdr, imgs in rows_imgs:
        dr.text((pad, y + 6), hdr, fill=(242, 163, 58), font=_sheet_font(15))
        y += header_h
        x = pad
        for im in imgs:
            sheet.paste(im, (x, y))
            x += tw + pad
        y += th + pad
    if intents:
        dr.text((pad, y + 4), f"VISUAL INTENTS ({len(intents)} câu — PHẦN V1)", fill=(242, 163, 58), font=_sheet_font(15))
        y += header_h
        fnt = _sheet_font(12)
        for it in intents[:16]:
            kws = ", ".join((it.get("keywords") or [])[:3])
            met = (it.get("metaphor") or {}).get("id") or "—"
            sent = str(it.get("sentence") or "")[:52]
            line = f"{it.get('shot_id', '?')} [{it.get('intent_type', '?')}] kw={kws} · meta={met} · {sent}"
            dr.text((pad, y), line, fill=(220, 226, 236), font=fnt)
            y += 20
    sheet.save(out_jpg, quality=90)
    return out_jpg


def approve_manifest_items(slug_or_dir, ids=None, recurring=False, registry_dir=None):
    """Lưu các id đã duyệt từ manifest của dự án vào `assets/registry/<loại>/<id>.json`."""
    if os.path.isdir(slug_or_dir):
        proj_dir = slug_or_dir
        slug = os.path.basename(os.path.normpath(proj_dir))
    else:
        slug = str(slug_or_dir)
        proj_dir = os.path.join(ROOT, "projects", slug)

    manifest = manifest_mod.load_manifest(proj_dir)
    if not manifest:
        raise FileNotFoundError(f"Không tìm thấy manifest.json trong {proj_dir}")
    if not manifest.get("build"):
        asset_resolve.resolve_manifest(manifest)

    base = registry_dir or REGISTRY_DIR
    build = manifest.get("build") or {}
    wanted = set(ids) if ids else None
    saved = []

    sections = (
        ("characters", "char:", manifest.get("characters") or []),
        ("objects", "obj:", manifest.get("objects") or []),
        ("locations", "loc:", manifest.get("locations") or []),
    )
    for kind, prefix, entries in sections:
        for item in entries:
            iid = str(item.get("id") or "")
            ref = f"{prefix}{iid}"
            if wanted is not None and iid not in wanted and ref not in wanted:
                continue
            b = build.get(ref) or {}
            record = {
                "id": iid,
                "ref": ref,
                "kind": kind,
                "recurring": bool(recurring),
                "approved_from": slug,
                "description": item.get("shape") or item.get("role") or item.get("shell") or "",
                "source": b.get("source") or "manifest",
                "type": b.get("type") or "",
                "license": b.get("license") or "channel-procedural",
                "attribution": b.get("attribution") or "",
                "attributes": item,
                "params": b.get("params") or {},
            }
            if b.get("params", {}).get("recipe"):
                record["recipe"] = b["params"]["recipe"]
            out_dir = os.path.join(base, kind)
            os.makedirs(out_dir, exist_ok=True)
            out_file = os.path.join(out_dir, f"{iid}.json")
            save_json(out_file, record)
            saved.append(out_file)
    return saved


def _temp_dir_safe():
    return tempfile.mkdtemp(prefix="manifest_sheet_")
