"""Các sân khấu đường phố, gió ngược, nấp gió và nhóm pacer marathon của phim `treadmill`."""
import math

import bpy
import moves
import places
import props as Q
from mathutils import Euler, Matrix, Vector
from props import Kit, col
from treadmill_kit import (
    EXTRA_ROAD,
    FPS,
    LEAD_RUNNER,
    PACER,
    PRIYA_OUT,
    SAM,
    mist_ribbons,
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
    f0, road_f, moves_f = S.f("C03", 0), S.f("C03", "road"), S.f("C03", "moves")
    run_mv = moves.run(2.85, in_place=True, frm=(0.0, 0.0, 0.0), yaw=0.0, effort=0.20, face="curious", seed=7)
    hop_mv = moves.jump(moves_f - 4, height=0.24, at=(0.0, 0.0, 0.0), yaw=0.0)
    hero_mv = moves.chain(run_mv, (moves_f - 4, hop_mv, 6))
    S.person(
        "sam", look=SAM, seed=7,
        keys=[
            (f0, {**moves.mood("curious", 0.65), "look": (0.0, -0.6, 0.25)}, 5),
            (road_f, {**moves.mood("surprise", 0.72), "look": (-0.35, -0.4, 0.15)}, 5),
        ],
        **hero_mv,
    )
    S.track("sam_feet", lambda g: Vector((0.0, 0.0, 0.14)))
    S.track("sam_hip", lambda g: S.joint("sam", "belly", g))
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
    # Bow wave anchored dynamically to Sam's chest moving down the avenue (delicate translucent ribbons!)
    from treadmill_kit import _alpha_mat  # noqa: PLC0415
    bow_m = _alpha_mat("c05_bow_m", (0.76, 0.90, 1.0), strength=1.05, rough=0.3)
    bow_m.node_tree.nodes["alpha"].outputs[0].default_value = 0.16
    for i in range(6):
        zf = (i - 2.5) * 0.15
        for side in (-1, 1):
            pts = [
                (side * (0.08 + 0.06 * s), -0.35 + 0.24 * s, zf)
                if s < 2
                else (side * (0.18 + 0.50 * ((s - 1) / 5.0) ** 0.78), -0.10 + 0.30 * (s - 1), zf + 0.03 * math.sin(s + i))
                for s in range(7)
            ]
            ob = Kit().tube(pts, 0.007, bow_m, n=6).ob(f"c05_arc_{i}_{side}")
            S.move(ob, lambda g, sam_mv=sam_mv: sam_mv["root"](g).translation + Vector((0.0, 0.0, 1.12)))
    # Trailing mist ribbons swirling behind Sam
    mist_ribbons(S, "c05_mist", count=18, color=(0.82, 0.92, 1.0), glow=0.85, alpha=0.12,
                 length=2.8, width=0.007, speed=4.8, origin=(0.0, -3.5, 1.2), spread=(2.0, 1.4), part_x=0.45, seed=17)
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
    # Protective aerodynamic envelope wrapping BOTH runners from Sam's chest (clear of Priya's face!)
    from treadmill_kit import _alpha_mat  # noqa: PLC0415
    bow_m = _alpha_mat("c07_env", (0.68, 0.88, 1.0), strength=1.0, rough=0.3)
    bow_m.node_tree.nodes["alpha"].outputs[0].default_value = 0.14
    for i in range(5):
        zf = (i - 2.0) * 0.13 - 0.10
        for side in (-1, 1):
            pts = [
                (side * 0.12, -0.45, zf),
                (side * 0.52, -0.05, zf),
                (side * 0.68, 0.55, zf),
                (side * 0.64, 1.25, zf),
                (side * 0.42, 1.85, zf),
                (side * 0.16, 2.25, zf),
            ]
            ob = Kit().tube(pts, 0.0065, bow_m, n=6).ob(f"c07_arc_{i}_{side}")
            S.move(ob, lambda g, sam_mv=sam_mv: sam_mv["root"](g).translation + Vector((0.0, 0.0, 1.02)))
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
    f0, one_f = S.f("C08", 0), S.f("C08", "one")
    spd = 3.85
    # Lead runner in white right inside the arrow tip (running toward -y into dawn light)
    lead_mv = moves.run(spd, frm=(0.0, 2.0), to=(0.0, -14.0), start=f0 - 16, seed=11, face="focus", effort=0.22)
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
        pmv = moves.run(spd, frm=(ox, 2.0 + oy), to=(ox, -14.0 + oy), start=f0 - 16, seed=30 + i, face="focus", effort=0.35)
        S.person(f"pacer_{i}", look=PACER, seed=30 + i, extra=True, **pmv)

    S.track("lead_pos", lambda g: lead_mv["root"](g).translation + Vector((0.0, 0.0, 0.85)))
    if S.ghost:
        return

    places.city_street(S, weather="dry", time="dawn", on="road", style="shops", event="race", people=0, cars=False)
    places.soft((0.0, -18.0, 4.5), (0.0, -2.0, 1.2), 180, (1.0, 0.72, 0.44), 3.6)
    places.soft((1.5, 4.5, 2.6), (0.0, -1.0, 1.1), 85, (0.72, 0.86, 1.0), 2.4)
    # Dawn mist arrow envelope wrapping the pacer pack and leaving a calm pocket around lead runner
    from treadmill_kit import _alpha_mat  # noqa: PLC0415
    env_m = _alpha_mat("c08_env", (0.98, 0.82, 0.62), strength=1.0, rough=0.35)
    env_m.node_tree.nodes["alpha"].outputs[0].default_value = 0.15
    for i in range(5):
        zf = 0.55 + i * 0.24
        for side in (-1, 1):
            pts = [
                (side * 0.12, -1.95, zf),
                (side * 1.15, -1.15, zf),
                (side * 1.85, -0.05, zf),
                (side * 1.95, 1.05, zf),
                (side * 1.45, 2.15, zf),
            ]
            ob = Kit().tube(pts, 0.008, env_m, n=6).ob(f"c08_wave_{i}_{side}")
            S.move(ob, lambda g, lead_mv=lead_mv: lead_mv["root"](g).translation + Vector((0.0, 0.0, 0.0)))
    # Subtle glow halo around white lead runner's calm pocket on "one man"
    pocket_m = _alpha_mat("c08_pocket", (1.0, 0.86, 0.66), strength=0.95, rough=0.4)
    pocket_m.node_tree.nodes["alpha"].outputs[0].default_value = 0.24
    ring = Kit().lathe([(0.56, 0.0), (0.585, 0.0), (0.585, 0.025), (0.56, 0.025)], pocket_m, n=32).ob("c08_calm_ring")
    S.move(ring, lambda g, lead_mv=lead_mv: lead_mv["root"](g).translation + Vector((0.0, 0.0, 0.04)))
    S.value(ring, "hide_render", lambda g: g < one_f - 6)
    places.haze(S)
