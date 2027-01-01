"""Trên đường ray: C01–C03, C07, C08, C16, C17, C19 (mặt), C20. Nina ngồi hàng đầu bên trái mình (x > 0), Theo bên kia."""
import math

import bpy
import coaster_kit as T
import moves
import numpy as np
import places_kit as P
import props as Q
import props_kit
from coaster_kit import ease, FLOOR, path, row, SEAT, SIDE
from mathutils import Matrix, Vector
from moves import mood
from props import col, Kit

TOP = FLOOR + SEAT
S0 = T.CREST + 5.2                                                                 # chỗ tàu ở khung đầu C01, cũng là khung cuối C20
LAP, HIGH = Vector((SIDE + 0.105, -0.385, TOP + 0.170)), Vector((SIDE + 0.12, -0.54, TOP + 0.76))
VOID = lambda _g: 0.0  # noqa: E731


def lunch_way(u, g=0.0, t=0.0):
    """Bánh mì trong hệ hàng ghế: u 0 = nằm trên đùi, 1 = lơ lửng ngang ngực; xoay rất chậm."""
    p = LAP.lerp(HIGH, u) + Vector((0.012 * math.sin(g * 0.05), 0, 0.010 * math.sin(g * 0.07))) * min(1, 2 * u)
    return Matrix.Translation(p) @ Matrix.Rotation(-0.55 * min(1.0, 1.6 * u), 4, "X") @ Matrix.Rotation(0.35 * t, 4, (0.3, 0.9, 0.2)) @ Matrix.Rotation(2.75 + 0.5 * t, 4, "Z") @ Matrix.Scale(1.12, 4)


def lunch(S, s, u, spin):
    ob = T.sandwich()
    S.move(ob, lambda g: row(s(g)) @ lunch_way(u(g), g, spin(g)), scale=True)
    return ob


def flops(S, s, out):
    """Dép trái còn ở chân, dép phải tuột ra bay: out(khung) 0..1."""
    a = T.flop("flop_on")
    fit = Matrix.Translation((0.100, -0.112, -0.006)) @ Matrix.Rotation(0.10, 4, "Z")
    S.move(a, lambda g: S.bone("nina", "footL", g) @ fit, scale=True)
    b = T.flop("flop_off")

    def fly(g):
        u = out(g)
        p = Vector((SIDE + 0.13, -0.50, FLOOR + 0.05)).lerp(Vector((SIDE + 0.52, -0.92, FLOOR + 0.86)), u)
        return row(s(g)) @ Matrix.Translation(p) @ Matrix.Rotation(2.6 * u, 4, (0.9, 0.25, 0.35)) @ Matrix.Rotation(0.4 * u, 4, "Z")
    S.move(b, fly)


def points(S, s):
    """Mốc cho máy quay, mọi mốc trôi êm theo tàu."""
    S.shutter = 0.16                                                               # tàu lao nhanh: mặt phải rõ, chỉ nền nhoè
    S.track("nina", lambda g: row(s(g)) @ Vector((SIDE, -0.10, TOP + 0.42)))
    S.track("face", lambda g: row(s(g)) @ Vector((SIDE, -0.10, TOP + 0.76)))
    S.track("gap", lambda g: row(s(g)) @ Vector((SIDE, -0.14, TOP + 0.02)))
    S.track("mid", lambda g: row(s(g)) @ Vector((0, -0.10, TOP + 0.45)))
    S.track("bar", lambda g: row(s(g)) @ Vector((SIDE, -0.22, TOP + 0.27)))
    S.track("tail", lambda g: row(s(g) - 3 * T.PITCH) @ Vector((0, 0, TOP + 0.3)))


def seat_cam(S, s, name, p, q):
    """Máy gắn trên tàu: chỗ đặt và chỗ nhìn tính trong hệ hàng ghế."""
    S.track(f"{name}_at", lambda g: row(s(g)) @ Vector(p(g) if callable(p) else p))
    S.track(f"{name}_to", lambda g: row(s(g)) @ Vector(q(g) if callable(q) else q))


def sky_fill(S, s, k=1.0, at=(1.9, -1.6, 2.2)):
    """Tấm hắt sáng chạy theo tàu cho mặt không chìm trong bóng."""
    li = P.soft((0, 0, 3), (0, 0, 0), 46 * k, (1.0, 0.86, 0.72), 1.6)
    aim = Vector((SIDE, -0.1, TOP + 0.6))
    S.move(li, lambda g: (lambda a, b: Matrix.Translation(a) @ (b - a).to_track_quat("-Z", "Y").to_matrix().to_4x4())(row(s(g)) @ Vector(at), row(s(g)) @ aim))


def pair(S, s, lift, nina, theo, *, up=None, gaze=None, nina_hands="RL", more=None, shod=False):
    T.rider(S, "nina", T.NINA, s, 0, 1, keys=nina, lift=lift, gaze=gaze or (0.15, -3.0, 0.9), hands=nina_hands, seed=5, more=more, shod=shod)
    T.rider(S, "theo", T.THEO, s, 0, -1, keys=theo, lift=lambda g: 0.85 * lift(g), up=up, gaze=(0.05, -3.0, 0.7), seed=8)


# ================================================================ C01 và C20: đỉnh dốc
def _crest(S, s, u, face_n, face_t, up=None, rows=5):
    lift = lambda g: 0.012 + 0.092 * u(g)  # noqa: E731
    pair(S, s, lift, face_n, face_t, up=up, gaze=(1.0, -3.0, 1.45))
    S.track("lunch", lambda g: row(s(g)) @ lunch_way(0.10 + 0.72 * u(g), g, 0).translation)
    T.fill(S, s, range(1, rows), lift=lift, up=up)
    points(S, s)
    seat_cam(S, s, "side", (SIDE + 1.02, -0.50, TOP + 0.16), (SIDE + 0.02, -0.12, TOP + 0.085))
    if S.ghost:
        return
    T.park(S)
    T.track(90, 300)
    T.train(S, s, rows)
    T.loose_hair(S, "nina", lambda g: 0.10 + 0.90 * u(g))
    lunch(S, s, lambda g: 0.10 + 0.72 * u(g), lambda g: 0.15 + 0.9 * u(g))
    flops(S, s, lambda g: 0.16 + 0.80 * u(g))
    sky_fill(S, s)


def crest(S):
    f = lambda w, n=1: S.f("C01", w, n)  # noqa: E731
    s = T.roll(0, S0, 5.6, slow=0.34)
    u = path([(-12, -0.02), (0, 0.0), (f("in"), 0.18), (f("weigh"), 0.72), (f(1.0) + 4, 1.0)])
    up = lambda g: ease(g, -30, -20)  # noqa: E731
    _crest(S, s, u, [(-20, mood("surprise", 0.85), 0), (f("weigh"), mood("joy", 1.0, jaw=0.45), 12)], [(-20, mood("fear", 0.9), 0), (f("but"), mood("panic", 0.9), 10)], up)


def again(S):
    f = lambda w, n=1: S.f("C20", w, n)  # noqa: E731
    end = f(1.0)
    go = lambda g: S0 + 6.6 * (g - end) / (end - f(0) + 6)  # noqa: E731
    u = path([(f(0) - 6, -0.10), (f("lunch"), -0.10), (f("was"), -0.075), (end, 0.0), (end + 6, 0.03)])
    up = lambda g: ease(g, f("moment"), f("was"))  # noqa: E731
    _crest(S, go, u, [(f(0) - 20, mood("smirk", 0.8), 0), (f("lunch"), mood("curious", 0.9), 12), (f("astronaut"), mood("surprise", 0.85), 10)], [(f(0) - 20, mood("worry", 0.9), 0), (f("was"), mood("fear", 0.9), 12)], up)


# ================================================================ C02: cái cân dưới người
def _word(text, size, m, mx, parent=None, wide=None):
    cu = bpy.data.curves.new(Q.tagged(f"t_{text}"), "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = text, size, "CENTER", "CENTER", 0.0002
    cu.materials.append(m)
    ob = Q.put(f"t_{text}", cu, parent)
    ob.matrix_basis = mx
    return ob


def dial(S, name, marks, turn, *, r=0.085, unit="lb", red=None, face=(0.86, 0.85, 0.80), span=(-130, 130)):
    """Đồng hồ kim thật: vỏ thép, mặt số, vạch chia, kim, kính. marks = [(góc độ, chữ)]; turn(khung) = góc kim (độ, 0 = thẳng lên, + theo chiều kim đồng hồ). Mặt quay về +z của gốc, trên là +y."""
    root = Q.empty(Q.tagged(f"{name}_root"))
    ring, ink, hand = col("dial_ring", (0.55, 0.56, 0.58), rough=0.2, metal=0.95), col("dial_ink", (0.012, 0.012, 0.014), rough=0.6), col("dial_red", (0.70, 0.03, 0.02), rough=0.4)
    k = Kit()
    k.lathe([(0, -0.012), (r * 1.10, -0.012), (r * 1.14, 0.0), (r * 1.12, 0.012), (r * 1.02, 0.014), (r * 0.99, 0.004)], ring, n=64)
    k.lathe([(0, 0.002), (r * 0.995, 0.002)], col("dial_face", face, rough=0.55), n=64)
    n = 53
    for i in range(n):
        a = math.radians(span[0] + (span[1] - span[0]) * i / (n - 1))
        big = i % 4 == 0
        c, q = math.sin(a), math.cos(a)
        a0, a1 = r * (0.80 if big else 0.86), r * 0.93
        w = 0.0011 if big else 0.0005
        k.add([(c * a0 - q * w, q * a0 + c * w, 0.0028), (c * a1 - q * w, q * a1 + c * w, 0.0028), (c * a1 + q * w, q * a1 - c * w, 0.0028), (c * a0 + q * w, q * a0 - c * w, 0.0028)], [(0, 1, 2, 3)], ink, False)
    if red:
        k.grid([[(math.sin(math.radians(a)) * r * q, math.cos(math.radians(a)) * r * q, 0.0024) for q in (0.80, 0.93)] for a in np.linspace(*red, 20)], hand)
    k.ob(name, root)
    for a, t in marks:
        q = math.radians(a)
        _word(t, r * 0.24, ink, Matrix.Translation((math.sin(q) * r * 0.64, math.cos(q) * r * 0.64, 0.0030)), root)
    _word(unit, r * 0.17, ink, Matrix.Translation((0, -r * 0.42, 0.0030)), root)
    k = Kit()
    k.add([(-0.0022, -r * 0.18, 0.0065), (0.0022, -r * 0.18, 0.0065), (0.0009, r * 0.84, 0.0065), (-0.0009, r * 0.84, 0.0065)], [(0, 1, 2, 3)], hand, False)
    k.lathe([(0, 0.004), (r * 0.07, 0.004), (r * 0.06, 0.0095), (0, 0.0105)], ring, n=24)
    S.move(k.ob(f"{name}_hand", root), lambda g: Matrix.Rotation(-math.radians(turn(g)), 4, "Z"))
    k = Kit()
    k.lathe([(0, 0.0165), (r * 0.6, 0.0155), (r * 1.0, 0.0125)], Q.clear_glass("dial_glass"), n=48)
    k.ob(f"{name}_glass", root).visible_shadow = False
    return root


def scale(S):
    """Cân cơ nằm trên nệm: khi người còn đè thì kim chỉ gần 130 lb, bay lên thì kim rơi về 0 và rung."""
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    s = T.roll(f(0), S0 + 2.0, 6.5, slow=0.30)
    up = path([(f(0) - 8, 0.0), (f("under"), 0.0), (f("seat"), 0.35), (f("zero"), 1.0), (f(1.0) + 4, 1.15)])
    lift = lambda g: 0.036 + 0.062 * up(g)  # noqa: E731
    pair(S, s, lift, [(f(0) - 20, mood("surprise", 0.8), 0)], [(f(0) - 20, mood("fear", 0.9), 0)])
    points(S, s)
    face = Matrix.Translation((SIDE + 0.232, -0.175, TOP + 0.034)) @ Matrix.Rotation(math.radians(66), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "Z")
    S.track("dial", lambda g: row(s(g)) @ face.translation)
    seat_cam(S, s, "low", (SIDE + 0.92, -0.62, TOP + 0.25), (SIDE + 0.12, -0.13, TOP + 0.055))
    if S.ghost:
        return
    was, props_kit.SOFT = props_kit.SOFT, True                                                               # cảnh cận nhất và là bìa: ghế, tay vịn, cân bo tròn thật
    T.park(S, crowd=False)
    T.track(120, 260)
    T.train(S, s, 3)
    sky_fill(S, s, 0.8, (2.2, -0.9, 1.7))
    root = Q.empty(Q.tagged("scale"))
    S.move(root, lambda g: row(s(g)))
    m, rub = col("scale_white", (0.62, 0.61, 0.57), rough=0.35, coat=0.4), Q.grain("scale_mat", (0.035, 0.036, 0.04), (0.075, 0.076, 0.08), scale=220, bump=0.5, dist=0.0006, rough=0.8)
    k = Kit()
    k.box((0.40, 0.30, 0.020), (SIDE, -0.10, TOP + 0.010), m, 0.008).box((0.36, 0.27, 0.006), (SIDE - 0.005, -0.10, TOP + 0.022), rub, 0.002)
    for j in range(11):
        k.box((0.34, 0.006, 0.002), (SIDE - 0.005, -0.215 + 0.023 * j, TOP + 0.0255), rub, 0.0006)
    k.box((0.054, 0.17, 0.052), (SIDE + 0.202, -0.175, TOP + 0.022), m, 0.014)   # cạnh hộp phải nằm sau mặt số
    T.right(k.ob("scale_body", root).data)
    wob = lambda g: 5.0 * math.exp(-max(0.0, g - f("read")) / 9) * math.sin((g - f("read")) * 0.75) * (g > f("read"))  # noqa: E731
    lbs = path([(f(0) - 8, 128), (f("under"), 124), (f("seat"), 92), (f("would"), 40), (f("read"), 3), (f("zero"), 0), (f(1.0) + 4, 0)])
    d = dial(S, "scale_dial", [(-130 + 260 * i / 6, str(i * 40)) for i in range(7)], lambda g: -130 + 260 * lbs(g) / 240 + wob(g), r=0.062, unit="lb")
    d.parent, d.matrix_basis = root, face
    props_kit.SOFT = was


# ================================================================ C03: từ mặt đất
def dive(S):
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    s = T.roll(f("so"), 205, 27, slow=0.40)
    points(S, s)
    seat_cam(S, s, "front", (2.05, -1.65, TOP + 0.72), (0.10, -0.16, TOP + 0.42))
    r = T.R.rng(5)
    near = []
    for _ in range(70):
        x, y = r.uniform(5.5, 16), r.uniform(-232, -188)
        near.append((x, y, 0.0, -math.pi / 2 + r.uniform(-0.45, 0.45), r.uniform(0.95, 1.05)))   # quay mặt về phía ray (−x)
    near = [q for q in near if not (abs(q[0] - 9.0) < 2.2 and q[1] < -219)]
    if S.ghost:
        return
    T.park(S, crowd=False)
    T.people(S, near=near, up=6.5)
    T.track(0, T.END - 20)
    T.train(S, s, 7)
    sky_fill(S, s, 1.6, (2.0, -2.2, 1.6))
    guests = T.fill
    guests(S, s, range(0, 7), lift=lambda _g: 0.06, up=lambda _g: 1.0)


# ================================================================ C07: mặt ray biến mất
def edge(S):
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    a, z = f(0) - 6, f(1.0) + 4
    s = lambda g: T.CREST - 2.5 + 12.0 * min(1.1, max(0.0, (g - a) / (z - a))) ** 1.6      # noqa: E731 — lăn qua đỉnh, nhanh dần đều một mạch
    lift = path([(f(0) - 6, 0.0), (f("drops"), 0.004), (f(1.0) + 4, 0.055)])
    pair(S, s, lift, [(f(0) - 20, mood("worry", 0.9), 0), (f("drops"), mood("panic", 0.8), 8)], [(f(0) - 20, mood("fear", 0.8), 0)])
    T.fill(S, s, range(1, 4), lift=lift)
    points(S, s)
    seat_cam(S, s, "pov", (0.0, 0.10, TOP + 0.92), (0.0, -2.2, TOP + 0.22))
    if S.ghost:
        return
    T.park(S)
    T.track(90, 330)
    T.train(S, s, 4)


# ================================================================ C08: cùng rơi
def fall(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    s = T.roll(f(0), 187, 17, slow=0.20)
    lift = lambda g: 0.090 + 0.008 * math.sin(g * 0.06)  # noqa: E731
    pair(S, s, lift, [(f(0) - 20, mood("awe", 0.9), 0), (f("lunch"), mood("curious", 1.0, jaw=0.2), 10), (f("fall"), mood("joy", 0.9), 12)], [(f(0) - 20, mood("panic", 0.9), 0), (f("all"), mood("laugh", 0.8), 14)],
         up=lambda _g: 1.0, gaze=(0.02, -0.72, SEAT + 0.72))
    T.fill(S, s, range(1, 4), lift=lift, up=lambda _g: 1.0)
    points(S, s)
    S.track("lunch", lambda g: row(s(g)) @ HIGH)
    seat_cam(S, s, "front", (2.05, -1.65, TOP + 0.72), (0.10, -0.16, TOP + 0.42))
    seat_cam(S, s, "bite", (SIDE + 0.95, -1.35, TOP + 0.86), (SIDE - 0.04, -0.26, TOP + 0.66))
    if S.ghost:
        return
    T.park(S)
    T.track(120, 330)
    T.train(S, s, 4)
    T.loose_hair(S, "nina", lambda g: 0.95 + 0.05 * math.sin(g * 0.1))
    lunch(S, s, lambda _g: 1.0, lambda g: 0.5 + (g - f(0)) * 0.012)
    flops(S, s, lambda g: 0.80 + 0.0012 * (g - f(0)))
    sky_fill(S, s, 1.2)


# ================================================================ C16, C17: đồi thấp, âm một G
def _hop(S, s, lift, nina, theo, rows=5, **kw):
    pair(S, s, lift, nina, theo, shod=True, **kw)
    T.fill(S, s, range(1, rows), lift=lift, up=kw.get("up"))
    points(S, s)
    if S.ghost:
        return
    T.park(S)
    T.track(200, 420)
    T.train(S, s, rows)
    T.loose_hair(S, "nina", lambda g: 0.72)
    T.wear(S)
    sky_fill(S, s)


def hop(S):
    f = lambda w, n=1: S.f("C16", w, n)  # noqa: E731
    s = T.roll(f("minus"), T.HOP, 25, slow=0.30)
    lift = path([(f(0) - 6, 0.0), (f("hills"), 0.02), (f("past"), 0.075), (f("minus"), 0.108), (f(1.0) + 4, 0.108)])
    _hop(S, s, lift, [(f(0) - 20, mood("focus", 0.8), 0), (f("past"), mood("surprise", 0.9), 8), (f("minus"), mood("panic", 0.85), 8)], [(f(0) - 20, mood("strain", 0.8), 0), (f("past"), mood("laugh", 0.9), 10)],
         up=lambda g: ease(g, f("goes"), f("zero")))
    seat_cam(S, s, "dash", (0.0, -0.12, TOP + 0.36), (0.0, -0.56, FLOOR + 0.46))
    if S.ghost:
        return
    gs = path([(f(0) - 6, 1.6), (f("hills"), 0.9), (f("past"), 0.2), (f("zero"), -0.25), (f("minus"), -0.72), (f("one"), -1.0), (f(1.0) + 4, -1.0)])
    d = dial(S, "g_dial", [(-130 + 260 * i / 7, f"{i - 2:+d}" if i != 2 else "0") for i in range(8)], lambda g: -130 + 260 * (gs(g) + 2) / 7 + 1.2 * math.sin(g * 1.1), r=0.088, unit="G", red=(-130, -130 + 260 * 2 / 7))
    root = Q.empty(Q.tagged("dash"))
    S.move(root, lambda g: row(s(g)))
    li = P.soft((0, -0.18, TOP + 0.30), (0, -0.55, FLOOR + 0.44), 1.6, (1.0, 0.90, 0.76), 0.25)      # đèn soi mặt đồng hồ, gắn trên xe
    keep = li.matrix_basis.copy()
    S.move(li, lambda g: row(s(g)) @ keep)
    d.parent, d.matrix_basis = root, Matrix.Translation((0, -0.545, FLOOR + 0.43)) @ Matrix.Rotation(math.radians(-62), 4, "X") @ Matrix.Rotation(math.pi, 4, "Z")


def hold(S):
    f = lambda w, n=1: S.f("C17", w, n)  # noqa: E731
    s = T.roll(f("fall"), T.HOP + 2.5, 24, slow=0.17)
    lift = path([(f(0) - 6, 0.088), (f("dives"), 0.106), (f("only"), 0.110), (f(1.0) + 4, 0.107)])
    _hop(S, s, lift, [(f(0) - 20, mood("effort", 0.8), 0), (f("only"), mood("pain", 0.8), 10), (f("holds"), mood("relief", 0.7), 14)], [(f(0) - 20, mood("panic", 0.9), 0), (f("bar"), mood("strain", 0.9), 10)])
    seat_cam(S, s, "side", (SIDE + 1.02, -0.52, TOP + 0.22), (SIDE + 0.02, -0.12, TOP + 0.075))


# ================================================================ C19: đáy dốc
def bottom(S):
    f = lambda w, n=1: S.f("C19", w, n)  # noqa: E731
    s = T.roll(f("track"), T.LOW - 2, 33, slow=0.17)
    g_ = path([(f(0) - 8, 0.15), (f("bottom"), 0.55), (f("track"), 1.0), (f(1.0) + 4, 1.0)])
    sag = {"+pel": lambda g: (1.0, (0, 0.012 * g_(g), -0.014 * g_(g))), "+sp": lambda g: (1.0, (9 * g_(g), 0, 0)), "+ch": lambda g: (1.0, (11 * g_(g), 0, 0)), "+headr": lambda g: (1.0, (15 * g_(g), 0, 2.0 * math.sin(g * 0.5) * g_(g)))}
    heavy = {**mood("tired", 0.6), "sad": 1.0, "jaw": 0.30, "shut": 0.42, "chin": 0.30, "press": 0.0, "stretch": 0.20, "squint": 0.45}
    pair(S, s, VOID, [(f(0) - 20, mood("strain", 0.7), 0), (f("bottom") - 4, heavy, 14)], [(f(0) - 20, mood("panic", 0.7), 0), (f("bottom"), {**heavy, "knit": 0.8, "grin": 0.5}, 14)], more=sag, gaze=(0.0, -3.0, 0.75), shod=True)
    T.fill(S, s, range(1, 4))
    points(S, s)
    if S.ghost:
        return
    T.park(S)
    T.track(140, 420)
    T.train(S, s, 4)
    T.loose_hair(S, "nina", lambda g: 0.10 * g_(g), up=(0, 0.5, -1.0))
    T.wear(S)
    sky_fill(S, s)


STAGES = {"crest": crest, "again": again, "scale": scale, "dive": dive, "edge": edge, "fall": fall, "hop": hop, "hold": hold, "bottom": bottom}
_ = moves
