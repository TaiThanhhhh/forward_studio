"""PHẦN B8 — Nơi chốn là dữ liệu: tải preset, kiểm tra preset lạ, gộp shot cùng nơi chốn vào chung take."""

import os

from ..common import ROOT, load_json

PRESETS_PATH = os.path.join(ROOT, "config", "locations", "presets.json")
LEGACY_STAGE_SETS = frozenset({
    "black", "lab", "track", "stadium", "diorama", "meadow",
    "tabletop", "street", "gym", "bedroom",
})


def load_presets():
    data = load_json(PRESETS_PATH, {}) or {}
    return dict(data.get("presets") or {})


def known_location_names():
    return set(load_presets().keys()) | set(LEGACY_STAGE_SETS)


def resolve_location_preset(name_or_spec):
    """Trả về (spec_dict, approx_bool). Preset lạ không rơi về workshop."""
    presets = load_presets()
    if isinstance(name_or_spec, dict):
        pid = str(name_or_spec.get("preset") or name_or_spec.get("id") or "").strip().lower()
        if pid in presets:
            base = dict(presets[pid])
            base.update(name_or_spec)
            return base, False
        if name_or_spec.get("shell"):
            return dict(name_or_spec), False
        return {"shell": "interior", "palette": {"wall": "#20242c", "floor": "#181b21"}}, True
    key = str(name_or_spec or "").strip().lower()
    if key in presets:
        return dict(presets[key]), False
    if key in LEGACY_STAGE_SETS:
        sh = "outdoor" if key in ("track", "stadium", "meadow", "diorama") else "interior"
        return {"id": key, "legacy_set": key, "shell": sh}, False
    return {"id": key or "unknown", "shell": "interior", "palette": {"wall": "#20242c", "floor": "#181b21"}}, True


def assign_location_takes(sb, manifest=None):
    """Mỗi location trong manifest (loc:<id>) → gom các shot dùng cùng nơi chốn vào cùng một take."""
    if not isinstance(sb, dict):
        return sb
    shots = sb.get("shots") or []
    if not shots:
        return sb
    loc_by_id = {}
    for loc in (manifest or {}).get("locations") or []:
        if isinstance(loc, dict) and loc.get("id"):
            loc_by_id[loc["id"]] = loc

    takes = list(sb.get("takes") or [])
    existing_ids = {t.get("id") for t in takes if isinstance(t, dict) and t.get("id")}
    loc_take_map = {}

    for sh in shots:
        if not isinstance(sh, dict):
            continue
        loc_ref = sh.get("location")
        if not loc_ref:
            continue
        loc_id = str(loc_ref)[4:] if str(loc_ref).startswith("loc:") else str(loc_ref)
        take_id = f"take_loc_{loc_id}"
        if loc_id not in loc_take_map:
            loc_take_map[loc_id] = take_id
            if take_id not in existing_ids:
                loc_obj = loc_by_id.get(loc_id) or {}
                takes.append({
                    "id": take_id,
                    "location": f"loc:{loc_id}",
                    "shell": loc_obj.get("shell", "interior"),
                    "shots": [],
                })
                existing_ids.add(take_id)
        sh["take"] = take_id
        for t in takes:
            if isinstance(t, dict) and t.get("id") == take_id:
                sids = t.setdefault("shots", [])
                if sh.get("id") and sh["id"] not in sids:
                    sids.append(sh["id"])
                break

    if takes:
        sb["takes"] = takes
    return sb
