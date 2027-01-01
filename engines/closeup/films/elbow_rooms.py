"""Phòng ngủ rạng sáng (C13) và phòng khám (C14) của phim `elbow`."""
import math
from functools import lru_cache

import blanket
import elbow_hand as H
import elbow_kit as K
import moves
import numpy as np
import places
import places_in as PI
import places_kit as P
import rig as R
import twitch_kit as T
from elbow_kit import OPEN, ramp, REST
from mathutils import Matrix, Vector
from moves import mood
from props import col

SEAT = 0.462
BX, BZ = T.BED[0], T.BED[2]
HIP = (BX + 0.02, 1.05, BZ)
DOC = {"build": "man", "skin": "#e0b092", "hair": "#8d857b", "hairdo": "short", "suit": "lab", "bottom": "trousers:#2f3947", "shoes": "sneakers:#cfd2d6", "glasses": "#2b2622"}


def _pose(m, side="R"):
    return lru_cache(None)(lambda g: K.solve(m, g))


# ================================================================ C13: ngủ gập tay dưới gối, dậy tê tay
def bed(S):
    f = lambda w, n=1: S.f("C13", w, n)  # noqa: E731
    a, wake, up, end = f(0.0), f("wake"), f("up"), f(1.0)
    m = moves.Move(T.supine("chest"), {}, T.lying(HIP)).plus(T.breath(0.9), {"+haL": lambda _g: (1.0, (0.0, -0.080, 0.0))})
    under = {"u": (-0.97, 0.12, -0.12), "w": (0.40, 0.15, 0.90), "d": (0.62, 0.08, 0.78), "p": (0.10, -0.98, 0.0)}
    slip = {"u": (-0.90, -0.32, -0.05), "w": (0.30, -0.50, 0.80), "d": (0.20, -0.55, 0.80), "p": (0.55, 0.30, 0.10)}
    rise = {"u": (-0.55, -0.72, -0.42), "w": (0.36, -0.86, 0.36), "d": (0.16, -0.94, 0.28), "p": (0.42, 0.18, 0.88)}
    m = K.arm_keys(m, "R", [(a - 20, under), (wake - 16, under), (wake - 2, slip), (up + 3, rise), (end + 20, rise)])
    t0, t1 = f("to") - 1, end + 4
    shake = lambda g: ramp(g, t0, t0 + 6) * (1 - 0.55 * ramp(g, f("buzz"), t1)) * math.sin((g - t0) * 1.45)  # noqa: E731
    m = m.plus({"+hadR": lambda g: (1.0, (0.60 * shake(g), 0.0, 0.10 * shake(g))), "+hapR": lambda g: (1.0, (0.0, 0.0, 0.45 * shake(g))), "+haR": lambda g: (1.0, (0.012 * shake(g), 0.0, 0.0)),
                "+headr": lambda g: (1.0, (10 * ramp(g, wake - 4, up + 4), 0, 0))})
    pose = _pose(m)
    m = m.but("look", look=lambda g: (ramp(g, wake - 6, wake + 6), m["root"](g).inverted() @ (pose(g)["handR"] @ K.J["haR"])))
    keys = [(a - 30, mood("relief", 0.0, shut=1.2, jaw=0.06), 0), (wake - 8, mood("sleepy", 0.9), 9), (t0, mood("worry", 0.55, squint=0.35), 9), (f("same"), mood("disgust", 0.42, brow=0.5), 9)]
    S.person("juno", look={**K.JUNO, "tuck": 0.036, "shoes": "bare"}, keys=keys, **m)
    K.trim(S, "juno", 0.184, "R", cut=0.168, slim=0.22)
    slack = REST * 0.9
    numb = OPEN * 0.6 + REST * 0.5
    K.hand_pose(S, "juno", "R", lambda g: K.mix(slack, numb, ramp(g, wake, up)) + np.array([[6, 5, 3, 0], [9, 7, 4, 0], [11, 8, 4, 0], [13, 9, 5, 0], [15, 10, 5, 0]]) * -shake(g - 1.4))
    H.fine_hands(S, "juno")
    S.track("face", lambda g: S.joint("juno", "head", g))
    S.track("elbow", lambda g: S.bone("juno", "foreR", g) @ K.J["elR"])
    S.track("palm", lambda g: S.bone("juno", "handR", g) @ K.J["haR"])
    if S.ghost:
        return
    places.bedroom(S, "morning", made=False)
    T.pillow("pillow_a", (BX + 0.02, 1.87, BZ), 0.05, dent=0.05)
    T.pillow("pillow_b", (BX + 0.56, 1.98, BZ), -0.2, dent=0.0, size=(0.60, 0.42, 0.17))
    x, y = T.duvet()
    blanket.cover(S, "juno", a - 3, end + 4, x, bed=T.BED, at=(BX, 0.66), size=(2.05, 1.50), under=y)
    P.soft((0.2, -0.2, 2.2), (BX, 1.5, 0.6), 44, (1.0, 0.74, 0.48), 1.2)
    S.shutter = 0.28


# ================================================================ C14: gõ nhẹ mặt trong cùi chỏ, ngón út giật
def _taps(S):
    f = lambda w: S.f("C14", w)  # noqa: E731
    return [f("keeps"), f("back") - 4, f("it") + 0, f("get") + 2, f("checked") + 4]


def clinic(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    a, end, taps = f(0.0), f(1.0), sorted(_taps(S))
    m = moves.stand("seated", seed=9, pose={**moves.seat_pose(SEAT, lean=2), "look": (-0.2, -0.6, 1.0)}, at=(0, 0, 0), yaw=0)
    for q in ("+look", "+eyes"):                                                   # hai người chỉ nhìn cùi chỏ và nhìn nhau, không liếc quanh
        m["drive"].pop(q)
    hold = {"u": (-0.42, -0.62, -0.66), "w": (0.10, -0.50, 0.86), "d": (0.10, -0.30, 0.95), "p": (0.62, 0.78, 0.10)}
    m = K.arm_keys(m, "R", [(a - 30, hold), (end + 20, hold)])
    kick = lambda g: sum(0.0 if g < t + 2 else math.exp(-(g - t - 2) / 4.2) * (1 if g > t + 3 else 0.6) for t in taps)  # noqa: E731
    pose = _pose(m)
    spot = lambda g: pose(g)["armR"] @ K.SPOT  # noqa: E731
    m = m.but("look", look=lambda g: (1.0, spot(g).lerp(pose(g)["handR"] @ K.J["haR"], 0.75 * ramp(g, f("coming"), f("back")))))
    S.person("juno", look=K.JUNO, keys=[(a - 20, mood("worry", 0.55), 0), (taps[1] + 3, mood("surprise", 0.55), 4), (f("get"), mood("curious", 0.7), 10), (f("checked"), mood("relief", 0.6), 12)], **m)
    K.trim(S, "juno", 0.165)
    calm = REST * 0.75
    K.hand_pose(S, "juno", "R", lambda g: calm + min(1.2, kick(g)) * np.array([[0, 0, 0, 0], [0, 0, 0, 0], [2, 1, 0, 0], [12, 9, 5, -2], [38, 30, 16, -9]]))
    # bác sĩ ngồi đối diện, lệch sang bên tay đau
    at, yaw = Vector((-0.86, -0.40, 0.0)), 106.0
    turn = Matrix.Rotation(math.radians(yaw), 3, "Z").inverted()
    d = moves.stand("seated", seed=4, pose={**moves.seat_pose(SEAT, lean=15), "look": (0.0, -0.7, 1.0)}, at=tuple(at), yaw=yaw)
    for q in ("+look", "+eyes"):
        d["drive"].pop(q)
    had, hap = Vector((0.95, 0.26, 0.16)).normalized(), Vector((-0.17, 0.0, 0.98)).normalized()
    away = lambda g: 0.040 * (1 - max(math.exp(-((g - t) / 2.3) ** 2) for t in taps))  # noqa: E731
    point = lambda g: spot(g) - had * 0.080 - hap * (0.013 + away(g))  # noqa: E731
    d = d.but("R", **moves.hand_on(point, "R", root=d["root"], body=d.pose, had=tuple(turn @ had), hap=tuple(turn @ hap), curl=0.3, out=0.5))
    wrist = lambda g: pose(g)["foreR"] @ K.J["elR"].lerp(K.J["wrR"], 0.86) + Vector((-0.020, 0.030, 0.0))  # noqa: E731
    d = d.but("L", **moves.hand_on(wrist, "L", root=d["root"], body=d.pose, had=tuple(turn @ Vector((0.92, 0.32, 0.18)).normalized()), hap=tuple(turn @ Vector((0.33, -0.94, 0.02)).normalized()), curl=0.72, out=0.4))
    root = d["root"]
    d = d.but("look", look=lambda g: (1.0, root(g).inverted() @ (spot(g) if g < f("get") else spot(g).lerp(S.joint("juno", "head", g) if "juno" in S.people else spot(g), ramp(g, f("get"), f("it", 2))))))
    S.person("doc", look=DOC, keys=[(a - 20, mood("focus", 0.7), 0), (f("get") + 4, mood("smirk", 0.45), 12)], **d)
    two = np.array([(26, 34, 26, -4), (10, 16, 10, 0), (12, 18, 12, 0), (58, 66, 36, 0), (62, 68, 38, -2)], float)
    K.hand_pose(S, "doc", "R", lambda _g: two)
    H.fine_hands(S, "juno")
    K.cuff(S, "doc")
    H.fine_hands(S, "doc")
    S.track("elbow", spot)
    S.track("pinky", lambda g: K.tip(S, "juno", "R", 4, g))
    S.track("palm", lambda g: S.bone("juno", "handR", g) @ K.J["haR"])
    S.track("face", lambda g: S.joint("juno", "head", g))
    S.track("doc", lambda g: S.joint("doc", "head", g))
    if S.ghost:
        return
    P.begin(S, far=60, exposure=0.32)
    PI.outside(S, "city", "day", 3, (1, 0))
    paint, floor = P.plaster("care_wall", (0.50, 0.57, 0.56)), P.tiles("care_floor", (0.52, 0.53, 0.51), (0.34, 0.34, 0.33), (0.6, 0.6), 0.3, 0.0)
    PI.shell(S, -2.9, 2.4, -3.4, 2.1, 2.75, paint, floor, windows=[("E", -1.9, 0.6, 0.9, 2.35, 2, 0)], doors=[("S", 0.6, 1.5, 2.1)], skirting=col("skirt", (0.6, 0.6, 0.58)))
    P.imported("dining_chair_02", None, (0, 0.02, 0), 0.0)
    P.imported("dining_chair_02", None, tuple(at + Matrix.Rotation(math.radians(yaw), 3, "Z") @ Vector((0, 0.02, 0))), math.radians(yaw))
    P.imported("metal_office_desk", None, (-1.35, 1.50, 0), 0.0)
    P.imported("clipboard", 0.31, (-1.10, 1.36, 0.757), 0.5)
    P.imported("medical_box", 0.34, (-1.75, 1.60, 0.755), 0.25)
    P.imported("desk_lamp_arm_01", None, (-0.80, 1.66, 0.755), 0.6)
    P.imported("modern_wooden_cabinet", 1.5, (1.25, 1.80, 0), 0.0)
    P.imported("potted_plant_04", 0.75, (2.05, 1.05, 0), 0.4)
    P.imported("wall_clock", 0.32, (0.10, 2.08, 1.95), 0.0)
    R.area((2.2, -0.7, 1.7), (-0.2, -0.3, 1.0), 62, (0.92, 0.96, 1.0), 1.8, size_y=1.3).visible_camera = False
    P.soft((-1.9, -2.3, 2.2), (-0.2, -0.2, 1.0), 44, (1.0, 0.88, 0.74), 1.6)
    S.shutter = 0.3


STAGES = {"bed": bed, "clinic": clinic}
