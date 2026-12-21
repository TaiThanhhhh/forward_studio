"""Chuẩn bị bộ tệp đăng TikTok không gọi API (Việc 1 — nhánh feat/tiktok-kit).

Lệnh:
    python studio.py tiktok-kit <slug>
    python studio.py tiktok-kit --backlog [--limit 7] [--start DD/MM] [--time 19:00] [--tz +07:00] [--per-day 1] [--dry-run]
    python studio.py tiktok-kit --mark-posted <slug>
"""
import glob
import os
import re
import shutil
from datetime import date, datetime, timedelta, timezone

from ..core.common import PROJECTS, ROOT, StudioError, load_json, probe, save_json, save_text, slugify
from . import analytics, deliver, rights, ytupload

CAPTION_MAX = 2200            # giới hạn cứng của TikTok
CAPTION_BEST_MAX = 300        # thực hành tốt: caption ngắn (≤ 300 ký tự), ≤ 5 hashtag
MAX_HASHTAGS = 5
MAX_PER_DAY = 2

CAPTION_BANNED_RE = re.compile(
    r"#shorts\b|\bshorts\b|\bsubscribe\b|đăng\s*ký\s*kênh|\byoutube\b",
    re.IGNORECASE,
)
ONSCREEN_BANNED_RE = re.compile(
    r"\bsubscribe\b|đăng\s*ký|\byoutube\b",
    re.IGNORECASE,
)


def kit_dir(proj):
    return os.path.join(proj, "out", "tiktok")


def kit_path(proj):
    return os.path.join(kit_dir(proj), "kit.json")


def has_kit(proj):
    return os.path.isfile(kit_path(proj))


def _format_hashtags(raw_tags):
    seen, out = set(), []
    for t in raw_tags or []:
        s = str(t or "").strip()
        if not s:
            continue
        if not s.startswith("#"):
            s = "#" + re.sub(r"\s+", "", s)
        key = s.lower()
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


def build_caption(sb):
    """Dựng caption TikTok (<= 2200 ký tự) từ publish.tiktok hoặc title + hashtags chung."""
    pub = (sb or {}).get("publish") or {}
    tt = pub.get("tiktok") or {}
    base = str(tt.get("caption") or "").strip()
    tags = _format_hashtags(tt.get("hashtags"))
    if not base:
        base = str((sb or {}).get("title") or (sb or {}).get("topic") or "").strip()
    if not tags:
        tags = _format_hashtags(pub.get("hashtags") or (sb or {}).get("hashtags") or [])
    # Ghép hashtag chưa xuất hiện sẵn trong caption
    missing = [t for t in tags if t.lower() not in base.lower()]
    full = f"{base}\n\n{' '.join(missing)}".strip() if (base and missing) else (base or " ".join(missing))
    if len(full) > CAPTION_MAX:
        full = full[: CAPTION_MAX - 1].rstrip() + "…"
    return full


def _onscreen_texts(sb):
    """Thu thập chữ trên hình: text_fx, outro (trừ copy.follow), story_hud."""
    out = []
    for s in (sb or {}).get("shots") or []:
        if not isinstance(s, dict):
            continue
        sid = s.get("id", "?")
        tfx = s.get("text_fx") or []
        if isinstance(tfx, dict):
            tfx = [tfx]
        for ev in tfx:
            if isinstance(ev, dict) and ev.get("text"):
                out.append((f"{sid}.text_fx", str(ev["text"])))
    hud = (sb or {}).get("story_hud")
    if isinstance(hud, dict):
        for k in ("label", "title", "text", "question"):
            if hud.get(k):
                out.append((f"story_hud.{k}", str(hud[k])))
    outro = (sb or {}).get("outro")
    if isinstance(outro, dict):
        for k, v in outro.items():
            if k == "copy" and isinstance(v, dict):
                for ck, cv in v.items():
                    if ck == "follow":
                        continue  # outro chỉ dùng copy.follow thì hợp lệ
                    if isinstance(cv, str) and cv.strip():
                        out.append((f"outro.copy.{ck}", cv))
            elif isinstance(v, str) and v.strip():
                out.append((f"outro.{k}", v))
    return out


def tiktok_preset():
    return ((deliver.cfg().get("presets") or {}).get("tiktok")) or {"size": [1080, 1920], "max_sec": 600}


def validate_project(proj, sb, mp4_path, caption):
    """Kiểm chặn (đỏ) trước khi đóng gói TikTok. Trả về list[str] lý do chặn."""
    reasons = []
    pub = (sb or {}).get("publish") or {}
    tt = pub.get("tiktok") or {}
    raw_tags = " ".join(str(x) for x in (tt.get("hashtags") or []))

    m_cap = CAPTION_BANNED_RE.search(caption or "")
    if m_cap:
        reasons.append(f"caption chứa từ cấm nền tảng khác: '{m_cap.group(0)}'")
    tags = re.findall(r"#\w+", caption or "")
    if len(tags) > MAX_HASHTAGS:
        reasons.append(f"{len(tags)} hashtag > {MAX_HASHTAGS} — dữ liệu 2026: ít hashtag (≤ 5) được xem nhiều hơn")
    if len(caption or "") > CAPTION_BEST_MAX:
        reasons.append(f"caption {len(caption)} ký tự > {CAPTION_BEST_MAX} — caption dài làm giảm lượt xem")
    from ..qa import policy, retention  # noqa: PLC0415  (một luật xin tương tác dùng chung với lời đọc)
    low = (caption or "").lower()
    bait = next((p for p in retention.ENGAGE_BAIT if p in low), None) or (
        policy.BAIT.search(caption or "") and policy.BAIT.search(caption).group(0))
    if bait:
        reasons.append(f"caption xin tương tác ('{bait}') — chỉ được hỏi một câu hỏi mở, không xin like/follow/tag")
    m_tag = CAPTION_BANNED_RE.search(raw_tags)
    if m_tag and not m_cap:
        reasons.append(f"hashtags chứa từ cấm nền tảng khác: '{m_tag.group(0)}'")

    for where, txt in _onscreen_texts(sb):
        m = ONSCREEN_BANNED_RE.search(txt)
        if m:
            reasons.append(f"chữ trên hình ({where}) chứa '{m.group(0)}'")

    if not mp4_path or not os.path.isfile(mp4_path):
        reasons.append("thiếu file video nguồn (out/deliver/tiktok/*.mp4 hoặc out/final.mp4)")
    else:
        preset = tiktok_preset()
        want_w, want_h = preset.get("size") or [1080, 1920]
        max_sec = preset.get("max_sec")
        try:
            info = probe(mp4_path)
        except Exception as ex:  # noqa: BLE001
            reasons.append(f"không đọc được thông số video: {str(ex).splitlines()[0][:80]}")
        else:
            if info.get("width") != want_w or info.get("height") != want_h:
                reasons.append(f"kích thước {info.get('width')}x{info.get('height')} != {want_w}x{want_h}")
            if max_sec and float(info.get("duration") or 0) > float(max_sec):
                reasons.append(f"thời lượng {info.get('duration'):.1f}s > giới hạn TikTok {max_sec}s")
    return reasons


def resolve_media(proj, sb, dry_run=False, log=print):
    """Tìm MP4 TikTok (out/deliver/tiktok/ → chạy deliver preset tiktok → out/final.mp4, không nén lại) & cover."""
    deliv_dir = os.path.join(proj, "out", "deliver", "tiktok")
    mp4s = sorted(glob.glob(os.path.join(deliv_dir, "*.mp4")))
    if not mp4s and not dry_run and os.path.isfile(os.path.join(proj, "out", "final.mp4")):
        try:
            deliver.build(proj, "tiktok", log=lambda *_: None, sb=sb)
            mp4s = sorted(glob.glob(os.path.join(deliv_dir, "*.mp4")))
        except Exception as ex:  # noqa: BLE001
            log(f"  · không gọi được deliver tiktok ({str(ex).splitlines()[0][:80]}), dùng out/final.mp4")
    mp4 = mp4s[0] if mp4s else os.path.join(proj, "out", "final.mp4")
    if not os.path.isfile(mp4):
        mp4 = None

    cover = None
    for cand in (os.path.join(deliv_dir, "cover.jpg"), os.path.join(proj, "out", "cover-9x16.jpg")):
        if os.path.isfile(cand):
            cover = cand
            break
    return mp4, cover


def ai_label_text(proj, sb):
    """Lấy nhãn AI cho TikTok từ vidlib/publish/rights.py (BẮT BUỘC / nên bật / không bắt buộc)."""
    use = rights.usage(proj, sb or {})
    disc = rights.ai_disclosure(use)
    need = (disc.get("need") or {}).get("tiktok") or "không bắt buộc"
    from . import seo  # noqa: PLC0415
    if need == "không bắt buộc" and seo.altered_content(sb or {}) is True:
        return "nên bật (đồng bộ YouTube: Altered or synthetic content = Yes)"      # một quyết định cho mọi nền tảng
    return need


def build_one(proj, scheduled_at=None, dry_run=False, log=print):
    """Đóng gói 1 dự án vào projects/<slug>/out/tiktok/ (chỉ copy/remux, không nén lại)."""
    sb = load_json(os.path.join(proj, "storyboard.json"), {})
    slug = slugify(sb.get("slug") or os.path.basename(os.path.abspath(proj))) or os.path.basename(proj)
    caption = build_caption(sb)
    src_mp4, src_cover = resolve_media(proj, sb, dry_run=dry_run, log=log)
    reasons = validate_project(proj, sb, src_mp4, caption)
    if reasons:
        log(f"⛔ Bỏ qua '{slug}': " + "; ".join(reasons))
        return {"ok": False, "slug": slug, "reasons": reasons}

    ai_lbl = ai_label_text(proj, sb)
    kdir = kit_dir(proj)
    dst_mp4 = os.path.join(kdir, f"{slug}.mp4")
    dst_cover = os.path.join(kdir, "cover.jpg") if src_cover else None
    dst_cap = os.path.join(kdir, "caption.txt")
    dst_ai = os.path.join(kdir, "ai_label.txt")
    now_iso = datetime.now(timezone.utc).isoformat()
    kit_meta = {
        "slug": slug,
        "mp4": os.path.relpath(dst_mp4, ROOT).replace("\\", "/"),
        "cover": os.path.relpath(dst_cover, ROOT).replace("\\", "/") if dst_cover else None,
        "caption_file": os.path.relpath(dst_cap, ROOT).replace("\\", "/"),
        "ai_label_file": os.path.relpath(dst_ai, ROOT).replace("\\", "/"),
        "ai_label": ai_lbl,
        "scheduled_at": scheduled_at,
        "created_at": now_iso,
        "posted_at": None,
    }
    if not dry_run:
        os.makedirs(kdir, exist_ok=True)
        if os.path.abspath(src_mp4) != os.path.abspath(dst_mp4):
            shutil.copy2(src_mp4, dst_mp4)
        if src_cover and dst_cover and os.path.abspath(src_cover) != os.path.abspath(dst_cover):
            shutil.copy2(src_cover, dst_cover)
        save_text(dst_cap, caption + "\n")
        save_text(dst_ai, ai_lbl + "\n")
        save_json(kit_path(proj), kit_meta)
    return {
        "ok": True,
        "slug": slug,
        "proj": proj,
        "mp4": kit_meta["mp4"],
        "cover": kit_meta["cover"],
        "caption": caption,
        "ai_label": ai_lbl,
        "scheduled_at": scheduled_at,
        "kit": kit_meta,
    }


def _analytics_map(analytics_data=None):
    """Trả về {slug|video_id: avg_watch_sec} từ reports/analytics-*.json."""
    d = analytics.latest() if analytics_data is None else analytics_data
    out = {}
    if not isinstance(d, dict):
        return out
    for r in d.get("rows") or d.get("videos") or []:
        if not isinstance(r, dict):
            continue
        score = r.get("avg_dur")
        if score is None:
            score = r.get("averageViewDuration")
        if score is None:
            continue
        val = float(score)
        if r.get("slug"):
            out[str(r["slug"])] = val
        if r.get("id"):
            out[str(r["id"])] = val
        if r.get("video_id"):
            out[str(r["video_id"])] = val
    return out


def select_backlog(projects_dir=None, analytics_data=None):
    """Chọn dự án đã đăng YouTube và chưa có out/tiktok/kit.json; sắp theo avg watch cao trước hoặc ngày đăng YT cũ trước."""
    pdir = projects_dir or PROJECTS
    if not os.path.isdir(pdir):
        return []
    amap = _analytics_map(analytics_data)
    cands = []
    for name in sorted(os.listdir(pdir)):
        proj = os.path.join(pdir, name)
        if not os.path.isdir(proj) or name.startswith("_"):
            continue
        yt = ytupload.uploaded(proj)
        if not yt or has_kit(proj):
            continue
        vid = str(yt.get("video_id") or "")
        avd = amap.get(name) if name in amap else amap.get(vid)
        pub_at = str(yt.get("publish_at") or yt.get("uploaded_at") or "9999-99-99")
        cands.append({"slug": name, "proj": proj, "yt": yt, "avd": avd, "pub_at": pub_at})

    has_any_avd = any(c["avd"] is not None for c in cands)
    if has_any_avd:
        cands.sort(key=lambda c: (0 if c["avd"] is not None else 1, -(c["avd"] or 0.0), c["pub_at"], c["slug"]))
    else:
        cands.sort(key=lambda c: (c["pub_at"], c["slug"]))
    return cands


def parse_start_date(start_str=None, tz_str="+07:00"):
    tz = ytupload.parse_tz(tz_str)
    today = datetime.now(tz).date()
    if not start_str:
        return today + timedelta(days=1)
    s = str(start_str).strip()
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", s)
    if m:
        d, mo, yr = int(m.group(1)), int(m.group(2)), int(m.group(3) or today.year)
        dt = date(yr, mo, d)
        if not m.group(3) and dt < today - timedelta(days=1):
            dt = date(yr + 1, mo, d)
        return dt
    return date.fromisoformat(s)


def build_slots(n, start_date, time_str="19:00", tz_str="+07:00", per_day=1):
    """Tạo danh sách mốc hẹn giờ (tối đa MAX_PER_DAY=2 video/ngày)."""
    if per_day < 1 or per_day > MAX_PER_DAY:
        raise StudioError(f"Số video/ngày (--per-day) phải từ 1 đến {MAX_PER_DAY} (an toàn kênh TikTok).")
    hh, mm = (int(x) for x in time_str.split(":", 1))
    slots = []
    for i in range(n):
        day_off = i // per_day
        slot_in_day = i % per_day
        d = start_date + timedelta(days=day_off)
        h = (hh - 7) % 24 if (per_day == 2 and slot_in_day == 0 and hh >= 15) else hh
        if per_day == 2 and slot_in_day == 1:
            h = hh
        slots.append(f"{d.isoformat()} {h:02d}:{mm:02d} {tz_str}")
    return slots


def render_week_md(entries, date_label):
    """Tạo nội dung markdown projects/TIKTOK_WEEK_<YYYY-MM-DD>.md."""
    lines = [
        f"# Lịch đăng TikTok tuần {date_label}",
        "",
        "| Slug | Ngày giờ đề xuất | File MP4 | Nhãn AI | Caption để copy |",
        "|---|---|---|---|---|",
    ]
    for e in entries:
        cap_cell = e["caption"].replace("\n", " ").replace("|", "\\|")
        lines.append(
            f"| `{e['slug']}` | {e['scheduled_at'] or '—'} | `{e['mp4']}` | {e['ai_label']} | {cap_cell} |"
        )
    lines += [
        "",
        "## Các bước tải lên và hẹn giờ trên web TikTok",
        "",
        "1. Mở trang tải lên TikTok trên trình duyệt (`https://www.tiktok.com/tiktokstudio/upload`).",
        "2. Tải từng file `.mp4` gốc trong `projects/<slug>/out/tiktok/<slug>.mp4` (không tải lại từ YouTube).",
        "3. Dán nội dung từ `caption.txt` (hoặc cột **Caption để copy** ở bảng trên).",
        "4. Nếu **Nhãn AI** ghi **BẮT BUỘC** (hoặc nên bật), mở *More options* và bật **AI-generated content**.",
        "5. Chọn **Schedule** theo cột **Ngày giờ đề xuất** (TikTok web cho phép hẹn trước từ **15 phút đến 10 ngày**).",
        "6. Sau khi lên lịch xong từng video, chạy `python studio.py tiktok-kit --mark-posted <slug>` để không chọn lại.",
        "",
    ]
    return "\n".join(lines)


def run_backlog(
    limit=7,
    start=None,
    time_str="19:00",
    tz_str="+07:00",
    per_day=1,
    dry_run=False,
    projects_dir=None,
    analytics_data=None,
    log=print,
):
    """Chạy --backlog: chọn tối đa `limit` video hợp lệ, đóng gói kit, ghi projects/TIKTOK_WEEK_<ngày>.md."""
    if per_day < 1 or per_day > MAX_PER_DAY:
        raise StudioError(f"Giới hạn an toàn TikTok: tối đa {MAX_PER_DAY} video/ngày (đang nhập {per_day}).")
    cands = select_backlog(projects_dir=projects_dir, analytics_data=analytics_data)
    start_date = parse_start_date(start, tz_str=tz_str)
    slots = build_slots(limit, start_date, time_str=time_str, tz_str=tz_str, per_day=per_day)

    accepted, blocked = [], []
    for c in cands:
        if len(accepted) >= limit:
            break
        sched = slots[len(accepted)]
        res = build_one(c["proj"], scheduled_at=sched, dry_run=dry_run, log=log)
        if res["ok"]:
            accepted.append(res)
        else:
            blocked.append(res)

    date_label = start_date.isoformat()
    md = render_week_md(accepted, date_label)
    week_path = os.path.join(projects_dir or PROJECTS, f"TIKTOK_WEEK_{date_label}.md")
    if not dry_run and accepted:
        save_text(week_path, md)
    return {
        "accepted": accepted,
        "blocked": blocked,
        "week_path": week_path,
        "markdown": md,
        "dry_run": dry_run,
    }


def mark_posted(proj):
    """Ghi posted_at (ISO UTC) vào projects/<slug>/out/tiktok/kit.json để lần sau không chọn lại."""
    kp = kit_path(proj)
    data = load_json(kp, {}) if os.path.isfile(kp) else {"slug": os.path.basename(os.path.abspath(proj))}
    data["posted_at"] = datetime.now(timezone.utc).isoformat()
    os.makedirs(os.path.dirname(kp), exist_ok=True)
    save_json(kp, data)
    return data
