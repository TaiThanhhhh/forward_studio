"""Ngôn ngữ của kênh — một chỗ duy nhất (config/channel.json → language / locale / ui_language).

- language  : ngôn ngữ khán giả THẤY và NGHE (VO, text_fx, outro, thumbnail, tiêu đề, .srt). Hiện tại "en".
- locale    : định dạng số ("en-US" → 1,000°C · 2.5 ; "vi-VN" → 1.000°C · 2,5).
- ui_language: ngôn ngữ giao diện cho người làm (scripts.html, log, báo cáo QA) — "vi".

Đổi ngôn ngữ kênh = sửa `language` (và `locale`) trong config/channel.json; chuỗi khán giả thấy lấy từ
channel.json → copy.<language>.
"""
import re
from functools import cache

from ..common import channel

LOCALES = {"en-US": {"thousands": ",", "decimal": "."}, "en-GB": {"thousands": ",", "decimal": "."},
           "vi-VN": {"thousands": ".", "decimal": ","}}
DEFAULT_LOCALE = {"en": "en-US", "vi": "vi-VN"}
OCR_LANG = {"en": "eng", "vi": "vie+eng"}


_PROJECT = {"language": None}


def set_project_language(code):
    """Ngôn ngữ của DỰ ÁN đang chạy (storyboard.language) — dự án tiếng Việt cũ vẫn xử lý đúng khi kênh đã là en.
    None = theo kênh."""
    _PROJECT["language"] = code or None


def language():
    return _PROJECT["language"] or channel().get("language", "en")


def locale():
    if _PROJECT["language"] and _PROJECT["language"] != channel().get("language"):
        return DEFAULT_LOCALE.get(_PROJECT["language"], "en-US")
    return channel().get("locale") or DEFAULT_LOCALE.get(language(), "en-US")


VI_CHARS = set("ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùýĂÂĐÊÔƠƯ")


def detect(texts):
    """Đoán ngôn ngữ của lời đọc (dự án cũ không có trường language): có dấu tiếng Việt → vi."""
    s = " ".join(t or "" for t in texts)
    return "vi" if sum(c in VI_CHARS for c in s) >= 3 else None


def ocr_lang():
    return OCR_LANG.get(language(), "eng")


def copy(key, **kw):
    """Chuỗi khán giả thấy (CTA outro, tag…): channel.json → copy.<language>.<key>."""
    table = channel().get("copy", {}).get(language()) or {}
    s = table.get(key, key)
    return s.format(**kw) if kw else s


# ------------------------------------------------------------------ số
def fmt_number(x, decimals=None, loc=None):
    """1000 → '1,000' (en-US) / '1.000' (vi-VN); 2.5 → '2.5' / '2,5'."""
    sep = LOCALES.get(loc or locale(), LOCALES["en-US"])
    x = float(x)
    if decimals is None:
        decimals = 0 if abs(x - round(x)) < 1e-9 else (1 if abs(x * 10 - round(x * 10)) < 1e-9 else 2)
    s = f"{x:,.{decimals}f}"
    return s.replace(",", "\0").replace(".", sep["decimal"]).replace("\0", sep["thousands"])


def parse_number(s, loc=None):
    """'1,000' / '1.000' / '2.5' / '2,5' → float theo locale (để count_up đọc đúng)."""
    sep = LOCALES.get(loc or locale(), LOCALES["en-US"])
    s = s.strip().replace(sep["thousands"], "").replace(sep["decimal"], ".")
    return float(s)


NUM_IN_TEXT = re.compile(r"\d[\d,.]*\d|\d")

_ONES = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
         "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_TENS = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_SCALES = [(10 ** 12, "trillion"), (10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand")]


def int_words(n):
    """Số nguyên → chữ tiếng Anh (Mỹ, không 'and'): 1000 → 'one thousand', 525 → 'five hundred twenty-five'."""
    n = int(n)
    if n < 0:
        return "minus " + int_words(-n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("-" + _ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return _ONES[n // 100] + " hundred" + (" " + int_words(n % 100) if n % 100 else "")
    for base, name in _SCALES:
        if n >= base:
            return int_words(n // base) + " " + name + (" " + int_words(n % base) if n % base else "")
    return str(n)


def number_words(s):
    """'1,000' → 'one thousand' · '2.5' → 'two point five' · '0.03' → 'zero point zero three' (en)."""
    v = s.replace(",", "") if locale().startswith("en") else s.replace(".", "").replace(",", ".")
    if "." in v:
        whole, frac = v.split(".", 1)
        return int_words(int(whole or 0)) + " point " + " ".join(_ONES[int(c)] for c in frac if c.isdigit())
    return int_words(int(v))


# Vòng 26: đơn vị giữ nguyên kiểu chữ khi in hoa ("≈ 3 m" không thành "3 M" = triệu; "µs" không thành "ΜS" vỡ glyph).
# Cùng danh sách với CASE_UNITS trong engines/html/core.js (test đối chiếu) — dài trước, phân biệt hoa/thường.
CASE_UNITS = ["km/h", "kWh", "mAh", "kcal", "MHz", "GHz", "kHz", "µs", "μs", "µm", "μm", "mph", "min", "bpm", "Hz",
              "kW", "dB", "km", "cm", "mm", "nm", "ms", "ns", "ml", "mL", "kg", "mg", "g", "m", "s", "h"]
_CAPS_KEEP = re.compile(r"(?<=\d)(\s?)(" + "|".join(re.escape(u) for u in CASE_UNITS) + r")(?![A-Za-z])|[µμ]")


def caps(text):
    """In hoa chữ hiển thị (bìa, text_fx, outro) nhưng giữ đơn vị sau số và ký hiệu µ đúng kiểu SI."""
    s, out, i = str(text or ""), [], 0
    for m in _CAPS_KEEP.finditer(s):
        out.append(s[i:m.start()].upper())
        out.append(m.group(0))
        i = m.end()
    out.append(s[i:].upper())
    return "".join(out)


UNITS = [  # (mẫu sau số, đọc số ít, đọc số nhiều) — thứ tự quan trọng (dài trước)
    (r"°\s?C\b", "degree Celsius", "degrees Celsius"), (r"°\s?F\b", "degree Fahrenheit", "degrees Fahrenheit"),
    (r"°", "degree", "degrees"), (r"%", "percent", "percent"), (r"\s?km/h\b", "kilometer per hour", "kilometers per hour"),
    (r"\s?mph\b", "mile per hour", "miles per hour"), (r"\s?kg\b", "kilogram", "kilograms"),
    (r"\s?km\b", "kilometer", "kilometers"), (r"\s?cm\b", "centimeter", "centimeters"),
    (r"\s?mm\b", "millimeter", "millimeters"), (r"\s?ml\b", "milliliter", "milliliters"),
    (r"\s?kcal\b", "kilocalorie", "kilocalories"), (r"\s?bpm\b", "beat per minute", "beats per minute"),
    (r"\s?ms\b", "millisecond", "milliseconds"), (r"\s?g\b", "gram", "grams"), (r"\s?m\b", "meter", "meters"),
    (r"\s?s\b", "second", "seconds"), (r"\s?L\b", "liter", "liters"), (r"×|x\b", "times", "times"),
]
_UNIT_RE = [(re.compile(r"^" + p), one, many) for p, one, many in UNITS]


def spoken(text):
    """Chuẩn hoá để ĐỌC/đếm âm tiết: số + ký hiệu → chữ. '1,000°C' → 'one thousand degrees Celsius'.
    (vi: giữ nguyên — tiếng Việt đếm âm tiết theo common.spoken_syllables.)"""
    if not language().startswith("en") or not text:
        return text or ""
    out, i = [], 0
    for m in NUM_IN_TEXT.finditer(text):
        if m.start() < i:
            continue
        out.append(text[i:m.start()])
        num = m.group(0).rstrip(".,")
        end = m.start() + len(num)
        words = number_words(num)
        rest = text[end:]
        for rx, one, many in _UNIT_RE:
            u = rx.match(rest)
            if u:
                words += " " + (one if num in ("1", "1.0") else many)
                end += u.end()
                break
        if text[m.start() - 1:m.start()] == "-" and (m.start() < 2 or not text[m.start() - 2].isalnum()):
            out[-1] = out[-1][:-1]
            words = "minus " + words
        out.append(words)
        i = end
    out.append(text[i:])
    s = "".join(out)
    return s.replace("&", " and ").replace("→", " to ").replace("×", " times ")


# ------------------------------------------------------------------ âm tiết (tiếng Anh)
def en_syllables(word):
    """Đếm âm tiết một từ tiếng Anh (heuristic của cartoon-short-kit/tools/timing.py, sửa: số đã đổi thành chữ)."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    v = re.findall(r"[aeiouy]+", w)
    n = len(v)
    if w.endswith("e") and n > 1 and not w.endswith(("le", "ee", "ye")):
        n -= 1
    if w.endswith("ed") and n > 1 and not w.endswith(("ted", "ded")):
        n -= 1
    return max(1, n)


def word_list(text):
    """Từ khi đọc (đã chuẩn hoá số) — dùng cho mật độ lời và căn thời gian."""
    return [w for w in re.split(r"[\s\-–—]+", spoken(text)) if re.search(r"[A-Za-z0-9]", w)]


def syllables_spoken(text):
    if language().startswith("en"):
        return sum(en_syllables(w) for w in word_list(text))
    from ..common import spoken_syllables  # noqa: PLC0415 — tiếng Việt: một âm tiết mỗi chữ
    return spoken_syllables(text)


def word_count(text):
    return len(word_list(text))


@cache
def pace():
    """Nhịp đọc mục tiêu: channel.json → script.words_per_sec (kit: ~3.7 từ/giây)."""
    return float(channel().get("script", {}).get("words_per_sec", 3.7))


# ------------------------------------------------------------------ tách cụm phụ đề (vòng 26: .srt + chữ cháy dùng chung)
CLAUSE_END = (".", "!", "?", ",", ";", ":")
_STOP = (".", "!", "?")
_NUM_WORDS = frozenset({
    "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
    "fifteen", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety", "hundred", "thousand",
    "million", "billion", "half", "quarter",
})
GLUE_PREV = _NUM_WORDS | frozenset({
    "a", "an", "the", "my", "your", "its", "our", "their", "this", "that", "these", "those",
    "to", "of", "in", "on", "at", "by", "for", "from", "into", "over", "under", "with", "per", "about", "around",
    "nearly", "almost", "no", "not", "more", "less", "than", "every", "each",
})


def glue_break(prev_w):
    """True nếu cắt SAU từ này là xấu: mạo từ/giới từ/số (tránh 'three | meters', 'the | table', 'on | purpose')."""
    t = str(prev_w).strip("'\"").lower().rstrip("-")
    if not t or t.endswith(CLAUSE_END):
        return False
    return t in GLUE_PREV or any(ch.isdigit() for ch in t) or any(p in _NUM_WORDS for p in t.split("-"))


def _numeric(w):
    t = str(w).strip("'\"").lower().rstrip("-")
    return any(ch.isdigit() for ch in t) or any(p in _NUM_WORDS for p in t.split("-"))


_NUM_LINK = frozenset({"and", "a", "an", "point", "in", "out", "of"})
_APPROX = frozenset({"about", "over", "under", "nearly", "almost", "around", "roughly", "only", "just", "some"})
_RATE_LEAD = frozenset({"a", "an", "per", "each", "every"})
_RATE_UNIT = frozenset({"second", "minute", "hour", "day", "week", "month", "year", "rep", "floor", "story"})


def _bare(w):
    return str(w).strip("'\"").lower().rstrip("-").rstrip(".,;:!?")


def number_spans(ws):
    """Vòng 27: khối số KHÔNG được cắt trên phụ đề — 'two and a half miles', 'six hundred miles an hour',
    'seventy-five centimeters', '38 microseconds a day'. Trả [(i, j)] (j loại trừ), mỗi khối ≤ 7 từ."""
    out, i, n = [], 0, len(ws)
    while i < n:
        if not _numeric(ws[i]["w"]) or str(ws[i]["w"]).endswith(CLAUSE_END):
            i += 1
            continue
        j = i + 1
        while j < n and not str(ws[j - 1]["w"]).endswith(CLAUSE_END):
            b = _bare(ws[j]["w"])
            if _numeric(ws[j]["w"]):
                j += 1
            elif b in _NUM_LINK and j + 1 < n and not str(ws[j]["w"]).endswith(CLAUSE_END) \
                    and (_numeric(ws[j + 1]["w"]) or _bare(ws[j + 1]["w"]) in _NUM_LINK
                         or (b in ("a", "an") and _bare(ws[j - 1]["w"]) in ("half", "quarter"))):
                j += 1                                                  # two and a half / nine in ten / one out of
            else:
                break
        if j < n and not str(ws[j - 1]["w"]).endswith(CLAUSE_END):
            b = _bare(ws[j]["w"])
            if b.isalpha() and b not in GLUE_PREV and b not in ("and", "or", "but", "so", "is", "are", "was", "were"):
                j += 1                                                  # đơn vị: miles, cats, floors…
                if j + 1 < n and not str(ws[j - 1]["w"]).endswith(CLAUSE_END) and _bare(ws[j]["w"]) in _RATE_LEAD \
                        and _bare(ws[j + 1]["w"]).rstrip("s") in _RATE_UNIT:
                    j += 2                                              # 'an hour', 'a day', 'per second'
        a = i - 1 if i > 0 and _bare(ws[i - 1]["w"]) in _APPROX and not str(ws[i - 1]["w"]).endswith(CLAUSE_END) else i
        if j - a >= 2:
            out.append((a, min(j, a + 7)))
        i = j
    return out


def _ctext(ws):
    return " ".join(x["w"] for x in ws)


def phrase_chunks(words, max_words=7, max_chars=42, min_words=3, slack=0, stop_merge=True, min_sec=0.0):
    """Cụm phụ đề của MỘT câu VO: ngắt ở dấu câu trước, rồi mỗi vế chia bằng quy hoạch động (ít cụm, đều, phạt nặng
    cắt sau mạo từ/giới từ/số, phạt cụm < min_words); `slack` cho phép vượt max_words thêm vài từ khi cần giữ cụm.
    Cụm ngắn (≤ min_words−1 từ hoặc < min_sec giây) gộp vào cụm trước nếu vừa; `stop_merge=False` = không gộp qua
    dấu chấm câu (chữ cháy luôn ngắt ở '.', '?', '!'). O(số từ × max_words)."""
    words = [w for w in words if str(w.get("w") or "").strip()]
    clauses, cur = [], []
    for w in words:
        cur.append(w)
        if str(w["w"]).endswith(CLAUSE_END):
            clauses.append(cur)
            cur = []
    if cur:
        clauses.append(cur)
    hard_w, hard_c = max_words + slack, max_chars + 8 * slack
    out = []
    for cl in clauses:
        n = len(cl)
        best = [0.0] + [float("inf")] * n
        back = [0] * (n + 1)
        spans = number_spans(cl)
        inside = set()                                       # vòng 27: cấm cắt giữa khối số + đơn vị
        for a, b in spans:
            inside.update(range(a + 1, b))
        span_w = max([hard_w] + [b - a + 1 for a, b in spans])
        for j in range(1, n + 1):
            if j < n and j in inside:
                continue
            for i in range(max(0, j - span_w), j):
                if best[i] == float("inf"):
                    continue
                size, chars = j - i, len(_ctext(cl[i:j]))
                over = size > hard_w or (size > 1 and chars > hard_c)
                if over and not any(a >= i and b <= j and (b - a) >= size - 1 for a, b in spans):
                    continue                                 # chỉ vượt trần khi cụm gần như chỉ gồm một khối số
                cost = 10.0 + 0.5 * size * size + 6.0 * max(0, size - max_words) + 2.0 * max(0, chars - max_chars)
                if j < n and glue_break(cl[j - 1]["w"]):
                    cost += 40.0 if _numeric(cl[j - 1]["w"]) else 30.0     # số | đơn vị tệ hơn mạo từ | danh từ
                if size < min_words and n >= min_words:
                    cost += 20.0 if size == 1 else 8.0                  # một từ mồ côi ('tall.', 'day.') là tệ nhất
                if best[i] + cost < best[j]:
                    best[j], back[j] = best[i] + cost, i
        parts, j = [], n
        while j > 0:
            parts.append(cl[back[j]:j])
            j = back[j]
        out.extend(reversed(parts))

    def dur(c):
        return float(c[-1]["end"]) - float(c[0]["start"])

    merged = []
    for c in out:
        if merged:
            prev = merged[-1]
            small = min(len(c), len(prev)) <= max(1, min_words - 1) or (min_sec and min(dur(c), dur(prev)) < min_sec)
            j = prev + c
            lone = len(c) == 1 and str(c[-1]["w"]).endswith(CLAUSE_END)   # vòng 27: từ cuối câu mồ côi ('tall.')
            if small and (stop_merge or not str(prev[-1]["w"]).endswith(_STOP)) \
                    and len(j) <= hard_w + lone and len(_ctext(j)) <= hard_c + 12 * lone:
                merged[-1] = j
                continue
        merged.append(c)
    return merged
