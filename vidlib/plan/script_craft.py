"""Nghề viết lời (D-043): độ khó đọc, nhịp câu, câu mở, nối nhân quả, tiêu đề. Ngưỡng ở `config/channel.json → script.craft`,
căn cứ ở `docs/PLAYBOOK.md`. Chỉ nhắc (warn/info), không chặn: đây là xác suất giữ chân, không phải đúng sai."""

import re

from .. import tts
from ..common import channel

NUMBER = re.compile(
    r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|(?:thir|four|fif|six|seven|eigh|nine)teen|twenty|thirty|"
    r"forty|fifty|sixty|seventy|eighty|ninety|hundred|thousand|million|billion|percent|half|twice|double)\b|"
    r"\bone (pint|mile|second|minute|step|gram|pound|foot|inch)",
    re.I,
)


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    n = len(re.findall(r"[aeiouy]+", w)) - (w.endswith("e") and not w.endswith("le"))
    return max(1, n)


def measure(vos):
    """Số đo của cả lời đọc: grade (Flesch–Kincaid), mean/longest (từ mỗi câu), links (từ nối nhân quả)."""
    text = " ".join(tts.strip_tags(v or "") for v in vos)
    sents = [s for s in re.split(r"[.!?…]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z']+", text)
    if not sents or not words:
        return None
    per = [len(re.findall(r"[A-Za-z']+", s)) for s in sents]
    links = "|".join(channel()["script"]["craft"]["links"])
    return {
        "grade": 0.39 * len(words) / len(sents) + 11.8 * sum(map(syllables, words)) / len(words) - 15.59,
        "mean": len(words) / len(sents),
        "longest": max(per),
        "first": sents[0].strip(),
        "first_words": per[0],
        "links": len(re.findall(rf"\b({links})\b", text.lower())),
    }


def lint(sb):
    c = ((channel().get("script") or {}).get("craft")) or {}
    shots = [s for s in sb.get("shots") or [] if tts.strip_tags(s.get("vo", ""))]
    m = c and len(shots) >= 5 and measure([s["vo"] for s in shots])
    if not m:
        return []
    said = [
        (m["grade"] > c["grade_max"], f"Lời khó đọc: lớp {m['grade']:.1f} (nên ≤ {c['grade_max']}) — dùng từ đơn giản."),
        (m["mean"] > c["sentence_mean_max"], f"Câu trung bình {m['mean']:.1f} từ (nên ≤ {c['sentence_mean_max']})."),
        (m["first_words"] > c["hook_words_max"], f"Câu mở {m['first_words']} từ (≤{c['hook_words_max']}): {m['first']}"),
        (NUMBER.search(m["first"]), "Câu mở có con số — để số cho cảnh 2, câu mở chỉ gieo câu hỏi."),
        (not any(NUMBER.search(s["vo"]) for s in shots[1:4]), "Cảnh 2–4 chưa có con số nào — chỗ người xem hay bỏ đi."),
        (m["links"] < c["links_min"], f"Mới {m['links']} chỗ nối nhân quả (but/so/because…), nên ≥ {c['links_min']}."),
        (re.match(c["title_avoid"], str(sb.get("title") or ""), re.I), "Tiêu đề mở bằng This/These kém hơn — dùng Why."),
    ]  # fmt: skip
    from ..qa.checks.question_arc import check_question_arc  # noqa: PLC0415

    arc = sb.get("question_arc") and check_question_arc(sb)  # cổng QA hỏi đúng điều này sau khi dựng
    if arc and arc.ok is False:
        said.append((True, f"Vòng câu hỏi (ước theo target_sec): {arc.value}."))
    return [{"level": "warn", "where": "lời kể", "msg": msg} for bad, msg in said if bad]
