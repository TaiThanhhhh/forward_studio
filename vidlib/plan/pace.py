"""Hợp đồng nhịp MỘT NGUỒN cho mỗi video (story_film) — thay các ngưỡng chồng chéo trước đây (D-032).

Một video = một hợp đồng, tính từ chính kịch bản của nó (không phải một bộ số chung cho cả kênh):
- `wps`    từ đọc trên mỗi giây video thành phẩm (đã gồm khoảng nghỉ; channel.json → pace.program_wps).
- `profile` nếu storyboard không ghi length_profile: tự chọn theo số từ ÷ wps
           (≤ 36 s short · ≤ 45 s explainer · còn lại long).
- `hook_sec` câu hook nói xong trước mốc này — linter, QA hook, question_arc, title_spoken cùng đọc `pace.hook_sec`.
- `shot`    mỗi shot một câu nên độ dài shot đi theo câu; chỉ có một trần (shot_max / shot_max_code).
Video không bật story_film giữ số cũ (baseline không đổi).
"""
import os

from .. import lang, tts
from ..common import ROOT, duration_profile, hook_sec, load_json, pace_cfg
from . import story_film


def enabled(sb):
    ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {})
    return story_film.enabled(sb, ms)


def total_words(sb):
    return sum(lang.word_count(tts.strip_tags(s.get("vo", ""))) for s in (sb or {}).get("shots") or [])


def _explicit_profile(sb):
    f = (sb or {}).get("format") or {}
    return str((sb or {}).get("length_profile") or f.get("length_profile") or "").strip().lower()


def contract(sb):
    """Hợp đồng nhịp của một video: dict {profile, wps, words, est_sec, hook_sec, shot_avg, shot_max, shot_max_code}."""
    c = pace_cfg()
    wps = float(c["program_wps"])
    words = total_words(sb)
    est = words / wps if wps else 0.0
    name = _explicit_profile(sb)
    auto = not name and bool(c.get("auto_profile"))
    if auto:
        name = "short" if est <= 36 else "explainer" if est <= 45 else "long"
    prof = duration_profile(name or sb)
    if auto and words:  # D-050: độ dài là kết quả của kịch bản, khoảng cho phép bám số giây kịch bản cần
        prof = {**prof, "target_sec": round(est), "min_sec": round(est * 0.85), "max_sec": round(est * 1.15)}
    return {"profile": prof["name"], "wps": wps, "wps_tol": float(c["wps_tol"]), "words": words, "est_sec": round(est, 1),
            "min_sec": prof["min_sec"], "max_sec": prof["max_sec"], "hook_sec": hook_sec(),
            "hook_shot_max": hook_sec() + 1.5, "shot_avg": [c["shot_avg_min"], c["shot_avg_max"]],
            "shot_max": c["shot_max"], "shot_max_code": c["shot_max_code"]}


def apply(sb, prof):
    """Ghi đè dải nhịp của profile bằng hợp đồng (chỉ khi story_film)."""
    if not enabled(sb):
        return prof
    k = contract(sb)
    p = dict(duration_profile(k["profile"]))
    p.update({"min_sec": k["min_sec"], "max_sec": k["max_sec"]})
    p.update({"shot_avg_min": k["shot_avg"][0], "shot_avg_max": k["shot_avg"][1], "shot_max_sec": k["shot_max"],
              "code_shot_max_sec": k["shot_max_code"], "hook_max_sec": k["hook_shot_max"]})
    return p


def describe(sb):
    k = contract(sb)
    return (f"Hợp đồng nhịp: profile {k['profile']} ({k['min_sec']}–{k['max_sec']}s) · {k['words']} từ ≈ {k['est_sec']}s "
            f"ở {k['wps']:g} từ/giây · hook nói xong ≤ {k['hook_sec']:g}s · shot ≤ {k['shot_max']:g}s")
