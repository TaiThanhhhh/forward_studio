"""Người của phim `penguin`: cô gái áo đỏ trượt chân trên băng, bước ngắn đặt phẳng, lạch bạch theo chim. Đơn vị mét, người đi về −y."""
import math

import beats
import moves
from mathutils import Matrix, Vector
from moves_core import euler, plant, rot, through

HER = {"build": "woman", "skin": "#d8a583", "hair": "#3a2214", "hairdo": "long", "top": "puffer:#b3261c", "bottom": "jeans:#26364d", "shoes": "boots:#3a2a1e", "hat": "beanie:#e0a53a", "scarf": "#e9e2d2", "gloves": "#2b2f38"}
PAL = {"build": "man", "skin": "#8a5a3c", "hair": "#17110d", "hairdo": "short", "top": "parka:#2f4a3c", "bottom": "trousers:#2a2a2e", "shoes": "boots:#241d18", "hat": "beanie:#7b8794", "gloves": "#3a3128"}
SIZE = 0.94


def heel(m, near, span=14):
    """Lần gót chạm gần khung `near` nhất → (khung, chân)."""
    return min(m.steps(near - span, near + span), key=lambda s: abs(s[0] - near))


def timed(make, near, rate, span=30):
    """Dời pha bước để gót chạm ĐÚNG khung `near`. make(s) dựng lượt đi với at_f lệch s khung, đã quay chậm `rate` → (lượt đi, khung, chân)."""
    hit, _q = heel(make(0.0), near, span)
    w = make((near - hit) * rate)
    return (w, *heel(w, near, 8))


def slip(m, f0, q, *, rate=1.0, far=1.0, catch=None, tame=""):
    """Đang đi thì gót chân trước `q` chạm băng ở khung f0 và vọt đi: thân ngả ra sau, tay quờ lên rồi chống ra sau, ngã ngồi.

    rate = quay chậm (0.4 = chậm 2,5 lần) kể từ f0. catch = giây (đời thật) được bạn giữ lại: từ đó không rơi tiếp. tame = tay chỉ nhấc ngang hông ("L", "R"), chỗ có người đứng sát bên."""
    o, p = ("L" if q == "R" else "R"), m.pose(f0)
    here, x = m["root"](f0), {"R": -1, "L": 1}
    inv = here.inverted()
    size = here.to_scale().x
    near = lambda f, k: inv @ (m["root"](f) @ Vector(m.pose(f)[k]))  # noqa: E731
    rows = [(f, {"pel": near(f, "pel"), **{f"{a}{s}": near(f, f"{a}{s}") for a in ("ft", "ha") for s in "RL"}}) for f in (f0 - 8, f0 - 4, f0)]
    for f in (f0 - 8, f0 - 4, f0):
        rows.append((f, {k: m.pose(f)[k] for k in ("pelr", "sp", "ch", "ftrR", "ftrL", "mtpR", "mtpL", "hadR", "hadL", "hapR", "hapL")}))
    a, b = Vector(p[f"ft{q}"]), Vector(p[f"ft{o}"])
    px, py, pz = p["pel"]
    t = lambda s: f0 + 30 * s  # noqa: E731
    foot = lambda s, y, z, tip, k, side: (t(s), {f"ft{k}": Vector((side, y, z)), f"ftr{k}": euler(rot(tip, 6 * x[k])), f"mtp{k}": max(0.0, tip)})  # noqa: E731
    lo = a.z
    rows += [foot(0.07, a.y - 0.12, lo + 0.002, -24, q, a.x), foot(0.16, a.y - 0.36, lo + 0.03, -30, q, a.x * 0.9), foot(0.28, a.y - 0.62 * far, lo + 0.24, -42, q, a.x * 0.9), foot(0.42, a.y - 0.72 * far, lo + 0.40, -46, q, a.x), foot(0.58, a.y - 0.60, lo + 0.16, -34, q, a.x * 1.1), foot(0.70, a.y - 0.56, lo + 0.05, -26, q, a.x * 1.2),
             foot(0.10, b.y - 0.02, b.z, 26, o, b.x), foot(0.24, b.y - 0.34, b.z + 0.03, 10, o, b.x), foot(0.40, a.y - 0.34, lo + 0.16, -18, o, b.x * 1.3), foot(0.58, a.y - 0.38, lo + 0.06, -14, o, b.x * 1.5), foot(0.70, a.y - 0.34, lo, -8, o, b.x * 1.6)]
    body = lambda s, y, z, tilt, sp, ch: (t(s), {"pel": Vector((px * (1 - s), py + y, z)), "pelr": (tilt, 2, 3 * x[q]), "sp": (sp, 0, 0), "ch": (ch, 0, 0)})  # noqa: E731
    rows += [body(0.10, -0.10, pz - 0.015, -5, -3, -2), body(0.24, -0.20, pz - 0.10, -20, -8, -5), body(0.40, -0.27, pz - 0.36, -36, -4, 4), body(0.56, -0.30, 0.165, -34, 10, 12), body(0.64, -0.31, 0.150, -28, 14, 14), body(0.80, -0.31, 0.155, -22, 12, 12)]
    for k in "RL":                                                                 # tay quờ lên lệch nhịp, rồi chống ra sau
        late, s = (0.0 if k == o else 0.05), x[k]
        near_ = (lambda v, s=s: Vector((s * (0.30 + 0.25 * (abs(v[0]) - 0.30)), v[1] - 0.05, 1.02 + 0.10 * (v[2] - 1.02)))) if k in tame else Vector
        grab = lambda u, v, had, hap, k=k, late=late, near_=near_: (t(u + late), {f"ha{k}": near_(v), f"had{k}": Vector(had), f"hap{k}": Vector(hap)})  # noqa: E731
        rows += [grab(0.12, (s * 0.44, py - 0.26, 1.16), (s * 0.55, -0.80, 0.25), (0, -0.2, -1)), grab(0.26, (s * 0.60, py - 0.20, 1.44), (s * 0.70, -0.35, 0.62), (0, -0.75, -0.5)),
                 grab(0.40, (s * 0.56, py + 0.08, 1.16), (s * 0.80, 0.20, 0.45), (0, -0.3, -0.95)), grab(0.55, (s * 0.42, py + 0.22, 0.34), (s * 0.45, 0.75, -0.40), (0, -0.15, -1)), grab(0.72, (s * 0.38, py + 0.20, 0.120), (s * 0.55, 0.80, -0.10), (0, 0.05, -1))]
    path = through(rows)

    def warp(f):
        s = max(0.0, (f - f0) * rate) if f > f0 else f - f0
        if catch is not None:                                                      # được giữ lại: thời gian rơi khựng dần
            c = 30 * catch
            s = s if s < c * 0.6 else c * 0.6 + c * 0.4 * (1 - math.exp(-(s - c * 0.6) / (c * 0.4)))
        return f0 + s
    names = ("pel", "pelr", "sp", "ch", "ftR", "ftL", "ftrR", "ftrL", "mtpR", "mtpL", "haR", "haL", "hadR", "hadL", "hapR", "hapL")
    w = lambda f: beats.ease((f - f0 + 3) / 5)  # noqa: E731
    drive = {k: (lambda f, k=k: (1.0, path(warp(f))[k]) if f > f0 - 8 else m["drive"][k](f) if k in m["drive"] else (1.0, p[k])) for k in names}
    pole = {f"pol{k}": (lambda f, k=k: (1.0, [u + (v - u) * w(f) for u, v in zip(moves.act.flat(m.pose(f).get(f"pol{k}") or (0, 0, -1)), (x[k] * 0.9, 0.5, -0.6), strict=True)])) for k in "RL"}
    early = m["root"]
    out = m.but(**drive, **pole)
    for k in ("onR", "onL"):
        out["drive"].pop(k, None)
    out["root"] = lambda f: early(f) if f < f0 - 8 else here
    del size
    out.hit, out.warp = f0, warp
    return out


def shuffle(y0, y1, f0, f1, *, step=0.20, x=0.0, sway=1.0, pockets=None):
    """Đi kiểu chim cánh cụt: bước ngắn, bàn chân đặt phẳng, gối chùng, người ngả sang chân trụ, hai tay chìa ra hai bên. pockets = khung rút tay khỏi túi áo."""
    n = max(2, round(abs(y1 - y0) / step))
    dur = (f1 - f0) / n
    rows = [(f0 + dur * i + 1, f0 + dur * (i + 1) - 1, "RL"[i % 2], x + (-0.10, 0.10)[i % 2], y0 - step * (i + 1), (10, -10)[i % 2], 0.045, 0.0) for i in range(n)]
    feet = moves.feet(rows, {"R": (x - 0.10, y0, 10), "L": (x + 0.10, y0, -10)})

    def state(f):
        u = min(max((f - f0) / dur, 0.0), float(n))
        ph = math.pi * (u - 0.5)                                                   # chân phải đang bước: ngả sang trái (+x)
        go = beats.ease((f - f0 + 4) / 8) * (1 - beats.ease((f - f1 + 2) / 10))
        lean = math.cos(ph) * go * sway
        y = y0 - step * u + 0.01
        s = {"pel": Vector((x + 0.045 * lean, y, 0.845 + 0.012 * abs(math.sin(ph)) * go + 0.022)), "pelr": (6, 4 * math.sin(ph) * go, 5.5 * lean), "sp": (3, 0, -1.5 * lean), "ch": (2, -4 * math.sin(ph) * go, 2.5 * lean), **feet(f)}
        for k, sd in (("R", -1), ("L", 1)):
            up = 0.03 * lean * sd
            o = 1.0 if pockets is None else beats.ease((f - pockets - 3 * (k == "L")) / 15)
            here, there = Vector((x + sd * 0.215 + 0.045 * lean, y - 0.10, 0.985)), Vector((x + sd * 0.46 + 0.045 * lean, y - 0.06, 0.98 - up))
            bow = Vector((sd * 0.05, 0.05, 0.05)) * math.sin(math.pi * o)
            s |= {f"ha{k}": here.lerp(there, o) + bow, f"had{k}": Vector((-sd * 0.25, -0.55, -0.80)).lerp(Vector((sd * 0.80, -0.25, 0.10)), o), f"hap{k}": Vector((-sd * 0.9, 0.3, 0.0)).lerp(Vector((0, -0.05, -1)), o),
                  f"pol{k}": Vector((sd * 0.5, 0.8, -0.3)), f"curl{k}": 0.55 - 0.40 * o}
        return s
    from moves_core import _act, bases  # noqa: PLC0415
    return _act({**bases()["STAND"], "look": (0, -4, 1.3)}, state, size=SIZE)


def sitting(at, yaw=0.0):
    """Ngồi bệt trên băng, hai chân duỗi trước, hai tay chống sau (dáng cuối của cú trượt)."""
    from moves_core import _pose  # noqa: PLC0415
    s = _pose((0, 0.0, 0.135), (-20, 0, 0), (12, 0, 0), (13, 0, 0), look=(0, -3, 0.6))
    s |= plant("R", -0.17, -0.70, 16, -14, z=0.02) | plant("L", 0.15, -0.55, -12, 0)
    for k, sd in (("R", -1), ("L", 1)):
        s |= {f"ha{k}": Vector((sd * 0.34, 0.24, 0.105)), f"had{k}": Vector((sd * 0.55, 0.80, -0.10)), f"hap{k}": Vector((0, 0.05, -1)), f"pol{k}": Vector((sd * 0.8, 0.6, 0.2)), f"curl{k}": 0.12}
    return moves.Move(s, {}, lambda _f: Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Scale(SIZE, 4))


def brush(m, f0, f1):
    """Phủi tuyết trên đùi: hai tay quét xuống so le rồi buông."""
    def hand(f, k):
        sd, late = (-1, 0.0) if k == "R" else (1, 0.5)
        u = ((f - f0) / 17 + late) % 1.0
        return m["root"](f) @ Vector((sd * (0.155 + 0.05 * math.sin(math.pi * u) * (u > 0.55)), -0.155 + 0.02 * u, 0.93 - 0.24 * beats.ease(u / 0.55) + 0.24 * beats.ease((u - 0.55) / 0.45)))
    # nhịp tay: phủi so le nửa nhịp, quét xuống nhanh, đưa lên chậm
    w = lambda f: beats.ease((f - f0 + 10) / 10) * (1 - beats.ease((f - f1) / 14))  # noqa: E731
    for k in "RL":
        sd = -1 if k == "R" else 1
        m = m.but(**moves.hand_on(lambda f, k=k: hand(f, k), k, had=(-sd * 0.15, -0.35, -0.92), hap=(-sd * 0.35, 0.90, -0.2), root=m["root"], body=m.pose, curl=0.15, w=w, hold=False))
    return m
