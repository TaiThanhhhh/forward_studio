"""Roi bay nhìn sát, phim `whip`: tua roi bung trong nắng (C02), bám theo vòng lăn trên đồng cỏ (C07), vòng bung và bóng của nó trên đất (C08)."""
import math

import beats
import belly_water as BW
import events
import joins
import numpy as np
import places_kit as P
import props as Q
import whip_kit as W
import whip_yard as Y
from mathutils import Matrix, Vector


def wisps(S, name, tip, f0, n=260, *, color=(0.62, 0.45, 0.28), seed=3, rate=1 / 240, speed=2.2, size=(0.00012, 0.0007)):
    """Bụi da bật khỏi đầu roi: rời đúng chỗ sợi tua đang ở, bay theo đà rồi bị không khí hãm lại."""
    rnd = np.random.default_rng(seed)
    t0 = f0 + 60 * rnd.uniform(0, 1, n) ** 1.6
    p0 = np.array([tip(t) for t in t0]) + rnd.normal(0, 0.006, (n, 3))
    vel = np.array([tip(t + 1) - tip(t - 1) for t in t0]) / 2 / rate
    top = np.maximum(np.linalg.norm(vel, axis=1, keepdims=True), 1e-6)
    v0 = vel / top * np.minimum(top, speed) * rnd.uniform(0.2, 1.0, (n, 1)) + rnd.normal(0, 0.45, (n, 3))
    r = size[0] + (size[1] - size[0]) * rnd.uniform(0, 1, n) ** 3
    vt = np.maximum(events.fall_speed(r, 400), 0.05)

    def fn(g):
        t = (g - t0) * rate
        p, v = events.flight(p0, v0, vt, t)
        return p, r * (t > 0), v * rate * 3
    return BW.beads(S, name, fn, Q.col(f"{name}_grain", color, rough=0.95), 1)


def tuft_card(name="join_tuft", seed=5):
    """Chùm tua sợi dày đủ phủ kín ống kính: nền sợi tối và vài trăm sợi sáng nằm đè lên."""
    import bpy  # noqa: PLC0415
    base = joins.sheet(name, Q.grain("tuft_bed", (0.22, 0.155, 0.085), (0.42, 0.31, 0.185), scale=700, axis=(0.2, 1, 1), bump=0.6, dist=0.0006, rough=0.9), rough=0.004, seed=seed)
    rnd, n, m = np.random.default_rng(seed), 420, 9
    t = np.linspace(-1, 1, m)
    y, z = rnd.uniform(-0.066, 0.066, n), rnd.uniform(0.001, 0.007, n)
    x = t[None] * (0.082 + rnd.uniform(-0.012, 0.016, n)[:, None])
    yy = y[:, None] * (1 - 0.28 * t[None]) + 0.0035 * np.sin(t[None] * rnd.uniform(2, 6, n)[:, None] + rnd.uniform(0, 6.3, n)[:, None])
    r, a = 0.00042, np.linspace(0, math.tau, 5)[:4]
    co = np.stack([np.repeat(x[:, :, None], 4, 2), yy[:, :, None] + r * np.cos(a), z[:, None, None] + r * np.sin(a) + 0.002 * np.cos(t * 2)[None, :, None]], -1).reshape(-1, 3)
    i, j, q = (k.ravel() for k in np.meshgrid(np.arange(n), np.arange(m - 1), np.arange(4), indexing="ij"))
    at = lambda jj, qq: (i * m + jj) * 4 + qq % 4  # noqa: E731
    me = P.quads(f"{name}_hairs", co, np.stack([at(j, q), at(j, q + 1), at(j + 1, q + 1), at(j + 1, q)], 1), W.cord_mat())
    ob = P.put(f"{name}_hairs", me)
    bpy.ops.object.select_all(action="DESELECT")
    for o in (base, ob):
        o.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    base.select_set(False)
    return base


# ================================================================ C02: tua roi bung ra trong nắng
def tuft(S):
    f0, f1, tip_ = S.f("C02", 0), S.f("C02", 1.0), S.f("C02", "tip")
    k, u0 = 2.2, 0.915
    e = 1 - math.exp(-k)
    q0 = (1 - math.exp(-k * u0)) / e                                               # khung đầu: vòng đã ở chỗ 91 % chiều dài, còn đoạn đầu sợi nổ quay ngược
    run = (tip_ - 12 - f0) / (1 - q0)
    line = W.Line(None, (1, 0), [(0, 176), (0.9, 178), (1, 194)], [(f0 - q0 * run, run, [(0, 2), (0.85, 0), (1, 3)], (0.040, 0.016), k)], n=1900, floor=None, fat=1.25,
                  side=lambda u, g: 0.10 * np.sin((u - 0.9) * 26) * beats.ease((g - f0) / 60), wave=lambda u, g: 0.10 * beats.ring(g - tip_ + 11, 0.55, 30) * np.sin((u - 0.86) * 30) * (u > 0.86))
    line.hand = lambda _g: Vector((-2.25, 0, 1.30))
    end = lambda g: line.point(g, 1.0)  # noqa: E731
    S.track("tip", end)
    S.track("rest", lambda _g: end(tip_ + 10))
    S.track("loop", lambda g: line.point(g, line.where(0, g)))
    if S.ghost:
        return
    Y.yard(S, fine=0.09, look=(0, 0, 1.3), fill=14)
    ob = W.skin(S, "whip", line, seg=14, tuft=0)
    W.fray(S, "whip_tuft", line, 130, long=0.060, r=0.00030, open_=lambda g: 0.20 + 0.75 * beats.ease((g - tip_ + 14) / 16))
    wisps(S, "leather_motes", end, tip_ - 26, 420)
    P.soft((0.5, -0.9, 1.6), (0, 0, 1.3), 5, (1.0, 0.9, 0.78), 0.5)
    joins.sweep(S, tuft_card(), "C02", "out")
    _ = ob, f1


# ================================================================ C07: bám theo vòng roi trên đồng cỏ
def rolling(S, shot, k, u0, u1, *, high, fat=1.3, loop=(0.115, 0.050), ends=None):
    """Vòng roi lăn từ u0 tới u1 trong một câu (mốc ends), nhanh dần theo đúng một quy luật. Roi nằm dọc x, lăn về +x."""
    a, b = ends or (S.f(shot, 0), S.f(shot, 1.0))
    e = 1 - math.exp(-k)
    q0, q1 = ((1 - math.exp(-k * u)) / e for u in (u0, u1))
    run = (b - a) / (q1 - q0)
    line = W.Line(None, (1, 0), [(0, 174), (0.5, 179), (1, 186)], [(a - q0 * run, run, [(0, 1), (0.6, 0), (1, 1)], loop, k)], n=620, floor=None, fat=fat, side=lambda u, g: 0.035 * np.sin(u * 9 + g * 0.03) * np.clip(u * 3, 0, 1))
    line.hand = lambda _g: Vector((-1.15, 0, high))
    return line


def follow(S):
    f0 = S.f("C07", 0)
    line = rolling(S, "C07", 2.1, 0.10, 0.90, high=0.52)
    S.track("loop", lambda g: line.point(g, line.where(0, g)))
    S.track("near", lambda g: line.point(g, max(0.0, line.where(0, g) - 0.10)))
    if S.ghost:
        return
    P.begin(S, far=3000.0, exposure=0.10)
    sun = (52, 24)
    P.dome(S, sun=sun, nishita=0.11, air=(0.70, 0.74, 0.70), sunny=(2.4, 1.7, 0.9), clouds=0.35)
    P.sunlight(sun, 5.0, (1.0, 0.83, 0.58), 0.6)
    xs, ys = P.spread(4, 0.12, 300, 1.12), P.spread(4, 0.12, 300, 1.12)
    X, Y_ = np.meshgrid(xs, ys)
    lift = lambda x, y: 1.6 * np.clip((np.hypot(x, y) - 8) / 40, 0, 1) * P.fbm(x * 0.03, y * 0.03, 5, 3)  # noqa: E731
    P.field("meadow", xs, ys, lift(X, Y_) - 0.02, P.lawn_mat("meadow_soil", (0.030, 0.055, 0.012), (0.095, 0.125, 0.030)))
    P.grass(S, "tall_grass", (-4.5, 5.5, -0.9, 7), 330, 0.30, lambda x, y: (y > 0.42) | (y < -0.25) & (np.abs(x) < 9), ((0.050, 0.105, 0.016), (0.27, 0.31, 0.060)), 5, (0.3, 0.8), lambda x, y: lift(x, y), wind=7)
    rnd = np.random.default_rng(4)
    daisy = Q.Kit().ball((0, 0, 0.34), 0.010, Q.col("daisy_eye", (0.75, 0.48, 0.04), rough=0.7), 12, (1, 1, 0.5)).tube([(0, 0, 0), (0.01, 0, 0.18), (0, 0, 0.34)], 0.0016, Q.mats_get("tall_grass_blade"), n=4)
    for i in range(13):
        a = i / 13 * math.tau
        c, s = math.cos(a), math.sin(a)
        daisy.grid([[(c * r - s * w, s * r + c * w, 0.341 + 0.003 * math.sin(r * 120)) for w in (-h, 0, h)] for r, h in ((0.008, 0.0016), (0.018, 0.0036), (0.027, 0.0030), (0.031, 0.0008))], Q.col("daisy_petal", (0.80, 0.79, 0.74), rough=0.6))
    fl = daisy.ob("daisy")
    P.scatter("daisies", fl, [(float(x), float(y), 0.0, float(a), float(s), float(t), 0.0) for x, y, a, s, t in zip(rnd.uniform(-3.5, 5, 130), rnd.uniform(0.5, 4.5, 130), rnd.uniform(0, 6.2, 130), rnd.uniform(0.8, 1.25, 130), rnd.normal(0, 0.18, 130), strict=True)])
    P.trees(S, "edge", [(x, y, 0.6, 0.8 * i, 1.2 + 0.1 * (i % 3)) for i, (x, y) in enumerate(((-11, 26), (-4, 30), (3, 27), (10, 31), (17, 28), (24, 33), (-19, 32)))], "oak", variants=2)
    P.haze(S, 14, 130)
    W.skin(S, "whip", line, seg=16, tuft=40)
    P.dust(S, (4, 2, 1.0), 160, (0.02, 0.0, 0.03), (0.4, 0.6, 0.6), 0.0012, (1.0, 0.86, 0.6), 1.0)
    P.soft((0.6, -1.8, 1.6), (0.3, 0, 0.5), 16, (1.0, 0.92, 0.82), 1.4)
    _ = f0


# ================================================================ C08: vòng bung ở cuối dây, bóng lao trên đất
def unroll(S):
    f0, cut = S.f("C08", 0), S.f("C08", "faster")
    line = rolling(S, "C08", 3.4, 0.80, 1.0, high=0.62, loop=(0.105, 0.046), ends=(f0, S.f("C08", 0.93)))
    S.track("loop", lambda g: line.point(g, line.where(0, g)))
    S.track("tip", lambda g: line.point(g, 1.0))
    sun = (-62, 52)
    d = P.toward(sun)
    cast = lambda p: Vector(p) - d * (p[2] / d.z)  # noqa: E731
    S.track("shade", lambda g: cast(line.point(g, line.where(0, g))))
    if S.ghost:
        return
    P.begin(S, far=3000.0, exposure=0.0)
    P.dome(S, sun=sun, nishita=0.10, air=(0.78, 0.76, 0.72), sunny=(2.0, 1.6, 1.15), clouds=0.3)
    P.sunlight(sun, 6.0, (1.0, 0.90, 0.74), 0.12)
    xs, ys = P.spread(3.2, 0.014, 260, 1.13), P.spread(1.6, 0.014, 260, 1.13)
    X, Y_ = np.meshgrid(xs, ys)
    Z = 0.010 * (P.fbm(X * 2.2, Y_ * 2.2, 3, 4) - 0.5) + 0.0035 * (P.fbm(X * 16, Y_ * 16, 5, 3) - 0.5)
    P.field("pale_road", xs, ys, Z, Q.grain("chalk_road", (0.42, 0.35, 0.265), (0.63, 0.545, 0.43), scale=26, bump=0.55, dist=0.003, rough=0.97))
    rnd = np.random.default_rng(6)
    stone = Q.Kit().ball((0, 0, 0.3), 1.0, Q.grain("road_stone", (0.20, 0.17, 0.14), (0.46, 0.40, 0.33), scale=2, bump=0.5, dist=0.05, rough=0.9), 12, (1, 0.8, 0.6)).ob("road_stone")
    P.scatter("stones", stone, [(float(x), float(y), 0.0, float(a), float(s)) for x, y, a, s in zip(rnd.uniform(-3, 4, 700), rnd.uniform(-1.6, 3, 700), rnd.uniform(0, 6.2, 700), 0.002 + 0.008 * rnd.uniform(0, 1, 700) ** 4, strict=True)])
    straw = ((0.22, 0.155, 0.060), (0.50, 0.39, 0.19))
    P.grass(S, "road_grass", (-6, 7, 1.7, 9), 60, 0.16, lambda x, y: y > 1.9 + 0.3 * np.sin(x * 1.3), straw, 7, (0.5, 2.2), wind=6)
    Y.fence(-9.5, 10.1, 3.6)
    Y.barn((5.5, 24, 0), -0.3)
    P.trees(S, "edge", [(x, y, 0, 0.8 * i, 1.3) for i, (x, y) in enumerate(((-9, 24), (-3, 28), (13, 29), (20, 26)))], "oak", variants=2)
    P.haze(S, 18, 200)
    W.skin(S, "whip", line, seg=16, tuft=70)
    wisps(S, "crack_motes", lambda g: line.point(g, 1.0), S.f("C08", 0.84), 220, rate=1 / 120)
    _ = cut, Matrix


STAGES = {"tuft": tuft, "follow": follow, "unroll": unroll}
