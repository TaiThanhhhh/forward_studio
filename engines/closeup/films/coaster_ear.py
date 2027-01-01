"""Tai: C09 (từ vành tai vào mê đạo), C10–C11 (tinh thể trên lớp gel, bó lông nghiêng rồi dựng thẳng)."""
import math

import body_kit as BK
import coaster_kit as T
import numpy as np
import places_kit as P
import props as Q
import rig as R
from coaster_belly import co_of, st
from coaster_ride import pair, points, sky_fill
from coaster_kit import ease, FLOOR, path, row, SEAT, SIDE
from mathutils import Matrix, Vector
from moves import mood
from props import Kit


# ================================================================ C09a: vành tai người hàng hai (tóc ngắn, tai lộ) giữa cú rơi
def lobe(S):
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    s = T.roll(f(0), 190, 19, slow=0.14)
    lift = lambda _g: 0.09  # noqa: E731
    pair(S, s, lift, [(f(0) - 20, mood("joy", 0.8), 0)], [(f(0) - 20, mood("awe", 0.9), 0)], gaze=(0.0, -4.0, 1.5))
    T.rider(S, "mate", T.RIDERS[0], s, 1, -1, keys=[(f(0) - 20, mood("awe", 0.9), 0), (f("notice"), mood("surprise", 0.8), 8)], lift=lift, gaze=(0.0, -4.0, 1.4), seed=12)
    points(S, s)
    S.track("ear", lambda g: S.bone("mate", "head", g) @ Vector((-0.080, -0.075, 1.505)))
    if S.ghost:
        return
    T.park(S, crowd=False)
    T.track(140, 300)
    T.train(S, s, 2)
    sky_fill(S, s, 0.9, (-1.6, -0.9, 2.1))
    _ = (FLOOR, SEAT, SIDE, row)


# ================================================================ C09b: mê đạo trong xương thái dương
def _arc(c, u, v, r, a0, a1, n=26, wob=0.0):
    return [tuple(Vector(c) + Vector(u) * (r * math.cos(a)) + Vector(v) * (r * (1 + wob * math.sin(2 * a)) * math.sin(a))) for a in np.linspace(a0, a1, n)]


def _labyrinth(m):
    """Ba ống bán khuyên vuông góc nhau (mỗi ống một chỗ phình), tiền đình, ốc tai hai vòng rưỡi: hàn thành một khối."""
    k = Kit()
    k.ball((0, 0, 0), 0.34, m, 26, (1.15, 0.80, 1.0)).ball((0.16, -0.14, -0.26), 0.25, m, 22, (1.0, 0.9, 1.0))
    s = math.sqrt(0.5)
    front = _arc((-0.28, -0.10, 0.62), (-s, -s, 0), (0, 0, 1), 0.58, -0.85, math.pi + 0.60, wob=0.05)
    back = _arc((-0.62, 0.26, 0.14), (-s, s, 0.0), (0.12, 0.10, 1), 0.52, -2.05, 2.05, wob=0.04)
    side = _arc((-0.44, -0.02, 0.02), (-0.95, -0.10, 0.22), (0.10, 1, 0.08), 0.46, -2.15, 2.15, wob=0.03)
    for pts, i in ((front, -1), (back, 0), (side, 0)):
        k.tube([(0.0, -0.02, 0.10), *pts, (-0.02, 0.02, 0.05)], 0.082, m, n=18)
        k.ball(pts[i], 0.150, m, 20)
    turns, mid, d, u_ = [], Vector((0.92, -0.16, -0.36)), Vector((0.46, -0.87, 0.16)).normalized(), Vector((0.88, 0.47, 0.0)).normalized()
    v_ = d.cross(u_)                                                               # trục ốc quay về phía máy: thấy rõ hình vỏ ốc
    for a in np.linspace(0, 2.6 * math.tau, 170):
        q = a / (2.6 * math.tau)
        r = 0.54 * (1 - q) ** 0.80 + 0.035
        turns.append(tuple(mid + d * (0.50 * q) - u_ * (r * math.cos(a)) + v_ * (r * math.sin(a))))
    k.tube([(0.16, -0.12, -0.24), (0.34, -0.30, -0.18), *turns], 0.118, m, n=18, radii=np.r_[1.7, 1.45, np.linspace(1.30, 0.62, 170)])
    return k


def maze(S):
    f = lambda w, n=1: S.f("C09", w, n)  # noqa: E731
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.008, 0.010), exposure=0.10)
    a = f("it")
    skin = R.flesh(Q.tagged("labyrinth"), (0.62, 0.36, 0.24), (0.95, 0.74, 0.58), scale=5, bump=0.22, dist=0.010, rough=0.22, wet=0.9, sss=0.9, sss_scale=0.16, radius=(1.0, 0.45, 0.28))
    BK.blend("labyrinth", _labyrinth(skin), skin, voxel=0.017, soft=6)
    bone = R.flesh(Q.tagged("petrous"), (0.40, 0.27, 0.17), (0.82, 0.68, 0.50), scale=3.0, bump=0.7, dist=0.05, rough=0.55, wet=0.35, sss=0.4, sss_scale=0.08)
    nu, nv = 200, 150                                                              # hốc xương xốp ôm quanh, mở về phía máy
    A_, B_ = np.meshgrid(np.linspace(-2.3, 2.3, nu), np.linspace(-1.55, 1.55, nv), indexing="ij")
    r = 2.0 + 0.55 * (P.fbm(A_ * 1.6 + 5, B_ * 1.8 + 3, 4, 5) - 0.5)
    for q in range(90):                                                            # hốc nhỏ của xương xốp
        rnd = R.rng(100 + q)
        u, v, w = rnd.uniform(-2.2, 2.2), rnd.uniform(-1.2, 1.3), rnd.uniform(0.05, 0.13)
        r += 0.24 * np.exp(-(((A_ - u) ** 2 + (B_ - v) ** 2) / w ** 2) ** 2)
    co = np.stack([r * np.sin(A_) * np.cos(B_) * 1.15, 0.2 + r * np.cos(A_) * np.cos(B_), r * np.sin(B_) * 1.15], -1)
    P.put("petrous", P.quads("petrous", co.reshape(-1, 3), np.array(BK.grid_faces(nu, nv, False)), bone))
    beat = lambda g: (g - a) / 30 * 2.2 + 3                                        # noqa: E731
    nm = BK.nerve_mat(S, "vestibular", (1.0, 0.60, 0.16), beat=beat, amp=lambda g: 7.0 * ease(g, f("deep"), f("inside")), spread=1.0, tail=8.0)
    rnd = np.random.RandomState(4)
    for i, p in enumerate(((-0.02, -0.02, 0.30), (-0.30, 0.10, 0.12), (0.10, 0.16, -0.05), (0.18, 0.05, -0.30), (0.75, -0.20, -0.34))):
        e = Vector((0.62, 1.55, -0.10)) + Vector(rnd.normal(0, 0.05, 3))
        BK.cable(f"vest{i}", [p, Vector(p).lerp(e, 0.4) + Vector((0.05, 0.12, 0.10)), Vector(p).lerp(e, 0.75), e, e + Vector((0.4, 0.5, 0))], 0.040, nm, u0=0.0, u1=1.0, strands=5, seed=i)
    BK.lamp((-2.4, -3.0, 2.4), (0, 0, 0), 120, (1.0, 0.90, 0.80), 1.0).visible_glossy = True
    BK.lamp((2.6, -1.8, -0.8), (0, 0, 0), 70, (1.0, 0.62, 0.40), 1.0)
    BK.lamp((0.2, 1.1, 1.5), (0, 0, 0), 46, (0.60, 0.74, 1.0), 0.7)


# ================================================================ C10, C11: túi soan
def _bundle_rows(rnd, x, y):
    """Lông xếp bậc thang như ống sáo: thấp ở trước, cao dần về phía sau (+x)."""
    rows = []
    for i in range(5):
        n = (5, 6, 7, 6, 5)[i]
        for j in range(n):
            rows.append((x + (i - 2) * 0.030, y + (j - (n - 1) / 2) * 0.026, 0.20 + 0.075 * i + rnd.uniform(-0.008, 0.008), 0.0095))
    rows.append((x + 0.105, y, 0.60, 0.0125))                                      # lông rung: cao nhất
    return rows


def otolith(S, name, load, rate):
    """load(khung) 1 = tinh thể đè, lông nghiêng; 0 = không trọng lượng, lông dựng thẳng, đá và gel nhấc nhẹ."""
    BK.dark(S, (0.010, 0.010, 0.022), exposure=0.12)
    rnd = np.random.RandomState(7)
    tissue = R.flesh(Q.tagged("macula"), (0.36, 0.090, 0.110), (0.74, 0.34, 0.33), scale=5, bump=0.35, dist=0.012, rough=0.30, wet=0.8, sss=0.7, sss_scale=0.08)
    hair = R.flesh(Q.tagged("stereocilia"), (0.70, 0.46, 0.30), (0.98, 0.84, 0.66), scale=12, bump=0.1, dist=0.002, rough=0.30, wet=0.6, sss=0.7, sss_scale=0.03, radius=(1.0, 0.55, 0.30))
    xs, ys = np.linspace(-3.4, 3.4, 170), np.linspace(-0.55, 4.6, 130)
    X, Y = np.meshgrid(xs, ys)
    cells = []
    gap = 0.44
    for j, y in enumerate(np.arange(-0.18, 4.4, gap * 0.866)):
        for x in np.arange(-3.2, 3.2, gap):
            cells.append((x + (j % 2) * gap / 2 + rnd.normal(0, 0.012), y + rnd.normal(0, 0.012)))
    cells = np.array(cells)
    z = 0.02 * (P.fbm(X * 1.4, Y * 1.4, 3, 4) - 0.5)
    for cx, cy in cells:
        near = (np.abs(X - cx) < 0.5) & (np.abs(Y - cy) < 0.5)
        z[near] += 0.045 * np.exp(-(((X[near] - cx) ** 2 + (Y[near] - cy) ** 2) / 0.030) ** 1.5)
    P.field("macula", xs, ys, z, tissue)
    side = []                                                                      # mặt cắt phía trước: thân tế bào hình bình xếp sát nhau
    k = Kit()
    for x in np.arange(-3.3, 3.4, gap):
        h = 0.92 + rnd.uniform(-0.06, 0.06)
        k.lathe([(0.0, -h), (0.10, -h + 0.02), (0.175, -h + 0.20), (0.185, -h * 0.55), (0.140, -0.20), (0.125, -0.05), (0.130, 0.035), (0.09, 0.050), (0, 0.052)], tissue, (x, -0.20, 0.0), n=22)
        side.append((x, h))
    k.ob("hair_cells")
    nuc = R.flesh(Q.tagged("nucleus"), (0.24, 0.055, 0.12), (0.42, 0.13, 0.22), scale=10, rough=0.3, wet=0.7)
    k = Kit()
    for x, h in side:
        k.ball((x, -0.352, -h * 0.68), 0.080, nuc, 16, (1, 0.22, 1.2))
    k.ob("nuclei")
    P.put("under", P.quads("under", np.array([(-3.6, 0.02, -3.0), (3.6, 0.02, -3.0), (3.6, 0.02, 0.0), (-3.6, 0.02, 0.0)]), np.array([(0, 1, 2, 3)]), tissue))
    v, fc, root = [], [], []
    for cx, cy in cells:
        if cy > 3.4:
            continue
        for x, y, h, r in _bundle_rows(rnd, cx, cy):
            i0 = len(v)
            for q in (0.0, 0.5, 0.88, 1.0):
                w = r * (0.75 if q == 0 else 1.0 if q < 0.9 else 0.35)
                for a in range(6):
                    t = math.tau * a / 6
                    v.append((x + w * math.cos(t), y + w * math.sin(t), 0.045 + h * q))
                    root.append((x, h * q))
            for j in range(3):
                for a in range(6):
                    fc.append((i0 + j * 6 + a, i0 + j * 6 + (a + 1) % 6, i0 + (j + 1) * 6 + (a + 1) % 6, i0 + (j + 1) * 6 + a))
    v, root = np.array(v), np.array(root)
    cil = R.mesh_from("cilia", v.tolist(), fc, hair)
    cil.data.polygons.foreach_set("use_smooth", [True] * len(cil.data.polygons))
    lean = v.copy()                                                                # đè: cả bó gập ở gốc, ngọn trượt sang +x
    lean[:, 0] += 0.62 * root[:, 1] ** 1.15
    lean[:, 2] -= 0.21 * root[:, 1] ** 1.6
    BK.shape(S, cil, "lean", lean, lambda g: load(g) + 0.02 * math.sin(g * 0.13))
    # lớp gel: tấm trong, mặt dưới lượn, mặt cắt trước
    gx, gy = np.linspace(-3.4, 3.4, 150), np.linspace(-0.42, 4.6, 90)
    GX, GY = np.meshgrid(gx, gy, indexing="ij")
    base = 0.565 + 0.030 * (P.fbm(GX * 1.5 + 2, GY * 1.5, 6, 3) - 0.5)
    top = 0.865 + 0.075 * (P.fbm(GX * 1.1 + 8, GY * 1.1, 9, 4) - 0.5)
    sheets = [np.stack([GX, GY, base], -1), np.stack([GX, GY, top], -1)]
    front = np.stack([np.stack([gx, np.full(150, -0.42) - 0.03 * np.sin(np.pi * q), base[:, 0] + (top[:, 0] - base[:, 0]) * q], -1) for q in np.linspace(0, 1, 8)], 1)
    gel = _gel_mat("gel")
    obs = []
    for i, s_ in enumerate((*sheets, front)):
        n, m = s_.shape[:2]
        ob = P.put(f"gel{i}", P.quads(f"gel{i}", s_.reshape(-1, 3), np.array(BK.grid_faces(n, m, False)), gel))
        ob.visible_shadow = False
        obs.append(ob)
    slide = lambda g: Vector((0.30 * load(g), 0, 0.085 * (1 - load(g)) + 0.008 * math.sin(g * 0.11)))  # noqa: E731
    for ob in obs:
        S.move(ob, slide)
    # đá tai: tinh thể canxit hình thùng sáu mặt, hai đầu vát ba mặt
    stone = R.flesh(Q.tagged("otoconia"), (0.62, 0.60, 0.54), (0.97, 0.95, 0.88), scale=8, bump=0.25, dist=0.006, rough=0.22, wet=0.45, sss=0.8, sss_scale=0.07, radius=(1.0, 0.9, 0.8))
    kinds = []
    for q in range(3):
        k = Kit()
        w, h, tip = (0.085, 0.085, 0.075)[q], (0.085, 0.110, 0.070)[q], (0.085, 0.10, 0.075)[q]
        ring = lambda z_, r_, t0=0.0: [(r_ * math.cos(t0 + math.tau * a / 6), r_ * math.sin(t0 + math.tau * a / 6), z_) for a in range(6)]  # noqa: E731
        up = [(x * (0.55 if a % 2 else 0.80), y * (0.55 if a % 2 else 0.80), h + tip * (0.75 if a % 2 else 0.42)) for a, (x, y, _z) in enumerate(ring(0, w))]
        dn = [(x * (0.80 if a % 2 else 0.55), y * (0.80 if a % 2 else 0.55), -h - tip * (0.42 if a % 2 else 0.75)) for a, (x, y, _z) in enumerate(ring(0, w))]
        k.grid([[(0, 0, h + tip)] * 6, up, ring(h, w), ring(0, w * 1.09), ring(-h, w), dn, [(0, 0, -h - tip)] * 6], stone, smooth=False, wrap=True)
        ob = k.ob(f"stone{q}")
        kinds.append(ob)
    spots = [[], [], []]
    for lay, n in ((0, 1500), (1, 1100), (2, 420)):
        for _ in range(n):
            x, y = rnd.uniform(-3.4, 3.4), -0.40 + 4.9 * rnd.random() ** 1.25
            if lay == 2 and P.fbm(np.array([x * 1.3 + 3]), np.array([y * 1.3]), 5, 3)[0] < 0.52:
                continue
            zz = 0.90 + 0.095 * lay + 0.075 * (P.fbm(np.array([x * 1.1 + 8]), np.array([y * 1.1]), 9, 4)[0] - 0.5) + rnd.uniform(-0.02, 0.02)
            spots[rnd.randint(3)].append((x, y, zz, rnd.uniform(0, 6.28), rnd.uniform(0.55, 1.25), rnd.uniform(0.6, 2.4), rnd.uniform(-0.8, 0.8)))
    for q in range(3):
        ob = P.scatter(f"stones{q}", kinds[q], spots[q], still=True)
        S.move(ob, lambda g, q=q: slide(g) + Vector((0, 0, (0.045 + 0.030 * q) * (1 - load(g)) + 0.006 * math.sin(g * 0.10 + q))))
    # sợi thần kinh dưới mỗi tế bào
    beat = path([(S.film[0] - 1, 0.0), (S.film[-1] + 1, 0.0)]) if rate is None else rate
    nm = BK.nerve_mat(S, f"{name}_nerve", (1.0, 0.58, 0.16), beat=beat, amp=8.0, spread=1.0, tail=8.0)
    for i, (x, h) in enumerate(side):
        if abs(x) < 2.3:
            BK.cable(f"twig{i}", [(x, -0.30, -h + 0.05), (x * 0.96, -0.32, -h - 0.35), (x * 0.80, -0.30, -1.75), (x * 0.45, -0.25, -2.5), (x * 0.2, -0.2, -3.1)], 0.030, nm, u0=0.0, u1=1.0, strands=4, seed=i)
    BK.lamp((-2.6, -3.4, 3.0), (0, 0.4, 0.7), 150, (1.0, 0.93, 0.84), 1.1).visible_glossy = True
    BK.lamp((2.8, 2.6, 2.6), (0, 0.8, 0.6), 120, (0.60, 0.76, 1.0), 1.3)
    BK.lamp((1.6, -3.4, -0.4), (0, 0, 0.0), 60, (1.0, 0.64, 0.46), 1.2)
    S.track("stones", lambda g: Vector((0, 0.1, 0.92)) + slide(g))
    _ = (co_of, st)


def _gel_mat(name):
    """Gel trong hơi vàng xanh: nhìn xuyên, mép sáng."""
    import belly_water as W  # noqa: PLC0415
    m, nt, out = W._new(name)
    tr, gl, em, fr, mx, ad = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeBsdfTranslucent", "ShaderNodeFresnel", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    tr.inputs[0].default_value, gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value = (0.94, 0.985, 0.975, 1), (0.9, 1, 1, 1), 0.16
    em.inputs["Color"].default_value, fr.inputs[0].default_value, ad.inputs[0].default_value = (0.75, 0.95, 0.90, 1), 1.38, 0.10
    nt.links.new(BK.math_(nt, "MINIMUM", fr.outputs[0], 0.30), mx.inputs[0])
    nt.links.new(tr.outputs[0], ad.inputs[1])
    nt.links.new(em.outputs[0], ad.inputs[2])
    nt.links.new(ad.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m["own"] = True
    return m


def crystals(S):
    f = lambda w, n=1: S.f("C10", w, n)  # noqa: E731
    S.track("stones", lambda _g: Vector((0.2, 0.1, 0.92)))
    if S.ghost:
        return
    a = f(0)
    load = path([(a - 8, 0.80), (f("crystals"), 0.86), (f("sit"), 1.0), (f("bed"), 1.05), (f(1.0) + 4, 1.0)])
    otolith(S, "sit", load, lambda g: (g - a) / 30 * 2.6 + 4)


def unload(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    S.track("stones", lambda _g: Vector((0.1, 0.1, 0.95)))
    if S.ghost:
        return
    a, b = f(0), f("fall")
    load = path([(a - 8, 1.0), (b, 0.95), (f("they"), 0.42), (f("stop"), 0.12), (f("pressing"), 0.0), (f(1.0) + 4, -0.03)])
    otolith(S, "free", load, lambda g: 4 + (min(g, b) - a) / 30 * 2.6 + max(0, g - b) / 30 * 0.9)


STAGES = {"lobe": lobe, "maze": maze, "crystals": crystals, "unload": unload}
_ = Matrix
