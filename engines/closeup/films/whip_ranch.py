"""Cảnh sân trại của phim `whip`: cú vung mở đầu (C01), ngựa và cô bé chờ trên rào (C03), cổ tay lắc (C03 cuối, C04)."""
import math

import beats
import bpy
import events
import joins
import moves
import numpy as np
import real
import whip_kit as W
import whip_yard as Y
from mathutils import Vector

AIM = 38.0                                                                         # độ: roi quất chéo về phía ống kính, không thẳng vào mặt
BEHIND = [(0, 138), (0.35, 166), (1, 186)]                                         # roi trải sau lưng lúc tay lên cao
AHEAD = [(0, -5), (0.5, -2), (1, 3)]
FALLEN = [(0, -42), (0.35, -66), (1, -50)]


def throw(S, who, go, run, *, at, aim=AIM, seed=4, size=1.0, length=2.5, fat=1.35, before=None, loop=(0.19, 0.10), kind="relaxed", slow=1.0, n=260, fall=True):
    """Một cú vung trên vai trọn vẹn. go = khung cổ tay lật, run = số khung vòng roi chạy tới đầu. before = (khung, số khung) của cú hất roi ra sau.
    → (động tác, đường roi, chỗ nổ)."""
    a = math.radians(aim)
    flicks = [(go, run, AHEAD, loop, 1.8)]
    if fall:
        flicks.append((go + run + 2, 16, FALLEN, (0.5, 0.5), 0.2))
    rest = BEHIND
    if before:
        rest, flicks = [(0, 24), (0.10, -40), (0.28, -84), (1, -60)], [(before[0], before[1], BEHIND, (0.42, 0.30), 0.7), *flicks]
    line = W.Line(None, (math.sin(a), -math.cos(a)), rest, flicks, length=length, fat=fat, side=lambda u, g: 0.05 * np.sin(u * 3.0 + g * 0.05), n=n)
    base = moves.stand(kind, seed=seed, at=at, yaw=aim - 12, size=size, arms=True)
    t = lambda d: go + d * slow  # noqa: E731
    path = [(t(-14), (-0.31, 0.06, 1.66)), (go, (-0.31, 0.00, 1.74)), (t(9), (-0.29, -0.36, 1.66)), (t(18), (-0.27, -0.53, 1.44)), (t(34), (-0.27, -0.52, 1.22)), (t(60), (-0.27, -0.42, 1.02)), (t(110), (-0.27, -0.38, 0.98))]
    fore = [(t(-14), (0.05, -0.2, 1.0)), (go, (0.05, -0.35, 1.0)), (t(9), (0.05, -1.0, 0.55)), (t(18), (0.05, -1.0, 0.05)), (t(60), (0.05, -0.9, -0.45)), (t(110), (0.05, -0.9, -0.5))]
    if before:
        path = [(before[0] - 12, (-0.25, -0.40, 1.02)), (before[0], (-0.26, -0.44, 1.10)), (before[0] + 0.5 * (go - before[0]), (-0.31, -0.30, 1.52)), *path[1:]]
        fore = [(before[0] - 12, (0.05, -0.9, -0.3)), (before[0], (0.05, -0.9, 0.0)), (before[0] + 0.5 * (go - before[0]), (0.05, -0.6, 0.8)), *fore[1:]]
    m = Y.swing(base, line, path, fore)
    bang = m["root"](go) @ Vector((-0.27, -0.50, 1.25)) + Vector((math.sin(a), -math.cos(a), 0)) * (length - 0.15)
    return m, line, bang


def wear(S, who, line, *, size=1.0, tuft=34, seg=16, name="whip"):
    W.skin(S, name, line, tuft=tuft, seg=seg)
    W.strap(S, f"{name}_strap", line)


# ================================================================ C01
DOVES = [(0.55, 3.1, 1.05, 0.4), (0.95, 3.1, 1.05, -0.5), (1.5, 3.1, 1.05, 0.2), (1.95, 3.1, 1.05, 1.0), (-1.75, 3.1, 1.05, -0.3), (-2.2, 3.1, 1.05, 0.5)]
SPOT = (-0.35, 0.55, 0)


def swing_open(S):
    f0, hit = S.f("C01", 0), S.f("C01", "broke")
    go = f0 - 1                                                                    # khung đầu: cổ tay đã bắt đầu lật, vòng đang thành hình
    m, line, bang = throw(S, "cow", go, hit - go, at=SPOT)
    watch = lambda g: beats.ease((g - hit - 14) / 14)  # noqa: E731
    m = m.plus({"+pelr": lambda g: (1.0, (0.0, 18 * watch(g), 0.0)), "+sp": lambda g: (1.0, (0.0, 14 * watch(g), 0.0)), "+ch": lambda g: (1.0, (0.0, 26 * watch(g), 0.0))})
    S.track("bang", lambda _g: bang)
    S.track("cow", lambda g: m["root"](g) @ Vector((0, 0, 1.35)))
    S.person("cow", look=Y.COW, seed=4, keys=[(f0, {"look": m.own(bang), **moves.mood("focus", 1.0)}, 5), (hit + 2, {"look": m.own(bang), **moves.mood("wince", 0.5)}, 4), (hit + 22, {"look": m.own((2.2, 2.4, 1.9)), **moves.mood("proud", 0.9)}, 12)], **m)
    Y.held(S, "cow", line)
    S.track("loop", lambda g: line.point(g, line.where(0, g)))
    ev = events.happen(S, "crack", hit, bang, 0.9)
    if S.ghost:
        return
    Y.yard(S, look=(-0.3, 0.4, 1.3))
    Y.hat(S, "cow")
    wear(S, "cow", line)
    Y.birds(S, DOVES, hit + 4)
    events.puff(S, "ground_dust", ev, (0.52, 0.38, 0.25), n=900, r=(0.0004, 0.0026), wide=0.34, up=1.0, rate=1 / 60, floor=0.01, push=(0, 0, 0.3))
    real.mood(bpy.context.scene, Vector((-0.4, 0.3, 1.62)))


def again(S):
    """Cuối C14: trở lại đúng khung mở đầu, tay đang đưa roi ra sau."""
    f1 = S.f("C14", 1.0)
    go = f1 - 0.0
    m, line, bang = throw(S, "cow", go, 42, at=SPOT, before=(go - 34, 30), fall=False)
    S.track("cow", lambda g: m["root"](g) @ Vector((0, 0, 1.35)))
    S.person("cow", look=Y.COW, seed=4, keys=[(f1 - 60, {"look": m.own(bang), **moves.mood("focus", 1.0)}, 5)], **m)
    Y.held(S, "cow", line)
    if S.ghost:
        return
    Y.yard(S, look=(-0.3, 0.4, 1.3))
    Y.hat(S, "cow")
    wear(S, "cow", line)
    Y.birds(S, DOVES, f1 + 50)
    from whip_dusk import card, leather_card  # noqa: PLC0415
    over = S.f("C14", "hand")
    joins._put(S, leather_card("join_plait_b"), card(over, 1), over, over + 9)
    real.mood(bpy.context.scene, Vector((-0.4, 0.3, 1.62)))


# ================================================================ C03: chờ cú tiếp theo
def on_rail(at, yaw, look, size=Y.KID):
    """Ngồi trên thanh rào trên cùng, gót móc vào thanh giữa, hai tay vịn rào."""
    from moves_core import _pose  # noqa: PLC0415
    s = _pose((0, 0.0, 0.508), (-4, 0, 0), (7, 0, 0), (8, 0, 0), feet={"R": (-0.095, -0.205, 6, 10), "L": (0.10, -0.215, -8, 14)}, splay=(10, 12), look=look, curl=0.28)
    for q, x in (("R", -1), ("L", 1)):
        s |= {f"had{q}": (x * 0.25, -0.90, -0.40), f"hap{q}": (0, -0.35, -1), f"elb{q}": 30.0, f"ha{q}": (x * 0.24, 0.035, 0.505)}
    return moves.Move(s, {}, lambda _f: moves.place(at, yaw, size)).plus(moves.idle("seated", 3))


def ears(lift):
    """Hai tay bịt tai; lift(t giây) = tay phải hé ra bao nhiêu."""
    def kind(q, _c, d, _u, t):
        x, r = (-1 if q == "R" else 1), d.to_3x3()
        gap = lift(t * 30) if q == "R" else 0.0
        at = d @ Vector((x * (0.096 + 0.085 * gap), -0.078 - 0.035 * gap, 1.548 + 0.01 * gap))
        return at, r @ Vector((-x * 0.06 + x * 0.30 * gap, 0.30, 0.95)), r @ Vector((-x, -0.18 * gap, 0.05)), 0.16 + 0.10 * gap, 1.15
    return kind


def fence(S):
    f0, make = S.f("C03", 0), S.f("C03", "makes")
    at = Vector((0.20, 3.06, Y.RAILS[2] - 0.42 * Y.KID + 0.005))
    who = Vector((1.9, -0.9, 1.45))                                                # chàng cao bồi đứng phía này, ngoài khung
    m = on_rail(at, 22, (0.2, -3, 1.4))
    peek = beats.stroke(make + 4, up=12, hold=60, down=None, hard=0.1)
    for q in "RL":
        m = moves.gesture(m, ears(lambda g: max(0.0, peek(g))), f0 - 40, 160, q, up=14)
    S.track("girl", lambda g: m["root"](g) @ Vector((0, -0.04, 1.02)))
    nag = Vector((-0.80, 4.72, 0))
    S.track("nag", lambda _g: nag + Vector((0.05, -1.15, 1.66)))
    S.person("girl", look=Y.GIRL, seed=3, size=1.0, keys=[(f0, {"look": m.own(who), **moves.mood("wince", 0.9)}, 5), (make - 4, {"look": m.own(who), **moves.mood("curious", 1.0)}, 9), (S.f("C03", "crack"), {"look": m.own(who + Vector((0.2, 0, 0.1))), **moves.mood("awe", 0.8)}, 10)], **m)
    if S.ghost:
        return
    Y.yard(S, look=(0, 3, 1.3), fill=90)
    perk = lambda g: beats.ease((g - f0 + 2) / 10)  # noqa: E731
    Y.steed(S, nag, 0.10, lambda g: (-0.16 * perk(g) + 0.012 * math.sin(g * 0.13), 0.30 * beats.ease((g - f0 - 8) / 18), 0.10 * perk(g) + 0.05 * beats.ring(g - make, 1.2, 14)))
    real.mood(bpy.context.scene, Vector((0.20, 2.9, 1.66)))


# ================================================================ C03 cuối, C04: cổ tay lắc
WAY = 62.0


def wrist(S):
    f0, go = S.f("C04", 0), S.f("C04", "wrist") + 3
    m, line, bang = throw(S, "cow", go, 112, at=(0, 0.2, 0), aim=WAY, seed=4, before=(f0 + 2, 17), loop=(0.125, 0.07), slow=1.25, fat=1.3, n=420, fall=False)
    S.track("grip", lambda g: m["root"](g) @ Vector(m.pose(g)["haR"]))
    S.track("cow", lambda g: m["root"](g) @ Vector((0, 0, 1.35)))
    S.person("cow", look=Y.COW, seed=4, keys=[(f0 - 40, {"look": m.own(bang), **moves.mood("focus", 1.0)}, 5), (go + 8, {"look": m.own(bang), **moves.mood("effort", 0.5)}, 6), (go + 50, {"look": m.own(bang), **moves.mood("proud", 0.6)}, 14)], **m)
    Y.held(S, "cow", line)
    S.track("loop", lambda g: line.point(g, line.where(1, g)))
    S.track("fist", lambda g: line.hand(g))
    if S.ghost:
        return
    Y.yard(S, look=(0, 0.2, 1.3), fine=0.07)
    Y.hat(S, "cow")
    wear(S, "cow", line, seg=22, tuft=20)
    real.mood(bpy.context.scene, Vector((0.05, 0.0, 1.62)))


STAGES = {"swing_open": swing_open, "again": again, "fence": fence, "wrist": wrist}
