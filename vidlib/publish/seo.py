"""SEO đa nền tảng chuẩn hiện đại (vòng 21) — chạy ở bước `prompts` (linter) và khi ghi publish.md / upload YouTube.

Nguyên tắc (đã kiểm trong tài liệu nền tảng; chi tiết + nguồn ở docs/ROUND21_REPORT.md):
- Shorts được tìm qua tiêu đề, mô tả, hashtag VÀ lời nói (YouTube tạo transcript) → từ khoá chính
  (`publish.primary_keyword`) phải nằm trong ~40 ký tự đầu của tiêu đề, câu đầu mô tả và lời đọc 1–2 shot đầu.
- 3 hashtag đầu của mô tả hiện ngay trên tiêu đề → 2–4 hashtag tập trung, không nhồi.
- Link trong mô tả/bình luận Shorts KHÔNG bấm được → ghi tên nguồn (Sources: NASA (2023); …), không phụ thuộc link.
- Tag YouTube Studio ≤ 500 ký tự, trọng số thấp — chỉ cho lỗi chính tả/biến thể từ khoá.
- KHÔNG gắn tên kênh/thương hiệu khác vào metadata (spam/metadata gây hiểu lầm) — `seo.brand_blocklist` (lỗi chặn).
- `status.containsSyntheticMedia` (YouTube Data API): video toàn hoạt hình code → false; có clip AI trông như thật →
  chủ kênh quyết (`publish.youtube_shorts.altered_content`), tool nhắc khi chưa quyết.
"""
import re

from ..common import channel

STOP = {"a", "an", "the", "of", "in", "on", "to", "for", "and", "or", "is", "are", "was", "be", "it", "its", "your", "you",
        "why", "how", "what", "when", "who", "does", "do", "did", "can", "this", "that", "with", "from", "by", "at", "as",
        "if", "into", "out", "up", "my", "we", "our", "they", "their", "than", "then", "so", "just", "really", "actually",
        "happens", "happen", "explained", "shorts"}
WORD = re.compile(r"[a-z0-9]+(?:'[a-z]+)?")


def _cfg():
    return channel().get("seo") or {}


def words(text):
    return [w for w in WORD.findall(str(text or "").lower()) if w not in STOP and len(w) > 1]


def _stem(w):
    """Gốc từ thô, cùng một quy tắc cho mọi phía so khớp. Bỏ thêm 'e' cuối (vòng 26) để muscle/muscles,
    shake/shaking, race/races về cùng một gốc."""
    for suf in ("ing", "ies", "es", "s", "ed"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            w = w[: -len(suf)]
            break
    return w[:-1] if len(w) > 3 and w.endswith("e") else w


def covers(keyword, text, need=0.7):
    """Văn bản chứa ≥ need phần từ nội dung của từ khoá (so gốc từ: brain/brains, sleep/sleeping)."""
    kw = {_stem(w) for w in words(keyword)}
    if not kw:
        return True
    have = {_stem(w) for w in words(text)}
    return len(kw & have) / len(kw) >= need


def _pub(sb):
    return (sb or {}).get("publish") or {}


def primary_keyword(sb):
    """publish.primary_keyword → tag YouTube đầu tiên → tiêu đề đầu (bỏ hư từ)."""
    pub = _pub(sb)
    kw = str(pub.get("primary_keyword") or "").strip()
    if kw:
        return kw, True
    yt = pub.get("youtube_shorts") or {}
    tags = [t for t in (yt.get("tags") or []) if str(t).strip()]
    if tags:
        return str(tags[0]).strip(), False
    titles = yt.get("titles") or pub.get("titles") or [sb.get("title") or sb.get("topic") or ""]
    return " ".join(words(titles[0])[:3]), False


# ------------------------------------------------------------------ brand safety
def _audience_texts(sb):
    """[(nơi, chữ)] — mọi chữ khán giả thấy/nghe."""
    pub, out = _pub(sb), []
    for k in ("title", "caption"):
        if sb.get(k):
            out.append((k, sb[k]))
    out += [("hashtags", h) for h in sb.get("hashtags") or []]
    for k in ("titles", "hashtags"):
        out += [(f"publish.{k}", t) for t in pub.get(k) or []]
    if pub.get("description"):
        out.append(("publish.description", pub["description"]))
    for plat, keys in (("youtube_shorts", ("titles", "description", "hashtags", "tags", "pinned_comment")),
                       ("tiktok", ("caption", "hashtags", "search_query", "comment_hook")),
                       ("instagram_reels", ("caption", "hashtags"))):
        blk = pub.get(plat) or {}
        for k in keys:
            v = blk.get(k)
            for t in (v if isinstance(v, list) else [v] if v else []):
                out.append((f"publish.{plat}.{k}", t))
    for lg, blk in (pub.get("localizations") or {}).items():
        for k in ("title", "description"):
            if isinstance(blk, dict) and blk.get(k):
                out.append((f"publish.localizations.{lg}.{k}", blk[k]))
    for v in (sb.get("thumbnail") or {}).get("variants") or []:
        if isinstance(v, dict) and v.get("text"):
            out.append((f"thumbnail {v.get('id', '')}", v["text"]))
    if (sb.get("outro") or {}).get("teaser"):
        out.append(("outro.teaser", sb["outro"]["teaser"]))
    for s in sb.get("shots") or []:
        if not isinstance(s, dict):
            continue
        sid = s.get("id", "?")
        if s.get("vo"):
            out.append((f"{sid} vo", s["vo"]))
        for fx in (s.get("text_fx") or []) + (s.get("onscreen") or []):
            if isinstance(fx, dict) and fx.get("text"):
                out.append((f"{sid} chữ", fx["text"]))
        p = (s.get("code") or {}).get("params") or {}
        for k in ("kicker", "title", "text", "label", "headline"):
            if isinstance(p.get(k), str):
                out.append((f"{sid} chữ cảnh", p[k]))
        for lab in p.get("labels") or []:
            if isinstance(lab, dict) and lab.get("text"):
                out.append((f"{sid} nhãn", lab["text"]))
    return out


def _prompt_texts(sb):
    out = []
    for v in (sb.get("thumbnail") or {}).get("variants") or []:
        if isinstance(v, dict) and v.get("scene"):
            out.append((f"thumbnail {v.get('id', '')} scene", v["scene"]))
    for s in sb.get("shots") or []:
        if not isinstance(s, dict):
            continue
        sf = s.get("start_frame") or {}
        if isinstance(sf, dict) and sf.get("desc"):
            out.append((f"{s.get('id')} start_frame", sf["desc"]))
        for a in s.get("action") or []:
            if isinstance(a, dict) and a.get("do"):
                out.append((f"{s.get('id')} action", a["do"]))
    return out


def _brand_re():
    names = [n for n in _cfg().get("brand_blocklist") or [] if n.strip()]
    if not names:
        return None
    return re.compile(r"(?<![a-z0-9])(" + "|".join(re.escape(n.lower()) for n in names) + r")(?![a-z0-9])", re.I)


def brand_hits(sb):
    """([(nơi, tên)] chữ khán giả thấy, [(nơi, tên)] prompt hình) chứa tên kênh/thương hiệu tham chiếu."""
    rx = _brand_re()
    if rx is None:
        return [], []

    def scan(items):
        return [(w, m.group(1)) for w, t in items for m in [rx.search(str(t))] if m]
    return scan(_audience_texts(sb)), scan(_prompt_texts(sb))


# ------------------------------------------------------------------ YouTube metadata
def category_id(sb):
    """Category YouTube: publish.youtube_shorts.category (tên hoặc số) → suy theo chủ đề (27 Education / 28 Sci&Tech)."""
    cats = _cfg().get("category") or {"education": 27, "science_tech": 28}
    want = (_pub(sb).get("youtube_shorts") or {}).get("category")
    if isinstance(want, int) or (isinstance(want, str) and want.isdigit()):
        return str(int(want))
    if isinstance(want, str) and want in cats:
        return str(cats[want])
    yt = _pub(sb).get("youtube_shorts") or {}
    tags = [str(t) for t in (_pub(sb).get("hashtags") or []) + (yt.get("hashtags") or []) + (yt.get("tags") or [])]
    tags.append(str(_pub(sb).get("primary_keyword") or ""))
    text = " ".join([str(sb.get("topic") or ""), str(sb.get("title") or "")] + tags)
    edu = set(_cfg().get("education_tags") or [])
    return str(cats.get("education", 27) if set(words(text)) & edu else cats.get("science_tech", 28))


def altered_content(sb):
    """True/False cho `status.containsSyntheticMedia`; None = chưa quyết (có clip Flow mà chủ kênh chưa ghi)."""
    want = (_pub(sb).get("youtube_shorts") or {}).get("altered_content")
    if isinstance(want, bool):
        return want
    from ..common import channel  # noqa: PLC0415
    dflt = (channel().get("publish_defaults") or {}).get("altered_content")
    if isinstance(dflt, bool):                         # chủ kênh chốt cho mọi video (02/12/2026: "có")
        return dflt
    shots = [s for s in sb.get("shots") or [] if isinstance(s, dict)]
    if shots and all(s.get("code") or s.get("mode") == "code" for s in shots):
        return False                                   # toàn hoạt hình dựng bằng code: không phải cảnh thật
    return None


def tiktok_aigc(sb):
    """Nhãn AI của TikTok: quyết riêng với YouTube (D-054); video khai Yes trên YouTube thì TikTok cũng bật."""
    from ..common import channel  # noqa: PLC0415
    return altered_content(sb) is True or (channel().get("publish_defaults") or {}).get("tiktok_aigc") is True


TITLE_TAG = re.compile(r"[A-Za-z][A-Za-z0-9]{1,29}")       # hashtag được vào tiêu đề: chữ ASCII + số, bắt đầu bằng chữ
TITLE_MAX = 100                                             # giới hạn tiêu đề của YouTube Data API


def title_always(slug):
    """Hashtag luôn ở cuối tiêu đề của một phim; lô phim lịch cũ giữ #Shorts (D-059 chỉ áp dụng cho phim sau đó)."""
    cfg = _cfg().get("title_hashtags") or {}
    old = cfg.get("before_d059") or {}
    return (old.get("always") if slug in (old.get("slugs") or []) else cfg.get("always")) or []


def title_hashtags(title, pool, override=None, always=None):
    """Vòng 26 — tiêu đề YouTube = tiêu đề gốc + 1–2 hashtag ở cuối. Trả (tiêu đề cuối, [hashtag đã chọn]).

    `pool` = hashtag của video theo thứ tự người viết; `override` = `publish.youtube_shorts.title_hashtags` (danh sách thay
    pool; `[]`/`False` = tắt). Giữ thứ tự người viết (cụ thể trước), hashtag chung chung (`seo.title_hashtags.generic`:
    #Science, #Tech, #Fitness…) xuống cuối — vòng 26, khán giả khó tính: tag theo đúng chủ đề (#Hail, #Cats) khớp cái người
    ta gõ, tag chung không mang tới trang hashtag nào. Lọc theo danh sách cho phép (`TITLE_TAG`), bỏ #shorts và tên trong
    `brand_blocklist` (vòng 27: #Shorts chỉ vào qua `seo.title_hashtags.always`, luôn ở cuối). Hết chỗ
    (`seo.title_hashtags.max_total_chars`) thì bớt hashtag — không bao giờ cắt tiêu đề gốc. Tiêu đề đã có '#' giữ nguyên.
    O(len(pool) · len(brand_blocklist))."""
    from ..qareport import YT_ONLY_TAGS  # noqa: PLC0415 — một danh sách #shorts duy nhất
    title = str(title or "").strip()
    cfg = _cfg().get("title_hashtags") or {}
    src = pool if override is None else (override or [])
    always = [str(a).strip().lstrip("#") for a in (cfg.get("always") if always is None else always) or []
              if TITLE_TAG.fullmatch(str(a).strip().lstrip("#"))]
    if not title or "#" in title or not cfg.get("enabled", True) or not (src or always):
        return title, []
    block = {re.sub(r"[^a-z0-9]", "", str(b).lower()) for b in _cfg().get("brand_blocklist") or []} - {""}
    display = {str(k).lower(): str(v) for k, v in (cfg.get("display") or {}).items()}
    generic = {str(g).lower() for g in cfg.get("generic") or []}
    seen, cand = set(), []
    for raw in src:
        tag = str(raw or "").strip().lstrip("#")
        low = tag.lower()
        if not TITLE_TAG.fullmatch(tag) or low in seen or low in YT_ONLY_TAGS or any(b in low for b in block):
            continue
        seen.add(low)
        shown = display.get(low) or (tag[:1].upper() + tag[1:] if tag.islower() else tag)
        cand.append((low in generic, shown))
    cand.sort(key=lambda c: c[0])                           # sort ổn định: tag cụ thể (theo thứ tự người viết) trước
    tags = [t for _, t in cand][:max(0, int(cfg.get("count", 2)))]
    limit = min(int(cfg.get("max_total_chars", 80)), TITLE_MAX)
    # vòng 27: `always` (mặc định #Shorts) luôn đứng CUỐI, không tính vào `count`; thiếu chỗ thì bớt tag chủ đề trước
    tail = [a for a in always if a.lower() not in {x.lower() for x in tags}]
    while tags and len(title) + sum(len(t) + 2 for t in tags + tail) > limit:
        tags.pop()
    while tail and len(title) + sum(len(t) + 2 for t in tags + tail) > TITLE_MAX:
        tail.pop()
    tags = tags + tail
    return (f"{title} {' '.join('#' + t for t in tags)}" if tags else title), tags


def localizations(sb):
    """{lang: {title, description}} hợp lệ từ publish.localizations (tiêu đề ≤ 100 ký tự)."""
    out = {}
    for lg, blk in (_pub(sb).get("localizations") or {}).items():
        if isinstance(blk, dict) and blk.get("title") and re.fullmatch(r"[a-z]{2}(-[A-Z]{2})?", str(lg)):
            out[lg] = {"title": str(blk["title"])[:100], "description": str(blk.get("description") or "")[:5000]}
    return out


# ------------------------------------------------------------------ lint + điểm
def checks(sb):
    """[(nhãn, đạt?, gợi ý)] — bảng SEO cho publish.md / QA."""
    pub = _pub(sb)
    yt = pub.get("youtube_shorts") or {}
    titles = [str(t) for t in (yt.get("titles") or pub.get("titles") or []) if str(t).strip()]
    title = titles[0] if titles else str(sb.get("title") or "")
    desc = str(yt.get("description") or pub.get("description") or "")
    first_sent = re.split(r"(?<=[.!?])\s", desc.strip(), maxsplit=1)[0] if desc.strip() else ""
    kw, explicit = primary_keyword(sb)
    lim = int(_cfg().get("title_keyword_chars", 40))
    early_vo = " ".join(str(s.get("vo") or "") for s in (sb.get("shots") or [])[:2] if isinstance(s, dict))
    tags = [str(t) for t in yt.get("tags") or []]
    tag_chars = sum(len(t) + (2 if " " in t else 0) for t in tags) + max(0, len(tags) - 1)
    hashtags = yt.get("hashtags") or pub.get("hashtags") or []
    caps = [w for w in re.findall(r"\b[A-Z]{3,}\b", title) if w not in {"DNA", "NASA", "USA", "CPU", "GPU", "API", "WHO"}]
    aud, _ = brand_hits(sb)
    has_claims = bool(sb.get("claims"))
    rows = [
        ("có từ khoá chính (publish.primary_keyword)", explicit,
         f"đang suy ra: \"{kw}\" — ghi rõ cụm người ta thật sự gõ tìm"),
        (f"từ khoá trong {lim} ký tự đầu tiêu đề", covers(kw, title[:lim]), f"đưa \"{kw}\" lên đầu tiêu đề: {title!r}"),
        ("từ khoá trong câu đầu mô tả", covers(kw, first_sent), "câu đầu mô tả nên chứa đúng từ khoá"),
        ("từ khoá được NÓI ở 1–2 shot đầu", covers(kw, early_vo, 0.5),
         "YouTube đọc transcript — nói từ khoá trong ~3 giây đầu"),
        ("tiêu đề 30–60 ký tự", 30 <= len(title) <= 60, f"hiện {len(title)} ký tự"),
        ("tiêu đề không IN HOA/!!! kiểu giật tít", len(caps) <= 1 and "!!" not in title, f"bớt: {caps}"),
        ("2–4 hashtag tập trung", 2 <= len(hashtags) <= 4, f"hiện {len(hashtags)}"),
        ("tag ≤ 500 ký tự", tag_chars <= int(_cfg().get("tags_max_chars", 500)), f"hiện {tag_chars}"),
        ("không tên kênh/thương hiệu khác", not aud, "; ".join(f"{w}: {n}" for w, n in aud[:4])),
        ("mô tả có nguồn", (not has_claims) or "source" in desc.lower(),
         "tool tự thêm dòng 'Sources: …' khi upload — vẫn nên viết vào mô tả"),
    ]
    tt_q = str((pub.get("tiktok") or {}).get("search_query") or "").strip()
    if tt_q:
        shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
        first_vo = str(shots[0].get("vo") or "") if shots else ""
        onscreen_3s = []
        acc_t = 0.0
        for s in shots:
            if acc_t > 3.0:
                break
            tfx = s.get("text_fx") or []
            if isinstance(tfx, dict):
                tfx = [tfx]
            for ev in tfx:
                if isinstance(ev, dict) and ev.get("text"):
                    onscreen_3s.append(str(ev["text"]))
            acc_t += float(s.get("target_sec") or 2.5)
        ok_tt = covers(tt_q, first_vo, 0.5) and covers(tt_q, " ".join(onscreen_3s), 0.5)
        rows.append((
            "TikTok search_query trong câu đầu & chữ 3s đầu",
            ok_tt,
            f"đưa từ khoá \"{tt_q}\" vào VO câu đầu và chữ trên hình 3 giây đầu",
        ))
    return rows


def score(sb):
    rows = checks(sb)
    return round(100 * sum(1 for _, ok, _ in rows if ok) / max(1, len(rows))), rows


ANGLES = ("search", "curiosity", "contrast", "number", "stakes", "story")


def title_issues(sb):
    """Vòng 24 — 3 tiêu đề phải là 3 GÓC khác nhau (chủ kênh chọn 1): cặp trùng ≥ 60% từ nội dung → gần như một tiêu đề;
    `title_angles` thiếu/sai nhãn; tiêu đề 1 phải là góc `search` (từ khoá người ta gõ)."""
    yt = (_pub(sb).get("youtube_shorts") or {})
    titles = [str(t) for t in yt.get("titles") or [] if str(t).strip()]
    out = []
    sets = [{_stem(w) for w in words(t)} for t in titles]
    for i in range(len(sets)):
        for j in range(i + 1, len(sets)):
            a, b = sets[i], sets[j]
            if a and b and len(a & b) / len(a | b) >= 0.6:
                out.append(f"tiêu đề {i + 1} và {j + 1} gần như trùng nhau — viết lại thành một góc khác "
                           f"({', '.join(ANGLES)}).")
    ang = yt.get("title_angles")
    if titles and ang is not None:
        bad = [a for a in ang if a not in ANGLES]
        if bad or len(ang) != len(titles):
            out.append(f"title_angles phải có {len(titles)} nhãn trong {', '.join(ANGLES)} (đang {ang}).")
        elif ang[0] != "search":
            out.append("tiêu đề 1 nên là góc search (cụm người ta gõ, từ khoá trong 40 ký tự đầu).")
    return out


def lint(sb):
    """Issue {level, where, msg} cho linter.lint: tên kênh khác trong chữ khán giả thấy = LỖI (chặn); còn lại cảnh báo."""
    out = []
    aud, prm = brand_hits(sb)
    for where, name in aud:
        out.append({"level": "error", "where": f"seo {where}",
                    "msg": f"có tên kênh/thương hiệu khác \"{name}\" trong chữ khán giả thấy — xoá (rủi ro chính sách spam/"
                           "metadata gây hiểu lầm; mô tả phong cách bằng từ thể loại: 'flat vector science animation')."})
    for where, name in prm:
        out.append({"level": "warn", "where": f"seo {where}",
                    "msg": f"prompt hình nhắc \"{name}\" — tả thể loại thay vì bắt chước một kênh cụ thể."})
    if not _pub(sb):
        return out
    for msg in title_issues(sb):
        out.append({"level": "warn", "where": "seo tiêu đề", "msg": msg})
    for label, ok, hint in checks(sb):
        if not ok and label != "không tên kênh/thương hiệu khác":
            out.append({"level": "info" if label.startswith("có từ khoá chính") else "warn", "where": "seo",
                        "msg": f"{label}: {hint}"})
    return out


HYPE_WORDS = ("shocking", "you won't believe", "100%", "mind blown", "doctors hate")


def check_title(title, sb=None, allow_shorts_tag=True):
    """Spec 3.2 — kiểm tiêu đề đơn lẻ trước khi upload / retitle. Trả về list[str] lỗi."""
    raw = str(title or "").strip()
    errs = []
    if not raw:
        return ["tiêu đề trống."]
    # Bỏ #Shorts cuối nếu đang trong thí nghiệm 27/12 (Mục 7 / D-029)
    clean = re.sub(r"\s*#shorts\b", "", raw, flags=re.I).strip() if allow_shorts_tag else raw
    if len(clean) < 30 or len(clean) > 60:
        errs.append(f"độ dài {len(clean)} ký tự (nên 30–60 ký tự).")
    tags_found = re.findall(r"#[A-Za-z0-9_]+", clean)
    if tags_found:
        errs.append(f"không dùng hashtag trong tiêu đề ({', '.join(tags_found)}).")
    allow_caps = {"AI", "US", "UK", "UV", "3D", "2D", "DNA", "GPS", "LED"}
    allcaps = [w for w in re.findall(r"\b[A-Z]{2,}\b", clean) if w not in allow_caps]
    if len(allcaps) > 1:
        errs.append(f"quá 1 từ viết hoa toàn bộ ({', '.join(allcaps)}).")
    if clean.count("!") >= 2:
        errs.append("có từ 2 dấu chấm than trở lên.")
    low = clean.lower()
    for hw in HYPE_WORDS:
        if hw in low:
            errs.append(f"chứa từ hứa hẹn quá mức ('{hw}').")
    if sb:
        kw, _ = primary_keyword(sb)
        if kw and not covers(kw, clean, need=0.5):
            errs.append(f"chưa chứa từ khoá chính '{kw}'.")
    return errs
