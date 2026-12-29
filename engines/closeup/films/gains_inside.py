"""D-057 — phim gains, trong cơ: hành lang thớ cơ có dây thần kinh chẻ nhánh, đầu tận của dây trên một sợi cơ, và sợi cơ nhìn siêu gần."""
import math

import bpy
import inner
import numpy as np
import rig as R
import tunnel
from gains_kit import FPS, HOT, TAU, along, curve, glows, st
from mathutils import Matrix, Vector
from props import Kit

# ================================================================ trong cơ: thớ cơ hai bên, dây thần kinh chẻ nhánh ở giữa
UNITS = 6
PLATE = (1.55, 2.05, 2.55, 1.80, 2.95, 3.35)                                        # chỗ từng nhánh chạm thớ (mét của hành lang)
WALLS = 18


def axon(i):
    """Đường của sợi thần kinh thứ i: sáu sợi xoắn nhẹ thành bó ở giữa, tới gần chỗ chạm thì tách ra bám vào thớ cơ. Trả về (điểm, quãng đường tới đầu tận)."""
    k = axon.home[i]
    a1 = TAU * k / WALLS
    x1 = PLATE[i]
    x0 = x1 - 0.95
    a0 = TAU * i / UNITS
    xs = np.linspace(-1.2, x1, 170)
    g = np.array([st((x - x0) / 0.95) for x in xs]) ** 1.2
    ang = a0 + 1.1 * xs * (1 - g)
    d = 0.030 * (1 - g)
    y = np.cos(ang) * d + np.cos(a1) * (tunnel.WALL - 0.012) * g
    z = np.sin(ang) * d + np.sin(a1) * (tunnel.WALL - 0.012) * g
    p = tunnel.line(xs) + np.stack([xs * 0, y, z], -1)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return p, far


axon.home = (4, 13, 8, 16, 1, 10)                                                   # thớ cơ trung tâm của mỗi nhóm


def riding(i, t0, speed):
    """Vị trí xung thứ i ở khung g: rời điểm x = −1.2 lúc t0 (giây)."""
    p, far = axon(i)

    def fn(g):
        d = min(far[-1], max(0.0, (g / FPS - t0) * speed))
        return Vector([float(np.interp(d, far, p[:, j])) for j in range(3)])
    fn.reach = lambda x: float(np.interp(x, p[:, 0], far))
    fn.end = float(far[-1])
    return fn


def hall(S, trains, *, speed=3.0, power=26.0, fiber=2.6, spread=2.6, pull=1.0, dark=1.0, steady=False):
    """trains[i] = [(giây xung rời đầu dây, độ mạnh)] của nhóm i. Nhóm nào có xung tới thì thớ của nhóm đó sáng lan từ chỗ chạm ra hai đầu rồi co ngắn lại."""
    S.inside, S.far, S.hand = True, 60.0, 0.45
    S.sky((0.010, 0.0035, 0.0025), 1.0)
    rnd, L, W = R.rng(21), tunnel.L, tunnel.WALL
    xs = np.linspace(-1.3, L + 1.0, 170)
    mid = tunnel.line(xs)
    unit = {}
    for u, k in enumerate(axon.home):
        for q in (k, k - 1, k + 1):
            unit[q % WALLS] = u
    mats = []
    for u in range(UNITS):
        m = inner.muscle_mat()
        m.name = f"unit{u}"
        if steady:                                                                  # xung dày: thớ sáng đều chứ không chớp từng cái
            t0 = trains[u][0][0]
            glows(S, m, [(t0 + 0.30, 1.0)], attr="arr", speed=speed, power=fiber, idle=0.0, wide=0.30, tail=60, color=(1.0, 0.25, 0.05), grain_=True, hold=True)
        else:
            glows(S, m, trains[u], attr="arr", speed=speed, power=fiber, idle=0.0, wide=0.16, tail=3.6, color=(1.0, 0.30, 0.07), grain_=True)
        mats.append(m)
    dull = inner.muscle_mat()
    dull.name = "rest_wall"
    for k in range(WALLS):
        a, r = TAU * k / WALLS + rnd.uniform(-0.05, 0.05), rnd.uniform(0.105, 0.140)
        far, wob, w2 = W + r * 0.72 + rnd.uniform(0.0, 0.04), rnd.uniform(0, 6), rnd.uniform(0.5, 1.3)
        c = mid + np.stack([xs * 0, math.cos(a) * (far + 0.028 * np.sin(w2 * xs * 2 + wob)), math.sin(a) * (far + 0.028 * np.cos(w2 * xs * 2 + wob))], -1)
        u = unit.get(k)
        ob = tunnel.pipe(f"fib{k}", c, tunnel._strands(rnd, r), mats[u] if u is not None else dull, ring=72, squash=4.2, tone=rnd.random())
        if u is None:
            continue
        reach, x1 = axon(u)[1][-1], PLATE[u] + (0.0 if k == axon.home[u] else rnd.uniform(-0.12, 0.12))
        co = inner.co_of(ob)
        inner.write(ob, "arr", reach + 0.05 * abs(k - axon.home[u]) + np.abs(co[:, 0] - x1) * spread)
        new, cen = co.copy(), c[np.repeat(np.arange(len(xs)), 72)]                  # co ngắn: hai đầu bị kéo về chỗ chạm, bụng thớ dày lên
        thick = 1 + 0.13 * np.exp(-((co[:, 0] - x1) / 1.1) ** 2)
        new[:, 1:] = cen[:, 1:] + (co[:, 1:] - cen[:, 1:]) * thick[:, None]
        new[:, 0] = x1 + (co[:, 0] - x1) * 0.94
        ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="pull")
        key.data.foreach_set("co", new.ravel())
        hits = [(t + reach / speed + 0.10, w) for t, w in trains[u]]
        S.value(key, "value", lambda g, hits=hits: pull * min(1.0, sum(w * twitch(g / FPS - t) for t, w in hits)))
    for i in range(WALLS):
        a = TAU * (i + 0.5) / WALLS
        tunnel.pipe(f"back{i}", mid + np.stack([xs * 0, xs * 0 + math.cos(a) * (W + 0.24), xs * 0 + math.sin(a) * (W + 0.24)], -1), 0.15, dull, ring=18, squash=4.2, tone=rnd.random() * 0.4)
    pads = R.flesh("pads", (0.62, 0.40, 0.18), (0.96, 0.78, 0.48), scale=60, bump=0.2, dist=0.001, sss_scale=0.006, wet=0.8)
    for u in range(UNITS):
        m = tunnel._fiber_mat(f"axon{u}", (0.55, 0.35, 0.14), (0.95, 0.78, 0.46), grain=760, bump=0.6, wet=0.7, sss=0.006)
        glows(S, m, trains[u], speed=speed, power=power, idle=0.03 * dark, wide=0.024 if steady else 0.055, tail=2.4 if steady else 4.5)
        p, far = axon(u)
        obs = [tunnel.pipe(f"ax{u}", p, lambda uu, a: 0.0165 * (1 - 0.35 * np.maximum(0, uu - 0.7) / 0.3) * (1 - 0.16 * np.abs(np.sin(uu * 34)) ** 30), m, ring=20, squash=3.0, u0=0, u1=far[-1])]
        k = axon.home[u]
        spots = []
        for j in range(7):                                                          # đầu tận xoè như bàn tay, mỗi ngón có một miếng đệm áp vào thớ cơ
            q = k + (j % 3 - 1) * 0.55
            a = TAU * q / WALLS
            tip_x = PLATE[u] + 0.10 + 0.075 * (j // 3) + rnd.uniform(-0.03, 0.03)
            tip = tunnel.line(tip_x) + np.array([0, math.cos(a) * (W + 0.004), math.sin(a) * (W + 0.004)])
            root = p[-14 - 2 * (j % 4)]
            bend = (root + tip) / 2 + (tunnel.line((root[0] + tip[0]) / 2) - (root + tip) / 2) * 0.10
            c = curve([root, bend, tip], 10)
            d0 = far[-14 - 2 * (j % 4)]
            obs.append(tunnel.pipe(f"tw{u}_{j}", c, lambda uu, a: 0.0072 * (1 - 0.3 * uu), m, ring=10, squash=3.0, u0=d0, u1=d0 + float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())))
            spots += [(tip + np.array([rnd.uniform(-0.014, 0.014), rnd.uniform(-0.010, 0.010), rnd.uniform(-0.010, 0.010)]), rnd.uniform(0.010, 0.016)) for _ in range(4)]
        inner.join(obs, f"axon{u}")
        pm = pads.copy()
        pm.name = f"pads{u}"
        R.dots(f"pads{u}", spots, pm, seg=2)
        nd = pm.node_tree.nodes["Principled BSDF"]
        nd.inputs["Emission Color"].default_value = (*HOT, 1)
        S.value(nd.inputs["Emission Strength"], "default_value", lambda g, u=u, e=far[-1]: 0.05 + (2.2 if steady else 7.0) * min(1.0, sum(w * flash(g / FPS - t - e / speed) for t, w in trains[u])))
    vein = R.flesh("ven", (0.030, 0.040, 0.150), (0.10, 0.14, 0.36), scale=34, bump=0.25, dist=0.004, sss_scale=0.02, wet=0.9, rough=0.26)
    art = R.flesh("art", (0.36, 0.012, 0.010), (0.70, 0.045, 0.030), scale=38, bump=0.25, dist=0.004, sss_scale=0.02, wet=0.9, rough=0.24)
    for n, m, r, a0, d in (("art", art, 0.026, 3.9, 0.30), ("ven", vein, 0.032, 5.2, 0.31), ("cap", art, 0.010, 0.9, 0.36)):
        a = a0 + 0.35 * np.sin(1.1 * xs + a0)
        g_ = tunnel.bumps(rnd, 0.07)
        tunnel.pipe(n, mid + np.stack([xs * 0, np.cos(a) * d, np.sin(a) * d], -1), lambda u, b, r=r, g_=g_: r * g_(u, b), m, ring=28)
    threads(rnd)
    motes(S)
    R.area((L + 0.9, 0.1, 0.15), (0, 0, 0), 3.5 * dark, (1.0, 0.36, 0.16), 0.6)
    R.area((L * 0.45, 0.30, 0.38), (L * 0.45, 0, 0), 2.6 * dark, (0.45, 0.62, 1.0), 2.8, size_y=0.10)


def threads(rnd, n=95):
    """Sợi liên kết mảnh, cong, giăng sát thành cơ; giữa hành lang để trống cho máy bay."""
    m = tunnel._fiber_mat("thread", (0.42, 0.30, 0.24), (0.80, 0.66, 0.55), grain=400, bump=0.2, wet=0.6, sss=0.004)
    obs = []
    for i in range(n):
        x, a = rnd.uniform(0.0, tunnel.L + 0.4), rnd.uniform(0, TAU)
        b, x2 = a + rnd.choice((-1, 1)) * rnd.uniform(0.35, 0.95), x + rnd.uniform(-0.25, 0.25)
        r = tunnel.WALL + 0.02
        p, q = (tunnel.line(u) + np.array([0, math.cos(c) * r, math.sin(c) * r]) for u, c in ((x, a), (x2, b)))
        s = np.linspace(0, 1, 16)[:, None]
        sag = ((p + q) / 2 - tunnel.line((x + x2) / 2)) * rnd.uniform(0.0, 0.22) + np.array([rnd.uniform(-0.05, 0.05), 0, 0])
        w = rnd.uniform(0.0005, 0.0015)
        obs.append(tunnel.pipe(f"th{i}", p + (q - p) * s + sag * np.sin(math.pi * s), lambda u, _a, w=w: w * (1 + 2.5 * (2 * np.abs(u - 0.5)) ** 6), m, ring=6))
    inner.join(obs, "threads")
    fat = R.flesh("fat", (0.62, 0.34, 0.08), (0.95, 0.66, 0.26), scale=30, bump=0.12, dist=0.003, sss_scale=0.030, wet=0.9, rough=0.24, radius=(1, 0.6, 0.2))
    spots = []
    for _ in range(12):
        x, a = rnd.uniform(0.6, tunnel.L), rnd.uniform(0, TAU)
        spots += [(tunnel.line(x + rnd.gauss(0, 0.06)) + np.array([0, math.cos(a + e) * (tunnel.WALL + 0.01), math.sin(a + e) * (tunnel.WALL + 0.01)]), rnd.uniform(0.012, 0.026)) for e in [rnd.gauss(0, 0.10) for _ in range(rnd.randint(4, 8))]]
    R.dots("fat", spots, fat, seg=3)


def core(x, toward=None, k=0.0):
    """Điểm giữa hành lang tại x, lệch về phía điểm `toward` một đoạn k (0..1): chỗ đặt máy an toàn, không chui vào cơ."""
    a = Vector([float(v) for v in tunnel.line(x)])
    return a.lerp(Vector((x, toward.y, toward.z)), k) if toward else a


def twitch(t):
    """Một xung → thớ co nhanh rồi nhả chậm (giây)."""
    return 0.0 if t < 0 else (t / 0.10) * math.exp(1 - t / 0.10) if t < 0.10 else math.exp(-((t - 0.10) / 0.34) ** 1.4)


def flash(t):
    return 0.0 if t < -0.05 else math.exp(-((t / 0.05) ** 2)) if t < 0 else math.exp(-t / 0.22)


def motes(S, n=420, r=0.40, length=None, seed=4):
    """Hạt li ti trôi trong dịch mô, chạy theo khung phim."""
    rnd, L = R.rng(seed), length or tunnel.L
    m = R.solid("motes", (0.9, 0.6, 0.42), rough=0.3, glow=0.35)
    ob = R.dots("motes", [(tunnel.line(x) + np.array([0, math.cos(a) * d, math.sin(a) * d]), rnd.uniform(0.0008, 0.0026)) for x, a, d in ((rnd.uniform(-1, L), rnd.uniform(0, 6.28), rnd.uniform(0.08, r)) for _ in range(n))], m)
    S.move(ob, lambda g: Vector((0.0011 * (g % 600), 0.004 * math.sin(g / 40), 0)))
    return ob


def c04in(S):
    """Mọi thứ im lìm; tới chữ "nerve" một xung duy nhất phóng qua ống kính, tới chỗ chạm rồi thớ cơ mới sáng và co."""
    t0, hit, v = S.f("C04", "when") / FPS + 0.05, S.f("C04", "it") / FPS, None
    ride0 = riding(2, 0, 1.0)
    v = ride0.end / (hit - t0)
    ride = riding(2, t0, v)
    S.track("pulse", ride)
    end = Vector(axon(2)[0][-1])
    S.track("plate", lambda _g: end)
    mid = core(end.x)
    way = Vector((0, end.y - mid.y, end.z - mid.z)).normalized()
    off = Vector((0, -way.z, way.y))                                               # đứng lệch hẳn một bên để dây không chắn ống kính
    a, c = S.f("C04", 0.30), S.f("C04", 1)
    far = along([(a, 0.02), (hit * FPS, end.x - 0.98), (c + 3, end.x - 0.66)])
    cord = np.array([tuple(p) for p in axon(2)[0]], float)
    cord = cord[np.argsort(cord[:, 0])]
    S.track("aim", lambda g: Vector([float(np.interp(min(end.x, far(g) + 1.25), cord[:, 0], cord[:, i])) for i in range(3)]))      # mắt máy luôn dõi theo chính sợi dây, một mét phía trước
    first, last = Vector((0, -0.11, 0.13)), off * 0.21 + way * 0.05
    S.track("fly", lambda g: core(far(g)) + first.lerp(last, st((g - a) / (hit * FPS - a))))      # bay dọc đường cong của hành lang, không cắt ngang thớ cơ
    if S.ghost:
        return
    one = [(t0, 1.0)]
    hall(S, [[], [], one, [], [(t0 + 0.05, 0.9)], []], speed=v, power=34, fiber=1.8)


def c06in(S):
    """Xung nối đuôi nhau; tới "woke" thì từng nhóm thớ lần lượt bừng sáng như cửa sổ lúc chập tối."""
    f0, woke = S.f("C06", "nerves") / FPS, S.f("C06", "woke") / FPS
    v = 3.6
    S.track("rider", riding(2, S.f("C06", "nerves") / FPS - 0.28, 2.0))
    if S.ghost:
        return
    fast = lambda t0, k, w=1.0: [(t0 + k + 0.21 * i, w) for i in range(22)]
    first = {1: fast(f0 - 1.2, 0.0), 2: fast(f0 - 1.2, 0.09)}
    trains = [first.get(u) or fast(woke - axon(u)[1][-1] / v - 0.10 + 0.20 * k, 0.03 * k, 1.0) for u, k in zip(range(UNITS), (0, 0, 0, 1, 2, 3), strict=True)]
    hall(S, trains, speed=v, power=11, fiber=0.55, pull=0.8, steady=True)


# ================================================================ C05: đầu tận của dây trên một sợi cơ
def c05in(S):
    """Siêu cận: dây thần kinh xoè đầu tận trên một sợi cơ. Xung thưa và yếu: chỉ hai miếng đệm loé, sợi cơ hửng một quãng ngắn rồi tắt, các sợi bên cạnh vẫn tối."""
    S.inside, S.far, S.hand = True, 40.0, 0.4
    t0 = S.f("C05", 0) / FPS
    S.track("pad", lambda _g: Vector((0.0, -0.135, 0.0)))
    if S.ghost:
        return
    S.sky((0.010, 0.0035, 0.0025), 1.0)
    rnd, zs = R.rng(8), np.linspace(-1.5, 1.5, 150)
    weak, v = [(t0 - 0.45 + 1.05 * i, 1.0) for i in range(4)], 0.80
    path = curve([(0.62, -0.78, 0.95), (0.40, -0.52, 0.55), (0.18, -0.30, 0.24), (0.05, -0.20, 0.10)], 24)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
    reach = float(far[-1]) + 0.12
    cells = [(0.0, 0.0, 0.130), (-0.262, 0.045, 0.128), (0.258, 0.055, 0.124), (-0.13, 0.235, 0.132), (0.135, 0.245, 0.130), (-0.40, 0.27, 0.13), (0.40, 0.28, 0.13), (0.0, 0.47, 0.14), (-0.27, 0.48, 0.14), (0.28, 0.50, 0.14), (-0.53, 0.06, 0.13), (0.52, 0.08, 0.13)]
    for i, (x, y, r) in enumerate(cells):
        m = cell_mat(f"cell{i}")
        c = np.stack([x + 0.018 * np.sin(1.4 * zs + i), y + 0.016 * np.sin(1.1 * zs + 2 * i), zs], -1)
        lump = tunnel.bumps(rnd, 0.05)
        ob = tunnel.pipe(f"cell{i}", c, lambda u, a, r=r, g=lump: r * g(u, a), m, ring=64, squash=1.0, tone=rnd.random())
        if i == 0:
            co = inner.co_of(ob)
            inner.write(ob, "arr", reach + np.sqrt(co[:, 2] ** 2 + (np.arctan2(co[:, 0], -co[:, 1]) * 0.13) ** 2) * 1.7)
            glows(S, m, [(a + 0.05, w) for a, w in weak], attr="arr", speed=v * 2.2, power=0.55, idle=0.0, wide=0.10, tail=3.0, color=(1.0, 0.28, 0.05))
    m = tunnel._fiber_mat("axon", (0.55, 0.35, 0.14), (0.95, 0.78, 0.46), grain=760, bump=0.6, wet=0.7, sss=0.006)
    glows(S, m, weak, speed=v, power=7.0, idle=0.03, wide=0.07, tail=2.2)
    obs = [tunnel.pipe("ax", path, lambda u, a: 0.034 * (1 - 0.30 * u) * (1 - 0.20 * np.abs(np.sin(u * 9.5)) ** 40), m, ring=28, squash=3.0, u0=0, u1=far[-1])]
    dim, lit = [], []
    for j in range(9):                                                              # các ngón của đầu tận, mỗi ngón kết bằng một miếng đệm áp sát màng sợi cơ
        a, z = math.radians(-62 + 124 * ((j * 5) % 9) / 8), -0.13 + 0.26 * j / 8 + rnd.uniform(-0.02, 0.02)
        tip = np.array([math.sin(a) * 0.137, -math.cos(a) * 0.137, z])
        mid = np.array([math.sin(a) * 0.186, -math.cos(a) * 0.186, z * 0.55 + 0.05])
        c = curve([path[-1], mid, tip], 14)
        d = float(np.linalg.norm(np.diff(c, axis=0), axis=1).sum())
        obs.append(tunnel.pipe(f"tw{j}", c, lambda u, _a: 0.0125 * (1 - 0.35 * u), m, ring=14, squash=3.0, u0=far[-1], u1=far[-1] + d))
        (lit if j in (3, 5) else dim).extend((tip * np.array([0.985, 0.985, 1]) + np.array([rnd.uniform(-0.007, 0.007), 0, rnd.uniform(-0.011, 0.011)]), rnd.uniform(0.013, 0.019)) for _ in range(3))
    inner.join(obs, "axon")
    for name, spots, k in (("pad_dim", dim, 0.0), ("pad_lit", lit, 2.4)):
        pm = R.flesh(name, (0.62, 0.40, 0.18), (0.96, 0.78, 0.48), scale=60, bump=0.2, dist=0.001, sss_scale=0.006, wet=0.8)
        R.dots(name, spots, pm, seg=3)
        nd = pm.node_tree.nodes["Principled BSDF"]
        nd.inputs["Emission Color"].default_value = (*HOT, 1)
        S.value(nd.inputs["Emission Strength"], "default_value", lambda g, k=k: 0.02 + k * sum(w * flash(g / FPS - t - reach / v) for t, w in weak))
    tiny = R.flesh("tiny", (0.40, 0.015, 0.010), (0.75, 0.06, 0.04), scale=50, bump=0.1, sss_scale=0.01, wet=0.8)
    for i, (x, y) in enumerate(((-0.135, -0.055), (0.385, -0.02))):                 # mao mạch len giữa các sợi
        tunnel.pipe(f"cap{i}", np.stack([x + 0.022 * np.sin(5 * zs + i), y + 0.02 * np.sin(4 * zs), zs], -1), 0.016, tiny, ring=16)
    m = R.solid("motes", (0.9, 0.6, 0.42), rough=0.3, glow=0.25)
    ob = R.dots("motes", [(np.array([rnd.uniform(-0.5, 0.6), rnd.uniform(-0.8, -0.16), rnd.uniform(-0.8, 0.9)]), rnd.uniform(0.0008, 0.0030)) for _ in range(130)], m)
    S.move(ob, lambda g: Vector((0.01 * math.sin(g / 50), 0, -0.0009 * (g % 900) + 0.2)))
    R.area((-0.9, -0.9, 0.9), (0, 0, 0), 9, (1.0, 0.72, 0.52), 0.5)
    R.area((0.9, 0.35, 0.6), (0, 0.05, 0), 8, (0.42, 0.60, 1.0), 0.5)


def cell_mat(name, dark=(0.24, 0.022, 0.018), light=(0.46, 0.070, 0.048), pitch=0.0125):
    """Sợi cơ nhìn siêu gần: vân ngang đều đặn, bóng ướt, ánh sáng lọt nhẹ qua da sợi."""
    m, nt, p = R._nodes(name)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "fib"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(at.outputs["Vector"], sep.inputs[0])

    def op(kind, *xs):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        for i, x in enumerate(xs):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]
    soft, big = R._noise(nt, at.outputs["Vector"], 60, 4, 0.6), R._noise(nt, at.outputs["Vector"], 9, 2, 0.5)
    ph = op("ADD", op("DIVIDE", op("MULTIPLY", sep.outputs[0], 20.0), pitch), op("MULTIPLY", soft, 0.55))
    band = op("ADD", 0.5, op("MULTIPLY", op("SINE", op("MULTIPLY", ph, TAU)), 0.5))
    tone = op("ADD", op("MULTIPLY", band, 0.55), op("MULTIPLY", big, 0.55))
    nt.links.new(R._ramp(nt, tone, [(0.22, dark), (0.80, light)]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.40, 0.6, 0.16
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.35, 0.02
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.28, 0.14)
    R._bump(nt, p, tone, 0.35, 0.0025)
    return m


# ================================================================ C12, C13: một sợi cơ nhìn siêu gần, từng đốt nhỏ
UNIT, RAD, STEP = 0.30, 0.074, 0.166                                                # dài một đốt, bán kính một hàng, khoảng cách hai hàng
TORN = ((-2, 0), (0, 1), (1, -1), (-1, -2), (2, 2), (0, -3), (-1, 3))               # đốt hỏng: (đốt thứ mấy, hàng thứ mấy)


def segment(name, seed=0, torn=False):
    """Một đốt cơ: hai đĩa vàng ở đầu, sợi mảnh nhạt mọc từ đĩa vào, bó sợi dày đỏ có đầu nhỏ ở giữa. torn = có khoá hình "torn": đĩa vặn sóng, sợi đứt, cong."""
    k, rnd = Kit(), R.rng(3)
    thick = R.solid("thick", (0.50, 0.040, 0.045), rough=0.38, coat=0.5) if "thick" not in bpy.data.materials else bpy.data.materials["thick"]
    thin = R.solid("thin", (0.80, 0.42, 0.24), rough=0.42, coat=0.4) if "thin" not in bpy.data.materials else bpy.data.materials["thin"]
    disc = R.solid("disc", (0.92, 0.66, 0.30), rough=0.35, coat=0.6, glow=0.10) if "disc" not in bpy.data.materials else bpy.data.materials["disc"]
    ring = [(0.0, 0.0)] + [(0.034, a) for a in np.linspace(0, TAU, 6, endpoint=False)] + [(0.062, a + 0.2) for a in np.linspace(0, TAU, 11, endpoint=False)]
    for r, a in ring:
        y, z = r * math.cos(a), r * math.sin(a)
        k.tube([(x, y, z) for x in np.linspace(-0.088, 0.088, 7)], 0.0074, thick, n=7)
        if r > 0.05:
            for x in np.linspace(-0.078, 0.078, 8):
                if abs(x) > 0.012:
                    k.ball((x, y * 1.13, z * 1.13), 0.0062, thick, 6)
        b = a + 0.30
        for s in (-1, 1):
            k.tube([(s * x, (r + 0.008) * math.cos(b), (r + 0.008) * math.sin(b)) for x in np.linspace(UNIT / 2, 0.040, 7)], 0.0036, thin, n=5)
    for s in (-1, 1):
        k.lathe([(0, -0.0045), (RAD * 0.96, -0.0045), (RAD, 0), (RAD * 0.96, 0.0045), (0, 0.0045)], disc, (s * UNIT / 2, 0, 0), "X", 28)
    ob = k.ob(name)
    if torn:
        rnd = R.rng(40 + seed)
        co = inner.co_of(ob)
        ph = [rnd.uniform(0, TAU) for _ in range(4)]
        amp = 0.034 * np.exp(-(co[:, 0] / 0.13) ** 2) + 0.018
        new = co.copy()
        new[:, 0] += amp * (1.5 * np.sin(44 * co[:, 2] + ph[0]) + np.sin(61 * co[:, 1] + ph[1]))
        new[:, 1] += amp * 0.8 * np.sin(23 * co[:, 0] + 38 * co[:, 2] + ph[2])
        new[:, 2] += amp * 1.0 * np.sin(19 * co[:, 0] + 45 * co[:, 1] + ph[3])
        ob.shape_key_add(name="Basis")
        key = ob.shape_key_add(name="torn")
        key.data.foreach_set("co", new.ravel())
        return ob, key
    return ob


def block(name):
    """Một khối đạm nhỏ: ba hạt dính nhau, nhạt màu, hơi sáng để mắt theo được."""
    m = bpy.data.materials.get("block") or R.solid("block", (0.10, 0.46, 0.50), rough=0.32, coat=0.7, glow=0.22)
    k = Kit()
    for p, r in (((0, 0, 0), 0.0130), ((0.0135, 0.005, 0.006), 0.0100), ((-0.0105, -0.003, 0.010), 0.0092)):
        k.ball(p, r, m, 12)
    return k.ob(name)


def fly_in(S, ob, goal, land, seed, slow=62):
    """Khối đạm trôi theo dòng dịch rồi bị hút vào đúng chỗ ở khung `land`."""
    rnd = R.rng(seed)
    a = goal + Vector((rnd.uniform(0.5, 1.1), rnd.uniform(-0.55, -0.30), rnd.uniform(-0.45, 0.45)))
    b = goal + Vector((rnd.uniform(0.05, 0.22), -0.20, rnd.uniform(-0.10, 0.10)))
    sp = [rnd.uniform(-2.0, 2.0) for _ in range(3)]

    def fn(g):
        u = (g - land + slow) / slow
        if u <= 0:
            p = a + Vector((0.004 * (land - slow - g), 0, 0.02 * math.sin(g / 11 + seed)))
        elif u < 0.8:
            p = a.lerp(b, st(u / 0.8)) + Vector((0, 0, 0.02 * math.sin(g / 11 + seed) * (1 - u)))
        else:
            p = b.lerp(goal, min(1.0, (u - 0.8) / 0.2) ** 2)
        k = 1.0 if u < 1 else max(0.25, 1 - 0.75 * st((g - land) / 16))
        w = (g - land) / FPS if g < land else 0.0
        return Matrix.Translation(p) @ Matrix.Rotation(sp[0] * w, 4, "X") @ Matrix.Rotation(sp[1] * w, 4, "Z") @ Matrix.Scale(k, 4)
    return S.move(ob, fn, scale=True)


def fibre(S, heal=None, grow=None):
    """heal(i) = khung đốt hỏng thứ i lành (None = lành hết); grow = (khung đầu, khung cuối): hai hàng mới xếp dần ở mép trên, màng sợi bị đẩy lên."""
    S.inside, S.far, S.hand = True, 40.0, 0.4
    S.sky((0.010, 0.0035, 0.004), 1.0)
    good = segment("seg")
    me, cols = good.data, range(-7, 8)
    good.hide_render = True
    torn = {} if heal is None else {q: i for i, q in enumerate(TORN)}
    lift = (lambda g: 0.0) if grow is None else (lambda g: 2 * STEP * st((g - grow[0]) / (grow[1] - grow[0])))
    spots = [(c, r, 0) for r in range(-6, 6) for c in cols] + [(c, r, 1) for r in range(-6, 6) for c in cols]
    for c, r, d in spots:
        at = Vector((c * UNIT, 0.145 * d, (r + 0.5 * d) * STEP))
        if d == 0 and (c, r) in torn:
            i = torn[(c, r)]
            ob, key = segment(f"torn{i}", i, True)
            ob.location = at
            done = heal(i)
            S.value(key, "value", lambda g, h=done: 1 - st((g - h) / 9))
            rnd = R.rng(90 + i)
            for j in range(8):
                p = at + Vector((rnd.uniform(-0.11, 0.11), -0.060, rnd.uniform(-0.05, 0.05)))
                fly_in(S, block(f"b{i}_{j}"), p, done - 7 + 1.7 * j, 10 * i + j)
            continue
        ob = bpy.data.objects.new(f"s{c}_{r}_{d}", me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = at
    if grow:
        for row in range(2):                                                        # hàng mới: từng đốt hiện ra từ phải sang trái, khối đạm tới trước
            for n, c in enumerate(cols):
                t = grow[0] + (grow[1] - grow[0]) * (0.46 * row + 0.50 * n / 14)
                at = Vector((c * UNIT, 0, (6 + row) * STEP))
                ob = bpy.data.objects.new(f"new{row}_{c}", me)
                bpy.context.scene.collection.objects.link(ob)
                S.move(ob, lambda g, at=at, t=t: Matrix.Translation(at + Vector((0, -0.10 * (1 - st((g - t) / 9)), 0.05 * (1 - st((g - t) / 9))))) @ Matrix.Scale(max(0.001, st((g - t) / 9)), 4), scale=True)
                for j in range(3):
                    fly_in(S, block(f"g{row}_{n}_{j}"), at + Vector((-0.09 + 0.09 * j, -0.055, 0.02 * (j - 1))), t + 2 * j, 300 + 40 * row + 3 * n + j, 48)
    skin = R.flesh("sheath", (0.40, 0.10, 0.075), (0.72, 0.30, 0.22), scale=9, bump=0.35, dist=0.006, sss_scale=0.03, wet=0.9, rough=0.24)
    xs, ys = np.linspace(-2.4, 2.4, 60), np.linspace(-0.40, 0.75, 16)
    for s, z0 in ((1, 6 * STEP - 0.02), (-1, -6.6 * STEP)):                         # màng bọc trên, dưới; sợi láng giềng nằm sát phía ngoài
        k = Kit()
        k.grid([[(x, y, s * (-0.30 * max(0, -y) ** 1.4 * 2.2 - 0.22 * max(0, y - 0.15) ** 1.5) + 0.010 * math.sin(3 * x + 5 * y)) for y in ys] for x in xs], skin)
        ob = k.ob(f"sheath{s}")
        S.move(ob, lambda g, z0=z0, s=s: Vector((0, 0, z0 + (lift(g) if s > 0 else 0))))
        cm = cell_mat(f"next{s}", pitch=0.05)
        c = tunnel.pipe(f"next{s}", np.stack([xs, 0.10 + 0 * xs, 0.02 * np.sin(2 * xs)], -1), 0.42, cm, ring=60, squash=1.0)
        S.move(c, lambda g, z0=z0, s=s: Vector((0, 0, z0 + s * 0.435 + (lift(g) if s > 0 else 0))))
    m, rnd = R.solid("motes", (0.9, 0.6, 0.42), rough=0.3, glow=0.3), R.rng(5)
    ob = R.dots("motes", [(np.array([rnd.uniform(-2.0, 2.4), rnd.uniform(-0.9, -0.12), rnd.uniform(-1.0, 1.2)]), rnd.uniform(0.0008, 0.0028)) for _ in range(220)], m)
    S.move(ob, lambda g: Vector((-0.0016 * (g % 900) + 0.3, 0, 0.01 * math.sin(g / 30))))
    R.area((-1.2, -1.3, 1.3), (0, 0, 0), 26, (1.0, 0.74, 0.54), 0.7)
    R.area((1.6, -0.7, -0.6), (0, 0, 0), 12, (0.45, 0.60, 1.0), 0.6)


def c12(S):
    rep = S.f("C12", "repairs")
    order = {0: 1, 1: 0, 2: 2, 3: 3, 4: 4, 5: 5, 6: 6}
    S.track("tear", lambda _g: Vector((0.0, -0.06, STEP)))
    if S.ghost:
        return
    fibre(S, heal=lambda i: rep - 16 + 6.5 * order[i] if i else rep - 26)


def c13(S):
    a = S.f("C13", "takes")
    b = S.f("C13", "about") + 8
    S.track("edge", lambda g: Vector((0, 0, 6 * STEP + 2 * STEP * st((g - a) / (b - a)))))
    if S.ghost:
        return
    fibre(S, grow=(a - 6, b))


def c13b(S):
    """Mặt cắt ngang của bắp tay: nhiều sợi cùng nở ra một chút, chen nhau; ngày và đêm lướt qua vài lượt."""
    S.inside, S.far, S.hand = True, 40.0, 0.4
    a, b = S.f("C13", "three"), S.f("C13", 1)
    if S.ghost:
        return
    S.sky((0.012, 0.005, 0.004), 1.0)
    rnd = R.rng(17)
    m, nt, p = R._nodes("cut")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v1 = nt.nodes.new("ShaderNodeTexVoronoi")
    v1.inputs["Scale"].default_value, v1.feature = 74, "DISTANCE_TO_EDGE"
    nt.links.new(tc.outputs["Object"], v1.inputs["Vector"])
    nt.links.new(R._ramp(nt, v1.outputs["Distance"], [(0.02, (0.30, 0.030, 0.026)), (0.10, (0.70, 0.11, 0.085)), (0.34, (0.88, 0.27, 0.19))]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.55, 0.18, 0.35
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.4, 0.02, (1.0, 0.3, 0.15)
    R._bump(nt, p, v1.outputs["Distance"], 0.5, 0.004)
    wall = R.flesh("coat", (0.52, 0.22, 0.15), (0.82, 0.52, 0.38), scale=30, bump=0.2, dist=0.002, sss_scale=0.01, wet=0.9)
    pitch, th = 0.262, np.linspace(0, TAU, 48, endpoint=False)
    k = 0
    for j in range(-6, 7):
        for i in range(-4, 5):
            x, z = (i + 0.5 * (j % 2)) * pitch + rnd.uniform(-0.016, 0.016), j * pitch * 0.866 + rnd.uniform(-0.016, 0.016)
            y0, ph = rnd.uniform(-0.05, 0.05), rnd.uniform(0, 0.5)
            hexa = 1 + 0.62 * (1 / np.cos((th - ph * 0.3) % (TAU / 6) - TAU / 12) - 1)
            r = 0.128 * hexa * (1 + 0.05 * np.sin(2 * th + rnd.uniform(0, 6)) + 0.035 * np.sin(3 * th + rnd.uniform(0, 6))) * rnd.uniform(0.94, 1.04)
            q = Kit()
            rings = [[(f * r[n % 48] * math.cos(th[n % 48]), y0 - 0.005 * (1 - f ** 4), f * r[n % 48] * math.sin(th[n % 48])) for n in range(49)] for f in (0.0, 0.3, 0.6, 0.85, 0.955)]
            q.grid(rings, m)
            side = [[(f * r[n % 48] * math.cos(th[n % 48]), y0 + d, f * r[n % 48] * math.sin(th[n % 48])) for n in range(49)] for f, d in ((0.955, -0.0004), (0.975, -0.006), (0.995, -0.003), (1.0, 0.006), (1.0, 0.7))]
            q.grid(side, wall)
            ob = q.ob(f"f{k}")
            t = a - 14 + 26 * rnd.random()
            S.move(ob, lambda g, x=x, z=z, t=t, j=j, i=i: Matrix.Translation((x * (0.93 + 0.07 * st((g - t) / 40)), 0, z * (0.93 + 0.07 * st((g - t) / 40)))) @ Matrix.Diagonal((0.84 + 0.16 * st((g - t) / 40), 1, 0.84 + 0.16 * st((g - t) / 40), 1)), scale=True)
            k += 1
    tis = R.flesh("tissue", (0.48, 0.24, 0.17), (0.78, 0.52, 0.40), scale=14, bump=0.6, dist=0.01, sss_scale=0.02, wet=0.9)
    Kit().box((4, 0.02, 4), (0, 0.055, 0), tis).ob("tissue")
    cap = R.flesh("cap", (0.40, 0.012, 0.010), (0.75, 0.05, 0.035), scale=40, bump=0.1, sss_scale=0.01, wet=0.9)
    R.dots("caps", [(np.array([(rnd.randint(-4, 4) + 0.25) * pitch, 0.012, (rnd.randint(-5, 5) + 0.33) * pitch * 0.866]), rnd.uniform(0.018, 0.026)) for _ in range(34)], cap, seg=3)
    day, night = R.area((0, -1.6, 0), (0, 0, 0), 1, (1.0, 0.74, 0.48), 0.6), R.area((0.9, -1.4, 1.0), (0, 0, 0), 1, (0.30, 0.45, 1.0), 0.9)
    turns = 3.0
    ph = lambda g: turns * TAU * (g - a + 10) / (b - a + 10)
    S.value(day.data, "energy", lambda g: 2 + 34 * max(0.0, math.sin(ph(g))) ** 0.8)
    S.value(night.data, "energy", lambda g: 5 + 9 * max(0.0, -math.sin(ph(g))))

    def sun(g):
        w = (ph(g) % TAU) / math.pi
        at = Vector((-1.6 + 3.2 * min(1.0, w), -1.15, 0.7 + 0.8 * math.sin(math.pi * min(1.0, w))))
        return Matrix.Translation(at) @ (-at).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    S.move(day, sun)
