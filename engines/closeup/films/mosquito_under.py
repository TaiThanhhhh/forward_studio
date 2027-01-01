"""Phim `mosquito` — dưới lòng đất của "Hành tinh Bạn": rừng sợi collagen, sông máu, vũng nước bọt, tế bào miễn dịch."""
import math

import bpy
import clips_pov as V
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector
from mosquito_kit import cord, lerp, scene, st, tubes

TAU = math.tau
FLESH = [(0.0, (0.10, 0.018, 0.016)), (0.35, (0.20, 0.045, 0.034)), (0.75, (0.52, 0.17, 0.10)), (1.0, (0.90, 0.42, 0.24))]
SPIT = (0.05, 0.85, 0.72)


def _disc(name, mat):
    """Hồng cầu: đĩa lõm hai mặt, bán kính 1."""
    prof = [(0.0, 0.11), (0.28, 0.12), (0.55, 0.20), (0.78, 0.28), (0.93, 0.22), (1.0, 0.0)]
    prof += [(r, -z) for r, z in prof[-2::-1]]
    n = 28
    v = [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for r, z in prof for k in range(n)]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    ob = R.mesh_from(Q.tagged(name), v, f, mat)
    me = ob.data
    bpy.data.objects.remove(ob)                                                    # chỉ lấy lưới: vật gốc cỡ 1 nằm lại sẽ che kín ống kính
    return me


def _spit(name="saliva", glow=0.3, alpha=0.55):
    """Nước bọt: dịch trong ánh lam lục, ướt, chỉ hơi sáng."""
    return R.solid(Q.tagged(name), (0.10, 0.62, 0.56), rough=0.06, coat=1.0, glow=glow, alpha=alpha)


def _tissue(S, *, seed=3, clear=None, n=620, exposure=0.15, density=0.045):
    """Rừng sợi: bó collagen to nhỏ đan nhau, nắng lọt qua da chiếu từ trên xuống. clear(điểm N×3) → True ở chỗ phải trống."""
    scene(S, FLESH, 0.55, exposure, unit=1.0, near=0.02, far=200.0)
    rnd = np.random.RandomState(seed)
    k = 22
    t = np.linspace(-1, 1, k)
    for name, count, thin, thick, colr in (("bundle", n, 0.030, 0.105, ((0.60, 0.25, 0.19), (0.90, 0.60, 0.48))), ("thread", n * 2, 0.007, 0.018, ((0.72, 0.42, 0.24), (0.95, 0.74, 0.50)))):
        mid = np.stack([rnd.uniform(-6, 6, count), rnd.uniform(-3.4, 9, count), rnd.uniform(-5.5, 4.2, count)], 1)
        w, tilt = rnd.uniform(0, math.pi, count), rnd.normal(0, 0.30, count)
        d = np.stack([np.cos(w) * np.cos(tilt), np.sin(w) * np.cos(tilt), np.sin(tilt)], 1)
        ln = rnd.uniform(2.2, 5.0, count)
        pts = mid[:, None] + d[:, None] * ln[:, None, None] * t[None, :, None]
        amp, ph = rnd.uniform(0.08, 0.34, count), rnd.uniform(0, 6, (count, 2))
        pts[..., 2] += amp[:, None] * np.sin(t[None] * 4.2 + ph[:, :1])
        pts[..., 0] += amp[:, None] * np.sin(t[None] * 3.1 + ph[:, 1:]) * 0.8
        if clear:
            pts = pts[~clear(pts.reshape(-1, 3)).reshape(len(pts), k).any(1)]
        size = rnd.uniform(thin, thick, len(pts))
        m = R.flesh(Q.tagged(name), *colr, wet=0.65, rough=0.34, sss=0.75, sss_scale=0.12, scale=9, bump=0.35, dist=0.02)
        for q in range(4):                                                         # bốn cỡ sợi
            sel = np.argsort(size)[q::4]
            if len(sel):
                tubes(f"{name}{q}", pts[sel], lerp(thin, thick, (q + 0.5) / 4), m, seg=10)
    roof = R.flesh(Q.tagged("roof"), (0.62, 0.24, 0.16), (0.96, 0.58, 0.40), wet=0.5, rough=0.4, sss=0.9, sss_scale=0.4, scale=4, bump=0.8, dist=0.06, glow=(1.0, 0.45, 0.28))
    roof.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.10
    xs, ys = np.linspace(-9, 9, 130), np.linspace(-5, 13, 130)
    X, Y = np.meshgrid(xs, ys)
    P.field("roof", xs, ys, 4.7 + 0.7 * P.fbm(X * 0.9, Y * 0.9, 7, 4), roof)
    V.air((16, 18, 13), (0, 4, 0), density, (1.0, 0.62, 0.48), 0.45)
    R.area((-1.5, 2.6, 4.4), (0, 1.2, -1), 330, (1.0, 0.70, 0.48), 3.0).visible_camera = False
    for at, to, pw, c in (((3.6, -2.2, 0.6), (0, 0.6, 0), 60, (0.62, 0.66, 1.0)), ((-3.4, -2.6, 1.2), (0, 0.4, -0.4), 70, (1.0, 0.72, 0.60))):
        ob = R.area(at, to, pw, c, 1.8)
        ob.visible_camera = ob.visible_glossy = False


def _beak(S, path, name="labrum", radius=0.115):
    m = R.flesh(Q.tagged("amber"), (0.42, 0.16, 0.045), (0.88, 0.48, 0.17), wet=0.9, rough=0.18, sss=0.6, sss_scale=0.08, scale=14, bump=0.10, dist=0.01)
    cord(S, name, path, radius, m, taper=0.10)


def _bezier(a, b, c, n=26):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.asarray(a, float) + 2 * t * (1 - t) * np.asarray(b, float) + t ** 2 * np.asarray(c, float)


def hunt(S):
    """Mũi kim mềm uốn cong giữa rừng sợi, dò trái dò phải, rồi đâm vào sông máu."""
    f = lambda w: S.f("C07", w)
    rows = [(f(0), (0.0, 0.2, 2.3)), (f("bends"), (0.0, 0.2, 1.5)), (f("bends") + 13, (-1.65, 0.0, 0.25)), (f("feeling"), (-1.75, 0.0, 0.05)), (f("a"), (1.05, 0.1, -0.25)), (f("river") + 1, (0.85, 0.5, -0.95)), (f("blood"), (0.45, 0.75, -2.15)), (S.f("C07", 1) + 20, (0.42, 0.78, -2.35))]

    def tip(g):
        for (a, p), (b, q) in zip(rows, rows[1:], strict=False):
            if g <= b:
                return Vector(p).lerp(Vector(q), st(g, a, b)) + Vector((0.05 * math.sin(g * 0.7), 0.04 * math.cos(g * 0.55), 0))
        return Vector(rows[-1][1])
    S.track("tip", tip)
    S.track("river", lambda _g: Vector((0.3, 0.8, -2.5)))
    if S.ghost:
        return
    room = lambda p: ((np.abs(p[:, 0]) < 2.1) & (np.abs(p[:, 1] - 0.2) < 0.42) & (p[:, 2] > -1.6)) | (np.hypot(p[:, 1] - 0.8, p[:, 2] + 2.6) < 1.05) | ((p[:, 1] < -0.2) & (np.abs(p[:, 0]) < 1.5) & (p[:, 2] > -3.4) & (p[:, 2] < 2.6))
    _tissue(S, clear=room)
    _beak(S, lambda g: _bezier((0.0, 0.2, 5.4), (0.0 - 0.5 * tip(g).x, 0.2, 1.7), tip(g)))
    wall = R.solid(Q.tagged("wall"), (0.86, 0.12, 0.09), rough=0.18, coat=1.0, alpha=0.34, glow=0.10)
    k = Q.Kit()
    push = 0.10
    k.grid([[(x, 0.8 + (0.80 + push * math.sin(x * 1.7)) * math.cos(a), -2.6 + (0.80 + push * math.sin(x * 1.7)) * math.sin(a)) for a in np.linspace(0, TAU, 40)] for x in np.linspace(-8, 8, 90)], wall)
    k.ob("river")
    cell = _disc("rbc", R.solid(Q.tagged("rbc"), (0.62, 0.016, 0.014), rough=0.2, coat=0.9, glow=0.22))
    rn = R.rng(4)
    a0 = f(0)
    for i in range(150):
        rad, ang, x0 = 0.60 * math.sqrt(rn.random()), rn.uniform(0, TAU), rn.uniform(0, 14)
        e, v = (rn.uniform(0, TAU), rn.uniform(0, TAU), rn.uniform(0, TAU)), 0.085 * (1.2 - rad)

        def run(g, rad=rad, ang=ang, x0=x0, e=e, v=v):
            x = (x0 + (g - a0) * v) % 14 - 7
            return Matrix.Translation((x, 0.8 + rad * math.cos(ang), -2.6 + rad * math.sin(ang))) @ Euler((e[0] + g * 0.05, e[1] + g * 0.03, e[2])).to_matrix().to_4x4() @ Matrix.Scale(0.165, 4)
        S.move(P.put(f"rbc{i}", cell), run, scale=True)
    li = R.area((0.4, -0.6, -1.7), (0.4, 0.8, -2.6), 34, (1.0, 0.36, 0.24), 1.2)
    li.visible_camera = li.visible_glossy = False


def stream(S):
    """Trong sông máu: hồng cầu dồn cục quanh mũi kim, nước bọt tràn ra làm tan cục, rồi cả dòng bị hút lên ống."""
    clot, so, spit, drink = S.f("C08", "clots"), S.f("C08", "so"), S.f("C08", "spit"), S.f("C09", "drink")
    a0, mouth_ = S.f("C08", 0), Vector((0.0, 1.55, 0.30))
    S.track("mouth", lambda _g: mouth_)
    if S.ghost:
        return
    scene(S, [(0.0, (0.10, 0.010, 0.008)), (1.0, (0.16, 0.018, 0.012))], 0.6, 0.10, unit=1.0, near=0.02, far=60.0)
    wall = R.flesh(Q.tagged("wall"), (0.32, 0.020, 0.018), (0.66, 0.10, 0.075), wet=0.85, rough=0.26, sss=0.6, sss_scale=0.2, scale=5, bump=0.5, dist=0.04)
    k = Q.Kit()
    k.grid([[((1.75 + 0.07 * math.sin(y * 1.9 + 2 * a)) * math.cos(a), y, (1.75 + 0.07 * math.sin(y * 1.9 + 2 * a)) * math.sin(a)) for a in np.linspace(0, TAU, 60)] for y in np.linspace(-3.5, 15, 100)], wall)
    k.ob("tunnel")
    _beak(S, lambda g: _bezier((-0.25, 2.2, 3.0), (-0.05, 1.75, 1.5), mouth_ + Vector((0, 0, 0.10 + 0.02 * math.sin(g * 0.3)))), radius=0.21)
    _teal = _spit(glow=0.40, alpha=0.8)
    cord(S, "hypo", lambda g: _bezier((0.35, 2.2, 3.0), (0.34, 1.75, 1.6), (0.30, 1.50, 0.62)), 0.060, _teal, taper=0.5)
    cell = _disc("rbc", R.solid(Q.tagged("rbc"), (0.60, 0.014, 0.013), rough=0.2, coat=0.9, glow=0.05))
    rn = R.rng(12)
    for i in range(210):
        rad, ang, y0 = 1.45 * math.sqrt(rn.random()), rn.uniform(0, TAU), rn.uniform(0, 16)
        e, v = Vector((rn.uniform(0, TAU), rn.uniform(0, TAU), rn.uniform(0, TAU))), 0.075 * (1.35 - 0.55 * (rad / 1.45) ** 2)
        lane = Vector((rad * math.cos(ang), 0, rad * math.sin(ang)))
        stuck, w1, w2, r2 = i < 74, rn.uniform(0, TAU), rn.uniform(-1, 1), rn.uniform(0.22, 0.85)
        hug = mouth_ + Vector((r2 * math.cos(w1) * math.sqrt(1 - w2 * w2), 0.7 * r2 * math.sin(w1) * math.sqrt(1 - w2 * w2) - 0.05, 0.8 * r2 * w2 - 0.10))
        late, gulp = rn.uniform(-9, 9), rn.uniform(-6, 44)

        def run(g, y0=y0, v=v, lane=lane, e=e, stuck=stuck, hug=hug, late=late, gulp=gulp, i=i):
            fix = clot - 20 if stuck and clot - 20 < g < spit + 40 else g          # đang dồn cục thì không quấn vòng: quấn giữa chừng làm tế bào nhảy chỗ
            free = lane + Vector((0, y0 + (g - a0) * v - 16 * math.floor((y0 + (fix - a0) * v) / 16) - 3, 0))
            near = 0.95 * (1 - st(free.y, 0.15, 1.0))                              # trước ống kính là khoảng trống: tế bào dạt ra sát thành mạch
            off = math.hypot(free.x, free.z + 0.15)
            if off < near:
                free = Vector((free.x * near / max(off, 1e-3), free.y, -0.15 + (free.z + 0.15) * near / max(off, 1e-3)))
            spin, size = 1.0, 0.27
            if stuck:
                hold = st(g, clot - 8 + late, so + late * 0.5) * (1 - st(g, spit + 3 + late, spit + 26 + late))
                free = free.lerp(hug, hold)
                spin = 1 - 0.9 * hold
            if g > drink - 6 and i % 2 == 0:                                       # bị hút: xoáy vào miệng ống rồi chui lên
                u = st(g, drink - 6 + gulp, drink + 12 + gulp)
                free = free.lerp(mouth_ + Vector((0, 0, -0.05 + 0.9 * max(0.0, u - 0.8) * 5)), u ** 1.6)
                size = 0.27 * (1 - 0.72 * st(u, 0.55, 1.0)) * (1 if u < 0.999 else 1e-3)
            return Matrix.Translation(free) @ Euler(e + Vector((0.055, 0.035, 0.0)) * (g * spin)).to_matrix().to_4x4() @ Matrix.Scale(size, 4)
        S.move(P.put(f"rbc{i}", cell), run, scale=True)
    web = R.solid(Q.tagged("fibrin"), (0.95, 0.80, 0.58), rough=0.4, glow=0.12)     # tơ đông máu quấn quanh cục
    rnd = np.random.RandomState(6)
    pts = []
    for _ in range(90):
        p, q = rnd.normal(0, 0.55, 3), rnd.normal(0, 0.55, 3)
        t = np.linspace(0, 1, 9)[:, None]
        pts.append(np.array(mouth_) + (1 - t) * p + t * q + 0.12 * np.sin(t * 6 + rnd.uniform(0, 6)) * rnd.normal(0, 1, 3))
    net = tubes("fibrin", np.array(pts), 0.016, web, seg=6)
    grown = lambda g: max(1e-3, st(g, clot + 2, so + 6) * (1 - st(g, spit + 4, spit + 17)))
    S.move(net, lambda g: Matrix.Translation(mouth_) @ Matrix.Scale(grown(g), 4) @ Matrix.Translation(-mouth_), scale=True)
    for i in range(110):                                                           # nước bọt: giọt sáng phun ra rồi trôi theo dòng, loang rộng
        d = Vector((rn.gauss(0, 0.5), rn.gauss(0.75, 0.35), rn.gauss(-0.35, 0.40)))
        t0, size = spit - 2 + i * 0.42, rn.uniform(0.030, 0.085)
        ob = R.ball((0, 0, 0), size, _teal, 16)
        full = ob.scale.copy()

        def spray(g, d=d, t0=t0, ob_scale=full):
            t = max(0.0, g - t0)
            p = Vector((0.30, 1.48, 0.55)) + d * 1.7 * (1 - math.exp(-t / 16)) + Vector((0, 0.030 * t, 0))
            return Matrix.Translation(p) @ Matrix.Diagonal((*(ob_scale * (st(t, 0, 5) + 1e-4) * (1 - 0.6 * st(t, 40, 90))), 1))
        S.move(ob, spray, scale=True)
    for y, pw, c in ((-2.2, 60, (1.0, 0.80, 0.68)), (0.6, 60, (1.0, 0.66, 0.52)), (5.5, 190, (1.0, 0.34, 0.22)), (10, 220, (1.0, 0.24, 0.16))):
        R.area((0.5, y, 1.25), (0, y + 1.6, 0), pw * 0.55, c, 0.9).visible_camera = False
    glow = R.area((0.9, 0.7, 0.5), mouth_, 1, SPIT, 0.6)
    glow.visible_camera = False
    S.value(glow.data, "energy", lambda g: 0.3 + 7 * st(g, spit, spit + 14))


def _drops(S, spots, sway=0.05):
    """Giọt nước bọt lơ lửng: spots = [(điểm, cỡ, hàm sống(g) → 0..1)]."""
    m = _spit(glow=0.30)
    for i, (p, r, live) in enumerate(spots):
        ob = R.ball((0, 0, 0), r, m, 20)
        sc = ob.scale.copy()
        S.move(ob, lambda g, p=p, i=i, sc=sc, live=live: Matrix.Translation(Vector(p) + Vector((sway * math.sin(g * 0.06 + i), sway * math.cos(g * 0.05 + i * 2), sway * math.sin(g * 0.04 + i * 3)))) @ Matrix.Diagonal((*(sc * max(1e-4, live(g))), 1)), scale=True)


def pool(S):
    """Rơi xuống theo lỗ kim đang khép: dưới đáy còn nguyên vũng nước bọt phát sáng."""
    a, end = S.f("C12", "but"), S.f("C12", 1)
    S.track("pool", lambda _g: Vector((0.0, 0.8, -1.35)))
    if S.ghost:
        return
    room = lambda p: ((np.hypot(p[:, 0], p[:, 1] - 0.2) < 0.75) & (p[:, 2] > -1.2)) | (((p[:, 0] / 1.5) ** 2 + ((p[:, 1] - 0.7) / 1.2) ** 2 + ((p[:, 2] + 1.35) / 0.9) ** 2) < 1) | ((p[:, 1] < 0.4) & (np.abs(p[:, 0]) < 1.1) & (p[:, 2] > -2.6) & (p[:, 2] < 2.6))
    _tissue(S, seed=5, clear=room, exposure=0.05)
    rn = R.rng(21)
    rows, blob = [], []
    for _i in range(130):
        w, k = rn.uniform(0, TAU), math.sqrt(rn.random())
        blob.append(((1.25 * k * math.cos(w), 0.75 + 0.95 * k * math.sin(w), -1.45 + rn.gauss(0, 0.16) * (1.3 - k)), rn.uniform(0.07, 0.20) * (1.25 - 0.6 * k)))
    for i in range(16):                                                            # vài giọt còn đọng dọc đường kim
        rows.append(((0.10 * math.sin(i * 2.2), 0.2 + 0.08 * math.cos(i * 1.7), 3.4 - 0.29 * i), rn.uniform(0.03, 0.07), lambda _g: 1.0))
    wet = _spit("pool", glow=0.22, alpha=0.62)
    k = Q.Kit()                                                                    # một vũng dịch liền, sánh, len giữa các sợi (không phải chùm bóng)
    for p, r in blob:
        k.ball(p, r, wet, 16)
    pool_ = k.ob("spit_pool")
    fuse = pool_.modifiers.new("fuse", "REMESH")
    fuse.mode, fuse.voxel_size, fuse.use_smooth_shade = "VOXEL", 0.035, True
    ease_ = pool_.modifiers.new("ease", "SMOOTH")
    ease_.factor, ease_.iterations = 0.5, 14
    S.move(pool_, lambda g: Matrix.Translation((0, 0.75, -1.45)) @ Matrix.Diagonal((1 + 0.012 * math.sin(g * 0.10), 1 + 0.012 * math.sin(g * 0.08 + 1), 1 + 0.03 * math.sin(g * 0.12 + 2), 1)) @ Matrix.Translation((0, -0.75, 1.45)), scale=True)
    _drops(S, rows)
    ray = R.area((0.0, 0.2, 4.35), (0.0, 0.4, -1.4), 1, (1.0, 0.84, 0.62), 0.45)
    S.value(ray.data, "energy", lambda g: 300 * (1 - 0.82 * st(g, a + 6, end)))    # lỗ khép, vệt nắng tắt dần
    ray.visible_camera = False
    R.area((0.0, 0.7, -0.6), (0.0, 0.8, -1.5), 18, SPIT, 1.3).visible_camera = False


def cells(S):
    """Tế bào miễn dịch vây lấy giọt nước bọt; tế bào mast vỡ, hạt histamine cam bắn tung."""
    a, hit, lets, hist = S.f("C13", 0), S.f("C13", "attacks"), S.f("C13", "lets"), S.f("C13", "histamine")
    core = Vector((0.15, 1.1, 0.0))
    S.track("core", lambda _g: core)
    if S.ghost:
        return
    room = lambda p: (np.linalg.norm(p - np.array(core), axis=1) < 1.75) | ((p[:, 1] < 0.6) & (np.hypot(p[:, 0], p[:, 2]) < 1.9))
    _tissue(S, seed=9, clear=room, exposure=0.10)
    rn = R.rng(31)
    rows = []
    for i in range(46):                                                            # nước bọt trôi vào, bị nuốt dần sau khi va chạm
        w = rn.uniform(0, TAU)
        d = 1.15 + rn.random() * 0.95
        p = core + Vector((d * math.cos(w), -0.35 + rn.gauss(0, 0.3), d * math.sin(w)))
        rows.append((p, rn.uniform(0.045, 0.12), lambda g, q=i: 1 - 0.85 * st(g, hit + 6 + q * 0.7, hit + 22 + q * 0.7)))
    _drops(S, rows, 0.09)
    skin_ = R.solid(Q.tagged("membrane"), (0.80, 0.52, 0.86), rough=0.16, coat=1.0, alpha=0.22, glow=0.10)
    gold = R.solid(Q.tagged("granule"), (1.0, 0.36, 0.045), rough=0.25, coat=0.8, glow=1.15)
    nuc = R.flesh(Q.tagged("nucleus"), (0.20, 0.06, 0.30), (0.42, 0.18, 0.55), wet=0.6, rough=0.3, sss=0.6, sss_scale=0.1, scale=6, bump=0.4, dist=0.03)
    ball = R.ball((0, 0, 0), 1.0, skin_, 96)
    R.displace(ball, 0.55, 0.16)
    burst = lambda g: st(g, lets - 2, lets + 10)
    S.move(ball, lambda g: Matrix.Translation(core) @ Matrix.Rotation(g * 0.004, 4, "Z") @ Matrix.Scale(0.98 + 0.035 * math.sin(g * 0.22) * (1 + st(g, hit, lets)) + 0.24 * burst(g), 4), scale=True)
    S.move(R.ball((0, 0, 0), 0.36, nuc, 48), lambda g: Matrix.Translation(core + Vector((0.12, 0.25, -0.10))))
    for i in range(330):
        w, z, r = rn.uniform(0, TAU), rn.uniform(-1, 1), 0.86 * rn.random() ** 0.4
        d = Vector((math.cos(w) * math.sqrt(1 - z * z), math.sin(w) * math.sqrt(1 - z * z), z))
        t0, far = lets + rn.uniform(-1, 26), rn.uniform(0.9, 3.0)
        ob = R.ball((0, 0, 0), rn.uniform(0.045, 0.085), gold, 14)

        def fling(g, d=d, r=r, t0=t0, far=far, i=i):
            t = max(0.0, g - t0)
            shake = 0.025 * st(g, hit, lets) * math.sin(g * 1.7 + i)
            return core + d * (r + shake + far * (1 - math.exp(-t / 11))) + Vector((0, 0, 0.004 * t))
        S.move(ob, fling)
    white = R.flesh(Q.tagged("white"), (0.55, 0.58, 0.70), (0.90, 0.92, 0.98), wet=0.8, rough=0.24, sss=0.8, sss_scale=0.15, scale=7, bump=0.5, dist=0.04)
    for i, (p, q, r) in enumerate((((-3.0, 0.9, 1.6), (-1.45, 0.45, 0.62), 0.42), ((3.2, 1.0, -1.2), (1.62, 0.55, -0.72), 0.46), ((2.4, 2.6, 2.6), (1.35, 1.4, 1.35), 0.40), ((-2.8, 2.0, -2.6), (-1.30, 1.0, -1.35), 0.38))):
        ob = R.ball((0, 0, 0), r, white, 72)
        R.displace(ob, 0.20, 0.12)
        full = ob.scale.copy()
        S.move(ob, lambda g, p=p, q=q, i=i, sc=full: Matrix.Translation(Vector(p).lerp(Vector(q), st(g, a - 12, hit + 10)) + Vector((0, 0, 0.03 * math.sin(g * 0.2 + i)))) @ Euler((g * 0.02, g * 0.015 + i, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((*sc, 1)), scale=True)
    fire = R.area(core + Vector((0, -1.0, 0.4)), core, 1, (1.0, 0.45, 0.12), 0.8)
    fire.visible_camera = False
    S.value(fire.data, "energy", lambda g: 2 + 70 * st(g, lets, hist + 14))
