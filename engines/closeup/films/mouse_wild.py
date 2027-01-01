"""Ngoài trời của phim `mouse`: sóc nhảy từ ngọn sồi xuống lá khô (C06), con ngựa lùi khỏi mép vực lúc hoàng hôn (C18 nửa đầu)."""
import math

import belly_water as W
import bpy
import clips_pov as V
import mouse_kit as M
import numpy as np
import places_kit as P
import props as Q
import rig as R
from animals_kit import _fused
from mathutils import Matrix, Vector
from props import Kit, col, grain

# ================================================================ C06: sóc nhảy, xoè người, đáp xuống lá
SIZE, VT = 2.6, 12.0                                                               # thân 21 cm; tốc độ rơi tới hạn 12 m/s (27 dặm/giờ, trong khoảng 20–40)


def wood_z(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    return 0.10 * (P.fbm(x * 0.35, y * 0.35, 61, 4) - 0.5) + 0.028 * (P.fbm(x * 3.2, y * 3.2, 62, 4) - 0.5)


def leap(S):
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    off, hit = f(0.0) - 6, f("to") - 2                                             # bật khỏi cành, chạm đất
    fallen = lambda g: VT ** 2 / 9.81 * math.log(math.cosh(9.81 * max(0.0, g - off) / 30 / VT))  # noqa: E731
    gz = lambda x, y: float(wood_z(x, y)) + 0.012                                  # noqa: E731  lớp lá xốp
    y0, vy = 2.1, 1.15
    high = fallen(hit) + gz(0, y0 - vy * (hit - off) / 30)
    land = Vector((0, y0 - vy * (hit - off) / 30, 0))
    go = hit + 5
    dist = M.path([(go - 1, 0.0), (f(1.0) + 12, 1.2)])
    run = M.walker(lambda s: (0.55 * max(0.0, s) ** 1.3 * 0.55, land.y - s), dist, ground=gz, size=SIZE, stride=0.125, duty=0.40, hop=0.011)

    def air(g):
        k = 0.35 + 0.65 * M.st(g, off, off + 9) - 0.45 * M.st(g, hit - 5, hit + 1)
        q = M.splayed(g, k, 1.0)
        z = high - fallen(g)
        y = y0 - vy * (g - off) / 30
        pitch = -0.30 * (1 - M.st(g, off, off + 12)) + 0.06 * math.sin(g * 0.21) - 0.22 * M.st(g, hit - 8, hit)
        q["root"] = M.root((0.02 * math.sin(g * 0.2), y, max(z, gz(0, y)) + 0.004), 0.10 * math.sin(g * 0.13), SIZE, pitch=pitch, roll=0.10 * math.sin(g * 0.17 + 1))
        q["tail"] = lambda i: ((0.20 if i < 3 else 0.12), 0.09 * math.sin(g * 0.45 - i * 0.7))
        return q

    def pose(g):
        if g < hit:
            return air(g)
        p = run(g)
        crouch = -0.016 * math.exp(-(g - hit) / 3.0)
        p = {**p, "root": Matrix.Translation((0, 0, crouch)) @ p["root"], "tail": lambda i: (0.16 if i < 4 else -0.10, 0.06 * math.sin(g * 0.5 - i * 0.6))}
        return M.blend(air(hit), p, M.st(g, hit, go)) if g < go else p
    S.track("sq", lambda g: pose(g)["root"] @ Vector((0, 0.0, 0.016)))
    S.track("land", lambda _g: land + Vector((0, 0, gz(0, land.y) + 0.05)))
    S.track("chase", lambda g: Vector((0, sum(land.y - dist(q) for q in range(int(g) - 9, int(g) + 10)) / 19, gz(0, land.y) + 0.05)))
    if S.ghost:
        return
    P.begin(S, far=600.0, exposure=0.60)
    sun = (62, 30)
    P.dome(S, sun=sun, nishita=0.11, air=(0.80, 0.70, 0.56), sunny=(2.4, 1.6, 0.9), clouds=0.35)
    P.sunlight(sun, 5.0, (1.0, 0.80, 0.54), 0.9)
    xs, ys = P.spread(4.0, 0.045, 70, 1.10), P.spread(4.5, 0.045, 70, 1.10)
    X, Y = np.meshgrid(xs, ys)
    P.field("floor", xs, ys, wood_z(X, Y), grain("leaf_mould", (0.030, 0.017, 0.009), (0.130, 0.070, 0.032), scale=9, bump=0.9, dist=0.01, rough=0.9))
    rnd = np.random.default_rng(14)
    shades = [((0.30, 0.085, 0.018), (0.55, 0.24, 0.05)), ((0.22, 0.105, 0.035), (0.42, 0.22, 0.08)), ((0.42, 0.20, 0.030), (0.66, 0.40, 0.08))]
    for i in range(3):
        leaf = V._leaf(Q.tagged(f"oak_leaf{i}"), 20 + i, 3 + i, shades[i])
        n = 6500
        a, r = rnd.uniform(0, math.tau, n), 6.5 * rnd.uniform(0, 1, n) ** 0.85
        x, y = r * np.cos(a), land.y - 0.8 + r * np.sin(a)
        rows = [(float(q), float(w), float(wood_z(q, w)) + float(h), float(t), float(s), float(e), float(c)) for q, w, h, t, s, e, c in zip(x, y, rnd.uniform(0.001, 0.010, n), rnd.uniform(0, 6.28, n), rnd.uniform(0.045, 0.085, n), rnd.normal(0, 0.12, n), rnd.normal(0, 0.12, n), strict=True)]
        P.scatter(f"litter{i}", leaf, rows)
    fly_ = 26                                                                      # lá tung lên lúc sóc đáp
    t, v, sp = rnd.uniform(0, math.tau, fly_), np.stack([rnd.normal(0, 0.75, fly_), rnd.normal(-0.35, 0.7, fly_), rnd.uniform(0.7, 1.9, fly_)], 1), rnd.uniform(3, 9, fly_)
    for i in range(fly_):
        ob = V._leaf(Q.tagged(f"kick_leaf{i}"), 40 + i, 3 + i % 3, shades[i % 3])
        base = land + Vector((0.10 * math.cos(t[i]), 0.10 * math.sin(t[i]), gz(0, land.y)))
        s = float(rnd.uniform(0.045, 0.075))

        def at(g, i=i, base=base, s=s):
            u = max(0.0, (g - hit) / 30)
            d = (1 - math.exp(-2.6 * u)) / 2.6                                     # lá nhẹ, không khí hãm nhanh
            p = base + Vector(v[i]) * d - Vector((0, 0, 0.9 * u * u / (1 + 0.8 * u)))
            p.z = max(p.z, gz(p.x, p.y))
            w = sp[i] * d * 2.2
            return Matrix.Translation(p) @ Matrix.Rotation(t[i] + w * 0.4, 4, "Z") @ Matrix.Rotation(w, 4, "X") @ Matrix.Scale(s, 4)
        S.move(ob, at, scale=True)
    for i, (x, y, z, s, ya) in enumerate(((0.45, 3.2, -0.5, 11.0, 0.4), (0.40, 3.2, 8.6, 11.0, 2.3), (3.3, 6.4, -0.6, 12.0, 1.4), (-3.6, 5.6, -0.6, 11.5, 3.0), (3.3, 6.4, 9.5, 12.0, 0.2), (-3.6, 5.6, 9.0, 11.5, 5.0))):   # thân cây quét thật quanh lối rơi
        P.imported("dead_tree_trunk_02", s, (x, y, z), ya, lay=(0, 90)).name = f"trunk{i}"
    for i, (x, y, z, s, ya, k_) in enumerate(((-0.12, 1.75, high - 0.17, 3.4, -1.94, 0.5), (1.6, 3.9, high * 0.62, 3.6, 0.5, 0.6), (-1.2, 4.0, high * 0.40, 3.8, 2.6, 0.6), (1.5, 4.1, high + 1.6, 3.6, 0.7, 0.7))):   # cành
        ob = P.imported("dead_tree_trunk_02", s, (x, y, z), ya)
        ob.name, ob.scale = f"bough{i}", (ob.scale.x, ob.scale.y * k_, ob.scale.z * k_)
    for i, (n, c, r) in enumerate(((2600, (0.4, 4.4, high + 2.4), 2.6), (900, (3.4, 5.0, high * 0.60), 1.4))):      # tán lá vàng
        q = rnd.normal(0, 0.42, (n, 3)) * r + c
        q = q[(np.abs(q[:, 0]) > 0.5) | (q[:, 1] > 2.75)]
        P.scatter(f"crown{i}", V._leaf(Q.tagged(f"crown_leaf{i}"), 60 + i, 4, shades[i]), [(float(a), float(b), float(d), float(rnd.uniform(0, 6.28)), 0.13, float(rnd.normal(0.3, 0.5)), float(rnd.normal(0, 0.5))) for a, b, d in q])
    spots = [(-9.2, 9.5), (6.6, 8.8), (-12.5, 15), (8.4, 13), (-6.0, 22), (5.5, 20), (-11, 20), (12, 23), (-1, 26), (-7, 30), (8, 33), (-5.0, -9), (5.2, -11), (0.8, -16), (-9, -17), (10, -19)]
    P.trees(S, "wood", [(x, y, -0.15, 0.7 * i, 1.35 + 0.25 * (i % 3)) for i, (x, y) in enumerate(spots)], "oak", "autumn", 3, 0.25, 15000)
    P.leafy("oak_autumn")
    P.imported("boulder_01", 0.7, (-1.75, land.y + 1.6, -0.14), 1.2)
    M.beast(S, "sq", pose, kind="squirrel", style="fall", hairs=70000, wave=0.0010)
    warm, off_ = P.soft((0, 0, 0), (0, 1, 0), 26.0, (1.0, 0.86, 0.66), 0.8), Vector((0.9, -1.5, -0.6))
    S.move(warm, lambda g: Matrix.Translation(pose(g)["root"].translation + Vector((off_.x, off_.y, max(off_.z, 0.5 - pose(g)["root"].translation.z)))) @ (-off_).to_track_quat("-Z", "Y").to_matrix().to_4x4())
    P.haze(S, 18, 210, 0.85)


# ================================================================ C18a: ngựa lùi khỏi mép vực
LEG = {True: ((0.165, -0.47, 1.08), (0.175, -0.37, 0.86), (0.155, -0.41, 0.50), (0.150, -0.41, 0.150), (0.150, -0.465, 0.0)), False: ((0.160, 0.52, 1.14), (0.190, 0.38, 0.86), (0.165, 0.665, 0.545), (0.160, 0.63, 0.150), (0.160, 0.575, 0.0))}
RAD = {True: (0.150, 0.098, 0.052, 0.036), False: (0.205, 0.140, 0.062, 0.038)}
HEAD = Vector((0, 0.075, -0.105))                                                  # đầu đặt theo gáy
SPINE = [(0, -0.42, 1.22), (0, -0.62, 1.38), (0, -0.78, 1.555), (0, -0.895, 1.735)]   # vai → gáy
FEET = {"FR": (-1, True), "FL": (1, True), "HR": (-1, False), "HL": (1, False)}


def _spine(a, b, r):
    return lambda c: np.linalg.norm(c - np.array(a) - np.clip(((c - np.array(a)) @ (np.array(b) - np.array(a))) / np.sum((np.array(b) - np.array(a)) ** 2), 0, 1)[:, None] * (np.array(b) - np.array(a)), axis=1) / r


def _horse_mesh():
    """Thân ngựa liền khối: lồng ngực, mông tròn, cổ dày, đầu dài, bốn chân có gối và khuỷu. Lông hồng (bay): thân nâu, chân đen."""
    coat, dark = (R.solid(Q.tagged(n), c, rough=0.85, noise=0.25, scale=6) for n, c in (("horse_coat", (0.105, 0.042, 0.018)), ("horse_points", (0.020, 0.013, 0.010))))
    balls = [((0, -0.44, 1.16), 0.255, (0.88, 1.0, 1.12)), ((0, 0.52, 1.17), 0.265, (1.02, 1.05, 1.02)), ((0, -1.000, 1.630), 0.092, (0.72, 1.0, 1.12)), ((0, -1.260, 1.350), 0.058, (0.92, 0.9, 1.0))]
    tubes = [([(0, -0.44, 1.13), (0, -0.12, 1.09), (0, 0.20, 1.12), (0, 0.54, 1.18)], 0.290, [0.90, 1.03, 1.00, 0.90]), ([(0, -0.62, 1.38), (0, -0.36, 1.385), (0, 0.05, 1.315), (0, 0.40, 1.365), (0, 0.72, 1.27)], 0.095, [1.2, 0.95, 1.0, 1.0, 0.8]),
             (SPINE, 0.160, [1.50, 1.30, 1.06, 0.76]), ([(0, -0.50, 1.08), (0, -0.69, 1.29), (0, -0.85, 1.56)], 0.125, [1.5, 1.18, 0.86]), ([(0, -0.890, 1.730), (0, -1.045, 1.610), (0, -1.175, 1.460), (0, -1.270, 1.350)], 0.088, [1.0, 0.98, 0.74, 0.70])]
    for s in (-1, 1):
        balls += [((s * 0.105, -0.42, 1.12), 0.170, (0.62, 0.95, 1.40)), ((s * 0.125, 0.50, 1.08), 0.210, (0.66, 1.0, 1.25)), ((s * 0.036, -1.025, 1.595), 0.066, (0.62, 1.0, 1.05))]
        for fr in (True, False):
            p, r = [np.array((s * a, b, c)) for a, b, c in LEG[fr]], RAD[fr]
            tubes += [([tuple(q) for q in p[:3]], r[1], [1.35, 1.0, 0.56]), ([tuple(p[2]), tuple((p[2] + p[3]) / 2), tuple(p[3])], r[3], [1.32, 0.88, 1.18]), ([tuple(p[3]), tuple(p[3] * 0.35 + p[4] * 0.65)], r[3], [1.18, 1.05])]
            balls += [(tuple(p[2]), r[2], (0.95, 1.05, 1.25)), (tuple(p[3]), 0.043, (1, 1.05, 1.0))]
    ob = _fused("horse_body", balls, tubes, coat, 0.015, 11)
    ob.data.materials.append(dark)
    for q in ob.data.polygons:
        if q.center.z < 0.56:
            q.material_index = 1
    return ob


def _horse_coat(mesh, co, w, name, n=125000):
    """Lông ngắn mượt nằm xuôi: viền sáng khi ngược nắng, xoá hẳn vẻ nhựa."""
    rnd = np.random.RandomState(3)
    mesh.data.calc_loop_triangles()
    tri = np.array([tuple(q.vertices) for q in mesh.data.loop_triangles])
    no = np.array([tuple(v.normal) for v in mesh.data.vertices])
    t, b, p, q = M._roots(co, no, tri, n, rnd)
    flow = np.stack([0 * p[:, 0], np.full(n, 0.75), np.full(n, -0.65)], 1)
    flow[p[:, 2] < 0.8] = (0, 0.12, -1.0)
    flow = flow - (q * flow).sum(1)[:, None] * q
    flow /= np.linalg.norm(flow, axis=1)[:, None] + 1e-9
    d = q * 0.30 + flow * 0.70 + rnd.normal(0, 0.09, (n, 3))
    ln = np.interp(p[:, 2], (0.12, 0.22, 0.6, 1.0), (0.034, 0.018, 0.013, 0.017)) * rnd.uniform(0.7, 1.3, n) * np.interp(-p[:, 1], (0.88, 1.03), (1.0, 0.5))
    u = np.linspace(0, 1, 3)[None, :, None]
    pts = p[:, None] - q[:, None] * 0.001 + d[:, None] * ln[:, None, None] * u
    c2, fc = M._ribbons(pts, q, rnd.uniform(0.0007, 0.0012, n), rnd)
    ob = P.put(f"{name}_coat", P.quads(f"{name}_coat", c2, fc, M._fur_mat(f"{name}_coat", 0.55)))
    black = 1 - M.s1(p[:, 2] + rnd.normal(0, 0.03, n), 0.46, 0.72)
    c = np.array((0.150, 0.058, 0.023))[None] * rnd.uniform(0.65, 1.35, n)[:, None] * (1 - black)[:, None] + np.array((0.018, 0.012, 0.010))[None] * black[:, None]
    tint = np.ones((len(c2), 4), np.float32)
    tint[:, :3] = np.repeat((c[:, None] * np.array((0.7, 1.0, 1.35))[None, :, None]).reshape(-1, 3), 2, 0)
    ob.data.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", tint.ravel())
    M._groups(ob, {k: np.einsum("nk,nk->n", b, a[t]) for k, a in w.items()}, np.arange(len(c2)).reshape(n, -1))
    return ob


def _horse_weights(co):
    """Trọng số xương theo đoạn gần nhất; đùi và vai hoà vào thân cho nếp gập mượt."""
    w, far = {}, {}
    d = lambda a, b, r: _spine(a, b, r)(co)  # noqa: E731
    far["body"] = np.minimum(d((0, -0.30, 1.14), (0, 0.45, 1.18), 0.27), d((0, -0.36, 1.30), (0, 0.4, 1.3), 0.20))
    for i in range(3):
        far[f"neck{i}"] = d(SPINE[i], SPINE[i + 1], (0.165, 0.140, 0.115)[i])
    far["head"] = d((0, -0.925, 1.695), (0, -1.265, 1.355), 0.085)
    for q, (s, fr) in FEET.items():
        p, r = [(s * a, b, c) for a, b, c in LEG[fr]], RAD[fr]
        for i, key in enumerate(("up", "low", "can", "hoof")):
            far[f"{key}{q}"] = d(p[i], p[i + 1], (r[0] * 0.85, r[1] * 0.80, r[3], 0.045)[i]) + 50.0 * (co[:, 0] * s < -0.005)
    keys = list(far)
    m = np.stack([np.exp(-3.4 * np.minimum(far[k], 14)) for k in keys], 1)
    m /= m.sum(1, keepdims=True)
    for i, k in enumerate(keys):
        w[k] = m[:, i]
    return w


def _two(a, c, l1, l2, bend_):
    """Khớp giữa của hai đoạn l1, l2 nối a tới c, gập về hướng bend_."""
    v = c - a
    n = min(v.length, (l1 + l2) * 0.9995)
    u = v.normalized()
    x = (l1 * l1 + n * n - l2 * l2) / (2 * n)
    b = (bend_ - u * bend_.dot(u)).normalized()
    return a + u * x + b * math.sqrt(max(0.0, l1 * l1 - x * x))


def horse(S, body, feet, neck, name="horse"):
    """body(khung) → Matrix của thân; feet(khung, chân) → (Vector móng, độ gập cổ chân); neck(khung) → (cúi rad, quay rad, cúi đầu rad)."""
    mesh = _horse_mesh()
    co = np.array([tuple(v.co) for v in mesh.data.vertices])
    w = _horse_weights(co)
    M._groups(mesh, w)
    dark, horn = col("horse_dark", (0.012, 0.009, 0.008), rough=0.38, coat=0.3), grain("hoof", (0.022, 0.018, 0.015), (0.075, 0.060, 0.046), scale=60, axis=(1, 1, 0.1), bump=0.2, dist=0.001, rough=0.45)
    hair = V.hair_mat(Q.tagged("horse_hair"), (0.030, 0.018, 0.012), 0.36)
    bits = {}
    k = Kit()
    for s in (-1, 1):
        k.ball((s * 0.072, -1.105, 1.735), 0.0205, Q.col("bead_eye", (0.006, 0.005, 0.005), rough=0.05, coat=1.0), 24, (0.7, 1.0, 1.0))
        k.ball((s * 0.032, -1.386, 1.462), 0.0135, dark, 18, (0.55, 0.6, 1.0))
        k.grid([[(s * (0.046 + 0.022 * u + 0.034 * math.sin(math.pi * min(1, u * 0.80 + 0.20)) ** 0.7 * v), -0.975 - 0.022 * u - 0.024 * (1 - v * v) * (1 - u * 0.6), 1.862 + 0.128 * u) for v in np.linspace(-1, 1, 9)] for u in np.linspace(0, 1, 14)], mesh.data.materials[0])
    k.tube([(-0.034, -1.385, 1.425), (0, -1.402, 1.420), (0.034, -1.385, 1.425)], 0.003, dark, n=6, res=6)
    face = k.ob(f"{name}_face")
    face.data.transform(Matrix.Translation(HEAD))
    face.modifiers.new("thick", "SOLIDIFY").thickness = 0.004
    bits["head"] = [face]
    for q, (s, fr) in FEET.items():
        x, y = s * LEG[fr][4][0], LEG[fr][4][1]
        h = Kit().grid([[(x + r * math.cos(a), y + 0.018 + dy + r * 1.12 * math.sin(a), z) for a in np.linspace(0, math.tau, 32, endpoint=False)] for r, z, dy in ((0.001, 0.0, 0), (0.060, 0.0, 0), (0.0615, 0.006, 0.0), (0.050, 0.068, 0.016), (0.040, 0.078, 0.020), (0.001, 0.080, 0.02))], horn, wrap=True).ob(f"{name}_hoof{q}")
        bits[f"hoof{q}"] = [h]
    rnd = np.random.RandomState(5)                                                 # bờm và đuôi từng sợi
    n = 5200
    t = rnd.uniform(0.02, 1.06, n)
    sp = np.array(SPINE)
    axis = np.stack([np.interp(t * 3, range(4), sp[:, i]) for i in range(3)], 1)
    ridge = co[(np.abs(co[:, 0]) < 0.018) & (co[:, 1] < -0.30) & (co[:, 1] > -1.00) & (co[:, 2] > 1.30)]
    upw = np.array((0, 0.80, 0.60))                                                # sống cổ thật của lưới: điểm nhô cao nhất theo hướng gáy
    tn = np.array((0, -0.60, 0.80))
    crest = np.empty((n, 3))
    for i in range(n):
        near = ridge[np.abs((ridge - axis[i]) @ tn) < 0.022]
        crest[i] = axis[i] + upw * (max((near - axis[i]) @ upw) - 0.004 if len(near) else 0.10)
    ln = np.interp(t, (0, 0.5, 1.0), (0.22, 0.30, 0.20)) * rnd.uniform(0.7, 1.15, n)
    side = np.where(rnd.random(n) < 0.84, 1.0, -1.0)                               # bờm phủ sang phía ống kính, vắt theo độ tròn của cổ
    v = np.linspace(0, 1, 9)[None, :]
    rad = np.interp(t, (0, 0.5, 1.0), (0.205, 0.178, 0.115))[:, None] * rnd.uniform(1.02, 1.16, n)[:, None]
    s = ln[:, None] * v * 1.15
    th = np.minimum(s / rad, 1.45)
    rest = np.maximum(0, s - 1.45 * rad)
    lay = side[:, None] * rad * np.sin(th)
    sink = rad * (1 - np.cos(th)) + rest
    drift = rnd.uniform(0.10, 0.55, n)[:, None] * s * 0.6
    pts = crest[:, None] + np.stack([rnd.normal(0, 0.006, n)[:, None] + lay, -upw[1] * sink * 0.45 + drift, 0.012 * np.sin(np.pi * np.minimum(v * 2.5, 1)) - sink], -1)
    import hair_shoes as H  # noqa: PLC0415
    pts = H.clump(pts, rnd, 260, 0.55)
    c2, fc = M._ribbons(pts, np.tile((0, 0, 1.0), (n, 1)), np.full(n, 0.0011), rnd)
    mane = P.put(f"{name}_mane", P.quads(f"{name}_mane", c2, fc, hair))
    M._groups(mane, _horse_weights(crest - upw * 0.05), np.arange(len(c2)).reshape(n, -1))
    n = 4200
    a, r = rnd.uniform(0, math.tau, n), 0.030 * np.sqrt(rnd.random(n))
    base = np.stack([r * np.cos(a), 0.735 + 0.02 * np.sin(a), 1.30 + r * np.sin(a)], 1)
    ln = rnd.uniform(0.55, 0.95, n)
    v = np.linspace(0, 1, 10)[None, :, None]
    arc = np.stack([np.cos(a) * 0.10, np.full(n, 0.20), np.full(n, -1.0)], 1)
    pts = base[:, None] + ln[:, None, None] * (np.array((0, 0.34, 0.05))[None, None] * np.sin(np.minimum(v * 1.9, 1.2)) * 0.45 + arc[:, None] * v ** 1.25 * 0.95)
    pts = H.clump(pts, rnd, 130, 0.5)
    c3, fc = M._ribbons(pts, np.tile((0, 1.0, 0), (n, 1)), np.full(n, 0.0012), rnd)
    tail = P.put(f"{name}_tail", P.quads(f"{name}_tail", c3 - np.array((0, 0.735, 1.30)), fc, hair))
    S.move(tail, lambda g: body(g) @ Matrix.Translation((0, 0.735, 1.30)) @ Matrix.Rotation(0.10 * math.sin(g * 0.11), 4, "Y") @ Matrix.Rotation(0.06 * math.sin(g * 0.083 + 1), 4, "X"))
    arm = bpy.data.objects.new(f"{name}_rig", bpy.data.armatures.new(Q.tagged(f"{name}_rig")))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    names = list(w)
    bpy.ops.object.mode_set(mode="EDIT")
    for q in names:
        eb = arm.data.edit_bones.new(q)
        eb.head, eb.tail = (0, 0, 0), (0, 0.1, 0)
    bpy.ops.object.mode_set(mode="OBJECT")

    def hold(a0, b0, a1, b1):                                                      # đoạn gốc a0→b0 đang nằm ở a1→b1
        rot = (b0 - a0).rotation_difference(b1 - a1).to_matrix().to_4x4()
        return Matrix.Translation(a1) @ rot @ Matrix.Translation(-a0)

    def solve(g):
        b = body(g)
        out = {"body": b}
        dip, turn, nod = neck(g)
        last = b
        for i in range(3):
            last = last @ M.about(SPINE[i], dip / 3, turn / 3, 0)
            out[f"neck{i}"] = last
        out["head"] = last @ M.about(SPINE[3], nod, turn * 0.3, 0)
        for q, (s, fr) in FEET.items():
            p = [Vector((s * x, y, z)) for x, y, z in LEG[fr]]
            hoof, fold = feet(g, q)
            fet = hoof + Matrix.Rotation(fold, 3, "X") @ (p[3] - p[4])
            top = b @ p[0]
            up_, low, can = (p[1] - p[0]).length, (p[2] - p[1]).length, (p[3] - p[2]).length
            v0, v1 = p[3] - p[0], fet - top                                        # chân gốc xoay và co giãn theo chỗ đặt móng
            turn_ = v0.rotation_difference(v1).to_matrix()
            shrink = min(1.0, v1.length / v0.length)
            elbow = top + turn_ @ (p[1] - p[0]) * (0.5 + 0.5 * shrink)
            elbow = top + (elbow - top).normalized() * up_
            knee = _two(elbow, fet, low, can, Vector((0, -1, 0)) if fr else Vector((0, 1, 0)))
            out[f"up{q}"], out[f"low{q}"], out[f"can{q}"] = hold(p[0], p[1], top, elbow), hold(p[1], p[2], elbow, knee), hold(p[2], p[3], knee, fet)
            out[f"hoof{q}"] = Matrix.Translation(hoof) @ Matrix.Rotation(fold, 4, "X") @ Matrix.Translation(-p[4])
        return out
    solved = [solve(g) for g in S.film]
    for q in names:
        arm.pose.bones[q].rotation_mode = "QUATERNION"
        R.bake(arm, f'pose.bones["{q}"].', [m[q] for m in solved], S.frames, scale=False)
    for ob in (mesh, mane, _horse_coat(mesh, co, w, name)):
        ob.modifiers.new("rig", "ARMATURE").object = arm
    for q, obs in bits.items():
        for ob in obs:
            ob.vertex_groups.new(name=q).add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
            ob.modifiers.new("rig", "ARMATURE").object = arm
    return arm


EDGE = -1.05


def lip(x):
    x = np.asarray(x, float)
    return EDGE + 0.44 * (P.fbm(x * 0.8 + 5, x * 0 + 2, 71, 5) - 0.5) + 0.006 * x * x


def cape_z(x, y):
    """Mặt mỏm đá, hơi trễ xuống ở sát mép."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    d = y - lip(x)
    top = 0.10 * (P.fbm(x * 0.5, y * 0.5, 72, 4) - 0.5) * np.clip(np.hypot(x, y - 0.4) / 2.5, 0.15, 1.5) + 0.022 * (P.fbm(x * 4, y * 4, 73, 4) - 0.5)
    return top - 0.05 + 0.05 * M.s1(d, 0.0, 0.4) - 1.6 * np.clip(0.25 - d, 0, 0.6) ** 2


def _face(rock):
    """Vách đứng: tầng đá, khe nứt thật, đổ sâu 46 m xuống thung lũng."""
    xs = np.concatenate([-np.geomspace(4, 25.5, 50)[::-1], np.linspace(-3.95, 5.9, 330), np.geomspace(6, 25.5, 30)])
    zs = np.concatenate([np.linspace(0, 5, 170), 5 + np.geomspace(0.05, 42, 70)])
    X, Z = np.meshgrid(xs, zs)
    ledge = 0.30 * (P.fbm(X * 0.25, Z * 2.6, 76, 4) - 0.5) + 0.55 * (P.fbm(X * 0.9, Z * 0.35, 77, 5) - 0.5) + 0.12 * (P.fbm(X * 4, Z * 4, 78, 4) - 0.5)
    Y = lip(X) - 0.10 - (ledge + 0.10) * M.s1(Z, 0.02, 0.5) - 0.10 * Z ** 0.8
    top = cape_z(X, lip(X) - 0.10) + 0.004
    d = np.linspace(0.05, -0.10, 14, endpoint=False)[:, None]                      # viền mép bo tròn, phủ lên cạnh lưới mặt đá
    rim_y = lip(xs)[None] + d
    rim_z = cape_z(np.broadcast_to(xs, rim_y.shape), rim_y) + 0.004
    f = W.grid_faces(len(zs) + 14, len(xs))
    X, Y, H_ = np.vstack([np.broadcast_to(xs, rim_y.shape), X]), np.vstack([rim_y, Y]), np.vstack([rim_z, top - Z])
    P.put("cliff_face", P.quads("cliff_face", np.stack([X, Y, H_], -1).reshape(-1, 3), f, rock))


def cliff(S):
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    gz = lambda x, y: float(cape_z(x, y))  # noqa: E731
    a = f(0.0)
    away = M.path([(f("big"), 0.0), (f("animals"), 0.03), (f("cliff") + 12, 0.62), (f("small") + 6, 0.86)])
    size = 1.0
    lift = {}
    for q, t0 in (("HR", f("big") + 2), ("FL", f("animals") - 2), ("HL", f("animals") + 7), ("FR", f("fear") + 1), ("HR", f("the") - 2), ("FL", f("cliff") + 1), ("HL", f("cliff") + 9), ("FR", f("and") - 4)):
        lift.setdefault(q, []).append(t0)                                          # nhịp lùi: chân sau rồi chân trước chéo

    def feet(g, q):
        s, fr = FEET[q]
        x, y, _z = LEG[fr][4]
        d = up = 0.0
        for t0 in lift[q]:
            u = min(1.0, max(0.0, (g - t0) / 11))
            d += 0.42 * M.st(u)
            up = max(up, math.sin(math.pi * u))
        at = Vector((s * x, y + d, 0))
        at.z = gz(at.x, at.y) + 0.10 * up
        if q == "FR" and g < f("animals"):                                         # thăm dò mép đá rồi rụt lại
            k = math.sin(math.pi * min(1.0, max(0.0, (g - a + 2) / (f("animals") - a))))
            at += Vector((0, -0.10 * k, 0.09 * k))
            up = max(up, k)
        return at, 0.65 * up

    def body(g):
        lean = 0.035 * M.st(g, f("animals"), f("cliff")) - 0.02 * M.st(g, f("and"), f("small") + 6)
        z = np.mean([gz(FEET[q][0] * LEG[FEET[q][1]][4][0], LEG[FEET[q][1]][4][1] + away(g)) for q in FEET])
        return Matrix.Translation((0.012 * math.sin(g * 0.19), away(g) + 0.02, float(z) - 0.030 + 0.008 * math.sin(g * 0.38))) @ Matrix.Rotation(lean, 4, "X") @ Matrix.Rotation(0.012 * math.sin(g * 0.19 + 1), 4, "Y") @ Matrix.Scale(size, 4)
    neck = lambda g: (M.lerp(0.62, -0.10, M.st(g, f("animals") - 3, f("fear") + 10)) + 0.03 * math.sin(g * 0.16), 0.10 * math.sin(g * 0.07) + 0.22 * M.st(g, f("the"), f("and")), 0.16 - 0.26 * M.st(g, f("animals"), f("cliff")) + 0.05 * math.sin(g * 0.23))  # noqa: E731
    S.track("horse", lambda g: body(g) @ Vector((0, -0.30, 1.15)))
    S.track("hoof", lambda g: feet(g, "FR")[0].copy())
    if S.ghost:
        return
    P.begin(S, far=4000.0, exposure=0.10)
    sun = (-62, 6)
    P.dome(S, sun=sun, nishita=0.10, air=(0.80, 0.52, 0.44), sunny=(3.0, 1.55, 0.70), clouds=0.55, lit=(2.0, 1.1, 0.70), shade=(0.36, 0.32, 0.46))
    P.sunlight(sun, 5.2, (1.0, 0.62, 0.34), 0.8)
    rock = grain("cape_rock", (0.060, 0.050, 0.045), (0.27, 0.22, 0.185), scale=2.4, bump=1.0, dist=0.03, rough=0.9)
    xs = P.spread(3.6, 0.035, 26, 1.08)
    ys = np.concatenate([np.linspace(-1.7, 3.2, 200), 3.2 + np.geomspace(0.05, 30, 46)])
    X, Y = np.meshgrid(xs, ys)
    P.field("cape", xs, ys, cape_z(X, Y), rock, lambda x, y: y > lip(x) - 0.05)
    _face(rock)
    P.grass(S, "tufts", (-5, 5, -0.7, 9), 130, 0.13, keep=lambda x, y: (np.hypot(x, y - 0.6) > 1.35) & (P.fbm(x * 0.9, y * 0.9, 75, 3) > 0.50), z=cape_z, falloff=6.0, center=(0, 1.0), colors=((0.075, 0.070, 0.020), (0.24, 0.19, 0.065)))
    P.imported("boulder_01", 0.95, (-1.75, 1.25, gz(-1.75, 1.25) - 0.12), 0.5)
    P.imported("boulder_01", 0.55, (1.70, 0.35, gz(1.70, 0.35) - 0.08), 2.1)
    P.plane("valley", -3800, 3800, -3800, 3800, P.lawn_mat("valley_grass", (0.030, 0.038, 0.016), (0.085, 0.088, 0.036)), -46.0)
    for i, (y, h) in enumerate(((520, 70), (1100, 170), (2000, 330))):
        ob = P.hills(f"range{i}", P.lawn_mat(f"range{i}", (0.040, 0.040, 0.034), (0.090, 0.082, 0.066)), y, h, 5200, 8 + i, 0.0035 / (1 + 0.5 * i), 500, -50.0, ridge=i > 0)
        ob.rotation_euler = (0, 0, 1.15)
    horse(S, body, feet, neck)
    rnd = np.random.default_rng(9)                                                 # vài viên sỏi lăn khỏi mép khi móng rụt lại
    for _i in range(7):
        ob = R.ball((0, 0, 0), float(rnd.uniform(0.008, 0.022)), rock, 10)
        p0, v, t0 = Vector((-0.15 + rnd.uniform(-0.12, 0.12), EDGE + 0.10, 0)), Vector((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.75, -0.35), 0.25)), f("big") + float(rnd.uniform(2, 10))
        p0.z = gz(p0.x, p0.y) + 0.01

        def roll(g, p0=p0, v=v, t0=t0):
            u = max(0.0, (g - t0) / 30)
            p = p0 + v * u
            if p.y > EDGE - 0.05:
                p.z = gz(p.x, p.y) + 0.012
            else:
                t = u - (p0.y - EDGE + 0.05) / -v.y
                p.z = gz(p.x, EDGE) + 0.012 - 4.905 * t * t
            return Matrix.Translation(p) @ Matrix.Rotation(9 * u, 4, "X")
        S.move(ob, roll)
    P.soft((-2.6, -2.2, 2.2), (0, -0.3, 1.1), 90, (1.0, 0.72, 0.50), 1.6)
    P.haze(S, 25, 900, 0.92)


STAGES = {"leap": leap, "cliff": cliff}
