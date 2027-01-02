"""Các cảnh trên bãi triều của phim `quicksand`."""
import math

import beats
import belly_water as BW
import bpy
import events
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import props_sport as PS
import quicksand_kit as K
import real
from mathutils import Matrix, Vector


# ================================================================ C01, C02: lún tới đùi, tới thắt lưng thì nổi
def sink(S):
    a, b, go, sand, stop = S.f("C01", 0), S.f("C01", 1.0), S.f("C01", "sinking"), S.f("C01", "quicksand"), S.f("C01", "stop")
    waist, flo = S.f("C02", "waist"), S.f("C02", "float")
    fall = K.drops((a, 0.44, 1), (go, 0.55, 16), (sand, 0.64, 18), (stop - 6, 0.70, 20), (b + 4, 0.84, 18), (waist - 6, K.WAIST + 0.035, 20))
    bob = lambda g: 0.0 if g < waist + 6 else 0.026 * beats.ease((g - waist - 6) / 14) * math.sin((g - waist - 6) * 0.155)  # noqa: E731
    depth = lambda g: fall(g) - bob(g) - 0.035 * beats.ease((g - waist - 10) / 24)  # noqa: E731
    m = K.stuck(depth)
    S.track("man", lambda g: Vector((0, 0, 1.32 - depth(g))))
    S.track("line", lambda _g: Vector((0, -0.10, 0.06)))
    S.person("man", look=K.MAN, seed=3, keys=[(a, {"look": (0.1, -1.2, 0.55), **moves.mood("panic", 0.85)}, 4), (sand, {"look": (0.3, -5, 1.5), **moves.mood("fear", 0.9)}, 10), (waist, {"look": (0, -0.9, 0.9), **moves.mood("surprise", 0.9)}, 8),
                                               (flo + 4, {"look": (0.2, -4, 1.45), **moves.mood("relief", 0.8)}, 14)], **m)
    if S.ghost:
        return
    K.flats(S, wave=K.jelly([(go, 1.0), (sand, 0.9), (stop - 6, 0.6), (b + 4, 1.0), (waist - 6, 0.9), (flo, 0.4)], bob=bob))
    K.soaked(S, depth)
    K.face_light((0, 0, 0.75))
    P.soft((-2.2, 1.6, 1.9), (0, 0, 0.8), 40, (1.0, 0.72, 0.46), 1.2)
    joins.sweep(S, K.lens_sand("join_C02out", 2, expo=S.exposure), "C02", "out", path=(0.118, 0.0), spin=0.0, way=(0, 1), span=4)      # mặt cát dâng kín ống kính
    real.mood(bpy.context.scene, Vector((0, 0, 0.75)), world=0.8)


# ================================================================ C11: nhấp nhô như nút bấc quanh thắt lưng
def floating(S):
    a, bob, stop = S.f("C11", 0), S.f("C11", "bob"), S.f("C11", "stop")
    swing = lambda g: 0.055 * math.sin((g - a) * 0.21) * (1 - 0.85 * beats.ease((g - stop) / 26))  # noqa: E731  — cùng nhịp với nút bấc
    depth = lambda g: K.WAIST - 0.01 - swing(g)  # noqa: E731
    m = K.stuck(depth, seed=5, lively=0.7)
    S.track("man", lambda g: Vector((0, 0, 1.32 - depth(g))))
    S.person("man", look=K.MAN, seed=3, keys=[(a, {"look": (0.1, -1.1, 0.95), **moves.mood("surprise", 0.7)}, 4), (bob + 6, {"look": (0.3, -4, 1.45), **moves.mood("relief", 0.8)}, 12), (stop, {"look": (0.1, -3, 1.5), **moves.mood("relief", 1.0)}, 12)], **m)
    if S.ghost:
        return
    K.flats(S, wave=K.jelly([(a + 30 * i, 0.45) for i in range(5)], bob=swing))
    K.soaked(S, lambda _g: K.WAIST)
    K.face_light((0, 0, 0.45))
    real.mood(bpy.context.scene, Vector((0, 0, 0.5)), world=0.8)


# ================================================================ C13: cố rút một chân, cát không nhả
def trap(S):
    a, now, rtrap, hit = S.f("C13", 0), S.f("C13", "now"), S.f("C13", "real"), S.f("C13", "trap")
    pull = beats.stroke(rtrap, up=12, hold=9, down=9, wind=0.15, over=0.0)
    again = beats.stroke(hit + 6, up=11, hold=14, down=12, wind=0.10)
    heave = lambda g: pull(g) + 0.8 * again(g)  # noqa: E731
    depth = lambda g: K.WAIST - 0.02 - 0.030 * heave(g)  # noqa: E731
    m = K.stuck(depth, seed=8, lively=0.5, tilt=lambda g: 4 + 13 * heave(g), reach=0.46, high=1.10)
    m = m.plus({"+pelr": lambda g: (1.0, (0, 5 * heave(g), 9 * heave(g))), "+ch": lambda g: (1.0, (0, 6 * heave(g), 14 * heave(g)))})
    S.track("man", lambda g: Vector((0, -0.10 * heave(g), 1.32 - depth(g))))
    S.person("man", look=K.MAN, seed=3, keys=[(a, {"look": (0.1, -0.8, 0.95), **moves.mood("focus", 0.8)}, 4), (now, {"look": (0, -0.7, 0.9), **moves.mood("strain", 0.9)}, 10), (hit, {"look": (0.1, -2.5, 1.35), **moves.mood("fear", 0.9)}, 9)], **m)
    if S.ghost:
        return
    K.flats(S, wave=K.jelly([(rtrap, 0.5), (hit + 6, 0.5)], bob=lambda g: 0.03 * heave(g)))
    K.soaked(S, lambda _g: K.WAIST + 0.02)
    K.face_light((0, 0, 0.45))
    joins.sweep(S, joins.sheet("join_jacket_in", K.ember("join_jacket", expo=S.exposure), rough=0.012, seed=6), "C13", "in", spin=0.3, span=4)      # hạt đỏ trong phòng đo thành áo khoác cam
    K.dive(S, "C13", "out", 3)
    real.mood(bpy.context.scene, Vector((0, 0, 0.45)), world=0.8)


# ================================================================ C16: hai người bạn kéo dây, người mắc kẹt đau, ra hiệu dừng
def drag(S):
    a, go, out, hurt = S.f("C16", 0), S.f("C16", "friends"), S.f("C16", "drag"), S.f("C16", "hurt")
    tug = lambda g: 0.05 * beats.ease((g - go) / 14) + 0.07 * beats.ease((g - out) / 12) - 0.10 * beats.ease((g - hurt - 5) / 16)  # noqa: E731
    lean = lambda g: 3 + 130 * max(0.0, tug(g))  # noqa: E731
    depth = lambda g: K.WAIST - 0.02 - 0.12 * max(0.0, tug(g))  # noqa: E731
    m = K.stuck(depth, seed=6, lively=0.35, tilt=lean, reach=0.44, high=1.18)
    stop = beats.stroke(hurt + 2, up=10, hold=40, down=12, wind=0.05)
    root = m["root"]
    m = m.but("R", **moves.hand_on(lambda g: root(g) @ Vector((-0.30, -0.50, 1.52)), "R", had=(0, -0.15, 1), hap=(0, -1, 0), root=root, body=m.pose, curl=0.05, hold=False, w=stop))
    S.track("man", lambda g: Vector((0, -0.25 * max(0.0, tug(g)) * 3, 1.32 - depth(g))))
    S.person("man", look=K.MAN, seed=3, keys=[(a, {"look": (0.3, -3, 1.2), **moves.mood("focus", 0.5)}, 4), (out, {"look": (0.2, -2.0, 0.9), **moves.mood("pain", 0.9)}, 8), (hurt + 4, {"look": (0.5, -3, 1.45), **moves.mood("pain", 0.6)}, 8)], **m)
    crew = []
    for who, look, at, yaw, ph in (("ana", K.ANA, (0.40, -1.90, 0), 180 + 9, 0.0), ("ben", K.BEN, (0.60, -2.84, 0), 180 + 11, 0.45)):
        t = moves.tug(tug, a - 20, S.f("C16", 1.0) + 20, at=at, yaw=yaw, phase=ph, look=(0, -3, 0.75), z=0.97 if who == "ana" else 1.04)
        size = 0.94 if who == "ana" else 1.0
        S.person(who, look=look, seed=4 if who == "ana" else 9, keys=[(a, moves.mood("strain", 0.8), 4), (hurt + 8, moves.mood("worry", 0.9), 10)], **t)
        crew.append((t, size))
    S.track("rope", lambda g: crew[0][0].rope(g)[0])
    S.track("pair", lambda _g: Vector((0.5, -2.3, 0.95)))
    if S.ghost:
        return
    K.flats(S, hour="red", near=1.5, wave=K.jelly([(go, 0.4), (out, 0.6), (hurt + 6, 0.5)]))
    K.soaked(S, lambda _g: K.WAIST + 0.02)
    chest = lambda g: root(g) @ Vector((0.0, -0.17, 1.27))  # noqa: E731

    def line(g):
        pts, slack = [], 0.16 * beats.ease((g - hurt - 5) / 14)
        ends = [chest(g), *crew[0][0].rope(g), *crew[1][0].rope(g)]
        ends.append(ends[-1] + Vector((0.10, -0.55, -0.60)))
        for p, q in zip(ends[:-1], ends[1:], strict=True):
            sag = slack * min(1.0, (q - p).length / 1.2)
            pts += [p.lerp(q, u / 8) - Vector((0, 0, sag * 4 * (u / 8) * (1 - u / 8))) for u in range(8)]
        return [*pts, ends[-1]]
    PS.rope(S, line, r=0.010, color=(0.55, 0.30, 0.10), name="rescue_rope")
    PS.rope(S, lambda g: [root(g) @ Vector((0.205 * math.sin(t), 0.02 - 0.175 * math.cos(t), 1.27 + 0.02 * math.cos(t))) for t in np.linspace(0, math.tau, 40)], r=0.010, color=(0.55, 0.30, 0.10), name="rescue_loop")
    K.face_light((0, 0, 0.45), 40)
    P.soft((2.6, -4.2, 2.2), (0.5, -2.7, 1.1), 50, (1.0, 0.80, 0.60), 1.6)
    K.dive(S, "C16", "out", 4)
    real.mood(bpy.context.scene, Vector((0, 0, 0.45)), world=0.8)


# ================================================================ C18, C19: ngả lưng, chân trồi lên, lên được tấm ván; triều đang về
def lifted(S):
    a, bit, sand, go = S.f("C18", 0), S.f("C18", "bit"), S.f("C18", "sand"), S.f("C18", "go")
    u = lambda g: beats.ease((g - a + 16) / max(20, go - a + 22))  # noqa: E731
    root = lambda g: Matrix.Translation((0, 0.12 * u(g), 0.06 + 0.06 * u(g))) @ Matrix.Rotation(-math.radians(8 + 77 * u(g)), 4, "X") @ Matrix.Translation((0, 0, -K.WAIST + 0.03))  # noqa: E731
    wig = lambda g, x: 7 * math.sin(g * 0.42 + x) * (1 - u(g))  # noqa: E731
    m = moves.stand("relaxed", seed=3, arms=False, look=(0, -3, 2.2)).plus({"+pelr": lambda g: (1.0, (0, 0, wig(g, 0)))})
    m["root"] = root
    for k, x in (("R", -1), ("L", 1)):
        m = m.but(k, **moves.hand_on(lambda g, x=x: root(g) @ Vector((x * (0.56 + 0.03 * math.sin(g * 0.2)), 0.03, 1.15)), k, had=(x, 0.0, -0.1), hap=(0, 1, 0.1), root=root, body=m.pose, curl=0.12, hold=False, out=0.5))
    S.track("man", lambda g: root(g) @ Vector((0, 0, 1.30)))
    S.track("shins", lambda g: root(g) @ Vector((0, -0.05, 0.35)))
    S.person("man", look={**K.MAN, "backpack": None, "change": "tháo ba lô khi nằm lên tấm ván thoát khỏi cát"}, seed=3, keys=[(a, {"look": (0, -2, 2.2), **moves.mood("strain", 0.5)}, 4), (sand, {"look": (0, -1.2, 2.4), **moves.mood("relief", 1.0)}, 14)], **m)
    for who, look, x, yaw in (("ana", K.ANA, -0.60, 48), ("ben", K.BEN, 0.62, -48)):
        k = moves.stand("curious", pose="KNEEL", at=(x, 0.92, 0.0), yaw=yaw, seed=4 if x < 0 else 9, look=(0, -0.6, 0.3)).plus({"+pelr": lambda _g: (1.0, (24, 0, 0)), "+sp": lambda _g: (1.0, (15, 0, 0)), "+ch": lambda _g: (1.0, (10, 0, 0))})
        q = "R" if x > 0 else "L"
        k = k.but(q, **moves.hand_on(lambda g, x=x: root(g) @ Vector((0.22 * (1 if x > 0 else -1), 0.02, 1.43)), q, had=(0, -0.8, -0.6), hap=(0, 0.3, -1), root=k["root"], body=k.pose, curl=0.5))
        S.person(who, look=look, seed=4 if x < 0 else 9, keys=[(a, moves.mood("focus", 0.7), 4), (go, moves.mood("relief", 0.9), 12)], **k)
    if S.ghost:
        return
    K.flats(S, hour="violet", near=1.6, wave=K.jelly([(bit, 0.5), (sand, 0.6), (go, 0.5)], body=0.25))
    K.soaked(S, lambda _g: K.WAIST + 0.02)
    Q.Kit().box((0.46, 1.9, 0.035), (0, 1.16, 0.012), P.planks("rescue_board", (0.20, 0.125, 0.065), (0.40, 0.27, 0.15), 0.15, 1.9), 0.006).ob("rescue_board")
    K.face_light((0, 0.9, 0.3), 46)
    joins.gust(S, "C18", "in", K.froth(S.exposure), seed=7, way=(0, 1), size=(0.003, 0.011))
    joins.sweep(S, K.plank("join_board_out", expo=S.exposure), "C18", "out", path=(0.135, 0.0), spin=0.2, span=4)                        # tấm ván kéo ngang qua ống kính
    real.mood(bpy.context.scene, Vector((0, 0.9, 0.3)), world=0.8)


def tide_sheet(S, edge, name="tide_water"):
    """Lớp nước triều mỏng bò vào bãi: edge(khung) = y của mép nước; mép lượn theo gợn cát, viền bọt."""
    xs = P.spread(4.0, 0.07, 60, 1.12)
    ys = np.concatenate([np.linspace(-2.4, 5, 120), 5 + np.geomspace(0.2, 80, 26)])
    line = lambda X, g: edge(g) + 0.55 * (P.fbm(X * 0.35, X * 0 + 2.0, 21, 4) - 0.5) + 0.05 * np.sin(X * 2.1 + g * 0.05)  # noqa: E731

    def h(X, Y, g):
        d = Y - line(X, g)
        return np.where(d > 0, 0.004 + 0.018 * (1 - np.exp(-d / 0.25)) + 0.008 * np.exp(-((d - 0.10) / 0.06) ** 2) + 0.004 * np.sin(Y * 7 - g * 0.22 + X) * np.clip(d, 0, 1), -0.05)
    BW.pond(S, name, xs, ys, h, Q.grain("tide_sheet", (0.050, 0.060, 0.060), (0.085, 0.090, 0.085), scale=1.2, axis=(0.5, 2, 1), bump=0.25, dist=0.01, rough=0.05))
    k, rnd = Q.Kit(), np.random.default_rng(5)
    fm = Q.col("foam", (0.78, 0.79, 0.78), rough=0.6)
    x = rnd.uniform(-9, 9, 5200)
    y = 0.55 * (P.fbm(x * 0.35, x * 0 + 2.0, 21, 4) - 0.5) + np.abs(rnd.normal(size=5200)) * 0.040
    for px, py, r in zip(x, y, 0.0016 + 0.0050 * rnd.uniform(0, 1, 5200) ** 3, strict=True):
        k.ball((px, py, 0.008), r, fm, 5, (1.5, 1.2, 0.45))
    S.move(k.ob("tide_foam"), lambda g: Vector((0, edge(g), 0)))


def incoming(S):
    """C19: ba người còn ngồi thở trên ván, sau lưng họ vệt nước bạc bò vào."""
    a, sea = S.f("C19", 0), S.f("C19", "sea")
    edge = lambda g: 4.9 - 2.5 * beats.ease((g - a) / max(30, sea - a + 40)) - 0.12 * math.sin((g - a) * 0.10)  # noqa: E731
    S.track("edge", lambda g: Vector((0.3, edge(g), 0.02)))
    for who, look, at, yaw, seed in (("man", {**K.MAN, "backpack": None, "change": "tháo ba lô khi ngồi trên tấm ván"}, (0.0, -0.1, 0), 12, 3), ("ana", K.ANA, (-0.85, 0.25, 0), 38, 4), ("ben", K.BEN, (0.90, 0.30, 0), -30, 9)):
        k = moves.stand("tired" if who == "man" else "curious", pose="KNEEL", at=at, yaw=yaw, seed=seed, look=(0, -2, 1.0))
        back = (0.6 if who != "ben" else -1.6, 3.0, 1.1)
        keys = [(a, moves.mood("relief", 0.9), 4)]
        if who == "ben":
            keys.append((S.f("C19", "because"), {"look": back, **moves.mood("fear", 0.6)}, 14))
        S.person(who, look=look, seed=seed, keys=keys, **k)
    S.track("man", lambda _g: Vector((0, -0.1, 1.0)))
    if S.ghost:
        return
    K.flats(S, hour="blue", hole=False)
    tide_sheet(S, edge)
    K.soaked(S, lambda _g: K.WAIST)
    K.face_light((0, 0, 1.0), 50)
    joins.sweep(S, K.plank("join_board_in", expo=S.exposure), "C19", "in", path=(0.135, 0.0), spin=0.2, span=4)
    joins.sweep(S, K.tongue("join_tide_out", expo=S.exposure), "C19", "out", path=(0.125, 0.0), spin=0.15, span=4)                         # lưỡi triều quét ngang
    real.mood(bpy.context.scene, Vector((0, -0.1, 1.05)), world=0.8)


# ================================================================ C20: cái hố hình người, nước triều tràn vào lấp kín; khung cuối về lại khung đầu
def hole(S):
    a, cant, tide, can = S.f("C20", 0), S.f("C20", "swallow"), S.f("C20", "tide"), S.f("C20", 1.0)
    edge = lambda g: 1.5 - 2.3 * beats.ease((g - a) / max(30, tide - a + 26))  # noqa: E731
    fill = lambda g: beats.ease((g - tide + 20) / 20)  # noqa: E731
    S.track("hole", lambda _g: Vector((0, 0, 0)))
    S.track("edge", lambda g: Vector((0, edge(g), 0.02)))
    for who, look, at, yaw, seed in (("man", K.MAN, (-0.75, -5.6, 0), 180, 3), ("ana", K.ANA, (-0.02, -5.9, 0), 172, 4), ("ben", K.BEN, (-1.50, -5.9, 0), 187, 9)):
        m = moves.stand("tired", pose="STAND_RELAXED", at=at, yaw=yaw, seed=seed) if who == "man" else moves.real("idle2" if who == "ana" else "idle", a - 30, at=at, yaw=yaw, head=False)
        S.person(who, look=look, seed=seed, keys=[(a, {"look": (0, -6.5, 0.1), **moves.mood("fear", 0.3)}, 4)], **m)
    if S.ghost:
        return

    K.soaked(S, lambda _g: K.WAIST)

    def pit(X, Y, g):
        legs = np.minimum(np.hypot((X - 0.11) / 0.13, Y / 0.16), np.hypot((X + 0.11) / 0.13, Y / 0.16))
        r = np.hypot(X, Y)
        d = -0.34 * np.clip(1.25 - legs, 0, 1) ** 0.5 * (1 - 0.96 * fill(g)) - 0.05 * np.clip(1 - r / 0.42, 0, 1) * (1 - fill(g))
        return d + 0.022 * np.exp(-((r - 0.42) / 0.10) ** 2) * (1 - fill(g))
    K.flats(S, hour="blue", near=1.5, wave=pit)
    tide_sheet(S, edge)
    P.soft((1.6, -3.6, 2.6), (0, -6.5, 1.2), 42, (1.0, 0.84, 0.66), 2.0)
    ev = events.happen(S, "splash", tide, Vector((0, 0.1, 0.02)), 0.5)
    events.puff(S, "tide_drops", ev, (0.55, 0.55, 0.52), n=160, r=(0.0006, 0.003), wide=0.16, up=0.9, floor=0.0)
    del cant, can
    joins.sweep(S, K.tongue("join_tide_in", expo=S.exposure), "C20", "in", path=(0.125, 0.0), spin=0.15, span=4)
    real.mood(bpy.context.scene, Vector((-0.75, -5.6, 1.5)), world=0.8)


def again(S):
    """C20, khung cuối: đúng bãi cát, đúng chỗ, đúng dáng của khung đầu C01: một người khác vừa bước vào."""
    end = S.f("C20", 1.0)
    first = S.f("C01", 0)
    depth = lambda g: 0.44 - 0.16 * (1 - beats.ease((g - end + 26) / 24))  # noqa: E731
    m = K.stuck(depth)
    shift = end - first                                                            # dáng tay, dáng chao khớp khung đầu
    m = moves.Move(m["base"], {k: (lambda g, fn=fn: fn(g - shift)) for k, fn in m["drive"].items()}, m["root"])
    S.track("man", lambda g: Vector((0, 0, 1.32 - depth(g))))
    S.person("man", look=K.MAN, seed=3, keys=[(S.f("C20", "tide"), {"look": (0.1, -1.2, 0.55), **moves.mood("surprise", 0.5)}, 4), (end - 8, {"look": (0.1, -1.2, 0.55), **moves.mood("panic", 0.85)}, 8)], **m)
    if S.ghost:
        return
    K.flats(S, wave=K.jelly([(end - 26, 0.8)]))
    K.soaked(S, depth)
    K.face_light((0, 0, 0.75))
    P.soft((-2.2, 1.6, 1.9), (0, 0, 0.8), 40, (1.0, 0.72, 0.46), 1.2)
    real.mood(bpy.context.scene, Vector((0, 0, 0.75)), world=0.8)


STAGES = {"sink": sink, "floating": floating, "trap": trap, "drag": drag, "lifted": lifted, "incoming": incoming, "hole": hole, "again": again}
