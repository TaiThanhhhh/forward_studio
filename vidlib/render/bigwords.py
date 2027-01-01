"""D-071: lớp giữ người xem dán lên khung Blender: thang đo chạy suốt phim và chữ lớn hai dòng,
từng từ bật lên đúng lúc được đọc.

`spec["bigs"]` = {"thread": tên thang, "rows": {cảnh: {"big": [dòng trắng, dòng vàng], "gauge": 0..1,
"at": từ làm thang nhúc nhích}}}.
Đây là phần dán sau cùng: đổi chữ không phải vẽ lại khung Blender (`bridge.own_part` bỏ nó khỏi dấu của cảnh)."""
import functools
import os

from ..common import ROOT

INK, PUNCH, DARK = (255, 255, 255), (255, 196, 46), (10, 12, 16)
FONT = os.path.join(ROOT, "assets", "fonts", "InterDisplay-Black.otf")
SMALL = os.path.join(ROOT, "assets", "fonts", "InterDisplay-Bold.otf")
TOP, LINES, SIZES, WIDE = 0.088, (0.142, 0.190), (0.0335, 0.0450), 0.86                # theo phần khung
POP, LEAVE, SLIDE = 5, 3, 16                                                       # khung: từ bật lên, chữ tan, thang trượt


def plain(w):
    return "".join(c for c in w.lower() if c.isalnum())


def ease(u):
    u = min(1.0, max(0.0, u))
    return 1 - (1 - u) ** 3


def timed(line, said, start):
    """Từ của một dòng → khung phim nó hiện. Từ không có trong lời đọc thì hiện cùng từ đứng trước."""
    out, i, last = [], 0, None
    for w in line.split():
        k = next((j for j in range(i, len(said)) if said[j][0] == plain(w)), None)
        if k is not None:
            i, last = k + 1, said[k][1]
        out.append([w, last])
    first = next((f for _w, f in out if f is not None), start)
    return [(w, first if f is None else f) for w, f in out]


def _shot(spec, f):
    """Cảnh đang chiếu ở khung phim f."""
    on = [(m["at"], k) for k, m in spec["marks"].items() if m["at"] <= f + 0.01]
    return max(on)[1] if on else min(spec["marks"], key=lambda k: spec["marks"][k]["at"])


def level(spec, f):
    """Mức của thang ở khung phim f, trượt êm từ mức trước khi tới từ neo."""
    now, rows = None, spec["bigs"]["rows"]
    for k, m in sorted(spec["marks"].items(), key=lambda q: q[1]["at"]):
        r = rows.get(k) or {}
        if r.get("gauge") is None:
            continue
        at = next((g for w, g in m["words"] if w == plain(r.get("at") or "")), m["at"])
        if now is None:
            now = r["gauge"]
        elif f >= at:
            now += (r["gauge"] - now) * ease((f - at) / SLIDE)
    return now


def state(spec, f):
    """Mọi thứ cần vẽ ở khung phim f: {"level", "lines": [[(từ, độ hiện 0..1)]], "out": độ tan}."""
    sid = _shot(spec, f)
    m, r = spec["marks"][sid], spec["bigs"]["rows"].get(sid) or {}
    lines, said, i = [], [tuple(q) for q in m["words"]], 0
    for line in r.get("big") or ():
        rows = timed(line, said[i:], m["at"])
        for w, _g in rows:
            k = next((j for j in range(i, len(said)) if said[j][0] == plain(w)), None)
            i = i if k is None else k + 1
        lines.append([(w, round(ease((f - g + 1) / POP), 3) if f >= g - 0.5 else 0.0) for w, g in rows])
    left = m["at"] + m["n"] - 1 - f
    return {"level": level(spec, f), "lines": lines, "out": round(min(1.0, (left + 1) / (LEAVE + 1)), 3)}


@functools.lru_cache(maxsize=64)
def _font(path, px):
    from PIL import ImageFont  # noqa: PLC0415

    return ImageFont.truetype(path, px)


def _fit(text, px, room):
    f = _font(FONT, px)
    w = f.getlength(text)
    return _font(FONT, max(8, int(px * room / w))) if w > room else f


def boxes(spec, f, W=1080, H=1920):
    """Chỗ chữ lớn và thang chiếm trên khung: cổng QA dùng để biết chữ có che mặt người không."""
    if not spec.get("bigs"):
        return []
    s, out = state(spec, f), []
    for i, row in enumerate(s["lines"]):
        if not any(a > 0.5 for _w, a in row):
            continue
        text = " ".join(w for w, _a in row)
        ft = _fit(text, int(H * SIZES[i]), W * WIDE)
        w, cy, h = ft.getlength(text), H * LINES[i], ft.size
        out.append({"text": text, "box": [W / 2 - w / 2, cy - h * 0.5, W / 2 + w / 2, cy + h * 0.5]})
    return out


def draw(im, spec, f):
    """Dán lớp này lên ảnh `im` (khung phim f)."""
    if not spec.get("bigs"):
        return im
    from PIL import Image, ImageDraw, ImageFilter  # noqa: PLC0415

    W, H = im.size
    s = state(spec, f)
    top = int(H * 0.235)
    ink, shade = Image.new("RGBA", (W, top), (0, 0, 0, 0)), Image.new("L", (W, top), 0)
    d, g = ImageDraw.Draw(ink), ImageDraw.Draw(shade)
    if s["level"] is not None:
        x0, x1, y, h = W * 0.24, W * 0.76, H * TOP, max(3, H * 0.0072)
        ft = _font(SMALL, max(8, int(H * 0.0150)))
        name = spec["bigs"]["thread"]
        d.text((x0, y - H * 0.0060), name, font=ft, fill=(*INK, 245), anchor="ls")
        g.text((x0, y - H * 0.0060), name, font=ft, fill=230, anchor="ls", stroke_width=max(1, W // 360))
        g.rounded_rectangle((x0 - 2, y - 2, x1 + 2, y + h + 2), h, fill=210)
        d.rounded_rectangle((x0, y, x1, y + h), h / 2, fill=(255, 255, 255, 95))
        full = x0 + max(h, (x1 - x0) * min(1.0, max(0.0, s["level"])))
        d.rounded_rectangle((x0, y, full, y + h), h / 2, fill=(*PUNCH, 255))
    for i, row in enumerate(s["lines"]):
        text = " ".join(w for w, _a in row)
        ft = _fit(text, int(H * SIZES[i]), W * WIDE)
        x, gap = W / 2 - ft.getlength(text) / 2, ft.getlength(" ")
        for w, a in row:
            if a > 0:
                k, y = a * s["out"], H * LINES[i] + (1 - a) * H * 0.010
                c = INK if i == 0 else PUNCH
                st = max(1, round(ft.size * 0.055))
                edge = (*DARK, int(225 * k))
                d.text((x, y), w, font=ft, fill=(*c, int(255 * k)), anchor="lm", stroke_width=st, stroke_fill=edge)
                g.text((x, y + H * 0.0015), w, font=ft, fill=int(190 * k), anchor="lm", stroke_width=st * 2)
            x += ft.getlength(w) + gap
    soft = Image.new("RGBA", (W, top), (*DARK, 0))
    soft.putalpha(shade.filter(ImageFilter.GaussianBlur(W / 150)).point(lambda v: int(v * 0.62)))
    head = im.crop((0, 0, W, top)).convert("RGBA")
    im.paste(Image.alpha_composite(Image.alpha_composite(head, soft), ink).convert("RGB"), (0, 0))
    return im
