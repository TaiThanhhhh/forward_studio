"""Luật kiểm params của cảnh three.js (`validate_three`) và bảng từ vựng đọc từ mã JS (loài, dáng, set…).

Tách từ engines/adapter.py (PHẦN F2); adapter re-export nên nơi gọi cũ `adapter.validate_three(...)` không đổi.
"""

import os

from . import adapter
from .js_source import THREE_DIR, js_source


def three_param_enums(scene):
    """{tham số: {giá trị hợp lệ}} đọc từ dòng `// params:` đầu file cảnh three.js (vd `beat = hook | air | pump`)."""
    import re  # noqa: PLC0415
    p = os.path.join(THREE_DIR, "scenes", f"{scene}.js")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        head = [ln for ln in fh.read().splitlines()[:8] if ln.startswith("//") and "params:" in ln]
    out = {}
    for m in re.finditer(r"(\w+)\s*=\s*([\w-]+(?:\s*\|\s*[\w-]+)+)", head[0] if head else ""):
        out[m.group(1)] = {v.strip() for v in m.group(2).split("|")}
    return out


def three_param_names(scene):
    """Tên mọi tham số khai ở dòng `// params:` của cảnh three.js (vd scale: ball_g, cube_g, cubes…)."""
    import re  # noqa: PLC0415
    p = os.path.join(THREE_DIR, "scenes", f"{scene}.js")
    if not os.path.exists(p):
        return set()
    with open(p, encoding="utf-8") as fh:
        head = next((ln for ln in fh.read().splitlines()[:8] if ln.startswith("//") and "params:" in ln), "")
    body = head.split("params:", 1)[-1]
    body = re.sub(r"\([^)]*\)", "", body)              # bỏ chú thích trong ngoặc: "hot (0..1 độ đỏ của bi)"
    return {m.group(1) for m in re.finditer(r"(?:^|,)\s*([A-Za-z_]\w*)", body)}


def validate_three(scene, params):
    """Lỗi tham số của cảnh three.js có sẵn (giá trị ngoài danh sách → cảnh không có camera/kịch bản → crash lúc render)."""
    errs = []
    for k, allowed in three_param_enums(scene).items():
        v = (params or {}).get(k)
        if v is not None and str(v) not in allowed:
            errs.append(f"cảnh three.js '{scene}': {k} = '{v}' không hợp lệ (có: {' | '.join(sorted(allowed))}).")
    if scene == "stage":
        from vidlib import userassets  # noqa: PLC0415

        errs += stage_physics_errors(params) + [f"stage: {e}" for e in userassets.errors(params)]
        errs += stage_creature_errors(params)
        errs += stage_hybrid_errors(params)
        errs += stage_dive_errors(params)
        errs += stage_cinema_errors(params)
        errs += stage_hero_errors(params)
        errs += stage_decal_errors(params)
        errs += stage_reveal_errors(params)
    return errs


REVEAL_TYPES = ("xray_reveal", "cut_reveal", "micro_zoom")


def stage_reveal_errors(params):
    """E5: `reveals[]` — type hợp lệ; xray/cut cần `of` là id prop; `inside` là id prop; micro_zoom: kit/levels có trong
    config/micro_kits.json; tool cắt có trong config/reveals.json."""
    p, errs = params or {}, []
    rv = p.get("reveals")
    if rv is None:
        return errs
    if not isinstance(rv, list):
        return ["reveals phải là danh sách"]
    ids = {pr.get("id") for pr in p.get("props") or [] if isinstance(pr, dict)}
    kits = adapter._load_config_json("micro_kits.json")
    tools = (adapter._load_config_json("reveals.json").get("tools") or {})
    for i, r in enumerate(rv):
        if not isinstance(r, dict):
            errs.append(f"reveals[{i}] phải là object")
            continue
        t = r.get("type")
        if t not in REVEAL_TYPES:
            errs.append(f"reveals[{i}].type '{t}' không hợp lệ (chọn: {', '.join(REVEAL_TYPES)})")
            continue
        if t != "micro_zoom" and r.get("of") not in ids:
            errs.append(f"reveals[{i}].of '{r.get('of')}' không phải id prop của shot")
        for iid in [r["inside"]] if isinstance(r.get("inside"), str) else (r.get("inside") or []):
            if iid not in ids:
                errs.append(f"reveals[{i}].inside '{iid}' không phải id prop của shot")
        if t == "cut_reveal" and r.get("tool") and r["tool"] not in tools:
            errs.append(f"reveals[{i}].tool '{r['tool']}' không có trong config/reveals.json "
                        f"(có: {', '.join(sorted(tools))})")
        if t == "micro_zoom":
            levels = r.get("levels") or (kits.get("kits") or {}).get(r.get("kit") or "skin_to_bacteria")
            if not levels:
                errs.append(f"reveals[{i}].kit '{r.get('kit')}' không có trong config/micro_kits.json")
            for lv in levels or []:
                if lv not in (kits.get("levels") or {}):
                    errs.append(f"reveals[{i}] tầng micro '{lv}' không có trong config/micro_kits.json")
        u = r.get("u")
        if u is not None and not (isinstance(u, list) and len(u) == 2 and all(isinstance(x, (int, float)) for x in u)):
            errs.append(f"reveals[{i}].u phải là [u0, u1]")
    return errs


def stage_decal_errors(params):
    """E2: `decals[]` — loại phải có trong config/materials3d.json → decals.kinds, `of` phải là id prop của shot."""
    p, errs = params or {}, []
    decals = p.get("decals")
    if not decals:
        return errs
    if not isinstance(decals, list):
        return ["stage: decals phải là mảng."]
    kinds = set((adapter.materials3d_living().get("decals") or {}).keys())
    ids = {str(pr.get("id")) for pr in (p.get("props") or []) if isinstance(pr, dict) and pr.get("id")}
    for i, d in enumerate(decals):
        if not isinstance(d, dict):
            errs.append(f"stage: decals[{i}] phải là object.")
            continue
        if d.get("kind") not in kinds:
            errs.append(f"stage: decals[{i}].kind '{d.get('kind')}' không có (có: {', '.join(sorted(kinds))}).")
        if str(d.get("of") or "") not in ids:
            errs.append(f"stage: decals[{i}].of '{d.get('of')}' không phải id prop nào của shot.")
    return errs


HERO_DETAIL_LEVELS = ("far", "mid", "macro")
LIGHT_RIG_NAMES = ("three_point", "rim_macro", "product_soft", "practical_night", "silhouette")


def stage_hero_errors(params):
    """Vòng 28 (WP-1..3) — kiểm `material`, `detail`, `light_rig`, `camera` object (`lens`/`move`/`aperture`), `explode`."""
    p, errs = params or {}, []
    mats = set(adapter.materials3d_vocab())
    lr = p.get("light_rig")
    if lr is not None:
        lr_name = lr if isinstance(lr, str) else (lr.get("name") if isinstance(lr, dict) else None)
        if not lr_name or lr_name not in LIGHT_RIG_NAMES:
            errs.append(f"stage: light_rig '{lr_name}' không hợp lệ (có: {' | '.join(LIGHT_RIG_NAMES)}).")
    cam = p.get("camera")
    if isinstance(cam, dict):
        mv = cam.get("move")
        if mv is not None and mv not in adapter.CAMERA_MOVES:
            errs.append(f"stage: camera.move '{mv}' không hợp lệ (có: {' | '.join(adapter.CAMERA_MOVES)}).")
        if "lens" in cam and not (isinstance(cam["lens"], (int, float)) and 10 <= cam["lens"] <= 300):
            errs.append("stage: camera.lens là tiêu cự mm trong khoảng 10..300.")
        if "aperture" in cam and not (isinstance(cam["aperture"], (int, float)) and 0.95 <= cam["aperture"] <= 32):
            errs.append("stage: camera.aperture là f-stop trong khoảng 0.95..32.")
        ids = {str(pr.get("id")) for pr in (p.get("props") or []) if isinstance(pr, dict) and pr.get("id")}
        if cam.get("from") is not None and str(cam.get("from")) not in ids:
            errs.append(f"stage: camera.from '{cam.get('from')}' không phải id prop/nhân vật nào của shot.")
        hh = cam.get("handheld")
        if hh is not None and not isinstance(hh, (bool, dict)):
            errs.append("stage: camera.handheld là true/false hoặc {amp, freq, seed}.")
    ex = p.get("explode")
    if isinstance(ex, dict):
        ax = ex.get("axis", "y")
        if ax not in ("x", "y", "z"):
            errs.append(f"stage: explode.axis '{ax}' không hợp lệ (x | y | z).")
        if len(ex.get("labels") or []) > 4:
            errs.append("stage: explode.labels tối đa 4 nhãn (luật #18).")
    for i, pr in enumerate(p.get("props") or []):
        if not isinstance(pr, dict):
            continue
        tag = f"stage: prop '{pr.get('id') or pr.get('type') or i}'"
        m = pr.get("material")
        if isinstance(m, str) and mats and m not in mats:
            errs.append(f"{tag}: material '{m}' không có trong config/materials3d.json (có: {', '.join(sorted(mats))}).")
        hm = pr.get("hair_material")
        if isinstance(hm, str) and mats and hm not in mats:
            errs.append(f"{tag}: hair_material '{hm}' không có trong config/materials3d.json.")
        d = pr.get("detail")
        if d is not None and d not in HERO_DETAIL_LEVELS:
            errs.append(f"{tag}: detail '{d}' không hợp lệ (có: {' | '.join(HERO_DETAIL_LEVELS)}).")
    return errs


DIVE_PARTS = ("head", "eye", "brain", "top", "chest", "heart", "belly", "center", "thigh", "feet")


def stage_dive_errors(params):
    """Vòng 21 — `frame.dive` của cảnh stage: prop có thật, bộ phận hợp lệ, u/dist/fov trong khoảng."""
    dv = ((params or {}).get("frame") or {}).get("dive")
    if dv is None:
        return []
    if not isinstance(dv, dict) or not dv.get("of"):
        return ["stage: frame.dive là {of: <id prop>, part, u, dist, fov}."]
    errs = []
    ids = [p.get("id") for p in (params.get("props") or []) if isinstance(p, dict)]
    if dv["of"] not in ids:
        errs.append(f"stage: frame.dive.of '{dv['of']}' không có trong props (có: {', '.join(i for i in ids if i) or '—'}).")
    if dv.get("part", "head") not in DIVE_PARTS:
        errs.append(f"stage: frame.dive.part '{dv.get('part')}' không có (có: {'|'.join(DIVE_PARTS)}).")
    u = dv.get("u", 0.62)
    if not isinstance(u, (int, float)) or not 0.05 <= u <= 0.95:
        errs.append("stage: frame.dive.u trong 0.05..0.95 (lúc bắt đầu lao vào).")
    for k, lo, hi in (("dist", 0.02, 5), ("fov", 8, 60)):
        if k in dv and not (isinstance(dv[k], (int, float)) and lo <= dv[k] <= hi):
            errs.append(f"stage: frame.dive.{k} trong {lo}..{hi}.")
    if params.get("camera"):
        errs.append("stage: frame.dive chỉ chạy với camera tự căn khung — bỏ `camera[]` hoặc tự viết key lao vào.")
    return errs


PHYSICS_FX = ("steam", "smoke", "sparks", "burst", "splash", "bubbles", "shockwave", "fire", "ring", "drops")


def physics_vocab():
    """{materials, kinds, shapes} đọc từ engines/three/physics.js (một nguồn sự thật cho JS và kiểm storyboard)."""
    import re  # noqa: PLC0415
    src = js_source("three", "physics.js")
    mats = src.split("export const MATERIALS = {", 1)[1].split("\n};", 1)[0]

    def arr(name):
        body = re.search(rf"export const {name} = \[([^\]]*)\]", src).group(1)
        return tuple(re.findall(r"'(\w+)'", body))

    return {"materials": tuple(re.findall(r"^\s{2}(\w+): \{", mats, re.M)), "kinds": arr("KINDS"), "shapes": arr("SHAPES")}


def stage_physics_errors(params):
    """Kiểm khối vật lý của cảnh `stage` (physics + props[].body) trước khi render — lỗi dữ liệu báo sớm, có gợi ý."""
    p, errs = params or {}, []
    voc = physics_vocab()
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    vec3 = lambda v: isinstance(v, list) and len(v) == 3 and all(num(x) for x in v)  # noqa: E731
    unit = lambda v: num(v) and 0 <= v <= 1  # noqa: E731
    ph = p.get("physics")
    if ph is not None and ph is not True and not isinstance(ph, dict):
        errs.append("stage: physics phải là object {gravity, slowmo, …}.")
    if isinstance(ph, dict):
        g = ph.get("gravity")
        if g is not None and not (num(g) or vec3(g)):
            errs.append("stage: physics.gravity là số (m/s², vd -9.81) hoặc [x,y,z].")
        for w in ph.get("slowmo") or []:
            u = (w or {}).get("u") if isinstance(w, dict) else None
            if not (isinstance(u, list) and len(u) == 2 and all(unit(x) for x in u) and u[0] < u[1]):
                errs.append("stage: physics.slowmo[].u phải là [u0, u1] trong 0..1, u0 < u1.")
            elif not (num(w.get("rate", 0.3)) and 0 < w.get("rate", 0.3) <= 1):
                errs.append("stage: physics.slowmo[].rate trong (0, 1] (0.25 = chậm 4 lần).")
        if ph.get("fx") not in (None, False) and ph.get("fx") not in PHYSICS_FX:
            errs.append(f"stage: physics.fx '{ph.get('fx')}' không có ({'|'.join(PHYSICS_FX)}).")
    for i, pr in enumerate(p.get("props") or []):
        b = (pr or {}).get("body")
        if b in (None, False):
            continue
        tag = f"stage: prop '{pr.get('id') or pr.get('type') or i}'"
        if pr.get("type") == "character":
            errs.append(f"{tag}: body không dùng cho nhân vật card 2D — dùng mannequin.")
            continue
        if b is True:
            continue
        if not isinstance(b, dict):
            errs.append(f"{tag}: body là true hoặc object {{kind, material, …}}.")
            continue
        kind = b.get("kind", "dynamic")
        for key, allowed in (("kind", voc["kinds"]), ("material", voc["materials"]), ("shape", voc["shapes"])):
            if key in b and b[key] not in allowed:
                errs.append(f"{tag}: body.{key} '{b[key]}' không có ({'|'.join(allowed)}).")
        if b.get("shape") == "mesh" and kind == "dynamic":
            errs.append(f"{tag}: body.shape 'mesh' (lõm) chỉ cho kind fixed/kinematic — vật động dùng hull.")
        for key in ("release", "hit_u"):
            if key in b and not unit(b[key]):
                errs.append(f"{tag}: body.{key} là u trong 0..1.")
        if ("release" in b or "hit_u" in b) and kind != "dynamic":
            errs.append(f"{tag}: body.release/hit_u chỉ cho kind dynamic.")
        for key in ("v", "spin"):
            if key in b and not vec3(b[key]):
                errs.append(f"{tag}: body.{key} là [x, y, z].")
        ranges = (("mass", 1e-6, 1e6), ("bounce", 0, 1), ("friction", 0, 10), ("drag", 0, 200), ("density", 1, 30000))
        for key, lo, hi in ranges:
            if key in b and not (num(b[key]) and lo <= b[key] <= hi):
                errs.append(f"{tag}: body.{key} ngoài khoảng {lo}..{hi}.")
        for k in b.get("push") or []:
            if not (isinstance(k, dict) and (unit(k.get("u")) or num(k.get("t"))) and vec3(k.get("v"))):
                errs.append(f"{tag}: body.push[] là {{u, v: [x, y, z]}}.")
        fx = b.get("fx")
        fxk = fx.get("kind") if isinstance(fx, dict) else fx
        if fx not in (None, False) and fxk not in PHYSICS_FX:
            errs.append(f"{tag}: body.fx '{fxk}' không có ({'|'.join(PHYSICS_FX)}).")
        if "sfx" in b and not (b["sfx"] is False or isinstance(b["sfx"], str)):
            errs.append(f"{tag}: body.sfx là tên âm (thud, impact…) hoặc false.")
    return errs


def creature_vocab():
    """{species, aliases, gaits, exprs, hairs, sets} đọc từ engines/three/creatures.js + props.js (một nguồn sự thật)."""
    import re  # noqa: PLC0415
    src = js_source("three", "creatures.js")
    psrc = js_source("three", "props.js")

    def arr(text, name):
        m = re.search(rf"export const {name} = \[([^\]]*)\]", text)
        return tuple(re.findall(r"'(\w+)'", m.group(1))) if m else ()

    body = src.split("export const SPECIES = {", 1)[1].split("\n};", 1)[0]
    ali = src.split("export const ALIASES = {", 1)[1].split("\n};", 1)[0]
    return {"species": tuple(re.findall(r"^\s{2}(\w+): \{", body, re.M)),
            "aliases": dict(re.findall(r"(\w+): '(\w+)'", ali)),
            "gaits": arr(src, "GAITS"), "exprs": arr(src, "EXPRS"), "hairs": arr(src, "HAIRS"),
            "sets": arr(psrc, "SETS") + cinema_sets() + data_location_sets()}


def data_location_sets():
    """B8: nơi chốn chỉ bằng dữ liệu (config/locations/presets.json) — stage.js dựng qua buildLocation khi set trùng tên."""
    presets = (adapter._load_location_presets() or {}).get("presets") or {}
    taken = set(cinema_sets())
    return tuple(k for k in presets if not k.startswith("_") and k not in taken)


def cinema_sets():
    """Bối cảnh vòng 25 (engines/three/cinema.js → SET_BUILDERS)."""
    import re  # noqa: PLC0415
    m = re.search(r"export const SET_BUILDERS = \{([^}]*)\}", js_source("three", "cinema.js"))
    return tuple(re.findall(r"(\w+):", m.group(1))) if m else ()


TRUTHS = ("myth", "hypothesis", "disputed")
# khoá keyframe mà stage.js thật sự đọc cho lớp thông tin đặt theo vật neo (placeLabel + `set` của cinema.js)
KEY_TIMING = frozenset({"u", "t", "f", "shot", "ease", "fr"})
PLACED_KEYS = {"lightlabel": frozenset({"at", "offset", "visible", "reveal", "opacity"}),
               "vector": frozenset({"at", "visible", "value", "opacity"})}


def stage_cinema_errors(params):
    """Vòng 25 — tham chiếu và dạng dữ liệu của Measured Cinema trong cảnh stage (lỗi → crash/hỏng hình lúc render)."""
    p, errs = params or {}, []
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    props = [pr for pr in (p.get("props") or []) if isinstance(pr, dict)]
    ids = {pr.get("id") for pr in props if pr.get("id")}

    def ref(where, v):
        if v and v not in ids:
            have = ", ".join(sorted(i for i in ids if i)) or "—"
            errs.append(f"stage: {where} tham chiếu prop '{v}' không có (id có: {have}).")
    for i, pr in enumerate(props):
        tag = f"stage: prop '{pr.get('id') or pr.get('type') or i}'"
        if "truth" in pr and pr["truth"] not in TRUTHS:
            errs.append(f"{tag}: truth là {' | '.join(TRUTHS)} (chất liệu ma, A1).")
        mp = pr.get("marey")
        if mp is not None and not (isinstance(mp, dict) and (mp.get("n") is None or (num(mp["n"]) and 1 <= mp["n"] <= 10))
                                   and (mp.get("step") is None or (num(mp["step"]) and mp["step"] > 0))):
            errs.append(f"{tag}: marey là {{n 1..10, step frame > 0, from u, opacity}} (A3).")
        fl = pr.get("fall")
        if fl is not None and not (isinstance(fl, dict) and (fl.get("v_t") is None or (num(fl["v_t"]) and fl["v_t"] > 0))):
            errs.append(f"{tag}: fall là {{u|t, v_t m/s > 0, g, floor, sfx}} (rơi có lực cản).")
        if pr.get("type") == "lightlabel":
            if not (pr.get("lines") or pr.get("text")):
                errs.append(f"{tag}: lightlabel cần lines [..] hoặc text.")
            if not pr.get("of") and not pr.get("at"):
                errs.append(f"{tag}: lightlabel cần of (id prop để bám) hoặc at.")
        if pr.get("type") in PLACED_KEYS:
            # vòng 26: lớp thông tin (nhãn/mũi tên) đặt theo vật neo — khoá khác bị bỏ qua lặng lẽ (vd 'scale' trên vector:
            # mũi tên đẩy lên dài hơn mũi tên trọng lượng đúng lúc VO nói "không đỡ nổi")
            allowed = PLACED_KEYS[pr["type"]]
            bad = sorted({k for kk in pr.get("keys") or [] if isinstance(kk, dict) for k in kk} - allowed - KEY_TIMING)
            if bad:
                errs.append(f"{tag}: {pr['type']} không dùng khoá {', '.join(bad)} (có: {', '.join(sorted(allowed))}).")
        if pr.get("of"):
            ref(f"prop '{pr.get('id') or i}'.of", pr["of"])
    for k in p.get("camera") or []:
        if not isinstance(k, dict):
            continue
        ob = k.get("orbit") or {}
        ref("camera.follow", k.get("follow"))
        ref("camera.orbit.of", ob.get("of"))
        ref("camera.look_at", k.get("look_at"))
        if not ((k.get("pos") and (k.get("look") or k.get("look_at"))) or k.get("follow") or ob.get("of")):
            errs.append("stage: mỗi khoá camera cần pos+look | pos+look_at | follow | orbit{of}.")
    for k in p.get("time") or []:
        if not (isinstance(k, dict) and num(k.get("rate", 1)) and k.get("rate", 1) >= 0):
            errs.append("stage: time là [{u, rate ≥ 0}] (0 = đứng hình).")
    tw = p.get("twin")
    if tw is not None:
        if not isinstance(tw, dict):
            errs.append("stage: twin là {a: [ids], b: [ids], seam: [{u, x}]}.")
        else:
            for side in ("a", "b"):
                for v in tw.get(side) or []:
                    ref(f"twin.{side}", v)
    d = p.get("dof")
    if isinstance(d, dict):
        ref("dof.of", d.get("of"))
    for L in p.get("lights") or []:
        if isinstance(L, dict):
            ref("lights.follow", L.get("follow"))
            ref("lights.look_at", L.get("look_at"))
    return errs


def stage_creature_errors(params):
    """Kiểm set + nhân vật 3D (creature/bí danh loài) của cảnh `stage`: loài/dáng/biểu cảm/tóc sai → lỗi có gợi ý."""
    import difflib  # noqa: PLC0415
    p, errs, voc = params or {}, [], creature_vocab()
    hint = lambda v, opts: (lambda m: f" — ý bạn là '{m[0]}'?" if m else "")(  # noqa: E731
        difflib.get_close_matches(str(v), list(opts), n=1, cutoff=0.6))
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    st = p.get("set")
    loc_spec = isinstance(p.get("location_spec"), dict)        # B: nơi chốn dựng từ manifest → set chỉ là nhãn
    if st is not None and st not in voc["sets"] and not loc_spec:
        errs.append(f"stage: set '{st}' không có ({'|'.join(voc['sets'])}){hint(st, voc['sets'])}.")
    if p.get("set_opts") is not None and not isinstance(p.get("set_opts"), dict):
        errs.append("stage: set_opts là object {r, seed, flowers, colors…}.")
    if p.get("blob") is not None and not (p["blob"] is False or (num(p["blob"]) and 0 <= p["blob"] <= 1)):
        errs.append("stage: blob là số 0..1 (độ đậm bóng tròn) hoặc false.")
    gaits, exprs = set(voc["gaits"]) | {"auto"}, set(voc["exprs"])
    for i, pr in enumerate(p.get("props") or []):
        if not isinstance(pr, dict):
            continue
        t = pr.get("type")
        if t != "creature" and t not in voc["aliases"]:
            continue
        tag = f"stage: prop '{pr.get('id') or t or i}'"
        sp = pr.get("species") or voc["aliases"].get(t) or "dog"
        sp = voc["aliases"].get(sp, sp)
        if sp not in voc["species"] and not pr.get("manifest_ref"):   # B: loài từ manifest → engine dựng xấp xỉ
            errs.append(f"{tag}: species '{pr.get('species')}' không có ({'|'.join(voc['species'])})"
                        f"{hint(pr.get('species'), list(voc['species']) + list(voc['aliases']))}.")
        for k in [pr] + [k for k in (pr.get("keys") or []) if isinstance(k, dict)]:
            if "gait" in k and k["gait"] not in gaits:
                errs.append(f"{tag}: gait '{k['gait']}' không có ({'|'.join(sorted(gaits))}){hint(k['gait'], gaits)}.")
            if "expr" in k and k["expr"] not in exprs:
                errs.append(f"{tag}: expr '{k['expr']}' không có ({'|'.join(voc['exprs'])}){hint(k['expr'], exprs)}.")
            lk = k.get("look")
            if lk is not None and lk != "camera" and not (isinstance(lk, list) and len(lk) == 3 and all(num(x) for x in lk)):
                errs.append(f"{tag}: look là [x, y, z] (điểm cần nhìn) hoặc \"camera\".")
        hair = pr.get("hair")
        hstyle = hair.get("style", "short") if isinstance(hair, dict) else hair   # B: manifest ghi {style, color}
        if "hair" in pr and hstyle not in voc["hairs"] and not (isinstance(hair, dict) and hstyle == "none"):
            errs.append(f"{tag}: hair '{hstyle}' không có ({'|'.join(voc['hairs'])}){hint(hstyle, voc['hairs'])}.")
        if "face" in pr and pr["face"] not in ("path", "fixed"):
            errs.append(f"{tag}: face là 'path' (quay theo đường đi) hoặc 'fixed'.")
        c = pr.get("color")
        if c is not None and not isinstance(c, (str, dict)):
            errs.append(f"{tag}: color là token/hex (thân) hoặc object {{body, belly, ear, …}}.")
    return errs


def stage_hybrid_errors(params):
    """Kiểm prop hybrid (`card2d`, `multiplane`), `overlay2d` và `do` (verbs) của cảnh `stage` (WP-X)."""
    from lib import motion as mo  # noqa: PLC0415

    p, errs = params or {}, []
    props = p.get("props") or []
    ids = {pr.get("id") for pr in props if isinstance(pr, dict) and pr.get("id")}
    for i, pr in enumerate(props):
        if not isinstance(pr, dict):
            continue
        tag = f"stage: prop '{pr.get('id') or pr.get('type') or i}'"
        if pr.get("do") is not None:
            if not isinstance(pr["do"], list):
                errs.append(f"{tag}: do phải là danh sách [{{u, verb, dur?, args?}}].")
            else:
                errs.extend(f"{tag}: {e}" for e in mo.verb_errors(pr["do"], where="do"))
        if pr.get("type") == "multiplane":
            lys = pr.get("layers")
            if not isinstance(lys, list) or not lys:
                errs.append(f"{tag}: multiplane cần layers: [{{draw|icon|text, z, …}}].")
    ov = p.get("overlay2d")
    if ov is not None:
        if not isinstance(ov, list):
            errs.append("stage: overlay2d phải là danh sách [{text, of?, z?}].")
        else:
            for k, it in enumerate(ov):
                if not isinstance(it, dict):
                    errs.append(f"stage: overlay2d[{k}] phải là object.")
                    continue
                if it.get("z") not in (None, "front", "back"):
                    errs.append(f"stage: overlay2d[{k}].z chỉ nhận 'front' hoặc 'back'.")
                if it.get("of") and ids and it["of"] not in ids:
                    errs.append(f"stage: overlay2d[{k}].of '{it['of']}' không khớp prop id nào ({', '.join(sorted(ids))}).")
    return errs
