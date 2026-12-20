"""PHẦN B6 — Chuỗi chọn cách dựng cố định 7 bước (resolver) cho manifest.json.

Mỗi id trong manifest (char:<id>, obj:<id>, loc:<id>) đi qua đúng thứ tự:
  1. Kho đã duyệt của kênh (`assets/registry/<loại>/<id>.json`, tự dùng lại nếu `recurring: true` hoặc khớp đúng mô tả).
  2. Vật hero thủ tục (`hero.js` HERO_NAMES).
  3. Cơ quan → `body` (B5). Người/loài → bộ dựng thuộc tính (B3).
  4. Model thư viện qua tìm theo nghĩa (B0) hoặc tên/bí danh chính xác, đạt ngưỡng điểm, đúng giấy phép & cổng style (B7).
  5. Recipe (B4), gồm cache — cho vật hình học đơn giản.
  6. Tạo mới bằng dịch vụ 3D (B0, chỉ khi cờ `asset_generate` bật và còn ngân sách), chờ approve.
  7. Dự phòng: giấy cắt `card2d` theo `hybrid_grammar.json`, cảnh báo VÀNG `"asset_fallback"`.
Không bao giờ thay bằng vật khác nghĩa.
"""

import os
import re

from ..common import ROOT, load_json
from ..core import asset_ingest, assets3d
from . import locations, manifest as manifest_mod, recipe_check

REGISTRY_DIR = os.path.join(ROOT, "assets", "registry")

HERO_NAMES = (
    "tire", "bolt", "coin", "phone", "bulb",
    "ice_cube", "water_drop", "muscle_fiber", "bone_section", "finger",
    "subpixel_grid", "food_block", "brain_v2", "dish", "water_molecules", "retina_cones",
)

HERO_ALIASES = {
    "light bulb": "bulb",
    "lightbulb": "bulb",
    "incandescent bulb": "bulb",
    "car tire": "tire",
    "rubber tire": "tire",
    "hex bolt": "bolt",
    "smartphone": "phone",
    "cell phone": "phone",
    "ice cube": "ice_cube",
    "water drop": "water_drop",
    "droplet": "water_drop",
    "muscle fiber": "muscle_fiber",
    "bone section": "bone_section",
    "fingertip": "finger",
    "knuckle": "finger",
    "subpixel": "subpixel_grid",
    "pixel grid": "subpixel_grid",
    "food block": "food_block",
}

SIMPLE_GEOM_HINTS = (
    "bottle", "cup", "glass", "drink", "water", "beaker", "flask", "jar", "can", "mug",
    "tube", "pipe", "cylinder", "box", "crate", "table", "chair", "bench", "desk", "lamp",
    "comb", "honeycomb", "hexagon", "wax", "cell", "helmet", "rocket", "capsule", "cone",
    "ring", "wheel", "gear", "disc", "coin", "plate", "bowl", "pot", "pan", "scale",
    "thermometer", "syringe", "battery", "chip", "clock", "watch", "compass", "lantern",
    "bar", "soap", "sponge", "towel", "brush", "book", "card", "sign", "pole", "hose",
)


def _motion_flags():
    return load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}


def _anatomy_organs():
    data = load_json(os.path.join(ROOT, "config", "anatomy.json"), {}) or {}
    return set((data.get("organs") or {}).keys())


def _known_species():
    kit = load_json(os.path.join(ROOT, "config", "outfit_kit.json"), {}) or {}
    native = {
        "human", "adult", "kid", "child", "dog", "dachshund", "cat", "fox", "wolf",
        "bear", "rabbit", "mouse", "pig", "cow", "horse", "sheep", "chicken", "bird",
        "duck", "penguin", "fish", "frog", "turtle", "dino", "insect", "bee",
    }
    for sp in (kit.get("species_plans") or {}).keys():
        native.add(str(sp).lower())
    return native


def _norm_key(text):
    return re.sub(r"[\s_-]+", " ", str(text or "").strip().lower()).strip()


def _registry_lookup(kind, item_id, description="", registry_dir=None):
    """Bước 1: Kho đã duyệt của kênh. Chỉ tự dùng lại nếu `recurring: true` hoặc khớp đúng mô tả."""
    base = registry_dir or REGISTRY_DIR
    p = os.path.join(base, kind, f"{item_id}.json")
    if not os.path.exists(p):
        return None
    entry = load_json(p, None)
    if not isinstance(entry, dict):
        return None
    if entry.get("recurring"):
        return entry
    reg_desc = _norm_key(entry.get("description") or entry.get("shape") or "")
    cur_desc = _norm_key(description)
    if reg_desc and cur_desc and reg_desc == cur_desc:
        return entry
    return None


def _match_hero(name_or_desc):
    k = _norm_key(name_or_desc)
    k_under = k.replace(" ", "_")
    if k_under in HERO_NAMES:
        return k_under
    if k in HERO_ALIASES:
        return HERO_ALIASES[k]
    for alias, target in HERO_ALIASES.items():
        if alias in k:
            return target
    return None


def _match_organ(obj, organs_set):
    for cand in (obj.get("organ"), obj.get("id"), obj.get("name")):
        ck = _norm_key(cand).replace(" ", "_")
        if not ck:
            continue
        if ck in organs_set:
            return ck
        for org in organs_set:
            if ck.rstrip("s") == org.rstrip("s"):
                return org
    if str(obj.get("kind") or "").lower() == "organ":
        blob = _norm_key(f"{obj.get('id', '')} {obj.get('shape', '')} {obj.get('name', '')}")
        for org in organs_set:
            if re.search(rf"\b{re.escape(org)}\b", blob):
                return org
        return _norm_key(obj.get("id") or "organ").replace(" ", "_")
    return None


def _is_simple_geometric(query):
    q = _norm_key(query)
    if not q:
        return False
    return any(re.search(rf"\b{re.escape(w)}", q) for w in SIMPLE_GEOM_HINTS)


def resolve_character(char, style="cinema3d-night", registry_dir=None):
    cid = str(char.get("id") or "actor")
    desc = f"{char.get('species', 'human')} {char.get('role', '')} {char.get('signature', '')}".strip()

    # Bước 1: Kho đã duyệt của kênh
    reg = _registry_lookup("characters", cid, desc, registry_dir=registry_dir)
    if reg:
        return {
            "ref": f"char:{cid}",
            "step": 1,
            "source": "registry",
            "type": reg.get("type") or "creature",
            "params": dict(reg.get("params") or {}),
            "recurring": bool(reg.get("recurring")),
            "license": reg.get("license") or "channel-original",
        }

    # Bước 3: Người / loài → bộ dựng thuộc tính (B3)
    species = str(char.get("species") or "human").strip().lower()
    known = _known_species()
    species_approx = species not in known
    is_human = species in ("human", "adult", "person", "kid", "child", "teen", "elder")
    stage_species = "kid" if char.get("age_band") == "child" else ("adult" if is_human else species)
    params = {
        "id": cid,
        "type": "creature",
        "species": stage_species,
        "role": char.get("role") or "",
        "age_band": char.get("age_band") or "adult",
        "build": char.get("build") or "average",
        "height_m": float(char.get("height_m") or (1.72 if is_human else 0.8)),
        "skin": char.get("skin") or "",
        "hair": char.get("hair") or {},
        "outfit": list(char.get("outfit") or []),
        "hand_prop": char.get("hand_prop") or "",
        "action": char.get("action") or "idle",
        "signature": char.get("signature") or "",
        "seed": manifest_mod.seed_for_id(cid),
    }
    return {
        "ref": f"char:{cid}",
        "step": 3,
        "source": "attribute_character",
        "type": "creature",
        "params": params,
        "species_approx": species_approx,
        "license": "channel-procedural",
    }


def resolve_location(loc, style="cinema3d-night", registry_dir=None):
    lid = str(loc.get("id") or "location")
    desc = f"{loc.get('shell', '')} {loc.get('preset', '')} {loc.get('era', '')}".strip()

    # Bước 1: Kho đã duyệt của kênh
    reg = _registry_lookup("locations", lid, desc, registry_dir=registry_dir)
    if reg:
        return {
            "ref": f"loc:{lid}",
            "step": 1,
            "source": "registry",
            "type": "location",
            "params": dict(reg.get("params") or {}),
            "location_approx": False,
            "license": reg.get("license") or "channel-original",
        }

    # Bước 3/8: Nơi chốn theo dữ liệu (preset hoặc thuộc tính trực tiếp)
    presets = locations.load_presets()
    preset_key = _norm_key(loc.get("preset") or lid).replace(" ", "_")
    shell = str(loc.get("shell") or "").strip().lower()
    if preset_key not in presets:
        # Khớp ngữ nghĩa nhẹ sang preset dữ liệu sẵn có nếu id dùng tên gần nghĩa (vd running_track → park_track)
        alias_presets = (
            ("park_track", ("track", "running", "stadium", "park")),
            ("meadow_trail", ("meadow", "riding", "horse", "trail", "pasture")),
            ("beehive", ("hive", "beehive", "honeycomb", "apiary")),
            ("inside_body", ("abdomen", "torso", "inside_body", "chest", "organ")),
            ("submarine", ("submarine", "sub")),
            ("roman_arena", ("colosseum", "arena", "roman")),
            ("fire_station", ("fire_station", "firehouse")),
        )
        for pk, kws in alias_presets:
            if pk in presets and any(kw in preset_key for kw in kws):
                preset_key = pk
                break
    if preset_key in presets:
        spec = dict(presets[preset_key])
        if loc.get("palette"):
            spec["palette"] = {**(spec.get("palette") or {}), **(loc.get("palette") or {})}
        if loc.get("time_of_day"):
            spec["time_of_day"] = loc["time_of_day"]
        return {
            "ref": f"loc:{lid}",
            "step": 3,
            "source": "location_preset",
            "preset": preset_key,
            "type": "location",
            "params": spec,
            "location_approx": False,
            "license": "channel-procedural",
        }
    if shell in ("interior", "street", "outdoor", "space", "macro", "inside_object", "inside_body"):
        spec = {
            "id": lid,
            "shell": shell,
            "time_of_day": loc.get("time_of_day") or ("inside" if shell == "inside_body" else "night"),
            "dimensions": loc.get("dimensions") or {"w": 8.0, "h": 3.8, "d": 7.0},
            "palette": loc.get("palette") or {},
            "features": loc.get("features") or {},
            "signs": loc.get("signs") or [],
            "bg_props": loc.get("bg_props") or [],
        }
        return {
            "ref": f"loc:{lid}",
            "step": 3,
            "source": "location_data",
            "type": "location",
            "params": spec,
            "location_approx": False,
            "license": "channel-procedural",
        }
    spec, approx = locations.resolve_location_preset(preset_key)
    return {
        "ref": f"loc:{lid}",
        "step": 3,
        "source": "location_data",
        "type": "location",
        "params": spec,
        "location_approx": approx,
        "license": "channel-procedural",
    }


def resolve_object(obj, style="cinema3d-night", flags=None, registry_dir=None, recipe_fn=None, budget_state=None):
    oid = str(obj.get("id") or "object")
    shape_desc = str(obj.get("shape_desc") or obj.get("shape") or obj.get("name") or oid).strip()
    size_m = float(obj.get("size_m") or 0.25)
    fl = flags if flags is not None else _motion_flags()
    organs_set = _anatomy_organs()

    # Bước 1: Kho đã duyệt của kênh
    reg = _registry_lookup("objects", oid, shape_desc, registry_dir=registry_dir)
    if reg:
        return {
            "ref": f"obj:{oid}",
            "step": 1,
            "source": "registry",
            "type": reg.get("type") or "recipe",
            "params": dict(reg.get("params") or {}),
            "recurring": bool(reg.get("recurring")),
            "license": reg.get("license") or "channel-original",
        }

    # Bước 2: Vật hero thủ tục (hero.js HERO_NAMES)
    hero_type = _match_hero(f"{oid} {shape_desc}")
    if hero_type:
        return {
            "ref": f"obj:{oid}",
            "step": 2,
            "source": "hero",
            "type": hero_type,
            "params": {
                "id": oid,
                "type": hero_type,
                "detail": "mid",
                "material": obj.get("material") or "",
                "size_m": size_m,
            },
            "license": "channel-procedural",
        }

    # Bước 3: Cơ quan → `body` (B5)
    organ_key = _match_organ(obj, organs_set)
    if organ_key:
        return {
            "ref": f"obj:{oid}",
            "step": 3,
            "source": "body",
            "type": "body",
            "organ": organ_key,
            "params": {
                "id": oid,
                "type": "body",
                "focus": organ_key,
                "show": sorted(list({organ_key, "ribs", "lungs", "diaphragm", "stomach", "peritoneum"})),
                "cut": "front",
                "pose": "stand",
            },
            "license": "channel-procedural",
        }

    # Bước 4: Model thư viện qua tìm theo nghĩa (B0) hoặc tên chính xác, đúng giấy phép & cổng style (B7)
    allowed_looks = assets3d.allowed_looks_for_style(style, flat_moment=bool(obj.get("flat_moment")))
    use_sem = bool(fl.get("semantic_lookup", False))
    query = shape_desc if len(shape_desc) <= 48 else oid.replace("_", " ")
    hit_name, hit_entry, hit_score = assets3d.lookup_with_score(
        query,
        semantic=use_sem,
        allowed_looks=allowed_looks,
        strict=True,
    )
    if not hit_name and query != oid.replace("_", " "):
        hit_name, hit_entry, hit_score = assets3d.lookup_with_score(
            oid.replace("_", " "),
            semantic=use_sem,
            allowed_looks=allowed_looks,
            strict=True,
        )
    if hit_name and isinstance(hit_entry, dict):
        pk = assets3d.packs().get(hit_entry.get("pack")) or {}
        return {
            "ref": f"obj:{oid}",
            "step": 4,
            "source": "library",
            "model": hit_name,
            "score": round(float(hit_score), 4),
            "type": f"model:{hit_name}",
            "params": {
                "id": oid,
                "type": f"model:{hit_name}",
                "h": size_m,
            },
            "license": hit_entry.get("license") or pk.get("license") or "CC0-1.0",
            "attribution": hit_entry.get("attribution") or pk.get("attribution") or "",
        }

    # Bước 5 (PHẦN X2): Bỏ cổng cứng SIMPLE_GEOM_HINTS — mọi đồ vật hữu hình không có trong kho đều thử recipe.
    # Chỉ khái niệm thuần trừu tượng (không có hình khối cụ thể) mới bỏ qua bước recipe offline để rơi về card2d_fallback.
    blob_low = _norm_key(f"{oid} {shape_desc}")
    is_abstract_only = (
        recipe_fn is None
        and any(w in blob_low for w in ("abstract", "tapestry", "quantum", "mystic", "intangible", "concept"))
    )
    if not is_abstract_only:
        from . import recipe_llm  # noqa: PLC0415

        o_mat = str(obj.get("material") or "plastic_matte")
        o_col = obj.get("color") or None
        gen = recipe_fn or (lambda d, s, _e, _a: recipe_llm.extended_procedural_recipe(
            d, size_m=s, material=o_mat, color=o_col))
        rec_res = recipe_check.build_or_retry_recipe(
            # màu + vật liệu thuộc khoá cache: cùng hình nhưng khác màu manifest thì không dùng lại bản cũ
            f"{oid}: {shape_desc} | material={o_mat} | color={o_col or ''}",
            size_m,
            generator_fn=gen,
        )
        if rec_res.get("ok") and rec_res.get("recipe"):
            return {
                "ref": f"obj:{oid}",
                "step": 5,
                "source": rec_res.get("source") or "recipe",
                "type": "recipe",
                "params": {
                    "id": oid,
                    "type": "recipe",
                    "recipe": rec_res["recipe"],
                },
                "license": "channel-procedural",
            }

    # Bước 6 (PHẦN X3): Tạo mới bằng dịch vụ 3D (chỉ khi cờ asset_generate bật và còn ngân sách; truyền đủ slug)
    if fl.get("asset_generate"):
        bstate = budget_state if budget_state is not None else {"spent_usd": 0.0}
        gen_cfg = (assets3d.index().get("generate") or {})
        max_usd = float(fl.get("max_usd_per_video", gen_cfg.get("max_usd_per_video") or 0.0))
        if max_usd > 0.0 and bstate.get("spent_usd", 0.0) < max_usd:
            gen_res = asset_ingest.generate_3d_asset(
                shape_desc,
                slug=oid,
                budget_usd=max_usd - bstate.get("spent_usd", 0.0),
                flags=fl,
            )
            if gen_res.get("ok"):
                bstate["spent_usd"] = bstate.get("spent_usd", 0.0) + float(gen_res.get("cost_usd") or 0.0)
                return {
                    "ref": f"obj:{oid}",
                    "step": 6,
                    "source": "generated_3d",
                    "pending_approve": True,
                    "type": f"model:{gen_res.get('name', oid)}",
                    "params": {"id": oid, "type": f"model:{gen_res.get('name', oid)}", "h": size_m},
                    "license": gen_res.get("license") or gen_res.get("output_license") or "CC-BY-4.0",
                    "cost_usd": float(gen_res.get("cost_usd") or 0.0),
                }

    # Bước 7: Dự phòng giấy cắt card2d theo hybrid_grammar.json + cảnh báo VÀNG asset_fallback
    return {
        "ref": f"obj:{oid}",
        "step": 7,
        "source": "card2d_fallback",
        "asset_fallback": True,
        "type": "card2d",
        "params": {
            "id": oid,
            "type": "card2d",
            "draw": "text",
            "text": obj.get("name") or oid.replace("_", " ").title(),
            "look": "cutout",
            "cut_edge": True,
            "w": max(0.35, min(1.2, size_m * 1.4)),
            "h": max(0.4, min(1.3, size_m * 1.4)),
        },
        "license": "channel-procedural",
    }


def resolve_manifest(manifest, style="cinema3d-night", flags=None, registry_dir=None, recipe_fn=None):
    """Giải toàn bộ id trong manifest theo chuỗi 7 bước cố định và ghi vào `manifest['build']`."""
    build = {}
    budget_state = {"spent_usd": 0.0}
    fl = flags if flags is not None else _motion_flags()

    for ch in manifest.get("characters") or []:
        if isinstance(ch, dict) and ch.get("id"):
            res = resolve_character(ch, style=style, registry_dir=registry_dir)
            build[res["ref"]] = res

    for loc in manifest.get("locations") or []:
        if isinstance(loc, dict) and loc.get("id"):
            res = resolve_location(loc, style=style, registry_dir=registry_dir)
            build[res["ref"]] = res

    for obj in manifest.get("objects") or []:
        if isinstance(obj, dict) and obj.get("id"):
            res = resolve_object(
                obj,
                style=style,
                flags=fl,
                registry_dir=registry_dir,
                recipe_fn=recipe_fn,
                budget_state=budget_state,
            )
            build[res["ref"]] = res

    manifest["build"] = build
    return manifest


def resolve_name_quick(term, kind="object", style="cinema3d-night", flags=None):
    """Tiện ích kiểm thử nhanh 1 danh từ (vd 'fire station', 'light bulb', 'person', 'ribs', 'lungs')."""
    low = _norm_key(term)
    if kind == "location" or low in ("fire station", "fire_station"):
        return resolve_location({"id": low.replace(" ", "_"), "preset": low.replace(" ", "_")}, style=style)
    if kind == "character" or low in ("person", "runner", "human", "rider"):
        return resolve_character({"id": low.replace(" ", "_"), "species": "human", "role": low}, style=style)
    return resolve_object({"id": low.replace(" ", "_"), "shape": low, "name": term}, style=style, flags=flags)


def summarize_build_vi(manifest):
    """Một dòng tiếng Việt tóm tắt kết quả resolver (B1)."""
    build = manifest.get("build") or {}
    n_char = len(manifest.get("characters") or [])
    n_obj = len(manifest.get("objects") or [])
    n_loc = len(manifest.get("locations") or [])
    reused = sum(1 for v in build.values() if v.get("source") == "registry")
    fallback = sum(1 for v in build.values() if v.get("source") == "card2d_fallback")
    built_new = len(build) - reused - fallback
    return (
        f"Resolver: {n_char} nhân vật, {n_obj} vật, {n_loc} nơi chốn — "
        f"dùng lại kho kênh: {reused}, dựng mới/thư viện: {built_new}, giấy cắt dự phòng: {fallback}."
    )


def format_resolution_report(manifest):
    """PHẦN X5: in bảng gọn id → bước resolver → nguồn → điểm giống cho mỗi video."""
    build = (manifest or {}).get("build") or {}
    lines = ["| ID | Bước | Nguồn | Model/Loại | Điểm giống |", "|---|---|---|---|---|"]
    for ref, b in build.items():
        if not isinstance(b, dict):
            continue
        sc = f"{float(b['score']):.2f}" if b.get("score") is not None else "—"
        detail = b.get("model") or b.get("organ") or b.get("preset") or b.get("type") or "—"
        lines.append(f"| {ref} | {b.get('step', '?')} | {b.get('source', '?')} | {detail} | {sc} |")
    return "\n".join(lines)


def missing_assets_report(last_n=10, projects_dir=None):
    """PHẦN X5 (`studio.py assets missing --last 10`): gom các vật rơi về giấy cắt dự phòng trong N video gần nhất."""
    pdir = projects_dir or os.path.join(ROOT, "projects")
    if not os.path.isdir(pdir):
        return {"videos_checked": 0, "items": []}
    candidates = []
    for name in os.listdir(pdir):
        if name.startswith("_"):
            continue
        mp = os.path.join(pdir, name, "manifest.json")
        if os.path.isfile(mp):
            candidates.append((os.path.getmtime(mp), name, mp))
    candidates.sort(key=lambda x: x[0], reverse=True)
    picked = candidates[:max(1, int(last_n))]
    counts = {}
    for _mt, slug, mp in picked:
        man = load_json(mp, {}) or {}
        obj_map = {f"obj:{o.get('id')}": o for o in (man.get("objects") or []) if isinstance(o, dict)}
        for ref, b in (man.get("build") or {}).items():
            if not isinstance(b, dict) or b.get("source") != "card2d_fallback":
                continue
            rec = counts.setdefault(ref, {"ref": ref, "count": 0, "videos": [], "shape": ""})
            rec["count"] += 1
            if slug not in rec["videos"]:
                rec["videos"].append(slug)
            if not rec["shape"] and ref in obj_map:
                rec["shape"] = str(obj_map[ref].get("shape") or obj_map[ref].get("name") or "")
    items = sorted(counts.values(), key=lambda x: (-x["count"], x["ref"]))
    return {"videos_checked": len(picked), "items": items}
