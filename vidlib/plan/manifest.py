"""PHẦN B2 — Manifest thế giới mô tả bằng THUỘC TÍNH (`projects/<slug>/manifest.json`).

Sinh tự động từ lời đọc (VO) SAU khi có lời đọc, TRƯỚC storyboard.
- Không giới hạn role vào cast_roles.json: trùng preset thì điền thuộc tính từ preset rồi chỉnh;
  không trùng thì tự mô tả đủ thuộc tính (species, outfit, hand_prop, signature_mark).
- Cơ quan cơ thể đánh dấu `kind: "organ"` để đi thẳng vào bộ dựng cơ thể B5.
- Có hàm `brief_block(manifest)` để nạp manifest vào brief storyboard và bắt buộc tham chiếu ref.
"""
import hashlib
import os
import re

from ..common import PROMPTS_DIR, ROOT, load_json, save_json
from . import verb_motion

SCHEMA_PATH = os.path.join(PROMPTS_DIR, "manifest_schema.json")
CAST_ROLES_PATH = os.path.join(ROOT, "config", "cast_roles.json")
REAL_SIZES_PATH = os.path.join(ROOT, "config", "real_sizes.json")
MATERIALS_PATH = os.path.join(ROOT, "config", "materials3d.json")

ORGAN_KEYWORDS = {
    "lungs": ("lungs", "two spongy lung lobes with central trachea", 0.26, "muscle_tissue", "#d97a82"),
    "lung": ("lungs", "two spongy lung lobes with central trachea", 0.26, "muscle_tissue", "#d97a82"),
    "diaphragm": ("diaphragm", "dome-shaped breathing muscle sheet beneath lungs", 0.24, "muscle_tissue", "#c75d64"),
    "stomach": ("stomach", "j-shaped muscular digestive sac holding liquid", 0.22, "muscle_tissue", "#d68a7c"),
    "peritoneum": ("peritoneum", "two thin glistening abdominal lining membranes", 0.26, "muscle_tissue", "#b8687c"),
    "abdominal lining": ("peritoneum", "two thin glistening abdominal lining membranes", 0.26, "muscle_tissue", "#b8687c"),
    "heart": ("heart", "four-chambered muscular cardiac organ", 0.12, "muscle_tissue", "#b8333a"),
    "ribs": ("ribs", "curved protective thoracic rib cage", 0.34, "bone_ivory", "#e8dfd1"),
    "ribcage": ("ribs", "curved protective thoracic rib cage", 0.34, "bone_ivory", "#e8dfd1"),
    "liver": ("liver", "wedge-shaped reddish-brown abdominal gland", 0.18, "muscle_tissue", "#8f3c36"),
    "intestines": ("intestines", "coiled digestive tract below stomach", 0.28, "muscle_tissue", "#d99288"),
    "kidneys": ("kidneys", "pair of bean-shaped posterior organs", 0.11, "muscle_tissue", "#8c3d3f"),
    "spine": ("spine", "segmented vertebral column", 0.62, "bone_ivory", "#e6dec8"),
    "abs": ("abs", "anterior abdominal muscle wall", 0.32, "muscle_tissue", "#bd4a4e"),
}

_VALID_SHELLS = frozenset({"interior", "street", "outdoor", "space", "macro", "inside_object", "inside_body"})
_VALID_AGE = frozenset({"child", "teen", "adult", "elder"})
_VALID_BUILD = frozenset({"slim", "average", "heavy"})


def manifest_path(proj):
    return os.path.join(proj, "manifest.json")


def load_manifest(proj):
    p = manifest_path(proj)
    return load_json(p, None) if os.path.isfile(p) else None


def save_manifest(proj, data):
    p = manifest_path(proj)
    save_json(p, data)
    return p


def seed_for_id(entity_id):
    """PHẦN B9: seed nhân vật cố định từ hash id, không từ toạ độ."""
    h = hashlib.sha256(str(entity_id or "id").encode("utf-8")).digest()
    return int.from_bytes(h[:4], "little") % 999983 + 1


def _load_cast_presets():
    return (load_json(CAST_ROLES_PATH, {}) or {}).get("roles") or {}


def _load_real_sizes():
    return (load_json(REAL_SIZES_PATH, {}) or {}).get("sizes_m") or {}


def _load_materials():
    return set(((load_json(MATERIALS_PATH, {}) or {}).get("materials") or {}).keys())


def preset_to_outfit(role_name, era=None):
    """Nếu role trùng preset trong config/cast_roles.json thì sinh danh sách outfit chuẩn theo B3."""
    presets = _load_cast_presets()
    spec = presets.get(str(role_name or "").lower())
    if not spec:
        return None
    if era and isinstance(spec.get("era_variants"), dict):
        for ek, ev in spec["era_variants"].items():
            if str(era).startswith(ek[:3]):
                spec = {**spec, **ev}
                break
    hat = spec.get("hat", "none")
    hat_map = {
        "fire_helmet": ("dome_helmet", "#b8241d", ["back_brim", "front_shield"]),
        "fire_helmet_brass": ("dome_helmet", "#261a14", ["back_brim", "brass_shield"]),
        "hard_hat": ("dome_helmet", "#f2b705", ["front_brim"]),
        "police_cap": ("cap", "#182236", ["badge"]),
        "pilot_cap": ("cap", "#182236", ["gold_badge"]),
        "cap": ("cap", "#2c4266", []),
        "chef_hat": ("tall_hat", "#f5f5f2", ["pleated"]),
        "visor_helmet": ("visor_helmet", "#edf0f5", ["gold_visor"]),
        "combat_helmet": ("dome_helmet", "#3f4a36", []),
        "straw_hat": ("brimmed_hat", "#c9a66b", ["woven"]),
        "none": ("none", "#000000", []),
    }
    h_kind, h_col, h_det = hat_map.get(hat, ("none", "#000000", []))
    outfit = []
    if h_kind != "none":
        outfit.append({"slot": "headwear", "kind": h_kind, "color": h_col, "details": h_det})
    top_kind = (
        "coat" if role_name in ("doctor", "scientist", "firefighter")
        else ("suit" if role_name == "astronaut" else "shirt")
    )
    outfit.append({
        "slot": "top",
        "kind": top_kind,
        "color": spec.get("shirt", "#35445c"),
        "sleeves": "long" if role_name != "student" else "short",
        "details": ["reflective_stripe"] if spec.get("stripe") else [],
        "accent_color": spec.get("stripe", "#f2a33a"),
    })
    outfit.append({"slot": "bottom", "kind": "pants", "color": spec.get("pants", "#222936")})
    outfit.append({"slot": "footwear", "kind": "boots", "color": spec.get("boots", "#14161a")})
    return outfit


def build_prompt(topic, vo_lines, slug):
    """Sinh prompt cho LLM tạo projects/<slug>/manifest.json theo schema B2."""
    schema_txt = ""
    if os.path.isfile(SCHEMA_PATH):
        with open(SCHEMA_PATH, encoding="utf-8") as fh:
            schema_txt = fh.read()
    mats = ", ".join(sorted(_load_materials()))
    lines = "\n".join(f"- {ln}" for ln in vo_lines if str(ln).strip())
    return (
        f"Build a JSON world manifest for video `{slug}` (topic: {topic}).\n"
        "Every concrete noun in the VO (people, animals, places, objects, body organs) MUST have exactly one unique id.\n"
        "Do NOT add objects the VO never mentions (except realistic background props for locations).\n"
        "Describe every character by concrete visual attributes (species, age_band, build, height_m, skin, hair, "
        "outfit[] using slots headwear|top|bottom|footwear|accessory, hand_prop, action, signature_mark) — "
        "do NOT limit roles to presets.\n"
        "Mark body organs with kind=\"organ\". Use material names from: " + mats + ".\n"
        f"\nVO LINES:\n{lines}\n\nSCHEMA:\n{schema_txt}\n\nReturn ONLY valid JSON."
    )


def _slug_id(text):
    s = re.sub(r"[^a-z0-9]+", "_", str(text or "").lower()).strip("_")
    return s or "item"


def _extract_era(text):
    m = re.search(r"\b(1[0-9]{3}s?|20[0-2][0-9]|ancient\s+rome|roman|medieval|1930s)\b", text, re.I)
    return m.group(1) if m else "modern"


def extract_from_vo(topic, vo_lines, slug, ai_provider=None):
    """Sinh manifest từ lời đọc: dùng LLM nếu có `ai_provider`, ngược lại phân tích thuộc tính tất định."""
    if ai_provider in ("claude", "gemini"):
        from . import brief  # noqa: PLC0415

        prompt = build_prompt(topic, vo_lines, slug)
        raw = brief.ask(ai_provider, prompt)
        data = brief.strip_json(raw)
        data["slug"] = slug
        data["topic"] = topic
        data["vo_lines"] = list(vo_lines)
        return normalize_manifest(data)

    full_txt = " ".join([str(topic or "")] + [str(x or "") for x in vo_lines])
    low = full_txt.lower()
    era = _extract_era(full_txt)
    real_sizes = _load_real_sizes()

    characters = []
    locations = []
    objects = []
    seen_char_ids = set()
    seen_obj_ids = set()
    seen_loc_ids = set()

    def add_char(cid, entry):
        if cid not in seen_char_ids:
            seen_char_ids.add(cid)
            entry["id"] = cid
            entry["seed"] = seed_for_id(cid)
            characters.append(entry)

    def add_obj(oid, entry):
        if oid not in seen_obj_ids:
            seen_obj_ids.add(oid)
            entry["id"] = oid
            objects.append(entry)

    def add_loc(lid, entry):
        if lid not in seen_loc_ids:
            seen_loc_ids.add(lid)
            entry["id"] = lid
            locations.append(entry)

    # 1. Cơ quan cơ thể (kind = "organ") → B5
    found_organs = []
    for kw, (oid, desc, sz, mat, col) in ORGAN_KEYWORDS.items():
        if re.search(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", low):
            matching_vo = [ln for ln in vo_lines if kw in ln.lower()]
            add_obj(oid, {
                "kind": "organ",
                "shape_desc": desc,
                "size_m": sz,
                "material": mat,
                "color": col,
                "parts_inside": [],
                "vo_lines": matching_vo,
            })
            if oid not in found_organs:
                found_organs.append(oid)

    # 2. Nhân vật & động vật theo lời đọc (mô tả thuộc tính đầy đủ)
    if any(w in low for w in ("runner", "running", "jog", "marathon", "side stitch", "sprint")):
        add_obj("water_bottle", {
            "kind": "prop",
            "shape_desc": "translucent sport water bottle with cap and water level",
            "size_m": real_sizes.get("bottle", 0.24),
            "material": "plastic_matte",
            "color": "#4ea8de",
            "parts_inside": ["water"],
            "vo_lines": [ln for ln in vo_lines if any(k in ln.lower() for k in ("drink", "water", "bottle"))],
        })
        add_char("runner_main", {
            "species": "human",
            "role": "distance runner",
            "era": era,
            "age_band": "adult",
            "build": "slim",
            "height_m": 1.74,
            "skin": "#d6a47e",
            "hair": {"style": "short", "color": "#2a201c"},
            "outfit": [
                {"slot": "headwear", "kind": "headband", "color": "#f2a33a", "details": ["sweatband"]},
                {
                    "slot": "top", "kind": "shirt", "color": "#2b5d8c",
                    "sleeves": "short", "details": ["race_bib"], "bib_number": "42",
                },
                {"slot": "bottom", "kind": "shorts", "color": "#1c222d"},
                {"slot": "footwear", "kind": "shoes", "color": "#f2a33a"},
            ],
            "hand_prop": "obj:water_bottle",
            "action": "run",
            "signature_mark": "amber headband and race bib 42",
            "vo_lines": [ln for ln in vo_lines if any(k in ln.lower() for k in ("run", "stitch", "breath", "step"))],
        })
        add_loc("running_track", {
            "shell": "outdoor",
            "preset": "track",
            "era": era,
            "time_of_day": "evening",
            "size_m": [12.0, 4.0, 10.0],
            "palette": {"ground": "#8f3a2e", "accent": "#f2a33a"},
            "bg_props": [],
            "lights": [{"kind": "stadium_flood", "color": "#ffe8c4"}],
            "signs": [],
        })

    if any(w in low for w in ("horse", "horseback", "rider", "gallop", "trot")):
        add_char("horse_mount", {
            "species": "horse",
            "role": "riding horse",
            "era": era,
            "age_band": "adult",
            "build": "average",
            "height_m": real_sizes.get("horse", 1.60),
            "skin": "#7b4a26",
            "hair": {"style": "mane", "color": "#2b1d16"},
            "outfit": [],
            "hand_prop": None,
            "action": "trot",
            "signature_mark": "chestnut coat with dark mane",
            "vo_lines": [ln for ln in vo_lines if "horse" in ln.lower() or "rid" in ln.lower()],
        })
        add_char("horse_rider", {
            "species": "human",
            "role": "equestrian rider",
            "era": era,
            "age_band": "adult",
            "build": "average",
            "height_m": 1.72,
            "skin": "#d6a47e",
            "hair": {"style": "short", "color": "#25201e"},
            "outfit": [
                {"slot": "headwear", "kind": "dome_helmet", "color": "#1a1d24", "details": ["riding_visor"]},
                {"slot": "top", "kind": "coat", "color": "#2f3d4c", "sleeves": "long"},
                {"slot": "bottom", "kind": "pants", "color": "#dfd8c8"},
                {"slot": "footwear", "kind": "boots", "color": "#1e1612"},
            ],
            "hand_prop": None,
            "action": "ride",
            "signature_mark": "black riding helmet and cream breeches",
            "vo_lines": [ln for ln in vo_lines if "horse" in ln.lower() or "rid" in ln.lower()],
        })
        add_loc("riding_meadow", {
            "shell": "outdoor",
            "preset": "meadow",
            "era": era,
            "time_of_day": "dusk",
            "size_m": [14.0, 4.0, 12.0],
            "palette": {"ground": "#2d4c36", "accent": "#f2a33a"},
            "bg_props": [],
            "lights": [{"kind": "warm_sun_low", "color": "#ffd8a8"}],
            "signs": [],
        })

    if any(w in low for w in ("honeybee", "honeybees", "bee", "bees", "hive", "honeycomb", "hexagon", "wax")):
        add_char("worker_bee", {
            "species": "bee",
            "role": "worker honeybee",
            "era": "modern",
            "age_band": "adult",
            "build": "average",
            "height_m": 0.015,
            "skin": "#f2b705",
            "hair": {"style": "none", "color": "#1a1714"},
            "outfit": [],
            "hand_prop": None,
            "action": "hover",
            "signature_mark": "amber-black striped abdomen with translucent wings",
            "vo_lines": [ln for ln in vo_lines if any(k in ln.lower() for k in ("bee", "wax", "hive", "comb", "hex"))],
        })
        add_obj("honeycomb_cell", {
            "kind": "prop",
            "shape_desc": "hexagonal golden beeswax comb cluster with cylindrical transition cells",
            "size_m": 0.14,
            "material": "plastic_matte",
            "color": "#e5a324",
            "parts_inside": ["wax_wall", "honey_pool"],
            "vo_lines": [ln for ln in vo_lines if any(k in ln.lower() for k in ("comb", "hex", "cell", "wax"))],
        })
        add_obj("wax_drop", {
            "kind": "prop",
            "shape_desc": "warm softened wax bead melting into hexagonal wall junctions",
            "size_m": 0.02,
            "material": "plastic_matte",
            "color": "#f5c242",
            "parts_inside": [],
            "vo_lines": [ln for ln in vo_lines if "wax" in ln.lower() or "melt" in ln.lower() or "warm" in ln.lower()],
        })
        add_loc("beehive_interior", {
            "shell": "inside_object",
            "preset": "beehive",
            "era": "modern",
            "time_of_day": "warm_ambient",
            "size_m": [2.4, 2.4, 2.4],
            "palette": {"wall": "#3a250d", "floor": "#2b1a09", "accent": "#f2a33a"},
            "bg_props": ["obj:honeycomb_cell"],
            "lights": [{"kind": "warm_amber", "color": "#ffbd59"}],
            "signs": [],
        })

    # Vai nghề chuẩn từ config/cast_roles.json nếu VO nhắc
    for role_id, rspec in _load_cast_presets().items():
        kws = list(rspec.get("keywords_en") or []) + list(rspec.get("keywords_vi") or [])
        if any(re.search(rf"(?<![a-z0-9]){re.escape(k.lower())}(?![a-z0-9])", low) for k in kws if k):
            add_char(f"char_{role_id}", {
                "species": "human",
                "role": role_id,
                "era": era,
                "age_band": "elder" if role_id == "elder" else "adult",
                "build": "average",
                "height_m": real_sizes.get(role_id, 1.72),
                "skin": "#d9b394",
                "hair": {"style": "short", "color": "#2c221e"},
                "outfit": preset_to_outfit(role_id, era=era) or [],
                "hand_prop": None,
                "action": (verb_motion.detect_verbs(full_txt)[0]["verb"] if verb_motion.detect_verbs(full_txt) else "idle"),
                "signature_mark": f"{role_id} uniform and headgear",
                "vo_lines": [ln for ln in vo_lines if any(k.lower() in ln.lower() for k in kws if k)],
            })

    # Nơi chốn bên trong cơ thể nếu có cơ quan
    if found_organs:
        add_loc("inside_abdomen", {
            "shell": "inside_body",
            "preset": None,
            "era": "modern",
            "time_of_day": "internal",
            "size_m": [1.5, 1.5, 1.5],
            "palette": {"top": "#1b0d11", "mid": "#12080d", "bot": "#080508"},
            "bg_props": [],
            "lights": [{"kind": "tissue_soft", "color": "#ffd8c2"}],
            "signs": [],
        })

    # Bảo đảm luôn có ít nhất 1 location nếu chưa phát hiện
    if not locations:
        add_loc("main_stage", {
            "shell": "interior",
            "preset": "workshop",
            "era": era,
            "time_of_day": "night",
            "size_m": [8.0, 3.8, 7.0],
            "palette": {"wall": "#252930", "floor": "#1d1f23", "accent": "#f2a33a"},
            "bg_props": [],
            "lights": [{"kind": "pendant", "color": "#ffbe6e"}],
            "signs": [],
        })

    return normalize_manifest({
        "slug": slug,
        "topic": topic,
        "vo_lines": list(vo_lines),
        "characters": characters,
        "locations": locations,
        "objects": objects,
        "build": {},
    })


def normalize_manifest(data):
    """Chuẩn hoá trường mặc định, seed ổn định theo id, và kiểm hợp lệ cơ bản."""
    d = dict(data or {})
    d.setdefault("slug", "untitled")
    d.setdefault("topic", "")
    d.setdefault("vo_lines", [])
    d.setdefault("characters", [])
    d.setdefault("locations", [])
    d.setdefault("objects", [])
    d.setdefault("build", {})
    for ch in d["characters"]:
        ch["id"] = _slug_id(ch.get("id") or ch.get("role") or ch.get("species") or "char")
        ch.setdefault("species", "human")
        ch.setdefault("role", "person")
        ch.setdefault("era", "modern")
        if ch.get("age_band") not in _VALID_AGE:
            ch["age_band"] = "adult"
        if ch.get("build") not in _VALID_BUILD:
            ch["build"] = "average"
        ch.setdefault("height_m", 1.72 if ch["species"] == "human" else 0.8)
        ch.setdefault("skin", "#d9b394")
        ch.setdefault("hair", {"style": "short", "color": "#2b221e"})
        ch.setdefault("outfit", [])
        ch.setdefault("hand_prop", None)
        ch.setdefault("action", "idle")
        ch.setdefault("signature_mark", ch.get("role") or ch["id"])
        ch.setdefault("vo_lines", [])
        ch["seed"] = seed_for_id(ch["id"])
    for loc in d["locations"]:
        loc["id"] = _slug_id(loc.get("id") or loc.get("preset") or loc.get("shell") or "loc")
        if loc.get("shell") not in _VALID_SHELLS:
            loc["shell"] = "interior"
        loc.setdefault("era", "modern")
        loc.setdefault("time_of_day", "night")
        loc.setdefault("size_m", [8.0, 3.8, 7.0])
        loc.setdefault("palette", {})
        loc.setdefault("bg_props", [])
        loc.setdefault("lights", [])
        loc.setdefault("signs", [])
    for obj in d["objects"]:
        obj["id"] = _slug_id(obj.get("id") or "obj")
        if obj.get("kind") not in ("prop", "organ"):
            obj["kind"] = "organ" if obj["id"] in ORGAN_KEYWORDS else "prop"
        obj.setdefault("shape_desc", obj["id"].replace("_", " "))
        obj.setdefault("size_m", 0.3)
        obj.setdefault("material", "plastic_matte")
        obj.setdefault("parts_inside", [])
        obj.setdefault("vo_lines", [])
    return d


def validate_manifest(data):
    """Trả về (errors, warnings) cho manifest.json."""
    errs, warns = [], []
    if not isinstance(data, dict):
        return ["manifest.json phải là object JSON."], []
    mats = _load_materials()
    for sec in ("characters", "locations", "objects"):
        ids = []
        for it in data.get(sec) or []:
            if not isinstance(it, dict) or not it.get("id"):
                errs.append(f"{sec}: thiếu id.")
                continue
            ids.append(it["id"])
        if len(ids) != len(set(ids)):
            errs.append(f"{sec}: có id bị trùng.")
    for loc in data.get("locations") or []:
        if loc.get("shell") not in _VALID_SHELLS:
            errs.append(f"location '{loc.get('id')}': shell '{loc.get('shell')}' không hợp lệ.")
    for obj in data.get("objects") or []:
        m = obj.get("material")
        if mats and m and m not in mats:
            warns.append(f"object '{obj.get('id')}': material '{m}' chưa có trong config/materials3d.json.")
    return errs, warns


def brief_block(manifest):
    """Đoạn chèn vào storyboard brief bắt buộc tham chiếu manifest bằng ref (char:/obj:/loc:)."""
    if not manifest or not isinstance(manifest, dict):
        return ""
    chars = ", ".join(f"`char:{c['id']}` ({c.get('species')}, {c.get('role')}, action={c.get('action')})"
                      for c in (manifest.get("characters") or []))
    objs = ", ".join(f"`obj:{o['id']}` ({o.get('kind')}, {o.get('size_m')}m)"
                     for o in (manifest.get("objects") or []))
    locs = ", ".join(f"`loc:{loc['id']}` (shell={loc.get('shell')})"
                     for loc in (manifest.get("locations") or []))
    return (
        "## WORLD MANIFEST (MANDATORY REFERENCES — DO NOT INVENT NEW PROP TYPES)\n"
        f"- **Characters:** {chars or 'none'} — reference in props as `{{\"ref\": \"char:<id>\"}}`.\n"
        f"- **Objects / Organs:** {objs or 'none'} — reference in props as `{{\"ref\": \"obj:<id>\"}}`.\n"
        f"- **Locations:** {locs or 'none'} — reference on shot/take as `{{\"location\": \"loc:<id>\"}}`.\n"
        "- Every character, object, organ, and location MUST come from this manifest; do NOT invent ad-hoc prop types."
    )
