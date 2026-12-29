"""D-057 — phim "thói quen": rạp chiếu phim. C09 cả hàng ghế bốc bắp rang cũ theo quán tính; C10 đổi sang tay kia thì tỉnh ra. Dùng qua habit.py."""
import math
from functools import lru_cache

import moves
import places
import props as Q
import rig as R
from habit_beast import feel, fingers, fist, FPS, MIA, ramp, st, T, TAU
from mathutils import Matrix, Vector
from props import col, grain, Kit

PITCH, ROW, RISE, SEAT = 0.64, 1.10, 0.36, 0.47
BUCKET = Vector((0.0, -0.335, 0.632))                                              # đáy xô, tựa trên đùi
TOP = 0.205
BEAT = 46                                                                          # một vòng bốc – đưa lên – nhai, cả rạp gần như cùng nhịp
MIA9 = {**MIA, "shoes": "sneakers"}
DOWN_R, PALM_R, UP_R, FACE_R = (0.16, -0.42, -0.90), (0.30, 0.88, -0.36), (0.45, 0.30, 0.84), (0.25, 0.92, -0.20)


def CORN():
    return grain("popcorn", (0.60, 0.33, 0.085), (0.84, 0.66, 0.36), scale=120, bump=0.8, dist=0.0022, rough=0.7)


def hop(g, f0, period=BEAT):
    """0 = tay trong xô, 1 = ở miệng. Bốc nhanh, dừng ở môi, thả về chậm hơn."""
    w = ((g - f0) / period) % 1.0
    return ramp(w, 0.24, 0.50) * (1 - ramp(w, 0.62, 0.92))


def eater(m, f0, side="R", until=1e9, clumsy=0.0, start=-1e9):
    """Một tay giữ xô, một tay đi lại giữa xô và miệng. clumsy: lệch đường, chậm và run."""
    x = -1 if side == "R" else 1
    root = m["root"]

    def goal(g):
        u = hop(g, f0) if start <= g <= until else 0.0
        w = ((g - f0) / BEAT) % 1.0
        dig = 0.012 * math.sin(w * TAU * 3) * (1 - u) if g <= until else 0.0
        a = BUCKET + Vector((x * -0.012 + dig, 0.004, TOP + 0.036 - 0.018 * math.exp(-(((w - 0.12) / 0.09) ** 2))))
        b = Vector((x * 0.012 - 0.018, -0.182, 1.172))
        p = a.lerp(b, u) + Vector((x * 0.045, -0.085, 0)) * math.sin(math.pi * u)
        if clumsy:
            p += Vector((math.sin(g * 0.9), 0.6 * math.sin(g * 1.3 + 1), 0.7 * math.sin(g * 1.7))) * 0.0055 * clumsy * (0.3 + math.sin(math.pi * u)) + Vector((x * 0.030, -0.02, -0.012)) * clumsy * u
        return p, u
    goal = lru_cache(None)(goal)
    mir = lambda v: (v[0] * (1 if side == "R" else -1), v[1], v[2])

    @lru_cache(None)
    def turn_(g):
        return moves.wrist_turn(mir(DOWN_R), mir(PALM_R), mir(UP_R), mir(FACE_R), st(goal(g)[1]))
    out = m.but(side, **moves.hand_on(lambda g: root(g) @ goal(g)[0], side, had=lambda g: turn_(g)[0], hap=lambda g: turn_(g)[1], root=root, body=m.pose, curl=lambda g: 0.60 + 0.12 * goal(g)[1], out=0.55))
    munch = lambda g: ramp(((g - f0) / BEAT) % 1.0, 0.56, 0.62) * (1 - ramp(((g - f0) / BEAT) % 1.0, 0.90, 0.99)) + ramp(((g - f0) / BEAT) % 1.0, 0.40, 0.48) * (1 - ramp(((g - f0) / BEAT) % 1.0, 0.54, 0.60)) * 1.3
    return out.plus({"+jaw": lambda g: (1.0, 0.0 if g > until else munch(g) * (0.13 + 0.09 * math.sin(g * 1.25)))})


def holds(m, side="L", w=None):
    x, root = (-1 if side == "R" else 1), m["root"]
    return m.but(side, **moves.hand_on(lambda g: root(g) @ (BUCKET + Vector((x * 0.071, 0.0, 0.105))), side, had=(-x * 0.42, -0.90, 0.05), hap=(-x * 0.90, 0.42, 0.0), root=root, body=m.pose, curl=0.42, out=0.6, w=w))




def kernels(name, n, seed, r=0.066, dome=0.030):
    """Đống bắp rang: mỗi hạt là chùm năm múi phồng, vỏ nâu lộ ở giữa."""
    rnd, k = R.rng(seed), Kit()
    corn, hull = CORN(), col("hull", (0.30, 0.13, 0.035), rough=0.4, coat=0.4)
    for i in range(n):
        q, t = math.sqrt((i + 0.5) / n), i * 2.399
        c = Vector((q * r * math.cos(t), q * r * math.sin(t), dome * (1 - q * q) + rnd.uniform(-0.006, 0.006)))
        puff(k, c, rnd, corn, hull)
    return k.mesh(Q.tagged(name))


def puff(k, c, rnd, corn, hull, s=1.0):
    for j in range(9):                                                             # múi to múi nhỏ, méo, chỗ hở lộ vỏ
        d, r = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(), rnd.uniform(0.0052, 0.0078) if j < 4 else rnd.uniform(0.0024, 0.0042)
        k.ball(c + d * (0.0058 if j < 4 else 0.0108) * s, 1.0, corn, 10, tuple(r * s * rnd.uniform(0.72, 1.15) for _ in range(3)))
    d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized()
    k.ball(c + d * 0.0075 * s, 0.0050 * s, hull, 8)


def tub():
    """Xô giấy sọc kem – đỏ gạch, miệng cuộn."""
    a, b = col("tub_cream", (0.76, 0.70, 0.58), rough=0.55), col("tub_red", (0.50, 0.055, 0.030), rough=0.55)
    n, g = 72, []
    for z, r in ((0.0, 0.058), (0.10, 0.071), (TOP, 0.084)):
        g.append([(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), z) for i in range(n + 1)])
    k = Kit().grid(g, lambda _c, _i, j: a if (j // 4) % 2 else b).lathe([(0, 0.001), (0.058, 0.001)], a, n=40).lathe([(0.083, TOP), (0.0865, TOP + 0.001), (0.0868, TOP + 0.005), (0.083, TOP + 0.006), (0.080, TOP + 0.002), (0.066, 0.06)], a, n=60)
    return k.mesh(Q.tagged("tub"))


def chair():
    plush = Q.grain("plush", (0.20, 0.018, 0.022), (0.42, 0.045, 0.045), scale=260, bump=0.35, dist=0.0008, rough=0.92)
    dark, wood = col("chair_dark", (0.020, 0.018, 0.020), rough=0.5), places.oak("arm_oak", (0.075, 0.036, 0.018), (0.18, 0.092, 0.045), "Y")
    k = Kit().box((0.50, 0.50, 0.13), (0, 0.0, SEAT - 0.095), plush, 0.05, (0.06, 0, 0)).box((0.52, 0.12, 0.66), (0, 0.285, 0.80), plush, 0.05, (-0.13, 0, 0)).box((0.40, 0.08, 0.15), (0, 0.300, 1.04), plush, 0.035, (-0.13, 0, 0)).box((0.50, 0.03, 0.60), (0, 0.372, 0.78), dark, 0.01, (-0.13, 0, 0))
    for i in range(3):
        k.tube([(-0.17 + 0.17 * i, 0.206 + 0.012, 0.60), (-0.17 + 0.17 * i, 0.232, 0.80), (-0.17 + 0.17 * i, 0.262, 1.00)], 0.004, dark, n=6)
    for s in (-1, 1):
        k.box((0.055, 0.42, 0.030), (s * PITCH / 2, 0.02, 0.660), wood, 0.012).box((0.045, 0.34, 0.60), (s * PITCH / 2, 0.06, 0.34), dark, 0.012)
        k.lathe([(0.036, 0), (0.040, 0), (0.040, 0.018), (0.036, 0.018), (0.034, -0.03), (0, -0.03)], dark, (s * PITCH / 2, -0.155, 0.672), n=24)
    return k.mesh(Q.tagged("seat"))


def flick(g):
    """Ánh màn ảnh: cắt cảnh giật nhẹ theo từng đoạn phim đang chiếu."""
    t = g / FPS
    cut = math.sin(math.floor(t * 1.25 + 0.3) * 12.9898) * 43758.5453
    return 0.72 + 0.42 * (cut - math.floor(cut)) + 0.05 * math.sin(t * 9) + 0.03 * math.sin(t * 23)


def hall(S, spots):
    """Phòng chiếu: ba bậc ghế nhung, tường tiêu âm, đèn hắt, cửa sổ máy chiếu và luồng sáng."""
    places.begin(S, far=60.0, exposure=0.55)
    S.sky((0.012, 0.014, 0.024), 1.0)
    wall, dark = Q.fabric("acoustic", (0.085, 0.030, 0.034), 60), col("hall_dark", (0.020, 0.017, 0.022), rough=0.85)
    carpet = Q.fabric("carpet", (0.075, 0.026, 0.030), 150)
    k = Kit().box((12, 6, 0.10), (0, -3.6, -0.05), carpet)
    for r in range(4):
        k.box((12, ROW, 0.5), (0, r * ROW + 0.02, r * RISE - 0.25), carpet, 0.01).box((12, 0.02, 0.02), (0, r * ROW - ROW / 2 + 0.02, r * RISE + 0.004), col("strip", (1.0, 0.62, 0.28), glow=0.9))
    k.box((12, 0.2, 5.0), (0, 4.4, 2.0), dark)
    for s in (-1, 1):
        for i in range(9):
            k.box((0.10, 0.86, 3.6), (s * 4.3, -3.6 + 0.92 * i, 1.75), wall, 0.03)
        for i in range(3):
            y = -2.6 + 2.4 * i
            k.lathe([(0.05, 0), (0.09, 0.10), (0.085, 0.10), (0.045, 0.004)], col("brass", (0.55, 0.38, 0.16), rough=0.3, metal=1.0), (s * 4.16, y, 1.95), n=24).ball((s * 4.16, y, 2.02), 0.035, col("sconce_glow", (1.0, 0.62, 0.30), glow=9.0), 12)
    for i in range(7):
        k.box((1.10, 0.10, 3.4), (-3.6 + 1.2 * i, 4.26, 2.2), wall, 0.03)
    k.box((0.42, 0.06, 0.22), (0.9, 4.20, 2.95), col("port", (0.75, 0.86, 1.0), glow=14.0), 0.01)
    k.box((0.44, 0.05, 0.16), (-3.2, 4.18, 2.55), col("exit_green", (0.05, 0.75, 0.32), glow=2.2), 0.01)
    k.ob("hall")
    seat = chair()
    for r in range(4):
        for i in range(-5, 6):
            Q.put(f"seat{r}_{i}", seat, at=(i * PITCH + (PITCH / 2 if r % 2 else 0), r * ROW, r * RISE))
    beam = R.solid(Q.tagged("beam"), (0.60, 0.74, 1.0), rough=1.0, alpha=0.008, glow=2.8)
    k = Kit()
    for w in (0.35, 0.5, 0.64, 0.76, 0.87, 0.95, 1.0):                                                       # bảy lớp nón lồng nhau: luồng sáng mềm dần ra mép
        a, b = Vector((0.9, 4.15, 2.95)), Vector((0.0, -6.0, 3.2))
        ring = lambda c, x, z: [c + Vector((x * math.cos(t), 0, z * math.sin(t))) for t in (TAU * i / 40 for i in range(41))]
        k.grid([ring(a, 0.10 * w, 0.06 * w), ring(b, 2.6 * w, 1.15 * w)], beam)
    ob = k.ob("beam")
    ob.visible_shadow = False
    places.dust(S, (5.0, 7.0, 2.6), 260, (0.010, 0.006, 0.010), (0.2, 0.2, 2.2), 0.0022, (0.80, 0.88, 1.0), 2.2)
    for at, look, p, c, s in (((0.3, -3.6, 2.1), (0, 0.6, 1.1), 62, (0.58, 0.72, 1.0), 2.6), ((-1.7, -2.4, 1.2), (0, 0.3, 1.1), 11, (0.95, 0.80, 0.70), 1.2)):
        li = R.area(at, look, p, c, s)
        li.visible_camera = False
        S.value(li.data, "energy", lambda g, p=p: p * flick(g))
    for at, look, p, c, s in (((3.4, 1.8, 2.3), (0, 0.4, 1.1), 30, (1.0, 0.55, 0.26), 0.8), ((-3.4, 2.2, 2.3), (0, 0.6, 1.1), 30, (1.0, 0.55, 0.26), 0.8), ((0.0, 3.4, 3.0), (0, 0, 1.2), 26, (0.70, 0.80, 1.0), 1.4)):
        R.area(at, look, p, c, s).visible_camera = False
    pot, heap = tub(), [kernels(f"heap{i}", 74, 5 + i) for i in range(3)]
    for i, (x, y, z) in enumerate(spots):
        s = 0.95 if i == 0 else 1.0                                                # Mia nhỏ hơn 5 %, xô của cô theo đúng đùi cô
        o = Vector((x, y, z)) + BUCKET * s
        Q.put(f"tub{i}", pot, at=o)
        Q.put(f"heap{i}", heap[i % 3], at=o + Vector((0, 0, TOP - 0.022))).rotation_euler = (0, 0, i * 1.7)


CROWD = [(-3, 0), (-2, 0), (2, 0), (3, 0), (-3, 1), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1), (-2, 2), (-1, 2), (0, 2), (1, 2), (2, 2)]
FANS = [("man", "short", "#1d130d", "#8a5a3c", "sweater:#566b4a"), ("woman", "long", "#2a1710", "#d8a583", "tee:#c9b28a"), ("man", "curly", "#17110e", "#6b4028", "hoodie:#3b5872"), ("woman", "bob", "#6a4526", "#e2b592", "sweater:#7c3b4c"), ("man", "buzz", "#20140e", "#b98260", "shirt:#8fa6b5"), ("woman", "ponytail", "#1a100c", "#b98260", "tee:#b7683a")]


def audience(S, f0, friend=True):
    """Mọi người cùng một nhịp bốc bắp; mỗi người lệch vài khung."""
    spots = []
    for i, (c, r) in enumerate(CROWD):
        at = (c * PITCH + (PITCH / 2 if r % 2 else 0), r * ROW, r * RISE)
        b, hd, hr, sk, top = FANS[(i * 5 + r) % 6]
        m = moves.stand("relaxed", seed=20 + i, at=at, pose=moves.seat_pose(SEAT, look=(-at[0] * 0.6, -6.0, 2.4)))
        m = eater(holds(m), f0 + (i * 7) % 9 - 4)
        S.person(f"fan{i}", look={"build": b, "hairdo": hd, "hair": hr, "skin": sk, "top": top, "bottom": "jeans:#2c3a55" if i % 2 else "slim:#4d4438"}, keys=[], extra=True, **m)
        spots.append(at)
    return spots


def crumbs(S, who, f0, u, side="R"):
    """Ba, bốn hạt bắp trong đầu ngón tay; tan đi khi tới miệng."""
    rnd, k = R.rng(3), Kit()
    corn, hull = CORN(), col("hull", (0.30, 0.13, 0.035), rough=0.4, coat=0.4)
    for p in ((0.006, -0.012, 0.004), (-0.010, -0.006, 0.010), (0.002, 0.008, 0.012), (0.014, 0.004, 0.0)):
        puff(k, Vector(p), rnd, corn, hull, 0.95)

    def fn(g):
        w = ((g - f0) / BEAT) % 1.0
        s = ramp(w, 0.12, 0.17) * (1 - ramp(w, 0.55, 0.60))
        return fist(S, who, side, g) @ Matrix.Translation((0.010, -0.012, -0.012)) @ Matrix.Scale(max(1e-4, s), 4)
    S.move(k.ob(f"{who}_crumbs"), fn, scale=True)


def cinema(S):
    """C09: tay cô bốc, miệng cô nhai, mắt cô không rời màn ảnh."""
    a, like = T(S, "C09"), T(S, "C09", "like")
    f0 = a + 97 - int(0.02 * BEAT)                                                 # tay chìm vào xô đúng chữ "stale"
    f0 -= BEAT * 6
    m = moves.stand("relaxed", seed=4, at=(0, 0, 0), size=0.95, pose=moves.seat_pose(SEAT, look=(0, -6, 2.4)))
    m = eater(holds(m), f0)
    S.person("mia", look=MIA9, keys=[(0, {"look": (0.15, -6.0, 2.2), **feel("calm", brow=0.25)}, 0), (a + 40, {"smile": 0.35, "squint": 0.12}, 14), (like - 4, {**feel("calm", brow=0.35, smile=0.15)}, 12)], seed=15, **m)
    n = moves.stand("relaxed", seed=9, at=(-PITCH, 0, 0), pose=moves.seat_pose(SEAT, look=(0.3, -6, 2.4)))
    n = eater(holds(n), f0 + 3)
    S.person("pal", look=PAL, keys=[(0, {"look": (0.4, -6.0, 2.2), **feel("calm", smile=0.3)}, 0), (a + 70, {**feel("curious", 0.5)}, 14)], **n)
    m2 = eater(holds(moves.stand("relaxed", seed=14, at=(PITCH, 0, 0), pose=moves.seat_pose(SEAT, look=(-0.4, -6, 2.4)))), f0 - 3)
    S.person("gent", look={"build": "man", "hairdo": "short", "hair": "#7d7a75", "skin": "#c08a68", "glasses": True, "top": "shirt:#7d8f80", "bottom": "trousers:#3b3630", "beard": "stubble"}, keys=[(0, {"look": (-0.4, -6.0, 2.2), **feel("calm")}, 0)], **m2)
    spots = audience(S, f0)
    S.track("tub", lambda _g: BUCKET * 0.95 + Vector((0, 0, TOP)))
    if S.ghost:
        return
    hall(S, [(0, 0, 0), (-PITCH, 0, 0), (PITCH, 0, 0), *spots])
    for w, f in (("mia", f0), ("pal", f0 + 3), ("gent", f0 - 3)):
        crumbs(S, w, f, None)


PAL = {"build": "woman", "hairdo": "curly", "hair": "#1a100b", "skin": "#7a4a30", "top": "overshirt:#c08a2c", "bottom": "jeans:#31456a", "shoes": "sneakers"}


def cinema2(S):
    """C10: bạn giữ tay phải của cô; tay trái vụng về làm rơi bắp; cô nếm ra vị cũ, nhăn mặt rồi bật cười."""
    a, sw, off = T(S, "C10"), T(S, "C10", "switched"), T(S, "C10", "off")
    f0 = a - 0.10 * BEAT                                                           # tay trái lên tới miệng quanh chữ "hand"
    m = moves.stand("relaxed", seed=4, at=(0, 0, 0), size=0.95, pose=moves.seat_pose(SEAT, look=(0, -6, 2.4)))
    held = Vector((-0.262, -0.205, 0.735))
    tug = lambda g: held + Vector((0.004 * math.sin(g * 0.31), 0, 0.010 * math.exp(-(((g - a - 8) / 5) ** 2))))
    m = m.but("R", **moves.hand_on(tug, "R", had=(-0.42, -0.90, 0.02), hap=(-0.10, 0.02, -1), root=m["root"], body=m.pose, curl=0.35))
    m = eater(m, f0, "L", until=a + 34, clumsy=1.0)
    push_ = lambda g: ramp(g, off - 6, off + 10)
    m = m.plus({"+ch": lambda g: (1.0, (3 * push_(g), 0, 0)), "+sp": lambda g: (1.0, (2 * push_(g), 0, 0))})
    S.person("mia", look=MIA9, keys=[(0, {"look": (0.15, -6.0, 2.2), **feel("calm", brow=0.2)}, 0), (a + 7, feel("focus", 0.45), 9), (a + 25, {"look": (0.03, -0.45, 0.86)}, 9), (sw - 4, {"look": (0.10, -2.2, 1.0), **feel("doubt", 0.4, knit=0.55, squint=0.35, sad=0.55)}, 8), (off, {"look": (-0.55, -0.75, 1.10), **feel("curious", 0.7)}, 9), (off + 9, {**feel("calm", smile=0.9, squint=0.45, brow=0.3)}, 8)], **m)
    n = moves.stand("relaxed", seed=9, at=(-PITCH, 0, 0), pose=moves.seat_pose(SEAT, look=(0.3, -6, 2.4)))
    n = n.but("L", **moves.hand_on(lambda g: tug(g) + Vector((-0.010, 0.012, 0.034)), "L", had=(0.62, -0.76, -0.05), hap=(0.05, 0.02, -1), root=n["root"], body=n.pose, curl=0.40)).but("R", **moves.hand_on(lambda _g: Vector((-PITCH - 0.071, -0.335, 0.737)), "R", had=(0.42, -0.90, 0.05), hap=(0.90, 0.42, 0.0), root=n["root"], body=n.pose, curl=0.42))
    S.person("pal", look=PAL, keys=[(0, {"look": (0.62, -0.9, 1.05), **feel("calm", smile=0.5, squint=0.2)}, 0), (off - 4, {"look": (0.75, -0.55, 1.16), **feel("calm", smile=1.0, squint=0.4, brow=0.3)}, 10)], **n)
    spots = audience(S, a + 97 - BEAT * 6)
    S.track("tub", lambda _g: BUCKET * 0.95 + Vector((0, 0, TOP)))
    if S.ghost:
        return
    hall(S, [(0, 0, 0), (-PITCH, 0, 0), *spots])
    crumbs(S, "mia", f0, None, "L")
    fingers(S, "mia", "L", lambda g: {0: 0.55, 1: 0.45 + 0.05 * math.sin(g * 0.7), 2: 0.62, 3: 0.70 + 0.06 * math.sin(g * 0.9), 4: 0.80})
    rnd = R.rng(12)
    corn, hull = CORN(), col("hull", (0.30, 0.13, 0.035), rough=0.4, coat=0.4)
    for i in range(9):                                                             # hạt rơi khỏi ngón tay: rơi tự do, nảy một lần trên đùi rồi nằm lại
        g0 = a + 8 + 2.6 * i
        k = Kit()
        puff(k, Vector((0, 0, 0)), rnd, corn, hull)
        p0 = fist(S, "mia", "L", g0).translation + Vector((0, 0, -0.03))
        v0, floor_ = Vector((rnd.uniform(0.02, 0.30), rnd.uniform(-0.40, -0.10), 0.25)), 0.608 if i % 2 else 0.598

        def fly(g, p0=p0, v0=v0, g0=g0, fl=floor_, i=i):
            if g < g0:
                return Matrix.Translation(fist(S, "mia", "L", g).translation + Vector((0, 0, -0.03))) @ Matrix.Scale(1e-4, 4)
            t = (g - g0) / FPS
            hit = (v0.z + math.sqrt(v0.z ** 2 + 2 * 9.81 * max(0.001, p0.z - fl))) / 9.81
            q = p0 + v0 * min(t, hit)
            q.z = p0.z + v0.z * t - 4.905 * t * t if t < hit else fl + max(0.0, 0.62 * (t - hit) - 4.905 * (t - hit) ** 2)
            if t > hit:
                q += Vector((v0.x, v0.y, 0)) * 0.35 * min(t - hit, 0.126)
            return Matrix.Translation(q) @ Matrix.Rotation(min(t, hit + 0.126) * 14 + i, 4, "X")
        S.move(k.ob(f"drop{i}"), fly, scale=True)
    R.area((0.75, -1.15, 1.55), (0, -0.1, 1.15), 5.5, (1.0, 0.86, 0.72), 0.5).visible_camera = False


STAGES = {"cinema": cinema, "cinema2": cinema2}
__all__ = ["STAGES"]
