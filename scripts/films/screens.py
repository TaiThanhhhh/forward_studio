"""Màn hình đo trong phòng thí nghiệm, vẽ như phần mềm thật: python scripts/films/screens.py → engines/closeup/screens/screen_*.png.

Lưới, trục số, đơn vị, đường nét mảnh. Chữ tiếng Anh vì khán giả nhìn thấy (D-064)."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "engines", "closeup", "screens")
W, H, Z = 1280, 720, 2
BG, PANEL, LINE, TEXT, DIM = (13, 18, 24), (19, 26, 34), (38, 50, 62), (205, 216, 226), (118, 134, 148)
INK = ((94, 214, 190), (242, 163, 58), (120, 168, 236))


def font(px, bold=False):
    return ImageFont.truetype(os.path.join(OUT, "..", "..", "..", "assets", "fonts", f"Inter-{'SemiBold' if bold else 'Medium'}.otf"), px * Z)


def impact(t, rng, at, tall, width):
    """Cú chạm: lên rất nhanh, xuống chậm hơn, rung tắt dần."""
    s = np.clip(t - at, 0, None)
    y = tall * (np.exp(-s / width) - np.exp(-s / (width * 0.12))) * 1.45 + 0.16 * tall * np.exp(-s / (width * 3)) * np.sin(s / width * 9) * (s > 0)
    return y + rng.normal(0, 0.006 * tall, len(t))


def burst(t, rng, at, tall, width):
    return rng.normal(0, 1, len(t)) * tall * (0.05 + 0.55 * np.exp(-((t - at) / width) ** 2))


def swing(t, rng, at, tall, width):
    return tall * (0.55 * np.sin(t * 9 + at) + 0.22 * np.sin(t * 21 + 2 * at)) + rng.normal(0, 0.012 * tall, len(t))


def plot(d, box, name, unit, lim, fn, ink, seed):
    x0, y0, x1, y1 = (v * Z for v in box)
    d.rounded_rectangle((x0, y0, x1, y1), 6 * Z, PANEL)
    a, b, c, e = x0 + 62 * Z, y0 + 34 * Z, x1 - 16 * Z, y1 - 26 * Z
    d.text((x0 + 14 * Z, y0 + 7 * Z), name, TEXT, font(15, True))
    d.text((c, y0 + 8 * Z), unit, DIM, font(14), anchor="ra")
    ticks = np.linspace(lim[0], lim[1], 5)
    py = lambda v: e - (v - lim[0]) / (lim[1] - lim[0]) * (e - b)  # noqa: E731
    for v in ticks:
        d.line((a, py(v), c, py(v)), LINE, Z)
        d.text((a - 8 * Z, py(v)), f"{v:g}", DIM, font(12), anchor="rm")
    for i in range(11):
        x = a + (c - a) * i / 10
        d.line((x, b, x, e), LINE, Z)
        d.text((x, e + 4 * Z), f"{i * 20}", DIM, font(12), anchor="ma")
    t = np.linspace(0, 1, 900)
    y = np.clip(fn(t, np.random.default_rng(seed)), *lim)
    d.line([(a + (c - a) * u, py(v)) for u, v in zip(t, y, strict=True)], ink, 2 * Z, joint="curve")
    return float(np.abs(y).max())


def screen(i, title, rows):
    im = Image.new("RGB", (W * Z, H * Z), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W * Z, 44 * Z), (24, 32, 41))
    d.text((20 * Z, 22 * Z), title, TEXT, font(18, True), anchor="lm")
    d.ellipse(((W - 122) * Z, 16 * Z, (W - 110) * Z, 28 * Z), (232, 84, 72))
    d.text(((W - 100) * Z, 22 * Z), "REC", TEXT, font(15, True), anchor="lm")
    n, side = len(rows), 250
    tall = (H - 44 - 14 * (n + 1)) / n
    for j, (name, unit, lim, fn) in enumerate(rows):
        y = 44 + 14 + j * (tall + 14)
        top = plot(d, (14, y, W - side - 14, y + tall), name, unit, lim, fn, INK[j % 3], 10 * i + j)
        d.rounded_rectangle(((W - side) * Z, y * Z, (W - 14) * Z, (y + tall) * Z), 6 * Z, PANEL)
        d.text(((W - side + 16) * Z, (y + 12) * Z), "PEAK", DIM, font(14, True))
        d.text(((W - side + 16) * Z, (y + tall / 2 + 8) * Z), f"{top:.3g}", INK[j % 3], font(46, True), anchor="lm")
        d.text(((W - 30) * Z, (y + tall - 14) * Z), unit, DIM, font(16), anchor="rs")
    im.resize((W, H), Image.LANCZOS).save(os.path.join(OUT, f"screen_{i}.png"), optimize=True)


def of(kind, at, tall, width):
    return lambda t, rng: kind(t, rng, at, tall, width)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    screen(0, "Force plate  |  Run 14", [("FORCE", "kN", (-1, 3), of(impact, 0.32, 2.3, 0.07)), ("ACCELERATION", "g", (-10, 30), of(impact, 0.32, 23, 0.05)), ("DISPLACEMENT", "mm", (-20, 20), of(swing, 0.4, 16, 0))])
    screen(1, "Motion capture  |  Trial 6", [("HIP ANGLE", "deg", (-40, 40), of(swing, 1.1, 34, 0)), ("KNEE ANGLE", "deg", (-60, 60), of(swing, 2.3, 52, 0)), ("MUSCLE EMG", "mV", (-2, 2), of(burst, 0.55, 1.5, 0.13))])
    screen(2, "High-speed sync  |  10,000 fps", [("PRESSURE", "kPa", (-50, 150), of(impact, 0.46, 118, 0.04)), ("TRIGGER", "V", (-2, 6), lambda t, _r: 5.0 * (t > 0.46) * (t < 0.62))])
