"""Các cảnh trong phòng thí nghiệm của phim `quicksand`: pha cát lún, máy đo độ chảy, cân hai đĩa, hạt nhẹ trên bàn rung, nút bấc. Mặt bàn z = 0,78."""
import math

import beats
import belly_lab as L
import belly_pool as BP
import belly_water as BW
import bpy
import events
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import quicksand_kit as K
import real
from mathutils import Matrix, Vector
from props import col, Kit

DESK, CY = L.DESK, 0.34


def slurry(name="quick_slurry", wet=(0.066, 0.052, 0.037), dry=(0.140, 0.112, 0.080)):
    """Cát lún trong phòng lab: bột xám nâu nhão, bóng nước."""
    return Q.grain(name, wet, dry, scale=55, bump=0.25, dist=0.0012, rough=0.24, coat=0.5)


def light(at=(0, CY, 1.0), k=1.0):
    P.soft((-0.9, -0.9, 1.7), at, 17 * k, (1.0, 0.94, 0.86), 0.7)
    P.soft((1.0, 1.0, 1.9), at, 14 * k, (0.80, 0.90, 1.0), 0.9)


def pane():
    return Q.clear_glass("jar_glass", (0.94, 0.98, 0.97))


def cylinder(S, r, z0, high, fn, mat, name):
    """Khối nhão trong bình tròn: mặt trên fn(x, y, khung) quanh 0, thành đứng xuống đáy."""
    nr, na = 22, 72
    a, q = np.linspace(0, math.tau, na, endpoint=False), np.linspace(0, 1, nr) * r
    A, Q_ = np.meshgrid(a, q)
    X, Y = Q_ * np.cos(A), Q_ * np.sin(A)

    def co(g):
        top = np.stack([X, Y + CY, z0 + high(g) + fn(X, Y, g)], -1)
        foot = np.stack([X[-1], Y[-1] + CY, np.full(na, z0)], -1)[None]
        return np.concatenate([top, foot]).reshape(-1, 3)
    return BW.morph(S, name, co, BW.grid_faces(nr + 1, na, True), mat, shadow=True)


# ================================================================ C05: cát mịn, sét, nước mặn đổ chung một bình
def mixing(S):
    a, sand, clay, water, end = S.f("C05", 0), S.f("C05", "sand"), S.f("C05", "clay"), S.f("C05", "salty"), S.f("C05", 1.0)
    rb, zb = 0.115, DESK + 0.012
    S.track("bowl", lambda _g: Vector((0, CY, zb + 0.09)))
    pours = (("sand", sand, -1, (0.58, 0.43, 0.25), 0.05), ("clay", clay, 1, (0.36, 0.33, 0.30), 0.03), ("brine", water, -1, None, 0.05))
    span = 20
    if S.ghost:
        return
    L.desk(S)
    k = Kit().lathe([(0, 0), (rb + 0.004, 0), (rb + 0.006, 0.008), (rb + 0.006, 0.20), (rb + 0.002, 0.20), (rb + 0.002, 0.010), (0, 0.010)], pane(), (0, CY, DESK + 0.001), n=80)
    k.ob("mix_glass")
    rise = lambda g: 0.004 + sum(h * beats.ease((g - f) / span) for _n, f, _s, _c, h in pours)  # noqa: E731
    stir = lambda g: beats.ease((g - water - 8) / 12)  # noqa: E731
    swirl = lambda X, Y, g: 0.006 * np.sin(3 * np.arctan2(Y, X) + 26 * np.hypot(X, Y) / rb - g * 0.5) * np.hypot(X, Y) / rb * stir(g) - 0.016 * stir(g) * (1 - np.hypot(X, Y) / rb) + 0.010 * (1 - stir(g)) * (1 - (np.hypot(X, Y) / rb) ** 2) * min(1, max(0, (g - sand) / 12))  # noqa: E731
    m = slurry("mix_slurry", (0.036, 0.028, 0.020), (0.088, 0.070, 0.050))
    body = cylinder(S, rb, zb, rise, swirl, m, "mix_body")
    S.move(body, lambda _g: Vector((0, 0, 0)))
    rnd = np.random.default_rng(4)
    for name, f, s, c, _h in pours:                                                  # mỗi lọ nghiêng rồi đổ thành dòng
        fill = Q.grain(f"{name}_fill", tuple(v * 0.7 for v in c), c, scale=220, bump=0.4, dist=0.0006, rough=0.9) if c else Q.clear_glass("brine_fill", (0.86, 0.95, 0.97))
        root = Q.empty(f"{name}_jar")
        Kit().lathe([(0, 0), (0.040, 0), (0.043, 0.006), (0.043, 0.095), (0.036, 0.108), (0.036, 0.118), (0.033, 0.118), (0.033, 0.106), (0.040, 0.094), (0.040, 0.008), (0, 0.006)], pane(), n=48).lathe([(0, 0.008), (0.039, 0.008), (0.039, 0.072), (0, 0.074)], fill, n=40).ob(f"{name}_glass", root)
        rest = Vector((s * 0.27, CY + (0.02 if name != "brine" else 0.16), DESK + 0.001))
        mouth = Vector((s * 0.040, CY, DESK + 0.245))
        go = beats.stroke(f + 2, up=9, hold=span - 4, down=12, wind=0.0)

        def jar(g, s=s, go=go, rest=rest, mouth=mouth):
            u = go(g)
            tip = Matrix.Rotation(-s * 1.95 * u, 4, "Y")
            lip = tip @ Vector((-s * 0.036, 0, 0.118))
            return Matrix.Translation(rest.lerp(mouth - lip, u) + Vector((0, 0, 0.10 * 4 * u * (1 - u)))) @ tip
        S.move(root, jar)
        n = 420 if c else 260
        t0, off = rnd.uniform(0, span, n), np.stack([rnd.normal(0, 0.0045, n), rnd.normal(0, 0.0045, n)], 1)

        def fall(g, f=f, t0=t0, off=off, mouth=mouth, big=0.0017 if c else 0.0030):
            t = (g - f - 2 - t0) / 30
            z = mouth.z - 0.5 * 9.8 * np.clip(t, 0, 1) ** 2
            on = (t > 0) & (z > zb + rise(g))
            return np.stack([np.where(on, mouth.x + off[:, 0] * (1 + 9 * np.clip(t, 0, 1)), 0), np.where(on, mouth.y + off[:, 1] * (1 + 9 * np.clip(t, 0, 1)), CY), np.where(on, z, zb)], 1), np.where(on, big, 1e-5)
        BW.beads(S, f"{name}_drop", fall, fill, sub=1)
    rod = Kit().lathe([(0, 0), (0.0045, 0.002), (0.0045, 0.27), (0, 0.272)], pane(), n=20).ob("glass_rod")
    way = lambda g: (g - water) * 0.42  # noqa: E731
    S.move(rod, lambda g: Matrix.Translation((0.060 * math.cos(way(g)), CY + 0.060 * math.sin(way(g)), zb + 0.006 + 0.30 * (1 - stir(g)))) @ Matrix.Rotation(0.22, 4, Vector((-math.sin(way(g)), math.cos(way(g)), 0))))
    light(k=1.1)
    del a, end
    amber = Q.grain("join_quartz", (0.44, 0.17, 0.020), (0.66, 0.30, 0.050), scale=70, bump=0.5, dist=0.0015, rough=0.25, coat=0.5)
    joins.sweep(S, Kit().ball((0, 0, 0), 0.046, amber, 24, (1, 0.94, 0.9)).ob("join_grain_out"), "C05", "out")      # một hạt cát trôi sát ống kính


# ================================================================ C08: nhấn mạnh thêm một chút, khối đặc bỗng chảy
def shear(S):
    a, one, flow, fast = S.f("C08", 0), S.f("C08", "percent"), S.f("C08", "flow"), S.f("C08", "million")
    rate = lambda g: 0.0006 * (g - a) if g < flow else 0.0006 * (flow - a) + 0.62 * ((g - flow) - 12 * (1 - math.exp(-(g - flow) / 12)))  # noqa: E731
    speed = lambda g: 0.0 if g < flow else 1 - math.exp(-(g - flow) / 12)  # noqa: E731
    S.track("cup", lambda _g: Vector((0, CY, DESK + 0.11)))
    S.track("dial", lambda _g: Vector((0.30, CY + 0.075, DESK + 0.30)))
    if S.ghost:
        return
    L.desk(S)
    steel, blk, white = col("vane_steel", (0.56, 0.57, 0.58), rough=0.22, metal=1.0), col("rheo_black", (0.03, 0.032, 0.036), rough=0.4), col("rheo_white", (0.64, 0.65, 0.65), rough=0.36, coat=0.3)
    k = Kit().box((0.26, 0.30, 0.05), (0, CY + 0.05, DESK + 0.026), white, 0.014).box((0.07, 0.07, 0.44), (0, CY + 0.17, DESK + 0.24), white, 0.014).box((0.13, 0.24, 0.13), (0, CY + 0.08, DESK + 0.43), white, 0.020)
    k.box((0.09, 0.002, 0.05), (0, CY - 0.041, DESK + 0.44), blk, 0.001)
    k.ob("rheometer")
    rc, z0 = 0.075, DESK + 0.056
    Kit().lathe([(0, 0), (rc + 0.004, 0), (rc + 0.004, 0.105), (rc + 0.001, 0.105), (rc + 0.001, 0.004), (0, 0.004)], pane(), (0, CY, z0), n=72).ob("rheo_glass")

    def top(X, Y, g):
        r, t, v = np.hypot(X, Y) / rc, np.arctan2(Y, X), speed(g)
        lump = 0.007 * (P.fbm(X * 60 + 5, Y * 60, 3, 4) - 0.5) * (1 - v)
        return lump - 0.020 * v * np.exp(-(r / 0.42) ** 2) + 0.007 * v * r ** 2 + 0.0035 * v * np.sin(2 * t - rate(g) * 0.8 + 7 * r) * r
    cylinder(S, rc, z0 + 0.005, lambda _g: 0.076, top, slurry("rheo_slurry"), "rheo_body")
    v = Kit().lathe([(0, 0), (0.005, 0), (0.005, 0.28), (0, 0.28)], steel, n=24)
    for i in range(4):
        v.box((0.052, 0.0022, 0.050), (0, 0, 0.032), steel, 0.0006, mx=Matrix.Rotation(i * math.pi / 4, 4, "Z"))
    v.box((0.020, 0.020, 0.020), (0, 0, 0.16), blk, 0.003)
    v.box((0.006, 0.002, 0.016), (0.0, -0.0112, 0.16), col("mark_red", (0.75, 0.06, 0.03), rough=0.5), 0.0005)
    S.move(v.ob("vane"), lambda g: Matrix.Translation((0, CY, z0 + 0.030)) @ Matrix.Rotation(rate(g), 4, "Z"))
    L.gauge(S, 0.30, DESK + 0.30, lambda g: max(0.02, 0.97 * speed(g)), lambda g: 0.02 + 0.95 * speed(g) + 0.008 * math.sin(g * 1.3) * speed(g), "flow")
    Kit().box((0.03, 0.05, 0.20), (0.30, CY + 0.10, DESK + 0.10), blk, 0.004).box((0.12, 0.14, 0.014), (0.30, CY + 0.10, DESK + 0.008), blk, 0.004).ob("gauge_stand")
    w = Kit().lathe([(0, 0), (0.021, 0), (0.021, 0.012), (0.006, 0.014), (0.006, 0.020), (0, 0.021)], col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), n=36)         # quả cân nhỏ xíu đặt thêm: "one percent"
    put = lambda g: beats.ease((g - one + 9) / 9)  # noqa: E731
    S.move(w.ob("one_percent_weight"), lambda g: Vector((0.0, CY + 0.08, DESK + 0.496 + 0.16 * (1 - put(g)))))
    Kit().lathe([(0, 0), (0.040, 0), (0.040, 0.030), (0.010, 0.034), (0.010, 0.046), (0, 0.047)], col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), (0.0, CY + 0.145, DESK + 0.496), n=40).ob("big_weight")
    light(k=1.1)
    del fast
    K.dive(S, "C08", "out", 5)


# ================================================================ C10: cân hai đĩa: khối cát ướt nặng gấp đôi người cùng cỡ
def figurine():
    """Tượng người nhỏ bằng sáp màu đất: dáng đứng khép tay, khối liền."""
    m, k = Q.grain("figure_wax", (0.42, 0.20, 0.10), (0.56, 0.29, 0.16), scale=30, bump=0.08, dist=0.0004, rough=0.45, coat=0.2), Kit()
    k.ball((0, 0, 0.148), 0.0125, m, 28, (0.92, 1.0, 1.18)).lathe([(0.0055, 0), (0.0052, 0.012)], m, (0, 0, 0.126), n=20)
    k.loft([(0.016, 0.011, 0.074), (0.0145, 0.010, 0.090), (0.018, 0.0115, 0.112), (0.019, 0.011, 0.122), (0.010, 0.008, 0.130)], m) if hasattr(k, "loft") else k.ball((0, 0, 0.100), 0.019, m, 28, (1.0, 0.62, 1.65))
    for s in (-1, 1):
        k.tube([(s * 0.0085, 0, 0.082), (s * 0.0090, -0.001, 0.042), (s * 0.0092, 0, 0.006)], 0.0078, m, n=16).ball((s * 0.0095, -0.005, 0.005), 0.0068, m, 16, (0.9, 1.7, 0.75))
        k.tube([(s * 0.019, 0, 0.122), (s * 0.0235, -0.001, 0.098), (s * 0.0225, -0.004, 0.074)], 0.0052, m, n=14).ball((s * 0.0225, -0.005, 0.070), 0.0052, m, 14)
    return k


def balance(S):
    a, twice, size = S.f("C10", 0), S.f("C10", "twice"), S.f("C10", "size")
    drop = S.f("C10", "quicksand") + 8
    lean = lambda g: 0.0 if g < drop else 0.20 * (1 - math.exp(-(g - drop) / 7) * math.cos((g - drop) * 0.30)) + 0.012 * math.sin((g - drop) * 0.16) * math.exp(-(g - drop) / 60)  # noqa: E731
    arm, zp = 0.19, DESK + 0.36
    hang = lambda s, g: Vector((s * arm * math.cos(lean(g)), CY, zp + s * arm * math.sin(lean(g))))  # noqa: E731  — cát ở bên trái (s = −1) nên đĩa trái xuống
    S.track("pan", lambda g: hang(-1, g) - Vector((0, 0, 0.20)))
    S.track("beam", lambda _g: Vector((0, CY, DESK + 0.22)))
    if S.ghost:
        return
    L.desk(S)
    brass, dark = Q.grain("balance_brass", (0.42, 0.28, 0.11), (0.62, 0.44, 0.19), scale=8, bump=0.02, rough=0.26, metal=1.0), Q.grain("balance_wood", (0.07, 0.035, 0.018), (0.15, 0.08, 0.04), scale=6, axis=(0.4, 6, 6), bump=0.1, rough=0.35, coat=0.3)
    k = Kit().box((0.34, 0.17, 0.030), (0, CY, DESK + 0.016), dark, 0.008).lathe([(0.032, 0), (0.030, 0.012), (0.010, 0.030), (0.008, 0.20), (0.011, 0.21), (0.008, 0.22), (0.007, 0.345), (0.014, 0.35), (0.010, 0.375), (0, 0.38)], brass, (0, CY, DESK + 0.030), n=40)
    k.ob("balance_post")
    b = Kit().tube([(-arm, 0, 0), (-arm * 0.5, 0, 0.016), (0, 0, 0.022), (arm * 0.5, 0, 0.016), (arm, 0, 0)], 0.006, brass, n=16).ball((0, 0, 0.010), 0.014, brass, 24)
    b.tube([(0, -0.012, 0.0), (0, -0.012, -0.17)], 0.0016, brass, n=8)
    S.move(b.ob("balance_beam"), lambda g: Matrix.Translation((0, CY, zp)) @ Matrix.Rotation(-lean(g), 4, "Y"))
    for s in (-1, 1):
        p = Kit().lathe([(0, -0.204), (0.060, -0.204), (0.074, -0.196), (0.076, -0.192), (0.072, -0.193), (0.058, -0.200), (0, -0.200)], brass, n=64).ball((0, 0, -0.006), 0.006, brass, 16)
        for i in range(3):
            t = i * math.tau / 3 + 0.5
            p.tube([(0, 0, -0.01), (0.072 * math.cos(t), 0.072 * math.sin(t), -0.194)], 0.0011, brass, n=6)
        S.move(p.ob(f"balance_pan{s}"), lambda g, s=s: Matrix.Translation(hang(s, g)) @ Matrix.Rotation(0.05 * math.sin((g - drop) * 0.24 + s) * math.exp(-max(0, g - drop) / 26) * (g > drop), 4, "Y"))
    f = figurine().ob("wax_person")
    S.move(f, lambda g: hang(1, g) - Vector((0, 0, 0.1995)))
    m2 = Q.grain("wet_block", (0.125, 0.098, 0.068), (0.25, 0.20, 0.14), scale=150, bump=0.7, dist=0.0012, rough=0.34, coat=0.4)
    block = figurine().ob("sand_person")                                             # cùng khuôn, cùng thể tích, bằng cát ướt: "size for size"
    block.data = block.data.copy()
    for i in range(len(block.data.materials)):
        block.data.materials[i] = m2
    low = beats.stroke(drop, up=12, hold=900, down=10, wind=0.0)
    S.move(block, lambda g: hang(-1, g) - Vector((0, 0, 0.1995 - 0.16 * (1 - min(1.0, low(g))))))
    for s, t in ((-1, "SAND"), (1, "YOU")):
        BP.lettering(t, col("label_ivory", (0.80, 0.76, 0.66), rough=0.6), (s * 0.115, CY - 0.0865, DESK + 0.016), 0.021)
    ev = events.happen(S, "drop", drop, lambda g: hang(-1, g) - Vector((0, 0, 0.198)), 0.4)
    events.puff(S, "sand_crumbs", ev, (0.17, 0.13, 0.09), n=120, r=(0.0003, 0.0014), wide=0.03, up=0.35, floor=DESK)
    light(k=1.1)
    del a, twice, size


# ================================================================ C12: hạt nặng bằng người, lắc cỡ nào cũng chỉ chìm một nửa
def shaker(S):
    a, bead, never = S.f("C12", 0), S.f("C12", "beads"), S.f("C12", "never")
    shake = lambda g: 0.006 * math.sin(g * 1.9) * beats.ease((g - a + 10) / 8) * (1 - 0.0 * g)  # noqa: E731
    xs0, top = (-0.105, -0.035, 0.040, 0.110), DESK + 0.085 + 0.150
    r = 0.021
    sink = lambda i, g: r * (1.0 - 1.02 * beats.ease((g - bead - 4 * i) / 34)) + 0.0025 * math.sin(g * 0.9 + i) * beats.ease((g - bead) / 20)  # noqa: E731
    S.track("beads", lambda _g: Vector((0, CY - 0.03, top)))
    S.person("sci", look=L.SCI, seed=12, keys=[(a, {"look": (0, -0.6, 1.05), **moves.mood("focus", 0.7)}, 4), (never, {"look": (0, -0.6, 1.05), **moves.mood("joy", 0.5)}, 12)], **moves.stand("curious", at=(0.05, CY + 0.95, 0), seed=12, look=(0, -0.6, 1.05), pose="STAND_RELAXED"))
    if S.ghost:
        return
    L.desk(S)
    al, blk = col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0), col("shaker_black", (0.03, 0.032, 0.036), rough=0.4)
    Kit().box((0.40, 0.30, 0.055), (0, CY, DESK + 0.029), blk, 0.012).lathe([(0.016, 0), (0.016, 0.010), (0, 0.011)], al, (0.14, CY - 0.15, DESK + 0.030), n=28, mx=None).ob("shaker_base")
    root = Q.empty("shaker_deck")
    w, d, t = 0.170, 0.090, 0.215
    z0 = DESK + 0.073
    k = Kit().box((0.38, 0.24, 0.014), (0, CY, DESK + 0.066), al, 0.003)
    for s in (-1, 1):
        k.box((0.005, 2 * d, t), (s * w, CY, z0 + t / 2), pane()).box((2 * w, 0.005, t), (0, CY + s * d, z0 + t / 2), pane())
    k.ob("shaker_glass", root)
    nx, ny = 92, 44
    X, Y = np.meshgrid(np.linspace(-w + 0.003, w - 0.003, nx), np.linspace(CY - d + 0.003, CY + d - 0.003, ny))

    def skin(g):
        z = top - 0.0 + 0.0022 * np.sin(X * 90 + g * 1.9) * np.cos(Y * 80 - g * 1.4)
        for i, x in enumerate(xs0):
            q = np.hypot(X - x, Y - (CY - 0.03 + 0.045 * (i % 2)))
            z = z + 0.0035 * np.exp(-((q - r * 1.25) / 0.008) ** 2) - 0.004 * np.exp(-(q / (r * 1.05)) ** 4)
        rows = [np.stack([X, Y, z], -1).reshape(-1, 3)]
        rim = np.concatenate([rows[0].reshape(ny, nx, 3)[0], rows[0].reshape(ny, nx, 3)[-1]])
        foot = rim.copy()
        foot[:, 2] = z0 + 0.002
        return np.concatenate([rows[0], foot])
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).reshape(-1)
    f = [*np.stack([i, i + 1, i + nx + 1, i + nx], 1).tolist()]
    for j in range(nx - 1):
        f += [(j, ny * nx + j, ny * nx + j + 1, j + 1), ((ny - 1) * nx + j, (ny - 1) * nx + j + 1, ny * nx + nx + j + 1, ny * nx + nx + j)]
    sand = BW.morph(S, "shaker_sand", skin, np.array(f), slurry("shaker_slurry"), shadow=True)
    sand.parent = root
    S.move(root, lambda g: Vector((shake(g), 0, 0)))
    red = col("bead_red", (0.62, 0.07, 0.035), rough=0.22, coat=0.6)
    for i, x in enumerate(xs0):
        b = Kit().ball((0, 0, 0), r, red, 40).ob(f"bead{i}")
        S.move(b, lambda g, i=i, x=x: Matrix.Translation((x + shake(g), CY - 0.03 + 0.045 * (i % 2), top + sink(i, g))) @ Matrix.Rotation(0.25 * math.sin(g * 0.5 + i), 4, "X"))
    light((0, CY, 1.0), 1.1)
    P.soft((-0.7, 0.1, 1.9), (0.05, CY + 0.9, 1.5), 12, (1.0, 0.90, 0.80), 0.7)
    joins.sweep(S, Kit().ball((0, 0, 0), 0.046, red, 40).ob("join_bead_out"), "C12", "out")
    real.mood(bpy.context.scene, Vector((0, CY + 0.9, 1.5)))


# ================================================================ C11: nút bấc bập bềnh trong chậu nước
def cork(S):
    a, word = S.f("C11", 0), S.f("C11", "bob")
    z0 = DESK + 0.075
    bob = lambda g: 0.011 * math.sin((g - a) * 0.21)  # noqa: E731  — cùng nhịp với người ở cảnh sau
    S.track("cork", lambda _g: Vector((0, CY, z0 + 0.010)))
    if S.ghost:
        return
    L.desk(S)
    Kit().lathe([(0, 0), (0.15, 0), (0.185, 0.03), (0.195, 0.10), (0.190, 0.10), (0.180, 0.032), (0.147, 0.006), (0, 0.006)], col("basin_enamel", (0.60, 0.62, 0.60), rough=0.16, coat=0.6), (0, CY, DESK + 0.001), n=96).lathe([(0.1945, 0.1005), (0.1975, 0.098), (0.1945, 0.094)], col("basin_rim", (0.02, 0.05, 0.11), rough=0.2, coat=0.6), (0, CY, DESK + 0.001), n=96).ob("basin")
    xs, ys = np.linspace(-0.19, 0.19, 110), np.linspace(CY - 0.19, CY + 0.19, 110)
    h = lambda X, Y, g: z0 + sum(0.35 * BW.ring(np.maximum(np.hypot(X, Y - CY) - 0.016, 0), (g - a + 30 - 30 * i) / 30, speed=0.16, size=0.010, wave=0.034, front=0.02, fade=0.9) for i in range(6))  # noqa: E731
    BW.pond(S, "basin_water", xs, ys, h, BW.surface(S, "basin_water", (0.80, 0.95, 0.97), ripple=0.05, scale=9), keep=lambda x, y: np.hypot(x, y - CY) < 0.187)
    c = Kit().lathe([(0, 0), (0.0125, 0), (0.0155, 0.004), (0.0175, 0.036), (0.0160, 0.040), (0, 0.040)], Q.grain("cork", (0.26, 0.135, 0.062), (0.50, 0.31, 0.17), scale=120, bump=0.5, dist=0.0006, rough=0.85), n=48).ob("cork")
    S.move(c, lambda g: Matrix.Translation((0, CY, z0 - 0.018 + bob(g))) @ Matrix.Rotation(0.10 * math.sin((g - a) * 0.21 + 1.2), 4, "X") @ Matrix.Rotation(0.07 * math.sin((g - a) * 0.17), 4, "Y"))
    light((0, CY, 0.9), 1.1)
    del word


STAGES = {"mixing": mixing, "shear": shear, "balance": balance, "shaker": shaker, "cork": cork}
__all__ = ["STAGES", "light", "slurry"]
