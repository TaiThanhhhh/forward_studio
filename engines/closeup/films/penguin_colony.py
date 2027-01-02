"""Bờ băng Nam Cực của phim `penguin`: cả đàn đi hàng một (C03), bàn chân phẳng dưới bụng (C11), chân ép tuyết xuống thẳng (C12)."""
import math

import bpy
import events
import joins
import moves
import numpy as np
import penguin_kit as K
import places_kit as P
import props as Q
from mathutils import Vector

SUN = (-64, 17)


def snow_mat():
    return Q.grain("polar_snow", (0.60, 0.67, 0.78), (0.86, 0.89, 0.93), scale=3.2, bump=0.55, dist=0.008, rough=0.82)


def height(x, y):
    """Mặt tuyết: gần gốc phẳng có gợn gió thổi (sastrugi), xa dần thành gò."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    far = np.clip((np.hypot(x, y) - 5) / 18, 0, 1)
    wind = (P.fbm(x * 0.9 + y * 0.3, y * 3.4, 7, 4) - 0.5) * 0.050
    return wind * np.clip(np.hypot(x * 1.2, y * 0.25) / 1.0, 0.12, 1) + (P.fbm(x * 0.11, y * 0.11, 3, 4) - 0.5) * 1.5 * far


def one(x, y):
    return float(height(np.array([x]), np.array([y]))[0])


def berg(name, at, size, seed):
    """Tảng băng trôi: đỉnh bằng, vách dựng có rãnh, chân xanh."""
    a, h = np.linspace(0, math.tau, 72, endpoint=False), np.linspace(0, 1, 16)
    k, ice = Q.Kit(), Q.grain("berg_ice", (0.42, 0.62, 0.78), (0.86, 0.92, 0.97), scale=0.35, axis=(1, 1, 3), bump=0.8, dist=0.25, rough=0.5)
    rows = []
    for z in h:
        r = 1 + 0.45 * (P.fbm(np.cos(a) * 1.4 + 9, np.sin(a) * 1.4 + 9, seed, 4) - 0.5) + 0.10 * (P.fbm(a * 5, a * 0 + z * 1.5, seed + 2, 3) - 0.5) - 0.10 * z
        rows.append([(size[0] * r[i] * math.cos(q), size[1] * r[i] * math.sin(q), size[2] * z * (1 + 0.12 * math.sin(q + seed))) for i, q in enumerate(a)])
    rows.append([(0.02 * math.cos(q), 0.02 * math.sin(q), size[2] * 1.02) for q in a])
    k.grid(rows, ice, wrap=True)
    k.ob(name).location = at


def shore(S, wind=1.0, fine=None):
    """Bờ băng: đồng tuyết, biển sẫm có tảng băng trôi, núi tuyết xa, nắng thấp xiên và tuyết bay là là."""
    P.begin(S, far=1600.0, exposure=0.10)
    P.dome(S, sun=SUN, nishita=0.090, air=(0.70, 0.79, 0.90), sunny=(1.9, 1.35, 0.95), clouds=0.35, lit=(1.25, 1.10, 0.95))
    xs, ys = P.spread(2.2, 0.018 if fine else 0.035, 34, 1.07), P.spread(2.6, 0.018 if fine else 0.035, 46, 1.07)
    X, Y = np.meshgrid(xs, ys)
    P.field("snowfield", xs, ys, height(X, Y), snow_mat())
    sea = Q.grain("polar_sea", (0.012, 0.032, 0.050), (0.030, 0.070, 0.095), scale=1.3, axis=(1, 2.5, 1), bump=0.5, dist=0.05, rough=0.10)
    P.plane("sea", -700, 700, 30, 900, sea, -1.9)
    for i, (x, y, a, b, h) in enumerate(((-34, 92, 15, 9, 9), (26, 120, 22, 12, 12), (4, 210, 34, 16, 15), (-90, 190, 30, 14, 18), (78, 176, 20, 12, 10))):
        berg(f"berg{i}", (x, y, -2.0), (a, b, h), i + 3)
    P.hills("range", Q.grain("range_snow", (0.24, 0.30, 0.38), (0.84, 0.88, 0.94), scale=0.030, bump=0.9, dist=2.0, rough=0.9), y=640, height=150, width=1700, seed=9, scale=0.006, depth=240, base=-6, ridge=True)
    P.haze(S, 30, 1500)
    m = Q.col("drift", (0.90, 0.94, 1.0), rough=0.9, glow=0.10)
    for i, (z, v, r, n) in enumerate(((0.05, -2.9, 0.0017, 1500), (0.14, -2.2, 0.0024, 800), (0.55, -1.7, 0.0036, 420))):
        P.stream(S, f"snowdrift{i}", m, (9, 5, 0.10 + 0.5 * i), int(n * wind), (v, -0.35, 0.02), "flake", r, 0.02, 31 + i, (0, 2.7, z))
    P.sunlight(SUN, 4.2, (1.0, 0.86, 0.68), 0.7)


def crowd(S, rows, f0):
    """Những con đứng, đi phía sau: (x, y, hướng, tốc độ). Lưới nhẹ, mỗi con một nhịp."""
    for i, (x, y, a, v) in enumerate(rows):
        d = Vector((math.sin(a), -math.cos(a)))
        w = K.waddle(lambda s, x=x, y=y, d=d: (x + d.x * s, y + d.y * s), lambda g, v=v: v * (g - f0) / 30, ground=one, start=0.37 * i, size=0.93 + 0.05 * (i % 4))
        turn = (lambda g, w=w, i=i: K.looking(w(g), 0.06 * math.sin(g * 0.05 + i), 0.45 * math.sin(g * 0.031 + i * 2.1) ** 3)) if v < 0.05 else w
        K.bird(S, f"far{i}", turn, hairs=0, seed=i)


# ================================================================ C03: cả đàn đi hàng một về phía ống kính
def line_up(S):
    f0 = S.f("C03", 0)
    path = lambda s: (0.34 * math.sin((s - 1.2) * 0.55), 0.9 - s)  # noqa: E731
    go = lambda k: (lambda g: 0.50 * (g - f0) / 30 - 0.62 * k)  # noqa: E731
    know = S.f("C03", "know")
    first = K.waddle(path, go(0), ground=one)
    lead = lambda g: K.looking(first(g), 0.10 * moves.act.ease((g - know + 6) / 12), 0.42 * moves.act.ease((g - know + 8) / 12))  # noqa: E731
    S.track("lead", lambda g: lead(g)["root"].to_translation() + Vector((0, 0, 0.36)))
    if S.ghost:
        return
    shore(S)
    joins.sweep(S, K.lens_belly("join_belly_in"), "C03", "in", far=0.055, path=(0.135, 0.0), spin=0.25, tilt=(-1.57, 0, 0))
    joins.gust(S, "C03", "out", K.lens_snow(), seed=5)                                # gió thốc tuyết kín khung
    K.bird(S, "lead", lead)
    for k in range(1, 8):
        K.bird(S, f"row{k}", K.waddle(path, go(k), ground=one, start=0.31 * k, size=0.94 + 0.04 * (k % 3)), hairs=42000 if k < 3 else 0, seed=k)
    crowd(S, [(-1.6, 3.2, 0.9, 0.0), (-2.1, 3.9, 0.2, 0.0), (-1.2, 4.6, -0.7, 0.0), (1.9, 4.4, -1.1, 0.0), (2.6, 5.4, 0.5, 0.0), (2.2, 6.3, 2.0, 0.0), (-3.2, 6.8, 1.3, 0.30), (3.6, 7.6, -1.4, 0.28)], f0)


# ================================================================ C11: bước tí hon, chân phẳng ngay dưới bụng
def belly(S):
    f0, tiny = S.f("C11", 0), S.f("C11", "tiny")
    w = K.waddle(lambda s: (0.0, 0.55 - s), lambda g: 0.34 * (g - f0) / 30, ground=one)
    S.track("belly", lambda g: w(g)["root"].to_translation() + Vector((0, 0, 0.12)))
    S.track("bird", lambda g: w(g)["root"].to_translation() + Vector((0, 0, 0.36)))
    ev = events.happen(S, "step", tiny, w(tiny)["root"].to_translation(), 0.3)
    if S.ghost:
        return
    shore(S, fine=True)
    K.bird(S, "bird", w, hairs=120000)
    crowd(S, [(-0.95, 2.1, 0.15, 0.30), (1.05, 2.5, -0.1, 0.30), (-1.9, 3.7, 0.6, 0.0), (2.2, 4.0, -0.8, 0.0), (0.35, 4.3, 0.0, 0.26)], f0)
    events.puff(S, "powder", ev, (0.88, 0.92, 0.97), n=160, r=(0.0003, 0.0013), wide=0.035, up=0.25, floor=one(0, 0.1))


def print_(X, Y, cx, cy, a, deep):
    """Dấu bàn chân ba ngón có màng: lún thẳng xuống, gờ tuyết đều quanh mép, không có vệt kéo."""
    u, v = (X - cx) * math.cos(a) + (Y - cy) * math.sin(a), -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
    fwd = np.clip((0.030 - v) / 0.085, 0, 1)
    half = 0.011 + 0.029 * fwd
    toes = 0.011 * (0.5 + 0.5 * np.cos(np.clip(u / np.maximum(half, 1e-4), -1, 1) * 2 * math.pi))
    d = np.maximum(np.maximum(abs(u) - half, v - 0.030), -0.050 - toes - v)
    near = np.exp(-((d - 0.0050) / 0.0042) ** 2)
    return -deep / (1 + np.exp(np.clip(d / 0.0014, -40, 40))) + 0.0026 * near


# ================================================================ C12: bàn chân ép tuyết xuống thẳng, vết in nguyên
def press(S):
    down = S.f("C12", "down")
    z0, here = 0.0, Vector((0.043, 0.0))
    land = down - 5
    yaw = 0.14

    def pose(g):
        u, off = moves.act.ease((g - land + 20) / 20), 0.0
        arc = 0.050 * math.sin(math.pi * u) * (1 - u * 0.4) + 0.075 * math.sin(math.pi * min(1, off) * 0.5)
        sink = 0.016 * moves.act.ease((g - land) / 10)
        load = moves.act.ease((g - land + 2) / 12) * (1 - off)
        at = Vector((here.x, here.y + 0.075 * (1 - u) - 0.085 * off, z0 + arc + 0.004 - sink * (1 - off)))
        x = 0.012 - 0.018 * (1 - load) + 0.0
        return {"root": K.root((x, 0.014 - 0.03 * off, z0 - 0.5 * sink * load)), "shift": (0.016 * load, 0, -0.004 * load), "body": (0.04, 0.05 * off, 0.13 * load - 0.03), "neck": (0, 0, -0.06 * load), "head": (0.16, 0, -0.05 * load),
                "wing": {"R": (0.34, -0.1), "L": (0.30, -0.1)}, "foot": {"L": ("W", at, (0.24 * math.sin(math.pi * u) * (1 - off) + 0.35 * off * (1 - off) * 2, 0, yaw)), "R": ("W", Vector((-0.045, 0.02, z0 - 0.008)), (0, 0, -yaw))}, "tail": (0, 0, 0)}
    S.track("foot", lambda _g: Vector((0.043, -0.012, 0.012)))
    S.track("bird", lambda _g: Vector((0.01, 0, 0.30)))
    S.track("print", lambda _g: Vector((0.043, -0.012, -0.008)))
    if S.ghost:
        return
    shore(S, 0.7)
    for ob in [q for q in bpy.data.objects if q.name.startswith("snowfield")]:          # mảng tuyết mịn thay chỗ quanh chân
        for v in ob.data.vertices:
            if abs(v.co.x) < 0.40 and abs(v.co.y) < 0.40:
                v.co.z -= 0.06
    xs, ys = np.linspace(-0.46, 0.46, 330), np.linspace(-0.46, 0.46, 330)
    X, Y = np.meshgrid(xs, ys)
    edge = np.clip((np.maximum(abs(X), abs(Y)) - 0.28) / 0.17, 0, 1)
    flat = 0.0045 * (P.fbm(X * 14, Y * 22, 5, 5) - 0.5) + height(X, Y) * edge

    hole = lambda *q: print_(X, Y, *q)  # noqa: E731
    old = hole(-0.045, 0.02, -yaw, 0.011) + hole(0.047, 0.165, yaw, 0.014) + hole(-0.046, 0.26, -yaw, 0.014)
    ob = P.field("fresh", xs, ys, flat + old, snow_mat())
    ob.shape_key_add(name="base")
    key, new = ob.shape_key_add(name="print"), hole(0.043, 0.0, yaw, 0.016)
    co = np.empty(len(ob.data.vertices) * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    ix, iy = np.rint((co[:, 0] + 0.46) / 0.92 * 329).astype(int), np.rint((co[:, 1] + 0.46) / 0.92 * 329).astype(int)
    co[:, 2] += new[iy, ix]
    key.data.foreach_set("co", co.ravel())
    S.value(key, "value", lambda g: float(moves.act.ease((g - land) / 10)))
    K.bird(S, "bird", pose, hairs=130000)
    ev = events.happen(S, "step", land, Vector((0.043, -0.012, 0.0)), 0.25)
    events.puff(S, "powder", ev, (0.90, 0.93, 0.98), n=130, r=(0.0002, 0.0009), wide=0.045, up=0.16, floor=0.002)


# ================================================================ C12 (đoạn sau): chim đi xa dần, để lại hàng vết chân nguyên vẹn
def prints(S):
    f0 = S.f("C12", "handle")
    speed, back = 0.36, 1.05
    w = K.waddle(lambda s: (0.02 * math.sin(s * 3), -0.62 + s), lambda g: back + speed * (g - f0) / 30)
    S.track("bird", lambda g: w(g)["root"].to_translation() + Vector((0, 0, 0.20)))
    S.track("print", lambda _g: Vector((0.02, -0.15, 0.0)))
    if S.ghost:
        return
    shore(S, 0.5)
    for ob in [q for q in bpy.data.objects if q.name.startswith("snowfield")]:
        for v in ob.data.vertices:
            if abs(v.co.x) < 0.50 and -0.90 < v.co.y < 1.0:
                v.co.z -= 0.07
    xs, ys = np.linspace(-0.56, 0.56, 300), np.linspace(-0.96, 1.06, 540)
    X, Y = np.meshgrid(xs, ys)
    edge = np.clip(np.maximum((abs(X) - 0.36) / 0.18, np.maximum((Y - 0.86) / 0.18, (-0.76 - Y) / 0.18)), 0, 1)
    Z = 0.0045 * (P.fbm(X * 14, Y * 22, 5, 5) - 0.5) + height(X, Y) * edge
    seen = set()
    for g in np.linspace(f0 - 30 * back / speed, f0, 260):                          # mọi chỗ chân đã đứng trước khi vào cảnh
        for q, (kind, at, turn) in w(float(g))["foot"].items():
            key = (q, round(at.x, 3), round(at.y, 3))
            if kind == "W" and abs(at.z) < 1e-4 and key not in seen:
                seen.add(key)
                if abs(at.x) < 0.3 and -0.72 < at.y < 0.80:
                    Z = Z + print_(X, Y, at.x, at.y, turn[2], 0.016)
    P.field("fresh", xs, ys, Z, snow_mat())
    K.bird(S, "bird", w, hairs=70000)


STAGES = {"line_up": line_up, "belly": belly, "press": press, "prints": prints}
