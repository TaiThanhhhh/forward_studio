"""PHẦN S — Theme theo mùa (S1–S3, cờ `seasonal_theme`).

- S1/S2: đọc `config/seasons.json`, chọn tự động theo ngày đăng dự kiến (hoặc `--schedule`), hỗ trợ ghi đè
  `"season": "none" | "<id>"`. Bảo vệ shot hook (C01) nếu chủ đề không liên quan mùa; giữ nguyên màu nhấn
  chính `#F2A33A` và nền tối kênh. Ghi `season` vào `production.json` để `analytics --compare` đối chiếu.
- QA VÀNG: `season_contrast` (chữ & vật chính đủ tương phản) và `season_clutter` (trang trí ≤ 20% khung).
- S3: `render_season_preview(season_id)` → `qa/season/<id>.jpg` (film_day + night_stage + cover + outro)
  và bộ gợi ý `out/season_kit/<id>/` (banner + avatar, không tự đăng).
"""

import datetime
import os
import re
import zlib

import numpy as np
from PIL import Image, ImageDraw

from ..common import ROOT, load_json
from ..qa.types import Check

CFG_PATH = os.path.join(ROOT, "config", "seasons.json")


def enabled(sb=None, ms=None):
    if isinstance(sb, dict) and "seasonal_theme" in sb:
        return bool(sb.get("seasonal_theme"))
    if ms is None:
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    return bool((ms or {}).get("seasonal_theme", False))


def load_seasons():
    return load_json(CFG_PATH, {}) or {}


def get_season(season_id):
    for s in load_seasons().get("seasons") or []:
        if s.get("id") == season_id:
            return dict(s)
    return None


def _parse_date(val):
    if isinstance(val, datetime.datetime):
        return val.date()
    if isinstance(val, datetime.date):
        return val
    if not val:
        return datetime.date.today()
    s = str(val).strip()
    m_iso = re.match(r"^(\d{4})-(\d{2})-(\d{2})", s)
    if m_iso:
        return datetime.date(int(m_iso.group(1)), int(m_iso.group(2)), int(m_iso.group(3)))
    # Định dạng --schedule "DD/MM HH:MM"
    m_vn = re.match(r"^(\d{1,2})/(\d{1,2})(?:/(\d{4}))?", s)
    if m_vn:
        yr = int(m_vn.group(3)) if m_vn.group(3) else datetime.date.today().year
        return datetime.date(yr, int(m_vn.group(2)), int(m_vn.group(1)))
    return datetime.date.today()


def _nth_weekday(year, month, weekday, nth):
    """Ngày thứ `nth` của thứ `weekday` (0=Mon..6=Sun) trong tháng (vd Thanksgiving = thứ Năm thứ 4 tháng 11)."""
    first = datetime.date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + datetime.timedelta(days=offset + (nth - 1) * 7)


def _season_matches_date(season, d):
    rule = str(season.get("rule") or "fixed")
    if rule == "year_table":
        bounds = (season.get("dates") or {}).get(str(d.year))
        if not bounds or len(bounds) < 2:
            return False
        d0, d1 = _parse_date(bounds[0]), _parse_date(bounds[1])
        return d0 <= d <= d1
    if rule == "nth_weekday":
        center = _nth_weekday(d.year, int(season["month"]), int(season["weekday"]), int(season["nth"]))
        d0 = center - datetime.timedelta(days=int(season.get("window_before_days", 5)))
        d1 = center + datetime.timedelta(days=int(season.get("window_after_days", 2)))
        return d0 <= d <= d1
    # fixed MM-DD (hỗ trợ vắt qua giao thừa 12-29 .. 01-05)
    sm, sd = [int(x) for x in str(season["start"]).split("-")]
    em, ed = [int(x) for x in str(season["end"]).split("-")]
    md = (d.month, d.day)
    if (sm, sd) <= (em, ed):
        return (sm, sd) <= md <= (em, ed)
    return md >= (sm, sd) or md <= (em, ed)


def resolve_season(target_date=None, sb=None):
    """Chọn theme mùa theo ngày đăng hoặc ghi đè storyboard (`"season": "none" | "<id>"`)."""
    if isinstance(sb, dict) and "season" in sb:
        ov = str(sb.get("season") or "").strip().lower()
        if ov in ("none", "off", "false", ""):
            return None
        return get_season(ov)
    d = _parse_date(target_date)
    for s in load_seasons().get("seasons") or []:
        if _season_matches_date(s, d):
            return dict(s)
    return None


def _topic_is_seasonal(topic, season):
    blob = str(topic or "").lower()
    if not blob or not season:
        return False
    kws = set(re.findall(r"[a-z]{4,}", str(season.get("name", "")).lower()))
    for seed in season.get("topic_seeds") or []:
        for w in re.findall(r"[a-z]{5,}", str(seed).lower()):
            kws.add(w)
    kws -= {"actually", "really", "always", "every", "makes", "looks", "water", "light", "winter", "spring"}
    return any(w in blob for w in kws) or str(season.get("id", "")).replace("_", " ") in blob


def apply_season_to_storyboard(sb, target_date=None, ms=None):
    """S2: Áp theme mùa lên storyboard (bảo vệ hook nếu chủ đề không liên quan mùa; giữ nguyên #F2A33A)."""
    if not isinstance(sb, dict) or not enabled(sb, ms=ms):
        return sb
    season = resolve_season(target_date=target_date or sb.get("schedule_date"), sb=sb)
    if not season:
        return sb
    sb["season_resolved"] = season["id"]
    sb["season_meta"] = {
        "id": season["id"],
        "name": season["name"],
        "accent2": season["accent2"],
        "badge": season.get("badge", ""),
        "intensity": season.get("intensity", "subtle"),
        "sfx_sting": season.get("sfx_sting", "sparkle"),
        "music_mood": season.get("music_mood", ""),
    }
    is_seasonal_topic = _topic_is_seasonal(sb.get("topic"), season)
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    for idx, sh in enumerate(shots):
        # Không áp lên hook (C01) nếu chủ đề không liên quan mùa
        if idx == 0 and not is_seasonal_topic:
            continue
        code = sh.get("code")
        if not isinstance(code, dict):
            continue
        P = code.setdefault("params", {})
        P["season_theme"] = {
            "id": season["id"],
            "accent2": season["accent2"],
            "light_tint": season.get("light_tint", {}),
            "particles": season.get("particles", {}),
            "set_dressing": list(season.get("set_dressing") or [])[:2],
            "decor_area_share": 0.14 if season.get("intensity") == "medium" else 0.10,
        }
    outro = sb.setdefault("outro", {})
    if isinstance(outro, dict):
        outro["season_badge"] = season.get("badge", "")
        outro["season_accent2"] = season["accent2"]
    return sb


def _hex_rgb(h):
    s = str(h or "#808080").lstrip("#")
    if len(s) != 6:
        return (128, 128, 128)
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def check_season_contrast(season, bg_hex="#151B27", text_hex="#F2F4F8"):
    """QA VÀNG `season_contrast`: kiểm màu phụ mùa `accent2` và chữ vẫn đủ tương phản trên nền tối kênh."""
    if not season:
        return Check(id="season_contrast", label_vi="tương phản theme mùa (season_contrast)",
                     severity="green", value="không áp mùa", limit="tỉ lệ tương phản ≥ 3.5", ok=True)

    def _rel_l(rgb):
        lin = []
        for c in rgb:
            v = c / 255.0
            lin.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]

    lb = _rel_l(_hex_rgb(bg_hex))
    la = _rel_l(_hex_rgb(season.get("accent2", "#9FB4FF")))
    lt = _rel_l(_hex_rgb(text_hex))
    ra = (max(lb, la) + 0.05) / (min(lb, la) + 0.05)
    rt = (max(lb, lt) + 0.05) / (min(lb, lt) + 0.05)
    ok = ra >= 3.2 and rt >= 7.0
    return Check(
        id="season_contrast",
        label_vi="tương phản theme mùa (season_contrast)",
        severity="green" if ok else "yellow",
        value=f"accent2={ra:.1f}:1 · chữ={rt:.1f}:1 ({season.get('id')})",
        limit="accent2 ≥ 3.2:1, chữ ≥ 7.0:1",
        ok=ok,
    )


def check_season_clutter(sb, max_share=None):
    """QA VÀNG `season_clutter`: trang trí theo mùa không vượt 20% diện tích khung."""
    lim = float(max_share if max_share is not None else load_seasons().get("max_decor_area_share", 0.20))
    bad = []
    for sh in (sb or {}).get("shots") or []:
        if not isinstance(sh, dict):
            continue
        st = ((sh.get("code") or {}).get("params") or {}).get("season_theme")
        if isinstance(st, dict) and float(st.get("decor_area_share", 0.0)) > lim:
            bad.append(f"{sh.get('id', '?')} ({float(st['decor_area_share']) * 100:.0f}%)")
    ok = not bad
    return Check(
        id="season_clutter",
        label_vi="mật độ trang trí mùa (season_clutter)",
        severity="green" if ok else "yellow",
        value="đạt" if ok else f"vượt ngưỡng: {', '.join(bad[:4])}",
        limit=f"≤ {lim * 100:.0f}% diện tích khung",
        ok=ok,
    )


def render_season_preview(season_id, *, qa_dir=None, kit_dir=None):
    """PHẦN S3 — `studio.py season preview <id>`:
    Xuất `qa/season/<id>.jpg` (4 ô: film_day, night_stage, cover 9:16, outro) và `out/season_kit/<id>/` (banner + avatar).
    """
    s = get_season(season_id)
    if not s:
        avail = ", ".join(x["id"] for x in load_seasons().get("seasons") or [])
        raise ValueError(f"Không có mùa '{season_id}'. Có sẵn: {avail}")

    q_dir = qa_dir or os.path.join(ROOT, "qa", "season")
    k_dir = kit_dir or os.path.join(ROOT, "out", "season_kit", season_id)
    os.makedirs(q_dir, exist_ok=True)
    os.makedirs(k_dir, exist_ok=True)

    acc1 = _hex_rgb("#F2A33A")
    acc2 = _hex_rgb(s["accent2"])
    bg_dark = _hex_rgb("#151B27")
    day_bg = _hex_rgb((s.get("light_tint") or {}).get("film_day", "#E4ECF6"))
    night_bg = _hex_rgb("#121826")
    ink = (242, 244, 248)

    # Bảng 2×2 (1080×1920): film_day | night_stage / cover 9:16 | outro
    tw, th = 540, 960
    sheet = Image.new("RGB", (tw * 2, th * 2), (10, 12, 18))
    panels = [
        ("FILM_DAY", day_bg, (28, 36, 50), 0, 0),
        ("NIGHT_STAGE", night_bg, ink, tw, 0),
        ("COVER 9:16", bg_dark, ink, 0, th),
        ("OUTRO + BADGE", bg_dark, ink, tw, th),
    ]
    dr = ImageDraw.Draw(sheet)
    rng = np.random.default_rng(zlib.crc32(str(season_id).encode()) % 10000)

    for title, bgc, _fgc, ox, oy in panels:
        dr.rectangle([ox + 8, oy + 8, ox + tw - 8, oy + th - 8], fill=bgc, outline=acc2, width=4)
        # Vẽ hạt mùa mật độ thấp (S1) ở nền
        for _ in range(28):
            px = int(ox + 24 + rng.random() * (tw - 48))
            py = int(oy + 24 + rng.random() * (th - 48))
            rr = int(3 + rng.random() * 5)
            dr.ellipse([px - rr, py - rr, px + rr, py + rr], fill=acc2)
        # Vật chính ở giữa luôn giữ màu nhấn kênh #F2A33A
        dr.ellipse([ox + tw // 2 - 90, oy + th // 2 - 90, ox + tw // 2 + 90, oy + th // 2 + 90],
                   fill=acc1, outline=(12, 16, 24), width=5)
        # Header nhãn ô + badge mùa
        dr.rectangle([ox + 28, oy + 32, ox + tw - 28, oy + 96], fill=(12, 16, 26), outline=acc1, width=2)
        dr.text((ox + 48, oy + 54), f"{s['name'].upper()} · {title}", fill=ink)
        dr.rectangle([ox + 80, oy + th - 120, ox + tw - 80, oy + th - 56], fill=acc2)
        dr.text((ox + 110, oy + th - 96), f"forward.  |  {s.get('badge', season_id.upper())}", fill=(12, 16, 24))

    preview_path = os.path.join(q_dir, f"{season_id}.jpg")
    sheet.save(preview_path, quality=92)

    # Bộ nhận diện gợi ý out/season_kit/<id>/ (banner 2560×1440 + avatar 800×800 — không tự đăng)
    banner = Image.new("RGB", (2560, 1440), bg_dark)
    bd = ImageDraw.Draw(banner)
    bd.rectangle([0, 620, 2560, 820], fill=(22, 30, 46))
    bd.rectangle([680, 560, 1880, 880], outline=acc2, width=6)
    bd.ellipse([760, 640, 920, 800], fill=acc1)
    bd.text((970, 680), f"forward.   //   {s['name'].upper()} ({s.get('badge', '')})", fill=ink)
    banner_path = os.path.join(k_dir, "banner.jpg")
    banner.save(banner_path, quality=92)

    avatar = Image.new("RGB", (800, 800), bg_dark)
    ad = ImageDraw.Draw(avatar)
    ad.ellipse([48, 48, 752, 752], outline=acc2, width=18)
    ad.ellipse([230, 230, 570, 570], fill=acc1)
    ad.text((310, 640), s.get("badge", season_id.upper())[:16], fill=ink)
    avatar_path = os.path.join(k_dir, "avatar.jpg")
    avatar.save(avatar_path, quality=92)

    return {"season": season_id, "preview": preview_path, "banner": banner_path, "avatar": avatar_path}
