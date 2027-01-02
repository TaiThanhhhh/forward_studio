"""Bên trong cơ thể của phim `horse`: thở dốc, đùi sáng lên rồi máy lao qua da vào bắp cơ đang co (C09); lỗ mồ hôi, giọt dâng, loang, bay hơi (C12)."""
import math

import beats
import belly_water as W
import body_kit as BK
import bpy
import dive
import downhill_kit as DK
import events
import hair_shoes as H
import horse_hill as HH
import horse_land as L
import joins
import mosquito_kit as M
import moves
import numpy as np
import places_kit as P
import props as Q
import real
import rig as R
import tunnel as TU
from mathutils import Matrix, Vector

V3, tau = Vector, math.tau
TONE = L.RUN["skin"]
SIDE = "L"


def marks(S):
    return S.f("C09", 0), S.f("C09", "heat"), S.f("C09", "and"), S.f("C09", "heat", 2), S.f("C09", 1.0)


def legs(S):
    """Người chạy thở dốc; lớp trong suốt lan từ gối lên hông, bắp đùi sáng lên; máy lao vào giữa đùi."""
    a, heat, and_, cut, _b = marks(S)
    clock = DK.clocked([(a, 0.55), (heat - 4, 0.35), (and_, 0.0), (cut + 30, 0.0)])
    man = L.man(y0=0.0, f0=0.0, speed=3.6, clock=clock, look=(0.1, -7, 1.3))
    man = man.plus({"+jaw": lambda g: (1.0, 0.20 + 0.20 * math.sin(tau * (g - a) / 24)), "+ch": lambda g: (1.0, (-3.0 * math.sin(tau * (g - a) / 24), 0, 0))})
    q = SIDE
    look = {**L.RUN, "xray": {"at": [f"knee{q}", f"hip{q}"], "r": 0.125, "glass": 1.25, "from": f"knee{q}", "amount": [(S.l("C09", "heat") - 4, 0), (S.l("C09", "and") + 4, 1), (S.l("C09", "heat", 2) - 7, 1), (S.l("C09", "heat", 2) - 1, 0)], "show": ["bone", "muscle", "vessel"],
                              "fire": {"at": [f"knee{q}", f"hip{q}"], "r": 0.085, "amount": [(S.l("C09", "heat"), 0), (S.l("C09", "and"), 1), (S.l("C09", "heat", 2) - 6, 1), (S.l("C09", "heat", 2), 0)], "color": "#ff8a3a", "power": 3.0}}}
    S.person("run", look=look, keys=[(0, {**moves.mood("strain", 0.5)}, 0)], **man)
    J = moves.J
    bone = lambda g: S.bone("run", f"thigh{q}", min(g, go))  # noqa: E731
    nor = lambda g: (bone(g).to_3x3() @ V3((0.30, -0.95, 0.10))).normalized()  # noqa: E731
    door = lambda g: bone(g) @ (J[f"hip{q}"].lerp(J[f"knee{q}"], 0.74)) + nor(g) * 0.066  # noqa: E731
    S.track("run", man.at)
    S.track("door", door)
    go = and_ + 3
    n0 = nor(go)
    hold = lambda g: door(g) + n0 * 1.28  # noqa: E731
    last = dive.into(door, nor, hold(go), go, cut)
    S.track("dive", lambda g: hold(g) if g < go else last(g))
    if S.ghost:
        return
    S.near, S.shutter = 0.002, 0.25
    L.moor(S, "noon", flock=False)
    DK.cloth(S, "run", man)
    dive.torch(S, S.tracks["dive"], door, go + 2, cut)
    HH.face_light(S, man, 40, at=(1.6, -1.9, 2.2))
    real.mood(bpy.context.scene, man.at(a + 20) + V3((0, 0, 1.6)), world=0.8)


AIM = V3((0.0, 0.0, 0.0))


def _bundle(name, pts, r, m, ring=22, seed=1):
    rnd = R.rng(seed)
    ph = [rnd.uniform(0, tau) for _ in range(4)]
    return TU.pipe(name, pts, lambda u, a: r * (1 + 0.16 * np.sin(2 * a + ph[0] + 2 * u) + 0.08 * np.sin(5 * a + ph[1]) + 0.05 * np.sin(u * 17 + ph[2])), m, ring=ring, squash=4.0)


def thigh(S):
    """Giữa bắp đùi: các bó cơ đỏ ướt trượt ngắn lại từng nhịp, mạch máu xẻ dọc chở hồng cầu ấm trôi nhanh về phía da."""
    _a, _h, _n, cut, b = marks(S)
    arr = cut + 24
    dive.through(S, cut, arr, (0.10, -0.62, 0.10), AIM, tone=TONE, size=0.55, unit=10.0)
    pull = lambda g: 0.5 - 0.5 * math.cos(tau * (g - cut) / 21)  # noqa: E731
    S.track("vessel", lambda _g: V3((0.02, 0, 0)))
    if S.ghost:
        return
    BK.dark(S, (0.016, 0.0060, 0.0050), exposure=0.20)
    S.near = 0.01
    meat = [R.flesh(Q.tagged(f"fascicle{i}"), lo, hi, scale=9, bump=0.42, dist=0.006, rough=0.30, wet=0.75, sss=0.5, sss_scale=0.03, fiber=(0.35, 9, 9)) for i, (lo, hi) in enumerate((((0.22, 0.020, 0.015), (0.55, 0.090, 0.060)), ((0.26, 0.030, 0.020), (0.62, 0.130, 0.085)), ((0.18, 0.014, 0.012), (0.46, 0.065, 0.045))))]
    web = R.flesh(Q.tagged("perimysium"), (0.55, 0.38, 0.30), (0.92, 0.80, 0.70), scale=40, bump=0.2, dist=0.002, sss_scale=0.01, wet=0.8, rough=0.3)
    rnd = R.rng(5)
    for i in range(34):                                                            # ba lớp bó cơ chạy chéo, lớp sau đặc
        row = i % 3
        x = -1.15 + 0.205 * (i // 3) + 0.07 * row + rnd.uniform(-0.02, 0.02)
        y = 0.20 + 0.17 * row + rnd.uniform(-0.02, 0.02)
        lean = 0.30
        zs = np.linspace(-1.9, 1.9, 60)
        pts = np.stack([x + lean * zs + 0.03 * np.sin(zs * 1.7 + i), np.full(60, y) + 0.02 * np.sin(zs * 2.3 + 2 * i), zs], 1)
        ob = _bundle(f"fasc{i}", pts, 0.108 + 0.012 * rnd.random(), meat[i % 3], seed=i)
        ph = rnd.uniform(-3, 3)
        mid = V3((x, y, 0))
        ax = V3((lean, 0, 1)).normalized()
        S.move(ob, lambda g, mid=mid, ph=ph, ax=ax, s=(-1) ** i: Matrix.Translation(mid + ax * 0.075 * s * (pull(g + ph) - 0.5)) @ Matrix.Diagonal((1 + 0.10 * pull(g + ph), 1 + 0.10 * pull(g + ph), 1 - 0.07 * pull(g + ph), 1)) @ Matrix.Translation(-mid), scale=True)
    for i in range(40):                                                            # màng liên kết mảnh nối các bó
        x, z = rnd.uniform(-1.0, 1.0), rnd.uniform(-1.2, 1.2)
        p = np.array([(x, 0.10, z), (x + rnd.uniform(-0.05, 0.05), 0.07, z + 0.10), (x + rnd.uniform(0.05, 0.16), 0.11, z + rnd.uniform(0.1, 0.25))])
        t = np.linspace(0, 1, 9)[:, None]
        q = (1 - t) ** 2 * p[0] + 2 * t * (1 - t) * p[1] + t * t * p[2]
        TU.pipe(f"web{i}", q, 0.0035, web, ring=6)
    zs = np.linspace(-1.5, 1.5, 90)                                                # mạch máu xẻ dọc, dòng chảy lên và ra phía da
    path = np.stack([0.02 - 0.34 * zs + 0.05 * np.sin(zs * 2.4), -0.035 - 0.05 * np.cos(zs * 1.3), zs], 1)
    red = R.flesh(Q.tagged("vesselwall"), (0.36, 0.035, 0.028), (0.70, 0.17, 0.12), scale=16, bump=0.3, dist=0.004, rough=0.28, wet=0.8, sss_scale=0.02)
    tube = BK.wall("vessel", path, 0.100, red, ring=60, seed=4)
    co = np.empty(len(tube.data.vertices) * 3)
    tube.data.vertices.foreach_get("co", co)
    import bmesh  # noqa: PLC0415
    bm = bmesh.new()
    bm.from_mesh(tube.data)
    c = np.stack([np.interp(co.reshape(-1, 3)[:, 2], path[:, 2], path[:, j]) for j in range(2)], 1)
    gone = [v for v in bm.verts if v.co.y < c[v.index, 1] - 0.030 and abs(v.co.z) < 0.62 - 0.10 * math.sin(v.co.x * 40)]   # cửa sổ mở ở mặt trước, hai đầu vẫn kín
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(tube.data)
    bm.free()
    s = tube.modifiers.new("dày", "SOLIDIFY")
    s.thickness, s.offset = 0.014, 1.0
    rush = lambda g: 0.050 * (g - cut) + 0.10 * math.sin(tau * (g - cut) / 21) / tau * 2  # noqa: E731
    BK.blood(S, [tuple(q) for q in path], 0.088, rush, n=260, r=0.022, fill=0.92, pale=2)
    for i, (x0, z0, d) in enumerate(((0.10, -0.25, 1), (-0.12, 0.35, -1), (0.16, -0.75, 1))):  # nhánh nhỏ ôm lấy bó cơ
        t = np.linspace(0, 1, 26)
        p = np.stack([x0 + d * 0.9 * t, 0.06 + 0.05 * np.sin(t * 5 + i), z0 + 0.30 * t + 0.06 * np.sin(t * 9 + i)], 1)
        TU.pipe(f"twig{i}", p, lambda u, a: 0.026 * (1 - 0.6 * u), red, ring=14)
    BK.lamp((-1.1, -1.5, 1.2), (0, 0, 0), 46, (1.0, 0.84, 0.72), 0.7)
    BK.lamp((1.2, -0.9, -0.9), (0, 0.1, 0), 20, (1.0, 0.45, 0.25), 0.6)
    hot = BK.lamp((0.1, -0.5, -1.2), (0, 0.1, 0), 1, (1.0, 0.42, 0.14), 0.7)
    lit = hot if hot else next(o for o in reversed(bpy.data.objects) if o.type == "LIGHT")
    S.value(lit.data, "energy", lambda g: 26 * beats.ease((g - arr) / 30) * (0.85 + 0.15 * pull(g)))
    skin_join(S, "C09", "out")


def skin_join(S, shot, edge):
    """Mảng da khép lại trước ống kính khi máy lùi ra."""
    import figure as F  # noqa: PLC0415
    m = F.skin_mat(tuple(c * k for c, k in zip(R.hexlin(TONE), (0.62, 0.50, 0.42), strict=True)))
    m.name = Q.tagged(f"lid_{shot}{edge}")
    joins.sweep(S, joins.sheet(f"skinlid_{shot}{edge}", m, rough=0.007, seed=3), shot, edge, tilt=(0.1, 0.15, 0.2), way=(0, -1))


# ================================================================ C12: lỗ mồ hôi (đơn vị: mm)
PORES = [(0.0, 0.0, 1.0), (-3.4, 1.9, 0.7), (3.1, 2.6, 0.8), (-1.6, 5.2, 0.9), (2.2, 6.4, 0.7), (-5.2, 5.0, 0.8), (5.6, 6.2, 0.9), (-3.2, 8.6, 0.8), (0.9, 9.6, 0.9), (4.3, 10.8, 0.7), (-6.6, 10.4, 0.8), (-1.2, 13.4, 0.9), (7.6, 12.4, 0.8), (3.1, 15.6, 0.8), (-5.0, 15.4, 0.9), (4.6, -1.7, 0.7), (-4.7, -1.6, 0.6)]


def sky_stops():
    return [(0.0, (1.0, 0.86, 0.66)), (0.10, (0.62, 0.70, 0.78)), (0.4, (0.20, 0.36, 0.62)), (1.0, (0.06, 0.14, 0.36))]


def patch(x, y):
    """Mặt da lượn nhẹ, rãnh chéo, miệng lỗ mồ hôi lõm."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = -0.0042 * (x * x + 0.5 * (y - 4) ** 2) + 0.45 * (P.fbm(x * 0.13, y * 0.13, 4, 3) - 0.5)
    for s, k in ((0.9, 1.0), (-0.75, 0.8)):
        q = np.abs(((x + s * y) * 0.42 + 0.6 * P.fbm(x * 0.3, y * 0.3, 9, 3)) % 1.0 - 0.5)
        h = h - 0.20 * k * np.exp(-((0.5 - q) / 0.075) ** 2)
    h = h + 0.07 * (P.fbm(x * 1.6, y * 1.6, 6, 4) - 0.5)
    for px, py, s in PORES:
        d2 = (x - px) ** 2 + (y - py) ** 2
        h = h + 0.16 * s * np.exp(-((np.sqrt(d2) - 0.62 * s) / 0.26) ** 2) - 0.62 * s * np.exp(-d2 / (0.055 * s))
    return h


def pore(S):
    """Giọt dâng lên từ lỗ, rung theo bước chân, loang ra rồi mỏng dần; hơi nước cuộn lên và máy đi theo."""
    a, skin, pours, sweat, dry, away, b = (S.f("C12", 0), S.f("C12", "skin"), S.f("C12", "pours"), S.f("C12", "sweat"), S.f("C12", "dries"), S.f("C12", "carries"), S.f("C12", 1.0))
    ev = events.happen(S, "shake", pours + 6, V3((0, 0, 0.5)), 0.6)
    beatf = [pours + 6 + 21 * i for i in range(-2, 7)]
    jolt = lambda g: sum(0.20 * beats.ring(g - f, 3.4, 5.0) for f in beatf if g > f)  # noqa: E731
    ev.done.add("body")                                                            # cả mảng da và giọt nước nảy theo từng bước chân
    rise = lambda g: beats.ease((g - a) / (away - a)) * 2.0 + 17.0 * beats.ease((g - away) / (b - away + 14))  # noqa: E731
    S.track("drop", lambda _g: V3((0, 0, 0.45)))
    S.track("vapour", lambda g: V3((0.0, 1.5, rise(g))))
    if S.ghost:
        return
    M.scene(S, sky_stops(), 0.85, 0.05)
    S.shutter = 0.30
    M.V.sun((-0.75, 0.35, 0.60), 4.6, (1.0, 0.88, 0.70), 1.4)
    M.V.sun((0.8, -0.6, 0.6), 0.8, (0.62, 0.76, 1.0), 12)
    fine = np.arange(-9, 9, 0.07)
    far = 9 + np.cumsum(0.07 * 1.045 ** np.arange(95))
    xs = np.concatenate([-far[::-1], fine, far])
    ys = xs + 4
    X, Y = np.meshgrid(xs, ys)
    mat, _gain = M.skin("porehide")
    hide = P.field("porehide", xs, ys, patch(X, Y), mat)
    S.move(hide, lambda g: V3((0, 0, jolt(g))))
    fluff(S, jolt)
    grow = lambda g, k=0.0: (beats.ease((g - skin - 6 - k) / (sweat - skin)), beats.ease((g - dry - k) / 42))  # noqa: E731
    water = W.drop_mat("sweatfilm")
    for i, (px, py, s) in enumerate(PORES):
        blob(S, f"sweat{i}", px, py, s, lambda g, k=i * 2.3 if i else 0: grow(g, k), jolt, water)
    flecks(S, ev, water)
    spots, rnd = [], R.rng(4)
    for g in np.arange(dry - 4, b, 1.5):
        for _ in range(2):
            px, py, _s = PORES[rnd.randrange(len(PORES))] if rnd.random() < 0.6 else PORES[0]
            spots.append((g, V3((px + rnd.uniform(-1, 1), py + rnd.uniform(-1, 1), 0.3)), V3((rnd.uniform(0, 7), rnd.uniform(-2, 3), rnd.uniform(26, 52))), rnd.uniform(1.6, 3.6)))
    DK.cloud(S, spots, lambda g: g, name="vapour", mat=HH.heat_mat("vapour", 0.15, (1.0, 0.98, 0.94)), life=1.5, grow=1.6)
    HH.shade_sheet(S, "C12", "out", color=(0.62, 0.56, 0.50), way=(0, 1), span=15)
    skin_join(S, "C12", "in")


def blob(S, name, px, py, s, state, jolt, mat):
    """Một giọt: state(khung) → (đầy 0..1, khô 0..1). Dâng thành vòm, loang rộng, rồi mỏng tới biến mất."""
    nr, na = 16, 40
    r, t = np.linspace(0, 1, nr)[:, None], np.linspace(0, tau, na, endpoint=False)[None]
    lump = 1 + 0.07 * np.sin(3 * t + px) + 0.05 * np.sin(5 * t + 2 * py)

    def fn(g):
        full, dry = state(g)
        R_ = s * (0.10 + 1.15 * full + 1.05 * dry) * (1 - 0.35 * max(0.0, dry - 0.7) / 0.3)
        h = s * 1.02 * full * (1 - dry) ** 1.7 + 0.004
        wob = 1 + 0.9 * jolt(g - 1.5)
        x, y = px + R_ * r * np.cos(t) * lump / math.sqrt(max(0.5, wob)), py + R_ * r * np.sin(t) * lump / math.sqrt(max(0.5, wob))
        base = patch(x, y)
        level = base[-1].mean() if nr else 0.0
        z = np.maximum(base + 0.006, level + h * wob * np.sqrt(np.maximum(0, 1 - r ** 2)) + 0.0 * x)
        z[-1] = base[-1] - 0.01
        if dry > 0.985 or full < 0.01:
            z = base - 0.2
        return np.stack([x, y, z + jolt(g)], -1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nr - 1), np.arange(na), indexing="ij"))
    W.morph(S, name, fn, np.stack([i * na + j, (i + 1) * na + j, (i + 1) * na + (j + 1) % na, i * na + (j + 1) % na], 1), mat)


def flecks(S, ev, mat, n=70):
    """Giọt li ti bật khỏi da lúc bước chân dội lên."""
    rnd = np.random.default_rng(3)
    k = rnd.integers(0, len(PORES), n)
    p0 = np.array([(PORES[i][0], PORES[i][1], 0.9) for i in k]) + rnd.normal(0, 0.35, (n, 3)) * (1, 1, 0.3)
    v, r = np.stack([rnd.normal(0, 14, n), rnd.normal(0, 14, n), rnd.uniform(22, 62, n)], 1), rnd.uniform(0.04, 0.17, n)

    def fn(g):
        t = max(0.0, (g - ev.f) / 30)
        p = p0 + v * t
        p[:, 2] -= 90 * t * t
        return p, r * ((t > 0) & (p[:, 2] > patch(p[:, 0], p[:, 1])))
    W.beads(S, "flecks", fn, mat, 2)
    ev.done.add("matter")


def fluff(S, jolt):
    """Lông tơ thưa và mảnh, ngả theo gió: người gần như trần."""
    rnd = np.random.RandomState(6)
    n, k = 46, 12
    x, y = rnd.uniform(-16, 16, n), rnd.uniform(-3, 30, n)
    ok = np.array([min(math.hypot(a - px, b - py) for px, py, _s in PORES) > 1.5 and not (abs(a) < 2.2 and b < 2) for a, b in zip(x, y, strict=True)])
    x, y = x[ok], y[ok]
    t = np.linspace(0, 1, k)[None, :, None]
    root = np.stack([x, y, patch(x, y)], 1)
    d = H.unit(np.stack([rnd.normal(0.7, 0.2, len(x)), rnd.normal(0.35, 0.2, len(x)), np.full(len(x), 0.75)], 1))
    ln = rnd.uniform(3.0, 6.5, len(x))[:, None, None]
    pts = root[:, None] + d[:, None] * ln * t + np.array((0.5, 0.2, -0.35))[None, None] * ln * 0.6 * t * t
    ob = H.strands(pts, 0.040, M.V.hair_mat(Q.tagged("fluff"), (0.30, 0.17, 0.09), 0.3), name=Q.tagged("fluff"), taper=0.85)
    S.move(ob or next(o for o in reversed(bpy.data.objects) if "fluff" in o.name), lambda g: V3((0, 0, jolt(g))))


STAGES = {"legs": legs, "thigh": thigh, "pore": pore}
