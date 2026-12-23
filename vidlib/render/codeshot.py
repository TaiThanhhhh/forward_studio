"""Đường dựng "code-animated shot" (mode: code) — cầu nối storyboard ↔ engine three.js (engines/three/).

Shot code khai báo:  "mode": "code", "code": {"scene": "<engines/three/scenes/*.js>", "params": {...}}
Ý tưởng mới dùng cảnh tổng quát `stage` (đạo cụ + keyframe bằng dữ liệu, schema ở đầu engines/three/scenes/stage.js);
các cảnh khác là preset có tham số.
- job.json: cảnh + params + số frame (theo timeline) + palette/ink/font của STYLE video → cùng palette, cùng độ dày
  nét với shot Flow cạnh nó (styles/<style>.json → world, cast_palette).
- Frame render ở work/code/<sid>/fNNNN.jpg (coderender: song song + RESUME).
- export_frame(): xuất một frame của shot code làm ảnh Start/End cho shot Flow nối liền (hai đường dựng tham chiếu
  lẫn nhau).
"""
import contextlib
import os

from engines import adapter

from .. import coderender, textstyle  # noqa: F401 — coderender: nơi khác gọi codeshot.coderender.job_hash
from ..common import FPS, H, ROOT, W, StudioError, load_json
from ..plan import color_rules
from . import auditcache

SCENES_DIR = os.path.join(ROOT, "engines", "three", "scenes")

# Từ khoá → cảnh code nên dùng (storyboard tự chọn mode code cho cảnh Flow làm kém)
AUTO_SCENES = [
    (("balance scale", "weighing scale", "scale pan", "on a scale", " scale "), "scale"),
    (("thermometer", "temperature reading", "°c reading"), "thermometer"),
    (("pressure gauge", "dial gauge", "gauge"), "gauge"),
    (("vacuum chamber", "bell jar"), "vacuum"),
    (("next experiment", "outro", "loop back"), "outro"),
]
WEAK_FOR_FLOW = ("diagram", "cross-section", "cross section", "cutaway", "to scale", "size comparison", "ruler",
                 "measuring", "gauge", "thermometer", "counter", "readout", "scale", "label", "sign that says",
                 "written", "text on", "chart", "graph")


def engine_rev(scene=None, engine=None):
    """Hash mã engine (engine=None: gộp cả ba engine xuất frame — dùng cho dấu vân tay render) + file cảnh `scene`
    — đưa vào job để RESUME không dùng lại frame của engine cũ, mà thêm/sửa cảnh KHÁC không làm render lại."""
    if engine:
        return adapter.get(engine).rev(scene)
    return "-".join(adapter.get(e).rev(scene if e == "three" else None) for e in adapter.FRAME_ENGINES)


def scenes(engine="three"):
    return adapter.get(engine).scenes()


def _looks_html(scene, params):
    """Cảnh trùng tên ở three.js và html (scale, outro): params có trường bắt buộc của beat html mà cảnh three.js
    không khai trong dòng `// params:` → shot này viết cho html (video trộn nhiều engine, style code_engine = three)."""
    from engines import html  # noqa: PLC0415
    need = [k for k in html.PARAMS.get(scene, ((),))[0] if params.get(k) not in (None, "", [], {})]
    if not need:
        return False
    three_keys = adapter.three_param_names(scene)
    return any(k not in three_keys for k in need)


def engine_of(shot, style=None):
    """Engine dựng một shot code: `code.engine` tường minh → engine đó (riêng `remotion` tự rơi về `html` nếu thiếu
    Node/remotion hoặc beat không có trong Remotion); không ghi → three nếu cảnh có trong engines/three/scenes, ngược
    lại engine của style (`code_engine` trong styles/<style>.json); beat mà engine đó không có → html."""
    from engines import remotion as rem_eng  # noqa: PLC0415

    c = shot.get("code") or {}
    sc = c.get("scene")
    e = c.get("engine")
    if e == "remotion":
        if rem_eng.available() and sc in scenes("remotion"):
            return "remotion"
        return "html" if sc in scenes("html") else "remotion"
    if e in adapter.ENGINE_NAMES:
        return e
    if not sc:
        return None
    pref = None
    if style and style != "auto":
        with contextlib.suppress(Exception):
            pref = textstyle.load_style(style).get("code_engine")
    if pref == "remotion" and rem_eng.available() and sc in scenes("remotion"):
        return "remotion"
    if pref in ("html", "manim", "remotion"):         # style dựng bằng engine mới: beat trùng tên (outro, scale) thuộc về nó
        for cand in (pref, "html"):
            if cand == "remotion" and not rem_eng.available():
                continue
            if sc in scenes(cand):
                return cand
    if sc in scenes("three"):
        if sc in scenes("html") and _looks_html(sc, c.get("params") or {}):
            return "html"                             # video trộn engine: `scale` kiểu thang kích thước (items) là html
        return "three"
    for cand in ("html", "manim", "remotion"):
        if cand == "remotion" and not rem_eng.available():
            continue
        if sc in scenes(cand):
            return cand
    return "three"


def is_3d(shot):
    """Shot code xuất frame riêng (three.js, html hoặc manim) → work/code/<sid>/frames. (Tên giữ từ vòng 5.)"""
    c = shot.get("code") or {}
    return bool(c.get("scene")) and c.get("engine") != "board"


def is_board(shot):
    """Shot dựng bằng engine board (engines/board/, Python) — engine thứ hai của mode: code."""
    return (shot.get("code") or {}).get("engine") == "board" and not is_3d(shot)


def board_frames_dir(proj, sid):
    return os.path.join(proj, "work", "board", "frames", sid)


def have_all_dir(d, n):
    return all(os.path.exists(os.path.join(d, f"f{f:04d}.jpg")) for f in range(n))


def suggest(shot):
    """(scene hoặc None, lý do) — cảnh mà Flow hay làm kém: sơ đồ, cân/thước/nhiệt kế/bộ đếm, chữ trong cảnh."""
    txt = " ".join([shot.get("subject", ""), shot.get("start_frame", {}).get("desc", ""),
                    " ".join(a.get("do", "") if isinstance(a, dict) else str(a) for a in shot.get("action") or [])]).lower()
    txt = f" {txt} "
    for keys, scene in AUTO_SCENES:
        if any(k in txt for k in keys) and scene in scenes():
            return scene, f"'{next(k for k in keys if k in txt).strip()}' → cảnh code '{scene}'"
    hit = next((k for k in WEAK_FOR_FLOW if k in txt), None)
    return None, (f"'{hit}' — Flow hay làm kém loại cảnh này: dùng mode code, cảnh 'stage' (ghép đạo cụ bằng dữ liệu)"
                  if hit else "")


CARTOON_LOOKS = (
    "retro90",
    "psx",
    "comic",
    "story",
    "cutout",
    "pixel16",
    "sprite8",
    "paper_cutout",
    "sticker",
)


def character_style_of(style, st=None):
    """'cartoon' cho style hoạt hình/retro; mặc định 'editorial' cho các style người lớn (Vox/Flat/Swiss/HUD/Clay...)."""
    st = st if st is not None else textstyle.load_style(style)
    explicit = st.get("character_style") or (st.get("world") or {}).get("character_style")
    if explicit in ("editorial", "cartoon"):
        return explicit
    sid = str(style or "").lower()
    html_look = str((st.get("html") or {}).get("look") or "").lower()
    l3d_raw = (st.get("world") or {}).get("look3d")
    l3d = str(l3d_raw.get("kind") if isinstance(l3d_raw, dict) else (l3d_raw or "")).lower()
    if html_look in CARTOON_LOOKS or l3d in CARTOON_LOOKS:
        return "cartoon"
    if any(tok in sid for tok in (*CARTOON_LOOKS, "paper-cutout", "cartoon")):
        return "cartoon"
    return "editorial"


def design_system_of(style, st=None, world_colors=None):
    """Bảng token nhận diện chung (Shared Visual Identity) để đồng bộ nhân vật & môi trường giữa 2D, 2.5D và 3D."""
    st = st if st is not None else textstyle.load_style(style)
    html_cfg = st.get("html") or {}
    pal = html_cfg.get("palette") or st.get("palette") or {}
    look = html_cfg.get("look", "flat")
    def_roles = {"zoom": {"hot": "c", "cold": "b", "accent": "a"},
                 "flow": {"hot": "b", "cold": "ink", "accent": "a"}}.get(
        look, {"hot": "a", "cold": "b", "accent": "a" if look in ("hud", "boil", "sticker", "swiss", "picto") else "c"}
    )
    roles = {**def_roles, **(html_cfg.get("roles") or {})}
    wc = world_colors or (st.get("world") or {}).get("colors") or {}
    ink = pal.get("ink") or wc.get("white") or "#ECEAE2"
    acc = pal.get(roles["accent"]) or wc.get("accent") or pal.get("a") or "#E8B84B"
    hot = pal.get(roles["hot"]) or wc.get("danger") or pal.get("a") or "#DF4B3C"
    cold = pal.get(roles["cold"]) or wc.get("water") or pal.get("b") or acc
    ds_ov = st.get("design_system") or {}
    char_style = character_style_of(style, st)
    return {
        "character_style": char_style,
        "actor_a": ds_ov.get("actor_a") or cold,
        "actor_b": ds_ov.get("actor_b") or acc,
        "actor_neutral": ds_ov.get("actor_neutral") or ink,
        "heat_glow": ds_ov.get("heat_glow") or "#E8523A",
        "hot": hot,
        "env_ground": ds_ov.get("env_ground") or "#2B4C3B",
        "env_foliage": ds_ov.get("env_foliage") or "#284A39",
        "env_track": ds_ov.get("env_track") or "#943F30",
    }


def world(style):
    import copy  # noqa: PLC0415

    st = textstyle.load_style(style)
    base = textstyle.load_style("forward")
    if st.get("world"):
        w = copy.deepcopy(st["world"])
        cp = copy.deepcopy(st.get("cast_palette") or base.get("cast_palette") or {})
    else:
        w = copy.deepcopy(base.get("world") or {})
        cp = copy.deepcopy(base.get("cast_palette") or {})
        html_cfg = st.get("html") or {}
        pal = html_cfg.get("palette") or st.get("palette") or {}
        look = html_cfg.get("look", "flat")
        def_roles = {"zoom": {"hot": "c", "cold": "b", "accent": "a"},
                     "flow": {"hot": "b", "cold": "ink", "accent": "a"}}.get(
            look, {"hot": "a", "cold": "b", "accent": "a" if look in ("hud", "boil", "sticker", "swiss", "picto") else "c"}
        )
        roles = {**def_roles, **(html_cfg.get("roles") or {})}
        ink = pal.get("ink") or "#FFFFFF"
        acc = pal.get(roles["accent"]) or pal.get("a") or "#1849F7"
        hot = pal.get(roles["hot"]) or pal.get("a") or "#FF3B30"
        cold = pal.get(roles["cold"]) or pal.get("b") or acc
        c = w.setdefault("colors", {})
        c.update({"white": ink, "chalk": ink, "label": ink, "dial": ink, "accent": acc, "accent_glow": acc,
                  "danger": hot, "water": cold})
        c.setdefault("orange", "#FF9A3D")
        w.setdefault("ink", {}).update({"color": "#000000", "rim": ink})
        w.setdefault("lights", {})["rim"] = 2.0
        cp.update({"body": ink, "accent": acc, "rim": ink})
        cp = st.get("cast_palette") or cp
    ds = design_system_of(style, st, w.get("colors"))
    w["character_style"] = ds["character_style"]
    w["design_system"] = ds
    c = w.setdefault("colors", {})
    for tok in ("actor_a", "actor_b", "actor_neutral", "heat_glow"):
        c.setdefault(tok, ds[tok])
    return w, cp


def font_entry(style):
    st = textstyle.load_style(style)
    return {"family": "StyleFont", "url": "/assets/fonts/" + st["font"]}


def code_dir(proj, sid):
    return os.path.join(proj, "work", "code", sid)


def spec_for(proj, sb, shot, n_frames, style, spine=None, vo=None, seg=None, word_events=None):
    """Shot trong storyboard → ShotSpec của adapter chung (engines/adapter.py).

    Vòng 28 (WP-4): nếu `params` có mốc dạng từ `at: {"word": ...}`, `wordsync.resolve_shot_params`
    sẽ đổi sang `u`/frame TRƯỚC khi ghi `job.json` (không để mốc từ lọt vào engine).
    """
    if not is_3d(shot):
        raise StudioError(f"{shot['id']}: shot code cần 'code': {{'scene': …}} (có: {', '.join(scenes())}).")
    eng = engine_of(shot, style)
    scene = shot["code"]["scene"]
    if scene not in scenes(eng):
        raise StudioError(f"{shot['id']}: engine {eng} không có cảnh/beat '{scene}' (có: {', '.join(scenes(eng))}).")
    ids = [s["id"] for s in (sb or {}).get("shots", [])]
    shot_idx = ids.index(shot["id"]) if shot["id"] in ids else None
    index = [shot_idx + 1, len(ids)] if shot_idx is not None else None
    params = dict(shot["code"].get("params") or {})
    qa_arc = (sb or {}).get("question_arc") or {}
    ans_sid = qa_arc.get("answer_shot")
    if ans_sid and ans_sid in ids and shot_idx is not None and "accent_on" not in params:
        params["accent_on"] = shot_idx >= ids.index(ans_sid) or color_rules.identity_colors(sb)
    # Cờ hình (brand/motion_system.json, mặc định tắt để không đổi baseline)
    ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    ff_flag = shot.get("frame_fill")
    if ff_flag is None:
        ff_flag = (sb or {}).get("frame_fill")
    if ff_flag is None:
        ff_flag = ms.get("frame_fill", False)
    if ff_flag:
        params["frame_fill"] = True
        if shot.get("fill") is not None and "fill" not in params:
            params["fill"] = float(shot["fill"])
        elif shot_idx == 0 and "fill" not in params:
            params["fill"] = 0.70
    pl_flag = shot.get("place_layers")
    if pl_flag is None:
        pl_flag = (sb or {}).get("place_layers")
    if pl_flag is None:
        pl_flag = ms.get("place_layers", False)
    if pl_flag:
        params["place_layers"] = True
        if shot.get("place") and "place" not in params:
            params["place"] = shot["place"]
        if shot.get("foreground") and "foreground" not in params:
            params["foreground"] = shot["foreground"]
    hg_flag = shot.get("hybrid_grammar")
    if hg_flag is None:
        hg_flag = (sb or {}).get("hybrid_grammar")
    if hg_flag is None:
        hg_flag = ms.get("hybrid_grammar", False)
    if hg_flag:
        params["hybrid_grammar"] = True
    gl_flag = shot.get("grade_lock")
    if gl_flag is None:
        gl_flag = (sb or {}).get("grade_lock")
    if gl_flag is None:
        gl_flag = ms.get("grade_lock", False)
    if gl_flag:
        params["grade_lock"] = True
    fr_flag = shot.get("face_react")
    if fr_flag is None:
        fr_flag = (sb or {}).get("face_react")
    if fr_flag is None:
        fr_flag = ms.get("face_react", False)
    if fr_flag and (shot.get("shot_type") == "face_react" or shot.get("beat") == "face_react" or params.get("face_react")):
        params["face_react"] = True
    ps_flag = shot.get("physics_sanity")
    if ps_flag is None:
        ps_flag = (sb or {}).get("physics_sanity")
    if ps_flag is None:
        ps_flag = ms.get("physics_sanity", False)
    if ps_flag:
        params["physics_sanity"] = True
    vfa_flag = shot.get("visual_fix_a")
    if vfa_flag is None:
        vfa_flag = (sb or {}).get("visual_fix_a")
    if vfa_flag is None:
        vfa_flag = ms.get("visual_fix_a", False)
    if vfa_flag:
        params["visual_fix_a"] = True
    bb_flag = shot.get("body_bright")
    if bb_flag is None:
        bb_flag = (sb or {}).get("body_bright")
    if bb_flag is None:
        bb_flag = ms.get("body_bright", False)
    if bb_flag:
        params["body_bright"] = True
    # PHẦN B/D/E/F: cờ chỉ được ghi vào params khi BẬT (shot → storyboard → motion_system) để job_hash không đổi khi tắt
    for fl in PASS_FLAGS:
        # E7: `pathtrace: true` trên SHOT là dấu shot hero, không phải cờ — cờ chỉ lấy từ storyboard / motion_system
        v = shot.get(fl) if fl != "pathtrace" else None
        if v is None:
            v = (sb or {}).get(fl)
        if v is None:
            v = ms.get(fl, False)
        if v:
            params[fl] = True
        elif fl == "pathtrace":
            params.pop("pathtrace", None)                            # cờ tắt thắng mọi ghi tay trong code.params
    if params.get("pathtrace") and (shot.get("pathtrace") or params.get("pathtrace_shot")):
        params["pathtrace_shot"] = True
    elif "pathtrace_shot" in params and not params.get("pathtrace"):
        params.pop("pathtrace_shot")                                 # cờ tắt → không dấu vết trong job
    if params.get("film_look") and shot.get("segment_look") and "segment_look" not in params:
        params["segment_look"] = shot["segment_look"]
    from .. import wordsync  # noqa: PLC0415
    if wordsync.has_word_at(params):
        shot_ctx = dict(shot)
        shot_ctx["shot_idx"] = shot_idx
        shot_ctx["seg"] = dict(seg or {"n": int(n_frames), "dur": int(n_frames) / float(FPS)})
        params, evs = wordsync.resolve_shot_params(params, shot_ctx, vo, fps=FPS)
        if word_events is not None:
            word_events.extend(evs)
    return adapter.ShotSpec(sid=shot["id"], engine=eng, scene=scene, params=params,
                            frames=int(n_frames), fps=FPS, width=W, height=H, style=style,
                            work=code_dir(proj, shot["id"]), beat=shot.get("beat"), index=index, spine=spine,
                            vo=str(shot.get("vo") or "") if vfa_flag else None)


PASS_FLAGS = ("scene_manifest", "motion_director", "film_look", "film_day_look", "living_materials", "shutter_blur",
              "sim_fx", "in_place_reveals", "film_pacing", "pathtrace", "story_film")


def job_for(proj, sb, shot, n_frames, style, spine=None, vo=None, seg=None, word_events=None):
    """Ghi work/code/<sid>/job.json (three | html | manim | remotion). Trả về đường dẫn."""
    eng = engine_of(shot, style) if is_3d(shot) else None
    if eng == "manim" and spine:     # Manim chỉ cần vị trí ô hàng xóm để bay camera (nội dung hàng xóm không đổi hash)
        spine = {k: v for k, v in spine.items() if k not in ("prev", "next")} | {
            side: {"n": spine[side]["n"], "tile": spine[side]["tile"]} for side in ("prev", "next") if spine.get(side)}
    spec = spec_for(proj, sb, shot, n_frames, style, spine=spine if eng in SPINE_ENGINES else None,
                    vo=vo, seg=seg, word_events=word_events)
    from . import supersample  # noqa: PLC0415
    if supersample.enabled(sb):
        ids = [s["id"] for s in (sb or {}).get("shots", [])]
        idx = ids.index(shot["id"]) if shot["id"] in ids else -1
        if supersample.should_supersample({**shot, "code": {**(shot.get("code") or {}), "params": spec.params}}, idx):
            spec.supersample = float(supersample.cfg().get("scale_factor", 1.5))
    return adapter.get(spec.engine).job(spec)


SPINE_ENGINES = ("html", "manim", "remotion")


def take_shot(sb, shot, segs):
    """Vòng 25 — "một cú máy": shot có code.params.take = "<id>" lấy params chung ở storyboard.takes[id] (cùng thế giới,
    cùng đường máy; khoá có thể ghi {shot: "C03", u}) + `clock` {offset, total, shots} theo timeline → các shot render
    riêng nhưng nối khít frame. Trả về bản sao shot (không sửa storyboard)."""
    import copy  # noqa: PLC0415

    p = ((shot.get("code") or {}).get("params")) or {}
    tid = p.get("take")
    if not tid:
        return shot
    takes = (sb or {}).get("takes") or {}
    if tid not in takes:
        raise StudioError(f"{shot['id']}: take '{tid}' không có trong storyboard.takes (có: {', '.join(takes) or '—'}).")
    members = [s for s in sb["shots"]
               if (((s.get("code") or {}).get("params")) or {}).get("take") == tid and s["id"] in segs]
    if not members or shot["id"] not in segs:
        return shot
    t0 = min(int(segs[m["id"]]["start_f"]) for m in members)
    shots = {m["id"]: [int(segs[m["id"]]["start_f"]) - t0, int(segs[m["id"]]["n"])] for m in members}
    total = max(a + n for a, n in shots.values())
    merged = copy.deepcopy(takes[tid])
    merged.update({k: v for k, v in p.items() if k != "take"})
    merged["clock"] = {"offset": shots[shot["id"]][0], "total": total, "shots": shots}
    if merged.get("flight"):                          # D-039: quầng sáng đổi dần theo cả cú máy, không nhảy ở ranh giới cảnh
        merged.pop("camera_carry", None)
        plans = [(shots[m["id"]], m["code"]["params"].get("color_plan") or {}) for m in members]
        merged["halo_track"] = [
            {"f": a + n / 2, "halo": float(q.get("halo", 1.0)), "warm": q.get("halo_warm")} for (a, n), q in plans
        ]
    out = copy.deepcopy(shot)
    out.setdefault("code", {})["params"] = merged
    out["code"].setdefault("scene", "stage")
    return out   # engine đi được trong "một cú máy liền" (manim: hậu kỳ affine, xem spine.travel_matrix)


def assign_layouts(sb, style, extra=None, history=None):
    """Shot html chưa ghi `layout` → chọn biến thể bố cục (engines/html LAYOUTS). Vòng 10: tránh trước hết bố cục đã
    dùng TRONG video, rồi bố cục các video SINH TRƯỚC nó đã dùng (vidlib/motionplan.recent_layouts — lịch sử kênh), bỏ
    bố cục không hợp dữ liệu shot (html.layout_fits). Dự án sinh trước motion.apply_since giữ đúng cách chọn cũ.
    Ghi vào bản biên dịch (csb) — tất định nên chạy lại vẫn giống, cú máy liền thấy cùng bố cục.
    history: {beat: {layout: trọng số}} ép tay (test); None = đọc lịch sử kênh."""
    from engines import html  # noqa: PLC0415

    from .. import motionplan  # noqa: PLC0415
    used = {}
    seed = sb.get("slug") or sb.get("topic", "")
    legacy = history is None and motionplan.legacy(seed)
    recent = {} if legacy else (history if history is not None else motionplan.recent_layouts(seed))
    for sh in list(sb.get("shots", [])) + [x for x in (extra or []) if x]:
        c = sh.get("code") or {}
        if not is_3d(sh) or engine_of(sh, style) != "html":
            continue
        p = c.setdefault("params", {})
        if not p.get("layout"):
            lay = (motionplan.legacy_pick_layout(c["scene"], seed, used) if legacy
                   else motionplan.pick_layout(c["scene"], seed, used, recent, p))
            if lay:
                p["layout"] = lay
        elif c["scene"] in html.LAYOUTS:
            used.setdefault(c["scene"], []).append(p["layout"])


def spine_context(sb, tl, style, extra=None):
    """{sid: spine} — các shot html (và manim) liền nhau thành một cú máy liền (vidlib/spine.py). extra: shot ngoài
    storyboard (vd OUTRO) để chuỗi nối luôn vào thẻ kết. Shot manim là "ô ma" với hàng xóm html: camera vẫn bay qua,
    html không vẽ lại nội dung Manim (khác nét) — Manim tự bay camera trên khung của nó."""
    if sb.get("spine") is False:      # vòng 27: storyboard tắt cú máy liền → cắt cứng
        return {}
    from .. import narratives, spine  # noqa: PLC0415
    shots = {s["id"]: s for s in sb.get("shots", [])}
    shots.update(extra or {})
    ids = [s["id"] for s in sb.get("shots", [])]

    def in_run(sh):
        return is_3d(sh) and engine_of(sh, style) in SPINE_ENGINES

    def entry(sh):
        if engine_of(sh, style) != "html":
            return {"scene": sh["code"]["scene"], "params": {}, "ghost": True}
        p = dict((sh.get("code") or {}).get("params") or {})
        if sh["id"] in ids and "index" not in p:
            p["index"] = [ids.index(sh["id"]) + 1, len(ids)]
        return {"scene": sh["code"]["scene"], "params": p}

    from ..common import duration_profile  # noqa: PLC0415
    ctx = spine.context(tl["segments"], shots, style, sb.get("slug") or sb.get("topic", ""), in_run, entry,
                        narratives.moves(sb.get("narrative_resolved")),
                        calm=duration_profile(sb).get("name") == "explainer")
    if tl.get("seamless_loop") and ids and ids[-1] in ctx:
        ctx[ids[-1]]["loop_tail"] = True
    return ctx


def _job_engine(job_path):
    return adapter.get(adapter.engine_of_job(job_path))


def meta(job_path):
    """Metadata cảnh (cue SFX, chữ trong cảnh) — engine nào cũng trả cùng dạng."""
    return _job_engine(job_path).meta(job_path)


def text_crops(job_path, frames):
    return _job_engine(job_path).text_crops(job_path, frames)


def text_audit(job_path, frames):
    eng = _job_engine(job_path)
    fn = getattr(eng, "text_audit", None)
    if callable(fn):
        return auditcache.text_audit(job_path, frames, fn)
    return {"crops": eng.text_crops(job_path, frames), "overlaps": [], "boxes": []}


def frames_dir(proj, sid):
    return os.path.join(code_dir(proj, sid), "frames")


def have_all(proj, sid, n):
    d = frames_dir(proj, sid)
    jp = os.path.join(code_dir(proj, sid), "job.json")
    if os.path.exists(jp):
        job = load_json(jp, {})
        if job.get("engine") in ("three", "html"):
            stamp = os.path.join(d, "_job.hash")
            if not os.path.exists(stamp):
                return False
            with open(stamp, encoding="utf-8") as fh:
                if fh.read().strip() != coderender.job_hash(job):
                    return False
    return all(os.path.exists(os.path.join(d, f"f{f:04d}.jpg")) for f in range(n))


def render_shot(proj, sid, log=print, frames=None):
    job = os.path.join(code_dir(proj, sid), "job.json")
    return _job_engine(job).render(job, frames_dir(proj, sid), frames, log=log)


def render_stills(proj, sid, frames, log=print):
    """Stills cho look-check (frame lẻ) — dùng chung thư mục frames nên render đầy đủ sau đó sẽ RESUME."""
    job = os.path.join(code_dir(proj, sid), "job.json")
    return _job_engine(job).render(job, frames_dir(proj, sid), sorted(set(frames)), log=lambda m: None,
                                   workers=min(4, len(set(frames))))


def export_frame(proj, sid, f, dst):
    """Frame f của shot code → ảnh PNG (vd frames/C12_start.png cho shot Flow nối liền)."""
    from PIL import Image  # noqa: PLC0415
    src = os.path.join(frames_dir(proj, sid), f"f{f:04d}.jpg")
    if not os.path.exists(src):
        render_shot(proj, sid, frames=[f])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    Image.open(src).convert("RGB").save(dst)
    return dst


