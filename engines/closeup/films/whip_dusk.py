"""Hoàng hôn ở trại (C14): cô bé thử chiếc roi nhỏ, tiếng nổ bé xíu, ngựa giật mình, hai người bật cười."""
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
from mathutils import Matrix, Vector
from whip_ranch import throw, wear

HERE, PAL = Vector((0.05, 0.55, 0)), Vector((-0.80, 1.55, 0))


def leather_card(name):
    """Thân roi bện phóng to phủ kín ống kính: nhiều vòng da xếp sát nhau."""
    lay = W.Lay([(-0.12, 0, 0), (0, 0.002, 0), (0.12, 0, 0)], length=0.24, n=420, r=lambda s: np.full_like(s, 0.0145))
    parts = []
    for i in range(7):
        ob = W.skin(None, f"{name}{i}", lay, seg=40, carve=True, two=(0.0, 0.0), tuft=0, still=True)
        ob.data.transform(Matrix.Translation((0, 0.0235 * (i - 3), -0.004 * abs(i - 3))) @ Matrix.Rotation(0.05 * (i - 3), 4, "Z") @ Matrix.Translation((0.008 * i, 0, 0)))
        parts.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    parts[0].select_set(False)
    return parts[0]


def sunset(S):
    f = lambda w, n=1: S.f("C14", w, n)  # noqa: E731
    f0, hit, over = f(0), f("sonic"), f("hand")
    go = hit - 32
    m, line, bang = throw(S, "girl", go, hit - go, at=HERE, aim=34, seed=3, size=Y.KID, length=1.75, fat=1.15, before=(go - 24, 20), loop=(0.14, 0.07))
    laugh = lambda g: beats.ease((g - hit - 12) / 8)  # noqa: E731
    turn = lambda g: beats.ease((g - hit - 9) / 10)  # noqa: E731
    shake = lambda g: laugh(g) * math.sin((g - hit) * 0.62)  # noqa: E731
    m = m.plus({"+pelr": lambda g: (1.0, (0.0, -36 * turn(g), 0.0)), "+sp": lambda g: (1.0, (0.0, -26 * turn(g), 0.0)), "+ch": lambda g: (1.0, (2.5 * shake(g) - 3 * laugh(g), -40 * turn(g), 0.0)), "+headr": lambda g: (1.0, (-6 * laugh(g) + 2.0 * shake(g), 0.0, 0.0))})
    ev = events.happen(S, "crack", hit, bang, 0.5)
    pal = moves.real("idle", f0 - 20, at=PAL, yaw=18)
    pal = events.notice(pal, ev, hold=14, seed=2)
    pal = pal.plus({"+ch": lambda g: (1.0, (3.0 * shake(g - 3) - 3 * laugh(g - 3), 0.0, 0.0)), "+headr": lambda g: (1.0, (-5 * laugh(g - 3), 0.0, 0.0))})
    S.track("girl", lambda g: m["root"](g) @ Vector((0, 0, 1.30)))
    S.track("bang", lambda _g: bang)
    S.person("girl", look=Y.GIRL, seed=3, keys=[(f0, {"look": m.own(HERE + Vector((-0.1, -0.5, 0.85))), **moves.mood("focus", 0.9)}, 6), (go - 20, {"look": m.own(bang), **moves.mood("effort", 0.7)}, 7), (hit + 2, {"look": m.own(bang), **moves.mood("surprise", 1.0)}, 3), (hit + 13, {"look": m.own(PAL + Vector((0, 0, 1.6))), **moves.mood("laugh", 1.0)}, 8)], **m)
    S.person("cow", look=Y.COW, seed=4, keys=[(f0, {"look": pal.own(HERE + Vector((0, 0, 1.1))), **moves.mood("calm", 1.0)}, 6), (hit + 4, {**moves.mood("surprise", 0.8)}, 3), (hit + 15, {"look": pal.own(HERE + Vector((0, 0, 1.15))), **moves.mood("laugh", 1.0)}, 8)], **pal)
    Y.held(S, "girl", line, size=Y.KID)
    S.track("fist", lambda g: line.hand(g))
    nag = Vector((1.15, 4.55, 0))
    S.track("nag", lambda _g: nag + Vector((0, -1.1, 1.6)))
    if S.ghost:
        return
    Y.yard(S, "dusk", look=(0, 0.4, 1.1), fill=60)
    Y.hat(S, "cow")
    wear(S, "girl", line, name="small_whip")
    jump = lambda g: beats.ring(g - hit - 4, 0.9, 16)  # noqa: E731
    Y.steed(S, nag, -0.20, lambda g: (-0.30 * max(0.0, jump(g)) + 0.01 * math.sin(g * 0.11), -0.25 * beats.ease((g - hit - 3) / 10), 0.16 * jump(g)), shift=lambda g: Vector((0.03 * beats.ease((g - hit - 4) / 10), 0.22 * beats.ease((g - hit - 4) / 12), -0.02 * max(0.0, jump(g)))))
    events.puff(S, "dusk_dust", ev, (0.50, 0.34, 0.21), n=500, r=(0.0004, 0.0020), wide=0.16, up=0.6, rate=1 / 45, floor=0.01)
    joins._put(S, leather_card("join_plait_a"), card(over, -1), over - 9, over)
    real.mood(bpy.context.scene, Vector((0.0, 0.4, 1.15)))


def card(at, _way, span=9):
    """Vòng roi lăn qua ống kính: từ mép phải vào, khung `at` kín hẳn, rồi ra mép trái; hai sân khấu dùng chung một đường."""
    def fn(g):
        u = max(-1.0, min(1.0, (g - at) / span))
        u = math.copysign(abs(u) ** 1.25, u)
        return Matrix.Translation((-0.135 * u, -0.030 * abs(u), -0.060)) @ Matrix.Rotation(-1.5 * u, 4, "Z") @ Matrix.Rotation(1.20, 4, "Z")
    return fn


STAGES = {"sunset": sunset}
