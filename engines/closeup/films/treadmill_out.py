"""Các sân khấu đường phố, gió ngược, nấp gió và nhóm pacer marathon của phim `treadmill`."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import smoke_kit as K
from mathutils import Euler, Matrix, Vector
from props import Kit, col
from treadmill_kit import (
    EXTRA_ROAD,
    FPS,
    LEAD_RUNNER,
    PACER,
    PRIYA_OUT,
    SAM,
)


def _moving_road_props(S, name, speed=2.9, y_span=6.0):
    """Painted lane dashes, a fallen autumn leaf, and a small toy car carried backward under Sam's belt-road."""
    k_dash = Kit().box((0.12, 0.85, 0.006), (0.0, 0.0, 0.003), col(f"{name}_dash", (0.78, 0.74, 0.62), rough=0.5))
    dashes = []
    for i in range(5):
        ob = k_dash.ob(f"{name}_dash{i}") if i == 0 else None
        if i > 0:
            ob = dashes[0].copy()
            ob.name = f"{name}_dash{i}"
            ob.animation_data_clear()
            bpy.context.scene.collection.objects.link(ob)
        S.move(ob, lambda g, i=i: Vector((0.36, (((g / FPS) * speed + i * 1.45) % y_span) - y_span * 0.5, 0.004)))
        dashes.append(ob)

    # Autumn leaf streaming backward
    kl = Kit().grid(
        [[(-0.045 + 0.09 * u, 0.030 * math.sin(u * math.pi) * v, 0.006) for v in (-1, 0, 1)] for u in (0.0, 0.5, 1.0)],
        col(f"{name}_leaf_mat", (0.64, 0.30, 0.08), rough=0.6),
    )
    leaf = kl.ob(f"{name}_leaf")
    S.move(leaf, lambda g: Matrix.Translation((-0.34, (((g / FPS) * speed + 0.9) % y_span) - y_span * 0.5, 0.010))
           @ Euler((0, 0, g * 0.08)).to_matrix().to_4x4())

    # Small red toy car gliding backward beside feet (charming visual metaphor from script!)
    kt = Kit()
    red = col(f"{name}_toy_red", (0.72, 0.14, 0.10), rough=0.25, coat=0.8)
    blk = col(f"{name}_toy_blk", (0.02, 0.02, 0.025), rough=0.6)
    kt.box((0.085, 0.18, 0.040), (0, 0, 0.032), red, 0.010)
    kt.box((0.074, 0.10, 0.034), (0, 0.01, 0.062), red, 0.008)
    for sx in (-0.042, 0.042):
        for sy in (-0.055, 0.055):
            kt.lathe([(0.018, -0.008), (0.018, 0.008)], blk, (sx, sy, 0.018), "X", 12)
    toy = kt.ob(f"{name}_toycar")
    S.move(toy, lambda g: Vector((-0.54, (((g / FPS) * speed + 2.6) % y_span) - y_span * 0.5, 0.004)))


def c03_road(S):
    """Match cut landing foot onto asphalt; road lane marks, leaf, and toy car stream past as Sam hops once onto same spot."""
    f0, road_f = S.f("C03", 0), S.f("C03", "road")
    run_mv = moves.run(2.85, in_place=True, frm=(0.0, 0.0, 0.0), yaw=0.0, effort=0.20, face="curious", seed=7)
    S.person(
        "sam", look=SAM, seed=7,
        keys=[
            (f0, {**moves.mood("curious", 0.65), "look": (0.0, -0.6, 0.25)}, 5),
            (road_f, {**moves.mood("surprise", 0.72), "look": (-0.35, -0.4, 0.15)}, 5),
        ],
        **run_mv,
    )
    S.track("sam_feet", lambda g: Vector((0.0, 0.0, 0.14)))
    S.track("sam_hip", lambda g: S.joint("sam", "belly", g))
    S.shutter = 0.18
    if S.ghost:
        return

    places.city_street(S, weather="dry", time="morning", on="road", style="shops", people=0, cars=False)
    places.soft((2.2, -3.4, 2.0), (0.0, 0.0, 1.1), 85, (1.0, 0.90, 0.78), 2.0)
    _moving_road_props(S, "c03", speed=2.85)
    places.haze(S)


def c05_wind(S):
    """Outside on windy avenue: Sam shoves visible glowing mist bow wave aside; vortex swirls trail behind him & Priya."""
    f0, every_f = S.f("C05", 0), S.f("C05", "every")
    sam_mv = moves.run(3.15, frm=(0.0, 2.5), to=(0.0, -9.5), start=f0 - 12, seed=7, face="focus", effort=0.45)
    priya_mv = moves.run(3.15, frm=(-1.05, 3.15), to=(-1.05, -8.85), start=f0 - 12, seed=12, face="strain", effort=0.65)
    S.person(
        "sam", look=SAM, seed=7,
        keys=[
            (f0, {**moves.mood("focus", 0.75), "look": (0.0, -6.0, 1.38)}, 5),
            (every_f, {**moves.mood("strain", 0.55), "jaw": 0.22}, 6),
        ],
        **sam_mv,
    )
    S.person("priya", look=PRIYA_OUT, seed=12, size=0.94, **priya_mv)

    S.track("sam_mid", lambda g: sam_mv["root"](g).translation + Vector((0.0, 0.0, 1.18)))
    if S.ghost:
        return

    places.city_street(S, weather="dry", time="morning", on="road", style="shops", people=4, cars=False)
    places.soft((2.4, -3.5, 2.2), (0.0, 0.0, 1.2), 75, (1.0, 0.88, 0.74), 2.0)
    chest = lambda g: sam_mv["root"](g).translation + Vector((0.0, 0.0, 1.14))  # noqa: E731
    K.slab(S, "c05_air", K.Flow(**K.BODY), 0.25, chest, lines=np.linspace(-3.6, 3.6, 27), box=(-4.2, 9.0, -3.8, 3.8), px=95, alpha=0.85)
    # Pedestrian with scarf on sidewalk edge for background life
    S.person("scarf_ped", look=EXTRA_ROAD, seed=29, extra=True,
             **moves.walk(1.1, frm=(2.8, -1.5), to=(2.8, -5.5), start=f0 - 10, seed=29))
    places.haze(S)


def c07_draft(S):
    """Priya slips 1 m behind Sam; glowing bow wave shields her calm pocket where a white feather floats nearly still!"""
    f0, hide_f, gone_f = S.f("C07", 0), S.f("C07", "hide"), S.f("C07", "gone")
    sam_mv = moves.run(3.15, frm=(0.0, 2.2), to=(0.0, -10.5), start=f0 - 14, seed=7, face="strain", effort=0.68)
    # Priya tucks cleanly 1.05 m behind Sam (+y behind him since running toward -y!)
    priya_mv = moves.run(3.15, frm=(0.05, 3.28), to=(0.05, -9.42), start=f0 - 14, seed=12, face="joy", effort=0.16)
    S.person(
        "sam", look=SAM, seed=7,
        keys=[(f0, {**moves.mood("strain", 0.72), "jaw": 0.28, "brow": 0.52}, 5)],
        **sam_mv,
    )
    S.person(
        "priya", look=PRIYA_OUT, seed=12, size=0.94,
        keys=[
            (f0, {**moves.mood("curious", 0.7), "look": (0.0, 0.0, 1.38)}, 5),
            (hide_f, {**moves.mood("joy", 0.90), "look": (0.15, -1.2, 1.44)}, 6),
            (gone_f - 6, {**moves.mood("relief", 0.92)}, 6),
        ],
        **priya_mv,
    )
    S.track("draft_mid", lambda g: sam_mv["root"](g).translation + Vector((0.0, 0.55, 1.05)))
    S.track("pocket", lambda g: sam_mv["root"](g).translation + Vector((0.04, 0.52, 1.36)))
    if S.ghost:
        return

    places.city_street(S, weather="dry", time="morning", on="road", style="shops", people=3, cars=False)
    places.soft((2.6, -4.0, 2.2), (0.0, -2.0, 1.2), 75, (1.0, 0.90, 0.76), 2.0)
    chest = lambda g: sam_mv["root"](g).translation + Vector((0.0, 0.0, 1.10))  # noqa: E731
    K.slab(S, "c07_air", K.Flow(wide=1.28, sep=0.05, churn=0.55), 0.27, chest, lines=np.linspace(-3.4, 3.4, 27), box=(-4.0, 9.0, -3.6, 3.6), px=95, alpha=0.85)
    places.soft((1.6, -9.0, 1.9), (0.0, -7.0, 1.4), 60, (1.0, 0.86, 0.72), 1.2)
    # Floating white feather hovering calmly inside the slipstream pocket between Sam & Priya!
    fe = Q.feather("draft_feather", length=0.22)
    S.move(
        fe.root,
        lambda g, sam_mv=sam_mv: Matrix.Translation(
            sam_mv["root"](g).translation + Vector((0.08, 0.56, 1.40 + 0.03 * math.sin(g / FPS * 2.2)))
        )
        @ Euler((0.12 * math.sin(g / FPS * 1.8), 0.18, 0.4 + 0.1 * math.cos(g / FPS * 1.4))).to_matrix().to_4x4(),
    )
    places.haze(S)


def c08_pacers(S):
    """Arrow formation of dark-kit pacers shielding white-kit marathon lead runner — STRICTLY from behind, zero faces/logos!"""
    f0 = S.f("C08", 0)
    spd = 3.85
    # Lead runner in white right inside the arrow tip (running toward -y into dawn light)
    lead_mv = moves.run(spd, frm=(0.0, 56.0), to=(0.0, 40.0), start=f0 - 16, seed=11, face="focus", effort=0.22)
    S.person("lead", look=LEAD_RUNNER, seed=11, **lead_mv)

    # Classic V-arrow formation of 5 pacers shielding the lead runner from headwind
    pacer_offsets = [
        (0.0, -1.35),    # front point
        (-0.85, -0.78),  # front left
        (0.85, -0.78),   # front right
        (-1.45, 0.05),   # wing left
        (1.45, 0.05),    # wing right
    ]
    for i, (ox, oy) in enumerate(pacer_offsets):
        pmv = moves.run(spd, frm=(ox, 56.0 + oy), to=(ox, 40.0 + oy), start=f0 - 16, seed=30 + i, face="focus", effort=0.35)
        S.person(f"pacer_{i}", look=PACER, seed=30 + i, extra=True, **pmv)

    S.track("lead_pos", lambda g: lead_mv["root"](g).translation + Vector((0.0, 0.0, 0.85)))
    if S.ghost:
        return

    places.city_street(S, weather="dry", time="dawn", on="road", style="shops", event="race", people=0, cars=False)
    places.soft((0.0, 36.0, 4.5), (0.0, 52.0, 1.2), 180, (1.0, 0.72, 0.44), 3.6)
    places.soft((1.5, 58.5, 2.8), (0.0, 53.0, 1.1), 170, (0.72, 0.86, 1.0), 2.4)
    pack = lambda g: lead_mv["root"](g).translation + Vector((0.0, -0.15, 1.05))  # noqa: E731
    K.slab(S, "c08_air", K.Flow(wide=0.98, sep=0.35, churn=0.5, u=0.06), 1.80, pack, lines=np.linspace(-1.9, 1.9, 30), box=(-2.2, 3.0, -2.0, 2.0), px=230, alpha=0.8)
    places.haze(S)
