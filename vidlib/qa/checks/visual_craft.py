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


CARD_SCENES = frozenset({
    "fact", "callout", "hero_stat", "dossier", "meter", "title",
    "textcard", "stat_card", "lift3d", "recipe:depth_layers",
})


def _is_card_shot(s):
    if str(s.get("mode") or "").lower() == "textcard":
        return True
    c = s.get("code") or {}
    sc = str(c.get("scene") or "").strip().lower()
    if sc in CARD_SCENES or sc.startswith("recipe:"):
        return True
    return False


def check_card_share(csb, tl=None, max_share=0.15, max_beats=1):
    """VIỆC 4 — QA VÀNG `card_share`: tổng thời lượng thẻ chữ/dashboard ≤ 15% và tối đa 1 beat/video."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    if not shots:
        return Check(
            id="card_share",
            label_vi="hạn mức thẻ chữ (card_share)",
            severity="green",
            value="0% (0 thẻ)",
            limit=f"≤ {max_share:.0%} thời lượng · tối đa {max_beats} thẻ",
            ok=True,
        )
    seg_dur = {}
    total_dur = 0.0
    if tl and tl.get("segments"):
        for seg in tl["segments"]:
            sid = seg.get("sid")
            d = float(seg.get("dur") or 0.0)
            if sid and sid != "OUTRO":
                seg_dur[sid] = d
                total_dur += d
    if total_dur <= 0.0:
        for s in shots:
            d = float(s.get("target_sec") or 3.0)
            seg_dur[s.get("id", "")] = d
            total_dur += d
    total_dur = max(total_dur, 0.1)

    card_ids = []
    card_dur = 0.0
    for s in shots:
        if _is_card_shot(s):
            sid = s.get("id", "?")
            card_ids.append(sid)
            card_dur += float(seg_dur.get(sid, s.get("target_sec") or 3.0))
    share = card_dur / total_dur
    bad = (share > max_share + 1e-6) or (len(card_ids) > max_beats)
    ids_str = f" ({', '.join(card_ids[:4])})" if card_ids else ""
    return Check(
        id="card_share",
        label_vi="hạn mức thẻ chữ (card_share)",
        severity="yellow" if bad else "green",
        value=f"{share:.0%} · {len(card_ids)} thẻ{ids_str}",
        limit=f"≤ {max_share:.0%} thời lượng · tối đa {max_beats} thẻ",
        ok=None if bad else True,
    )

