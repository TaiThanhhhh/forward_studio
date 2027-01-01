"""Báo cáo kênh từ YouTube Analytics API v2 + Data API → reports/analytics-YYYY-MM-DD.md (+ .json).

    python studio.py analytics [--days 28]     kéo số liệu, nối với dự án (series, vai trò, giọng, style, shot), viết báo cáo
    python studio.py analytics --auth          xin thêm quyền CHỈ ĐỌC số liệu (một lần)

Lấy được (đã kiểm tài liệu Google 11/2026): views, engagedViews, phút xem, thời lượng/tỉ lệ xem trung bình, sub
được/mất, like/share/comment theo từng video; đường giữ chân (100 điểm/video: audienceWatchRatio,
relativeRetentionPerformance); nguồn lượt xem (SHORTS = lướt feed, YT_SEARCH = tìm kiếm + từ khoá người ta gõ, …);
quốc gia, tuổi/giới. KHÔNG có qua API: "viewed vs swiped away", lượt hiển thị/CTR của Shorts (chỉ trong YouTube Studio).
Số liệu trễ 48–72 giờ. Cần bật "YouTube Analytics API" trong Google Cloud Console của dự án OAuth.

Báo cáo lưu ngoài git (`reports/`, gitignored). `latest()` + `brief_block()` đưa bài học vào brief ý tưởng.
"""
import glob
import os
import re
import statistics
from datetime import date, datetime, timedelta

from ..common import PROJECTS, ROOT, StudioError, load_json, save_json, save_text

SCOPES_READ = ["https://www.googleapis.com/auth/yt-analytics.readonly",
               "https://www.googleapis.com/auth/youtube.readonly"]
REPORTS = os.path.join(ROOT, "reports")
PER_VIDEO = ("views,engagedViews,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,likes,comments,"
             "shares,subscribersGained,subscribersLost")


# ------------------------------------------------------------------ kết nối
def services(log=print):
    from .. import ytupload  # noqa: PLC0415
    build = ytupload._load_youtube_libs()[0]
    creds = ytupload.credentials(SCOPES_READ, log=log)
    return build("youtube", "v3", credentials=creds), build("youtubeAnalytics", "v2", credentials=creds)


def _explain(ex):
    s = str(ex)
    if "accessNotConfigured" in s or "has not been used in project" in s or "SERVICE_DISABLED" in s:
        return ("Dự án Google Cloud chưa bật YouTube Analytics API — mở "
                "https://console.cloud.google.com/apis/library/youtubeanalytics.googleapis.com → Enable, rồi chạy lại.")
    if "insufficient" in s.lower() and "scope" in s.lower():
        return "Token thiếu quyền đọc số liệu — chạy: python studio.py analytics --auth"
    return s[:300]


def query(ya, **kw):
    """reports.query → [dict] theo columnHeaders (ids=channel==MINE)."""
    r = ya.reports().query(ids="channel==MINE", **kw).execute()
    cols = [c["name"] for c in r.get("columnHeaders") or []]
    return [dict(zip(cols, row)) for row in r.get("rows") or []]


def _safe(errors, key, fn):
    try:
        return fn()
    except Exception as ex:  # noqa: BLE001 — một báo cáo con lỗi (ngưỡng riêng tư, dữ liệu chưa có) không chặn cả báo cáo
        msg = _explain(ex)
        errors[key] = msg
        if "chưa bật YouTube Analytics API" in msg or "analytics --auth" in msg:
            raise StudioError(msg) from ex
        return []


# ------------------------------------------------------------------ video + dự án
def _iso_dur(s):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", str(s or ""))
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def channel_videos(yt):
    ch = yt.channels().list(part="snippet,statistics,contentDetails", mine=True).execute()["items"][0]
    up = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    ids, tok = [], None
    while True:
        r = yt.playlistItems().list(part="snippet", playlistId=up, maxResults=50, pageToken=tok).execute()
        ids += [i["snippet"]["resourceId"]["videoId"] for i in r.get("items") or []]
        tok = r.get("nextPageToken")
        if not tok:
            break
    vids = []
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="snippet,contentDetails,statistics,status", id=",".join(ids[k:k + 50])).execute()
        for v in r.get("items") or []:
            st = v.get("status") or {}
            vids.append({"id": v["id"], "title": v["snippet"]["title"], "published": v["snippet"]["publishedAt"],
                         "privacy": st.get("privacyStatus"), "publish_at": st.get("publishAt"),
                         "duration": _iso_dur((v.get("contentDetails") or {}).get("duration")),
                         "stats": {k2: int(x) for k2, x in (v.get("statistics") or {}).items() if str(x).isdigit()}})
    info = {"id": ch["id"], "title": ch["snippet"]["title"],
            "subscribers": int((ch.get("statistics") or {}).get("subscriberCount", 0) or 0),
            "views": int((ch.get("statistics") or {}).get("viewCount", 0) or 0)}
    return info, vids


def _norm(t):
    """Khoá so tiêu đề: bỏ hashtag (vòng 26 gắn vào cuối tiêu đề YouTube) và dấu câu."""
    return re.sub(r"[^a-z0-9]+", " ", re.sub(r"#\w+", " ", str(t or "").lower())).strip()


def project_index():
    """video_id → slug (out/youtube_upload.json) và tiêu đề → slug (mọi tiêu đề publish của storyboard)."""
    by_id, by_title = {}, {}
    for p in glob.glob(os.path.join(PROJECTS, "*", "storyboard.json")):
        proj = os.path.dirname(p)
        slug = os.path.basename(proj)
        up = load_json(os.path.join(proj, "out", "youtube_upload.json"), {}) or {}
        if up.get("video_id"):
            by_id[up["video_id"]] = slug
        sb = load_json(p, {}) or {}
        pub = sb.get("publish") or {}
        titles = list((pub.get("youtube_shorts") or {}).get("titles") or []) + list(pub.get("titles") or [])
        for t in [*titles, sb.get("title")]:
            if t:
                by_title[_norm(t)] = slug
    return by_id, by_title


def project_meta(slug):
    """Thông tin sản xuất của một dự án để so sánh: series, vai trò, giọng, style, dạng kịch bản, hook, bìa, shot."""
    from .. import retention  # noqa: PLC0415
    proj = os.path.join(PROJECTS, slug)
    sb = load_json(os.path.join(proj, "storyboard.json"), {}) or {}
    plan = load_json(os.path.join(proj, "plan.json"), {}) or {}
    idea = load_json(os.path.join(proj, "idea.json"), {}) or {}
    tl = load_json(os.path.join(proj, "work", "timeline.json"), {}) or {}
    fps = float(tl.get("fps") or 30)
    shots = {s.get("id"): s for s in sb.get("shots") or [] if isinstance(s, dict)}
    segs = [{"sid": g["sid"], "t0": g["start_f"] / fps, "t1": (g["start_f"] + g["n"]) / fps,
             "beat": (shots.get(g["sid"]) or {}).get("beat"), "vo": (shots.get(g["sid"]) or {}).get("vo") or ""}
            for g in tl.get("segments") or [] if "start_f" in g]
    v, _ = retention.cover_pick(sb)
    voice = plan.get("voice")
    return {"slug": slug, "series": sb.get("series"), "role": idea.get("role"),
            "style": plan.get("style") or sb.get("style_resolved") or sb.get("style"),
            "voice": voice.get("name") if isinstance(voice, dict) else voice, "narrative": plan.get("narrative"),
            "hook": next((s.get("vo") for s in sb.get("shots") or [] if s.get("vo")), ""),
            "cover": f"{(v or {}).get('id', '')} “{(v or {}).get('text') or (v or {}).get('number') or ''}”",
            "segments": segs, **({"production": prod} if (prod := load_json(os.path.join(proj, "production.json"), {}))
                                 else {})}


# ------------------------------------------------------------------ thu thập
def collect(days=28, retention_min_views=30, log=print):
    yt, ya = services(log=log)
    info, vids = channel_videos(yt)
    today = date.today()
    pub = [v for v in vids if v["privacy"] == "public"]
    first = min((v["published"][:10] for v in pub), default=today.isoformat())
    start_all, end = first, today.isoformat()
    start_win = (today - timedelta(days=days)).isoformat()
    prev_win = (today - timedelta(days=2 * days)).isoformat()
    errors = {}
    log(f"  · {info['title']}: {len(pub)} video công khai, {len(vids) - len(pub)} chưa công khai/hẹn giờ")
    per_video = _safe(errors, "per_video", lambda: query(ya, startDate=start_all, endDate=end, dimensions="video",
                                                         metrics=PER_VIDEO, sort="-views", maxResults=200))
    daily = _safe(errors, "daily", lambda: query(ya, startDate=prev_win, endDate=end, dimensions="day",
                                                 metrics="views,engagedViews,estimatedMinutesWatched,subscribersGained,"
                                                         "subscribersLost", sort="day"))
    search = _safe(errors, "search_terms", lambda: query(
        ya, startDate=start_all, endDate=end, dimensions="insightTrafficSourceDetail", metrics="views",
        filters="insightTrafficSourceType==YT_SEARCH", sort="-views", maxResults=25))
    sources = _safe(errors, "sources", lambda: query(ya, startDate=start_all, endDate=end,
                                                     dimensions="insightTrafficSourceType", metrics="views", sort="-views"))
    countries = _safe(errors, "countries", lambda: query(ya, startDate=start_all, endDate=end, dimensions="country",
                                                         metrics="views,engagedViews", sort="-views", maxResults=10))
    demo = _safe(errors, "demographics", lambda: query(ya, startDate=start_all, endDate=end,
                                                       dimensions="ageGroup,gender", metrics="viewerPercentage"))
    by_video = {r["video"]: r for r in per_video}
    for v in pub:
        r = by_video.get(v["id"])
        if not r or r.get("views", 0) <= 0:
            continue
        v["analytics"] = r
        v["sources"] = _safe(errors, f"sources:{v['id']}", lambda vid=v["id"]: query(
            ya, startDate=start_all, endDate=end, dimensions="insightTrafficSourceType", metrics="views",
            filters=f"video=={vid}", sort="-views"))
        if r.get("views", 0) >= retention_min_views:
            v["retention"] = _safe(errors, f"retention:{v['id']}", lambda vid=v["id"]: query(
                ya, startDate=start_all, endDate=end, dimensions="elapsedVideoTimeRatio",
                metrics="audienceWatchRatio,relativeRetentionPerformance", filters=f"video=={vid}"))
    by_id, by_title = project_index()
    for v in vids:
        slug = by_id.get(v["id"]) or by_title.get(_norm(v["title"]))
        if slug:
            v["project"] = project_meta(slug)
    return {"made": datetime.now().isoformat(timespec="minutes"), "days": days, "channel": info, "videos": vids,
            "daily": daily, "search_terms": search, "sources": sources, "countries": countries, "demographics": demo,
            "window": {"start": start_win, "prev": prev_win, "end": end}, "errors": errors}


# ------------------------------------------------------------------ phân tích
def _at(ret, ratio):
    """audienceWatchRatio tại tỉ lệ thời lượng gần nhất."""
    if not ret:
        return None
    return min(ret, key=lambda r: abs(float(r["elapsedVideoTimeRatio"]) - ratio))["audienceWatchRatio"]


def _drop(v):
    """Chỗ rơi người xem mạnh nhất (bỏ 5% đầu) → (giây, mức rơi, shot, câu đọc)."""
    ret = sorted(v.get("retention") or [], key=lambda r: float(r["elapsedVideoTimeRatio"]))
    best = None
    for a, b in zip(ret, ret[1:]):
        x = float(b["elapsedVideoTimeRatio"])
        if x < 0.05:
            continue
        d = float(a["audienceWatchRatio"]) - float(b["audienceWatchRatio"])
        if best is None or d > best[1]:
            best = (x * (v.get("duration") or 0), d)
    if not best:
        return None
    t, d = best
    seg = next((s for s in (v.get("project") or {}).get("segments") or [] if s["t0"] <= t < s["t1"]), None)
    return {"t": round(t, 1), "drop": round(d, 3), "shot": seg and seg["sid"], "beat": seg and seg["beat"],
            "vo": seg and seg["vo"][:90]}


def _share(src, kind):
    tot = sum(r["views"] for r in src or [])
    return round(sum(r["views"] for r in src or [] if r["insightTrafficSourceType"] == kind) / tot, 3) if tot else None


def _drop_median(rows, min_views=30):
    """(giây trung vị nơi người xem rời mạnh nhất, số video) — None khi < 3 video đủ view."""
    ts = [r["drop"]["t"] for r in rows if r.get("drop") and r.get("views", 0) >= min_views]
    return (statistics.median(ts), len(ts)) if len(ts) >= 3 else None


def analyze(d):
    rows, pending = [], []
    for v in d["videos"]:
        a = v.get("analytics")
        if not a:
            if v.get("privacy") == "public":            # còn trong khoảng trễ 48–72 giờ: chỉ có số trực tiếp (Data API)
                st = v.get("stats") or {}
                pending.append({"id": v["id"], "title": v["title"], "published": v["published"][:10], "live": True,
                                "duration": v.get("duration") or 0, "views": st.get("viewCount", 0),
                                "likes": st.get("likeCount", 0), "comments": st.get("commentCount", 0),
                                "series": (v.get("project") or {}).get("series")})
            continue
        dur = v.get("duration") or 0
        ret = v.get("retention") or []
        rows.append({
            "id": v["id"], "title": v["title"], "published": v["published"][:10], "at": v["published"], "duration": dur,
            "views": a["views"], "engaged": a.get("engagedViews"), "avg_pct": a.get("averageViewPercentage"),
            "avg_sec": a.get("averageViewDuration"),
            "subs": a.get("subscribersGained", 0) - a.get("subscribersLost", 0),
            "subs_per_1k": round(1000 * (a.get("subscribersGained", 0) - a.get("subscribersLost", 0))
                                 / max(1, a["views"]), 2),
            "likes": a.get("likes", 0), "shares": a.get("shares", 0), "comments": a.get("comments", 0),
            "feed_share": _share(v.get("sources"), "SHORTS"), "search_share": _share(v.get("sources"), "YT_SEARCH"),
            "hashtag_share": _share(v.get("sources"), "HASHTAGS"),
            "ret_3s": _at(ret, 3 / dur) if dur else None, "ret_mid": _at(ret, 0.5), "ret_end": _at(ret, 0.98),
            "rel_mid": (min(ret, key=lambda r: abs(float(r["elapsedVideoTimeRatio"]) - 0.5))
                        ["relativeRetentionPerformance"] if ret else None),
            "drop": _drop(v), **{k: (v.get("project") or {}).get(k) for k in
                                 ("slug", "series", "role", "style", "voice", "narrative", "hook", "cover")}})
    groups = {}
    for key in ("series", "role", "narrative", "style"):
        g = {}
        for r in rows:
            if r.get(key) and r.get("avg_pct") is not None:
                g.setdefault(r[key], []).append(r)
        groups[key] = {k: {"n": len(x), "avg_pct": round(statistics.median(y["avg_pct"] for y in x), 1),
                           "views": statistics.median(y["views"] for y in x),
                           "subs_per_1k": round(statistics.median(y["subs_per_1k"] for y in x), 2)}
                       for k, x in g.items()}
    w = d["window"]
    cur = [r for r in d["daily"] if r["day"] > w["start"]]
    prev = [r for r in d["daily"] if w["prev"] < r["day"] <= w["start"]]

    def tot(xs, k):
        return sum(int(r.get(k, 0)) for r in xs)
    trend = {k: (tot(cur, k), tot(prev, k)) for k in ("views", "engagedViews", "subscribersGained", "subscribersLost")}
    return {"rows": rows, "pending": pending, "groups": groups, "trend": trend, "advice": advice(rows, groups, d)}


def relevant_terms(d):
    """Từ khoá tìm kiếm LIÊN QUAN tới kênh (chung ít nhất một từ với tiêu đề video, chữ Latin) — bỏ truy vấn lạc đề/rác
    (1 view ngẫu nhiên) để không đưa vào gợi ý hay brief."""
    from .. import seo  # noqa: PLC0415
    pool = set()
    for v in d.get("videos") or []:
        pool |= {seo._stem(w) for w in seo.words(v.get("title"))}
    out = []
    for r in d.get("search_terms") or []:
        t = str(r.get("insightTrafficSourceDetail") or "")
        if t.isascii() and {seo._stem(w) for w in seo.words(t)} & pool:
            out.append(r)
    return out


def _hook(r):
    return f" Câu mở: “{r['hook'][:80]}”." if r.get("hook") else ""


def _stay(r):
    """Tỉ lệ ở lại = engagedViews / views (gần với “Stayed to watch” của Studio, API không cho đúng số đó)."""
    return r["engagedViews"] / r["views"] if r.get("views") and r.get("engagedViews") is not None else None


def by_slot(rows, tz_hours=7):
    """D-059: gom video theo khung giờ đăng (giờ VN) → {"07:00": {n, views, stay}} (trung vị)."""
    g = {}
    for r in rows:
        at = str(r.get("at") or "")
        if len(at) < 16 or not r.get("views"):
            continue
        t = datetime.fromisoformat(at.replace("Z", "+00:00")) + timedelta(hours=tz_hours)
        g.setdefault(f"{t.hour:02d}:00", []).append(r)
    return {k: {"n": len(x), "views": statistics.median(r["views"] for r in x),
                "stay": statistics.median((r.get("engaged") or 0) / r["views"] for r in x)}
            for k, x in sorted(g.items())}


def advice(rows, groups, d):
    """Gợi ý hành động từ số liệu (thận trọng khi mẫu nhỏ)."""
    out = []
    views = sum(r["views"] for r in rows)
    if len(rows) < 6 or views < 2000:
        out.append(f"Dữ liệu còn mỏng ({len(rows)} video có số liệu, {views:,} view): coi mọi so sánh dưới đây là tín "
                   "hiệu sớm, chưa phải kết luận. Chạy lại sau mỗi tuần.")
    seen = [r for r in rows if r["views"] >= 30 and r.get("avg_pct") is not None]
    if len(seen) >= 3:
        med = statistics.median(r["avg_pct"] for r in seen)
        best = max(seen, key=lambda r: r["avg_pct"])
        if best["avg_pct"] >= med * 1.3:
            out.append(f"Video giữ người xem tốt nhất: “{best['title']}” — xem trung bình {best['avg_pct']:.0f}% thời "
                       f"lượng (trung vị kênh {med:.0f}%), {best['duration']} giây.{_hook(best)} Làm thêm video cùng "
                       "chủ đề / cùng kiểu mở đầu và độ dài này.")
        worst = min(seen, key=lambda r: r["avg_pct"])
        if worst["avg_pct"] <= med * 0.8:
            out.append(f"Giữ người xem kém nhất: “{worst['title']}” ({worst['avg_pct']:.0f}%, {worst['duration']} giây)."
                       f"{_hook(worst)}")
    dm = _drop_median(rows)
    if dm:
        out.append(f"Người xem rời mạnh nhất quanh giây {dm[0]:.0f} (trung vị {dm[1]} video) — ngay sau hook, lúc vào "
                   "phần giải thích: shot thứ hai phải có hình thay đổi mạnh + một chi tiết/con số cụ thể, không mở bằng "
                   "câu dẫn dắt.")
    tagged = [r for r in rows if "#" in r["title"] and r["views"] >= 30]   # vòng 26: hashtag trong tiêu đề
    plain = [r for r in rows if "#" not in r["title"] and r["views"] >= 30]
    if len(tagged) >= 2 and len(plain) >= 2:
        def found(xs):                                    # view từ tìm kiếm + trang hashtag (trung vị)
            return statistics.median((r.get("search_share") or 0) + (r.get("hashtag_share") or 0) for r in xs)
        out.append(f"Thí nghiệm hashtag trong tiêu đề: {len(tagged)} video có hashtag lấy trung vị {found(tagged):.0%} "
                   f"view từ tìm kiếm + trang hashtag, {len(plain)} video không hashtag {found(plain):.0%}. Mẫu còn nhỏ — "
                   "chưa kết luận trước khi mỗi nhóm có ~10 video.")
    r3 = [r for r in rows if r.get("ret_3s") is not None and r["views"] >= 50]
    if len(r3) >= 3:
        med3 = statistics.median(r["ret_3s"] for r in r3)
        for r in sorted((r for r in r3 if r["ret_3s"] < med3 * 0.85), key=lambda r: r["ret_3s"])[:2]:
            out.append(f"Hook yếu: “{r['title']}” — chỉ số giữ ở giây 3 là {r['ret_3s']:.0%} (trung vị kênh {med3:.0%}; "
                       f"tính cả lượt xem lại nên có thể > 100%).{_hook(r)}")
    beats = [r["drop"]["beat"] for r in rows if r.get("drop") and r["drop"].get("beat")]
    if len(beats) >= 3:
        top = max(set(beats), key=beats.count)
        out.append(f"Người xem rời nhiều nhất ở beat `{top}` ({beats.count(top)}/{len(beats)} video) — rút ngắn hoặc "
                   "đặt câu nối lại (re-hook) ngay trước beat đó.")
    for key, lab in (("series", "series"), ("role", "vai trò")):
        g = {k: x for k, x in groups.get(key, {}).items() if x["n"] >= 2}
        if len(g) >= 2:
            best = max(g.items(), key=lambda kv: kv[1]["avg_pct"])
            worst = min(g.items(), key=lambda kv: kv[1]["avg_pct"])
            out.append(f"Theo {lab}: `{best[0]}` giữ người xem tốt nhất (trung vị {best[1]['avg_pct']}% thời lượng, "
                       f"{best[1]['subs_per_1k']} sub/1.000 view) — `{worst[0]}` kém nhất ({worst[1]['avg_pct']}%). "
                       "Ưu tiên ý tưởng cho nhóm tốt.")
    src = d.get("sources") or []
    tot = sum(r["views"] for r in src)
    if tot:
        feed = sum(r["views"] for r in src if r["insightTrafficSourceType"] == "SHORTS") / tot
        srch = sum(r["views"] for r in src if r["insightTrafficSourceType"] == "YT_SEARCH") / tot
        out.append(f"Nguồn view: {feed:.0%} từ lướt feed Shorts, {srch:.0%} từ tìm kiếm. "
                   + ("Tìm kiếm còn rất ít → giữ ≥ 40% video vai trò search (từ khoá có người gõ) để có view đều, "
                      "không phụ thuộc feed." if srch < 0.1 else "Tìm kiếm đang mang view → tiếp tục video search."))
    rel = relevant_terms(d)
    if rel:
        terms = ", ".join(f"“{r['insightTrafficSourceDetail']}”" for r in rel[:6])
        out.append(f"Từ khoá liên quan người ta gõ để tìm thấy kênh: {terms} → kiểm bằng `studio.py keywords` và làm ý "
                   "tưởng quanh các cụm này.")
    cs = d.get("countries") or []
    if cs and sum(r["views"] for r in cs):
        top = cs[0]
        share = top["views"] / sum(r["views"] for r in cs)
        if top["country"] not in ("US", "GB", "CA", "AU", "IN", "NZ", "IE", "PH", "SG", "ZA", "NG") and share >= 0.3:
            out.append(f"{share:.0%} view đến từ {top['country']} trong khi kênh nói tiếng Anh — nếu một phần là bạn/người "
                       "quen xem thử thì số giữ chân bị lệch; đừng tự xem/chia sẻ trong nhóm người không phải khán giả "
                       "mục tiêu (YouTube học sai đối tượng để đề xuất).")
    slots = {k: x for k, x in by_slot(rows).items() if x["n"] >= 4}
    if len(slots) >= 2:
        best, worst = max(slots.items(), key=lambda kv: kv[1]["views"]), min(slots.items(), key=lambda kv: kv[1]["views"])
        out.append(f"Giờ đăng (giờ VN): {best[0]} có trung vị {best[1]['views']:,.0f} view ({best[1]['n']} video), "
                   f"{worst[0]} có {worst[1]['views']:,.0f} ({worst[1]['n']} video). "
                   "Video thứ hai trong ngày cũng nằm ở giờ muộn, nên "
                   "chưa tách được giờ đăng với số video mỗi ngày.")
    conv = [r for r in rows if r["views"] >= 200]
    if len(conv) >= 3:
        best = max(conv, key=lambda r: r["subs_per_1k"])
        out.append(f"Video kéo sub tốt nhất: “{best['title']}” ({best['subs_per_1k']} sub/1.000 view) — chủ đề/series "
                   f"`{best.get('series') or '—'}` đáng làm tiếp.")
    return out


# ------------------------------------------------------------------ báo cáo
def _pct(x):
    return "—" if x is None else f"{float(x):.0%}"


def report_md(d, an):
    ch = d["channel"]
    L = [f"# Báo cáo kênh “{ch['title']}” — {d['made'][:10]}", "",
         f"{ch['subscribers']:,} sub · {ch['views']:,} view tổng · số liệu YouTube Analytics trễ 48–72 giờ", ""]
    t = an["trend"]
    L += [f"## {d['days']} ngày gần nhất (so với {d['days']} ngày trước)", "",
          "| | Nay | Trước |", "|---|---|---|"]
    for k, lab in (("views", "View"), ("engagedViews", "View tương tác"), ("subscribersGained", "Sub mới"),
                   ("subscribersLost", "Sub mất")):
        L.append(f"| {lab} | {t[k][0]:,} | {t[k][1]:,} |")
    L += ["", "## Gợi ý hành động", ""] + [f"- {a}" for a in an["advice"]] + [""]
    L += ["## Từng video", "",
          "| Ngày | Video | Dài | View | Xem TB | Giữ ở giây 3* | Giữa | Cuối | Sub/1k | Feed | Tìm kiếm | Hashtag "
          "| Series | Vai trò |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(an["rows"] + an.get("pending", []), key=lambda r: r["published"]):
        if r.get("live"):                                 # chưa có hàng Analytics: chỉ số view trực tiếp
            L.append(f"| {r['published'][5:]} | {r['title'][:46]} | {r['duration']}s | {r['views']:,} ⚡ | — | — | — | — "
                     f"| — | — | — | — | {r.get('series') or '—'} | — |")
            continue
        L.append(f"| {r['published'][5:]} | {r['title'][:46]} | {r['duration']}s | {r['views']:,} | "
                 f"{'—' if r['avg_pct'] is None else str(round(r['avg_pct'])) + '%'} | {_pct(r['ret_3s'])} | "
                 f"{_pct(r['ret_mid'])} | {_pct(r['ret_end'])} | {r['subs_per_1k']} | {_pct(r['feed_share'])} | "
                 f"{_pct(r['search_share'])} | {_pct(r.get('hashtag_share'))} | {r.get('series') or '—'} | "
                 f"{r.get('role') or '—'} |")
    L += ["", "_* Giữ ở giây 3 / giữa / cuối = số người đang xem so với lượt xem (YouTube tính cả xem lại nên có thể "
          "> 100%). Xem TB = % thời lượng xem trung bình (không tính lặp). Hashtag = % view từ trang hashtag."
          + (" ⚡ = số view trực tiếp (Data API) của video còn trong khoảng trễ 48–72 giờ, chưa có số giữ chân."
             if an.get("pending") else "") + "_"]
    drops = [r for r in an["rows"] if r.get("drop")]
    if drops:
        L += ["", "## Chỗ người xem rời nhiều nhất", ""]
        for r in drops:
            dr = r["drop"]
            where = f"shot {dr['shot']} ({dr['beat']}) — “{dr['vo']}”" if dr.get("shot") else "(chưa nối được với shot)"
            L.append(f"- {r['title'][:50]}: giây {dr['t']} · {where}")
    for key, lab in (("series", "Series"), ("role", "Vai trò search/viral"), ("narrative", "Dạng kịch bản"),
                     ("style", "Style")):
        g = an["groups"].get(key) or {}
        if g:
            L += ["", f"## Theo {lab}", "", "| Nhóm | Số video | Xem TB (trung vị) | View (trung vị) | Sub/1k |",
                  "|---|---|---|---|---|"]
            L += [f"| {k} | {x['n']} | {x['avg_pct']}% | {x['views']:,} | {x['subs_per_1k']} |"
                  for k, x in sorted(g.items(), key=lambda kv: -kv[1]["avg_pct"])]
    if d.get("sources"):
        tot = sum(r["views"] for r in d["sources"]) or 1
        L += ["", "## Nguồn lượt xem", ""] + [f"- {r['insightTrafficSourceType']}: {r['views'] / tot:.0%}"
                                              for r in d["sources"][:8]]
    if d.get("search_terms"):
        rel = relevant_terms(d)
        L += ["", "## Từ khoá người ta gõ để tìm thấy kênh", ""] + [
            f"- {r['insightTrafficSourceDetail']} ({r['views']} view)" for r in rel]
        skip = len(d["search_terms"]) - len(rel)
        if skip:
            L.append(f"- _(+{skip} cụm không liên quan tới nội dung kênh — bỏ qua)_")
    if d.get("countries"):
        L += ["", "## Quốc gia", "", ", ".join(
            f"{r['country']} {r['views']:,}" + (f" (ở lại {_stay(r):.0%})" if _stay(r) is not None else "")
            for r in d["countries"])]
    slots = by_slot(an["rows"])
    if slots:
        L += ["", "## Theo giờ đăng (giờ VN)", "",
              "| Giờ | Số video | View (trung vị) | Ở lại (trung vị) |", "|---|---|---|---|"]
        L += [f"| {k} | {x['n']} | {x['views']:,.0f} | {x['stay']:.0%} |" for k, x in slots.items()]
    if d.get("demographics"):
        L += ["", "## Tuổi / giới", "", ", ".join(f"{r['ageGroup'].replace('age', '')} {r['gender'][0]} "
                                                    f"{r['viewerPercentage']:.0f}%" for r in d["demographics"]
                                                    if r["viewerPercentage"] >= 3)]
    sched = [v for v in d["videos"] if v.get("publish_at") and v["privacy"] != "public"]
    if sched:
        L += ["", f"## Đang hẹn giờ ({len(sched)})", ""] + [
            f"- {v['publish_at'][:10]} — {v['title']}" for v in sorted(sched, key=lambda v: v["publish_at"])]
    if d.get("errors"):
        L += ["", "## Phần chưa lấy được", ""] + [f"- {k}: {v}" for k, v in d["errors"].items()]
    L += ["", "_API không có: tỉ lệ lướt qua (viewed vs swiped away) và lượt hiển thị/CTR của Shorts — xem trong YouTube "
          "Studio → Analytics._", ""]
    return "\n".join(L)


def latest():
    fs = sorted(glob.glob(os.path.join(REPORTS, "analytics-*.json")))
    return load_json(fs[-1], None) if fs else None


def brief_block(level="idea"):
    """Bài học từ báo cáo gần nhất cho brief ý tưởng (tiếng Anh; rỗng nếu chưa có báo cáo).
    F3: level="storyboard" → 3–5 bài học cấp storyboard (loại shot / camera / dead_air hay làm rơi người xem)."""
    d = latest()
    if level == "storyboard":
        from . import experiments  # noqa: PLC0415
        return experiments.storyboard_lessons((d or {}).get("rows") or [])
    if not d or not d.get("rows"):
        return ""
    rows = [r for r in d["rows"] if r.get("avg_pct") is not None and r.get("views", 0) >= 30]   # ít view = nhiễu
    if len(rows) < 3:
        return ""
    ranked = sorted(rows, key=lambda r: -(r.get("avg_dur") or r.get("avg_pct") or 0))
    top = ranked[:5]
    top_ids = {r.get("id") or r.get("title") for r in top}
    low = [r for r in reversed(ranked) if (r.get("id") or r.get("title")) not in top_ids][:5]
    if not low and len(ranked) > 1:
        low = list(reversed(ranked))[: min(2, len(ranked) - 1)]
    L = [f"**WHAT WORKED ON THIS CHANNEL (YouTube Analytics, {d['made'][:10]}, {len(rows)} videos — early signal):**"]
    L += [f"- Held viewers best: “{r['title']}” ({round(r['avg_pct'])}% watched, {r.get('duration') or '?'} s"
          + (f", series {r['series']})" if r.get("series") else ")") for r in top]
    L += [f"- Held viewers worst: “{r['title']}” ({round(r['avg_pct'])}% watched, {r.get('duration') or '?'} s)"
          for r in low]
    dm = _drop_median(rows)
    if dm:
        L.append(f"- Viewers leave most around second {dm[0]:.0f} (median of {dm[1]} videos), right after the hook: the "
                 "second shot must pay off with a concrete number or a strong visual change, never a setup line.")
    rel = relevant_terms(d)
    if rel:
        L.append("- Real searches that found the channel: " + ", ".join(
            f"\"{r['insightTrafficSourceDetail']}\"" for r in rel[:6]))
    return "\n".join(L)


def run(days=28, log=print):
    d = collect(days, log=log)
    an = analyze(d)
    os.makedirs(REPORTS, exist_ok=True)
    stem = os.path.join(REPORTS, f"analytics-{date.today().isoformat()}")
    save_json(stem + ".json", {**d, "rows": an["rows"], "pending": an["pending"], "groups": an["groups"],
                               "advice": an["advice"]})
    save_text(stem + ".md", report_md(d, an))
    return stem + ".md", an


def main(argv):
    import argparse  # noqa: PLC0415
    ap = argparse.ArgumentParser(prog="studio.py analytics")
    ap.add_argument("--days", type=int, default=28, help="cửa sổ so sánh xu hướng (mặc định 28 ngày)")
    ap.add_argument("--auth", action="store_true", help="chỉ xin quyền đọc số liệu (một lần)")
    ap.add_argument("--compare", action="store_true",
                    help="F3: so cờ/đặc điểm ↔ giữ chân trên báo cáo gần nhất (không gọi API)")
    ap.add_argument("--file", default=None, help="với --compare: reports/analytics-*.json hoặc fixture {rows, productions}")
    a = ap.parse_args(argv)
    if a.compare:
        return compare_main(a.file)
    if a.auth:
        services()
        print("✔ Đã có quyền đọc số liệu YouTube Analytics.")
        return 0
    path, an = run(a.days)
    print(f"✔ Báo cáo: {os.path.relpath(path, ROOT)}")
    for x in an["advice"]:
        print(f"  - {x}")
    return 0


def compare_main(path=None, log=print):
    """`studio.py analytics --compare`: đọc báo cáo (hoặc fixture), so nhóm, ghi reports/compare-<ngày>.md."""
    from . import experiments  # noqa: PLC0415
    d = load_json(path, None) if path else latest()
    if not d or not d.get("rows"):
        log("✖ Chưa có reports/analytics-*.json (hoặc file không có rows). Chạy `python studio.py analytics` trước.")
        return 1
    res = experiments.compare(d["rows"], d.get("productions"))
    md = experiments.compare_md(res)
    os.makedirs(REPORTS, exist_ok=True)
    out = os.path.join(REPORTS, f"compare-{date.today().isoformat()}.md")
    save_text(out, md)
    log(md)
    log(f"✔ Báo cáo so sánh: {os.path.relpath(out, ROOT)}")
    return 0
