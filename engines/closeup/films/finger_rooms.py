"""Các phòng của phim `finger`: bàn gỗ cạnh cửa sổ (C01, C04, C13, C14), quán cà phê (C02, C03), phòng tập đàn (C11, C12)."""
import math

import beats
import bpy
import elbow_kit as EK
import events
import finger_kit as K
import joins
import moves
import numpy as np
import places_in as places
import places_kit as P
import props as Q
import props_home as PH
import real
from mathutils import Matrix, Vector

AT = Vector((-1.15, -0.85, 0.0))                                                   # chỗ người ngồi trong bếp: cửa sổ lớn ở ngay bên tay phải (−x)
HAND = Vector((-0.13, -0.335, 0.0))


def _bump(g, f, up=5, hold=3, down=6):
    """Một cái nhấc rồi hạ: 0 → 1 → 0."""
    return beats.ease((g - f) / up) * (1 - beats.ease((g - f - up - hold) / down))


def table(S):
    """Bàn tay thử trò ngón áp út: gồng mà không nhấc (C01, C04), thả ngón giữa ra thì nhấc được (C13), gõ nhịp rồi gập lại như đầu phim (C14)."""
    go, rises, c14, end = S.f("C13", "middle"), S.f("C13", "rises"), S.f("C14", 0), S.f("C14", 1.0)
    late = S.f("C13", 0) - 2
    tries = [S.f("C01", "finger") - 2, S.f("C01", "stuck") - 1, S.f("C01", "wrong") - 4, S.f("C04", "whats"), S.f("C04", "holding")]
    strain = lambda g: 0.0 if g > late else max(_bump(g, f, 5, 13, 8) for f in tries)  # noqa: E731
    open_ = lambda g: beats.ease((g - go) / 20) * (1 - beats.ease((g - end + 22) / 18)) if g > late else 0.0  # noqa: E731
    arc = lambda g: math.sin(math.pi * open_(g))  # noqa: E731
    drum = [S.f("C14", w) for w in ("time", "hand", "holding")]
    order = {4: 0, 3: 4, 2: 8, 1: 12}

    def tap(k):
        def u(g):
            if k == 3 and late < g < c14:
                return beats.ease((g - rises + 7) / 12) * (1 - beats.ease((g - c14 + 9) / 8))
            return max((0.62 * _bump(g, f + order[k] - 6, 5, 0, 4) for f in drum), default=0.0) if g >= c14 else 0.0
        return u

    def base(land):
        bent, flat = land(K.FOLD), land(K.FLAT)
        return lambda g: bent + (flat - bent) * open_(g)
    m = K.sit(3, at=tuple(AT), wrist=lambda g: 0.016 * arc(g) + 0.0015 * strain(g))
    mood = moves.mood
    eyes = tuple(AT + HAND + Vector((0.0, -0.13, K.TOP)))
    keys = [(S.f("C01", 0), {"look": eyes, **mood("curious", 0.8)}, 4), (S.f("C01", "nothings"), {"look": eyes, **mood("doubt", 0.8)}, 8),
            (late, {"look": eyes, **mood("focus", 0.7)}, 4), (rises, {"look": eyes, **mood("surprise", 0.7)}, 7), (c14 + 10, {"look": eyes, **mood("joy", 0.7)}, 12)]
    K.person(S, "mara", K.MARA, m, seed=3, keys=keys, base=base, rows={k: tap(k) for k in (1, 3, 4)}, strain=strain)
    at = AT + HAND + Vector((0, 0, K.TOP))
    S.track("hand", lambda _g: at + Vector((0.0, -0.10, 0.025)))
    S.track("knuckles", lambda _g: at + Vector((0.018, -0.088, 0.040)))
    S.track("wrist", lambda _g: at + Vector((0.0, 0.010, 0.034)))
    S.track("face", lambda g: S.joint("mara", "head", g))
    for f in (S.f("C01", "stuck") - 1,):
        events.happen(S, "grab", f, at + Vector((0.03, -0.17, 0)), 0.5).skip("surface", "đầu ngón dính yên trên gỗ, chính là ý của câu").done.add("body")      # ngón áp út gồng run (strain)
    if S.ghost:
        return
    places.kitchen(S, time="morning", season="spring", table=False)
    K.table(1.35, 0.78, name="table").location = (AT.x + 0.05, AT.y, 0)
    cup = PH.cup(S, color=(0.74, 0.70, 0.62))
    cup.matrix_world = Matrix.Translation((AT.x + 0.24, AT.y - 0.62, K.TOP)) @ Matrix.Rotation(-0.7, 4, "Z")
    P.soft((AT.x - 1.1, AT.y - 1.3, 1.75), tuple(at), 5.0, (1.0, 0.89, 0.74), 0.45)      # nắng cửa sổ xiên ngang mu tay: gân và khớp nổi khối
    P.soft((AT.x + 1.3, AT.y - 1.2, 1.5), tuple(at + Vector((0, 0.1, 0.3))), 1.4, (0.74, 0.85, 1.0), 1.2)
    joins.sweep(S, K.lens_hand("join_hand_in"), "C13", "in", far=0.055, path=(0.16, -0.02), spin=0.5)
    real.mood(bpy.context.scene, S.joint("mara", "head", S.film[0]))


# ================================================================ C02, C03: quán cà phê chiều tối, người xem thử theo
CAFE = Vector((-0.13, -0.335, 0.0))


def cafe(S):
    """Theo gập ngón giữa xuống, đặt tay úp, rồi lần lượt nhấc ngón cái, trỏ, út; tới ngón áp út thì chịu."""
    f = S.f
    a, folds, lay = f("C02", 0), f("C02", "fold"), f("C02", "lay")
    up = lambda at, hold: beats.stroke(at - 4, up=7, hold=hold, down=9, wind=0.05, over=0.05)  # noqa: E731
    lifts = {0: up(f("C03", "thumb"), 12), 1: up(f("C03", "index"), 12), 4: up(f("C03", "pinky"), 16)}
    tries = [f("C03", "ring") - 2, f("C03", "budge") - 6]
    strain = lambda g: max(_bump(g, q, 5, 20, 9) for q in tries)  # noqa: E731
    high = lambda g: 0.085 * (1 - beats.ease((g - lay + 2) / 16))  # noqa: E731
    shut = lambda g: beats.ease((g - folds + 3) / 16)  # noqa: E731

    def base(land):
        down, flat = land(K.FOLD), land(K.FLAT)
        loose = np.array(EK.REST, float) * 0.6
        return lambda g: (loose + (flat - loose) * 0.5) * (1 - shut(g)) + (down * 1.0 if high(g) < 0.02 else down * 0.9 + loose * 0.1) * shut(g)
    m = K.sit(9, hand=(CAFE.x, CAFE.y), wrist=lambda g: high(g) + 0.011 + 0.0015 * strain(g))
    at = CAFE + Vector((0, 0, K.TOP))
    eyes, mood = tuple(at + Vector((0, -0.13, 0))), moves.mood
    K.person(S, "theo", K.THEO, m, seed=9, base=base, rows=lifts, strain=strain, keys=[(a, {"look": eyes, **mood("curious", 0.9)}, 4), (f("C03", "thumb"), {"look": eyes, **mood("joy", 0.5)}, 8), (tries[0] + 6, {"look": eyes, **mood("surprise", 0.7)}, 8), (tries[1] + 4, {"look": eyes, **mood("doubt", 0.9)}, 10)])
    S.track("hand", lambda g: at + Vector((0.0, -0.10, 0.025 + high(g))))
    S.track("ring", lambda _g: at + Vector((-0.005, -0.15, 0.015)))
    S.track("face", lambda g: S.joint("theo", "head", g))
    for i, (x, y, yaw) in enumerate(((1.55, 1.75, -62), (2.45, 2.05, 118))):        # đôi bạn ngồi bàn sau, nói chuyện
        S.person(f"guest{i}", look={"build": ("woman", "man")[i], "skin": ("#d8a583", "#b98260")[i], "hair": "#2a1a10", "top": ("sweater:#a6503a", "shirt:#70808c")[i], "bottom": "jeans:#2c3a55", "shoes": "sneakers:#3a3a3a"}, extra=True, seed=20 + i,
                 keys=[(a, mood("joy", 0.6), 4)], **moves.stand("seated", seed=20 + i, pose=moves.seat_pose(K.SEAT, look=(0, -1.2, 1.15)), at=(x, y, 0), yaw=yaw))
    if S.ghost:
        return
    P.begin(S, far=400.0, exposure=2.0)
    places.outside(S, "city", "evening", 1, (-1, 0))
    brick, teal = P.brick("cafe_brick") if hasattr(P, "brick") else P.plaster("cafe_brick", (0.30, 0.12, 0.07)), P.plaster("cafe_teal", (0.035, 0.105, 0.105))
    places.shell(S, -2.3, 3.4, -3.6, 3.2, 3.0, {"N": teal, "S": teal, "E": brick, "W": teal}, P.planks("cafe_floor", (0.10, 0.060, 0.035), (0.20, 0.13, 0.08)), windows=[("W", -2.2, 2.2, 0.45, 2.6, 3, 1)], ceiling=P.plaster("cafe_ceiling", (0.10, 0.10, 0.095)))
    K.table(0.95, 0.78, name="cafe_table")
    K.table(0.8, 0.7, name="back_table").matrix_world = Matrix.Translation((2.0, 1.9, 0)) @ Matrix.Rotation(1.07, 4, "Z") @ Matrix.Translation((0, 0.58, 0))
    k, wood, brass = Q.Kit(), places.oak("bar_oak", (0.10, 0.050, 0.022), (0.26, 0.14, 0.065), "X", 0.35), Q.col("cafe_brass", (0.60, 0.40, 0.16), rough=0.25, metal=1.0)
    k.box((2.7, 0.55, 1.02), (-0.75, 2.75, 0.51), teal, 0.01).box((2.8, 0.66, 0.045), (-0.75, 2.72, 1.045), wood, 0.008)
    rnd = np.random.default_rng(4)
    for z in (1.55, 1.95, 2.35):                                                   # kệ ly tách sau quầy
        k.box((2.6, 0.22, 0.03), (-0.75, 3.05, z), wood, 0.004)
        for i in range(13):
            c = ((0.70, 0.66, 0.58), (0.16, 0.30, 0.30), (0.52, 0.20, 0.10), (0.05, 0.05, 0.05))[int(rnd.integers(4))]
            h = float(rnd.uniform(0.07, 0.17))
            k.lathe([(0, 0), (0.030, 0), (0.038, h), (0.034, h), (0.027, 0.008), (0, 0.008)], Q.col(f"ware{c}", c, rough=0.3, coat=0.5), (-1.95 + 0.20 * i, 3.03, z + 0.016), n=20)
    k.box((0.62, 0.40, 0.42), (-0.2, 2.72, 1.28), Q.col("machine", (0.50, 0.51, 0.52), rough=0.22, metal=1.0), 0.03).box((0.56, 0.06, 0.05), (-0.2, 2.50, 1.30), brass, 0.01)
    for x, y in ((0.28, -0.72), (2.0, 1.9), (-1.3, 2.3), (0.1, 2.3)):
        lit = places.pendant(k, x, y, 1.95, 3.0, (0.035, 0.13, 0.12), 0.17, 9.0)
        del lit
    for x, y, t in ((0.0, 0.0, 0.0), (1.55, 1.75, -62), (2.45, 2.05, 118)):          # ghế gỗ uốn
        mx = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(t), 4, "Z")
        k.box((0.42, 0.41, 0.035), (0, 0.02, K.SEAT - 0.020), wood, 0.012, mx=mx).tube([(-0.19, 0.20, 0.0), (-0.19, 0.22, 0.60), (-0.10, 0.26, 0.86), (0.10, 0.26, 0.86), (0.19, 0.22, 0.60), (0.19, 0.20, 0.0)], 0.014, wood, n=12, res=8, mx=mx)
        for s in (-1, 1):
            k.tube([(s * 0.18, -0.15, 0.0), (s * 0.17, -0.14, K.SEAT - 0.03)], 0.014, wood, n=10, mx=mx)
    k.ob("cafe")
    cup = PH.cup(S, color=(0.16, 0.34, 0.34))
    cup.matrix_world = Matrix.Translation((0.25, -0.50, K.TOP)) @ Matrix.Rotation(0.6, 4, "Z")
    P.soft((-1.1, -1.5, 1.75), tuple(at), 6.0, (1.0, 0.76, 0.48), 0.45)
    P.soft((1.4, -1.5, 1.5), tuple(at + Vector((0, 0.1, 0.3))), 2.4, (0.50, 0.66, 1.0), 1.2)
    P.dust(S, (3, 3, 2), 50, (0.012, 0.01, 0.015), (0, -0.3, 1.2), 0.0014, (1.0, 0.82, 0.55), 1.0)
    real.mood(bpy.context.scene, S.joint("theo", "head", a))


# ================================================================ C11, C12: đàn piano lúc chạng vạng; nhìn lên tới não
KEY = 0.0235


def piano(S):
    """Mara tập đàn: ngón trỏ, út gõ gọn, tới áp út thì cả ngón giữa chạy theo; nhìn xuyên đầu thấy bộ não điều khiển cả nhóm."""
    f = S.f
    a, n = f("C11", 0), f("C12", 1.0)
    brain, team = f("C12", "brain"), f("C12", "team")
    notes = [(f("C11", "leash"), 1), (f("C11", "may") + 6, 4), (f("C11", "only"), 1), (f("C11", "hand"), 3), (f("C12", "scientists") + 4, 1), (f("C12", "may"), 4), (f("C12", "move"), 3), (f("C12", "fingers"), 3), (team, 3)]
    hit = lambda g, t, k: max((beats.stroke(t2 - 7, up=6, hold=0, down=5, wind=0.0)(g) if t == "up" else beats.ease((g - t2 + 2) / 3) * (1 - beats.ease((g - t2 - 7) / 6)) for t2, k2 in notes if k2 == k or (k2 == 3 and k in (2, 4))), default=0.0)  # noqa: E731  — gõ áp út thì giữa và út chạy theo
    arch = np.array([(-4, 4, 4, 10), (24, 22, 14, 5), (26, 24, 14, 1), (25, 24, 14, -4), (20, 20, 14, -10)], float)

    def base(land):
        sit = land(arch)
        return lambda g: sit + np.array([[7.0 * hit(g, "down", k) * (k > 0), 0, 0, 0] for k in range(5)])
    m = K.sit(3, lean=6, wrist=lambda g: 0.018 + 0.004 * math.sin((g - a) * 0.10))
    at = CAFE + Vector((0, 0, K.TOP))
    see = {"at": "head", "r": 0.17, "amount": [(S.l("C11", 0), 0.0), (S.l("C12", 0) - 1, 0.0), (S.l("C12", "brain") - 2, 0.95)], "show": ["brain"], "glass": 0.9,
           "brain": [(S.l("C11", 0), 0.2), (S.l("C12", "brain"), 0.4), (S.l("C12", "team"), 1.0)]}
    look = {**K.MARA, "xray": see}
    K.person(S, "mara", look, m, seed=3, base=base, rows={k: (lambda g, k=k: 0.55 * hit(g, "up", k)) for k in (1, 2, 3, 4)},
             keys=[(a, {"look": tuple(at + Vector((0, -0.13, 0))), **moves.mood("focus", 0.7)}, 4), (f("C12", 0), {"look": (0.0, -0.85, 1.05), **moves.mood("focus", 0.8)}, 12)])
    S.track("knuckles", lambda _g: at + Vector((0.018, -0.088, 0.055)))
    S.track("hand", lambda _g: at + Vector((0.0, -0.10, 0.03)))
    S.track("elbow", lambda g: S.bone("mara", "foreR", g) @ moves.act.J["elR"])
    S.track("face", lambda g: S.joint("mara", "head", g))
    if S.ghost:
        return
    P.begin(S, far=400.0, exposure=2.0)
    places.outside(S, "city", "evening", 4, (-1, 0))
    plum = P.plaster("piano_wall", (0.105, 0.060, 0.100))
    places.shell(S, -2.0, 2.4, -2.6, 2.4, 2.8, plum, P.planks("piano_floor", (0.16, 0.095, 0.05), (0.30, 0.19, 0.11)), windows=[("W", -1.9, 0.9, 0.5, 2.4, 2, 1)])
    gloss, felt = Q.col("piano_black", (0.006, 0.006, 0.007), rough=0.10, coat=1.0), Q.fabric("piano_felt", (0.30, 0.015, 0.02), 500)
    ivory, ebony = Q.col("key_ivory", (0.72, 0.69, 0.61), rough=0.22, coat=0.5), Q.col("key_ebony", (0.012, 0.011, 0.011), rough=0.28, coat=0.4)
    k, y0 = Q.Kit(), -0.445                                                       # mép trước của phím: đầu ngón rơi vào giữa phím trắng
    k.box((1.48, 0.29, 0.09), (0.22, y0 - 0.085, K.TOP - 0.075), gloss, 0.006).box((1.48, 0.36, 1.22), (0.22, y0 - 0.33, 0.61), gloss, 0.010).box((1.52, 0.42, 0.035), (0.22, y0 - 0.33, 1.235), gloss, 0.008)
    k.box((1.24, 0.008, 0.012), (0.22, y0 - 0.152, K.TOP + 0.004), felt, 0.002)
    for s in (-1, 1):
        k.box((0.10, 0.30, 0.15), (0.22 + s * 0.69, y0 - 0.04, K.TOP - 0.02), gloss, 0.02).box((0.07, 0.07, 0.62), (0.22 + s * 0.69, y0 + 0.06, 0.31), gloss, 0.01)
    k.box((0.62, 0.015, 0.03), (0.05, y0 - 0.165, 0.94), gloss, 0.004)
    for x in (-0.09, 0.14):                                           # bản nhạc trên giá
        k.box((0.215, 0.003, 0.29), (x, y0 - 0.158, 1.10), Q.col("score_paper", (0.74, 0.71, 0.63), rough=0.8), 0.001, (-0.14, 0, 0))
        for r in range(6):
            for q in range(5):
                k.box((0.18, 0.0008, 0.0007), (x, y0 - 0.1555 + 0.02 * (0.10 - 0.042 * r) * 7 * 0.14, 1.20 - 0.042 * r - 0.0045 * q), ebony, 0.0, (-0.14, 0, 0))
    k.box((0.44, 0.34, 0.052), (0, 0.02, K.SEAT - 0.049), felt, 0.018)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.035, 0.035, K.SEAT - 0.075), (sx * 0.18, 0.02 + sy * 0.13, (K.SEAT - 0.075) / 2), gloss, 0.004)
    k.ob("piano_body")
    arm_row = {q: K.tip_at(S, "mara", "R", q, K.rest_on(S, "mara", "R", arch, S.film[0])[q], S.film[0]).x for q in (1, 2, 3, 4)}
    x0 = arm_row[3] - KEY * 20
    under = {round((x - x0) / KEY): q for q, x in arm_row.items()}
    for i in range(0, 50):                                                         # 50 phím trắng, phím đen theo nhóm 2 và 3
        x = x0 + KEY * i
        if not -0.42 < x < 0.86:
            continue
        one = Q.Kit().box((KEY - 0.0011, 0.150, 0.022), (x, y0 - 0.075, K.TOP - 0.011), ivory, 0.0014).ob(f"key{i}")
        if i in under:
            S.move(one, lambda g, q=under[i]: Vector((0, 0, -0.0085 * hit(g, "down", q))))
        if (i % 7) not in (2, 6):
            Q.Kit().box((0.0125, 0.095, 0.026), (x + KEY / 2, y0 - 0.1025, K.TOP + 0.001), ebony, 0.0025).ob(f"black{i}")
    P.soft((-1.15, -0.95, 1.65), tuple(at + Vector((0, 0, 0.25))), 9.0, (0.52, 0.66, 1.0), 0.7)
    P.soft((1.0, -0.55, 1.55), tuple(at + Vector((0, 0.1, 0.2))), 4.5, (1.0, 0.62, 0.30), 0.35)
    joins.sweep(S, K.lens_hand("join_hand_out"), "C12", "out", far=0.055, path=(0.16, -0.02), spin=0.5)
    real.mood(bpy.context.scene, S.joint("mara", "head", a))
    del n, brain


STAGES = {"table": table, "cafe": cafe, "piano": piano}
