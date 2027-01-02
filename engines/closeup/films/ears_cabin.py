"""Các sân khấu trong khoang máy bay của phim `ears`: cô gái bịt tai (C01), dọc lối đi (C03), ngáp, kẹo cao su, cho bé bú (C12), chuyến đêm (C14), và hành khách khác ở khung cuối (C15)."""
import math

import beats
import bpy
import ears_join as J
import ears_kit as E
import ears_people as H
import ears_plane as C
import events
import moves
import places_kit as P
import props as Q
import real
from mathutils import Matrix, Vector

START = (-0.56, -0.60, 1.30)                                                       # máy ở khung đầu phim; khung cuối C15 trở về đúng chỗ này
FACE = Vector((0.0, -0.13, 1.22))
AISLE = -0.94


def outside_dusk(S):
    P.begin(S, far=40000.0, exposure=0.10)
    S.near = 0.004
    C.dusk(S)
    C.city(S)
    C.wing(S, flap=24)


def row_set(S, light="dusk", **kw):
    """Hàng ghế đầu lúc chạng vạng, máy bay đang hạ cánh."""
    outside_dusk(S)
    C.cabin(S, light=light, taken=kw.pop("taken", [(0, 0)]), **kw)
    P.soft((0.50, -0.62, 1.30), tuple(FACE), 3.2, (1.0, 0.56, 0.34), 0.30)          # trời chiều qua cửa sổ viền một bên mặt
    P.soft((-1.0, -1.1, 1.85), tuple(FACE), 7.0, (1.0, 0.86, 0.72), 0.45)


# ================================================================ C01
def her_move(f_up):
    m = H.seated(seed=3, look=(0.3, -2.5, 1.10))
    return H.cover(m, f_up)


def row(S):
    f0, ears, still, end = S.f("C01", 0), S.f("C01", "ears"), S.f("C01", "still"), S.f("C01", 1.0)
    m = her_move(ears - 9)
    lo, hi = S.f("C01", "but") + 2, still + 12
    look = {**H.HER, "xray": {"at": "ear", "r": 0.070, "glass": 0.8, "show": [], "amount": [(S.l("C01", "but") + 2, 0), (S.l("C01", "but") + 13, 1), (S.l("C01", "still") + 4, 1), (S.l("C01", "still") + 15, 0)]}}
    S.person("her", look=look, seed=3, keys=[(f0, {"look": (1.2, -1.6, 1.05), **moves.mood("calm")}, 4), (ears - 6, {"look": (-0.2, -2.5, 1.12), **moves.mood("wince", 0.8)}, 9), (still, {"look": (-0.15, -2.5, 1.10), **moves.mood("wince", 0.55)}, 10)], **m)
    S.track("face", lambda g: S.bone("her", "head", g) @ Vector((0, -0.10, 1.50)))
    S.track("ear", E.spot(S, "her", (0, E.MOUTH, 0)))
    E.plunge(S, "her", START, S.f("C01", "but"), end)
    if S.ghost:
        return
    row_set(S)
    E.portal(S, "her", J.HER_SKIN)
    H.ear_map(S, "her", [(lo, 0), (lo + 10, 1), (hi - 8, 1), (hi, 0)])
    real.mood(bpy.context.scene, FACE)


def again(S):
    """C15, đoạn cuối: đúng góc máy đầu phim, một hành khách khác đang bịt tai."""
    end = S.f("C15", 1.0)
    S.person("next", look=H.NEXT, seed=5, keys=[(0, {"look": (0.9, -1.8, 1.08), **moves.mood("calm")}, 1)], **her_move(end - 6))
    S.track("face", lambda g: S.bone("next", "head", g) @ Vector((0, -0.10, 1.50)))
    if S.ghost:
        return
    row_set(S)
    real.mood(bpy.context.scene, FACE)


# ================================================================ C03: ra khỏi tai cô gái, dọc lối đi, vào tai ông già
def gape(f0, period=34, k=0.7):
    """Há hàm rồi ngậm, như người cố làm thông tai."""
    return lambda g: (1.0, k * max(0.0, math.sin((g - f0) / period * math.tau)) ** 1.3)


def _axis_plunge(S, who, dist, f0, f1, *, out=False, name="dive"):
    """Đi thẳng dọc trục ống tai (không quẹo ngang): lùi ra ở C03 rồi lao vào tai ông già thật êm."""
    p_in = E.spot(S, who, E.line(E.JOIN))
    p_to = E.spot(S, who, E.line(-0.9))

    def at(g):
        p0, pt = p_in(g), p_to(g)
        n_out = (p0 - pt).normalized()
        u = min(1.0, max(0.0, (g - f0) / max(1.0, f1 - f0)))
        u = (1.0 - u) if out else u
        far = dist * ((0.002 + 0.998 * (1.0 - u)) ** 1.6)
        return p0 + n_out * far
    S.track(name, at)
    S.track(f"{name}_to", p_to)


def aisle(S):
    f0, why, swap, end = S.f("C03", 0), S.f("C03", "why"), S.f("C03", "ears"), S.f("C03", 1.0)
    her = her_move(f0 - 60)
    man = H.seated(AISLE, 0, seed=8, look=(-0.2, -2.5, 1.15))
    S.person("her", look=H.HER, seed=3, keys=[(f0 - 5, {"look": (-0.2, -2.5, 1.10), **moves.mood("wince", 0.7)}, 2), (why, {"look": (-0.2, -2.5, 1.10), **moves.mood("doubt", 0.8)}, 9), (swap + 18, {"look": (-0.9, -1.6, 1.15), **moves.mood("doubt", 0.8)}, 9)], **her)
    S.person("man", look=H.MAN, seed=8, keys=[(f0, {"look": (0.1, -2.5, 1.12), **moves.mood("calm")}, 4), (why - 4, {**moves.mood("wince", 0.6, jaw=0.65)}, 8), (why + 16, {**moves.mood("doubt", 0.5, jaw=0.0)}, 8)], **man)
    S.track("face", lambda g: S.bone("her", "head", g) @ Vector((0, -0.10, 1.50)))
    S.track("old", lambda g: S.bone("man", "head", g) @ Vector((0, -0.10, 1.50)))
    _axis_plunge(S, "her", 0.46, f0, swap + 2, out=True, name="out")
    _axis_plunge(S, "man", 0.52, swap + 2, end)
    H.crowd(S, [(-0.47, 1), (-0.94, 1), (C.FAR[2], 0), (C.FAR[1], 1), (C.FAR[2], 2), (0.0, 1), (-0.94, 2)],
            act={0: lambda m: H.cover(m, -50, side="R"), 1: lambda m: moves.gesture(m, "face", f0 - 20, 400, "R"), 2: lambda m: H.cover(H.cover(m, -50, side="R"), -50, side="L"), 4: lambda m: H.cover(m, why, side="R")})
    if S.ghost:
        return
    row_set(S, taken=[(0, 0), (AISLE, 0), (C.FAR[2], 0)])
    E.portal(S, "her", J.HER_SKIN, track="out")
    E.portal(S, "man", J.MAN_SKIN)
    P.soft((-1.7, -1.2, 1.9), (AISLE, -0.1, 1.2), 7.0, (1.0, 0.84, 0.70), 0.45)
    real.mood(bpy.context.scene, Vector((AISLE, -0.13, 1.22)))


# ================================================================ C12: ngáp, kẹo cao su, bình sữa
def yawn(S):
    """Lùi ra từ miệng đang ngáp; cô gái chìa thanh kẹo, ông cầm lấy rồi đưa lên miệng."""
    f0, chew, gum_ = S.f("C12", 0), S.f("C12", "chew"), S.f("C12", "gum")
    hit = gum_
    meet = Vector((-0.50, -0.43, 0.97))
    give, take = (lambda g: beats.ease((g - hit + 24) / 20)), (lambda g: beats.stroke(hit, up=13, hold=900, wind=0.05, hard=0.3)(g))
    her, man = H.seated(seed=3, look=(-0.9, -0.8, 1.05), lean=2), H.seated(AISLE, 0, seed=8, look=(0.1, -2.5, 1.15))
    her = her.but(**moves.hand_on(lambda g: meet + Vector((0.10 * (1 - give(g)), 0, -0.10 * (1 - give(g)))), "R", had=(-0.92, -0.30, 0.22), hap=(0.20, 0.55, -0.70), root=her["root"], body=her.pose, curl=0.66, w=lambda g: min(1.0, max(0.0, give(g)))))
    lift = lambda g: beats.ease((g - hit - 7) / 17)  # noqa: E731
    spot = lambda g: meet.lerp(Vector((AISLE + 0.02, -0.30, 1.20)), lift(g)) + Vector((-0.02, -0.02, 0.012)) + Vector((0, -0.09, 0)) * math.sin(math.pi * lift(g))  # noqa: E731
    man = man.but(**moves.hand_on(spot, "L", had=(0.80, -0.50, 0.25), hap=(-0.25, 0.60, -0.75), root=man["root"], body=man.pose, curl=0.66, w=lambda g: min(1.0, max(0.0, take(g)))))
    ev = events.happen(S, "grab", hit, meet, 0.16)
    man = events.struck(man, ev, (0.9, -0.2, 0))                                   # cầm lấy là vai ông nhích theo tay, cô gái hơi bị kéo lại
    her = events.struck(her, ev, (-0.9, 0, 0))
    S.person("her", look=H.HER, seed=3, keys=[(f0, {"look": (-0.94, -0.15, 1.2), **moves.mood("calm")}, 4), (chew - 8, {"look": (-0.7, -0.45, 1.05), **moves.mood("joy", 0.7)}, 10)], **her)
    S.person("man", look=H.MAN, seed=8, keys=[(f0, {"look": (0.0, -2.0, 1.45), **moves.mood("calm", 1.0, jaw=1.0, shut=1.0)}, 1), (chew - 14, {"look": (0.5, -0.5, 1.0), **moves.mood("surprise", 0.5, jaw=0.0, shut=0.0)}, 12), (hit + 8, {"look": (0.5, -0.9, 1.2), **moves.mood("joy", 0.8)}, 10)], **man)
    S.track("old", lambda g: S.bone("man", "head", g) @ Vector((0, -0.10, 1.50)))
    S.track("mouth", lambda g: S.bone("man", "head", g) @ Vector((0, -0.165, 1.447)))
    S.track("gum", lambda _g: meet)
    H.crowd(S, [(-0.94, 1), (C.FAR[2], 1), (0.0, 1)])
    if S.ghost:
        return
    row_set(S, taken=[(0, 0), (AISLE, 0)])
    stick = H.gum()
    palm = lambda who, q, g: S.bone(who, f"hand{q}", g) @ (moves.J[f"ha{q}"] + Vector((0, -0.055, -0.035)))  # noqa: E731

    def at(g):
        u = beats.ease((g - hit) / 5)
        p = palm("her", "R", g).lerp(palm("man", "L", g), u)
        tug = beats.ring(g - hit, 3.2, 7.0) if g > hit else 0.0
        return Matrix.Translation(p) @ Matrix.Rotation(1.45 + 0.45 * tug, 4, "Y") @ Matrix.Rotation(0.4 + 0.30 * tug + 0.5 * u, 4, "X")
    S.move(stick, at)
    ev.done.add("surface")                                                         # thanh kẹo bị giật: lắc rồi xoay theo tay người cầm mới
    P.soft((-0.75, -1.3, 1.5), (AISLE, -0.1, 1.2), 6.0, (1.0, 0.86, 0.74), 0.5)
    real.mood(bpy.context.scene, Vector((AISLE, -0.13, 1.22)))
    J.flesh_sheet(S, "C12", "in")


TILT = Matrix.Translation((0.10, -0.245, 0.765)) @ Matrix.Rotation(math.radians(72), 4, "Y") @ Matrix.Rotation(math.radians(38), 4, "X")      # em bé nằm trong khuỷu tay trái mẹ
CUB = 0.40


def feed(S):
    """Mẹ cho bé bú; máy tiến vào bình sữa tới khi sữa trắng kín khung."""
    f0, drink, end = S.f("C12", "give"), S.f("C12", "drink"), S.f("C12", 1.0)
    base = Matrix.Translation((0.235, -0.215, 0.965)) @ Matrix.Rotation(math.radians(-62), 4, "Y") @ Matrix.Rotation(math.radians(12), 4, "X") @ Matrix.Translation((0, 0.05 * CUB, -1.47 * CUB))
    rock = lambda g: Matrix.Translation((0.004 * math.sin(g * 0.06), 0, 0.005 * math.sin(g * 0.075)))  # noqa: E731
    cub = moves.stand(seed=4, arms=False)
    put = lambda g: rock(g) @ base.copy()  # noqa: E731
    cub = moves.Move(cub["base"], {}, put)
    S.person("baby", look=H.BABY, size=CUB, seed=4, keys=[(f0, {"look": (0.3, -2.0, 1.9), **moves.mood("calm", 1.0, jaw=0.35)}, 2)], **cub)
    suck = lambda g: 0.0016 * math.sin(g * 0.42)  # noqa: E731
    lips = lambda g: S.bone("baby", "head", g) @ Vector((0, -0.158, 1.447))  # noqa: E731
    way = Vector((-0.30, -0.66, 0.69)).normalized()                                  # thân bình chếch lên khỏi miệng bé
    grip = lambda g: lips(g) + way * (0.118 + suck(g))  # noqa: E731
    m = H.seated(seed=12, look=(0.12, -0.42, 1.02), lean=6)
    m = m.but(**moves.hand_on(grip, "R", had=(0.72, -0.55, 0.42), hap=(0.30, 0.62, -0.72), root=m["root"], body=m.pose, curl=0.70))
    m = m.but(**moves.hand_on(lambda g: rock(g) @ Vector((-0.11, -0.330, 0.720)), "L", had=(-0.93, -0.30, -0.10), hap=(-0.10, 0.35, 0.93), root=m["root"], body=m.pose, curl=0.35, hold=False))
    S.person("mum", look=H.MUM, seed=12, keys=[(f0, {"look": (0.14, -0.40, 1.02), **moves.mood("joy", 0.5)}, 4)], **m)
    S.track("baby", lips)
    S.track("milk", grip)
    _ = drink
    H.crowd(S, [(-0.94, 1)])
    if S.ghost:
        return
    row_set(S, taken=[(0, 0)])
    wrap = H.blanket(size=CUB)
    S.move(wrap, put)
    b = H.feeder(0.86)
    turn = (-way).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    S.move(b, lambda g: Matrix.Translation(lips(g) + way * suck(g)) @ turn @ Matrix.Rotation(math.pi, 4, "X"))
    P.soft((-0.9, -1.1, 1.5), (0.1, -0.3, 1.0), 6.0, (1.0, 0.88, 0.76), 0.5)
    real.mood(bpy.context.scene, Vector((0.02, -0.16, 1.20)))
    J.milk(S, "C12", "out")
    _ = end


# ================================================================ C14: chuyến đêm
def night(S):
    """Ông già ngủ há miệng; cô gái lay vai, ông tỉnh dậy nhăn mặt ôm tai."""
    f0, land, wake, sore = S.f("C14", 0), S.f("C14", "landing"), S.f("C14", "wake"), S.f("C14", "sore")
    man = H.seated(AISLE, 0, seed=8, look=(0.35, -2.0, 0.95), lean=-14)
    man = H.cover(man, sore - 12, side="R")
    her = H.seated(seed=3, look=(-0.94, -0.2, 1.15), lean=4)
    sh = lambda g: S.bone("man", "chest", g) @ Vector((0.185, -0.085, 1.325))  # noqa: E731
    tap = beats.stroke(land, up=16, hold=int(max(10, wake - land + 2)), down=18, wind=0.05)
    pat = lambda g: 0.035 * abs(math.sin((g - land) * 0.30)) * (land < g < wake)  # noqa: E731
    her = her.but(**moves.hand_on(lambda g: sh(g) + Vector((0.030, -0.01, 0.045 + pat(g))), "R", had=(-0.90, -0.15, -0.38), hap=(-0.35, 0.10, -0.93), root=her["root"], body=her.pose, curl=0.25, w=lambda g: min(1.0, max(0.0, tap(g)))))
    jog = lambda g: 2.6 * math.sin((g - land) * 0.60) * beats.ease((g - land) / 6) * (1 - beats.ease((g - wake) / 10))  # noqa: E731
    man = man.plus({"+ch": lambda g: (1.0, (0, 0, jog(g)))})
    S.person("man", look=H.MAN, seed=8, keys=[(f0, {"look": (0.45, -1.2, 0.80), **moves.mood("sleepy", 1.0, jaw=0.55, shut=1.0)}, 1), (wake - 3, {"look": (0.3, -1.6, 1.25), **moves.mood("surprise", 0.9, jaw=0.1, shut=0.0)}, 6), (sore - 8, {"look": (-0.1, -1.8, 1.10), **moves.mood("pain", 1.0)}, 9)], **man)
    S.person("her", look=H.HER, seed=3, keys=[(f0, {"look": (-0.94, -0.15, 1.2), **moves.mood("calm")}, 4), (sore, {"look": (-0.94, -0.2, 1.25), **moves.mood("sad", 0.7)}, 10)], **her)
    S.track("mouth", lambda g: S.bone("man", "head", g) @ Vector((0, -0.165, 1.447)))
    S.track("old", lambda g: S.bone("man", "head", g) @ Vector((0, -0.10, 1.50)))
    S.track("sign", lambda _g: Vector((-0.50, 0.02, 1.535)))
    H.crowd(S, [(-0.47, 1), (-0.94, 1), (C.FAR[2], 0), (C.FAR[1], 1)], seed=60)
    if S.ghost:
        return
    P.begin(S, far=40000.0, exposure=0.15)
    S.near = 0.004
    C.dusk(S, nishita=0.004, air=(0.010, 0.014, 0.040), sunny=(0.02, 0.02, 0.05), clouds=0.0, stars=0.6)
    C.city(S, seed=9)
    C.wing(S, flap=24)
    C.cabin(S, light="night", taken=[(0, 0), (AISLE, 0), (C.FAR[2], 0)])
    k = Q.Kit()
    ink = C.sign(k, (0, 0, 0), size=0.085)
    plate = k.ob("seatbelt_sign")
    plate.matrix_world = Matrix.Translation((-0.50, -0.02, 1.515)) @ Matrix.Rotation(math.radians(-20), 4, "X")
    ding = S.f("C14", "through")
    bulb = ink.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
    for g, f in zip(S.film, S.frames, strict=True):                                # đèn báo bật sáng kèm tiếng chuông
        bulb.default_value = 0.2 + 8.0 * beats.ease((g - ding) / 3)
        bulb.keyframe_insert("default_value", frame=f)
    lit = P.soft((-0.50, -0.14, 1.50), tuple(S.tracks["old"](f0)), 1.0, (1.0, 0.66, 0.30), 0.12)
    S.value(lit.data, "energy", lambda g: 2.6 * beats.ease((g - ding) / 3))
    P.soft((-1.30, -0.55, 1.75), (AISLE, -0.12, 1.22), 3.0, (0.50, 0.62, 1.0), 0.35)
    P.soft((-0.35, -0.75, 1.62), (AISLE, -0.12, 1.22), 3.6, (1.0, 0.72, 0.46), 0.20)     # đèn đọc sách của cô gái
    real.mood(bpy.context.scene, Vector((AISLE, -0.13, 1.20)))
    J.flesh_sheet(S, "C14", "in")
    J.lamp(S, "C14", "out")


STAGES = {"row": row, "again": again, "aisle": aisle, "yawn": yawn, "feed": feed, "night": night}
__all__ = ["STAGES", "TILT"]
