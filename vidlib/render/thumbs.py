"""Thumbnail: 5 archetype, nền từ Flow (không chữ) hoặc frame trích từ clip; chữ/mũi tên/vòng khoanh vẽ bằng code.

Quy tắc: tối đa 3 màu (đen + trắng + MỘT neon brand; đỏ chỉ cho cảnh báo), chữ ≤ max_words, không lặp tiêu đề,
đọc được ở ~120px (cap height ≥ 10% chiều cao), khoảng trống tò mò (khoảnh khắc ngay trước kết quả / che kết quả).
Xuất theo `channel.json → thumbnail.formats` (vòng 23 mặc định ["9x16"] — kênh chỉ đăng Shorts/TikTok/Reels):
<id>_9x16.png 1080×1920 (+ "youtube": <id>_youtube.png 1280×720 + contact-sheet · "crops": cắt giữa 4x5 / 3x4 / 1x1).

Bìa dọc (vòng 23):
- Nền = khung SẠCH của shot code (engine dựng lại không chữ trong cảnh, không phụ đề). Shot được chọn theo nội dung:
  `scene` + chữ của biến thể khớp với đạo cụ/nhân vật/lời đọc của shot (biến thể "giày, hai chiếc đỏ" lấy shot có giày),
  mỗi biến thể một shot khác nhau; `frame: {shot, u}` trong storyboard ghi đè.
- Engine html báo điểm neo thật của nhân vật ở từng frame (`coderender.stills`) → dựng vài frame quanh vị trí ưu tiên,
  lấy frame vật chính nằm trọn và gần giữa khung; phóng/dịch nền để ĐẦU vật chính nằm dưới khối chữ (chữ không bao giờ
  đè mặt), vòng đỏ khoanh đúng bộ phận/vật được nhắc trong `scene` (`circle` ghi đè), huy hiệu "?" đặt ở phía trống.
- Chữ ≤ 3 từ bắt đầu ở `title_band_9x16[0]` (trong vùng giữa 3:4 mà lưới hồ sơ TikTok/Instagram cắt), dải tối sau
  chữ, 16% đáy tối dần (UI Shorts/TikTok che vùng này), không chữ nhỏ.
YouTube Test & Compare: tối đa 3 biến thể, không cho Shorts, mọi biến thể ≥ 1280×720.
"""
import math
import os
import re
import shutil
import subprocess

from PIL import Image, ImageDraw, ImageFilter

from .. import lang
from ..common import StudioError, channel, color, ffbin, font, glyph_safe, rgba, load_json

YT = (1280, 720)
VT = (1080, 1920)
ZMAX = 1.5                  # phóng nền dọc tối đa (nét vector dựng ở 1080×1920 → quá 1.5× bắt đầu mềm)

FRAME_PICK = {  # archetype → (beat ưu tiên, vị trí trong cửa sổ trim 0..1)
    "before_disaster": (("payoff", "hook"), 0.0),
    "split": (("setup", "hook"), 0.5),
    "big_number": (("twist", "payoff"), 0.5),
    "vs": (("setup", "escalate"), 0.5),
    "red_circle": (("escalate", "payoff"), 0.5),
}



def _brand_dot():
    """Vòng 27: chấm brand góc trên trái — người xem đọc nó là vết lỗi trên bìa → tắt, bật lại bằng
    `channel.json → thumbnail.brand_dot: true`."""
    from ..common import channel  # noqa: PLC0415
    return bool((channel().get("thumbnail") or {}).get("brand_dot", False))

def _fit(img, size):
    w, h = size
    s = max(w / img.width, h / img.height)
    im = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def _fit_map(src, size):
    """Ánh xạ điểm của ảnh nguồn → ảnh sau _fit (cùng phép phóng + cắt giữa)."""
    w, h = size
    s = max(w / src[0], h / src[1])
    ox, oy = (int(src[0] * s) + 1 - w) // 2, (int(src[1] * s) + 1 - h) // 2
    return lambda x, y: (x * s - ox, y * s - oy), s


def _frame_at(video, t):
    r = subprocess.run([ffbin("ffmpeg"), "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        return None
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def _code_bg(size):
    """Nền dự phòng: đen + motif bậc thang + chấm xanh (không phải ảnh thật — chỉ để xem bố cục)."""
    w, h = size
    img = Image.new("RGB", size, color("bg"))
    d = ImageDraw.Draw(img)
    u = min(w, h) / 9
    x, y = w * 0.18, h * 0.8
    pts = [(x, y)]
    for _ in range(4):
        x += u * 1.4
        pts.append((x, y))
        y -= u
        pts.append((x, y))
    d.line(pts, fill=color("ink"), width=int(u * 0.28), joint="curve")
    r = u * 0.18
    d.ellipse([w * 0.18 - u * 0.5 - r, h * 0.8 - r, w * 0.18 - u * 0.5 + r, h * 0.8 + r], fill=color("accent"))
    return img


VISUAL_SCENES = ("scene", "stage", "drop", "callout", "process", "scale")   # shot code nhiều hình, ít chữ → hợp làm nền


# ------------------------------------------------------------------ chọn shot theo nội dung biến thể
_STOP = {"a", "an", "the", "on", "in", "of", "at", "with", "and", "or", "vs", "to", "is", "are", "for", "by", "it",
         "its", "his", "her", "their", "this", "that", "night", "dark", "black", "background", "frame", "shot",
         "scene", "while", "from", "into", "rig", "icon"}
_NUM = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight",
        "9": "nine", "10": "ten"}
_SYN = {"red": {"hot"}, "blue": {"cold"}, "person": {"human"}, "man": {"human"}, "woman": {"human"}}


def _stem(w):
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        w = w[:-1]
    for suf in ("ing", "er", "ed", "ly"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            w = w[:-len(suf)]
            break
    if len(w) >= 4 and w[-1] == w[-2] and w[-1] not in "aeiou":
        w = w[:-1]                                         # runn → run, jogg → jog
    if w.endswith("i"):
        w = w[:-1] + "y"                                   # easi → easy
    return w


def _toks(s, nums=True):
    out = set()
    for raw in re.findall(r"[a-z0-9]+", str(s or "").lower()):
        raw = _NUM.get(raw, raw) if nums else raw
        if raw not in _STOP and len(raw) >= 2:
            out.add(_stem(raw))
    return out


def _hit(tok, pool):
    keys = {tok} | _SYN.get(tok, set())
    return any(k == p or (len(k) >= 3 and k in p) for k in keys for p in pool)


def _actors(shot):
    return [a for a in ((((shot or {}).get("code") or {}).get("params") or {}).get("actors") or []) if isinstance(a, dict)]


def _icon_toks(a):
    """Từ của đạo cụ/nhân vật (tên icon, vai màu, nhãn) — icon tự vẽ (dict `parts`) không có tên → chỉ vai/nhãn."""
    icon = a.get("icon") if isinstance(a.get("icon"), str) else ""
    return _toks(" ".join([icon.replace(":", " ").replace("_", " "), str(a.get("role") or ""), str(a.get("label") or "")]),
                 nums=False)


def _aid(a, acts):
    return a.get("id") or f"a{acts.index(a)}"


def match_score(v, shot):
    """Mức khớp giữa biến thể bìa (`scene` + chữ) và một shot: từ trong `scene` trùng đạo cụ/nhân vật (×3) + từ trùng lời
    đọc/nhãn (×1) + số vật khớp (≤ 3). 0 = không liên quan."""
    p = ((shot.get("code") or {}).get("params") or {})
    scene_t = _toks(v.get("scene"))
    words_t = scene_t | _toks(v.get("text")) | _toks(v.get("number"))
    act_toks = [_icon_toks(a) for a in _actors(shot)]
    pool_act = set().union(*act_toks) if act_toks else set()
    txt = " ".join([str(shot.get(k) or "") for k in ("vo", "subject", "action")]
                   + [str(L.get("text") or "") for L in p.get("labels") or [] if isinstance(L, dict)])
    pool_txt = _toks(txt)
    return (3 * sum(1 for t in scene_t if _hit(t, pool_act)) + sum(1 for t in words_t if _hit(t, pool_txt))
            + min(3, sum(1 for at in act_toks if any(_hit(t, at) for t in scene_t))))


# ------------------------------------------------------------------ vật chính + điểm neo của engine
def hero_focus(sb, sid):
    """[x, y] (0..1) của vật chính trong shot theo storyboard (vị trí đầu): người tả thực/rig trước, rồi vật to nhất —
    dự phòng khi engine không báo điểm neo (three)."""
    s = next((x for x in sb.get("shots") or [] if x.get("id") == sid), None)
    acts = _actors(s)
    if not acts:
        return None
    hero = next((a for a in acts if str(a.get("icon", "")).startswith("rig:")), None)
    hero = hero or max(acts, key=lambda a: a.get("size", 170))
    return [float(hero.get("x", 0.5)), float(hero.get("y", 0.5))]


def _actor_box(an, aid):
    """Hộp bao (toạ độ màn hình) của một vật từ điểm neo bộ phận; không có bộ phận → ô của vật."""
    X, Y, R = an[aid]
    parts = [v for k, v in an.items() if k.startswith(aid + ".") and k.split(".", 1)[1] != "center"]
    if not parts:
        return [X - 0.6 * R, Y - 0.9 * R, X + 0.6 * R, Y + 0.9 * R]
    cap = 0.3 * R
    return [min(x - min(r, cap) for x, _, r in parts), min(y - min(r, cap) for _, y, r in parts),
            max(x + min(r, cap) for x, _, r in parts), max(y + min(r, cap) for _, y, r in parts)]


def _union(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def _circled(scene):
    """Cụm từ ngay trước "circled/highlighted/ringed" trong mô tả bìa (≤ 4 từ, đã lọc) → [token…] (từ cuối = danh từ chính)
    hoặc None. "Lifter at night gym with an ice tub circled" → ["ice", "tub"]."""
    m = re.search(r"(.*?)\b(?:circled|highlighted|ringed)\b", str(scene or "").lower())
    if not m:
        return None
    words = re.split(r"\b(?:with|on|at|in|of|and|next|near|under|over|inside)\b|,", m.group(1))[-1].split()[-3:]
    out = [_stem(_NUM.get(w, w)) for w in words if w not in _STOP and len(w) >= 2]
    return out or None


_PREP = r"\b(?:at|with|on|in|next|near|under|over|inside|while|beside|behind|against)\b|,"
BODY = {"ankle", "arm", "back", "belly", "brain", "calf", "chest", "ear", "eye", "head", "heart", "heel", "hip", "liver",
        "lung", "mouth", "neck", "nose", "shoulder", "spine", "stomach", "thigh", "foot", "hand", "tail", "wing"}


def _subject(scene):
    """Chủ thể của mô tả bìa = phần trước giới từ/dấu phẩy đầu tiên ("Lifter at night gym…" → {"lift"})."""
    return _toks(re.split(_PREP, str(scene or "").lower())[0])


def _head(an, aid, box):
    hd, top = an.get(f"{aid}.head"), an.get(f"{aid}.top")
    if hd:
        x, y, r = hd
        return [x - 1.25 * r, min(y - 1.35 * r, top[1] if top else 1e9), x + 1.25 * r, y + 1.25 * r]
    return [box[0], box[1], box[2], box[1] + 0.22 * (box[3] - box[1])]


def _ell(b, mx=36, my=30):
    return [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2, (b[2] - b[0]) / 2 + mx, (b[3] - b[1]) / 2 + my]


def _geom(an, shot, v):
    """Hình học vật chính ở frame này từ điểm neo engine → {box, head, target, pair, rig} hoặc None (toạ độ màn hình).
    box = vùng phải giữ trong bìa (vật chính — nhóm cùng loại nếu không phải người — + vật được khoanh; `vs`: hai vật
    được so sánh), head = hộp đầu cao nhất (chữ không được đè), target = [x, y, rx, ry] chỗ khoanh đỏ:
    `circle` ("thigh" | "id.part" | "id") → cụm trước "circled" trong `scene`, tìm ở bộ phận vật chính → vật khác (danh từ
    chính nặng gấp đôi) → bộ phận người khác → vật "đỏ/hot" → cả vật chính."""
    acts = _actors(shot)
    if not an or not acts:
        return None
    vis = sorted((a for a in acts if _aid(a, acts) in an), key=lambda a: -float(a.get("size", 170)))
    if not vis:
        return None
    rigs = [a for a in vis if str(a.get("icon", "")).startswith("rig:")]
    hero = rigs[0] if rigs else vis[0]
    hid = _aid(hero, acts)
    group = [hero] if rigs else [a for a in vis if float(a.get("size", 170)) >= float(hero.get("size", 170)) * 0.35]
    pair = None
    if v.get("archetype") == "vs":                         # hai vật lớn nhất khác loại
        second = next((a for a in vis if a is not hero and a.get("icon") != hero.get("icon")), None)
        if second is not None:
            group, pair = [hero, second], [hid, _aid(second, acts)]
    box = _union([_actor_box(an, _aid(a, acts)) for a in group])
    p_raw = ((shot or {}).get("code") or {}).get("params") or {}
    if p_raw.get("lenses"):
        lboxes = [[float(L.get("x", 0.5)) * 1080 - float(L.get("r", 0.22)) * 1080,
                   float(L.get("y", 0.5)) * 1920 - float(L.get("r", 0.22)) * 1080,
                   float(L.get("x", 0.5)) * 1080 + float(L.get("r", 0.22)) * 1080,
                   float(L.get("y", 0.5)) * 1920 + float(L.get("r", 0.22)) * 1080] for L in p_raw["lenses"]]
        box = _union([box] + lboxes)
    heads = [_head(an, _aid(a, acts), _actor_box(an, _aid(a, acts))) for a in group
             if str(a.get("icon", "")).startswith("rig:")]
    head = min(heads, key=lambda b: b[1]) if heads else None
    scene_t = _toks(v.get("scene"))
    phrase = _circled(v.get("scene"))
    want = phrase or sorted(scene_t)
    wt = {t: (2 if phrase and i == len(phrase) - 1 else 1) for i, t in enumerate(want)}
    target, tbox = None, None
    parts_of = lambda aid: [k for k in an if k.startswith(aid + ".") and k.split(".", 1)[1] != "center"]  # noqa: E731
    c = str(v.get("circle") or "")
    if c:
        key = c if (c in an) else f"{hid}.{c}"
        if key in an:
            if "." in key:
                x, y, r = an[key]
                target = [x, y, max(r * 1.8, 70), max(r * 1.6, 62)]
            else:
                tbox = _actor_box(an, key)
    if target is None and tbox is None:                    # bộ phận của vật chính
        k = next((k for t in want for k in parts_of(hid) if _stem(k.split(".", 1)[1]) == t), None)
        if k:
            x, y, r = an[k]
            target = [x, y, max(r * 1.8, 70), max(r * 1.6, 62)]
    if target is None and tbox is None:                    # vật khác được nhắc tới
        sc = {}
        for a in vis:
            n = sum(wt[t] for t in want if _hit(t, _icon_toks(a)))
            if n:
                sc[_aid(a, acts)] = n
        if len(sc) > 1 and not phrase:                     # không có cụm "circled": chi tiết khác vật chính trước
            sc.pop(hid, None)
        if sc:
            top = max(sc.values())
            ids = [k for k, n in sc.items() if n == top]
            b = _union([_actor_box(an, k) for k in ids])
            if len(ids) > 1 and b[2] - b[0] > 480:         # nhóm trải rộng → một vật gần tâm nhóm
                cx = (b[0] + b[2]) / 2
                ids = [min(ids, key=lambda k: abs(an[k][0] - cx))]
            if not (rigs and ids == [hid]):
                tbox = _union([_actor_box(an, k) for k in ids])
    if target is None and tbox is None:                    # bộ phận của người khác
        k = next((k for t in want for a in rigs[1:] for k in parts_of(_aid(a, acts))
                  if _stem(k.split(".", 1)[1]) == t), None)
        if k:
            x, y, r = an[k]
            target = [x, y, max(r * 1.8, 70), max(r * 1.6, 62)]
    if target is None and tbox is None and not rigs and ("red" in scene_t or "hot" in scene_t):
        hot = [_actor_box(an, _aid(a, acts)) for a in group if str(a.get("role", "")) == "hot"]
        if hot:
            tbox = _union(hot)
    if tbox is not None:
        target = _ell(tbox, 40, 36)
        box = _union([box, tbox])                          # vật được khoanh luôn nằm trong bìa
    elif target is not None:
        box = _union([box, [target[0] - target[2], target[1] - target[3], target[0] + target[2], target[1] + target[3]]])
    else:
        target = _ell(box)
    return {"box": box, "head": head, "target": target, "rig": bool(rigs),
            "pair": [an[k][:2] for k in pair] if pair else None}


def _still_score(g, size):
    """Frame tốt cho bìa: vật chính nằm trọn trong khung, gần giữa ngang, đủ lớn, thấy đầu."""
    if not g:
        return 0.0
    w, h = size
    x0, y0, x1, y1 = g["box"]
    a = max(1.0, (x1 - x0) * (y1 - y0))
    vis = max(0.0, min(x1, w) - max(x0, 0)) * max(0.0, min(y1, h) - max(y0, 0)) / a
    cx = (x0 + x1) / 2
    head_ok = 1.0 if g["head"] is None or (g["head"][0] >= 0 and g["head"][2] <= w and g["head"][1] >= 0) else 0.0
    return 2.0 * vis - 1.6 * abs(cx / w - 0.5) + 0.8 * min(0.6, (y1 - y0) / h) + 0.4 * head_ok


_STILLS = {}


def _stills(proj, sid, pos, spread=True):
    """[(frame, ảnh, điểm neo)] của shot code KHÔNG chữ trong cảnh: html → vài frame quanh pos trong một lần mở trang
    (có điểm neo); engine khác → một frame (không điểm neo). [] nếu không dựng được. Cache trong một lần make_all."""
    k = (proj, sid, round(pos, 3), spread)
    if k in _STILLS:
        return _STILLS[k]
    out = []
    try:
        from .. import coderender, sbedit  # noqa: PLC0415
        from . import bridge  # noqa: PLC0415
        sj = sbedit.shot_job(proj, sid, no_text=True)
        try:
            n = sj["n"]
            if sj["engine"] == "html":
                us = [pos + d for d in ((-0.24, -0.12, 0.0, 0.12, 0.24) if spread else (0.0,))]
                fs = sorted({max(0, min(n - 1, round(min(0.92, max(0.15, u)) * (n - 1)))) for u in us})
            else:
                fs = [max(0, min(n - 1, round(pos * (n - 1))))]
            out = coderender.stills(sj["job"], fs)
            if ((load_json(sj["job"], {}) or {}).get("params") or {}).get("blender"):      # D-055: bìa lấy khung Blender
                out = bridge.clean(os.path.join(proj, "work", "code", sid), out)
        finally:
            shutil.rmtree(sj["work"], ignore_errors=True)
    except Exception:  # noqa: BLE001 — shot không phải code / engine lỗi → nguồn nền khác
        out = []
    _STILLS[k] = out
    return out


def _box_geom(proj, sid, frame, size):
    """Hình học vật chính của cảnh 3D (engine không báo điểm neo) lấy từ `subject_boxes` đã đo khi render, để chữ bìa
    nằm trên đầu nhân vật thay vì che mặt. None nếu shot chưa render."""
    rows = (load_json(os.path.join(proj, "work", "code", sid, "meta.json"), {}) or {}).get("subject_boxes") or []
    if not rows:
        return None
    row = min(rows, key=lambda r: abs(r["f"] - frame))
    kx, ky = size[0] / 1080, size[1] / 1920
    seen = [p for p in row.get("parts") or [row["box"]] if p[2] > 0 and p[3] > 0 and p[0] < 1080 and p[1] < 1920]
    if not seen:
        return None
    x0, y0 = max(0, min(p[0] for p in seen)) * kx, max(0, min(p[1] for p in seen)) * ky
    x1, y1 = min(1080, max(p[2] for p in seen)) * kx, min(1920, max(p[3] for p in seen)) * ky
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    # phim Blender đo từ trán tới cằm: chừa thêm chỗ cho tóc, mũ
    top = y0 - 0.55 * (y1 - y0) if row.get("solid") else y0
    return {"box": [x0, y0, x1, y1], "head": [cx, max(0.0, top)], "zmax": 1.12,
            "target": [cx, cy, (x1 - x0) / 2, (y1 - y0) / 2]}


def _code_frame(proj, shot, v, pos, spread=True):
    """(ảnh, hình học vật chính | None) của shot code: frame sạch tốt nhất quanh pos → frame đã render
    (work/code/<sid>/frames, còn chữ) → None."""
    st = _stills(proj, shot["id"], pos, spread)
    if st:
        mid = st[len(st) // 2][0]                          # hoà điểm → frame gần vị trí ưu tiên
        best = max(st, key=lambda t: (round(_still_score(_geom(t[2], shot, v), t[1].size), 3), -abs(t[0] - mid)))
        return best[1], _geom(best[2], shot, v) or _box_geom(proj, shot["id"], best[0], best[1].size)
    d = os.path.join(proj, "work", "code", shot["id"], "frames")
    if not os.path.isdir(d):
        return None
    fs = sorted(f for f in os.listdir(d) if f.startswith("f") and f.endswith(".jpg"))
    if not fs:
        return None
    return Image.open(os.path.join(d, fs[min(len(fs) - 1, max(0, round(pos * (len(fs) - 1))))])).convert("RGB"), None


# ------------------------------------------------------------------ nguồn nền
def background(proj, sb, v, size, trims, ingested):
    """(ảnh, nguồn) — xem background_ex."""
    return background_ex(proj, sb, v, size, trims, ingested)[:2]


def background_ex(proj, sb, v, size, trims, ingested, used=()):
    """(ảnh, nguồn, hình học vật chính | None) theo thứ tự: frame chỉ định (`frame: {shot, u}`) → nền Flow → frame clip →
    frame shot code (khớp nội dung biến thể nhất, chưa biến thể nào dùng, shot nhiều hình trước) → ảnh Start →
    final.mp4 → nền code dự phòng."""
    vertical = size[1] > size[0]
    shot_of = {s["id"]: s for s in sb.get("shots") or []}
    pick = v.get("frame") or {}
    if pick.get("shot"):
        s = shot_of.get(pick["shot"])
        got = _code_frame(proj, s, v, float(pick.get("u", 0.6)), spread=False) if s else None
        vid = ingested(pick["shot"])
        if got is None and vid and os.path.exists(vid):
            fr = _frame_at(vid, float(pick.get("t", 1.0)))
            got = (fr, None) if fr is not None else None
        if got is not None:
            return got[0], f"frame {pick['shot']}", got[1]
    rel = v["file"].replace(".png", "_v.png") if vertical else v["file"]
    for cand in ([rel, v["file"]] if vertical else [rel, v["file"].replace(".png", "_v.png")]):
        p = os.path.join(proj, cand)
        if os.path.exists(p):
            return Image.open(p).convert("RGB"), cand, None
    beats, pos = FRAME_PICK.get(v["archetype"], (("payoff",), 0.5))
    shots = [s for b in beats for s in sb["shots"] if s.get("beat") == b]
    for s in shots:
        vid = ingested(s["id"])
        if vid and os.path.exists(vid) and s["id"] in trims:
            tr = trims[s["id"]]
            fr = _frame_at(vid, tr["in"] + (tr["out"] - tr["in"]) * pos)
            if fr:
                return fr, f"frame {s['id']}", None
    code = [s for s in sb["shots"] if (s.get("code") or {}).get("scene")]
    rank = {s["id"]: i for i, s in enumerate(shots)}
    phrase, subj = set(_circled(v.get("scene")) or ()), _subject(v.get("scene"))
    early = {s["id"] for s in sb["shots"][:3]} if str(v.get("id", "")).upper() == "T1" else set()

    def fit(s):    # khớp nội dung + chủ thể có trong shot +4 + vật/bộ phận được khoanh có trong shot +6; shot đã dùng −8
        acts = _actors(s)       # T1 (bìa chính): khoảnh khắc trong 3 shot đầu +2 → bìa giống đoạn mở đầu người ta vừa xem
        acts_t = set().union(*[_icon_toks(a) for a in acts] or [set()])
        has_rig = any(str(a.get("icon", "")).startswith("rig:") for a in acts)
        circ = any(_hit(t, acts_t) or (has_rig and t in BODY) for t in phrase)
        return (match_score(v, s) + 4 * any(_hit(t, acts_t) for t in subj) + 6 * circ - 8 * (s["id"] in used)
                + 2 * (s["id"] in early))
    code.sort(key=lambda s: (-fit(s), s["id"] in used, (s.get("code") or {}).get("scene") not in VISUAL_SCENES,
                             rank.get(s["id"], 99)))
    for s in code:
        got = _code_frame(proj, s, v, pos if pos > 0 else 0.6)
        if got is not None:
            return got[0], f"frame {s['id']}", got[1]
    for s in shots:
        p = os.path.join(proj, (s.get("start_frame") or {}).get("file") or "")
        if os.path.isfile(p):
            return Image.open(p).convert("RGB"), s["start_frame"]["file"], None
    final_mp4 = os.path.join(proj, "out", "final.mp4")
    if os.path.exists(final_mp4) and os.path.getsize(final_mp4) > 1024:
        from ..common import probe  # noqa: PLC0415
        try:
            dur = float((probe(final_mp4) or {}).get("duration") or 0.0)
        except Exception:  # noqa: BLE001
            dur = 0.0
        if dur > 2.0:
            frac_map = {"T1": 0.48, "T2": 0.64, "T3": 0.16}
            frac = frac_map.get(str(v.get("id", "")).upper(), 0.50)
            t_pick = max(0.5, min(dur - 2.6, dur * frac))
            fr = _frame_at(final_mp4, t_pick)
            if fr is not None:
                return fr, f"final {t_pick:.1f}s", None
    return _code_bg(size), "code", None


def _place_bg(bg, size):
    """Ảnh dọc trên khung ngang: đặt sang phải, nền đen bên trái (giữ chỗ cho chữ)."""
    w, h = size
    if w > h and bg.height > bg.width * 1.2:
        canvas = Image.new("RGB", size, color("bg"))
        fg = _fit(bg, (int(h * 9 / 16 * 1.25), h))
        canvas.paste(fg, (w - fg.width - int(w * 0.04), 0))
        return canvas
    return _fit(bg, size)


# ------------------------------------------------------------------ chữ
def _fit_lines(text, width, height, max_size):
    """(cỡ chữ, các dòng) lớn nhất ≤ max_size vừa width × height (tối đa 2 dòng)."""
    words = text.split()
    size = max_size
    lines = [text]
    while size > 40:
        f = font(size, "display")
        lines = [" ".join(words)]
        if f.getlength(lines[0]) > width and len(words) > 1:
            mid = math.ceil(len(words) / 2)
            lines = [" ".join(words[:mid]), " ".join(words[mid:])]
        if max(f.getlength(ln) for ln in lines) <= width and size * 1.02 * len(lines) <= height:
            break
        size -= 6
    return size, lines


def _text_height(text, box, max_size):
    text = glyph_safe(text, font(max_size, "display"))
    size, lines = _fit_lines(text, box[2] - box[0], box[3] - box[1], max_size)
    return size * 1.02 * len(lines)


def _big_text(d, text, box, max_size, fill, stroke_ratio=0.09, align="center", glow_img=None, glow_col=None):
    """Chữ cỡ lớn tự co cho vừa box (tối đa 2 dòng), canh giữa dọc trong box."""
    x0, y0, x1, y1 = box
    text = glyph_safe(text, font(max_size, "display"))
    size, lines = _fit_lines(text, x1 - x0, y1 - y0, max_size)
    f = font(size, "display")
    total_h = size * 1.02 * len(lines)
    y = y0 + (y1 - y0 - total_h) / 2
    sw = max(6, int(size * stroke_ratio))
    for ln in lines:
        tw = f.getlength(ln)
        x = x0 + (x1 - x0 - tw) / 2 if align == "center" else x0
        if glow_img is not None:
            g = Image.new("RGBA", glow_img.size, (0, 0, 0, 0))
            ImageDraw.Draw(g).text((x, y), ln, font=f, fill=(*glow_col, 255), stroke_width=sw)
            g = g.filter(ImageFilter.GaussianBlur(size * 0.12))
            glow_img.paste(g, (0, 0), g)
            glow_img.paste(g, (0, 0), g)
        d.text((x, y), ln, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0))
        y += size * 1.02
    return size


# ------------------------------------------------------------------ bìa dọc 9:16
def _zoomed(f, z):
    """Vị trí (0..1) của điểm focus sau khi phóng z lần quanh chính nó (có kẹp mép) — nền không có điểm neo."""
    off = min(z - 1.0, max(0.0, f * z - 0.5))
    return f * z - off


def _vertical_place(bg, v, size, geom, text_bottom):
    """Đặt nền vào khung dọc → (ảnh, ánh xạ điểm nguồn → điểm bìa).
    Có hình học vật chính: phóng (1..ZMAX) + dịch để ĐẦU nằm dưới khối chữ, vật chính lấp khoảng giữa chữ và vùng UI
    đáy, canh giữa ngang; thiếu chỗ phía trên → nối dải phản chiếu mờ tối (nằm sau dải tối của chữ).
    Không có: phóng `zoom` (1.18) quanh `focus` như trước."""
    w, h = size
    fmap, _s = _fit_map(bg.size, size)
    img = _fit(bg, size)
    pad = 0
    if geom:
        x0, y0 = fmap(*geom["box"][:2])
        x1, y1 = fmap(*geom["box"][2:])
        top = fmap(0, geom["head"][1])[1] if geom.get("head") else y0
        avail_top, avail_bot = text_bottom + 44, h * 0.84
        zmax = geom.get("zmax", ZMAX)                           # cảnh 3D: giữ cả người, thiếu chỗ thì nối thêm phía trên
        z = max(1.0, min(zmax, (avail_bot - avail_top) / max(1.0, y1 - top)))
        zw = max(1.0, w * 0.94 / max(1.0, x1 - x0))
        z = min(z, zw)                                          # nhóm vật rộng (hàng giày, người + kính) không bị cắt mép
        if top * z < avail_top and geom.get("head"):            # người: phóng thêm để mặt xuống dưới chữ — nhưng không
            z = max(z, min(zmax, zw, avail_top / max(1.0, top)))   # quá bề ngang hộp (vòng 26: kính lúp bị cắt); thiếu → pad
        ox = min(w * z - w, max(0.0, (x0 + x1) / 2 * z - w / 2))
        oy = top * z - avail_top
        if oy < 0:
            pad, oy = int(-oy), 0.0
        oy = min(oy, h * z - h)
    else:
        z = float(v.get("zoom", 1.18))
        fx, fy = v.get("focus") or [0.5, 0.46]
        ox = min(w * z - w, max(0.0, fx * w * z - w / 2))
        oy = min(h * z - h, max(0.0, fy * h * z - h / 2))
    big = img.resize((round(w * z), round(h * z)), Image.LANCZOS) if z > 1.001 else img
    crop = big.crop((int(ox), int(oy), int(ox) + w, int(oy) + h - pad))
    out = Image.new("RGB", size, color("bg"))
    if pad > 0:                                              # vòng 26: kéo dài mép trên nền (mờ + tối) thay vì dải đen cứng
        # chỉ soi gương phần trên đầu người, không nhân đôi cái đầu; soi gương thay vì kéo dài một hàng điểm: hết vệt sọc dọc
        clear = max(8, int((min(top, y0) * z - oy) * 0.8)) if geom else 8
        strip = crop.crop((0, 0, w, min(crop.height, clear, pad + 24))).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        edge = strip.resize((w, pad), Image.BICUBIC)
        under = Image.new("RGB", (w, pad + 24))
        under.paste(edge, (0, 0))
        under.paste(crop.crop((0, 0, w, 24)), (0, pad))
        edge = under
        fade = Image.new("L", (1, edge.height))                                  # tối dần lên trên, đúng chỗ nối thì bằng 0
        fade.putdata([int(140 * max(0.0, 1 - y / pad) ** 1.6) for y in range(edge.height)])
        fade = fade.resize(edge.size)
        far = Image.new("L", (1, edge.height))               # sát chỗ nối giữ nét để vệt đèn, cột nhà không bị đứt
        far.putdata([int(255 * min(1.0, max(0.0, (pad - y) / 160))) for y in range(edge.height)])
        edge = Image.composite(edge.filter(ImageFilter.GaussianBlur(22)), edge, far.resize(edge.size))
        edge = Image.composite(Image.new("RGB", edge.size, color("bg")), edge, fade)
        out.paste(edge, (0, 0))
    out.paste(crop, (0, pad))

    def mp(x, y):
        fx_, fy_ = fmap(x, y)
        return fx_ * z - int(ox), fy_ * z - int(oy) + pad
    return out, mp, z


def _shade(img, size, text_top, text_bottom):
    """Vùng tối sau chữ tan dần ra hai phía (không thấy mép dải),
    8% đỉnh tối dần (nút camera/tìm kiếm), 16% đáy tối dần (UI che, khung còn phụ đề)."""
    w, h = size
    shade = Image.new("L", size, 0)
    sd = ImageDraw.Draw(shade)
    b0, b1, feather = text_top + 20, text_bottom - 40, 300
    for yy in range(h):
        a = 0
        if yy > h * 0.80:
            a = int(235 * min(1.0, (yy - h * 0.80) / (h * 0.13)))
        if b0 - feather <= yy <= b1 + feather:
            k = 1.0 if b0 <= yy <= b1 else 1 - min(abs(yy - b0), abs(yy - b1)) / feather
            a = max(a, int(112 * k * k * (3 - 2 * k)))
        if yy < h * 0.08:
            a = max(a, int(140 * (1 - yy / (h * 0.08))))
        if a:
            sd.line([(0, yy), (w, yy)], fill=a)
    return Image.composite(Image.new("RGB", size, color("bg")), img, shade)


def _vertical_text(v, size):
    """Khối chữ bìa dọc, đo trước khi đặt nền → ([(chữ, box, cỡ tối đa, màu, màu glow | None)], đỉnh, đáy)."""
    w, h = size
    arch = v["archetype"]
    text = lang.caps(v.get("text") or "")
    num = lang.caps(v.get("number") or "") or (text if arch == "big_number" else "")
    blue, white = color(v.get("accent") or "accent_glow"), color("ink")
    y0 = y = channel()["thumbnail"]["title_band_9x16"][0]
    items = []
    if arch == "big_number":
        if text and text != num:                           # chữ phụ nhỏ ở trên, con số lớn ở dưới
            box = (70, y, w - 70, y + 160)
            th = _text_height(text, box, int(h * 0.06))
            items.append((text, (70, y, w - 70, y + th + 2), int(h * 0.06), white, None))
            y += th + 18
        box = (40, y, w - 40, y + 360)
        th = _text_height(num or "?", box, int(h * 0.16))
        items.append((num or "?", (40, y, w - 40, y + th + 2), int(h * 0.16), blue, blue))
        y += th
    elif text:
        box = (70, y, w - 70, y + 330)
        th = _text_height(text, box, int(h * 0.09))
        items.append((text, (70, y, w - 70, y + th + 2), int(h * 0.09), white, None))
        y += th
    return items, y0, y


def _arrow(d, a, b, col, width=14, head=40):
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    d.line([a, b], fill=col, width=width)
    d.polygon([b, (b[0] - head * math.cos(ang - 0.5), b[1] - head * math.sin(ang - 0.5)),
               (b[0] - head * math.cos(ang + 0.5), b[1] - head * math.sin(ang + 0.5))], fill=col)


def _compose_vertical(bg, v, size, geom=None):
    w, h = size
    arch = v["archetype"]
    blue, red, white = color("accent_glow"), color("danger"), color("ink")
    items, t_top, t_bot = _vertical_text(v, size)
    img, mp, z = _vertical_place(bg, v, size, geom, t_bot if items else t_top)
    img = _shade(img, size, t_top, t_bot if items else t_top)
    d = ImageDraw.Draw(img)
    hero = None
    if geom:
        a, b = mp(*geom["box"][:2]), mp(*geom["box"][2:])
        hero = [a[0], a[1], b[0], b[1]]
    if arch == "split":                                    # huy hiệu "?" ở phía trống bên cạnh vật chính
        r = h * 0.075
        if hero:
            free_l, free_r = hero[0], w - hero[2]
            cy = min(h * 0.72, max(t_bot + r + 60, (hero[1] + hero[3]) / 2))
            if max(free_l, free_r) >= 2 * r + 40:          # cạnh vật chính, phía còn chỗ
                cx = free_l / 2 if free_l > free_r else w - free_r / 2
            else:                                          # vật rộng kín khung → góc dưới của vật
                cx, cy = min(w - r - 30, hero[2] - r * 0.4), min(h * 0.74, hero[3] - r * 0.3)
        else:
            cx, cy = w * 0.78, h * 0.6
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color("bg"), outline=blue, width=10)
        _big_text(d, "?", (cx - r, cy - r * 0.95, cx + r, cy + r * 0.95), int(r * 1.6), blue, glow_img=img, glow_col=blue)
        d = ImageDraw.Draw(img)
    elif arch == "vs":
        cx, cy = w / 2, max(t_bot + h * 0.12, h * 0.58)
        if geom and geom.get("pair"):                      # giữa hai vật được so sánh
            (x1_, y1_), (x2_, y2_) = mp(*geom["pair"][0]), mp(*geom["pair"][1])
            cx = min(w - h * 0.15, max(h * 0.15, (x1_ + x2_) / 2))
            cy = min(h * 0.72, max(t_bot + h * 0.1, (y1_ + y2_) / 2))
        for k in range(10):
            a_ = k * math.pi / 5
            d.line([(cx + math.cos(a_) * h * 0.06, cy + math.sin(a_) * h * 0.06),
                    (cx + math.cos(a_) * h * 0.14, cy + math.sin(a_) * h * 0.14)], fill=blue, width=8)
        _big_text(d, "VS", (cx - h * 0.18, cy - h * 0.09, cx + h * 0.18, cy + h * 0.09), int(h * 0.15), white,
                  glow_img=img, glow_col=blue)
        d = ImageDraw.Draw(img)
    elif arch == "red_circle":
        if geom:
            tx, ty, rx, ry = geom["target"]
            px, py = mp(tx, ty)
            rx, ry = min(w * 0.28, max(70.0, rx * z)), min(h * 0.18, max(62.0, ry * z))   # vòng khoanh CHI TIẾT
        elif v.get("focus"):
            zz = float(v.get("zoom", 1.18))
            px, py = _zoomed(v["focus"][0], zz) * w, _zoomed(v["focus"][1], zz) * h
            rx = ry = w * 0.13
        else:
            px = None
        if px is not None:
            lim = t_bot + 12                               # vòng không đè chữ: co lại trước, dời xuống sau
            if py - ry < lim:
                ry = max(50.0, py - lim)
                py = max(py, lim + ry)
            for k in range(3):
                d.ellipse([px - rx - k, py - ry - k, px + rx + k, py + ry + k], outline=red, width=12)
            if hero:                                       # mũi tên vào vòng từ phía trống, không băng qua người
                side = 1 if px >= (hero[0] + hero[2]) / 2 else -1
                start = (min(w - 60.0, max(60.0, px + side * (rx + w * 0.16))), max(t_bot + 30, py - ry - h * 0.09))
            else:
                start = (w * 0.5 + (-w * 0.2 if px > w / 2 else w * 0.2), t_bot + 28)
            ang = math.atan2(py - start[1], px - start[0])
            end = (px - math.cos(ang) * rx * 1.08, py - math.sin(ang) * ry * 1.08)
            if math.hypot(end[0] - start[0], end[1] - start[1]) > 110:
                _arrow(d, start, end, red)
    for s, box, ms, fill, glow in items:
        _big_text(d, s, box, ms, fill, glow_img=img if glow else None, glow_col=glow)
        d = ImageDraw.Draw(img)
    if _brand_dot():                                       # dấu brand: chấm nhỏ góc trên trái (tắt mặc định — vòng 27)
        r = int(w * 0.018)
        d.ellipse([r * 2, r * 2, r * 4, r * 4], fill=color("accent"))
    return img


# ------------------------------------------------------------------ bìa ngang 16:9 (chỉ khi formats có "youtube")
def compose(bg, v, size, geom=None):
    w, h = size
    if h > w:
        return _compose_vertical(bg, v, size, geom)
    arch = v["archetype"]
    if arch == "split":  # nửa TRƯỚC hiện rõ, nửa SAU để đen (sẽ che bằng "?")
        img = Image.new("RGB", size, color("bg"))
        img.paste(_fit(bg, (w // 2, h)), (0, 0))
    else:
        img = _place_bg(bg, size)
    d = ImageDraw.Draw(img)
    text = lang.caps(v.get("text") or "")
    blue = color("accent_glow")
    red = color("danger")
    white = color("ink")
    if arch in ("before_disaster",):
        tbox = (int(w * 0.04), int(h * 0.12), int(w * 0.48), int(h * 0.88))
    else:
        tbox = (int(w * 0.04), int(h * 0.06), int(w * 0.62), int(h * 0.42))
    draw_text = True
    if arch == "split":
        # nửa sau bị che: đen + dấu "?" neon + vết nứt
        d.rectangle([w // 2, 0, w, h], fill=color("bg"))
        cx, cy = w * 0.75, h * 0.55
        d.line([(w // 2, 0), (w // 2 + 16, h * 0.3), (w // 2 - 12, h * 0.6), (w // 2 + 8, h)], fill=white, width=10)
        _big_text(d, "?", (cx - h * 0.3, cy - h * 0.3, cx + h * 0.3, cy + h * 0.3), int(h * 0.55), blue,
                  glow_img=img, glow_col=blue)
    elif arch == "big_number":
        num = lang.caps(v.get("number") or text or "?")
        box = (int(w * 0.03), int(h * 0.12), int(w * 0.7), int(h * 0.82))
        nc = color(v.get("accent") or "accent_glow")
        _big_text(d, num, box, int(h * 0.42), nc, glow_img=img, glow_col=nc)
        d = ImageDraw.Draw(img)
        draw_text = bool(text) and text != num             # chữ trùng con số → không vẽ hai lần
        if text and text != num:
            tbox = (int(w * 0.04), int(h * 0.82), int(w * 0.7), int(h * 0.97))
    elif arch == "vs":
        cx, cy = w / 2, h / 2
        for k in range(10):
            a = k * math.pi / 5
            d.line([(cx + math.cos(a) * h * 0.08, cy + math.sin(a) * h * 0.08),
                    (cx + math.cos(a) * h * 0.2, cy + math.sin(a) * h * 0.2)], fill=blue, width=8)
        _big_text(d, "VS", (cx - h * 0.25, cy - h * 0.14, cx + h * 0.25, cy + h * 0.14), int(h * 0.24), white,
                  glow_img=img, glow_col=blue)
    elif arch == "red_circle":
        fx_, fy_ = v.get("focus") or [0.5, 0.45]
        if bg.height > bg.width * 1.2:  # ảnh dọc đặt bên phải
            fg_w = int(h * 9 / 16 * 1.25)
            px, py = w - fg_w - int(w * 0.04) + fx_ * fg_w, fy_ * h
        else:
            px, py = fx_ * w, fy_ * h
        r = min(w, h) * 0.13
        for k in range(3):
            d.ellipse([px - r - k, py - r * 0.85 - k, px + r + k, py + r * 0.85 + k], outline=red, width=12)
        ox, oy = tbox[2] - 20, (tbox[1] + tbox[3]) / 2
        ang = math.atan2(py - oy, px - ox)
        _arrow(d, (ox, oy), (px - math.cos(ang) * r * 1.1, py - math.sin(ang) * r * 0.95), red)
    if text and draw_text:
        d = ImageDraw.Draw(img)
        _big_text(d, text, tbox, int(h * 0.2), white)
    # dấu brand: chấm xanh nhỏ góc trên trái (không đụng góc phải dưới — nhãn thời lượng)
    if _brand_dot():
        r = int(min(w, h) * 0.018)
        d.ellipse([r * 2, r * 2, r * 4, r * 4], fill=color("accent"))
    return img


def crops(vertical_img):
    out = {}
    W_, H_ = vertical_img.size
    for k, (cw, ch) in channel()["thumbnail"]["crops"].items():
        y = (H_ - ch) // 2
        out[k] = vertical_img.crop((0, y, cw, y + ch))
    return out


def formats():
    """Định dạng bìa cần xuất (vòng 23 mặc định chỉ 9:16)."""
    return list(channel()["thumbnail"].get("formats") or ["9x16"])


_HEX = re.compile(r"#[0-9A-Fa-f]{6}")


def number_accent(sb):
    """Vòng 26: màu con số lớn trên bìa = màu nóng `palette.a` của style (cùng tông vật nhấn trong video, vd ngón thừa
    đỏ), không phải xanh thương hiệu cố định; style không có palette hợp lệ → None (giữ `accent_glow`)."""
    from .. import textstyle  # noqa: PLC0415
    name = (sb or {}).get("style_resolved") or (sb or {}).get("style")
    if not isinstance(name, str) or not name:
        return None
    try:
        pal = textstyle.load_style(name).get("palette") or {}
    except (StudioError, OSError, ValueError):            # style lạ/hỏng: bìa vẫn dựng bằng màu thương hiệu
        return None
    a = pal.get("a")
    return a if isinstance(a, str) and _HEX.fullmatch(a) else None


def make_all(proj, sb, trims, ingested):
    out_dir = os.path.join(proj, "thumbnails")
    os.makedirs(out_dir, exist_ok=True)
    fm, made, used = formats(), [], set()
    _STILLS.clear()
    accent = number_accent(sb)
    for v in sb.get("thumbnail", {}).get("variants", []):
        if accent and not (isinstance(v.get("accent"), str) and _HEX.fullmatch(v["accent"])):
            v = {**v, "accent": accent}                    # ghi đè từng bìa: variant.accent "#RRGGBB"
        files, yt, src_y = [], None, None
        if "youtube" in fm:
            bg_y, src_y, _g = background_ex(proj, sb, v, YT, trims, ingested, used)
            yt = compose(bg_y, v, YT)
            p1 = os.path.join(out_dir, f"{v['id']}_youtube.png")
            yt.save(p1)
            files.append(p1)
        bg_v, src_v, geom = background_ex(proj, sb, v, VT, trims, ingested, used)
        sid = str(src_v).split()[-1] if str(src_v).startswith("frame ") else None
        if sid:
            used.add(sid)
        if geom is None and sid:                           # không có điểm neo → vị trí vật chính theo storyboard
            f = hero_focus(sb, sid)
            v = {**v, "focus": f} if f else v
        vt = compose(bg_v, v, VT, geom)
        p2 = os.path.join(out_dir, f"{v['id']}_9x16.png")
        vt.save(p2)
        files.append(p2)
        if "crops" in fm:
            for k, im in crops(vt).items():
                p = os.path.join(out_dir, f"{v['id']}_{k}.png")
                im.save(p)
                files.append(p)
        made.append({"id": v["id"], "archetype": v["archetype"], "text": v.get("text") or v.get("number"),
                     "bg_youtube": src_y, "bg_vertical": src_v, "anchored": geom is not None,
                     "files": [os.path.relpath(f, proj) for f in files], "youtube": yt, "vertical": vt})
    _STILLS.clear()
    sheet = (contact_sheet(made, os.path.join(out_dir, "contact-sheet.png")) if "youtube" in fm and made
             else vertical_sheet(made, os.path.join(out_dir, "contact-sheet.png")))
    for m in made:
        m.pop("youtube")
        m.pop("vertical")
    return made, sheet


def vertical_sheet(made, path):
    """Bảng so sánh các bìa dọc: cỡ thật trên lưới hồ sơ (cắt 3:4 giữa) + cỡ ô kết quả tìm kiếm (~160 px)."""
    if not made:
        Image.new("RGB", (400, 100), (24, 24, 28)).save(path)
        return path
    pad, cw = 24, 240
    ch = int(cw * 16 / 9)
    sheet = Image.new("RGB", (pad + len(made) * (cw + 170 + pad * 2), ch + 70), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    f = font(20, "bold")
    x = pad
    for m in made:
        vt = m["vertical"]
        d.text((x, 10), f"{m['id']} · {m['archetype']}", font=f, fill=rgba("ink"))
        sheet.paste(vt.resize((cw, ch), Image.LANCZOS), (x, 44))
        g = vt.crop((0, (vt.height - 1440) // 2, 1080, (vt.height - 1440) // 2 + 1440)).resize((120, 160), Image.LANCZOS)
        sheet.paste(g, (x + cw + pad, 44))
        x += cw + 170 + pad * 2
    sheet.save(path)
    return path


def contact_sheet(made, path):
    widths = channel()["thumbnail"]["contact_widths"]
    pad = 24
    f = font(22, "bold")
    rows = []
    for m in made:
        row = [m["youtube"].resize((wd, int(wd * 9 / 16)), Image.LANCZOS) for wd in widths]
        row.append(m["vertical"].resize((int(widths[-1] * 9 / 16), widths[-1]), Image.LANCZOS))
        rows.append((m, row))
    rw = sum(im.width for im in rows[0][1]) + pad * (len(rows[0][1]) + 1) + 220 if rows else 400
    rh = max(im.height for _, r in rows for im in r) + pad if rows else 100
    sheet = Image.new("RGB", (rw, pad + rh * max(1, len(rows)) + 40), (24, 24, 28))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 10), "Contact sheet · YouTube " + " / ".join(f"{w}px" for w in widths) + " · 9:16",
           font=f, fill=(200, 200, 210))
    y = 46
    for m, row in rows:
        d.text((pad, y + 6), f"{m['id']} · {m['archetype']}", font=f, fill=rgba("ink"))
        d.text((pad, y + 36), (m.get("text") or "")[:18], font=font(20, "semibold"), fill=(160, 160, 170))
        x = pad + 220
        for im in row:
            sheet.paste(im, (x, y))
            x += im.width + pad
        y += rh
    sheet.save(path)
    return path
