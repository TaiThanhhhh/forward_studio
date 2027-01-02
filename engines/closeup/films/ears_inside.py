"""Trong tai của phim `ears`: ống tai và màng nhĩ (C02), khoang tai giữa (C04), ống thông xuống họng (C05, C06)."""
import math

import beats
import body_kit as BK
import ears_join as J
import ears_kit as E
import ears_tube as T
import inner
import numpy as np
import props as Q
import rig as R
from mathutils import Vector
from mathutils.noise import fractal

DARK = (0.016, 0.006, 0.006)


def at_end(S, shot):
    return S.f(shot, 1.0)


def _cap(g, a, b):
    return beats.ease((g - a) / max(1.0, b - a))


# ================================================================ khoang tai giữa
def room_walls():
    """Khoang tai giữa: hốc niêm mạc hồng ẩm, ụ nhô ở thành trong, cửa sổ tròn, phễu dẫn vào ống thông. Một mặt liền, có lỗ cho màng nhĩ."""
    k = Q.Kit()
    k.ball((0.00, 0.47, 0.08), 0.50, None, 36, (1.60, 0.88, 1.62)).ball((-0.06, 0.42, 0.78), 0.39, None, 30, (1.25, 0.74, 0.82)).ball((-0.62, 0.40, 0.45), 0.30, None, 24)
    k.lathe([(0, -0.02), (E.RIM * 0.99, -0.02), (E.RIM * 0.99, 0.32), (0, 0.32)], None, axis="Y", n=60)
    t0 = Vector(T.axes(0.0)[0])
    top = Vector(T.TOP)
    k.tube([(0.35, 0.50, 0.06), (0.72, 0.56, 0.00), tuple(top - t0 * 0.42), tuple(top), tuple(top + t0 * 0.16)], 0.30, None, n=30, res=8, radii=[1.1, 0.92, 0.55, 0.385, 0.385])
    m = E.tissue("middle_ear", (0.46, 0.125, 0.105), (0.86, 0.45, 0.36), amount=0.9, scale=3.6, wet=0.95, rough=0.22, bump=0.45, sss=0.08, fine=2.4)
    ob = BK.blend("middle_ear_wall", k, m, voxel=0.030, soft=6)
    co = inner.co_of(ob)
    nor = np.empty(len(co) * 3)
    ob.data.vertices.foreach_get("normal", nor)
    nor = nor.reshape(-1, 3)
    near = np.linalg.norm(co - np.array(T.TOP), axis=1)
    calm = BK.sm(near, 0.15, 0.6) * BK.sm(np.hypot(co[:, 0], co[:, 2]) + 2 * np.maximum(co[:, 1], 0), 0.50, 0.75)
    n = np.array([fractal(Vector(q * 1.9), 0.85, 2.1, 5) for q in co])
    co = co + nor * (0.075 * n * calm)[:, None]
    ump = np.exp(-(((co[:, 0] - 0.10) / 0.30) ** 2 + ((co[:, 2] + 0.10) / 0.30) ** 2)) * BK.sm(co[:, 1], 0.55, 0.85)
    well = np.exp(-(((co[:, 0] + 0.30) / 0.085) ** 2 + ((co[:, 2] + 0.16) / 0.085) ** 2)) * BK.sm(co[:, 1], 0.55, 0.8)
    seat = np.exp(-(((co[:, 0] + 0.145) / 0.15) ** 2 + ((co[:, 2] - 0.15) / 0.085) ** 2)) * BK.sm(co[:, 1], 0.55, 0.8)
    co[:, 1] += -0.17 * ump + 0.16 * well - 0.03 * seat
    ob.data.vertices.foreach_set("co", co.ravel())
    import bmesh  # noqa: PLC0415
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    flat = np.array(E.TILT.inverted())[:3, :3]
    gone = [v for v in bm.verts if (lambda q: q[1] < 0.17 and math.hypot(q[0], q[2]) < E.RIM * 1.04)(flat @ np.array(v.co))]
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    BK.slice_(ob, top + t0 * 0.05, t0)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    collar(m)
    cord = R.flesh(Q.tagged("tendon"), (0.66, 0.46, 0.38), (0.94, 0.80, 0.68), scale=18, bump=0.35, dist=0.006, wet=0.85, rough=0.26, sss_scale=0.03)
    BK.cable("chorda", [(-1.00, 0.24, 0.02), (-0.72, 0.20, 0.10), (-0.40, 0.16, 0.30), (-0.05, 0.22, 0.44), (0.25, 0.17, 0.46), (0.70, 0.25, 0.38), (1.05, 0.34, 0.40)], 0.021, cord, strands=3, seed=3)
    return ob


def collar(m):
    """Rãnh xương quanh màng nhĩ: vành niêm mạc nối mép màng với thành khoang, không còn kẽ hở."""
    rows = []
    for i, (r, y) in enumerate(((0.462, -0.03), (0.485, 0.02), (0.510, 0.075), (0.555, 0.135), (0.625, 0.200), (0.72, 0.285), (0.84, 0.40), (0.98, 0.56))):
        row = []
        for a in np.linspace(0, math.tau, 120, endpoint=False):
            top = math.exp(-((a - 1.45) / 0.55) ** 2)                               # phía trên: trần xương thấp, chừa chỗ cho cổ xương búa đi lên
            n = 0.020 * fractal(Vector((math.cos(a) * 2.2, math.sin(a) * 2.2, i * 0.5)), 0.9, 2.1, 4) * min(1, i / 2)
            row.append(tuple(E.TILT @ Vector(((r + n) * math.cos(a), (y + n) * (1 - (0.92, 0.92, 0.92, 0.92, 0.92, 0.85, 0.65, 0.0)[i] * top), (r + n) * math.sin(a)))))
        rows.append(row)
    return Q.Kit().grid(rows, m, wrap=True).ob(Q.tagged("ear_sulcus"))


def backdrop():
    """Thành họng đối diện miệng ống: khe mở ra thì thấy niêm mạc hồng phía xa, không phải khoảng trống."""
    t, side, up = (np.array(q) for q in T.axes(1.0))
    c, rows = T.centre(1.0) + t * 2.1, []
    for v in np.linspace(-2.6, 2.6, 60):
        rows.append([tuple(c + side * u + up * v - t * (0.16 * (u * u + v * v) + 0.20 * fractal(Vector((u * 1.3, v * 1.3, 4)), 0.9, 2.1, 5))) for u in np.linspace(-2.6, 2.6, 60)])
    return Q.Kit().grid(rows, E.tissue("far_throat", (0.42, 0.10, 0.09), (0.84, 0.36, 0.30), amount=0.9, scale=2.5, wet=1.0, rough=0.22, bump=0.4, sss=0.1, fine=1.8)).ob(Q.tagged("far_throat"))


def glow(S, at, look, power, color=(1.0, 0.72, 0.52), size=0.5):
    return BK.lamp(at, look, power, color, size)


def chamber(S, b, **kw):
    """Khoang tai + màng nhĩ + xương, sáng từ phía ống tai lọt qua màng như đèn lồng."""
    BK.dark(S, DARK, exposure=0.10)
    room_walls()
    E.drum(S, b, **kw)
    E.bones(S, b)
    cord = R.flesh(Q.tagged("tendon_live"), (0.62, 0.40, 0.33), (0.92, 0.76, 0.64), scale=18, bump=0.35, dist=0.006, wet=0.85, rough=0.26, sss_scale=0.03)
    on = lambda p: (lambda g: E.TILT @ (E.swing(b(g)) @ Vector(p)))  # noqa: E731
    E.strand(S, "tensor", (0.34, 0.98, 0.33), on((0.075, 0.105, 0.46)), 0.022, cord, sag=0.01)
    E.strand(S, "ligament_top", (0.03, 0.34, 1.05), on((0.045, 0.19, 0.72)), 0.020, cord, sag=0.0)
    E.strand(S, "ligament_back", (-0.88, 0.44, 0.60), on((-0.40, 0.25, 0.60)), 0.026, cord, sag=0.01)
    E.strand(S, "fold", (-0.30, 0.90, 0.34), on((-0.145, 0.40, 0.18)), 0.007, cord, sag=0.03)
    glow(S, (0.05, -0.75, 0.10), (0, 0.1, 0), 9.0, (1.0, 0.80, 0.62), 0.5)
    glow(S, (-0.55, 0.42, 0.55), (0.2, 0.5, 0.0), 1.7, (1.0, 0.86, 0.74), 0.25)
    glow(S, (0.65, 0.45, 0.45), (-0.1, 0.5, 0.1), 0.9, (0.66, 0.78, 1.0), 0.3)


def rake():
    """Đèn xiên sát thành ống bên trái: chỗ lõm, chỗ phồng của màng nhĩ hiện thành sáng tối."""
    return glow(None, (0.27, -0.42, 0.20), (-0.16, 0.12, -0.08), 0.42, (1.0, 0.90, 0.80), 0.07)


# ================================================================ C02: chui vào ống tai, màng nhĩ bị ấn lõm
def canal(S):
    f0, f1, bent, like, press, on = S.f("C02", 0), S.f("C02", 1.0), S.f("C02", "bent"), S.f("C02", "like"), S.f("C02", "pressing"), S.f("C02", "on")
    go, thumb = beats.stroke(bent, up=12, hold=900, wind=0.0, hard=0.2), beats.stroke(press, up=9, hold=10, down=16, wind=0.0, hard=0.3)
    b = lambda g: 0.12 + 0.50 * go(g) + 0.40 * thumb(g) + 0.012 * E.breathe(g)  # noqa: E731
    go_in = lambda g: beats.ease((g - f0) / 38.0)  # noqa: E731
    drift = lambda g: (g - f0) / max(1.0, f1 - f0)  # noqa: E731
    pull = lambda g: beats.ease((g - (on - 12)) / max(1.0, f1 + 1 - (on - 12)))  # noqa: E731
    y_mid = lambda g: -1.12 + 0.14 * drift(g)  # noqa: E731
    y_pos = lambda g: (E.JOIN * (1 - go_in(g)) + y_mid(g) * go_in(g)) * (1 - pull(g)) + E.JOIN * pull(g)  # noqa: E731
    S.track("dive", lambda g: Vector(E.line(y_pos(g))) + Vector((-0.14, 0.08, 0.09)) * beats.ease((g - f0 - 6) / 40.0) * (1 - pull(g)))
    look = lambda g: _cap(g, f0, f0 + 36) * (1 - pull(g))  # noqa: E731
    S.track("dive_to", lambda g: Vector(E.line(-0.9)).lerp(Vector((0.02, 0.18, 0.02)), look(g)))
    S.track("drum", lambda _g: Vector((0.02, 0.20, 0.0)))
    _ = like
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.75)
    E.canal(1.0, J.HER_SKIN)
    rake()
    E.drum(S, b)
    E.bones(S, b)
    room_walls()
    glow(S, (0.1, 0.62, -0.35), (0, 0.1, 0), 0.5, (1.0, 0.55, 0.36), 0.4)


# ================================================================ C04: xuyên màng nhĩ vào căn phòng nhỏ
PASS = Vector((-0.20, 0.0, -0.17))


def pierce(S):
    """Từ ống tai qua màng nhĩ: màng bị ống kính đẩy căng rồi bật lại, máy đã ở trong khoang."""
    f0, there = S.f("C04", 0), S.f("C04", "theres")
    cross = f0 + 0.66 * (there - f0)
    p0, p1 = Vector(E.line(E.JOIN)), Vector((PASS.x, 0.36, PASS.z))

    def cam(g):
        t = min(1.0, max(0.0, (g - f0) / max(1.0, there + 6 - f0)))
        u = 1.0 - (1.0 - t) ** 1.7
        return p0.lerp(p1, u)
    S.track("dive", cam)
    S.track("dive_to", lambda _g: Vector((0.02, 0.75, 0.10)))
    _ = cross
    if S.ghost:
        return
    base = lambda g: 0.06 + 0.012 * E.breathe(g)  # noqa: E731
    was = float(E.skin_y(np.array(PASS.x), np.array(PASS.z), 0.06))

    def push(g):
        gap = cam(g).y + 0.10 - (was + 0.04)
        deep = max(0.0, gap)
        if deep > 0.24:
            deep = 0.24 * math.exp(-(deep - 0.24) / 0.03) * math.cos((deep - 0.24) * 40)
        return PASS.x, PASS.z, deep, 0.13
    chamber(S, base, push=push)
    E.canal(1.0, J.MAN_SKIN)


VIEW = (Vector((-0.66, 0.47, -0.13)), Vector((0.55, 0.47, 0.02)))


def room(S):
    """Trong khoang nhìn ra trước: màng nhĩ sáng bên phải, ba xương treo ở giữa, miệng ống tối ở cuối."""
    S.track("ossicles", lambda _g: Vector((0.0, 0.34, 0.30)))
    S.track("mouth", lambda _g: Vector((0.95, 0.66, -0.12)))
    if S.ghost:
        return
    chamber(S, lambda g: 0.05 + 0.03 * E.breathe(g))


# ================================================================ C05, C06: theo ống xuống họng, rồi cửa khép lại
STOP = 0.60


def _way(u):
    """Đường máy từ khoang tai vào lòng ống: u 0..1 tới miệng ống, 1..2 dọc ống tới STOP."""
    pts = [VIEW[0], Vector((-0.18, 0.40, -0.27)), Vector((0.34, 0.46, -0.18)), Vector((0.86, 0.62, -0.12)), Vector(T.centre(0.0))] + [T.point(s) for s in (0.12, 0.24, 0.36, 0.48, STOP)]
    import shoot  # noqa: PLC0415
    return Vector(shoot.spline(np.linspace(0, 2, len(pts)), [tuple(p) for p in pts], u))


def _inside(u):
    """Vị trí s của máy trong ống."""
    return (u - 8 / 9) / (10 / 9) * STOP


def tube(S):
    a, door, end = S.f("C05", 0), S.f("C05", "door"), S.f("C05", 1.0)
    f6, closing, shut = S.f("C06", 0), S.f("C06", "that"), S.f("C06", "shut")
    _ = door

    def u(g):
        x = min(1.0, max(0.0, (g - a) / (end - a)))
        return 2.0 * (0.35 * x + 0.65 * (x * x * (3 - 2 * x)))
    drift = lambda g: 0.0 if g < f6 else 0.03 * _cap(g, f6, shut)  # noqa: E731
    S.track("eye", lambda g: _way(u(g)) + (T.point(STOP + drift(g)) - T.point(STOP)))

    def ahead(g):
        w = u(g)
        near = Vector((0.95, 0.66, -0.12))
        far = T.point(min(1.35, max(0.0, _inside(w)) + 0.42))
        return near.lerp(far, beats.ease(w / 1.05))
    S.track("ahead", ahead)
    if S.ghost:
        return
    gate = lambda g: 1 - 0.80 * _cap(g, closing - 34, closing + 6) - 0.20 * _cap(g, shut - 9, shut + 1)  # noqa: E731
    squish = lambda g: beats.ring(g - shut - 1, 2.2, 6.0)  # noqa: E731

    def wide(s, g):
        c = _inside(u(g)) + drift(g)
        ball = np.exp(-((s - c) / 0.34) ** 2) * 0.80
        if g < f6 - 1:
            return ball
        front = c + 0.20 + 0.45 * gate(g)                                          # chỗ khép tiến từ họng lên tới sát ống kính
        return ball * (1 - BK.sm(s, front - 0.10, front + 0.06)) * (1 + 0.05 * squish(g)) + 0.10 * BK.s1(gate(g)) * (s > front)
    BK.dark(S, DARK, exposure=0.10)
    chamber(S, lambda g: 0.05 + 0.02 * E.breathe(g))
    S.exposure = 0.10
    T.tube(S, wide, shake=lambda g: 0.003 * math.sin(g * 0.35))
    backdrop()
    t, _s, up = T.axes(1.0)
    glow(S, tuple(T.point(1.0) + Vector(t) * 0.35 + Vector(up) * 0.5), tuple(T.point(1.0) + Vector(t) * 2.0), 1.3, (1.0, 0.74, 0.58), 0.5)
    lit = glow(S, tuple(T.point(1.0) + Vector(t) * 1.1 + Vector(up) * 0.3), tuple(T.point(0.8)), 0.5, (1.0, 0.62, 0.44), 0.7)
    S.value(lit.data, "energy", lambda g: 0.5 * (0.12 + 0.88 * (gate(g) if g >= f6 else 1.0)))
    J.cloud(S, "C06", "out")


STAGES = {"canal": canal, "pierce": pierce, "room": room, "tube": tube}
