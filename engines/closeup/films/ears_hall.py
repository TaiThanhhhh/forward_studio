"""Sảnh đến của phim `ears` (C15): cô gái ra khỏi cửa kính, tai bật "bốp", cả sảnh bỗng ồn ào trở lại; đứa em chạy ùa tới."""
import math

import beats
import bpy
import ears_join as J
import ears_people as H
import moves
import numpy as np
import places_in as PI
import places_kit as P
import props as Q
import real
import rig as R
from belly_pool import lettering
from mathutils import Matrix, Vector

KID = {"build": "kid", "skin": "#cf9470", "hair": "#2a1a12", "hairdo": "short", "top": "tee:#2f6f86", "bottom": "shorts:#3a3f4c", "shoes": "sneakers"}


def hall(S):
    f0, pop, loud, end = S.f("C15", 0), S.f("C15", "pop"), S.f("C15", "whole"), S.f("C15", 1.0)
    w = moves.walk(1.15, frm=(0, 1.2, 0), to=(0, -6, 0), at_f=f0 - 10, seed=3)
    stop = pop + 2
    halt = Vector(w["root"](stop).translation) if "root" in w else Vector((0, 0, 0))
    there = moves.stand(seed=3, at=(halt.x, halt.y - 0.18, 0), arms=True)
    hit = loud + 10
    her = moves.chain(w, (stop - 6, there, 20))
    open_ = lambda g, late=0: min(1.0, max(0.0, beats.stroke(hit + late, up=14, hold=10, down=None, wind=0.06)(g)))  # noqa: E731
    for q, x, late in (("R", -1, 0), ("L", 1, 4)):                                             # hai tay dang ra đón đứa em, người hơi cúi
        her = her.but(**moves.hand_on(lambda g, x=x: Vector((x * 0.20, halt.y - 0.56, 1.02)), q, had=(0.25 * -x, -0.92, -0.30), hap=(-x * 0.85, -0.1, 0.45), root=her["root"], body=her.pose, curl=0.25, w=lambda g, late=late: open_(g, late)))
    her = her.plus({"+sp": lambda g: (1.0, (10 * open_(g), 0, 0))})
    S.track("her", lambda g: S.bone("her", "head", g) @ Vector((0, -0.10, 1.50)))
    S.person("her", look=H.HER, seed=3, keys=[(f0, {"look": (0.2, -4, 1.3), **moves.mood("wince", 0.45)}, 4), (pop, {"look": (0.1, -4, 1.55), **moves.mood("surprise", 0.9)}, 4), (pop + 15, {"look": (-0.3, -4, 1.35), **moves.mood("joy", 1.0)}, 9), (loud, {"look": (-0.1, -2.0, 0.9), **moves.mood("laugh", 0.9)}, 10)], **her)
    run = moves.run(2.7, frm=(-0.55, halt.y - 3.9, 0), to=(-0.02, halt.y + 3.0, 0), at_f=0, seed=6)
    lead = hit - 2.95 / 2.7 * 30
    size = 0.70
    S.person("kid", look=KID, size=size, seed=6, keys=[(f0, {"look": (0, -3, 1.9), **moves.mood("laugh", 1.0)}, 4)], **moves.Move(run["base"], {k: (lambda g, v=v: v(g - lead)) for k, v in run["drive"].items()}, lambda g: run["root"](min(g, hit + 1) - lead)))
    spots = [(-1.55, -1.3, 78), (-1.75, -0.55, 85), (-1.65, -2.1, 65), (1.55, -1.0, -80), (1.75, -1.8, -70), (1.65, -0.2, -88)]
    for i, (x, y, yaw) in enumerate(spots):
        m = moves.stand("waiting", seed=70 + i, at=(x, halt.y + y, 0), yaw=yaw)
        m = moves.gesture(m, ("wave", "cheer", "clap")[i % 3], loud - 6 + 2 * i, 200, "R")
        S.person(f"wait{i}", look=H.CROWD[i], seed=70 + i, extra=True, **m)
    if S.ghost:
        return
    P.begin(S, far=600, exposure=0.10)
    P.dome(S, sun=(-60, 30), nishita=0.10, clouds=0.3)
    stone, wall = Q.grain("hall_floor", (0.30, 0.30, 0.29), (0.40, 0.39, 0.37), scale=7, bump=0.03, rough=0.16, coat=0.5), Q.col("hall_wall", (0.62, 0.60, 0.56), rough=0.6)
    d = halt.y + 1.25                                                               # mặt phẳng cửa kính
    PI.shell(S, -7.0, 7.0, d - 11.0, d + 7.0, 4.6, wall, stone, windows=[("W", d - 9, d + 3, 0.4, 4.0, 6, 1)])
    k, steel, glass = Q.Kit(), Q.col("hall_steel", (0.50, 0.51, 0.52), rough=0.28, metal=0.9), Q.clear_glass("door_glass", (0.90, 0.94, 0.94))
    for a, b in ((-7.0, -1.25), (1.25, 7.0)):
        for x in np.linspace(a, b, 5):
            k.box((0.06, 0.10, 2.7), (float(x), d, 1.35), steel, 0.006)
        k.box((b - a, 0.08, 0.10), ((a + b) / 2, d, 0.05), steel, 0.006)
    k.box((14.0, 0.16, 0.12), (0, d, 2.68), steel, 0.01).box((14.0, 0.14, 1.9), (0, d, 3.68), wall, 0.01)
    k.box((2.9, 0.16, 0.50), (0, d - 0.15, 3.03), Q.col("sign_board", (0.018, 0.045, 0.075), rough=0.35, coat=0.4), 0.02)
    for x in (-3.9, 3.9):                                                          # băng ghế, chậu cây, hàng rào dây
        k.box((1.6, 0.5, 0.08), (x, d - 1.2, 0.44), Q.fabric("bench", (0.10, 0.16, 0.22), 300), 0.03).box((1.5, 0.06, 0.40), (x, d - 1.2, 0.20), steel, 0.01)
    for sd in (-1, 1):
        for y in (d - 0.9, d - 2.2, d - 3.5):
            k.lathe([(0, 0), (0.15, 0), (0.15, 0.015), (0.022, 0.035), (0.022, 0.93), (0.032, 0.94), (0.032, 0.99), (0, 0.99)], steel, (1.18 * sd, y, 0), n=24)
        for y in (d - 0.9, d - 2.2):
            k.grid([[(1.18 * sd, y - 1.3 * u, 0.945 - 0.10 * math.sin(math.pi * u) + h) for u in np.linspace(0, 1, 16)] for h in (-0.025, 0.025)], Q.fabric("rope_belt", (0.42, 0.06, 0.05), 600))
    k.ob("hall_gate")
    for a, b in ((-7.0, -1.25), (1.25, 7.0)):
        Q.Kit().grid([[(x, d, z) for x in (a, b)] for z in (0.1, 2.62)], glass, False).ob(f"hall_glass{a:.0f}")
    slide = [Q.Kit().box((1.16, 0.03, 2.50), (0, 0, 1.33), glass, 0.002).box((0.05, 0.05, 2.52), (-0.58, 0, 1.33), steel, 0.005).box((0.05, 0.05, 2.52), (0.58, 0, 1.33), steel, 0.005).ob(f"hall_slide{i}") for i in (0, 1)]
    for sd, ob in zip((-1, 1), slide, strict=True):
        S.move(ob, lambda g, sd=sd: Vector((sd * (0.62 + 1.12 * (1 - beats.ease((g - f0 - 34) / 30))), d + 0.09, 0)))
    lettering("ARRIVALS", Q.mat("sign_white", lambda n: R.solid(n, (1.0, 0.86, 0.58), rough=0.5, glow=3.0)), (0, d - 0.24, 2.90), 0.27)
    for y in np.arange(d - 8, d + 5, 2.6):                                         # đèn trần
        for x in (-3.0, 0.0, 3.0):
            li = P.soft((x, float(y), 4.5), (x, float(y), 0), 42, (1.0, 0.94, 0.84), 1.2)
            li.visible_camera = False
    case = Q.Kit()
    for i, (x, y, c) in enumerate(((-2.15, -1.0, (0.40, 0.07, 0.06)), (2.20, -1.4, (0.05, 0.22, 0.30)), (2.25, 0.1, (0.50, 0.36, 0.08)))):
        shell_ = Q.col(f"case{i}", c, rough=0.38, coat=0.3)
        case.box((0.42, 0.25, 0.60), (x, halt.y + y, 0.37), shell_, 0.05)
        for j in range(6):
            case.box((0.016, 0.262, 0.52), (x - 0.15 + 0.06 * j, halt.y + y, 0.37), shell_, 0.006)
        case.tube([(x - 0.11, halt.y + y + 0.08, 0.66), (x - 0.11, halt.y + y + 0.08, 1.0), (x + 0.11, halt.y + y + 0.08, 1.0), (x + 0.11, halt.y + y + 0.08, 0.66)], 0.010, steel, n=10)
    case.ob("cases")
    P.soft((1.4, halt.y - 2.2, 2.3), (0, halt.y, 1.45), 46, (1.0, 0.90, 0.78), 1.2)
    real.mood(bpy.context.scene, Vector((0, halt.y - 0.1, 1.50)))
    J.lamp(S, "C15", "in")
    _ = end


STAGES = {"hall": hall}
__all__ = ["STAGES", "Matrix"]
