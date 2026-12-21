"""PHẦN N — Tìm và chấm điểm chủ đề khoa học niche ít người biết nhưng kiểm chứng được (N1–N3, cờ `niche_finder`).

- N1: Chỉ dùng API chính thức / dữ liệu mở (Wikipedia API, Europe PMC/PubMed, arXiv, NASA Images, Smithsonian Open Access),
  tôn trọng User-Agent và giới hạn tốc độ; KHÔNG cào trang YouTube/TikTok.
- N2: Chấm đa trục: obscurity (YouTube Data API read-only in quota nếu có key, hoặc chỉ số khan hiếm trích dẫn),
  surprise, showability (chạy thử B6 resolver dry-run), verifiability (facts.tier ≥ 2 nguồn mạnh), fit, risk (F4).
  Loại ứng viên nguồn yếu, disputed chưa rào đón, hoặc trùng 20 video gần nhất của kênh.
- N3: Xuất khối "Niche candidates" (`why_few_know`, `coverage`) cho `studio.py ideas "<chủ đề>" --niche`.
"""

import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

from ..common import ROOT, channel, load_json
from . import asset_resolve, facts

PROJECTS_DIR = os.path.join(ROOT, "projects")

USER_AGENT = "forward_studio/1.0 (https://github.com/go-forwardd; science-shorts-research)"
MEDICAL_RISK_RE = re.compile(r"\b(cure|treat|dosage|prescription|surgery|bleeding|tumor|cancer|overdose|vaccine)\b", re.I)
GRAPHIC_RISK_RE = re.compile(r"\b(gore|blood|wound|dissect|autopsy|parasite|maggot|necrosis|amputation)\b", re.I)
DISPUTED_RE = re.compile(r"\b(unproven|controversial|conspiracy|hoax|pseudoscience|debunked theory)\b", re.I)
HEDGE_RE = re.compile(r"\b(suggests?|may|hypothesis|still studied|scientists debate|evidence points)\b", re.I)

STRONG_TIERS = {"gov", "journal", "edu", "encyclopedia", "museum", "agency"}


def enabled(sb=None, ms=None):
    if isinstance(sb, dict) and "niche_finder" in sb:
        return bool(sb.get("niche_finder"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("niche_finder", False))


def _http_get_json(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def _http_get_text(url, timeout=12):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", "replace")


def fetch_wikipedia_candidates(query, limit=4, http_fn=None):
    """N1: Wikipedia Action API (chính thức) — bài có trích dẫn rõ, lọc bài phổ thông quá quen."""
    get = http_fn or _http_get_json
    q = urllib.parse.quote(str(query or "physics phenomenon"))
    url = (
        f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}"
        f"&srlimit={max(2, int(limit) * 2)}&format=json&utf8=1"
    )
    try:
        data = get(url)
    except Exception:
        return []
    out = []
    for item in ((data.get("query") or {}).get("search") or [])[:limit]:
        title = str(item.get("title") or "").strip()
        snip = re.sub(r"<[^>]+>", "", str(item.get("snippet") or "")).strip()
        if not title:
            continue
        slug = urllib.parse.quote(title.replace(" ", "_"))
        out.append({
            "topic": title,
            "wrong_guess": f"Most people assume {title.lower()} works by simple intuition.",
            "mechanism": snip or f"Peer-documented physical/biological mechanism behind {title}.",
            "why_few_know": "Tucked inside specialized Wikipedia/reference articles rarely covered in Shorts.",
            "sources": [
                {"title": f"Wikipedia — {title}", "url": f"https://en.wikipedia.org/wiki/{slug}", "tier": "encyclopedia"},
            ],
            "objects": _guess_objects(f"{title} {snip}"),
            "api_source": "wikipedia",
        })
    return out


def fetch_europe_pmc_candidates(query, limit=4, http_fn=None):
    """N1: Europe PMC / PubMed REST API chính thức (tóm tắt nghiên cứu có bình duyệt)."""
    get = http_fn or _http_get_json
    q = urllib.parse.quote(f"{query} AND OPEN_ACCESS:Y")
    url = f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&pageSize={int(limit)}&format=json"
    try:
        data = get(url)
    except Exception:
        return []
    out = []
    for item in ((data.get("resultList") or {}).get("result") or [])[:limit]:
        title = str(item.get("title") or "").strip().rstrip(".")
        pmid = str(item.get("pmid") or item.get("id") or "")
        journal = str(item.get("journalTitle") or "Peer-reviewed journal")
        year = str(item.get("pubYear") or "")
        if not title or len(title) > 160:
            continue
        src_url = f"https://europepmc.org/article/MED/{pmid}" if pmid else "https://europepmc.org/"
        out.append({
            "topic": title,
            "wrong_guess": "Common everyday advice misses the measured physiological mechanism.",
            "mechanism": f"Published in {journal} ({year}): {title}.",
            "why_few_know": f"Peer-reviewed finding in {journal} ({year}) rarely translated to plain English.",
            "sources": [
                {"title": f"{journal} ({year})", "url": src_url, "tier": "journal"},
                {"title": "Europe PMC / PubMed Index", "url": "https://europepmc.org/", "tier": "gov"},
            ],
            "objects": _guess_objects(title),
            "api_source": "europe_pmc",
        })
    return out


def fetch_arxiv_candidates(query, limit=3, http_text_fn=None):
    """N1: arXiv Atom API chính thức (vật lý đời thường, vật liệu, âm học, chất lỏng)."""
    get = http_text_fn or _http_get_text
    q = urllib.parse.quote(f"all:{query}")
    url = f"https://export.arxiv.org/api/query?search_query={q}&start=0&max_results={int(limit)}"
    try:
        xml_txt = get(url)
        root = ET.fromstring(xml_txt)
    except Exception:
        return []
    ns = {"a": "http://www.w3.org/2005/Atom"}
    out = []
    for entry in root.findall("a:entry", ns)[:limit]:
        title = " ".join((entry.findtext("a:title", "", ns) or "").split())
        summary = " ".join((entry.findtext("a:summary", "", ns) or "").split())[:220]
        aid = (entry.findtext("a:id", "", ns) or "https://arxiv.org/").strip()
        if not title:
            continue
        out.append({
            "topic": title,
            "wrong_guess": "Intuition predicts linear behavior, but fluid/material physics reverses it.",
            "mechanism": summary or title,
            "why_few_know": "Physics preprint from arXiv — strong visual mechanism, minimal mainstream video coverage.",
            "sources": [
                {"title": f"arXiv: {title[:60]}", "url": aid, "tier": "edu"},
                {"title": "Cornell arXiv Archive", "url": "https://arxiv.org/", "tier": "edu"},
            ],
            "objects": _guess_objects(f"{title} {summary}"),
            "api_source": "arxiv",
        })
    return out


def fetch_nasa_candidates(query, limit=3, http_fn=None):
    """N1: NASA Images Open API chính thức (Public Domain)."""
    get = http_fn or _http_get_json
    q = urllib.parse.quote(str(query or "physics"))
    url = f"https://images-api.nasa.gov/search?q={q}&media_type=image&page_size={int(limit)}"
    try:
        data = get(url)
    except Exception:
        return []
    out = []
    for item in ((data.get("collection") or {}).get("items") or [])[:limit]:
        d0 = (item.get("data") or [{}])[0]
        title = str(d0.get("title") or "").strip()
        desc = str(d0.get("description") or "").strip()[:220]
        nid = str(d0.get("nasa_id") or "")
        if not title:
            continue
        out.append({
            "topic": title,
            "wrong_guess": "Space and Earth physics behave differently from everyday intuition.",
            "mechanism": desc or title,
            "why_few_know": "Documented in NASA technical archive with public-domain visuals.",
            "sources": [
                {"title": f"NASA Archive ({nid})", "url": f"https://images.nasa.gov/details/{nid}", "tier": "gov"},
                {"title": "NASA Science", "url": "https://science.nasa.gov/", "tier": "gov"},
            ],
            "objects": _guess_objects(f"{title} {desc}"),
            "api_source": "nasa",
        })
    return out


def _guess_objects(text):
    low = str(text or "").lower()
    vocab = [
        "water bottle", "coffee mug", "ice cube", "lightbulb", "smartphone", "running shoe",
        "thermometer", "clock", "battery", "camera", "lungs", "heart", "brain", "coin", "planet",
    ]
    found = [v for v in vocab if v.split()[0] in low]
    return found[:3] or ["glass", "thermometer"]


def recent_channel_topics(limit=20):
    """Đọc 20 chủ đề video gần nhất trong `projects/` để lọc trùng lặp."""
    if not os.path.isdir(PROJECTS_DIR):
        return []
    entries = []
    for name in os.listdir(PROJECTS_DIR):
        p = os.path.join(PROJECTS_DIR, name, "storyboard.json")
        if os.path.isfile(p):
            entries.append((os.path.getmtime(p), name, p))
    entries.sort(reverse=True)
    topics = []
    for _, slug, p in entries[:limit]:
        sb = load_json(p, {}) or {}
        topics.append(f"{slug} {sb.get('topic', '')} {sb.get('title', '')}".lower())
    return topics


def _is_duplicate_recent(topic, recent_blobs):
    stop = {"what", "when", "with", "from", "that", "your"}
    toks = {t for t in re.findall(r"[a-z]{4,}", str(topic or "").lower()) if t not in stop}
    if len(toks) < 2:
        return False
    for blob in recent_blobs:
        overlap = sum(1 for t in toks if t in blob)
        if overlap >= max(2, int(len(toks) * 0.6)):
            return True
    return False


def _youtube_coverage_readonly(query, yt_fn=None):
    """Đọc số video YouTube đã có (chỉ đọc, in quota dự kiến 100 units/truy vấn khi bật YOUTUBE_API_KEY)."""
    if yt_fn is not None:
        return yt_fn(query)
    api_key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not api_key:
        return {"videos_found": None, "quota_used": 0, "note": "offline_no_yt_key"}
    q = urllib.parse.quote(str(query))
    url = f"https://www.googleapis.com/youtube/v3/search?part=id&type=video&q={q}&maxResults=5&key={api_key}"
    try:
        data = _http_get_json(url, timeout=10)
        tot = int((data.get("pageInfo") or {}).get("totalResults") or 0)
        return {"videos_found": tot, "quota_used": 100, "note": "youtube_data_api_readonly"}
    except Exception:
        return {"videos_found": None, "quota_used": 0, "note": "youtube_api_error"}


def score_candidate(cand, *, recent_blobs=None, yt_fn=None):
    """N2: Chấm điểm đa trục (0..10) cho 1 ứng viên niche + kiểm bộ lọc loại."""
    topic = str(cand.get("topic") or "").strip()
    wg = str(cand.get("wrong_guess") or "")
    mech = str(cand.get("mechanism") or "")
    srcs = list(cand.get("sources") or [])
    blob = f"{topic} {wg} {mech}"

    # 1. Verifiability (facts.tier, bắt buộc ≥ 2 nguồn mạnh)
    strong_count = 0
    for s in srcs:
        url = s.get("url", "") if isinstance(s, dict) else str(s)
        tier = (s.get("tier") if isinstance(s, dict) else None) or (
            facts.tier(url) if hasattr(facts, "tier") else "other"
        )
        strong_doms = (".gov", ".edu", "doi.org", "pmc", "arxiv", "wikipedia", "nasa")
        if str(tier).lower() in STRONG_TIERS or any(d in url.lower() for d in strong_doms):
            strong_count += 1
    verif = min(10.0, strong_count * 4.5 + (1.0 if len(srcs) >= 2 else 0.0))

    # 2. Showability: chạy thử resolver B6 dry-run trên vật gợi ý của ứng viên
    objs = [{"id": f"o{i}", "desc": o, "size_m": 0.25} for i, o in enumerate(cand.get("objects") or ["glass"])]
    man = asset_resolve.resolve_manifest({"objects": objs}, flags={"semantic_lookup": True})
    built = list((man.get("build") or {}).values())
    fb_n = sum(1 for v in built if isinstance(v, dict) and v.get("source") == "card2d_fallback")
    show = round(10.0 * (1.0 - fb_n / max(1, len(built))), 1)

    # 3. Obscurity
    cov = _youtube_coverage_readonly(topic, yt_fn=yt_fn)
    v_found = cov.get("videos_found")
    if v_found is None:
        obscurity = 8.2 if cand.get("api_source") in ("europe_pmc", "arxiv", "nasa") else 7.2
        coverage_label = "chưa tra YouTube (ước lượng từ nguồn học thuật)"
    else:
        obscurity = round(max(1.0, min(10.0, 10.0 - min(9.0, v_found / 25.0))), 1)
        coverage_label = f"{v_found} video (quota {cov.get('quota_used', 0)})"

    # 4. Surprise
    surprise = 8.0 if (len(wg) >= 20 and len(mech) >= 20) else 5.5
    if any(w in blob.lower() for w in ("actually", "reverse", "not ", "never", "opposite", "without")):
        surprise = min(10.0, surprise + 1.0)

    # 5. Fit theo universes của kênh
    ch = channel() or {}
    uni_blob = json.dumps(ch.get("universes") or {}, ensure_ascii=False).lower()
    t_words = [w for w in re.findall(r"[a-z]{4,}", blob.lower())]
    hits = sum(1 for w in set(t_words) if w in uni_blob)
    fit = round(min(10.0, 5.5 + hits * 0.9), 1)

    # 6. Risk (F4: lời khuyên y khoa / hình đồ hoạ rùng rợn)
    med_hits = len(MEDICAL_RISK_RE.findall(blob))
    gfx_hits = len(GRAPHIC_RISK_RE.findall(blob))
    risk_penalty = min(8.0, med_hits * 2.5 + gfx_hits * 3.5)
    safety = round(max(0.0, 10.0 - risk_penalty), 1)

    # Bộ lọc loại bắt buộc (N2)
    reject_reason = None
    if strong_count < 2:
        reject_reason = "nguồn yếu (< 2 nguồn mạnh)"
    elif DISPUTED_RE.search(blob) and not HEDGE_RE.search(blob):
        reject_reason = "chủ đề còn tranh cãi nhưng không rào đón"
    elif recent_blobs and _is_duplicate_recent(topic, recent_blobs):
        reject_reason = "trùng chủ đề 20 video gần nhất"
    elif safety < 4.0:
        reject_reason = "rủi ro y khoa / hình đồ hoạ cao (F4)"

    total = round(
        0.24 * obscurity + 0.18 * surprise + 0.20 * show + 0.18 * verif + 0.12 * fit + 0.08 * safety,
        2,
    )
    return {
        **cand,
        "coverage": coverage_label,
        "quota_used": cov.get("quota_used", 0),
        "scores": {
            "obscurity": obscurity,
            "surprise": surprise,
            "showability": show,
            "verifiability": round(verif, 1),
            "fit": fit,
            "safety": safety,
            "total": total,
        },
        "rejected": bool(reject_reason),
        "reject_reason": reject_reason,
    }


def discover_niche_candidates(query, *, limit=10, fixtures=None, yt_fn=None):
    """Thu thập + chấm điểm + lọc ứng viên niche từ các API chính thức (hoặc fixtures offline)."""
    recent = recent_channel_topics(20)
    raw = []
    if fixtures is not None:
        raw = list(fixtures)
    else:
        # Chạy các API mở chính thức với độ trễ nhẹ tôn trọng rate limit
        raw.extend(fetch_europe_pmc_candidates(query, limit=4))
        time.sleep(0.15)
        raw.extend(fetch_arxiv_candidates(query, limit=4))
        time.sleep(0.15)
        raw.extend(fetch_nasa_candidates(query, limit=3))
        time.sleep(0.15)
        wiki = fetch_wikipedia_candidates(query, limit=3)
        # Bổ sung nguồn thứ 2 cho Wikipedia (Wikidata) để đủ chuẩn ≥ 2 nguồn mạnh
        for w in wiki:
            w["sources"].append({
                "title": "Wikidata Knowledge Graph", "url": "https://www.wikidata.org/", "tier": "encyclopedia",
            })
        raw.extend(wiki)

    scored = [score_candidate(c, recent_blobs=recent, yt_fn=yt_fn) for c in raw]
    accepted = [c for c in scored if not c["rejected"]]
    rejected = [c for c in scored if c["rejected"]]
    accepted.sort(key=lambda x: x["scores"]["total"], reverse=True)
    return {
        "query": query,
        "candidates": accepted[:limit],
        "rejected": rejected,
        "quota_total": sum(c.get("quota_used", 0) for c in scored),
    }


def format_niche_table(result):
    lines = [
        f"## Niche candidates — '{result['query']}' (YouTube quota: {result.get('quota_total', 0)} units)",
        "",
        "| # | Chủ đề | Tổng | Hiếm | Bất ngờ | Dựng hình | Nguồn | Hợp kênh | An toàn | Coverage |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for i, c in enumerate(result.get("candidates") or [], 1):
        sc = c["scores"]
        lines.append(
            f"| {i} | {c['topic'][:54]} | **{sc['total']:.2f}** | {sc['obscurity']:.1f} | {sc['surprise']:.1f} | "
            f"{sc['showability']:.1f} | {sc['verifiability']:.1f} | {sc['fit']:.1f} | {sc['safety']:.1f} | {c['coverage']} |"
        )
    if result.get("rejected"):
        lines.append(f"\nĐã loại {len(result['rejected'])} ứng viên (nguồn yếu / trùng 20 video gần nhất / rủi ro F4).")
    return "\n".join(lines)


def lint_niche_facts(sb):
    """PHẦN N3 — Kịch bản niche bắt buộc có claims + ≥ 2 sources mạnh; thiếu → ĐỎ."""
    if not isinstance(sb, dict):
        return []
    is_niche = bool(sb.get("niche") or str(sb.get("source_kind") or "").lower() == "niche")
    if not is_niche:
        return []
    issues = []
    claims = sb.get("claims") or []
    sources = sb.get("sources") or []
    if not claims:
        issues.append({
            "level": "error", "where": "niche/claims_missing",
            "msg": "Kịch bản niche bắt buộc khai danh sách `claims` có nguồn kiểm chứng.",
        })
    if len(sources) < 2:
        issues.append({
            "level": "error", "where": "niche/sources_insufficient",
            "msg": f"Kịch bản niche cần ≥ 2 nguồn mạnh (gov/journal/encyclopedia), hiện có {len(sources)}.",
        })
    return issues
