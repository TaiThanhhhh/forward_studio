"""PHẦN C2 — QA `title_spoken` (VÀNG):
Kiểm ≥ 60% từ nội dung của `titles[0]` (bỏ hashtag, stopword, so không dấu) có trong câu VO đầu tiên,
và câu đầu đó nói xong ≤ 2.5 giây (đọc mốc từ `vo` / `vidlib/audio/timing.py`).
"""

import re
import unicodedata

from ...core.common import hook_sec
from ..types import Check

STOPWORDS = frozenset({
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "in", "on", "at", "for", "from", "by", "with", "about",
    "into", "over", "after", "before", "and", "or", "but", "so", "if",
    "it", "its", "this", "that", "these", "those", "you", "your", "we",
    "our", "they", "their", "do", "does", "did", "have", "has", "had",
    "can", "could", "will", "would", "should", "may", "might", "really",
    "actually", "just", "ever", "very", "here", "there", "what", "why",
    "how", "when", "where", "who",
})


def _strip_accents(text):
    s = str(text or "").replace("đ", "d").replace("Đ", "D")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")


def _content_words(text):
    clean = re.sub(r"#\S+", " ", str(text or ""))
    clean = re.sub(r"\[[^\]]+\]", " ", clean)  # bỏ audio tag [curious]
    clean = _strip_accents(clean).lower()
    toks = re.findall(r"[a-z0-9]+", clean)
    return [t for t in toks if len(t) > 1 and t not in STOPWORDS]


def _first_sentence(text):
    s = re.sub(r"\[[^\]]+\]", " ", str(text or "")).strip()
    if not s:
        return ""
    m = re.split(r"(?<=[.!?])\s+", s, maxsplit=1)
    return m[0].strip()


def _first_sentence_end_sec(csb, vo=None):
    """Mốc kết thúc câu VO đầu tiên từ `vo` (đã căn bởi timing.py) hoặc ước lượng target_sec."""
    lines = (vo or {}).get("lines") or []
    if lines:
        ln0 = lines[0]
        words = ln0.get("words") or []
        if words:
            for w in words:
                tok = str(w.get("w") or "").strip()
                if re.search(r"[.!?][\"”']*$", tok) and w.get("end") is not None:
                    return float(w["end"])
            if words[-1].get("end") is not None:
                return float(words[-1]["end"])
        if ln0.get("end") is not None:
            return float(ln0["end"])
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    if shots and shots[0].get("target_sec") is not None:
        return float(shots[0]["target_sec"])
    return None


def _primary_title(csb):
    pub = (csb or {}).get("publish") or {}
    yt = pub.get("youtube_shorts") or {}
    titles = yt.get("titles") or pub.get("titles") or []
    if titles and str(titles[0]).strip():
        return str(titles[0]).strip()
    return str((csb or {}).get("title") or (csb or {}).get("topic") or "").strip()


def check_title_spoken(csb, vo=None, min_overlap=0.60, max_sec=None):
    """VÀNG: câu VO đầu chứa ≥ 60% từ nội dung của titles[0] và nói xong ≤ hook_sec (pace.hook_sec)."""
    max_sec = hook_sec() if max_sec is None else max_sec
    title = _primary_title(csb)
    t_words = _content_words(title)
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    raw_vo = ""
    lines = (vo or {}).get("lines") or []
    if lines and lines[0].get("text"):
        raw_vo = str(lines[0]["text"])
    elif shots:
        raw_vo = str(shots[0].get("vo") or "")
    first_sent = _first_sentence(raw_vo)
    v_words = set(_content_words(first_sent))

    if not t_words:
        return Check(id="title_spoken", label_vi="câu đầu = câu hỏi tiêu đề (title_spoken)",
                     severity="yellow", value="thiếu titles[0]", limit="≥ 60%, ≤ 2.5s", ok=False)

    matched = [w for w in t_words if w in v_words or w.rstrip("s") in {x.rstrip("s") for x in v_words}]
    ratio = len(matched) / max(1, len(t_words))
    end_sec = _first_sentence_end_sec(csb, vo=vo)

    issues = []
    if ratio < min_overlap - 1e-9:
        issues.append(f"khớp từ {ratio * 100:.0f}% < {min_overlap * 100:.0f}%")
    if end_sec is not None and end_sec > max_sec + 1e-6:
        issues.append(f"xong lúc {end_sec:.2f}s > {max_sec:.1f}s")
    ok = not issues
    sec_str = f", {end_sec:.2f}s" if end_sec is not None else ""
    return Check(
        id="title_spoken",
        label_vi="câu đầu = câu hỏi tiêu đề (title_spoken)",
        severity="green" if ok else "yellow",
        value=f"{ratio * 100:.0f}% khớp{sec_str}" if ok else "; ".join(issues),
        limit=f"≥ {min_overlap * 100:.0f}%, ≤ {max_sec:.1f}s",
        ok=ok,
        detail=f"title='{title}' | vo0='{first_sent}'",
    )
