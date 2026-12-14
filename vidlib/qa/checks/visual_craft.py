"""Các kiểm QA chất lượng hình ảnh & ngữ pháp hybrid (nhánh feat/frame-fill — tất cả mức VÀNG, chưa chặn):
- VIỆC 3: place_missing — shot 3D thiếu nơi chốn phía sau (chỉ có nền đen trống)
- VIỆC 4: card_share — tỉ lệ beat thẻ chữ/dashboard > 15% hoặc > 1 beat
- VIỆC 5: hybrid_grammar — vi phạm 4 lớp hybrid cố định (config/hybrid_grammar.json)
- VIỆC 9: cast_match — vai nhân vật / bối cảnh trong lời đọc không khớp với hình
- VIỆC 10: inside_missing — lời đọc giải thích cơ chế bên trong nhưng thiếu shot dive/cutaway/explode
"""
from ..types import Check


def _is_three_shot(s):
    c = s.get("code") or {}
    eng = c.get("engine")
    sc = c.get("scene")
    if eng == "three":
        return True
    return eng is None and sc == "stage"


def _is_inside_shot(s):
    p = (s.get("code") or {}).get("params") or {}
    fr = p.get("frame") if isinstance(p.get("frame"), dict) else {}
    return bool(p.get("cutaway") or p.get("explode") or fr.get("dive"))


def check_place_missing(csb):
    """VIỆC 3 — QA VÀNG `place_missing`: shot 3D phải có `place` hoặc `set` khác `black`."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    three_shots = [s for s in shots if _is_three_shot(s)]
    if not three_shots:
        return Check(
            id="place_missing",
            label_vi="nơi chốn 3 lớp (place_missing)",
            severity="green",
            value="không có shot 3D cần kiểm",
            limit="mọi shot 3D có place/set thực (trừ cảnh cắt bổ/dive)",
            ok=True,
        )
    missing = []
    for s in three_shots:
        if _is_inside_shot(s):
            continue
        p = (s.get("code") or {}).get("params") or {}
        place = str(s.get("place") or p.get("place") or "").strip().lower()
        st = str(p.get("set") or "black").strip().lower()
        has_place = (bool(place) and place != "black") or (bool(st) and st != "black")
        if not has_place:
            missing.append(s.get("id", "?"))
    if missing:
        return Check(
            id="place_missing",
            label_vi="nơi chốn 3 lớp (place_missing)",
            severity="yellow",
            value=f"{len(missing)}/{len(three_shots)} shot 3D thiếu nơi chốn (nền đen trống): {', '.join(missing[:4])}",
            limit="mọi shot 3D có place/set thực",
            ok=None,
        )
    return Check(
        id="place_missing",
        label_vi="nơi chốn 3 lớp (place_missing)",
        severity="green",
        value=f"đạt ({len(three_shots)}/{len(three_shots)} shot 3D có nơi chốn)",
        limit="mọi shot 3D có place/set thực",
        ok=True,
    )
