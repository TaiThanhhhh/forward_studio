"""Người và phòng của phim `elbow`: bếp buổi sáng (C01, C02, C11, C12, C15), phòng ngủ (C13), phòng khám (C14)."""
import math
from functools import lru_cache

import bpy
import elbow_hand as H
import elbow_kit as K
import moves
import numpy as np
import places
import places_kit as P
import props as Q
from elbow_kit import OPEN, ramp, REST, STIFF
from mathutils import Matrix, Vector
from moves import mood
from props import col, Kit

SEAT = 0.462
HIT = 13                                                                           # khung cùi chỏ chạm góc bàn
TOP = 0.7586                                                                       # mặt gỗ của bàn quét
APEX = Vector((-1.0235, 0.5761, TOP))                                              # góc bàn không phủ khăn, toạ độ của bàn
TURN = math.radians(-128)
CORNER = Vector((-0.352, -0.106, TOP))                                             # góc bàn ngoài đời: đúng chỗ da cùi chỏ chạm lúc HIT


def _loop(S):
    """Giờ của cảnh bếp: C15 là khung âm, nối thẳng vào khung 0 của C01 (phim lặp không thấy mối nối)."""
    a, end = S.f("C15", 0.0), S.f("C15", 1.0) + 1
    return lambda g: g - end if g >= a - 6 else g


def _sit(S):
    """Người ngồi cạnh góc bàn: vung tay, cùi chỏ đập góc bàn, co tay, ôm khuỷu; sau đó xem ngón út, xoay ngón áp út, vẩy tay, vỗ góc bàn."""
    t = _loop(S)
    e = S.f("C15", 1.0) + 1
    f = lambda c, w, n=1: S.f(c, w, n) - (e if c == "C15" else 0)  # noqa: E731
    sh, out, pat = f("C15", "shake"), f("C15", "out"), f("C15", "forgive") + 6
    see, turn = f("C11", "so"), f("C12", 0.0)
    m = moves.stand("seated", seed=5, pose={**moves.seat_pose(SEAT, lean=4), "look": (0.9, -2.2, 0.95)}, at=(0, 0, 0), yaw=0)
    raw = dict(m["drive"])
    m["drive"] = {k: (lambda g, fn=fn: fn(t(g) % 4000)) for k, fn in raw.items() if k[0] != "+"} | {k: (lambda g, fn=fn: fn(t(g) + 400)) for k, fn in raw.items() if k[0] == "+" and k not in ("+look", "+eyes")}
    lean = moves.through([(e_, {"k": v}) for e_, v in ((sh - 40, 0.0), (pat - 14, 0.1), (pat, 0.75), (pat + 16, 0.70), (0, 0.62), (HIT, 1.0), (HIT + 2, 1.0), (HIT + 11, -0.45), (HIT + 34, -0.10), (180, 0.0), (900, 0.0))])
    k = lambda g: float(np.ravel(lean(t(g))["k"])[0])  # noqa: E731
    m = m.plus({"+sp": lambda g: (1.0, (4 * ramp(t(g), HIT + 2, HIT + 16) * (t(g) < 800), 0, -7 * k(g))), "+ch": lambda g: (1.0, (2 * k(g), 0, -8 * k(g)))})
    hover = {"u": (-0.86, -0.20, -0.52), "w": (0.06, -0.46, 0.88), "d": (0.22, -0.42, 0.88), "p": (0.72, 0.62, 0.12)}
    low = {"u": (-0.62, -0.24, -0.775), "w": (0.02, -0.56, 0.82), "d": (0.10, -0.60, 0.80), "p": (0.72, 0.60, 0.30)}
    fly = {"u": (-0.72, -0.56, -0.40), "w": (0.02, -0.50, 0.86), "d": (0.05, -0.30, 0.95), "p": (0.50, 0.86, 0.10)}
    hold = {"u": (-0.62, -0.60, -0.50), "w": (0.02, -0.66, 0.75), "d": (0.02, -0.46, 0.89), "p": (0.50, 0.84, 0.18)}
    chest = Vector((-0.10, -0.40, 1.005))
    show = {"at": chest, "pole": (-0.75, 0.05, -0.75), "d": (0.28, -0.26, 0.92), "p": (0.22, 0.96, 0.10)}
    turn0 = {"at": chest + Vector((-0.02, -0.02, 0.05)), "pole": (-0.75, 0.05, -0.75), "d": (0.10, -0.16, 0.98), "p": (0.45, 0.88, 0.10)}
    turn1 = {**turn0, "p": (0.80, -0.58, 0.05)}
    loose = {"u": (-0.55, -0.62, -0.60), "w": (0.10, -0.66, 0.70), "d": (0.05, -0.92, 0.30), "p": (0.30, 0.10, -0.95)}
    touch = {"at": CORNER + Vector((-0.125, -0.085, 0.022)), "pole": (-0.45, 0.62, -0.62), "d": (-0.76, -0.64, -0.06), "p": (0.0, -0.08, -1.0)}
    lift = {**touch, "at": touch["at"] + Vector((0.01, 0.0, 0.055)), "d": (-0.70, -0.66, 0.16)}
    rows = [(sh - 30, hold), (sh - 8, loose), (out + 8, loose), (pat - 5, lift), (pat, touch), (pat + 4, lift), (pat + 8, touch), (pat + 10, touch), (-1, hover), (1, hover), (HIT, low), (HIT + 2, low), (HIT + 9, fly), (HIT + 22, hold), (180, hold),
            (see - 20, show), (turn - 1, show), (turn, turn0), (turn + 8, turn0), (turn + 40, turn1), (turn + 60, turn1)]
    t_m = _keys(m, "R", rows, t)
    shake = lambda g: ramp(t(g), sh - 2, sh + 4) * (1 - ramp(t(g), out + 4, out + 12)) * math.sin((t(g) - sh) * 1.55)  # noqa: E731
    shiver = lambda g: ramp(t(g), HIT + 3, HIT + 9) * (1 - ramp(t(g), S.f("C02", 0.0) - 16, S.f("C02", 0.0) - 2)) * (t(g) < 400) * math.sin(t(g) * 2.45)  # noqa: E731
    t_m = t_m.plus({"+hadR": lambda g: (1.0, (0.05 * shiver(g), 0.0, 0.62 * shake(g))), "+hapR": lambda g: (1.0, (0.03 * shiver(g), 0.55 * shake(g), 0.0)), "+haR": lambda g: (1.0, (0.0026 * shiver(g), 0, 0.012 * shake(g)))})
    # tay trái: ôm lấy khuỷu tay đau; ở C11 thì hai ngón cầm thử ngón út
    right = t_m
    pose = lru_cache(None)(lambda g: K.solve(right, g))
    d_, p_ = Vector(show["d"]).normalized(), Vector(show["p"]).normalized()
    pinky = chest + d_ * 0.062 + K.ulnar(d_, p_) * 0.036
    rub = lambda g: d_ * 0.010 * math.sin((t(g) - see) * 0.24)  # noqa: E731
    clutch = lambda g: pose(g)["foreR"] @ (K.J["elR"].lerp(K.J["wrR"], 0.24)) + Vector((0.022, -0.012, -0.004))  # noqa: E731
    late = lambda g: t(g) > 500  # noqa: E731
    point = lambda g: pinky + rub(g) + Vector((0.004, 0.004, -0.012)) if late(g) else clutch(g)  # noqa: E731
    w = lambda g: 1.0 if late(g) and t(g) < turn else 0.0 if late(g) or t(g) < 0 else ramp(t(g), HIT + 14, HIT + 32)  # noqa: E731
    t_m = t_m.but("L", **moves.hand_on(point, "L", root=t_m["root"], body=t_m.pose, w=w, had=lambda g: (-0.62, -0.42, 0.66) if late(g) else (-0.90, -0.42, 0.10), hap=lambda g: (-0.62, 0.72, -0.10) if late(g) else (-0.30, 0.55, -0.55), curl=0.62, out=1.35))
    away, elbow = Vector((0.9, -2.2, 0.95)), lambda g: pose(g)["foreR"] @ K.J["elR"]  # noqa: E731
    hand = lambda g: pose(g)["handR"] @ K.J["haR"]  # noqa: E731

    def look(g):
        q = t(g)
        if q > 500:
            return 1.0, hand(g)
        if q < 0:
            return 1.0, away.lerp(hand(g) + Vector((0, -0.05, 0)), 1 - ramp(q, -20, -4))
        v = away.lerp(elbow(g), ramp(q, HIT + 1, HIT + 9))
        return 1.0, v.lerp(hand(g), ramp(q, 34, 48))
    return t_m.but("look", look=look), dict(t=t, sh=sh, out=out, pat=pat, see=see, turn=turn, end=e)


def _keys(m, side, rows, t):
    """arm_keys theo giờ của cảnh (khung âm cho C15)."""
    out = K.arm_keys(m, side, rows, clock=t)
    return out


def _digits(S, T):
    t = T["t"]
    grip = np.array([(12, 10, 10, 4), (30, 30, 20, 2), (32, 32, 20, 0), (30, 30, 18, -2), (26, 26, 16, -5)], float)
    alone = np.array([(8, 10, 8, 6), (24, 30, 16, 4), (18, 22, 12, 3), (-2, 4, 3, 0), (16, 22, 12, -9)], float)
    flat = np.array([(2, 4, 2, 8), (2, 4, 2, 4), (2, 4, 2, 1), (3, 4, 2, -3), (4, 4, 2, -7)], float)
    base = K.seq([(-200, STIFF * 0.5, 1), (T["sh"] - 10, REST * 0.7, 8), (T["pat"] - 8, flat, 6), (T["pat"] + 9, REST, 12), (HIT + 1, STIFF, 6), (400, OPEN, 40), (T["turn"] - 1, alone, 1)])
    a, b = S.f("C02", 0.0), S.f("C02", 1.0)
    beats = [S.f("C01", "finger") - 2, S.f("C01", "screams") - 2, S.f("C01", "screams") + 13, a + 5, S.f("C02", "never"), S.f("C02", "touched") + 6, S.f("C02", "thing") + 6]

    def fn(g):
        q, out = t(g), base(t(g)).copy()
        if HIT < q < b + 6:
            out[:, 0] += 1.6 * math.sin(q * 2.45) * (1 - ramp(q, a - 16, a - 2)) + 0.7 * math.sin(q * 0.33)     # cận cảnh: chỉ còn ngón út giật chậm, không rung cả khung
            z = sum(math.exp(-(q - c) / 3.4) * math.sin((q - c) * 0.95) for c in beats if q > c)
            out[4] += np.array([30, 16, 9, -5]) * z
            out[3] += np.array([11, 6, 4, -1]) * z
        return out
    K.hand_pose(S, "juno", "R", fn)
    K.hand_pose(S, "juno", "L", K.seq([(-200, REST * 0.35, 1), (HIT + 24, grip, 10), (300, np.array([(26, 24, 16, 0), (46, 34, 18, 1), (54, 48, 24, 0), (60, 56, 28, -1), (62, 60, 30, -3)], float), 10)]))


def table(S):
    """Bàn quét thật: góc gỗ trần chìa về phía người ngồi, khăn kẻ ô phủ phần còn lại."""
    turn = Matrix.Rotation(TURN, 4, "Z")
    o = Vector((CORNER.x, CORNER.y, 0)) - turn @ Vector((APEX.x, APEX.y, 0))
    P.imported("dining_table", None, o, TURN)
    return lambda x, y, z=TOP: o + turn @ Vector((APEX.x + x, APEX.y - y, z))          # (x, y) = khoảng cách từ góc bàn dọc hai cạnh


def tea(S, at, yaw, t):
    """Tách trà và đĩa lót rung lên khi bàn bị húc: trà sóng sánh trong tách."""
    root = Q.empty(Q.tagged("tea"))
    dish = P.imported("tea_set_01", None, (0, 0, 0), 0, root, part="saucer_circular_03")
    cup = Q.empty(Q.tagged("cup_root"))
    cup.parent = root
    P.imported("tea_set_01", None, (0, 0.0, 0.0065), 0, cup, part="cup_small_01")
    n = 40
    k = Kit().grid([[(r * math.cos(a), 0.0125 + r * math.sin(a), 0.0) for a in np.linspace(0, math.tau, n, endpoint=False)] for r in (0.0, 0.015, 0.030, 0.0425)], col("tea_top", (0.20, 0.060, 0.010), rough=0.05, coat=1.0), wrap=True)
    wet = k.ob("tea_top", cup)
    ring = lambda g: 0.0 if t(g) < HIT else math.exp(-(t(g) - HIT) / 9.0)  # noqa: E731
    root.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(yaw, 4, "Z")
    base = root.matrix_world.copy()
    S.move(root, lambda g: base @ Matrix.Translation((0.0016 * ring(g) * math.sin(t(g) * 2.2), 0.0012 * ring(g) * math.sin(t(g) * 2.9), 0.0022 * ring(g) * abs(math.sin(t(g) * 1.9)))))
    S.move(cup, lambda g: Matrix.Translation((0.0028 * ring(g) * math.sin(t(g) * 2.6), 0.0020 * ring(g) * math.sin(t(g) * 3.1), 0.0040 * ring(g) * abs(math.sin(t(g) * 2.4)))) @ Matrix.Rotation(0.085 * ring(g) * math.sin(t(g) * 2.3), 4, "X") @ Matrix.Rotation(0.06 * ring(g) * math.sin(t(g) * 1.8 + 1), 4, "Y"))
    slosh = lambda g: 0.0 if t(g) < HIT else math.exp(-(t(g) - HIT) / 22.0) * math.sin((t(g) - HIT) * 0.62)  # noqa: E731
    S.move(wet, lambda g: Matrix.Translation((0, 0, 0.0555)) @ Matrix.Rotation(0.10 * slosh(g), 4, "X") @ Matrix.Rotation(0.05 * slosh(g + 3), 4, "Y"))
    return dish


def kitchen(S):
    m, T = _sit(S)
    e = T["end"]
    keys = [(S.f("C01", 0.0) - 20, mood("joy", 0.32), 0), (HIT + 1, mood("pain", 1.0), 3), (S.f("C01", "little"), mood("fear", 0.70, squint=0.3), 8), (S.f("C01", "screams"), mood("wince", 0.80), 6), (S.f("C11", 0.0), mood("doubt", 0.90), 10),
            (S.f("C12", 0.0) - 1, mood("curious", 0.95), 1), (S.f("C15", 0.0) - 8, mood("smirk", 0.85, sad=0.2), 2), (S.f("C15", "forgive") + 2, mood("joy", 0.62), 10), (e - 13, mood("joy", 0.32), 11)]
    S.person("juno", look=K.JUNO, keys=keys, **m)
    K.trim(S, "juno", 0.174, "R")
    _digits(S, T)
    H.fine_hands(S, "juno")
    S.track("elbow", lambda g: S.joint("juno", "handR", g) * 0 + S.bone("juno", "foreR", g) @ K.J["elR"])
    S.track("palm", lambda g: S.bone("juno", "handR", g) @ K.J["haR"])
    S.track("pinky", lambda g: K.tip(S, "juno", "R", 4, g))
    S.track("little", lambda g: sum((K.tip(S, "juno", "R", 4, min(max(g + d, S.film[0]), S.film[-1])) for d in range(-12, 13, 2)), Vector()) / 13)
    S.track("ring", lambda g: K.tip(S, "juno", "R", 3, g))
    S.track("face", lambda g: S.joint("juno", "head", g))
    if S.ghost:
        return
    places.kitchen(S, time="morning", table=False)
    for o in bpy.data.objects:                                                     # bụi bay sát máy hiện thành đốm trắng trên áo
        if o.name.split("/")[-1].startswith("dust"):
            o.hide_render = True
    on = table(S)
    P.imported("dining_chair_02", None, (0, 0.02, 0), 0.0)
    tea(S, on(0.10, 0.215, TOP), 0.6, T["t"])
    S.exposure -= 0.30
    S.shutter = 0.22                                                               # bàn tay run rất nhanh: để mặc định thì ngón nhoè hết
    P.soft((0.9, -2.2, 1.9), (-0.1, -0.1, 1.0), 12, (1.0, 0.93, 0.85), 1.2)          # đèn mặt: nắng xiên từ trái làm nửa mặt tối


STAGES = {"kitchen": kitchen}
