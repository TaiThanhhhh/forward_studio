"""PHẦN V1 — Phân tích từng câu lời đọc (visual_intent) để chọn hình minh hoạ đúng ý.

Mỗi câu trong lời đọc của storyboard sinh 1 bản ghi:
  - shot_id, sentence_index, sentence
  - intent_type: action | claim | number | comparison | cause_effect | mechanism |
                 place_or_time | reaction | question_twist | takeaway
  - keywords, primary_keyword (danh từ/động từ chính)
  - keyword_times (mốc giây từng từ từ alignment/wordsync nếu có)
  - manifest_ids (char:/obj:/loc: liên quan)
  - metaphor (id + mechanism khớp từ motionplan.match)
  - grammar (quy tắc hình đọc từ config/visual_grammar.json)

Ghi vào `storyboard["visual_intents"]` khi cờ `line_illustration` bật.
"""

import functools
import os
import re

from ..common import CONFIG_DIR, ROOT, load_json
from . import motionplan, story_lint

WORD_RE = re.compile(r"[a-zA-Z][a-zA-Z0-9'-]{1,}")

# Thứ tự ưu tiên khi một câu khớp nhiều mẫu phân loại
INTENT_PRIORITY = (
    "takeaway",
    "claim",
    "comparison",
    "number",
    "mechanism",
    "cause_effect",
    "place_or_time",
    "reaction",
    "question_twist",
    "action",
)


def enabled(sb=None, ms=None):
    """Kiểm cờ `line_illustration` ở storyboard trước rồi mới tới brand/motion_system.json."""
    if isinstance(sb, dict) and "line_illustration" in sb:
        return bool(sb.get("line_illustration"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool(ms.get("line_illustration", False))


def _mtime(path):
    try:
        return os.path.getmtime(path)
    except OSError:
        return 0.0


@functools.lru_cache(maxsize=4)
def _load_grammar_cached(_mt):
    return load_json(os.path.join(CONFIG_DIR, "visual_grammar.json"), {}) or {}


def grammar():
    return _load_grammar_cached(_mtime(os.path.join(CONFIG_DIR, "visual_grammar.json")))


def _strip_tags(text):
    return re.sub(r"\[[^\]]+\]", " ", str(text or "")).strip()


def extract_keywords(sentence, limit=6):
    """Rút danh từ / động từ chính từ câu tiếng Anh (bỏ stopwords trong config/visual_grammar.json)."""
    g = grammar()
    stop = set(g.get("stopwords") or [])
    clean = _strip_tags(sentence).lower()
    out = []
    for tok in WORD_RE.findall(clean):
        w = tok.strip("'-")
        if len(w) < 3 or w in stop:
            continue
        if w not in out:
            out.append(w)
        if len(out) >= limit:
            break
    return out


def classify_sentence(sentence, shot=None, sb=None):
    """Xếp loại câu vào 1 trong 10 intent_type dựa trên config/visual_grammar.json + metadata shot."""
    g = grammar()
    patterns = g.get("classification_patterns") or {}
    clean = _strip_tags(sentence)
    low = clean.lower()
    sh = shot if isinstance(shot, dict) else {}
    beat = str(sh.get("beat") or "").lower()
    sid = sh.get("id")

    # Kiểm dấu hiệu takeaway từ question_arc.takeaway
    qa = (sb or {}).get("question_arc") if isinstance(sb, dict) else None
    tk = (qa or {}).get("takeaway") if isinstance(qa, dict) else None
    if isinstance(tk, dict) and sid and tk.get("shot") == sid:
        return "takeaway"

    # Nếu shot gắn claim có nguồn rõ ràng và có số/khẳng định nghiên cứu
    has_claims = bool(sh.get("claims"))

    matched = []
    for itype in INTENT_PRIORITY:
        pat = patterns.get(itype)
        if pat and re.search(pat, low, re.I):
            matched.append(itype)

    if "takeaway" in matched:
        return "takeaway"
    if re.search(r"^(wait|turns out|plot twist|except|but actually)\b|\b(not actually|myth)\b", low, re.I):
        return "question_twist"
    if has_claims and ("claim" in matched or ("number" not in matched and "comparison" not in matched)):
        return "claim"
    if matched:
        return matched[0]
    if beat in ("hook", "twist") or clean.rstrip().endswith("?"):
        return "question_twist"
    if beat == "outro":
        return "takeaway"
    return "action"


def _match_manifest_ids(keywords, sentence, manifest):
    """Khớp từ khoá của câu với các id char:/obj:/loc: trong manifest.json."""
    if not isinstance(manifest, dict):
        return []
    low = _strip_tags(sentence).lower()
    kw_set = set(keywords)
    hits = []
    groups = (
        ("char", manifest.get("characters") or []),
        ("obj", manifest.get("objects") or []),
        ("loc", manifest.get("locations") or []),
    )
    for prefix, items in groups:
        for it in items:
            if not isinstance(it, dict) or not it.get("id"):
                continue
            iid = str(it["id"])
            blob = " ".join(
                str(it.get(k) or "")
                for k in ("id", "name", "role", "species", "shape", "shape_desc", "preset", "caption")
            ).lower().replace("_", " ").replace("-", " ")
            toks = {t for t in WORD_RE.findall(blob) if len(t) >= 3}
            direct = iid.replace("_", " ").lower() in low
            overlap = bool(toks & kw_set) or any(
                len(k) >= 4 and len(t) >= 4 and k[:4] == t[:4]
                for k in kw_set for t in toks
            )
            if direct or overlap:
                ref = f"{prefix}:{iid}"
                if ref not in hits:
                    hits.append(ref)
    return hits


def _lookup_keyword_times(keywords, alignment):
    """Tìm mốc giây của từng từ khoá từ alignment (audio/vo_alignment.json hoặc danh sách word {word, start/t0})."""
    if not alignment or not keywords:
        return {}
    words = alignment.get("words") if isinstance(alignment, dict) else alignment
    if not isinstance(words, list):
        return {}
    out = {}
    for kw in keywords:
        for w in words:
            if not isinstance(w, dict):
                continue
            txt = re.sub(r"[^a-z0-9]", "", str(w.get("word") or w.get("w") or "").lower())
            if not txt:
                continue
            if txt == kw or (len(kw) >= 4 and txt.startswith(kw[:4])):
                t0 = w.get("start", w.get("t0", w.get("t")))
                if t0 is not None:
                    out[kw] = round(float(t0), 3)
                    break
    return out


def _match_metaphor(sentence):
    """Khớp cơ chế hình ảnh tốt nhất từ config/metaphors.json qua motionplan.match."""
    try:
        hits = motionplan.match(sentence, top_k=1)
    except Exception:  # noqa: BLE001
        hits = []
    if not hits:
        return None
    top = hits[0]
    if isinstance(top, tuple) and len(top) >= 2:
        sc, m = top[0], top[1]
    elif isinstance(top, dict):
        sc, m = top.get("score", 1), top
    else:
        return None
    if isinstance(m, dict) and m.get("id"):
        return {
            "id": m["id"],
            "score": round(float(sc), 2),
            "mechanism": m.get("mechanism") or "",
            "engine": ((m.get("recipe") or {}).get("engine") if isinstance(m.get("recipe"), dict) else None),
            "scene": ((m.get("recipe") or {}).get("scene") if isinstance(m.get("recipe"), dict) else None),
        }
    return None


def analyze_sentence(sentence, shot=None, sb=None, manifest=None, alignment=None, sentence_index=0):
    """Phân tích 1 câu lời đọc thành bản ghi visual_intent."""
    g = grammar()
    sh = shot if isinstance(shot, dict) else {}
    itype = classify_sentence(sentence, shot=sh, sb=sb)
    kws = extract_keywords(sentence)
    rule = (g.get("intent_types") or {}).get(itype) or {}
    return {
        "shot_id": sh.get("id") or f"S{sentence_index + 1:02d}",
        "sentence_index": int(sentence_index),
        "sentence": sentence.strip(),
        "intent_type": itype,
        "keywords": kws,
        "primary_keyword": kws[0] if kws else "",
        "keyword_times": _lookup_keyword_times(kws, alignment),
        "manifest_ids": _match_manifest_ids(kws, sentence, manifest),
        "metaphor": _match_metaphor(sentence),
        "grammar": {
            "engine_prefer": list(rule.get("engine_prefer") or []),
            "beats_or_tools": list(rule.get("beats_or_tools") or []),
            "framing": rule.get("framing") or "",
            "hint_vi": rule.get("hint_vi") or "",
        },
    }


def analyze_storyboard(sb, manifest=None, alignment=None, write_to_sb=True):
    """Tách mọi câu lời đọc trong storyboard bằng story_lint.sentences → danh sách visual_intents[]."""
    if not isinstance(sb, dict):
        return []
    man = manifest if isinstance(manifest, dict) else sb.get("manifest")
    intents = []
    idx = 0
    for sh in sb.get("shots") or []:
        if not isinstance(sh, dict):
            continue
        vo = _strip_tags(sh.get("vo") or "")
        sents = story_lint.sentences(vo) if vo else []
        if not sents:
            continue
        for sent in sents:
            intents.append(
                analyze_sentence(
                    sent,
                    shot=sh,
                    sb=sb,
                    manifest=man,
                    alignment=alignment,
                    sentence_index=idx,
                )
            )
            idx += 1
    if write_to_sb:
        sb["visual_intents"] = intents
    return intents


def format_intents_table(intents):
    """In bảng gọn cho log / sheet duyệt: shot | loại câu | từ khoá | metaphor | manifest."""
    lines = [
        "| Shot | Loại câu | Từ khoá chính | Metaphor | Manifest | Câu |",
        "|---|---|---|---|---|---|",
    ]
    for it in intents or []:
        m = (it.get("metaphor") or {}).get("id") or "—"
        mids = ", ".join(it.get("manifest_ids") or []) or "—"
        kws = ", ".join((it.get("keywords") or [])[:3]) or "—"
        sent = str(it.get("sentence") or "").replace("|", "/")[:64]
        lines.append(f"| {it.get('shot_id', '?')} | `{it.get('intent_type', '?')}` | {kws} | {m} | {mids} | {sent} |")
    return "\n".join(lines)
