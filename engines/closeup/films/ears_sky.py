"""Ngoài trời và trên bàn ăn của phim `ears`: máy bay leo qua đỉnh núi tuyết (C07), hạ xuống trên biển mây (C10); chai nước và hộp sữa chua phồng lên rồi móp lại."""
import math

import beats
import ears_join as J
import ears_people as H
import ears_plane as C
import numpy as np
import places_air as PA
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector


# ================================================================ máy bay nhìn từ ngoài, mũi về −y, dài 38 m
def _wing(k, skin, lead, root, tip, chord, thick, n=18, up=(0, 0, 1)):
    """Cánh thuôn từ root tới tip: chord, thick = (gốc, ngọn)."""
    rows, up = [], Vector(up)
    for u in np.linspace(0, 1, n):
        p, c, t = Vector(root).lerp(Vector(tip), u), chord[0] + (chord[1] - chord[0]) * u, thick[0] + (thick[1] - thick[0]) * u
        rows.append([tuple(p + Vector((0, 0.5 * c * (1 - math.cos(a)) - 0.25 * c, 0)) + up * (0.5 * t * math.sin(a) * (1.25 - 0.75 * 0.5 * (1 - math.cos(a))))) for a in np.linspace(0, math.tau, 40, endpoint=False)])
    k.grid(rows, lambda _c, _i, j: lead if j < 3 or j > 36 else skin, wrap=True)
    end = rows[-1]
    c = tuple(sum((Vector(q) for q in end), Vector()) / len(end))
    k.add([c, *end], [(0, j + 1, (j + 1) % len(end) + 1) for j in range(len(end))], skin)


def jet(name="jet", gear=False, flap=0.0):
    """Máy bay chở khách hai động cơ: thân, hàng cửa sổ, buồng lái, cánh xuôi có đầu cánh vểnh, động cơ, đuôi sơn màu."""
    root = Q.empty(name)
    white, belly_ = Q.grain("jet_white", (0.70, 0.71, 0.72), (0.80, 0.80, 0.79), scale=0.6, bump=0.03, rough=0.28, coat=0.6), Q.col("jet_grey", (0.42, 0.44, 0.47), rough=0.35, coat=0.4)
    alu, dark, blue = Q.col("jet_alu", (0.68, 0.69, 0.70), rough=0.18, metal=0.95), Q.col("jet_glass", (0.012, 0.016, 0.024), rough=0.10, coat=0.8), Q.col("jet_blue", (0.045, 0.20, 0.34), rough=0.28, coat=0.6)
    k, r = Q.Kit(), 1.98
    ys = np.concatenate([np.linspace(-19, -12.5, 24), np.linspace(-12, 8, 24), np.linspace(8.5, 19, 22)])

    def shape(y):
        if y < -12.5:
            u = (y + 19) / 6.5
            return r * math.sqrt(max(0.0, 1 - (1 - u) ** 2.1)) * 0.995 + 0.02, -0.55 * (1 - u) ** 2
        if y > 8:
            u = (y - 8) / 11
            return r * (1 - u ** 1.6) + 0.22 * u, 1.25 * u ** 1.5
        return r, 0.0
    rows = []
    for y in ys:
        q, dz = shape(float(y))
        rows.append([(q * math.sin(a), float(y), q * 1.04 * math.cos(a) + dz) for a in np.linspace(0, math.tau, 72, endpoint=False)])
    k.grid(rows, lambda c, _i, _j: belly_ if c[2] < -0.95 and c[1] < 9 else blue if c[1] > 13.2 - 1.3 * c[2] and c[1] > 10 else white, wrap=True)
    for sd in (-1, 1):
        for y in np.arange(-11.2, 9.0, 0.53):                                      # cửa sổ khách
            if abs(y + 0.6) < 0.3:
                continue
            k.box((0.03, 0.23, 0.33), (sd * (r - 0.055), float(y), 0.48), dark, 0.010, (0, sd * 0.24, 0))
        for y in (-12.6, 9.4):                                                     # khung cửa lên xuống
            k.box((0.03, 0.80, 1.75), (sd * (shape(y)[0] - 0.02), y, 0.20 + shape(y)[1]), belly_, 0.01).box((0.035, 0.74, 1.69), (sd * (shape(y)[0] - 0.017), y, 0.20 + shape(y)[1]), white, 0.01)
        for a, y, w in ((0.24, -17.35, 0.62), (0.70, -17.05, 0.52), (1.08, -16.55, 0.45)):      # kính buồng lái
            q, dz = shape(y)
            k.box((w, 0.05, 0.40), (sd * q * math.sin(a) * 0.985, y - 0.02, q * 1.04 * math.cos(a) + dz - 0.02), dark, 0.02, (-0.95 + 0.25 * a, 0, sd * a * 1.05))
        tip = (sd * 16.6, 7.2, 1.35)
        _wing(k, white, alu, (sd * 1.2, -1.6, -1.15), tip, (6.9, 1.7), (0.85, 0.20))
        _wing(k, blue, alu, tip, (sd * 17.3, 8.7, 3.5), (1.7, 0.65), (0.18, 0.08), 8, (sd * 1.0, 0, -0.1))
        _wing(k, white, alu, (sd * 0.5, 14.9, 1.35), (sd * 6.2, 18.1, 1.95), (3.4, 1.2), (0.36, 0.12))
        ey, ez = -2.9, -2.05                                                       # động cơ
        k.lathe([(1.02, 1.3), (1.10, 0.15), (1.02, -0.02), (0.90, 0.10), (0.86, 0.9), (0, 0.9)], white, (sd * 5.6, ey, ez), "Y", 48)
        k.lathe([(1.02, 0.12), (1.075, 0.02), (1.02, -0.05), (0.93, 0.02), (0.91, 0.12)], alu, (sd * 5.6, ey, ez), "Y", 48)
        k.lathe([(1.10, 0.15), (1.16, 1.5), (1.02, 3.1), (0.60, 3.6), (0.52, 4.3), (0.18, 4.9), (0, 5.0)], white, (sd * 5.6, ey, ez), "Y", 48)
        k.lathe([(0, 0.35), (0.16, 0.55), (0.26, 0.85)], alu, (sd * 5.6, ey, ez), "Y", 24)
        for i in range(22):
            q = i * math.tau / 22
            k.box((0.10, 0.16, 0.62), (sd * 5.6 + 0.55 * math.sin(q), ey + 0.72, ez + 0.55 * math.cos(q)), alu, 0.01, (0, q, 0.5))
        k.box((0.22, 3.4, 0.9), (sd * 5.6, ey + 2.5, ez + 1.1), white, 0.08, (-0.10, 0, 0))
        if flap:
            mx = Matrix.Translation((0, 0, 0))
            for a, b in ((0.16, 0.42), (0.46, 0.72)):
                row = []
                for u in np.linspace(a, b, 8):
                    p, c = Vector((sd * 1.2, -1.6, -1.15)).lerp(Vector(tip), u), 6.9 - 5.2 * u
                    row.append([tuple(mx @ (p + Vector((0, 0.72 * c + e * 0.26 * c * math.cos(flap), -0.03 - e * 0.26 * c * math.sin(flap) + t * 0.07)))) for e, t in ((0, -1), (0, 1), (0.5, 0.9), (1, 0), (0.5, -0.9))])
                k.grid(row, belly_, wrap=True)
    _wing(k, blue, alu, (0, 13.3, 1.9), (0, 18.3, 8.3), (5.0, 2.0), (0.46, 0.18), 16, (1, 0, 0))
    if gear:
        steel, tyre = Q.col("gear_steel", (0.55, 0.56, 0.58), rough=0.3, metal=0.9), Q.col("gear_tyre", (0.018, 0.018, 0.020), rough=0.8)
        for x, y, top in ((0, -13.2, -1.7), (-3.1, 1.9, -1.2), (3.1, 1.9, -1.2)):
            k.tube([(x, y, top), (x, y, -3.35)], 0.13, steel, n=14)
            k.tube([(x, y + 0.1, -2.9), (x * 0.72, y + 0.9 if x == 0 else y, top)], 0.07, steel, n=10)
            for sd in (-1, 1):
                k.lathe([(0.20, -0.15), (0.50, -0.17), (0.56, -0.08), (0.56, 0.08), (0.50, 0.17), (0.20, 0.15)], tyre, (x + 0.32 * sd, y, -3.45), "X", 36)
    k.ob(f"{name}_body", root)
    return root


def alps(seed=5):
    """Khối núi tuyết cạnh đường bay: sống đá nhọn, tuyết đọng ở chỗ thoải. Đỉnh ở gần gốc, cao 0."""
    xs, ys = np.linspace(-2600, 2600, 330), np.linspace(-3600, 3600, 420)
    X, Y = np.meshgrid(xs, ys)
    wx, wy = X + 260 * (P.fbm(X / 700, Y / 700, seed + 9, 3) - 0.5), Y + 260 * (P.fbm(X / 700, Y / 700, seed + 11, 3) - 0.5)
    ridge = lambda s, k, o: (1 - np.abs(2 * P.fbm(wx / s, wy / s, seed + k, o) - 1))  # noqa: E731
    d = np.hypot(X / 1.0, Y / 1.35)
    Z = -40 - 0.78 * d + 620 * (ridge(900, 1, 4) ** 2.2 - 0.55) * np.clip(d / 900, 0.15, 1) + 120 * (ridge(260, 2, 4) ** 1.8 - 0.4)
    m = Q.grain("alp", (0.12, 0.11, 0.115), (0.24, 0.22, 0.21), scale=0.02, bump=0.8, dist=6.0, rough=0.9)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Normal"], sep.inputs[0])
    n = R._noise(nt, R._coords(nt), 0.012, 5, 0.6)
    import body_kit as BK  # noqa: PLC0415
    fac = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", BK.math_(nt, "ADD", sep.outputs[2], BK.math_(nt, "MULTIPLY", n, 0.5)), 0.88), 9.0, clamp=True)
    mix, src = nt.nodes.new("ShaderNodeMix"), p.inputs["Base Color"].links[0].from_socket
    mix.data_type = "RGBA"
    nt.links.new(fac, mix.inputs[0])
    nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (0.86, 0.89, 0.94, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return P.field("alps", xs, ys, Z, m)


def climb(S):
    """Máy bay ngóc mũi leo lên ngang đỉnh núi tuyết rồi vượt qua."""
    f0, eight = S.f("C07", 0), S.f("C07", "eightthousandfoot")
    bob = lambda g: Vector((0.5 * math.sin(g * 0.05), 0, 0.35 * math.sin(g * 0.083)))  # noqa: E731
    S.track("jet", bob)
    if S.ghost:
        return
    PA.sky(S, "day", speed=lambda g: -0.5 * (g - f0), wisps=False, density=0.8)
    S.near = 0.5
    body = jet()
    S.move(body, lambda g: Matrix.Translation(bob(g)) @ Matrix.Rotation(math.radians(-11), 4, "X") @ Matrix.Rotation(math.radians(1.5 * math.sin(g * 0.04)), 4, "Y"))
    rock = alps()
    S.move(rock, lambda g: Vector((1150, -700 + 5.2 * (g - f0), 130 - 1.9 * (g - f0))))
    _ = eight


def descend(S):
    """Hạ cánh tà, thả bánh, chúi xuống giữa các đám mây lúc nắng xiên."""
    f0 = S.f("C10", 0)
    bob = lambda g: Vector((0.4 * math.sin(g * 0.06), 0, 0.3 * math.sin(g * 0.09)))  # noqa: E731
    S.track("jet", bob)
    if S.ghost:
        return
    PA.sky(S, "sunset", speed=lambda g: 0.9 * (g - f0), wisps=False, density=1.0)
    S.near = 0.5
    body = jet(gear=True, flap=0.6)
    S.move(body, lambda g: Matrix.Translation(bob(g)) @ Matrix.Rotation(math.radians(5), 4, "X"))
    J.cloud(S, "C10", "in")


# ================================================================ bàn ăn cạnh cửa sổ
TRAY = (0.0, 0.440, 0.700)
BOTTLE, CUP = Vector((0.095, 0.395, 0.7125)), Vector((-0.050, 0.445, 0.7125))


def tray_set(S, swell, *, dusk=False):
    """Bàn ăn gập xuống từ lưng ghế trước, cạnh cửa sổ; chai nước và hộp sữa chua. swell 1 = phồng, −1 = móp."""
    S.track("lid", lambda _g: CUP + Vector((0, 0, 0.062)))
    S.track("pair", lambda _g: (BOTTLE + CUP) / 2 + Vector((0, 0, 0.065)))
    if S.ghost:
        return
    P.begin(S, far=40000.0, exposure=0.10)
    S.near = 0.01
    if dusk:
        C.dusk(S, nishita=0.07, sunny=(2.6, 1.1, 0.5))
    else:
        P.dome(S, sun=(58, 28), nishita=0.10, air=(0.50, 0.66, 0.88), clouds=0.5)
    P.sunlight((58, 24) if not dusk else (62, 9), 5.0 if not dusk else 4.0, (1.0, 0.94, 0.84) if not dusk else (1.0, 0.56, 0.30), 0.5)
    C.wing(S, flap=24 if dusk else 0)
    if not dusk:                                                                   # ngoài cửa sổ: chính ngọn núi vừa bay ngang
        S.move(alps(), lambda g: Vector((2300, 200 + 5.2 * (g - S.film[0]), 260)))
    m = C.cabin(S, rows=(0, 1), light="day" if not dusk else "dusk")
    k = Q.Kit()
    x, y, z = TRAY
    top = Q.grain("tray_top", (0.44, 0.45, 0.46), (0.52, 0.53, 0.54), scale=300, bump=0.10, dist=0.0002, rough=0.42)
    k.box((0.41, 0.255, 0.016), (x, y, z + 0.002), top, 0.007)
    for a in np.linspace(0, math.tau, 2, endpoint=False):
        k.box((0.022, 0.26, 0.030), (x + 0.215 * math.cos(a), y - 0.07, z - 0.006), m["steel"], 0.006)
    k.box((0.40, 0.010, 0.012), (x, y + 0.122, z + 0.0125), top, 0.004).box((0.010, 0.25, 0.012), (x - 0.200, y, z + 0.0125), top, 0.004).box((0.010, 0.25, 0.012), (x + 0.200, y, z + 0.0125), top, 0.004)
    k.ob("tray")
    for ob in H.bottle(S, lambda g: -swell(g)):
        ob.location = BOTTLE
    water = Q.Kit().lathe([(0, 0.004), (0.0235, 0.004), (0.0292, 0.010), (0.0292, 0.072), (0.0285, 0.0725), (0, 0.072)], Q.clear_glass("bottle_water", (0.86, 0.94, 0.96), ), n=64).ob("bottle_water")
    S.move(water, lambda g: Matrix.Translation(BOTTLE) @ Matrix.Diagonal((1 - 0.16 * max(0, -swell(g)), 1 - 0.16 * max(0, -swell(g)), 1 + 0.16 * max(0, -swell(g)) + 0.03 * math.sin(g * 0.5) * 0.3, 1)), scale=True)
    for ob in H.yogurt(S, swell):
        ob.location = CUP
    nap = Q.Kit().grid([[(-0.155 + 0.10 * u, 0.375 + 0.11 * v, 0.7112 + 0.0022 * math.sin(u * 9 + v * 5) * u * v + 0.0012) for u in np.linspace(0, 1, 20)] for v in np.linspace(0, 1, 20)], Q.fabric("napkin", (0.72, 0.70, 0.66), 900)).ob("napkin")
    nap.visible_shadow = True
    P.soft((-0.55, 0.9, 1.35), (0.02, 0.43, 0.76), 3.2, (1.0, 0.95, 0.88), 0.5)


def swell(S):
    eight, end = S.f("C07", "eightthousandfoot"), S.f("C07", 1.0)
    u = lambda g: beats.ease((g - eight + 4) / (end - eight - 10))  # noqa: E731
    tray_set(S, lambda g: 0.10 + 0.90 * u(g) + 0.03 * math.sin(g * 0.7) * u(g))


def crush(S):
    f0, hard, end = S.f("C10", 0), S.f("C10", "down"), S.f("C10", 1.0)
    a, b = beats.stroke(hard, up=9, hold=900, wind=0.0, hard=0.8), beats.stroke(min(end - 12, hard + 16), up=6, hold=900, wind=0.0, hard=0.8)
    tray_set(S, lambda g: -(0.10 + 0.50 * a(g) + 0.40 * b(g)) + 0.05 * beats.ring(g - hard, 5, 9), dusk=True)
    _ = f0


STAGES = {"climb": climb, "descend": descend, "swell": swell, "crush": crush}
