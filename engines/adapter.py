"""Adapter chung cho mọi engine của `mode: code` (vòng 7) — một giao diện, bốn engine:

    three  — three.js toon 3D trong Edge/Chromium headless   (engines/three/,        GPU)
    html   — motion graphics Canvas 2D trong Edge/Chromium   (engines/html/,  CPU trình duyệt)
    manim  — sơ đồ vật lý/toán bằng Manim Community Edition  (engines/manim/, CPU, Cairo)
    board  — evidence board Python + OpenCV                   (engines/board/, CPU)

Hợp đồng: nhận một `ShotSpec` (shot nào, engine nào, cảnh/beat nào, tham số, số frame, style) → trả về `Clip`: thư mục
frame fNNNN.jpg đúng số frame, clip MP4 đúng thời lượng, kèm frame đầu/cuối (PNG) để nối mạch với shot bên cạnh
(vd làm ảnh Start/End cho shot Flow). Pipeline chỉ nói chuyện với adapter này (qua vidlib/codeshot.py) nên thêm engine
không phải sửa pipeline.

Mỗi engine là một lớp có: scenes() · rev(scene) · job(spec) → job.json · render(job, frames_dir, frames, log) → thống kê ·
meta(job) → {cues, texts} · text_crops(job, frames) → [(frame, chữ, ảnh cắt, texture phẳng)] cho QA OCR.
"""

import hashlib
import json
import os
import subprocess
from dataclasses import asdict, dataclass, field

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THREE_DIR = os.path.join(ROOT, "engines", "three")   # engine three.js (JS thuần, Edge headless)
ENGINE_NAMES = ("three", "html", "manim", "board", "remotion")
FRAME_ENGINES = ("three", "html", "manim", "remotion")  # engine xuất frame riêng (board dùng board.json)


@dataclass
class ShotSpec:
    sid: str  # id shot (C03, OUTRO…)
    engine: str  # three | html | manim | board
    scene: str  # cảnh (three) hoặc beat (html/manim)
    params: dict = field(default_factory=dict)
    frames: int = 60
    fps: int = 30
    width: int = 1080
    height: int = 1920
    style: str = "forward"
    work: str = ""  # thư mục làm việc của shot (job.json, frames/, clip.mp4)
    beat: str | None = None
    index: list | None = None  # [thứ tự shot, tổng số shot] — look dùng cho số mục "03 / 07"
    spine: dict | None = None  # engine html "một cú máy liền": {L, prev, next} (vidlib/spine.py)
    vo: str | None = None  # lời đọc của shot (dùng cho visual_fix_a chọn vật chính theo lời đọc)
    supersample: float = 0  # Z4: vẽ to N lần rồi thu nhỏ (three/html); 0 = tắt, không ghi vào job


@dataclass
class Clip:
    sid: str
    engine: str
    frames_dir: str
    n: int
    first_frame: str | None = None
    last_frame: str | None = None
    mp4: str | None = None
    stats: dict = field(default_factory=dict)

    def as_dict(self):
        return asdict(self)


def _load_hybrid_grammar():
    p = os.path.join(ROOT, "config", "hybrid_grammar.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _load_real_sizes():
    out = {}
    ap = os.path.join(ROOT, "config", "assets3d.json")
    if os.path.exists(ap):
        try:
            with open(ap, encoding="utf-8") as fh:
                vs = ((json.load(fh) or {}).get("vocab") or {}).get("sizes") or {}
            for k, v in vs.items():
                if isinstance(v, list) and len(v) == 2:
                    out[str(k).lower()] = round((float(v[0]) + float(v[1])) * 0.5, 4)
                elif isinstance(v, (int, float)):
                    out[str(k).lower()] = float(v)
        except Exception:  # noqa: BLE001
            pass
    p = os.path.join(ROOT, "config", "real_sizes.json")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as fh:
            for k, v in ((json.load(fh) or {}).get("sizes_m") or {}).items():
                out[str(k).lower()] = float(v)
    return out


def _load_config_json(*parts):
    """Đọc config/<parts...> (đóng file đúng cách — không để ResourceWarning khi chạy unittest)."""
    p = os.path.join(ROOT, "config", *parts)
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def _load_outfit_kit():
    return _load_config_json("outfit_kit.json")


def _load_cast_roles():
    return _load_config_json("cast_roles.json")


def _needs_outfit_data(params):
    p = params or {}
    if p.get("scene_manifest"):
        return True
    for pr in p.get("props") or []:
        if isinstance(pr, dict) and (pr.get("role") or pr.get("outfit") or pr.get("hand_prop") or pr.get("species")):
            return True
    return False


def _load_anatomy():
    return _load_config_json("anatomy.json")


def _scan_bodyparts3d(anatomy):
    rel = (anatomy or {}).get("bodyparts3d_dir") or "assets/lib/3d/bodyparts3d"
    base = os.path.join(ROOT, rel)
    if not os.path.isdir(base):
        return {}
    found = {}
    organs = (anatomy or {}).get("organs") or {}
    files = {}
    for dp, _dn, fn in os.walk(base):
        for f in fn:
            if f.lower().endswith((".glb", ".gltf")):
                stem = os.path.splitext(f)[0].lower()
                files[stem] = "/" + os.path.relpath(os.path.join(dp, f), ROOT).replace("\\", "/")
    for oname, spec in organs.items():
        keys = [oname.lower()] + [str(k).lower() for k in (spec.get("bodyparts3d_keys") or [])]
        for k in keys:
            if k in files:
                found[oname] = files[k]
                break
    return found


def _needs_anatomy_data(params):
    p = params or {}
    for pr in p.get("props") or []:
        if isinstance(pr, dict) and pr.get("type") == "body":
            return True
    return False


def _load_location_presets():
    return _load_config_json("locations", "presets.json")


def _needs_location_presets(params):
    p = params or {}
    if p.get("scene_manifest") or p.get("location_spec"):
        return True
    s = str(p.get("set") or "").strip().lower()
    if not s or s in ("black", "lab", "track", "stadium", "diorama", "meadow", "tabletop", "street",
                      "gym", "bedroom", "apartment_night", "rain_street"):
        return False
    return True


def _load_prop_actions():
    return _load_config_json("prop_actions.json")


def _sim_fx_on(params):
    p = params or {}
    return bool(p.get("sim_fx")) or (bool(p.get("film_look")) and p.get("sim_fx") is not False)


def _sim_job_fields(params):
    """E4: bảng sim_kinds chỉ nhúng khi cờ sim_fx / film_look bật VÀ shot có hành động mô phỏng. Cờ tắt → hành động
    kind "sim" (splash/foam_on/steam/burn… vốn là no-op từ D3) giữ nguyên không vẽ gì, pour giữ dòng hạt cũ."""
    p = params or {}
    if not _sim_fx_on(p):
        return {}
    acts = (_load_prop_actions() or {}).get("actions") or {}
    used = False
    for pr in p.get("props") or []:
        for a in (pr.get("prop_actions") or []) if isinstance(pr, dict) else []:
            if not isinstance(a, dict):
                continue
            name = str(a.get("action") or a.get("name") or a.get("verb") or "").lower()
            d = {**(acts.get(name) or {}), **a}
            kind = str(d.get("kind") or name).lower()
            if kind == "sim" or d.get("sim_kind"):
                used = True
    if not used:
        return {}
    return {"sim_kinds": _load_config_json("sim_kinds.json"), "sim_fx": True}


def _needs_prop_actions(params):
    p = params or {}
    if p.get("motion_director"):
        return True
    for pr in p.get("props") or []:
        if isinstance(pr, dict) and pr.get("prop_actions"):
            return True
    return False


def _load_gestures():
    return _load_config_json("gestures.json")


def _load_art_direction():
    return _load_config_json("art_direction.json")


def _load_greeble_sets():
    return _load_config_json("greeble_sets.json")


def _load_detail_set():
    return _load_config_json("detail_set.json")


def _needs_detail_set(params, style=""):
    if isinstance(params, dict) and (params.get("detail_set") or params.get("greeble_wall") or params.get("diegetic")):
        return True
    if str(style or "").startswith("detail-"):
        return True
    p = os.path.join(ROOT, "brand", "motion_system.json")
    try:
        with open(p, encoding="utf-8") as fh:
            ms = json.load(fh)
        return bool((ms or {}).get("detail_set", False))
    except OSError:
        return False


def _needs_art_direction(params):
    if not isinstance(params, dict):
        return False
    if params.get("art_direction") or params.get("color_plan") or params.get("foreground_prop"):
        return True
    p = os.path.join(ROOT, "brand", "motion_system.json")
    try:
        with open(p, encoding="utf-8") as fh:
            ms = json.load(fh)
        return bool((ms or {}).get("art_direction", False))
    except OSError:
        return False


def _needs_gestures(params):
    p = params or {}
    if p.get("motion_director"):
        return True
    for pr in p.get("props") or []:
        if isinstance(pr, dict) and (pr.get("gestures") or pr.get("gesture")):
            return True
    return False


def _local_hdri(params):
    """E1: đường dẫn HDRI .hdr cục bộ cho shot film_day (chỉ khi cờ film_look bật và file thật sự có — không commit HDRI).
    Chọn theo `params.hdri` (tên file) nếu có, không thì file đầu tiên theo tên trong thư mục
    styles/film-day.json → world.hdri_dir."""
    p = params or {}
    if not p.get("film_look") or str(p.get("segment_look") or "") != "film_day":
        return None
    rel = "assets/lib/3d/polyhaven/hdri"
    sp = os.path.join(ROOT, "styles", "film-day.json")
    if os.path.exists(sp):
        with open(sp, encoding="utf-8") as fh:
            rel = ((json.load(fh).get("world") or {}).get("hdri_dir")) or rel
    base = os.path.join(ROOT, rel)
    if not os.path.isdir(base):
        return None
    files = sorted(f for f in os.listdir(base) if f.lower().endswith(".hdr"))
    want = str(p.get("hdri") or "")
    pick = next((f for f in files if f == want or os.path.splitext(f)[0] == want), files[0] if files else None)
    return "/" + "/".join([rel.strip("/"), pick]) if pick else None


def _rig_roles_for(params):
    """B3 (2D): bảng vai cho rig giấy cắt — {vai: cast_roles[vai].rig2d} — CHỈ các vai shot thật sự dùng
    (rig:<vai> hoặc args.outfit = <vai>), để job.json của shot không dùng vai giữ nguyên (job_hash không đổi)."""
    roles = (_load_cast_roles().get("roles") or {})
    if not roles:
        return {}
    blob = json.dumps(params or {}, ensure_ascii=False).lower()
    used = {k: v["rig2d"] for k, v in roles.items()
            if isinstance(v, dict) and v.get("rig2d") and (f'"{k}"' in blob or f"rig:{k}" in blob)}
    return used


def _html_needs_gestures(params):
    """D5 (2D): nhúng config/gestures.json khi cờ motion_director bật hoặc actor có `gestures`."""
    p = params or {}
    if p.get("motion_director"):
        return True
    return '"gestures"' in json.dumps(p, ensure_ascii=False)


def _hash_files(paths):
    h = hashlib.sha1()
    for p in sorted(paths):
        with open(p, "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()[:12]


def src_files(directory, exts):
    out = []
    for dp, dn, fn in os.walk(directory):
        dn[:] = [d for d in dn if d != "__pycache__"]
        out += [os.path.join(dp, f) for f in fn if f.endswith(exts)]
    return out


def save_job(spec, job):
    from vidlib.common import save_json  # noqa: PLC0415

    os.makedirs(spec.work, exist_ok=True)
    if spec.supersample and spec.engine in ("three", "html"):     # chỉ có trong job khi bật → job_hash cũ không đổi
        job["supersample"] = float(spec.supersample)
    p = os.path.join(spec.work, "job.json")
    save_json(p, job)
    return p


def load_job(job_path):
    with open(job_path, encoding="utf-8") as fh:
        return json.load(fh)


def job_hash(job):
    return hashlib.sha1(json.dumps(job, sort_keys=True).encode()).hexdigest()[:12]


def style_tokens(style, key):
    from vidlib import textstyle  # noqa: PLC0415

    return textstyle.load_style(style).get(key) or {}


def font_entries(style, key):
    """Font cho engine html/manim: font chữ chính của style + font mono (tuỳ chọn trong khối engine của style)."""
    from vidlib import textstyle  # noqa: PLC0415

    st = textstyle.load_style(style)
    tok = st.get(key) or {}
    main = tok.get("font") or st["font"]
    mono = tok.get("mono") or "RobotoMono-Variable.ttf"
    out = []
    for fam, fn in (("StyleFont", main), ("StyleMono", mono)):
        e = {"family": fam, "url": "/assets/fonts/" + fn, "file": fn}
        if "Variable" in fn:
            e["weight"] = "100 900"
        out.append(e)
    return out


# ---------------------------------------------------------------------------------------------------------------------
class BrowserEngine:
    """Engine chạy trong trình duyệt headless (three, html) — dùng chung harness vidlib/coderender.py."""

    name = ""
    page = ""

    def render(self, job_path, frames_dir, frames=None, log=print, workers=None):
        from vidlib import coderender  # noqa: PLC0415

        return coderender.render(job_path, frames_dir, frames, workers=workers or self.workers(), log=log)

    def workers(self):
        return None

    def meta(self, job_path):
        from vidlib import coderender  # noqa: PLC0415

        return coderender.meta(job_path)

    def text_crops(self, job_path, frames):
        from vidlib import coderender  # noqa: PLC0415

        return coderender.text_crops(job_path, frames)

    def text_audit(self, job_path, frames):
        from vidlib import coderender  # noqa: PLC0415

        return coderender.text_audit(job_path, frames)


class ThreeEngine(BrowserEngine):
    name, page = "three", "engines/three/index.html"

    def scenes(self):
        d = os.path.join(THREE_DIR, "scenes")
        return sorted(os.path.splitext(f)[0] for f in os.listdir(d) if f.endswith(".js"))

    def rev(self, scene=None):
        eng = THREE_DIR
        files = [os.path.join(ROOT, "lib", "motion", "motion.js")]
        files += [os.path.join(eng, f) for f in os.listdir(eng) if f.endswith((".js", ".html"))]
        sd = os.path.join(eng, "scenes")
        files += [os.path.join(sd, f) for f in os.listdir(sd) if f.endswith(".js") and (scene is None or f == f"{scene}.js")]
        return _hash_files(files)

    def job(self, spec):
        from vidlib import codeshot, textstyle, userassets  # noqa: PLC0415
        from vidlib.common import channel  # noqa: PLC0415

        st = textstyle.load_style(spec.style)
        w, cp = codeshot.world(spec.style)
        grid = {k: v for k, v in (channel().get("layout_grid") or {}).items() if not k.startswith("_")}
        job = {
            "scene": spec.scene,
            "params": userassets.resolve(spec.params or {}, "three"),   # "svg:<tên>" → icon_parts (ép khối)
            "frames": int(spec.frames),
            "fps": spec.fps,
            "width": spec.width,
            "height": spec.height,
            "world": w,
            "design_system": w.get("design_system"),
            "layout_grid": grid,
            "cast_palette": cp,
            "fonts": [{"family": "StyleFont", "url": "/assets/fonts/" + st["font"]}],
            "font_family": "StyleFont",
            "style": spec.style,
            "shot": spec.sid,
            "beat": spec.beat,
            "engine_rev": self.rev(spec.scene),
            **({"frame_fill": True} if (spec.params or {}).get("frame_fill") else {}),
            **({"visual_fix_a": True} if (spec.params or {}).get("visual_fix_a") else {}),
            **({"body_bright": True} if (spec.params or {}).get("body_bright") else {}),
            **({"vo": spec.vo} if spec.vo and (spec.params or {}).get("visual_fix_a") else {}),
            **({"hybrid_grammar": _load_hybrid_grammar()} if (spec.params or {}).get("hybrid_grammar") else {}),
            **({"grade_lock": True} if (spec.params or {}).get("grade_lock") else {}),
            **({"real_sizes": _load_real_sizes()}
               if ((spec.params or {}).get("physics_sanity") or (spec.params or {}).get("visual_fix_a")) else {}),
            **({"scene_manifest": True} if (spec.params or {}).get("scene_manifest") else {}),
            **({"film_look": True} if (spec.params or {}).get("film_look") else {}),
            **({"hdri": _local_hdri(spec.params)} if _local_hdri(spec.params) else {}),
            **({"outfit_kit": _load_outfit_kit(), "cast_roles": _load_cast_roles()}
               if spec.scene == "stage" and _needs_outfit_data(spec.params) else {}),
            **({"anatomy": _load_anatomy(),
                **({"bodyparts3d_models": _scan_bodyparts3d(_load_anatomy())}
                   if _scan_bodyparts3d(_load_anatomy()) else {})}
               if spec.scene == "stage" and _needs_anatomy_data(spec.params) else {}),
            **({"location_presets": _load_location_presets()}
               if spec.scene == "stage" and _needs_location_presets(spec.params) else {}),
            **({"prop_actions": _load_prop_actions()}
               if spec.scene == "stage" and _needs_prop_actions(spec.params) else {}),
            **({"gestures": _load_gestures()}
               if spec.scene == "stage" and _needs_gestures(spec.params) else {}),
            **({"art_direction": _load_art_direction()}
               if spec.scene == "stage" and _needs_art_direction(spec.params) else {}),
            **({"greeble_sets": _load_greeble_sets(), "detail_set": _load_detail_set()}
               if spec.scene == "stage" and _needs_detail_set(spec.params, spec.style) else {}),
            **({"materials3d": materials3d_library()} if spec.scene == "stage" else {}),
            **({"materials3d_living": materials3d_living()}
               if spec.scene == "stage" and _needs_living_materials(spec.params) else {}),
            **({"camera_moves": camera_moves_table()} if spec.scene == "stage" and _uses_camera_object(spec.params) else {}),
            **_blur_job_fields(spec.params),
            **(_sim_job_fields(spec.params) if spec.scene == "stage" else {}),
            **(_reveal_job_fields(spec.params) if spec.scene == "stage" else {}),
            **(_pathtrace_job_fields(spec.params) if spec.scene == "stage" else {}),
        }
        return save_job(spec, job)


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


def _reveal_job_fields(params):
    """E5: bảng reveals.json + micro_kits.json chỉ nhúng khi cờ in_place_reveals / film_look bật VÀ shot có reveals[]."""
    p = params or {}
    rv = p.get("reveals")
    if not (isinstance(rv, list) and rv):
        return {}
    if not (p.get("in_place_reveals") or (p.get("film_look") and p.get("in_place_reveals") is not False)):
        return {}
    out = {"reveals_cfg": _load_config_json("reveals.json")}
    if any(isinstance(r, dict) and r.get("type") == "micro_zoom" for r in rv):
        out["micro_kits"] = _load_config_json("micro_kits.json")
    return out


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
    kits = _load_config_json("micro_kits.json")
    tools = (_load_config_json("reveals.json").get("tools") or {})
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
    kinds = set((materials3d_living().get("decals") or {}).keys())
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


MATERIALS3D_PATH = os.path.join(ROOT, "config", "materials3d.json")
HERO_DETAIL_LEVELS = ("far", "mid", "macro")
LIGHT_RIG_NAMES = ("three_point", "rim_macro", "product_soft", "practical_night", "silhouette")
CAMERA_MOVES_PATH = os.path.join(ROOT, "config", "camera_moves.json")


def camera_moves_table():
    """E3: bảng move máy (config/camera_moves.json) — bỏ trường _doc khi nhúng vào job."""
    if not os.path.exists(CAMERA_MOVES_PATH):
        return {}
    with open(CAMERA_MOVES_PATH, encoding="utf-8") as fh:
        raw = json.load(fh)

    def strip(v):
        if isinstance(v, dict):
            return {k: strip(x) for k, x in v.items() if not str(k).startswith("_")}
        if isinstance(v, list):
            return [strip(x) for x in v]
        return v

    return strip(raw)


CAMERA_MOVES = tuple((camera_moves_table().get("moves") or {}).keys())


def _uses_camera_object(params):
    cam = (params or {}).get("camera")
    return isinstance(cam, dict) and bool(cam)


def _render_budget():
    p = os.path.join(ROOT, "brand", "motion_system.json")
    if not os.path.exists(p):
        return {}
    with open(p, encoding="utf-8") as fh:
        return dict(json.load(fh).get("render_budget") or {})


def _blur_job_fields(params):
    """E3: trường nhoè màn trập chỉ nhúng khi cờ shutter_blur bật (hoặc film_look bật mà shutter_blur không tắt hẳn)."""
    p = params or {}
    on = bool(p.get("shutter_blur")) or (bool(p.get("film_look")) and p.get("shutter_blur") is not False)
    if not on:
        return {}
    rb = _render_budget()
    return {"shutter_blur": True, "motion_blur_subframes": int(rb.get("motion_blur_subframes") or 6),
            "render_budget": {k: v for k, v in rb.items() if not str(k).startswith("_")}}


def _pathtrace_job_fields(params):
    """E7: path tracer chỉ cho shot hero đánh dấu (`pathtrace_shot`) KHI cờ pathtrace bật; ngoài ra job không đổi."""
    p = params or {}
    if not (p.get("pathtrace") and p.get("pathtrace_shot")):
        return {}
    cfg = _load_config_json("pathtrace.json")
    rb = _render_budget()
    return {"pathtrace": True, "pathtrace_module": cfg.get("module") or "vendor/three-gpu-pathtracer/build/index.module.js",
            "pathtrace_denoise": cfg.get("denoise") or {"blur_px": 0.6, "mix": 0.5},
            **({"pathtrace_tiles": cfg["tiles"]} if cfg.get("tiles") else {}),
            "render_budget": {k: v for k, v in rb.items() if not str(k).startswith("_")}}


def materials3d_library():
    """Tải bảng vật liệu PBR (config/materials3d.json) — bỏ trường _doc/source khi nhúng vào job.json."""
    if not os.path.exists(MATERIALS3D_PATH):
        return {}
    with open(MATERIALS3D_PATH, encoding="utf-8") as fh:
        raw = json.load(fh).get("materials") or {}
    return {k: {mk: mv for mk, mv in v.items() if mk != "source" and not mk.startswith("_")}
            for k, v in raw.items() if isinstance(v, dict)}


def _materials3d_raw():
    if not os.path.exists(MATERIALS3D_PATH):
        return {}
    with open(MATERIALS3D_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def materials3d_living():
    """E2: khối 'chất liệu sống' nhúng vào job (preset ghi đè + anatomy_map + loại decal) — chỉ khi cờ bật / được dùng."""
    raw = _materials3d_raw()
    strip = lambda d: {k: {mk: mv for mk, mv in v.items() if mk != "source" and not mk.startswith("_")}  # noqa: E731
                       for k, v in (d or {}).items() if isinstance(v, dict) and not k.startswith("_")}
    return {
        "presets": strip(raw.get("living")),
        "anatomy_map": dict(raw.get("anatomy_map") or {}),
        "decals": strip((raw.get("decals") or {}).get("kinds")),
    }


def living_only_names():
    """Tên vật liệu chỉ có trong khối 'living' (vd organ_wet, soap_foam) — dùng chúng thì phải nhúng khối living."""
    raw = _materials3d_raw()
    return set((raw.get("living") or {}).keys()) - set((raw.get("materials") or {}).keys())


def _needs_living_materials(params):
    """Cờ living_materials / film_look bật, hoặc params dùng decal / tên vật liệu chỉ có ở preset sống.
    Storyboard cũ (không cờ, không tên mới) → không nhúng gì → job_hash giữ nguyên."""
    p = params or {}
    if p.get("living_materials") or p.get("film_look") or p.get("decals") or p.get("reveals"):
        return True
    blob = json.dumps(p, ensure_ascii=False)
    return any(f'"{n}"' in blob for n in living_only_names())


def materials3d_vocab():
    return tuple(sorted(set(materials3d_library().keys()) | living_only_names()))


def stage_hero_errors(params):
    """Vòng 28 (WP-1..3) — kiểm `material`, `detail`, `light_rig`, `camera` object (`lens`/`move`/`aperture`), `explode`."""
    p, errs = params or {}, []
    mats = set(materials3d_vocab())
    lr = p.get("light_rig")
    if lr is not None:
        lr_name = lr if isinstance(lr, str) else (lr.get("name") if isinstance(lr, dict) else None)
        if not lr_name or lr_name not in LIGHT_RIG_NAMES:
            errs.append(f"stage: light_rig '{lr_name}' không hợp lệ (có: {' | '.join(LIGHT_RIG_NAMES)}).")
    cam = p.get("camera")
    if isinstance(cam, dict):
        mv = cam.get("move")
        if mv is not None and mv not in CAMERA_MOVES:
            errs.append(f"stage: camera.move '{mv}' không hợp lệ (có: {' | '.join(CAMERA_MOVES)}).")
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
    with open(os.path.join(THREE_DIR, "physics.js"), encoding="utf-8") as fh:
        src = fh.read()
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
    with open(os.path.join(THREE_DIR, "creatures.js"), encoding="utf-8") as fh:
        src = fh.read()
    with open(os.path.join(THREE_DIR, "props.js"), encoding="utf-8") as fh:
        psrc = fh.read()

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
    presets = (_load_location_presets() or {}).get("presets") or {}
    taken = set(cinema_sets())
    return tuple(k for k in presets if not k.startswith("_") and k not in taken)


def cinema_sets():
    """Bối cảnh vòng 25 (engines/three/cinema.js → SET_BUILDERS)."""
    import re  # noqa: PLC0415
    with open(os.path.join(THREE_DIR, "cinema.js"), encoding="utf-8") as fh:
        m = re.search(r"export const SET_BUILDERS = \{([^}]*)\}", fh.read())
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


class HtmlEngine(BrowserEngine):
    name, page = "html", "engines/html/index.html"

    def scenes(self):
        from engines import html  # noqa: PLC0415

        return list(html.BEATS)

    def rev(self, scene=None):
        return _hash_files(
            src_files(os.path.join(ROOT, "engines", "html"), (".js", ".html"))
            + [os.path.join(ROOT, "lib", "motion", "motion.js")]
        )

    def workers(self):
        from engines import html  # noqa: PLC0415

        return html.workers()

    def job(self, spec):
        from vidlib import codeshot, lang, userassets  # noqa: PLC0415
        from vidlib.common import channel  # noqa: PLC0415

        look = {
            k: v for k, v in style_tokens(spec.style, "html").items() if not k.startswith("_") and k not in ("font", "mono")
        }
        params = userassets.resolve(spec.params or {}, "html")    # "svg:<tên>" → parts · lottie/rive → URL
        if spec.index and "index" not in params:
            params["index"] = spec.index
        cfg = channel()
        grid = {k: v for k, v in (cfg.get("layout_grid") or {}).items() if not k.startswith("_")}
        job = {
            "engine": "html",
            "page": self.page,
            "scene": spec.scene,
            "params": params,
            "frames": int(spec.frames),
            "fps": spec.fps,
            "width": spec.width,
            "height": spec.height,
            "look": look,
            "design_system": codeshot.design_system_of(spec.style),
            "layout_grid": grid,
            "fonts": font_entries(spec.style, "html"),
            "safe": {k: v for k, v in cfg.get("safe_zone", {}).items() if not k.startswith("_")},
            "locale": lang.locale().replace("_", "-"),
            "style": spec.style,
            "shot": spec.sid,
            "beat": spec.beat,
            "engine_rev": self.rev(),
        }
        rr = _rig_roles_for(params)
        if rr:
            job["rig_roles"] = rr
        if _html_needs_gestures(params):
            job["gestures"] = _load_gestures()
        # PHẦN W1/W4/W5: nạp dữ liệu set_dressing_2d, card_finish, ambient_motion từ config/*.json (không hardcode JS)
        from vidlib.common import CONFIG_DIR, load_json  # noqa: PLC0415
        bd = params.get("backdrop")
        bd_kind = bd.get("kind") if isinstance(bd, dict) else (bd if isinstance(bd, str) else None)
        if bd_kind:
            sd2d = (load_json(os.path.join(CONFIG_DIR, "set_dressing_2d.json"), {}) or {}).get("backdrops") or {}
            if bd_kind in sd2d:
                params["_set_dressing_2d"] = sd2d[bd_kind]
        if params.get("ambient"):
            amb_cfg = load_json(os.path.join(CONFIG_DIR, "ambient_motion.json"), {}) or {}
            job["ambient_motion"] = amb_cfg
        if params.get("detail_scenes") or spec.scene in ("ui_mock", "checklist"):
            job["card_finish"] = load_json(os.path.join(CONFIG_DIR, "card_finish.json"), {}) or {}
        if spec.scene == "geo_map":
            ne_path = os.path.join(ROOT, "vendor", "geo", "ne_110m_countries.geojson")
            if os.path.isfile(ne_path):
                job["geo_countries"] = load_json(ne_path, {}) or {}
        return save_job(spec, with_spine(job, spec))


def with_spine(job, spec):
    """"Một cú máy liền" (vidlib/spine.py): ghi spine vào job + frame QA đọc chữ lúc camera đứng yên (ngoài chặng bay)."""
    if spec.spine:
        job["spine"] = spec.spine
        lw = int(spec.spine.get("L", 9))
        job["qa_frames"] = sorted({max(0, min(spec.frames - 1, lw + (spec.frames - 2 * lw) // 2)),
                                   max(0, spec.frames - lw - 2)})
    return job


class ManimEngine:
    name = "manim"

    def scenes(self):
        from engines import manim as m  # noqa: PLC0415

        return list(m.BEATS)

    def rev(self, scene=None):
        return _hash_files(src_files(os.path.join(ROOT, "engines", "manim"), (".py",)))

    def job(self, spec):
        from engines import manim as m  # noqa: PLC0415

        return save_job(spec, with_spine(m.job(spec, self.rev()), spec))

    def render(self, job_path, frames_dir, frames=None, log=print, workers=None):
        from engines import manim as m  # noqa: PLC0415

        return m.render(job_path, frames_dir, log=log)

    def meta(self, job_path):
        from engines import manim as m  # noqa: PLC0415

        return m.meta(job_path)

    def text_crops(self, job_path, frames):
        from engines import manim as m  # noqa: PLC0415

        return m.text_crops(job_path, frames)


class BoardEngine:
    """Engine board dựng từ `board.json` (vidlib/boardplan.py sinh từ storyboard + timeline + VO) — một camera cho cả video
    nên không có job riêng từng shot. Adapter bọc `engines.board.render` để cùng trả về Clip: spec.params =
    {"board": <board.json>, "f0": frame đầu, "f1": frame cuối (không gồm)}."""

    name = "board"

    def scenes(self):
        from vidlib.storyboard import RECIPES  # noqa: PLC0415

        return list(RECIPES)

    def rev(self, scene=None):
        return _hash_files(src_files(os.path.join(ROOT, "engines", "board"), (".py",)))

    def job(self, spec):
        return save_job(
            spec,
            {
                "engine": "board",
                "scene": spec.scene,
                "params": spec.params,
                "frames": int(spec.frames),
                "fps": spec.fps,
                "shot": spec.sid,
                "engine_rev": self.rev(),
            },
        )

    def render(self, job_path, frames_dir, frames=None, log=print, workers=None):
        import time  # noqa: PLC0415

        from engines.board import render as brender  # noqa: PLC0415

        p = load_job(job_path)["params"]
        t0 = time.time()
        brender.frames(p["board"], int(p["f0"]), int(p["f1"]), frames_dir)
        n = int(p["f1"]) - int(p["f0"])
        dt = time.time() - t0
        return {
            "frames": n,
            "rendered": n,
            "sec": round(dt, 2),
            "sec_per_frame": round(dt / max(1, n), 3),
            "workers": 1,
            "gl": "opencv",
        }

    def meta(self, job_path):
        return {"cues": [], "texts": []}

    def text_crops(self, job_path, frames):
        return []


def _make_engines():
    from engines.remotion import RemotionEngine  # noqa: PLC0415

    return {
        "three": ThreeEngine(),
        "html": HtmlEngine(),
        "manim": ManimEngine(),
        "board": BoardEngine(),
        "remotion": RemotionEngine(),
    }


_ENGINES = _make_engines()


def get(name):
    if name not in _ENGINES:
        raise ValueError(f"Không có engine '{name}' (có: {', '.join(_ENGINES)}).")
    return _ENGINES[name]


def engine_of_job(job_path):
    return load_job(job_path).get("engine") or "three"


def have_all(frames_dir, n):
    return all(os.path.exists(os.path.join(frames_dir, f"f{f:04d}.jpg")) for f in range(n))


def encode(frames_dir, n, fps, out, crf=None):
    """Thư mục frame → MP4 đúng n frame (đúng thời lượng n/fps). Ghi tạm rồi đổi tên; ffmpeg lỗi → ném lỗi."""
    from vidlib import encode as enc  # noqa: PLC0415
    from vidlib.common import ffbin, replace_retry  # noqa: PLC0415

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    tmp = out + ".part.mp4"
    subprocess.run(
        [ffbin("ffmpeg"), "-y", "-v", "error", "-framerate", str(fps), "-start_number", "0",
         "-i", os.path.join(frames_dir, "f%04d.jpg"), "-frames:v", str(n), "-vf", enc.JPEG_TO_YUV,
         *enc.video_args("intermediate", fps, crf), "-r", str(fps), *enc.mux_args(), tmp],
        check=True, timeout=max(120, n * 2),
    )
    replace_retry(tmp, out)
    return out


def render_clip(spec, mp4=True, log=print, workers=None):
    """ShotSpec → Clip (frame đủ + MP4 đúng thời lượng + frame đầu/cuối).
    RESUME: frame đã có của cùng job không render lại."""
    from PIL import Image  # noqa: PLC0415

    eng = get(spec.engine)
    job_path = eng.job(spec)
    frames_dir = os.path.join(spec.work, "frames")
    stats = {"rendered": 0}
    stamp = os.path.join(frames_dir, "_job.hash")
    same = os.path.exists(stamp) and open(stamp).read().strip() == job_hash(load_job(job_path))
    if not (same and have_all(frames_dir, spec.frames)):
        stats = eng.render(job_path, frames_dir, None, log=log, workers=workers)
    clip = Clip(spec.sid, spec.engine, frames_dir, int(spec.frames), stats=stats)
    for attr, f in (("first_frame", 0), ("last_frame", spec.frames - 1)):
        dst = os.path.join(spec.work, f"{attr.split('_')[0]}.png")
        Image.open(os.path.join(frames_dir, f"f{f:04d}.jpg")).convert("RGB").save(dst)
        setattr(clip, attr, dst)
    if mp4:
        clip.mp4 = encode(frames_dir, spec.frames, spec.fps, os.path.join(spec.work, "clip.mp4"))
    return clip
