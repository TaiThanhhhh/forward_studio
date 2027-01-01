"""D-057 — phim throwing, thân người: bàn tay và vai trong như kính, đẩy tới so với đẩy lên, ba độ dốc, hạ tay ngắm rồi ném, dạy em trai, khẩu pháo trong vòng."""
import math

import moves
import props as Q
import rig as R
from throwing_field import LOW, ORIGIN, STEEP, WIDE
from throwing_kit import (
    COOL,
    GRAV,
    MATES,
    UP,
    WARM,
    Kit,
    Matrix,
    Vector,
    act_move,
    along,
    arc,
    arrow,
    clocked,
    col,
    crew,
    dust,
    face_light,
    fire,
    flag,
    iron,
    kayla,
    lawn,
    lens,
    lerp,
    mood,
    ramp,
    retime,
    school,
    sod,
    speed,
    streak,
    trace,
    tuck,
    turn,
)

PUSH = ("triceps", "deltoid", "pectoralis", "vastus", "rectus femoris", "gluteus", "soleus", "gastrocnemius")


def pulse(g, *rows):
    """Tổng các nhịp co: (đỉnh, bề rộng, độ mạnh)."""
    return min(1.0, sum(k * math.exp(-((g - c) / w) ** 2) for c, w, k in rows))


# ================================================================ C08
def c08(S):
    """Hạ quả tạ, nhìn bàn tay phấn mở ra nắm lại; phía trước còn hở một khoảng giữa hai đường sáng; rồi vai và tay hoá kính."""
    f0, a, b, end = S.f("C08", 0), S.f("C08", "rest"), S.f("C08", "your"), S.f("C08", 1)
    m = act_move([(f0, {"pel": (0.0, -0.02, 0.884), "ch": (5, 4, 0), "pelr": (0, 6, 0)}), (b, {"ch": (5, 4, 0)}), (b + 14, {"ch": (-2, -10, 0)})], seed=3)
    low = Vector((0.265, -0.245, 1.005))
    held = lambda g: low + UP * 0.004 * math.sin(g / 19)
    bend = along([(f0 + 2, 0.10), (f0 + 9, 0.80), (a - 4, 0.80), (a + 5, 0.08), (b - 8, 0.12), (b + 5, 0.98)])
    up = lambda g: ramp(g, b - 5, b + 10)
    wrist = lambda g: Vector((-0.115, -0.375, 1.235)).lerp(Vector((-0.235, -0.430, 1.150)), up(g))
    m = m.but("R", **moves.hand_on(wrist, "R", had=lambda g: Vector((0.10, -0.32, 1)).lerp(Vector((0.16, -0.95, 0.38)), up(g)), hap=lambda g: Vector((0.25, 1, 0.30)).lerp(Vector((0.18, 0.30, 0.95)), up(g)), body=m.pose, curl=bend, hold=False))
    m = m.but("L", **moves.hand_on(held, "L", had=(-0.10, -1, 0.05), hap=(-0.05, 0.05, 1), body=m.pose, curl=0.30))
    look = {"xray": lens(S, ["wrR", "elR", "shR", (-0.065, -0.10, 1.205)], 0.150, [(b - 5, 0.0), (b + 9, 1.0), (end + 9, 1.0)])}
    kayla(S, m, [(f0 - 20, {**mood("curious", 0.7), "look": (-0.10, -0.42, 1.30)}, 1), (b + 2, {**mood("surprise", 0.5, smile=0.35), "look": (-0.35, -0.30, 1.36)}, 8)], look=look)
    S.track("palm", lambda g: wrist(g) + UP * 0.08)
    S.track("shoulder", lambda g: S.joint("kay", "chest", g) + Vector((-0.16, 0.02, 0.10)))
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, held)
    fire(S, "kay", [(("deltoid",), "R", lambda g: 0.10 + pulse(g, (b + 9, 2.5, 0.9), (b + 19, 3.0, 1.0))), (("biceps", "brachialis"), "R", lambda g: 0.08 + pulse(g, (b + 6, 2.5, 1.0), (b + 15, 3.0, 0.9))),
                    (("pectoralis",), "R", lambda g: 0.06 + pulse(g, (b + 13, 3.0, 0.9), (b + 23, 3.0, 0.8))), (("triceps", "flexor", "extensor", "brachioradialis"), "R", lambda g: 0.08 + pulse(g, (b + 11, 3.0, 0.8)))], power=0.55)
    trace(S, "arc42", arc(ORIGIN, WIDE, 42, 90), COOL, 3.6, 0.036)
    trace(S, "arc38", arc(ORIGIN, WIDE, 38, 90), WARM, 4.4, 0.036)
    face_light((0.9, -2.4, 1.9), (0, -0.1, 1.4), 20, 0.9)
    face_light((-1.6, 0.6, 1.9), (-0.2, 0, 1.3), 9, 0.5, (0.72, 0.84, 1.0))


# ================================================================ C10
def c10a(S):
    """Đẩy thẳng tới trước, quay chậm: chân, hông, ngực, tay sau nối nhau sáng lên; mũi tên lực dài."""
    f0, fwd = S.f("C10", 0), S.f("C10", "forward")
    R0 = f0 + 25.6
    m = retime(moves.shot_put(R0, angle=7, speed=7.5), clocked([(f0, 0.50), (f0 + 44, 0.50), (f0 + 54, 0.0)]))
    at = ["ankleR", "kneeR", (-0.095, -0.07, 0.70), (-0.075, -0.10, 1.20), "shR", "elR", "wrR"]
    kayla(S, m, [(f0 - 20, mood("focus", 0.8), 1), (f0 + 26, mood("strain", 0.9), 10)], look={"xray": lens(S, at, 0.150, [(f0 - 3, 1.0), (f0 + 120, 1.0)])})
    S.track("ball", m.ball)
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, m.ball)
    wave = lambda a, c: (lambda g: 0.10 + 0.90 * ramp(g, f0 + a, f0 + a + 9) * (1 - 0.45 * ramp(g, f0 + c, f0 + c + 14)))
    fire(S, "kay", [(("soleus", "gastrocnemius"), "RL", wave(0, 44)), (("vastus", "rectus femoris", "gluteus"), "RL", wave(6, 60)), (("pectoralis", "serratus", "oblique"), "RL", wave(20, 90)), (("deltoid", "triceps"), "R", wave(28, 90)), (("flexor", "extensor"), "R", wave(36, 90))], power=0.55)
    tip = lambda g: m.ball(g) + Vector((0, -0.075, 0.010))
    arrow(S, "forward", tip, (0, -1, 0.12), lambda g: 0.95 * ramp(g, f0 + 36, fwd + 3) + 0.02 * math.sin(g / 3.0) * ramp(g, fwd, fwd + 4), r=0.052)
    face_light((-1.8, -2.4, 2.0), (0, -0.4, 1.3), 24, 1.0)
    face_light((-1.4, 1.2, 1.2), (0, 0, 0.8), 10, 0.6, (0.72, 0.84, 1.0))


def c10b(S):
    """Đẩy thẳng lên: chỉ vai và tay sau sáng, mũi tên ngắn, người loạng choạng, nheo mắt."""
    f0, up, end = S.f("C10", "than"), S.f("C10", "up"), S.f("C10", 1)
    shake = lambda g: ramp(g, up - 6, up + 4) * math.sin(g * 1.05)
    m = act_move([(f0 - 6, {"pel": (0, -0.02, 0.868), "ch": (-4, 0, 0)}), (up, {"pel": (0.012, -0.02, 0.882), "ch": (-7, -4, 5)}), (end, {"pel": (0.02, -0.02, 0.878), "ch": (-8, -5, 8)})],
                 left=[(f0 - 6, {"flex": 14, "abd": 30, "elbow": 30}), (up, {"flex": 20, "abd": 62, "elbow": 34}), (up + 12, {"flex": 6, "abd": 74, "elbow": 28})], seed=8)
    m = m.plus({"+pelr": lambda g: (1.0, (0.7 * shake(g + 1), 0.0, 1.8 * shake(g))), "+ch": lambda g: (1.0, (1.4 * shake(g + 2), 0.0, -2.6 * shake(g)))})
    go = along([(f0 - 8, 0.0), (up - 4, 0.62), (up + 5, 0.86), (end, 1.0)])
    m = tuck(m, lambda g: 1 - go(g), low=(-0.185, -0.125, 1.90), arch=0.035, had=(0.35, 0.75, 0.45), hap=(0.10, -0.25, 1.0))
    look = {"xray": lens(S, [(-0.075, -0.10, 1.20), "shR", "elR", "wrR"], 0.150, [(f0 - 3, 1.0), (end + 9, 1.0)])}
    kayla(S, m, [(f0 - 20, {**mood("focus", 0.7), "look": (-0.1, -2.5, 2.1)}, 1), (up - 4, {**mood("pain", 0.8), "look": (-0.15, -1.3, 2.6)}, 6)], look=look)
    S.track("ball", m.ball)
    crew(S, skip=("bob",))
    if S.ghost:
        return
    school(S)
    iron(S, m.ball)
    fire(S, "kay", [(("deltoid", "triceps"), "R", lambda g: 0.15 + 0.85 * ramp(g, f0, up) * (0.86 + 0.14 * math.sin(g * 1.3))), (("pectoralis", "serratus"), "RL", lambda _g: 0.06)], power=0.55)
    arrow(S, "upward", lambda g: m.ball(g) + UP * 0.075, (0, 0, 1), lambda g: 0.36 * ramp(g, f0 + 6, up + 4) * (1 + 0.07 * math.sin(g * 1.1)), r=0.034, color=COOL)
    face_light((-1.2, -2.6, 2.0), (0, -0.1, 1.5), 22, 1.0)


# ================================================================ C12
def slope(shot_deg, rate, at):
    """Một cú đẩy nhìn sát bàn tay: góc ném, tốc độ quay chậm, khung rời tay trong câu."""
    def stage(S):
        r0 = S.f("C12", 0) + at
        m = retime(moves.shot_put(r0, angle=shot_deg, speed=speed(shot_deg)), lambda g: r0 + rate(g - r0) if callable(rate) else r0 + rate * (g - r0))
        kayla(S, m, [(r0 - 30, mood("focus", 0.8), 1), (r0 - 8, mood("strain", 1.0), 6)])
        S.track("hand", lambda g: m.ball(min(g, r0)))
        S.track("ball", m.ball)
        crew(S)
        if S.ghost:
            return
        school(S)
        iron(S, m.ball)
        streak(S, "whip", m.ball, r0, span=0.13 * FPS_ / (rate(1.0) if callable(rate) else rate), power=2.4, r=0.030, color=WARM)
        rnd = R.rng(3)
        for i in range(5):                                                         # phấn bụi ra khỏi ngón tay lúc bóng rời
            p = m.p0 + Vector((rnd.uniform(-0.04, 0.04), rnd.uniform(-0.02, 0.05), rnd.uniform(-0.05, 0.02)))
            dust(S, [(r0 - 0.5 + 0.2 * i, p, Vector((rnd.uniform(-0.3, 0.3), -0.8, 0.5)), 0.05)], m.clock, name=f"chalk{i}", color=(0.75, 0.74, 0.70), k=0.42, life=0.55)
        face_light((-1.8, -2.6, 2.2), m.p0, 20, 0.9)
    return stage


FPS_ = 30.0
TRIO = ((30.0, WARM), (50.0, (1.0, 0.78, 0.45)), (70.0, COOL))


def c12fly(S):
    """Ba cú ném cùng lúc từ một bàn tay: cú thấp lao đi với vệt dài, cú dốc nhất vệt ngắn, gần như treo lại."""
    r0, k = S.f("C12", "slower") + 1, 0.52
    clock = lambda g: r0 + k * (g - r0)
    m = retime(moves.shot_put(r0, angle=50, speed=speed(50)), clock)
    kayla(S, m, [(r0 - 30, mood("strain", 1.0), 1), (r0 + 16, mood("curious", 0.7, brow=0.6), 8)])
    flights = [(moves.ballistic(m.p0, Vector((0, -math.cos(math.radians(d)), math.sin(math.radians(d)))) * speed(d), GRAV, r0, 0.055), c) for d, c in TRIO]
    crew(S)
    if S.ghost:
        return
    school(S)
    for i, (fly, c) in enumerate(flights):
        fn = lambda g, fly=fly: fly(clock(g))
        iron(S, fn if i else (lambda g, fn=fn: fn(g) if g >= r0 else m.ball(g)), name=f"iron{i}")
        streak(S, f"tail{i}", fn, r0, span=0.17 * FPS_ / k, power=3.0, r=0.050, color=c)
        trace(S, f"way{i}", [fly(r0 + q * 1.2) for q in range(40)], c, 1.1, 0.008, reveal=lambda g: max(0.0, (clock(g) - r0) / 1.2 / 39), dash=0)
    face_light((-1.8, -3.2, 2.2), (0, -0.6, 1.5), 24, 1.2)


# ================================================================ C13
def c13aim(S):
    """Thở ra, hạ cánh tay chỉ đường xuống một gang."""
    f0, low = S.f("C13", 0), S.f("C13", "lower")
    m = act_move([(f0 - 8, {"pel": (0.0, -0.06, 0.828), "pelr": (3, -48, 0), "ch": (0, 6, -8), "sp": (0, 4, -4)}), (f0 + 8, {"pel": (0, -0.05, 0.815), "ch": (3, 6, -6)}), (low + 6, {"pel": (0, -0.035, 0.80), "ch": (2, 2, -10)})],
                 start={"R": (-0.06, 0.30, -78), "L": (0.06, -0.42, -40)}, seed=6)
    m = tuck(m)
    still = m.pose
    deg = along([(f0 + 5, 54.0), (low + 2, 37.0)])
    way = lambda g: Vector((0.08, -math.cos(math.radians(deg(g))), math.sin(math.radians(deg(g)))))
    m = m.but("L", **moves.hand_on(lambda g: moves.trunk(still(g))[2] @ moves.J["shL"] + way(g).normalized() * 0.495, "L", had=way, hap=lambda g: Vector((-0.1, -math.sin(math.radians(deg(g))), -math.cos(math.radians(deg(g))))), body=m.pose, curl=0.16, hold=False))
    kayla(S, m, [(f0 - 20, {**mood("relief", 0.5, jaw=0.22, smile=0.1), "look": (0.25, -4, 2.6)}, 1), (f0 + 9, {**mood("focus", 0.9), "look": (0.25, -4, 2.0)}, 8)])
    S.track("ball", m.ball)
    S.track("point", lambda g: S.bone("kay", "handL", g) @ moves.J["haL"])
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, m.ball)
    trace(S, "aimline", [m.ball(f0) + Vector((0, -0.4 - 2.6 * u, 0.25 + 1.9 * u)) for u in (0, 0.5, 1)], COOL, 1.5, 0.007, fade=lambda g: 0.5 * (1 - ramp(g, low, low + 8)), dash=9)
    face_light((1.5, -2.2, 1.9), (0, -0.3, 1.5), 22, 0.9)


def c13(S):
    """Trượt, xoay, đẩy: bóng bật khỏi đầu ngón tay, lao đi bên dưới bóng ma của cú ném dốc đầu phim."""
    r0 = S.f("C13", "extra")
    m = moves.shot_put(r0, angle=LOW, speed=speed(LOW))
    first = moves.shot_put(r0, angle=STEEP, speed=speed(STEEP))
    keys = [(r0 - 40, mood("focus", 1.0), 1), (r0 - 14, mood("strain", 1.0), 8), (r0 + 12, mood("surprise", 0.7), 8), (m.landing, mood("joy", 1.0), 8)]
    kayla(S, m, keys)
    ghost = lambda g: first.ball(max(g, r0))
    S.track("ball", m.ball)
    S.track("shoe", lambda g: Vector((*m.world("ftR", g)[:2], 0.05)))
    S.track("land", lambda _g: m.ball(m.landing + 2))
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, m.ball)
    streak(S, "win", m.ball, r0, until=m.landing, span=5.5, power=2.8, r=0.024)
    pale = Kit().ball((0, 0, 0), 0.0605, R.ghost(Q.tagged("pale_ball"), COOL, 1.6, 1.4), 32).ob("pale")
    S.move(pale, lambda g: Matrix.Translation(ghost(g)) @ Matrix.Scale(1.0 if g >= r0 else 1e-4, 4), scale=True)
    trace(S, "pale_way", [first.ball(r0 + q) for q in range(int(first.landing - r0) + 1)], COOL, 1.3, 0.010, reveal=lambda g: max(0.0, (g - r0) / (first.landing - r0)), dash=22)
    p, q = m.ball(m.landing + 2), first.ball(first.landing + 2)
    sod(S, (p.x, p.y, 0), m.landing, seed=5)
    flag(S, (-0.46, q.y - 0.95, 0), h=0.42)
    lawn(S, "drop_lawn", -3, 3, p.y - 3.0, p.y + 4.6, (0, p.y + 0.6), density=230, falloff=1.9)
    f1 = r0 - 15
    dust(S, [(f1 + i * 0.6, Vector((0.02 + 0.05 * math.sin(i * 2.1), 0.06 + 0.05 * math.cos(i * 1.7), 0.03)), Vector((0.5 * math.sin(i * 1.9), 0.6 * math.cos(i * 2.3), 0.35)), 0.10) for i in range(7)], name="grind", color=(0.62, 0.60, 0.55), k=0.5, life=0.9)
    face_light((1.7, -3.2, 2.0), (0, -0.4, 1.4), 26, 1.2)


# ================================================================ C15
BRO = {"build": "kid", "skin": "#c48a62", "hair": "#1b0f09", "hairdo": "short", "top": "tee:#c9762a", "bottom": "shorts:#2b3440", "shoes": "sneakers:#e6e2d8:#c9762a", "socks": "#e8e6e0"}
KID = 0.68


def c15(S):
    """Em trai loạng choạng ôm bóng tạ; chị gõ khuỷu tay xuống một chút; cậu đẩy bằng cả người, ngã bệt, giơ hai tay."""
    f0, some, heavy, aim, little, push, hard, end = (S.f("C15", w) for w in (0, "something", "heavy", "aim", "little", "push", "hard", 1))
    let, sit = push + 4, push + 19
    sway = lambda g: (1 - ramp(g, aim - 4, aim + 6)) * (0.5 + 0.5 * ramp(g, some - 6, heavy))
    rows = [(f0 - 5, {"pel": (0.0, 0.0, 0.850), "pelr": (-7, 0, 0), "ch": (-6, 0, 0)}), (heavy, {"pel": (0.02, 0.03, 0.800), "pelr": (-10, 0, 0), "ch": (-8, 0, 0)}), (aim + 4, {"pel": (0, 0.0, 0.840), "pelr": (-4, 0, 0), "ch": (-5, 0, 0)}),
            (push - 7, {"pel": (0, 0.05, 0.720), "pelr": (4, 0, 0), "ch": (-4, 0, 0)}), (let, {"pel": (0, -0.14, 0.880), "pelr": (15, 0, 0), "sp": (4, 0, 0), "ch": (4, 0, 0)}), (let + 6, {"pel": (0, 0.02, 0.74), "pelr": (4, 0, 0), "sp": (8, 0, 0), "ch": (6, 0, 0)}),
            (sit, {"pel": (0, 0.36, 0.115), "pelr": (-12, 0, 0), "sp": (14, 0, 0), "ch": (6, 0, 0)}), (sit + 4, {"pel": (0, 0.36, 0.125), "pelr": (-10, 0, 0), "sp": (4, 0, 0), "ch": (-4, 0, 0)})]
    m = act_move(rows, start={"R": (-0.15, 0.02, 10), "L": (0.15, -0.02, -10)}, steps=[(some - 8, some, "R", -0.19, -0.05, 14, 0.05), (heavy - 7, heavy + 1, "L", 0.19, 0.04, -14, 0.05), (aim - 2, aim + 6, "R", -0.15, 0.06, 8, 0.04), (let + 4, sit - 1, "R", -0.17, -0.36, 14, 0.10, -34), (let + 6, sit + 1, "L", 0.17, -0.38, -14, 0.12, -34)],
                 size=KID, seed=5)
    m = m.plus({"+pelr": lambda g: (1.0, (2.0 * sway(g) * math.sin(g / 5.1), 0, 6.0 * sway(g) * math.sin(g / 7.0))), "+pel": lambda g: (1.0, (0.05 * sway(g) * math.sin(g / 7.0 + 0.4), 0, 0))})
    still = m.pose
    chest = lambda g: moves.trunk(still(g))[2]
    r_ = 0.14 / KID
    reach_ = along([(push - 3, 0.0), (let, 1.0)])
    hug = lambda g: chest(g) @ Vector((0, -0.105 - r_, lerp(1.10, 1.19, ramp(g, aim, little + 10)))) + Vector((0, -0.23, 0.17)) * reach_(g)
    v = Vector((0, -math.cos(math.radians(37)), math.sin(math.radians(37)))) * 4.4
    put = m["root"]
    fly = moves.ballistic(put(let) @ hug(let), v, GRAV, let, 0.135)
    stop = fly.end
    rest = fly(stop + 1)

    def ball(g):
        if g <= let:
            return put(g) @ hug(g)
        t = max(0.0, g - stop) / 30
        return fly(g) if t <= 0 else rest + Vector((0, -0.55 * (1 - math.exp(-t * 2.2)), 0.05 * abs(math.sin(min(math.pi, t * 9)))))
    up = lambda g: ramp(g, sit - 2, sit + 9)
    held = lambda g: put(g) @ hug(min(g, let))
    for q, x in (("R", -1), ("L", 1)):
        far = lambda g, x=x: (held(g) + Vector((x * 0.115, 0.045, -0.050))).lerp(put(g) @ (chest(g) @ Vector((x * 0.42, -0.10, 1.83))), up(g))
        m = m.but(q, **moves.hand_on(far, q, had=lambda g, x=x: Vector((-x * 0.10, -0.75, 0.70)).lerp(Vector((x * 0.25, -0.05, 1)), up(g)), hap=lambda g, x=x: Vector((-x * 1.0, -0.25, 0.45)).lerp(Vector((0, -1, 0.1)), up(g)), root=put, body=m.pose, curl=0.22))
    S.person("bro", look=BRO, size=KID, keys=[(f0 - 20, {**mood("strain", 0.8), "look": (0, -0.55, 0.85)}, 1), (heavy, mood("pain", 0.6, squint=0.4, grin=0.7), 6), (aim + 2, {**mood("curious", 0.8), "look": (-0.55, -0.35, 1.45)}, 8), (push - 9, {**mood("focus", 1.0), "look": (0, -3, 0.9)}, 6), (push, mood("strain", 1.0), 4),
              (let + 8, {**mood("surprise", 0.9), "look": (0, -2.5, 0.4)}, 5), (sit + 4, mood("joy", 1.0, jaw=0.35), 6)], **m)
    at, yaw = Vector((-0.80, 0.10, 0)), 62.0
    k = act_move([(f0 - 5, {"pel": (0, 0, 0.880), "ch": (6, 0, 0)}), (aim, {"pel": (0, 0.02, 0.86), "ch": (8, 0, 0)}), (little, {"pel": (0, 0.05, 0.74), "pelr": (24, 0, 0), "sp": (12, 0, 0), "ch": (8, 0, 0)}), (push - 6, {"pel": (0, 0.05, 0.76), "pelr": (22, 0, 0), "sp": (10, 0, 0), "ch": (6, 0, 0)}), (push + 8, {"pel": (0, 0.0, 0.885), "pelr": (0, 0, 0), "sp": (0, 0, 0), "ch": (-4, 0, 0)})],
                 right=[(f0, {"flex": 12, "elbow": 28}), (push + 4, {"flex": 20, "elbow": 40}), (push + 16, {"flex": 162, "abd": 18, "elbow": 26, "curl": 0.9})], left=[(f0, {"flex": 4, "abd": 26, "elbow": 74, "inward": 50}), (push + 4, {"flex": 10, "abd": 20, "elbow": 40}), (push + 16, {"flex": 158, "abd": 20, "elbow": 30, "curl": 0.9})], at=at, yaw=yaw, seed=11)
    elbow = lambda g: S.bone("bro", "armR", g) @ moves.J["elR"]
    tap = lambda g: elbow(min(g, push - 6)) + Vector((-0.045, 0.0, 0.055 + 0.075 * (1 - ramp(g, little, little + 7))))
    kr = k["root"]
    k = k.but(**{c: (lambda f, a=a, b=k["drive"][c]: ((1.0, [p * (1 - w) + q * w for p, q in zip(moves.act.flat(b(f)[1]), moves.act.flat(a(f)[1]), strict=True)]) if (w := ramp(f, aim, little - 1) * (1 - ramp(f, push - 5, push + 3))) > 0 else b(f)))
                 for c, a in moves.hand_on(tap, "R", had=(0.10, -1, -0.45), hap=(0.10, -0.35, -1), root=kr, body=k.pose, curl=0.30).items() if c in k["drive"]})
    kayla(S, k, [(f0 - 20, {**mood("calm", smile=0.5), "look": (0.15, -0.2, 0.75)}, 1), (heavy, mood("joy", 0.6), 6), (little - 6, {**mood("focus", 0.5, smile=0.3), "look": (-0.10, -0.25, 0.62)}, 6), (push + 4, {**mood("surprise", 0.6, smile=0.5), "look": (0, -2.2, 0.8)}, 5), (sit, {**mood("joy", 1.0), "look": (0, 0, 0.7)}, 6)])
    S.track("ball", ball)
    S.track("elbow", elbow)
    S.track("bro", lambda g: S.joint("bro", "eyes", g))
    for i, (x, y, kind, ph, ya, look) in enumerate(((1.5, 2.6, "cheer", 0.2, -18, 0), (0.55, 3.2, "clap", 0.6, -6, 1), (-0.5, 3.0, "cheer", 0.85, 8, 2))):
        S.person(f"pal{i}", look=(MATES[look]), extra=True, **moves.extras_cycle(kind, ph, at=(x, y, 0), yaw=ya, size=0.96))
    if S.ghost:
        return
    school(S)
    b = Q.medicine_ball(color=(0.05, 0.10, 0.17))
    S.move(b.root, lambda g: Matrix.Translation(ball(g)) @ turn(x=-150 * max(0.0, g - let) / 30))
    k_ = Kit().box((1.5, 0.045, 0.004), (0, -1.62, 0.028), col("chalk_line", (0.80, 0.80, 0.76), rough=1.0))
    k_.ob("mark")
    lawn(S, "near_lawn", -2.6, 2.6, -4.2, 2.6, (0, -0.8), density=190, falloff=2.4)
    dust(S, [(sit + i, Vector((0.12 * math.sin(i * 2), 0.26, 0.05)), Vector((0.5 * math.sin(i * 2.4), -0.3, 0.3)), 0.10) for i in range(4)], name="sitdust", color=(0.42, 0.36, 0.26), k=0.35)
    face_light((0.9, -2.6, 1.5), (-0.2, 0, 0.9), 22, 1.1)


# ================================================================ C16
def c16(S):
    """Khẩu pháo đồng đứng 45° giữa vòng; Kayla bước vào, ẩy nó sang bên, kê quả tạ vào cổ, cười."""
    iff, forget, human = S.f("C16", "if"), S.f("C16", "forget"), S.f("C16", "human")
    hit = forget - 2
    m = act_move([(iff - 8, {"pel": (-1.02, 0.12, 0.872), "pelr": (0, 38, 0)}), (hit - 1, {"pel": (-0.52, 0.06, 0.850), "pelr": (4, 34, -5), "ch": (3, 6, 4)}), (hit + 7, {"pel": (-0.24, 0.03, 0.862), "pelr": (3, 22, -6), "ch": (0, 2, 4)}), (human, {"pel": (-0.06, 0.0, 0.874), "pelr": (0, 4, 0), "ch": (-2, 0, 0)})],
                 left=[(iff - 8, {"flex": 20, "elbow": 40}), (hit - 1, {"flex": 48, "abd": 40, "elbow": 38, "curl": 0.15}), (hit + 7, {"flex": 58, "abd": 58, "elbow": 14, "curl": 0.12}), (human + 6, {"flex": 34, "abd": 44, "elbow": 40})],
                 start={"R": (-1.16, 0.18, 30), "L": (-0.92, 0.10, 30)}, steps=[(iff - 6, iff + 2, "L", -0.42, 0.02, 24, 0.08), (iff + 3, iff + 11, "R", -0.62, 0.16, 14, 0.07), (hit + 1, hit + 9, "L", 0.06, -0.02, 4, 0.07), (hit + 9, hit + 17, "R", -0.17, 0.05, 0, 0.06)], seed=9)
    m = tuck(m, lambda g: ramp(g, forget + 2, human + 1), low=(-0.30, -0.36, 1.03))
    kayla(S, m, [(iff - 20, {**mood("curious", 0.6, smile=0.4), "look": (0.0, -0.4, 0.75)}, 1), (hit + 8, {**mood("calm", smile=0.7), "look": (0.15, -3, 1.55)}, 7), (human - 3, {**mood("joy", 1.0, grin=0.5), "look": (0.12, -3, 1.52)}, 7)])
    crew(S)
    if S.ghost:
        return
    school(S)
    iron(S, m.ball)
    gun = Q.cannon(elevation=45.0)
    k = 0.60
    go = along([(hit, 0.0), (hit + 13, 0.86), (hit + 22, 1.0)])
    S.move(gun.root, lambda g: Matrix.Translation((1.42 * go(g), 0.12 + 0.55 * go(g), 0.006)) @ turn(z=-58 * go(g)) @ turn(x=0.8 * math.sin((g - hit) * 0.9) * ramp(g, hit, hit + 2) * (1 - ramp(g, hit + 6, hit + 20))) @ Matrix.Scale(k, 4), scale=True)
    face_light((1.1, -2.9, 1.9), (-0.1, 0, 1.3), 24, 1.0)


STAGES = {"c08": c08, "c10a": c10a, "c10b": c10b, "c12a": slope(30.0, 0.42, 12), "c12b": slope(50.0, 0.42, 32), "c12c": slope(70.0, 0.42, 53), "c12fly": c12fly, "c12hang": slope(70.0, 0.055, 92), "c13aim": c13aim, "c13": c13, "c15": c15, "c16": c16}
