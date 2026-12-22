"""Auto-captions word-level karaoke burn-in dùng thẳng mốc từng từ của ElevenLabs.

Preset (`PRESETS`):
  - studio_clean  : thẩm mỹ documentary/explainer người lớn (Vox · Fern · Johnny Harris · Cleo Abram) —
                    Inter-Bold / BeVietnamPro-SemiBold cỡ gọn 48px, chữ thường tự nhiên, nền pill kính mờ tối,
                    từ đang đọc sáng ấm (#F5D547) với micro-pop mượt 1.04×, không viền đen dày kiểu meme
  - capcut_pop    : chữ to đậm viền đen + bóng, từ đang đọc phóng nảy (spring 1.16×) và sáng vàng nổi bật
  - capcut_pill   : từ đang đọc nằm trong viên thuốc (pill) bo tròn màu accent + nảy nhẹ
  - capcut_box    : hộp đen bo tròn gọn kiểu ammedia9192 / CapCut banner, từ đang đọc đổi màu nhấn
  - minimal_key   : PHẦN M6 (look minimal-studio) — chữ trắng cỡ vừa, không nền, không viền, chỉ MỘT từ khoá của cụm
                    lên màu nhấn; cả cụm hiện cùng lúc, không nảy
  - vox_highlight : dải bút dạ quang vàng Vox (#F5D547) quẹt mượt dưới từ đang đọc
  - off           : tắt burn-in (chỉ xuất file .srt như cũ)

Mặc định đọc từ `config/channel.json → captions` và `layout_grid.captions`, cho phép ghi đè trong
`storyboard.json` (`"captions": "<preset>"`) hoặc cờ CLI `--captions <preset>`.
"""
import math
import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .. import lang, textstyle
from ..common import ASSETS_DIR, W, channel

PRESETS = (
    "studio_clean", "detail_pop", "capcut_pop", "capcut_pill", "capcut_box", "vox_highlight", "punch_center", "minimal_key",
    "off",
)
FONTS_DIR = os.path.join(ASSETS_DIR, "fonts")


def needs_caption_scrim(img, box, text_rgb=(242, 244, 248), min_ratio=4.5):
    """PHẦN T7: kiểm độ tương phản WCAG giữa chữ và vùng nền ngay sau phụ đề; thiếu → trả (True, ratio)."""
    x0, y0, x1, y1 = [int(v) for v in box]
    iw, ih = img.size
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(iw, x1), min(ih, y1)
    if x1 <= x0 + 2 or y1 <= y0 + 2:
        return False, 21.0
    crop = np.asarray(img.crop((x0, y0, x1, y1)).convert("RGB"), dtype=np.float32) / 255.0
    bg_l = float((0.2126 * crop[..., 0] + 0.7152 * crop[..., 1] + 0.0722 * crop[..., 2]).mean())
    fg_l = (0.2126 * text_rgb[0] + 0.7152 * text_rgb[1] + 0.0722 * text_rgb[2]) / 255.0
    hi, lo = max(bg_l, fg_l), min(bg_l, fg_l)
    ratio = (hi + 0.05) / (lo + 0.05)
    return (ratio < float(min_ratio)), round(float(ratio), 2)

_SUPPRESS_LAYOUTS = frozenset({"flip", "quote", "kinetic", "left", "center", "stamp", "reveal", ""})
_FONT_CACHE = {}


def _pick_font(candidates, fallback="BeVietnamPro-Black.ttf"):
    for fn in candidates:
        if fn and os.path.exists(os.path.join(FONTS_DIR, fn)):
            return fn
    return fallback


def _load_font(filename, size):
    key = (filename, int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    p = os.path.join(FONTS_DIR, filename)
    if not os.path.exists(p):
        p = os.path.join(FONTS_DIR, _pick_font(("BeVietnamPro-SemiBold.ttf", "BeVietnamPro-Black.ttf")))
    f = ImageFont.truetype(p, int(size))
    _FONT_CACHE[key] = f
    return f


def _hex_rgb(h, fallback=(255, 230, 0)):
    s = str(h or "").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return fallback
    try:
        return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return fallback


def _luma(rgb):
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def should_suppress(shot):
    """True nếu shot đã là thẻ toàn chữ lớn (fact/title) — tự ẩn phụ đề burn-in để không lặp câu 2 lần."""
    if not isinstance(shot, dict):
        return False
    if shot.get("captions") is False:
        return True
    if shot.get("captions") is True:
        return False
    code = shot.get("code") or {}
    if not isinstance(code, dict):
        return False
    scene = str(code.get("scene") or "").strip().lower()
    beat = str(shot.get("beat") or "").strip().lower()
    params = code.get("params") or {}
    layout = str(params.get("layout") or "").strip().lower() if isinstance(params, dict) else ""
    if beat == "twist" and scene == "fact":
        return True
    if scene in ("fact", "title") and layout in _SUPPRESS_LAYOUTS:
        return True
    return False


def resolve_preset(sb=None, override=None, style=None):
    """Chọn preset hoạt động: CLI override > storyboard.captions > style.captions > channel.json."""
    cfg = channel().get("captions") or {}
    default_on = cfg.get("enabled", True)
    default_preset = cfg.get("preset", "studio_clean") if default_on else "off"
    for cand in (override, (sb or {}).get("captions")):
        if cand is False:
            return "off"
        if cand is True:
            return default_preset if default_preset != "off" else "studio_clean"
        if isinstance(cand, str) and cand in PRESETS:
            return cand
    if style:
        st = textstyle.load_style(style)
        sc = st.get("captions")
        if isinstance(sc, str) and sc in PRESETS:
            return sc
    return default_preset if default_preset in PRESETS else "off"


def build_chunks(vo, max_words=3, max_chars=22, min_words=2, slack=1):
    """Nhóm các từ trong vo['lines'] thành từng cụm gọn, giữ nguyên mốc start/end."""
    if not vo or not vo.get("lines"):
        return []
    chunks = []
    for ln in vo["lines"]:
        words = [{"w": str(w["w"]).strip(), "start": float(w["start"]), "end": float(w["end"])}
                 for w in (ln.get("words") or []) if str(w.get("w") or "").strip()]
        raw_chunks = lang.phrase_chunks(words, max_words, max_chars, min_words=min_words, slack=slack,
                                        stop_merge=False, min_sec=0.4 if min_words > 1 else 0.0)
        if slack == 0:
            # C5 punch_center: ép chặt tối đa max_words (2 từ) và max_chars (14 ký tự) sau phrase_chunks
            for rc in raw_chunks:
                buf = []
                for w in rc:
                    cand = buf + [w]
                    if buf and (len(cand) > max_words or len(" ".join(x["w"] for x in cand)) > max_chars):
                        chunks.append(buf)
                        buf = [w]
                    else:
                        buf = cand
                if buf:
                    chunks.append(buf)
        else:
            chunks.extend(raw_chunks)
    out = []
    for i, c in enumerate(chunks):
        t0 = c[0]["start"]
        nxt_t0 = chunks[i + 1][0]["start"] if i + 1 < len(chunks) else c[-1]["end"] + 0.35
        t1 = min(c[-1]["end"] + 0.18, max(c[-1]["end"], nxt_t0 - 0.02))
        out.append({"start": t0, "end": t1, "words": c})
    return out


from lib import motion as _M  # noqa: E402


def _caption_spring(age_s, dur=0.14):
    """Đường nảy ngắn 0 → 1 có overshoot nhẹ (~1.16) cho từ vừa bật lên."""
    if age_s <= 0:
        return 0.0
    if age_s >= dur:
        return 1.0
    return _M.spring(age_s / dur, freq=8.5 / (2.0 * math.pi), damp=7.0)


def _caption_ease_out(age_s, dur=0.12):
    """Đường trượt mượt 0 → 1 không overshoot (micro-pop tinh tế cho studio_clean)."""
    if age_s <= 0:
        return 0.0
    if age_s >= dur:
        return 1.0
    return _M.ease_out(age_s / dur)


class Layer:
    """Lớp vẽ auto-captions từng frame trên ảnh RGB PIL 1080×1920."""

    def __init__(self, vo, preset="studio_clean", style=None, sb=None):
        self.preset = preset if preset in PRESETS else "off"
        cfg = channel().get("captions") or {}
        if self.preset == "punch_center":
            max_w, max_c = 2, 14
            self.chunks = build_chunks(vo, max_words=max_w, max_chars=max_c, min_words=1, slack=0)
        elif self.preset == "minimal_key":
            self.chunks = build_chunks(vo, max_words=4, max_chars=24, min_words=1, slack=0)
        elif self.preset == "detail_pop":
            # PHẦN T7: cụm 1–3 từ cho nền nhiều chi tiết (detail_dark & detail_bright)
            self.chunks = build_chunks(vo, max_words=3, max_chars=20, min_words=1, slack=0)
        else:
            def_w = 4 if self.preset in ("studio_clean", "capcut_box") else 3
            def_c = 26 if self.preset == "studio_clean" else (28 if self.preset == "capcut_box" else 22)
            max_w = int(cfg.get("max_words", def_w))
            max_c = int(cfg.get("max_chars", def_c))
            self.chunks = [] if self.preset == "off" else build_chunks(vo, max_words=max_w, max_chars=max_c)
        self.style = style
        self.st = textstyle.load_style(style) if style else {}
        self.upper = self.preset in ("capcut_pop", "capcut_pill", "punch_center")
        self.sb = sb if isinstance(sb, dict) else {}
        qa_arc = (self.sb.get("question_arc") or {}) if isinstance(self.sb.get("question_arc"), dict) else {}
        self._answer_shot = str(qa_arc.get("answer_shot") or "").strip()
        self._shot_order = {
            s.get("id"): i for i, s in enumerate(self.sb.get("shots") or []) if isinstance(s, dict) and s.get("id")
        }
        kws = set()
        for kw in qa_arc.get("answer_keywords") or []:
            for tok in re.findall(r"[a-z0-9]+", str(kw).lower()):
                if len(tok) > 1:
                    kws.add(tok)
        clue = qa_arc.get("clue")
        if isinstance(clue, dict) and clue.get("prop"):
            raw_c = str(clue["prop"]).replace("obj:", "").replace("char:", "").replace("_", " ").lower()
            for tok in re.findall(r"[a-z0-9]+", raw_c):
                if len(tok) > 1:
                    kws.add(tok)
        self._punch_keywords = kws
        self.suppress_on_text_beats = bool(cfg.get("suppress_on_text_beats", True))
        self.smart_nudge = bool(cfg.get("smart_nudge", True))

        # Zone C từ channel.json → layout_grid.captions (mặc định [1340, 1460], tâm cy = 1395)
        grid_cap = (channel().get("layout_grid") or {}).get("captions")
        if isinstance(grid_cap, (list, tuple)) and len(grid_cap) >= 2:
            lo_c, hi_c = int(grid_cap[0]), int(grid_cap[1])
        else:
            lo_c, hi_c = 1340, 1460
        self.zone_c = (max(1330, lo_c - 10), min(1455, hi_c))
        band = (channel().get("safe_zone") or {}).get("caption_band") or [1150, 1450]
        if cfg.get("y") is not None:
            self.cy = int(cfg["y"])
        elif self.preset in ("studio_clean", "minimal_key"):
            self.cy = 1395
        else:
            self.cy = int(band[1] - 40)

        # font & cỡ chữ theo preset
        if cfg.get("font"):
            self.font_file = cfg["font"]
        elif self.preset == "studio_clean":
            cands = (
                ("BeVietnamPro-SemiBold.ttf", "BeVietnamPro-Bold.ttf", "Inter-Bold.otf")
                if lang.language() == "vi"
                else ("Inter-Bold.otf", "BeVietnamPro-SemiBold.ttf", "BeVietnamPro-Bold.ttf")
            )
            self.font_file = _pick_font(cands)
        elif self.preset == "minimal_key":
            self.font_file = _pick_font(("Inter-Bold.otf", "BeVietnamPro-Bold.ttf"))
        elif self.preset == "vox_highlight":
            self.font_file = "Caladea-Bold.ttf"
        else:
            self.font_file = "BeVietnamPro-Black.ttf"

        if cfg.get("size") and self.preset != "punch_center":
            self.base_px = int(cfg["size"])
        elif self.preset == "punch_center":
            self.base_px = 76
        elif self.preset == "minimal_key":
            self.base_px = 60
        elif self.preset == "studio_clean":
            self.base_px = 48
        elif self.preset == "capcut_box":
            self.base_px = 56
        else:
            self.base_px = 68

        # bảng màu theo preset + style
        pal = (self.st.get("html") or {}).get("palette") or self.st.get("palette") or {}
        if self.preset == "punch_center":
            self.hi_rgb = (242, 163, 58)   # #F2A33A từ answer_shot
            self.pre_hi_rgb = (159, 180, 255)  # #9FB4FF trước answer_shot
            self.ink_rgb = (242, 244, 248)  # #F2F4F8
            self.dim_rgb = self.ink_rgb
        elif self.preset in ("detail_pop", "minimal_key"):
            self.hi_rgb = (242, 163, 58)   # #F2A33A vàng accent kênh
            self.ink_rgb = (242, 244, 248)  # #F2F4F8 trắng đậm
            self.dim_rgb = self.ink_rgb
        elif self.preset == "studio_clean":
            self.hi_rgb = _hex_rgb(cfg.get("highlight") or "#F5D547", (245, 213, 71))
            self.ink_rgb = (255, 255, 255)
            self.dim_rgb = (200, 205, 214)  # #C8CDD6 (vẽ ở 82% alpha)
        elif self.preset == "vox_highlight":
            self.hi_rgb = (245, 213, 71)
            self.ink_rgb = (246, 243, 236)
            self.dim_rgb = self.ink_rgb
        else:
            self.hi_rgb = _hex_rgb(
                cfg.get("highlight") or (pal.get("c") if self.preset == "capcut_pop" else pal.get("a")) or "#FFE600",
                (255, 230, 0),
            )
            if _luma(self.hi_rgb) < 110 and self.preset == "capcut_pop":
                self.hi_rgb = (255, 230, 0)
            self.ink_rgb = (255, 255, 255)
            self.dim_rgb = self.ink_rgb
        self.pill_rgb = _hex_rgb(cfg.get("pill") or pal.get("a") or "#1849F7", (24, 73, 247))
        self._nudge_cache = {}
        self.last_draw_info = None
        # story_film (S5): bản đồ hộp bao vật chính (vidlib/render/subject_map.py) — None = hành vi cũ
        self.subject_map = None
        self.subject_report = {}

    def subject_overlap_report(self):
        """{chunk_idx: {band, overlap, dur}} → tỉ lệ thời lượng phụ đề đè vật chính (cho QA caption_over_subject)."""
        tot = sum(v["dur"] for v in self.subject_report.values()) or 0.0
        bad = sum(v["dur"] for v in self.subject_report.values() if v["overlap"] > 0.12)
        top = sum(v["dur"] for v in self.subject_report.values() if v["band"] == "top")
        return {"caption_sec": round(tot, 2), "over_subject_sec": round(bad, 2),
                "over_subject_share": round(bad / tot, 4) if tot else 0.0, "top_band_sec": round(top, 2),
                "chunks": {str(k): v for k, v in sorted(self.subject_report.items())}}

    def _active_chunk_with_idx(self, t_abs):
        for idx, ch in enumerate(self.chunks):
            if ch["start"] <= t_abs <= ch["end"]:
                return idx, ch
        return None, None

    def _active_chunk(self, t_abs):
        _, ch = self._active_chunk_with_idx(t_abs)
        return ch

    def _choose_cy(self, img, chunk_idx, shot_id=None):
        """Zone C Smart Vertical Nudge (và dải 50–60% cho punch_center né hộp bao vật chính, rơi về y=1395)."""
        iw, ih = img.size
        if self.subject_map and chunk_idx is not None and self.preset != "punch_center" and ih == 1920:
            from .subject_map import BANDS  # noqa: PLC0415
            ch = self.chunks[chunk_idx]
            band = self.subject_map.band(ch["start"], ch["end"])
            if chunk_idx not in self.subject_report:
                self.subject_report[chunk_idx] = {
                    "band": band, "overlap": round(self.subject_map.overlap_share(ch["start"], ch["end"], band), 4),
                    "dur": round(float(ch["end"]) - float(ch["start"]), 3)}
            if band == "top":
                return BANDS["top"]["cap"], 0.0
        if self.preset == "punch_center":
            cands = [int(round(ih * 0.55)), int(round(ih * 0.50)), int(round(ih * 0.60))]
            fallback_y = min(ih - 60, int(round(1395 * (ih / 1920.0))))
            half_h = max(24, int(round(44 * (ih / 1920.0))))
            x0, x1 = max(0, int(iw * 0.16)), min(iw, int(iw * 0.84))
            gray = np.asarray(img.convert("L"), dtype=np.float32)

            def _band_busy(cy_v):
                r0, r1 = max(0, cy_v - half_h), min(ih, cy_v + half_h)
                b = gray[r0:r1, x0:x1]
                if b.size == 0:
                    return 0.0
                gx = float(np.abs(b[:, 1:] - b[:, :-1]).mean()) if b.shape[1] > 1 else 0.0
                gy = float(np.abs(b[1:, :] - b[:-1, :]).mean()) if b.shape[0] > 1 else 0.0
                return 0.45 * float(b.mean()) + 2.2 * (gx + gy)

            scored = [(c, _band_busy(c)) for c in cands]
            best_c, best_sc = min(scored, key=lambda x: x[1])
            if best_sc > 85.0:
                return fallback_y, best_sc
            return best_c, best_sc
        lo, hi = self.zone_c
        cy_base = max(lo, min(hi, int(self.cy)))
        if not self.smart_nudge:
            return cy_base, 0.0
        iw, ih = img.size
        if ih < hi + 40 or iw < 200:
            return cy_base, 0.0

        cands = []
        for cand in (cy_base, max(lo, min(hi, cy_base + 45)), max(lo, min(hi, cy_base - 40))):
            if cand not in cands:
                cands.append(cand)

        half_h = 34
        y0 = max(0, min(cands) - half_h)
        y1 = min(ih, max(cands) + half_h)
        x0 = max(0, int(iw * 0.13))
        x1 = min(iw, int(iw * 0.87))
        if y1 - y0 < 8 or x1 - x0 < 16:
            return cy_base, 0.0

        crop_h = y1 - y0
        ds_w = 120
        ds_h = max(12, crop_h // 4)
        gray = np.asarray(
            img.crop((x0, y0, x1, y1)).convert("L").resize((ds_w, ds_h), Image.BILINEAR),
            dtype=np.float32,
        )
        scale_y = ds_h / float(crop_h)

        def score_at(c):
            r0 = max(0, min(ds_h - 2, int(round((c - half_h - y0) * scale_y))))
            r1 = max(r0 + 2, min(ds_h, int(round((c + half_h - y0) * scale_y))))
            band = gray[r0:r1, :]
            luma = float(band.mean())
            gx = float(np.abs(band[:, 1:] - band[:, :-1]).mean()) if band.shape[1] > 1 else 0.0
            gy = float(np.abs(band[1:, :] - band[:-1, :]).mean()) if band.shape[0] > 1 else 0.0
            return 0.55 * luma + 1.8 * (gx + gy)

        key = (chunk_idx, shot_id)
        cached = self._nudge_cache.get(key)
        if cached is not None:
            c_cy, c_score = cached
            cur_score = score_at(c_cy)
            if abs(cur_score - c_score) <= 28.0:
                return c_cy, cur_score

        scores = [(c, score_at(c)) for c in cands]
        base_score = scores[0][1]
        best_cy, best_score = min(scores, key=lambda item: item[1])
        if base_score <= 18.0 or best_score + 10.0 >= base_score:
            chosen_cy, chosen_score = cy_base, base_score
        else:
            chosen_cy, chosen_score = best_cy, best_score
        self._nudge_cache[key] = (chosen_cy, chosen_score)
        return chosen_cy, chosen_score

    def _key_word(self, labels):
        """M6: chỉ số từ khoá DUY NHẤT của cụm (số > từ khoá đáp án); không có → −1 (cả cụm trắng)."""
        clean = [re.sub(r"[^a-z0-9]", "", s.lower()) for s in labels]
        nums = [i for i, s in enumerate(labels) if re.search(r"\d", s)]
        keys = [i for i, c in enumerate(clean) if len(c) > 2 and c in self._punch_keywords]
        return (nums or keys or [-1])[0]

    def draw(self, img, t_abs, shot=None):
        if self.preset == "off" or not self.chunks:
            self.last_draw_info = None
            return img
        if self.suppress_on_text_beats and should_suppress(shot):
            self.last_draw_info = {"suppressed": True, "preset": self.preset}
            return img
        chunk_idx, ch = self._active_chunk_with_idx(t_abs)
        if not ch:
            self.last_draw_info = None
            return img

        words = ch["words"]
        labels = [w["w"].upper() if self.upper else w["w"] for w in words]
        # xác định từ đang đọc (giữ từ gần nhất đã bắt đầu)
        active_i = 0
        for i, w in enumerate(words):
            if t_abs >= w["start"] - 0.02:
                active_i = i
        age_chunk = max(0.0, t_abs - ch["start"])
        age_word = max(0.0, t_abs - words[active_i]["start"])

        is_key = self.preset == "minimal_key"
        is_studio = self.preset == "studio_clean" or is_key       # cùng cách canh chân chữ, không viền
        key_i = self._key_word(labels) if is_key else -1
        is_punch = self.preset == "punch_center"
        if is_punch:
            # C5: vào bằng phóng 1.15 → 1.0 trong 3 frame (0.10s ở 30fps) bằng lib/motion
            e3 = _caption_ease_out(age_chunk, 0.10)
            chunk_pop = 1.15 - 0.15 * e3
            scales = [chunk_pop for _ in range(len(labels))]
        elif is_studio:
            chunk_pop = 0.985 + 0.015 * _caption_ease_out(age_chunk, 0.10)
            scales = [
                ((1.0 + 0.04 * _caption_ease_out(age_word, 0.12)) if i == active_i and not is_key else 1.0) * chunk_pop
                for i in range(len(labels))
            ]
        else:
            chunk_pop = 0.90 + 0.10 * _caption_spring(age_chunk, 0.12)
            scales = [
                ((1.0 + 0.14 * _caption_spring(age_word, 0.14)) if i == active_i else 1.0) * chunk_pop
                for i in range(len(labels))
            ]

        # tự co cỡ chữ nếu cụm hơi dài so với chiều rộng an toàn (studio_clean né cột icon phải x=940)
        max_w = 740 if is_studio else W - 180
        min_px = 34 if is_studio else 38
        gap_ratio = 0.30 if is_studio else 0.42
        measure_stroke = 10 if is_punch else (0 if self.preset in ("studio_clean", "capcut_box", "minimal_key") else 7)
        px = self.base_px
        tmp_d = ImageDraw.Draw(img)
        while px > min_px:
            gap = int(px * gap_ratio)
            ws = [
                tmp_d.textbbox(
                    (0, 0),
                    s,
                    font=_load_font(self.font_file, max(24, int(round(px * scales[i])))),
                    stroke_width=measure_stroke,
                )[2]
                for i, s in enumerate(labels)
            ]
            total_w = sum(ws) + gap * max(0, len(ws) - 1)
            if total_w <= max_w:
                break
            px -= 4

        gap = int(px * gap_ratio)
        fonts = [_load_font(self.font_file, max(24, int(round(px * scales[i])))) for i in range(len(labels))]
        boxes = [tmp_d.textbbox((0, 0), s, font=fonts[i], stroke_width=measure_stroke) for i, s in enumerate(labels)]
        ws = [b[2] - b[0] for b in boxes]
        if is_studio:
            ref_base = tmp_d.textbbox((0, 0), "Hg", font=_load_font(self.font_file, px), stroke_width=0)
            h_line = max(ref_base[3] - ref_base[1], px)
        else:
            h_line = max((b[3] - b[1] for b in boxes), default=px)
        total_w = sum(ws) + gap * max(0, len(ws) - 1)

        shot_id = shot.get("id") if isinstance(shot, dict) else None
        cy, bg_activity = self._choose_cy(img, chunk_idx, shot_id=shot_id)
        iw, ih = img.size
        ov = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        x = (iw - total_w) / 2.0
        pill_box = (int(x), int(cy - h_line / 2), int(x + total_w), int(cy + h_line / 2))

        if is_key:
            pass                                                  # M6: không hộp nền, chỉ bóng mềm dưới chữ
        elif is_studio:
            pad_x, pad_y = 26, 14
            bx0 = int(x - pad_x)
            by0 = int(cy - h_line / 2 - pad_y)
            bx1 = int(x + total_w + pad_x)
            by1 = int(cy + h_line / 2 + pad_y)
            pill_box = (bx0, by0, bx1, by1)
            # nền kính mờ tối gọn (0.72 alpha = 184), tự đậm nhẹ nếu nền dưới nhiều chi tiết/sáng
            pill_a = 184 if bg_activity <= 28.0 else min(226, int(184 + (bg_activity - 28.0) * 0.8))
            d.rounded_rectangle([bx0, by0 + 3, bx1, by1 + 3], radius=14, fill=(0, 0, 0, 64))
            d.rounded_rectangle(
                [bx0, by0, bx1, by1],
                radius=14,
                fill=(10, 12, 16, pill_a),
                outline=(255, 255, 255, 23),
                width=1,
            )
        elif self.preset == "detail_pop":
            # PHẦN T7: kiểm độ tương phản chữ với nền ngay sau chữ; thiếu → tự thêm dải tối mờ
            pad_x, pad_y = 26, 14
            bx0 = max(0, int(x - pad_x))
            by0 = max(0, int(cy - h_line / 2 - pad_y))
            bx1 = min(img.size[0], int(x + total_w + pad_x))
            by1 = min(img.size[1], int(cy + h_line / 2 + pad_y))
            need_scrim, _cr = needs_caption_scrim(img, (bx0, by0, bx1, by1), self.ink_rgb)
            if need_scrim:
                pill_box = (bx0, by0, bx1, by1)
                d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(10, 14, 22, 164))
        elif self.preset == "capcut_box":
            pad_x, pad_y = 32, 18
            bx0 = int(x - pad_x)
            by0 = int(cy - h_line / 2 - pad_y)
            bx1 = int(x + total_w + pad_x)
            by1 = int(cy + h_line / 2 + pad_y)
            pill_box = (bx0, by0, bx1, by1)
            d.rounded_rectangle([bx0, by0 + 5, bx1, by1 + 5], radius=18, fill=(0, 0, 0, 120))
            d.rounded_rectangle(
                [bx0, by0, bx1, by1],
                radius=18,
                fill=(12, 14, 18, 232),
                outline=(255, 255, 255, 45),
                width=2,
            )

        for i, s in enumerate(labels):
            w_i = ws[i]
            cx_i = x + w_i / 2.0
            is_act = i == active_i
            f_use = fonts[i]
            bb = d.textbbox((0, 0), s, font=f_use, stroke_width=0)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            tx = cx_i - tw / 2.0 - bb[0]
            if is_studio:
                # giữ đúng baseline chữ giữa mọi từ (tránh nhấp nhô giữa từ có/không có ascender/descender)
                ref = d.textbbox((0, 0), "Hg", font=f_use, stroke_width=0)
                ty = cy - (ref[3] - ref[1]) / 2.0 - ref[1]
                fill_col = (*self.hi_rgb, 255) if (i == key_i if is_key else is_act) else (
                    (*self.ink_rgb, 255) if is_key else (*self.dim_rgb, 209))
                if is_key:
                    for dy, al in ((2, 120), (5, 70)):
                        d.text((tx, ty + dy), s, font=f_use, fill=(0, 0, 0, al))
                d.text((tx, ty), s, font=f_use, fill=fill_col)
            else:
                ty = cy - th / 2.0 - bb[1]
                if self.preset == "capcut_pill" and is_act:
                    px0 = int(cx_i - tw / 2.0 - 18)
                    py0 = int(cy - th / 2.0 - 12)
                    px1 = int(cx_i + tw / 2.0 + 18)
                    py1 = int(cy + th / 2.0 + 14)
                    d.rounded_rectangle([px0, py0 + 4, px1, py1 + 4], radius=16, fill=(0, 0, 0, 130))
                    d.rounded_rectangle([px0, py0, px1, py1], radius=16, fill=(*self.pill_rgb, 245))
                    fill_col = (14, 16, 20, 255) if _luma(self.pill_rgb) > 165 else (255, 255, 255, 255)
                    d.text((tx, ty), s, font=f_use, fill=fill_col)
                elif self.preset == "vox_highlight" and is_act:
                    # bút dạ quang vàng quẹt ngang từ trái sang phải theo tiến độ đọc từ
                    wdur = max(0.12, words[i]["end"] - words[i]["start"])
                    prog = min(1.0, max(0.15, (t_abs - words[i]["start"]) / (wdur * 0.75)))
                    hx0 = int(cx_i - tw / 2.0 - 12)
                    hx1 = int(hx0 + (tw + 24) * prog)
                    hy0 = int(cy - th / 2.0 - 8)
                    hy1 = int(cy + th / 2.0 + 12)
                    d.rounded_rectangle([hx0, hy0, max(hx0 + 8, hx1), hy1], radius=6, fill=(*self.hi_rgb, 240))
                    d.text((tx, ty), s, font=f_use, fill=(14, 16, 20, 255))
                else:
                    stroke_w = 10 if is_punch else (0 if self.preset == "capcut_box" else 7)
                    if is_punch:
                        clean_w = re.sub(r"[^a-z0-9]", "", s.lower())
                        is_special = bool(re.search(r"\d", s)) or (clean_w in self._punch_keywords)
                        ans_idx = self._shot_order.get(self._answer_shot, -1) if self._answer_shot else -1
                        cur_idx = self._shot_order.get(shot_id, -1) if shot_id else -1
                        at_or_after_ans = bool(ans_idx != -1 and cur_idx != -1 and cur_idx >= ans_idx)
                        if is_special:
                            col_rgb = self.hi_rgb if at_or_after_ans else self.pre_hi_rgb
                        else:
                            col_rgb = self.ink_rgb
                        fill_col = (*col_rgb, 255)
                    else:
                        fill_col = (*self.hi_rgb, 255) if is_act else (*self.ink_rgb, 255)
                    if stroke_w:
                        # bóng mềm đáy để nổi trên cả nền sáng 3D lẫn nền tối
                        d.text(
                            (tx, ty + 6),
                            s,
                            font=f_use,
                            fill=(0, 0, 0, 175),
                            stroke_width=stroke_w + 2,
                            stroke_fill=(0, 0, 0, 175),
                        )
                    d.text((tx, ty), s, font=f_use, fill=fill_col, stroke_width=stroke_w, stroke_fill=(0, 0, 0, 255))
            x += w_i + gap

        self.last_draw_info = {
            "suppressed": False,
            "preset": self.preset,
            "cy": cy,
            "activity": round(bg_activity, 2),
            "box": pill_box,
        }
        return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
