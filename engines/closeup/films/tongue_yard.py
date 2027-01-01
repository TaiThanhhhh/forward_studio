"""Phim `tongue`, ngoài sân tuyết: C01 liếm thử, C02 dính, C05 găng tay trên gỗ và thép, C11 đừng giật, C12 dội nước ấm, C13 khum tay hà hơi, C14 băng tan, C15 đứa trẻ tiếp theo."""
import math

import belly_water as W
import body_kit as BK
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
import tongue_kit as T
from mathutils import Matrix, Vector
from moves import mood
from props import col, grain, Kit

ease, path, st = T.ease, T.path, T.st
PHI = 38.0                                                                         # lưỡi chạm ống ở góc này (từ phía bé lên đỉnh ống)
OPEN = 0.86                                                                        # độ mở hàm khi thè lưỡi


def _fit(pose):
    """Đặt tay vịn đúng tầm lưỡi của bé: chỗ chạm cách môi 2,2 cm và thấp hơn 1 cm."""
    m, _r = T.mouth_of(pose, T.cold())
    a = math.radians(PHI)
    return Vector((0.0, m.y - 0.022 - T.RR * math.cos(a), m.z - 0.010 - T.RR * math.sin(a)))


POSE = T.leaning(look=(0, -2.0, 0.42))


def spot(C, phi=PHI, out=0.0):
    a = math.radians(phi)
    return C + Vector((0, math.cos(a), math.sin(a))) * (T.RR + out)


def lily(S, keys, *, pull=None, tip=None, hands="RL", look=None, droop=None):
    """Bé Lily chồm trên lan can, lưỡi thè. pull(khung) 0..1 = ngả đầu ra sau; tip(khung) = đầu lưỡi (mặc định dính ở ống)."""
    C = _fit(POSE)
    m = moves.Move(POSE, {}, lambda _g: Matrix.Scale(T.SIZE, 4)).plus(T.cold())
    if pull:
        m = m.plus({"+pel": lambda g: (1.0, (0, 0.034 * pull(g), 0.004 * pull(g))), "+ch": lambda g: (1.0, (-3.0 * pull(g), 0, 0)), "+headr": lambda g: (1.0, (-3.5 * pull(g), 0, 0))})
    if look:
        m = m.but("eyes", eyes=look)
    for q in hands:
        m = T.on_rail(m, q, -0.165 if q == "R" else 0.165, C, turn=0.12)
    S.person("lily", look=T.LILY, keys=keys, **m)
    T.cold_skin(S, "lily")
    T.snug(S, "lily")
    S.track("lick", lambda _g: spot(C))
    S.track("mouth", lambda g: T.head_at(S, "lily", g, (0, -0.186, 1.440)))
    S.track("face", lambda g: T.head_at(S, "lily", g, (0, -0.150, 1.490)))
    if not S.ghost:
        T.tongue(S, "lily", tip or (lambda _g: spot(C, PHI, -0.0045)), C, droop=droop or (lambda _g: 0.0015))
    return m, C


def fill_light(kind="golden"):
    """Đèn mặt mềm phía máy quay, một đèn nhỏ có đốm sáng trong mắt và trên lưỡi ướt."""
    c = {"golden": (1.0, 0.86, 0.72), "dusk": (1.0, 0.80, 0.60)}.get(kind, (0.90, 0.95, 1.0))
    P.soft((0.9, -1.5, 1.7), (0, -0.2, 0.92), 26 if kind != "dusk" else 17, c, 1.1)
    k = P.soft((-0.75, -0.95, 1.35), (0, -0.22, 0.90), 5, (0.80, 0.90, 1.0), 0.30)
    k.visible_glossy = True


# ================================================================ C01: đầu lưỡi cách thép một phân
def dare(S):
    f = lambda w, n=1: S.f("C01", w, n)  # noqa: E731
    a = f(0)
    C = _fit(POSE)
    near = path([(a, 0.030), (f("not"), 0.013), (f("even"), 0.016), (f("second"), 0.008), (f(1.0) + 2, 0.004)])
    tip = lambda g: spot(C, PHI + 6 * math.sin(g * 0.13), near(g)) + Vector((0.0012 * math.sin(g * 0.21), 0, 0))  # noqa: E731
    lily(S, [(a - 30, mood("curious", 0.8, jaw=OPEN, wide=0.35), 0), (f("not"), mood("smirk", 0.5, jaw=OPEN, wide=0.3, brow=0.3), 10), (f("second"), mood("curious", 1.0, jaw=OPEN + 0.04, wide=0.6), 10)], tip=tip)
    if S.ghost:
        return
    T.yard(S, "golden", C, fuzz=1.5)
    T.breath(S, lambda g: S.tracks["mouth"](g) + Vector((0, -0.012, 0.008)), (0.05, -0.17, 0.05), (a - 12, a + 32, a + 74), strength=0.42, size=(0.018, 0.075))
    fill_light()


# ================================================================ C02: dính rồi, giật ra không được
def stuck(S):
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    a = f(0)
    tug = path([(a - 5, 0.0), (f("late"), 0.05), (f("shes"), 0.10), (f("stuck"), 1.0), (f("stuck") + 6, 0.80), (f("the"), 0.95), (f("railing"), 0.45), (f(1.0) + 3, 0.55)])
    _m, C = lily(S, [(a - 20, mood("surprise", 0.7, jaw=OPEN), 0), (f("shes"), mood("fear", 0.7, jaw=OPEN), 6), (f("stuck") - 2, mood("panic", 1.0, jaw=OPEN + 0.05, stretch=0.35), 5), (f("railing"), mood("fear", 1.0, jaw=OPEN, stretch=0.3), 10)],
                 pull=tug, droop=lambda g: 0.0015 * (1 - min(1, tug(g))))
    if S.ghost:
        return
    T.yard(S, "golden", C, fuzz=1.3)
    T.skirt(S, C, 0.0, PHI, half=0.0145)
    T.breath(S, lambda g: S.tracks["mouth"](g) + Vector((0, -0.010, 0.010)), (-0.05, -0.16, 0.06), (a - 14, a + 14, f("stuck") - 1, f("the") + 4), strength=0.36, size=(0.020, 0.085), dur=24)
    fill_light()


# ================================================================ C05: găng tay: gỗ thì trượt, thép thì dính
def _fence(top, x1):
    """Hàng rào ván gỗ mộc bạc màu, đầu ván không đều, đinh gỉ, tuyết đọng."""
    wood = grain("fence_wood", (0.115, 0.080, 0.055), (0.35, 0.265, 0.190), scale=7, axis=(7, 7, 0.45), bump=0.75, dist=0.004, rough=0.86)
    cap = grain("fence_cap", (0.125, 0.088, 0.060), (0.37, 0.285, 0.205), scale=7, axis=(0.45, 7, 7), bump=0.75, dist=0.004, rough=0.86)
    rust, white = col("nail", (0.10, 0.045, 0.025), rough=0.7, metal=0.6), grain("fence_snow", (0.62, 0.68, 0.76), (0.90, 0.93, 0.97), scale=60, bump=0.35, dist=0.002, rough=0.82)
    k, rnd, x = Kit(), R.rng(4), x1 - 0.055
    while x > x1 - 2.6:
        w = rnd.uniform(0.092, 0.108)
        k.box((w, 0.021, top - 0.05), (x, 0.0, (top - 0.05) / 2 + rnd.uniform(-0.004, 0.0)), wood, 0.003, (rnd.uniform(-0.006, 0.006), rnd.uniform(-0.008, 0.008), 0))
        for z in (top - 0.12, 0.30):
            for s in (-0.022, 0.022):
                k.ball((x + s, -0.0112, z + rnd.uniform(-0.005, 0.005)), 0.0032, rust, 8, (1, 0.4, 1))
        x -= w + 0.007
    k.box((2.62, 0.105, 0.036), (x1 - 1.31, 0.0, top - 0.018), cap, 0.006)
    for z in (top - 0.12, 0.30):
        k.box((2.58, 0.040, 0.070), (x1 - 1.30, 0.032, z), cap, 0.004)
    for x in (x1 - 0.05, x1 - 1.3, x1 - 2.5):
        k.box((0.085, 0.085, top + 0.02), (x, 0.085, (top + 0.02) / 2 - 0.02), wood, 0.005)
    k.ob("fence")
    s = Kit()
    for i in range(260):                                                           # tuyết còn đọng ở mép sau của tấm nắp
        u = i / 259
        h = float(np.clip(P.fbm(np.array([u * 14]), np.array([2.0]), 5, 4)[0] - 0.33, 0, 1)) * 0.05
        if h > 0.003:
            s.ball((x1 - 2.6 * u, 0.036, top + h * 0.3), 0.016, white, 10, (1.0, 0.95, 0.35 + h / 0.016 * 0.5))
    s.ob("fence_snowcap")


def glove(S):
    f = lambda w, n=1: S.f("C05", w, n)  # noqa: E731
    a, wood_, end = f(0), f("fence"), f(1.0)
    top, join = 0.985, 0.10
    C = Vector((0, 0.0, top - T.RR - 0.004))
    go = path([(a - 6, -0.26), (f("doesnt"), -0.16), (wood_, 0.02), (f("grab"), 0.245), (f("grab") + 4, 0.255), (end + 2, 0.268)])
    peel = lambda g: ease(g, f("you") - 1, end + 6)  # noqa: E731                  thép giữ găng lại: cổ tay nhấc mà ngón còn dính
    on = lambda g: st((go(g) - join + 0.03) / 0.06)  # noqa: E731
    m = moves.stand("relaxed", seed=8, at=(-0.12, 0.42, 0), yaw=0, size=0.94, arms=False, look=(0.15, -0.8, 0.75))
    flat, tube = top + (0.017 - 0.030) * 0.94, C.z + T.RR + (0.017 - 0.030) * 0.94
    m = m.but("L", **moves.hand_on(lambda g: Vector((go(g), 0.034 * (1 - on(g)), flat * (1 - on(g)) + tube * on(g) + 0.020 * peel(g))), "L", root=m["root"], body=m.pose,
                                   had=lambda g: (0.25, -0.95, -0.08 - 0.42 * peel(g)), hap=lambda g: (0, 0.08 + 0.35 * peel(g), -1), curl=lambda g: 0.16 + 0.50 * on(g) - 0.10 * peel(g), out=0.5))
    S.person("jo", look=T.MUM, keys=[(a, mood("doubt", 0.5), 0)], **m)
    T.cold_skin(S, "jo")
    S.track("hand", lambda g: Vector((go(g), 0.0, top)))
    if S.ghost:
        return
    T.places.snowy_park(S, "day", stall=False, people=False, falling=False)
    _fence(top, join)
    T.railing(S, C, x0=join + 0.012, x1=join + 2.2, frost=0.75, fuzz=1.0, name="steel_rail")
    fuzz_ = col("wool_fuzz", (0.30, 0.13, 0.08), rough=0.95)
    lint = Kit()                                                                   # sợi len bị thép giữ lại, căng ra giữa găng và ống
    rnd = np.random.RandomState(3)
    pts = [(rnd.uniform(-0.035, 0.035), rnd.uniform(-0.055, 0.010)) for _ in range(26)]
    del lint

    def strands(g):
        out = []
        h = 0.0005 + 0.016 * peel(g)
        for i, (x, y) in enumerate(pts):
            z0 = C.z + math.sqrt(max(1e-6, T.RR ** 2 - min(T.RR * 0.98, abs(y + 0.02)) ** 2))
            p = Vector((0.262 + x, y + 0.02, z0))
            q = p + Vector((0.003 * math.sin(i), 0.002, h))
            for e in (p, q):
                out += [e + Vector((0.00022, 0, 0)), e + Vector((-0.00011, 0.0002, 0)), e + Vector((-0.00011, -0.0002, 0))]
        return np.array([tuple(v) for v in out])
    fs = np.concatenate([np.array([(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)]) + 6 * i for i in range(len(pts))])
    W.morph(S, "glove_lint", strands, fs, fuzz_)
    P.soft((0.9, -1.4, 1.9), (0.1, 0, 0.95), 20, (0.92, 0.96, 1.0), 1.2)


# ================================================================ người mẹ quỳ bên cạnh
MUM_AT, MUM_YAW = (-0.56, 0.20, 0.0), 78


def _mum(S, keys, rest, *, other=None, look=None, lean=0.0):
    """Mẹ quỳ một gối bên trái khung hình, tay trái đặt lên vai Lily; rest(khung) 0..1 = tay đã đặt."""
    base = {**moves.KNEEL, "look": look or (0.0, -0.8, 0.95)}
    root = moves.place(MUM_AT, MUM_YAW, 0.94)
    m = moves.Move(base, {}, lambda _g: root).plus(moves.idle("curious", 4, arms=False, shift=False, look=False, k=0.6))
    if lean:
        m = m.plus({"+sp": lambda _g: (1.0, (lean * 0.5, 0, 0)), "+ch": lambda _g: (1.0, (lean * 0.5, 0, 0))})
    sh = lambda g: S.bone("lily", "chest", g) @ Vector((-0.150, 0.010, 1.388))  # noqa: E731   sau vai, ngón tay quặp ra trước
    away, inv = Vector((-0.20, 0.10, 0.10)), root.to_3x3().normalized().inverted()
    m = m.but("L", **moves.hand_on(lambda g: sh(g) + away * (1 - rest(g)), "L", root=m["root"], body=m.pose, had=tuple(inv @ Vector((0.42, -0.86, -0.30))), hap=tuple(inv @ Vector((0.34, -0.12, -0.93))), curl=0.42, out=0.8))
    if other:
        m = other(m)
    S.person("mum", look=T.MUM, keys=keys, **m)
    T.cold_skin(S, "mum")
    return m


def pull(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    a, p = f(0), f("pull")
    tug = path([(a - 5, 0.15), (f("you"), 0.20), (p, 1.05), (p + 5, 0.90), (f("can"), 0.35), (f("tear"), 0.10), (f(1.0) + 3, 0.05)])
    _m, C = lily(S, [(a - 20, mood("fear", 0.8, jaw=OPEN), 0), (p - 4, mood("pain", 0.8, jaw=OPEN), 5), (f("tear"), mood("worry", 1.0, jaw=OPEN, press=0.0, tilt=1.0), 12)], pull=tug)

    def stop(m):                                                                   # tay phải giơ ra: khoan đã
        up = lambda g: ease(g, p - 4, p + 8)  # noqa: E731
        return m.but("R", **moves.hand_on(lambda g: Vector((-0.36, -0.06, 0.60 + 0.30 * up(g))), "R", root=m["root"], body=m.pose, had=lambda g: (0.05, -0.35 - 0.2 * (1 - up(g)), 0.90 * up(g) + 0.1), hap=(0.55, -0.80, -0.15), curl=0.14, out=0.5))
    _mum(S, [(a - 10, mood("worry", 0.7), 0), (p - 2, mood("fear", 0.65, jaw=0.35), 5), (f("tear"), mood("worry", 1.0), 12)], lambda g: ease(g, p - 8, p + 5), other=stop)
    if S.ghost:
        return
    T.yard(S, "dusk", C, people=False)
    T.skirt(S, C, 0.0, PHI, half=0.0145)
    T.breath(S, lambda g: S.tracks["mouth"](g) + Vector((0, -0.010, 0.010)), (0.05, -0.16, 0.06), (a - 10, a + 26, p + 12, f("the") + 3), strength=0.30, size=(0.020, 0.080), dur=26)
    fill_light("dusk")


# ================================================================ C12: dội nước ấm
def _mug(S):
    """Nắp bình giữ nhiệt dùng làm cốc: inox trong, men xanh ngoài. Gốc = tâm miệng cốc, miệng hướng +z."""
    out, inn = col("mug_enamel", (0.045, 0.20, 0.19), rough=0.28, coat=0.6), col("mug_steel", (0.62, 0.63, 0.64), rough=0.22, metal=1.0)
    k = Kit().lathe([(0, -0.062, out), (0.026, -0.062, out), (0.030, -0.058, out), (0.036, -0.002, out), (0.037, 0.0, inn), (0.0355, 0.0006, inn), (0.0345, -0.002, inn), (0.0285, -0.056, inn), (0, -0.057, inn)], out, n=48)
    k.tube([(0.034, 0, -0.012), (0.055, 0, -0.012), (0.060, 0, -0.030), (0.050, 0, -0.046), (0.031, 0, -0.048)], 0.0042, out, n=10, res=6)
    return k.ob("mug")


def _stream(S, lip, hit, C, f0, f1):
    """Dòng nước ấm rót từ miệng cốc: cong theo g, thon lại khi rơi nhanh hơn, gặp ống thì loang thành màng, đọng dưới bụng ống rồi nhỏ giọt."""
    n, k = 60, 18
    a = np.linspace(0, math.tau, k, endpoint=False)
    mat = W.surface(S, "warm_water", (0.95, 0.99, 1.0), ripple=0.10, scale=60, rate=2.6)

    def co(g):
        p, q = np.array(lip(g)), np.array(hit(g))
        head, tail = min(1.0, max(0.0, (g - f0) / 5.0)), min(1.0, max(0.0, (g - f1) / 5.0))
        u = tail + (head - tail) * np.linspace(0, 1, n)
        line = p[None] + (q - p)[None] * np.stack([u, u, u ** 1.75], 1)
        r = 0.0032 * (1 - 0.48 * u ** 0.6) * (1 + 0.10 * np.sin(u * 21 - g * 1.9) * u) * (1.0 if head > tail else 1e-3)
        r = r * np.clip((head - u) / 0.03 + 0.15, 0, 1) * np.where(u > 0.93, 1 + (u - 0.93) * 14, 1)
        return np.stack([line[:, None, 0] + r[:, None] * np.cos(a), line[:, None, 1] + r[:, None] * np.sin(a), np.repeat(line[:, 2:3], k, 1)], -1).reshape(-1, 3)
    W.calm_water(W.morph(S, "pour_stream", co, W.grid_faces(n, k, True), mat))
    nu, nv = 60, 34

    def film(g):                                                                   # màng nước ôm quanh ống
        t = min(1.0, max(0.0, (g - f0 - 5) / 14.0))
        x, v = np.linspace(-1, 1, nu)[:, None], np.linspace(0, 1, nv)[None]
        half = 0.006 + 0.021 * t
        ph = math.radians(100) - (math.radians(100) + math.pi / 2) * v * (0.15 + 0.85 * t)
        edge = np.sqrt(np.clip(1 - np.abs(x) ** 2.4, 0, 1)) * np.sin(np.pi * np.clip(v * 0.94 + 0.06, 0, 1)) ** 0.35
        wave = 1 + 0.35 * np.sin(v * 17 - g * 0.9 + 5 * x) + 0.2 * np.sin(x * 19 + g * 0.5)
        bead = 0.0035 * np.exp(-((v - 1) / 0.10) ** 2) * np.exp(-(x / 0.35) ** 2) * (0.6 + 0.4 * math.sin(g * 0.7))
        rad = T.RR - 0.0003 + (0.0009 * wave * edge + bead) * t
        X = hit(g).x + half * x * (1 - 0.35 * v)
        return np.stack([np.broadcast_to(X, rad.shape), C.y + rad * np.cos(ph), C.z + rad * np.sin(ph)], -1).reshape(-1, 3)
    W.calm_water(W.morph(S, "pour_film", film, W.grid_faces(nu, nv), W.surface(S, "warm_film", (0.95, 0.99, 1.0), ripple=0.16, scale=80, rate=2.0)))
    starts = [f0 + 12 + 5.5 * i for i in range(int(max(0, f1 + 12 - f0 - 12) / 5.5))]

    def drops(g):
        pos, size, vel = [], [], []
        for i, s in enumerate(starts):
            t = (g - s) / 30
            z = C.z - T.RR - 0.004 - 4.905 * max(0.0, t) ** 2
            pos.append((hit(g).x + 0.006 * math.sin(i * 2.4), C.y + 0.003 * math.cos(i), z))
            size.append(0.0021 * (0.8 + 0.25 * math.sin(i * 1.7)) if t > 0 and z > 0.05 else 1e-6)
            vel.append((0, 0, -min(0.8, 3 * max(0.0, t))))
        return np.array(pos), np.array(size), np.array(vel)
    if starts:
        W.beads(S, "pour_drops", drops, W.drop_mat("warm_drops"), sub=3)


def pour(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    a, go = f(0), f("pour") + 3
    _m, C = lily(S, [(a - 20, mood("worry", 0.9, jaw=OPEN, press=0.0), 0), (f("someone"), mood("fear", 0.45, jaw=OPEN), 14), (f("water"), mood("relief", 0.7, jaw=OPEN, smile=0.1, shut=0.35), 16)], pull=lambda _g: 0.06)
    hit = lambda _g: spot(C, 74, 0.0)  # noqa: E731
    tilt = path([(a - 5, 0.0), (f("have"), 0.0), (go, 63.0), (f("not"), 72.0), (f(1.0) + 3, 80.0)])
    near = lambda g: ease(g, f("still"), f("someone") + 6)  # noqa: E731
    lip0 = hit(0) + Vector((-0.062, -0.046, 0.062))                                # cốc ở bên má, phía trước mặt: không chạm mũ, không che mắt

    def cup_m(g):                                                                  # cốc xoay quanh vành rót, luôn chĩa vành về phía chỗ dính
        lip = lip0 + Vector((-0.17, -0.10, 0.02)) * (1 - near(g)) + Vector((0, 0, 0.0015 * math.sin(g * 0.17)))
        return Matrix.Translation(lip) @ Matrix.Rotation(math.radians(tilt(g)), 4, "Y") @ Matrix.Translation((-0.0365, 0, 0))

    def hold(m):
        grip = lambda g: cup_m(g) @ Vector((-0.012, 0.0, -0.034))  # noqa: E731     lòng bàn tay ôm thân cốc từ phía sau
        inv = m["root"](0).to_3x3().normalized().inverted()

        def axis(v):
            return lambda g: tuple(inv @ (cup_m(g).to_3x3() @ Vector(v)))
        return m.but("R", **moves.hand_on(grip, "R", root=m["root"], body=m.pose, had=axis((0.25, 0.97, 0.05)), hap=axis((1.0, -0.25, 0.0)), curl=0.62, out=0.7))
    _mum(S, [(a - 10, mood("worry", 0.7), 0), (f("have"), mood("focus", 0.7), 14)], lambda _g: 1.0, other=hold, lean=6)
    S.track("cup", lambda g: cup_m(g) @ Vector((0, 0, -0.03)))
    if S.ghost:
        return
    T.yard(S, "dusk", C, people=False, fuzz=1.2)
    melt = lambda g: ease(g, go + 8, f(1.0) + 6)  # noqa: E731
    T.skirt(S, C, 0.0, PHI, half=0.0145, clear=melt, amount=lambda g: 1 - 0.45 * melt(g))
    mug = _mug(S)
    S.move(mug, cup_m)
    level = col("mug_water", (0.52, 0.60, 0.62), rough=0.04, coat=1.0)
    w = Kit().lathe([(0, 0), (0.0315, 0)], level, n=40).ob("mug_level")             # mặt nước trong cốc: luôn nằm ngang, tụt dần
    full = lambda g: 1 - 0.55 * ease(g, go, f(1.0) + 10)  # noqa: E731
    S.move(w, lambda g: cup_m(g) @ Matrix.Translation((0, 0, -0.016 - 0.020 * (1 - full(g)))) @ Matrix.Rotation(-math.radians(min(38, tilt(g) * 0.5)), 4, "Y"))
    _stream(S, lambda g: cup_m(g) @ Vector((0.0362, 0, 0.0004)), hit, C, go, f(1.0) + 40)
    s = Q.steam(S, (0, 0, 0), 0.16, 0.035, strength=0.38, name="mug_steam")
    S.move(s, lambda g: Matrix.Translation(cup_m(g) @ Vector((0, 0, 0))))
    s2 = Q.steam(S, (0, 0, 0), 0.12, 0.030, strength=0.32, name="rail_steam")
    S.move(s2, lambda g: Matrix.Translation(hit(g) + Vector((0, -0.004, 0.0))) @ Matrix.Scale(max(1e-3, ease(g, go + 6, go + 22)), 4), scale=True)
    fill_light("dusk")


# ================================================================ C13: khum tay, hà hơi
def cupped(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    a, c = f(0), f("cup")
    _m, C = None, _fit(POSE)
    m = moves.Move(POSE, {}, lambda _g: Matrix.Scale(T.SIZE, 4)).plus(T.cold(k=0.35))
    close = lambda g: ease(g, c - 5, f("hands") + 6)  # noqa: E731
    for q, x in (("R", -1), ("L", 1)):                                             # từ trên tay vịn vào khum quanh miệng, cạnh bàn tay tựa lên ống
        rest_, cup_ = Vector((x * 0.165, C.y, C.z + T.RR + (0.017 - 0.030) * T.SIZE)), Vector((x * 0.036, C.y + 0.004, C.z + T.RR + 0.030))
        mid = Vector((x * 0.13, C.y - 0.01, C.z + 0.085))

        def way(g, r=rest_, e=cup_, m_=mid):
            u = close(g)
            return r * (1 - u) ** 2 + m_ * 2 * u * (1 - u) + e * u * u
        turn = lambda g, i, x=x: moves.wrist_turn(Vector((-x * 0.12, -1, -0.10)), Vector((0, 0.08, -1)), Vector((-x * 0.50, -0.84, 0.18)).normalized(), Vector((-x * 0.86, 0.50, -0.05)).normalized(), close(g))[i]  # noqa: E731
        m = m.but(q, **moves.hand_on(way, q, root=m["root"], body=m.pose, had=lambda g, t=turn: t(g, 0), hap=lambda g, t=turn: t(g, 1), curl=lambda g: 0.80 - 0.42 * close(g), down=(0, 0.2, -1), out=0.8))
    S.person("lily", look=T.LILY, keys=[(a - 20, mood("worry", 0.9, jaw=OPEN, press=0.0), 0), (c, mood("focus", 0.5, jaw=OPEN, press=0.0), 12), (f("breathe"), mood("relief", 0.8, jaw=OPEN, smile=0.0, shut=0.5), 14)], **m)
    T.cold_skin(S, "lily")
    T.snug(S, "lily")
    S.track("lick", lambda _g: spot(C))
    S.track("mouth", lambda g: T.head_at(S, "lily", g, (0, -0.186, 1.440)))
    if S.ghost:
        return
    T.tongue(S, "lily", lambda _g: spot(C, PHI, -0.0045), C, droop=lambda _g: 0.0015)
    T.yard(S, "dusk", C, people=False)
    T.skirt(S, C, 0.0, PHI, half=0.0145)
    b = f("breathe")
    T.breath(S, lambda g: S.tracks["mouth"](g) + Vector((0, -0.016, 0.012)), (0.0, -0.035, 0.075), (f("around"), b - 8, b + 6, b + 18), strength=0.40, size=(0.022, 0.058), dur=36, n=4)
    T.breath(S, lambda g: S.tracks["mouth"](g) + Vector((0, -0.010, 0.010)), (0.05, -0.16, 0.06), (a - 8, a + 18), strength=0.30, size=(0.020, 0.080), dur=26, name="loose")
    fill_light("dusk")


# ================================================================ C14: băng tan, lưỡi rời thép, một giọt rơi
def melt(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    a, lets, go = f(0), f("lets"), f("go")
    C = _fit(POSE)
    clear = lambda g: ease(g, f("ice") - 2, f("melts") + 14)  # noqa: E731
    off = path([(a - 5, -0.0045), (f("it"), -0.0045), (lets, -0.0022), (lets + 5, 0.0030), (go, 0.0090), (f(1.0) + 3, 0.0150)])
    back = path([(a - 5, 0.05), (lets, 0.05), (go, 0.30), (f(1.0) + 3, 0.85)])

    def tip(g):                                                                    # rời thép thì rút thẳng về miệng, đầu lưỡi hơi chúc xuống: không cong ngược lộ mặt dưới
        p = spot(C, PHI, min(off(g), 0.0))
        d = T.head_at(S, "lily", g, (0, -0.196, 1.4315)) - p
        return p + d.normalized() * max(0.0, off(g)) - Vector((0, 0, 0.10 * max(0.0, off(g))))
    lily(S, [(a - 20, mood("worry", 0.7, jaw=OPEN, press=0.0), 0), (lets, mood("surprise", 0.5, jaw=OPEN), 8), (go + 4, mood("joy", 0.7, jaw=0.75), 10)], pull=back, tip=tip)
    S.track("drop", lambda _g: C + Vector((0, 0, -T.RR)))
    if S.ghost:
        return
    T.yard(S, "dusk", C, people=False, clear=(0.0, 0.030), fuzz=1.2)
    T.skirt(S, C, 0.0, PHI, half=0.0145, clear=clear, amount=lambda g: 1 - 0.55 * clear(g) - 0.30 * ease(g, lets, go))
    T.thaw(S, C, 0.030, lambda g: 0.35 + 0.65 * clear(g))
    wat = W.surface(S, "melt_water", (0.96, 0.99, 1.0), ripple=0.06, scale=90, rate=1.0)
    n, k = 40, 20
    an = np.linspace(0, math.tau, k, endpoint=False)

    def bridge(g):                                                                 # cầu nước giữa lưỡi và ống: thắt eo rồi đứt
        p, q = np.array(spot(C, PHI, -0.0003)), np.array(tip(g) if off(g) > 0 else spot(C, PHI, 0.0006))
        snap = ease(g, lets + 6, lets + 9)
        u = np.linspace(0, 1, n)
        neck = 0.0058 * (1 - 0.90 * np.sin(np.pi * u) ** 0.8 * min(1.0, max(0.0, off(g)) / 0.0085)) * (1 - snap)
        d = (q - p) / max(1e-6, np.linalg.norm(q - p))
        e = np.cross(d, (1.0, 0, 0))
        line = p[None] + (q - p)[None] * u[:, None]
        r = np.maximum(neck, 1e-5) * clear(g)
        return (line[:, None] + (r[:, None] * np.cos(an))[..., None] * np.array((1.35, 0, 0)) + (r[:, None] * np.sin(an))[..., None] * e).reshape(-1, 3)
    W.calm_water(W.morph(S, "water_bridge", bridge, W.grid_faces(n, k, True), wat))
    fall = go - 6                                                                  # giọt lớn dần dưới bụng ống rồi rơi
    dm = W.drop_mat("melt_drop")

    def one(g):
        grow = ease(g, f("melts"), fall)
        t = max(0.0, (g - fall) / 30)
        r = 0.0004 + 0.0026 * grow
        z = C.z - T.RR - r * 0.55 - 4.905 * t * t
        rest_ = [(x, C.y + T.RR * math.cos(p) * 1.0, C.z + T.RR * math.sin(p)) for x, p in zip(xs, ps, strict=True)]
        size = [s * ease(g, f("melts") + 6 * h, f("melts") + 26 + 6 * h) for s, h in zip(ss, hs, strict=True)]
        return np.array([(0.001, C.y + 0.002, z), *rest_]), np.array([r, *size]), np.array([(0, 0, -(0.25 * grow if t == 0 else 0.45)), *([(0, 0, 0)] * len(xs))])
    rnd = np.random.RandomState(9)
    xs, ps = rnd.normal(0, 0.017, 34), rnd.uniform(-1.9, 1.3, 34)
    ss, hs = rnd.uniform(0.0004, 0.0012, 34), rnd.uniform(0, 1, 34)
    W.beads(S, "melt_drops", one, dm, sub=3)
    T.breath(S, lambda g: S.tracks["mouth"](g) + Vector((0, -0.010, 0.010)), (0.03, -0.10, 0.05), (go - 2,), strength=0.34, size=(0.016, 0.060), dur=26)
    fill_light("dusk")


# ================================================================ C15: đúng góc khung đầu, đứa trẻ tiếp theo
def again(S):
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    a, tug = f(0), f("lost")
    C = _fit(POSE)
    come = path([(a - 12, 0.62), (f("never"), 0.30), (tug, 0.265), (tug + 6, 0.33), (f(1.0) + 3, 0.40)])
    bend = path([(a - 12, 0.35), (f("never"), 0.95), (tug, 1.0), (tug + 5, 0.35), (f(1.0) + 3, 0.10)])
    root = lambda g: moves.place((-0.10, come(g), 0), -6, T.SIZE)  # noqa: E731
    base = T.leaning(0.25, look=(0, -1.6, 0.75))
    lean = {"+pelr": lambda g: (1.0, (9 * bend(g), 0, 0)), "+sp": lambda g: (1.0, (7 * bend(g), 0, 0)), "+ch": lambda g: (1.0, (6 * bend(g), 0, 0)), "+headr": lambda g: (1.0, (-14 * (1 - bend(g)) * ease(g, tug, tug + 5), 0, 0))}
    m = moves.Move(base, {}, root).plus(T.cold(9), lean)
    step = lambda g: math.sin((come(g) - 0.62) / 0.16 * math.pi)  # noqa: E731      bước ngắn: chân nào cũng ở ngoài khung, chỉ thân nhún theo
    m = m.plus({"+pel": lambda g: (1.0, (0.012 * step(g), 0, 0.008 * abs(step(g))))})
    S.person("sam", look=T.SAM, keys=[(a - 20, mood("curious", 0.9), 0), (f("never"), mood("awe", 0.9), 12), (tug, mood("surprise", 0.9), 4), (f("dare"), mood("sad", 0.5, press=0.3), 10)], **m)
    T.cold_skin(S, "sam")
    mr = moves.place((-0.16, 1.02, 0), 0, 0.94)
    mm = moves.Move({**moves.STAND, "look": (0.05, -0.75, 0.85)}, {}, lambda _g: mr).plus(moves.idle("curious", 6, arms=False, shift=False, look=False, k=0.7), {"+sp": lambda g: (1.0, (9 * ease(g, a, tug), 0, 0)), "+ch": lambda g: (1.0, (8 * ease(g, a, tug), 0, 0))})
    hood = lambda g: S.bone("sam", "chest", g) @ Vector((0.0, 0.085, 1.385))  # noqa: E731
    seize = lambda g: ease(g, f("has"), tug - 1)  # noqa: E731
    mm = mm.but("R", **moves.hand_on(lambda g: hood(g) + Vector((-0.13, 0.02, 0.10)) * (1 - seize(g)), "R", root=mm["root"], body=mm.pose, had=(0.10, -0.95, -0.30), hap=(0.05, 0.28, -0.95), curl=lambda g: 0.35 + 0.60 * seize(g), out=0.4))
    S.person("mum", look=T.MUM, keys=[(a, mood("focus", 0.5), 0), (tug, mood("smirk", 0.6), 12)], **mm)
    T.cold_skin(S, "mum")
    S.track("lick", lambda _g: spot(C))
    if S.ghost:
        return
    T.yard(S, "golden", C, fuzz=1.5)
    T.breath(S, lambda g: T.head_at(S, "sam", g, (0, -0.196, 1.446)), (0.05, -0.17, 0.05), (a + 4, tug + 2), strength=0.36, size=(0.018, 0.080))
    fill_light()


STAGES = {"dare": dare, "stuck": stuck, "glove": glove, "pull": pull, "pour": pour, "cupped": cupped, "melt": melt, "again": again}
_ = (BK,)
