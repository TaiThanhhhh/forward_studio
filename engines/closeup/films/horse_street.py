"""Đường làng của phim `horse` (C19): cậu bé thủ thế bên chú ngựa nhỏ; ngựa vọt đi, cậu đứng ngẩn trong bụi."""
import math

import beats
import bpy
import horse_gait as G
import horse_hill as HH
import horse_land as L
import horse_track as HT
import horse_village as HV
import horse_wall as HW
import joins
import moves
import places_kit as P
import real
from mathutils import Vector
from moves_core import _pose

V3, tau = Vector, math.tau
BOY = {"build": "kid", "skin": "#dfae8c", "hair": "#a5552a", "hairdo": "curly", "top": "tee:#c8432a", "bottom": "shorts:#2c3d55", "shoes": "sneakers:#e6e0d2", "socks": "#f2efe8", "face": 12}
SIZE, PONY = 0.70, 0.66
AT = V3((-0.62, -0.30, 0.04))
lane = lambda _x, _y: 0.040  # noqa: E731


def far(S):
    """Quãng đường chú ngựa: đứng, nhún, rồi vọt đi."""
    go = S.f("C19", "race") + 5
    return go, lambda g: 0.0 if g <= go else 2.1 * ((g - go) / 30) ** 2 + 1.2 * (g - go) / 30


def pony(S, moving):
    go, dist = far(S)
    at = (0.62, 0.05)
    if moving:
        p = G.Pace("canter", G.straight(at, 0), dist, ground=lane, size=PONY, shift=0.62, neck=(0.22, 0, -0.05), stride=2.9)
    else:
        nod = lambda g: 0.16 * beats.ring(g - S.f("C19", "never"), 1.3, 9)  # noqa: E731
        p = G.Rest(at, 0, ground=lane, size=PONY, cocked="HL", pose=lambda g: (0.16 + nod(g), -0.55 * beats.ease((g - S.f("C19", 0) - 4) / 12), 0.10))
    return p, G.tracks(S, p, "pony")


def crouch():
    """Thế xuất phát: gối chùng, người đổ trước, một tay trước một tay sau."""
    return _pose((0, -0.02, moves.STAND_Z - 0.115), (20, 0, 0), (12, 0, 0), (8, 0, 0), feet={"L": (0.085, -0.24, 2, 0), "R": (-0.095, 0.24, 4, 22)}, look=(0.5, -4.0, 1.15), splay=(4, 6), curl=0.75,
                 arms={"R": {"flex": 48, "abd": 10, "elbow": 82}, "L": {"flex": -40, "abd": 12, "elbow": 84}})


def boy(S, after):
    """after = đoạn sau khi ngựa đã vọt đi: giật mình, đứng thẳng dần, hai tay buông, nhìn theo."""
    a, race, horse, corner = S.f("C19", 0), S.f("C19", "race"), S.f("C19", "horse"), S.f("C19", "corner")
    go, _ = far(S)
    low = moves.stand("waiting", seed=5, pose=crouch(), at=AT, yaw=0, size=SIZE, arms=False)
    low = low.plus({"+pel": lambda g: (1.0, (0, 0, -0.012 * abs(math.sin((g - a) * 0.28))))})
    if not after:
        keys = [(0, {**moves.mood("focus", 0.8), "look": (0.5, -5.0, 1.2)}, 0), (a + 16, {"look": (1.7, -2.2, 1.35), **moves.mood("smirk", 0.9)}, 7), (race - 6, {"look": (0.2, -6, 1.2), **moves.mood("focus", 0.9)}, 6)]
        S.person("boy", look=BOY, keys=keys, **low)
        return low
    up = moves.stand("relaxed", seed=6, at=AT, yaw=0, size=SIZE)
    m = moves.blend(low, up, go + 6, go + 24)
    m = m.plus({"+ch": lambda g: (1.0, (-7 * beats.ring(g - go - 2, 1.6, 7), 0, 0)), "+headr": lambda g: (1.0, (7 * beats.ring(g - go - 4, 1.4, 8), 0, 7 * beats.ease((g - corner) / 8)))})
    keys = [(0, {**moves.mood("focus", 0.9), "look": (0.2, -6, 1.2)}, 0), (go + 3, {**moves.mood("surprise", 1.0), "look": (1.2, -9, 1.3)}, 4), (horse + 6, {**moves.mood("awe", 0.8), "look": (0.9, -16, 1.5), "jaw": 0.35}, 10), (corner + 4, {**moves.mood("doubt", 0.9), "look": (0.2, -3.2, 1.3)}, 8)]
    S.person("boy", look=BOY, keys=keys, **m)
    return m


def place(S):
    HV.town(S, "fair", gate=False, ropes=False, flags=True, people=False, word="")
    P.soft((1.9, -3.1, 2.3), (-0.3, -0.2, 0.8), 34, (1.0, 0.90, 0.76), 0.9)
    real.mood(bpy.context.scene, AT + V3((0, -0.1, 1.05)), world=0.8)


def ready(S):
    p, _solve = pony(S, False)
    boy(S, False)
    S.track("boy", lambda _g: AT + V3((0, 0, 0.75)))
    S.track("duo", lambda _g: V3((0.05, -0.3, 0.75)))
    if S.ghost:
        return
    place(S)
    G.build(S, p, "pony", "dun", socks=("HL", "HR"), blaze=0.022, fur=70000, hairs=1.3)
    joins.sweep(S, joins.sheet("curtain_in", HW.curtain_mat(), rough=0.010, seed=8), "C19", "in", tilt=(0.1, 0.2, 0.05))


def bolt(S):
    go, _ = far(S)
    b = S.f("C19", 1.0)
    p, solve = pony(S, True)
    boy(S, True)
    S.track("boy", lambda _g: AT + V3((0, 0, 0.80)))
    S.track("duo", lambda _g: V3((0.05, -0.3, 0.75)))
    S.track("gone", lambda g: solve(g)["body"] @ V3((0, 0, 1.2)))
    hits = L.kicks(S, "bolt", p, go, b, land=None, n=130, color=HT.SAND, wide=0.10, up=1.3, size=0.0018)
    if S.ghost:
        return
    S.shutter = 0.22
    place(S)
    G.build(S, p, "pony", "dun", socks=("HL", "HR"), blaze=0.022, hairs=1.3)
    HH.dust(S, hits, go, b, r=0.34, k=0.34, color=(0.44, 0.36, 0.27), per=4, back=1.5, life=1.6)
    joins.gust(S, "C19", "out", HT.dusty(), n=520, size=(0.002, 0.012), seed=9)
    HH.shade_sheet(S, "C19", "out", color=(0.33, 0.235, 0.145), dense=0.985, span=12)


STAGES = {"ready": ready, "bolt": bolt}
