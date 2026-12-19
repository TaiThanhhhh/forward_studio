"""PHẦN B9 — 5 kiểm QA VÀNG cho bản kê thế giới (manifest):
  - manifest_drift: nhân vật/vật bị sửa lệch thuộc tính (màu, outfit, seed, vật liệu) giữa các shot so với manifest.
  - manifest_coverage: lời đọc nhắc danh từ không có id trong manifest, hoặc shot dùng prop ngoài manifest.
  - asset_fallback: có id phải dùng giấy cắt dự phòng card2d (bước 7 resolver).
  - species_approx: có loài lạ phải ước lượng theo body plan gần nhất (B3).
  - location_approx: có nơi chốn lạ phải dựng ước lượng (B8).
"""

import re

from ..types import Check

DECORATIVE_TYPES = frozenset({
    "lightlabel", "ruler", "arc", "band", "sign", "text", "glow", "fx", "vector", "multiplane",
})
DRIFT_KEYS = ("color", "skin", "hair", "outfit", "seed", "height_m", "species", "material")


def check_manifest_drift(csb, manifest=None):
    """VÀNG: phát hiện thuộc tính nhân vật/vật lệch so với manifest.build giữa các shot."""
    if not manifest and not (csb or {}).get("manifest_build"):
        return Check(id="manifest_drift", label_vi="nhất quán manifest (drift)", severity="green",
                     value="không dùng manifest", ok=True)
    build = (manifest or {}).get("build") or (csb or {}).get("manifest_build") or {}
    drifts = []
    seen_char_state = {}

    for sh in (csb or {}).get("shots") or []:
        sid = sh.get("id", "?")
        props = ((sh.get("code") or {}).get("params") or {}).get("props") or []
        for pr in props:
            if not isinstance(pr, dict):
                continue
            if pr.get("_drift_overrides"):
                for k in pr["_drift_overrides"]:
                    drifts.append(f"{sid}.{pr.get('id', '?')}.{k}")
            ref = pr.get("manifest_ref") or pr.get("ref")
            if not ref and pr.get("id"):
                if f"char:{pr['id']}" in build:
                    ref = f"char:{pr['id']}"
                elif f"obj:{pr['id']}" in build:
                    ref = f"obj:{pr['id']}"
            if ref and ref in build:
                bp = (build[ref] or {}).get("params") or {}
                for k in DRIFT_KEYS:
                    if k in pr and k in bp and bp[k] not in (None, "", [], {}) and pr[k] != bp[k]:
                        drifts.append(f"{sid}.{ref}.{k}")
                # So chéo giữa các shot cùng 1 ref (đổi màu/outfit tay ở 1 shot)
                snap = {k: pr.get(k) for k in ("color", "skin", "outfit", "seed") if k in pr}
                if ref in seen_char_state:
                    for k, val in snap.items():
                        if k in seen_char_state[ref] and seen_char_state[ref][k] != val:
                            drifts.append(f"{sid}.{ref}.{k}!=prev")
                else:
                    seen_char_state[ref] = snap

    drifts = sorted(set(drifts))
    ok = not drifts
    return Check(
        id="manifest_drift",
        label_vi="nhất quán manifest (drift)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(drifts)} lệch: {', '.join(drifts[:4])}",
        ok=ok,
        detail="; ".join(drifts),
    )


def check_manifest_coverage(csb, manifest=None):
    """VÀNG: lời đọc nhắc đối tượng không có id hoặc shot dùng prop ngoài manifest."""
    if not manifest:
        return Check(id="manifest_coverage", label_vi="độ phủ manifest (coverage)", severity="green",
                     value="không dùng manifest", ok=True)
    known_ids = set()
    for sec, pfx in (("characters", "char:"), ("objects", "obj:"), ("locations", "loc:")):
        for it in manifest.get(sec) or []:
            if isinstance(it, dict) and it.get("id"):
                known_ids.add(it["id"])
                known_ids.add(f"{pfx}{it['id']}")

    outside = []
    for sh in (csb or {}).get("shots") or []:
        sid = sh.get("id", "?")
        props = ((sh.get("code") or {}).get("params") or {}).get("props") or []
        for pr in props:
            if not isinstance(pr, dict):
                continue
            pt = str(pr.get("type") or "").lower()
            if pt in DECORATIVE_TYPES or pr.get("frame") is False:
                continue
            ref = pr.get("manifest_ref") or pr.get("ref")
            pid = pr.get("id")
            if ref and ref in known_ids:
                continue
            if pid and pid in known_ids:
                continue
            outside.append(f"{sid}:{pid or pt}")

    # Kiểm tra các cơ quan/vai rõ ràng nhắc trong lời đọc mà chưa có trong manifest
    vo_blob = " ".join(str(sh.get("vo") or "") for sh in (csb or {}).get("shots") or []).lower()
    missing_vo = []
    for kw in ("lungs", "diaphragm", "stomach", "peritoneum", "heart", "horse", "runner", "beekeeper", "honeycomb"):
        if re.search(rf"\b{kw}\b", vo_blob):
            if not any(kw in str(k).lower() or kw.rstrip("s") in str(k).lower() for k in known_ids):
                missing_vo.append(kw)

    issues = outside + [f"vo_missing:{w}" for w in missing_vo]
    ok = not issues
    return Check(
        id="manifest_coverage",
        label_vi="độ phủ manifest (coverage)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"{len(issues)} thiếu/ngoài manifest: {', '.join(issues[:4])}",
        ok=ok,
        detail="; ".join(issues),
    )


def check_asset_fallback(csb, manifest=None):
    build = (manifest or {}).get("build") or (csb or {}).get("manifest_build") or {}
    fb = [
        ref for ref, b in build.items()
        if isinstance(b, dict) and (b.get("asset_fallback") or b.get("source") == "card2d_fallback")
    ]
    ok = not fb
    return Check(
        id="asset_fallback",
        label_vi="dự phòng giấy cắt (asset_fallback)",
        severity="green" if ok else "yellow",
        value="0" if ok else f"{len(fb)} mục: {', '.join(fb[:4])}",
        ok=ok,
    )


def check_species_approx(csb, manifest=None):
    build = (manifest or {}).get("build") or (csb or {}).get("manifest_build") or {}
    approx = [ref for ref, b in build.items() if isinstance(b, dict) and b.get("species_approx")]
    ok = not approx
    return Check(
        id="species_approx",
        label_vi="ước lượng loài (species_approx)",
        severity="green" if ok else "yellow",
        value="0" if ok else f"{len(approx)} loài: {', '.join(approx[:4])}",
        ok=ok,
    )


def check_location_approx(csb, manifest=None):
    build = (manifest or {}).get("build") or (csb or {}).get("manifest_build") or {}
    approx = [ref for ref, b in build.items() if isinstance(b, dict) and b.get("location_approx")]
    for sh in (csb or {}).get("shots") or []:
        if ((sh.get("code") or {}).get("params") or {}).get("location_approx"):
            approx.append(sh.get("id", "?"))
    approx = sorted(set(approx))
    ok = not approx
    return Check(
        id="location_approx",
        label_vi="ước lượng nơi chốn (location_approx)",
        severity="green" if ok else "yellow",
        value="0" if ok else f"{len(approx)} nơi: {', '.join(approx[:4])}",
        ok=ok,
    )


def run_all_manifest_checks(csb, manifest=None):
    return [
        check_manifest_drift(csb, manifest),
        check_manifest_coverage(csb, manifest),
        check_asset_fallback(csb, manifest),
        check_species_approx(csb, manifest),
        check_location_approx(csb, manifest),
    ]
