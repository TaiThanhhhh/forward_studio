"""Các sân khấu phòng tập nhìn ra phố gió của phim `treadmill`."""
import math

import moves
import places
import props as Q
from mathutils import Matrix, Vector
from props import Kit, col
from treadmill_kit import (
    EXTRA_ROAD,
    FPS,
    NEIGHBOR,
    PRIYA_IN,
    PRIYA_OUT,
    SAM,
    blowing_leaves,
    bow_wave_arcs,
    coin_prop,
    gym_fan,
    gym_window,
    mist_ribbons,
    ramp,
    sweat_beads,
)

TOP = 0.185  # matches props.treadmill().top


def _treadmill_runner(S, name, look, at=(0, 0, 0), yaw=0.0, speed=2.9, effort=0.2,
                      face="calm", keys=(), seed=7, size=1.0, belt_fn=None, extra_mv=None):
    """Run in place cleanly on top of a treadmill deck (z = 0.185)."""
    mv = moves.treadmill(speed, frm=(at[0], at[1], at[2] + TOP), yaw=yaw, effort=effort, face=face, seed=seed)
    if extra_mv:
        extra_mv(mv)
    S.person(name, look=look, keys=keys, seed=seed, size=size, **mv)
    return mv


def c01_gym(S):
    """Hook: Sam runs smoothly inside calm gym; through panoramic window Priya fights windy avenue in sync."""
    f0, ease_f = S.f("C01", 0), S.f("C01", "easier")
    sam_mv = _treadmill_runner(
        S, "sam", SAM, at=(0.0, 0.0, 0.0), yaw=0.0, speed=2.9, effort=0.14, face="calm",
        keys=[
            (f0, {**moves.mood("calm", 0.7), "look": (2.2, -1.8, 1.48)}, 6),
            (ease_f, {**moves.mood("joy", 0.25), "look": (4.5, -0.5, 1.38)}, 8),
        ],
        seed=7,
    )
    # Priya outside running in place-illusion along windy avenue right past the clear window glass
    priya_mv = moves.run(
        2.9, in_place=True, frm=(4.35, 0.42, 0.0), yaw=0.0, effort=0.82, face="strain", seed=12
    )
    S.person(
        "priya", look=PRIYA_OUT, seed=12, size=0.94,
        keys=[(f0, {**moves.mood("strain", 0.85), "jaw": 0.28, "brow": 0.65}, 5)],
        **priya_mv,
    )
    # Register ALL tracks before ghost return
    S.track("sam_feet", lambda g: Vector((0.0, 0.0, TOP + 0.14)))
    S.track("pair_mid", lambda g: Vector((1.28, 0.16, 1.32)))
    if S.ghost:
        return

    gym_window(S, people_bg=True)
    tm = Q.treadmill("sam_tm", (0.0, 0.0, 0.0), 0.0)
    tm.run(S, sam_mv.belt)
    Q.treadmill("side_tm", (-1.55, 0.25, 0.0), 0.0)
    # Visible winter gusts sweeping past Priya outside window
    mist_ribbons(S, "c01_gust", count=16, color=(0.86, 0.93, 1.0), glow=0.85, alpha=0.12,
                 length=2.8, width=0.008, speed=5.8, origin=(4.35, 0.15, 1.15), spread=(0.9, 1.3), part_x=0.32, seed=3)
    blowing_leaves(S, "c01_leaves", window_x=3.25, count=10, at_y=0.2, gust_fn=lambda _g: 0.75, seed=5)


def c02_belt(S):
    """Neighbor points knowingly at Sam's belt; cut to side macro of Sam's calf & thigh pushing belt back."""
    f0, belt_f, but_f = S.f("C02", 0), S.f("C02", "belt"), S.f("C02", "but")
    sam_look = {
        **SAM,
        "xray": {
            "at": ["hipR", "kneeR", "ankleR"],
            "r": 0.14,
            "amount": [(0, 0.0), (S.l("C02", "but"), 0.0), (S.l("C02", "but") + 10, 0.85)],
            "show": ["bone", "muscle"],
            "glass": 0.85,
            "fire": {
                "at": ["hipR", "kneeR", "ankleR"],
                "r": 0.10,
                "amount": [(0, 0.0), (S.l("C02", "but") + 4, 0.92)],
                "power": 1.6,
                "color": "#ff7a2a",
            },
        },
    }
    sam_mv = _treadmill_runner(
        S, "sam", sam_look, at=(0.0, 0.0, 0.0), yaw=0.0, speed=2.85, effort=0.22, face="calm",
        keys=[
            (f0, {**moves.mood("doubt", 0.55), "look": (-1.35, 0.0, 1.48)}, 6),
            (but_f, {**moves.mood("focus", 0.65), "look": (0.0, -1.8, 0.45)}, 6),
        ],
        seed=7,
    )
    # Neighbor on adjacent treadmill pointing at Sam's belt with left hand (no cross-body reach!)
    nb_mv = moves.treadmill(1.6, frm=(-1.18, 0.12, TOP), yaw=0.0, effort=0.1, face="joy", seed=19)
    moves.gesture(nb_mv, "point", f0 + 4, max(24, int(but_f - f0)), "L")
    S.person(
        "neighbor", look=NEIGHBOR, seed=19, size=0.94,
        keys=[(f0, {**moves.mood("joy", 0.65), "look": (0.0, -0.1, 0.35)}, 6),
              (belt_f, {"headr": (6, 0, -18)}, 6)],
        **nb_mv,
    )
    S.track("two_gym", lambda g: Vector((-0.72, 0.05, 1.24)))
    S.track("sam_belt", lambda g: Vector((0.0, 0.05, TOP + 0.12)))
    S.track("sam_leg", lambda g: S.joint("sam", "kneeR", g) + Vector((0.0, 0.0, -0.06)))
    if S.ghost:
        return

    gym_window(S, people_bg=False)
    tm1 = Q.treadmill("sam_tm", (0.0, 0.0, 0.0), 0.0)
    tm1.run(S, sam_mv.belt)
    tm2 = Q.treadmill("nb_tm", (-1.18, 0.12, 0.0), 0.0)
    tm2.run(S, nb_mv.belt)


def c04_window(S):
    """Sam holds palm out feeling nothing; presses palm to cold window as leaves & cup slap glass; cut to Priya's glowing thigh."""
    f0, miss_f, inv_f, eight_f = S.f("C04", 0), S.f("C04", "missing"), S.f("C04", "invisible"), S.f("C04", "eight")
    # Sam stands slightly closer to window wall (x=2.70) facing East window (yaw=90 so his front faces +x!)
    sam_mv = moves.stand("curious", seed=7, at=(2.68, 0.0, 0.0), yaw=90.0, face="curious")
    # Right hand reaches straight forward toward the glass (+x) with zero cross-body Twist
    sam_mv.but("R", **moves.hand_on(
        lambda g: Vector((2.68 + 0.42 + 0.11 * ramp(g, inv_f - 4, inv_f + 8), -0.14, 1.38 + 0.04 * ramp(g, miss_f, inv_f))),
        "R", root=sam_mv["root"], body=sam_mv.pose,
    ))
    S.person(
        "sam", look=SAM, seed=7,
        keys=[
            (f0, {**moves.mood("curious", 0.72), "look": (3.25, -0.1, 1.42)}, 6),
            (inv_f, {**moves.mood("surprise", 0.65), "look": (4.65, 0.0, 1.38)}, 6),
        ],
        **sam_mv,
    )
    priya_look = {
        **PRIYA_OUT,
        "xray": {
            "at": ["hipR", "kneeR", "ankleR"],
            "r": 0.15,
            "amount": [(0, 0.0), (S.l("C04", "eight") - 4, 0.0), (S.l("C04", "eight") + 8, 0.92)],
            "show": ["bone", "muscle"],
            "glass": 0.88,
            "fire": {
                "at": ["hipR", "kneeR"],
                "r": 0.11,
                "amount": [(0, 0.0), (S.l("C04", "eight"), 1.0)],
                "power": 2.2,
                "color": "#ff6a22",
            },
        },
    }
    priya_mv = moves.run(3.15, in_place=True, frm=(4.85, 0.05, 0.0), yaw=0.0, effort=0.88, face="strain", seed=12)
    S.person("priya", look=priya_look, seed=12, size=0.94, **priya_mv)

    S.track("sam_palm", lambda g: S.joint("sam", "handR", g))
    S.track("glass_palm", lambda g: Vector((3.25, -0.10, 1.40)))
    S.track("priya_thigh", lambda g: S.joint("priya", "kneeR", g) + Vector((0.0, 0.0, 0.18)))
    if S.ghost:
        return

    gym_window(S, people_bg=False)
    Q.treadmill("tm_near", (1.25, -1.25, 0.0), 0.0)
    blowing_leaves(S, "c04_leaves", window_x=3.25, count=14, at_y=-0.05, gust_fn=lambda g: ramp(g, inv_f - 6, inv_f + 8), seed=11)
    mist_ribbons(S, "c04_gust", count=18, color=(0.82, 0.92, 1.0), glow=0.85, alpha=0.12,
                 length=2.8, width=0.008, speed=5.5, origin=(4.85, 0.0, 1.15), spread=(0.9, 1.2), part_x=0.40, seed=15)
    # Single glowing air-resistance strand tugging against Priya's thigh
    strand_m = col("c04_strand", (1.0, 0.42, 0.14), glow=4.5, rough=0.2)
    k = Kit().tube([(4.85, -0.78, 0.92), (4.85, -0.12, 0.88)], 0.014, strand_m, n=8)
    ob = k.ob("c04_pull_strand")
    S.value(ob, "hide_render", lambda g: g < eight_f - 4)


def c09_still(S):
    """Quiet gym: calm motionless dust/mist motes hanging in warm window light around Sam."""
    f0, still_f = S.f("C09", 0), S.f("C09", "still")
    sam_mv = _treadmill_runner(
        S, "sam", SAM, at=(0.0, 0.0, 0.0), yaw=0.0, speed=2.85, effort=0.14, face="calm",
        keys=[
            (f0, {**moves.mood("calm", 0.85), "look": (0.0, -2.5, 1.48)}, 6),
            (still_f, {**moves.mood("relief", 0.65), "look": (1.2, -1.8, 1.52)}, 8),
        ],
        seed=7,
    )
    S.track("sam_chest", lambda g: Vector((0.0, 0.0, TOP + 1.18)))
    if S.ghost:
        return

    gym_window(S, people_bg=True)
    tm = Q.treadmill("sam_tm", (0.0, 0.0, 0.0), 0.0)
    tm.run(S, sam_mv.belt)
    # Motionless calm ribbons around Sam showing zero net headwind
    mist_ribbons(S, "c09_still_air", count=16, color=(0.94, 0.90, 0.80), glow=0.75, alpha=0.11,
                 length=1.1, width=0.006, speed=0.04, origin=(0.0, -0.15, 1.32), spread=(1.2, 1.1), seed=21)
    places.dust(S, (3.2, 3.2, 2.2), 95, (0.008, 0.006, 0.006), (0.0, 0.0, 1.35), 0.0042, (1.0, 0.92, 0.78), 1.4)


def c10_compare(S):
    """Key shot: Road Sam (glowing amber mist cushion + bright thighs) vs Gym Sam (cushion dissolves & dims, smiles)."""
    f0, dis_f = S.f("C10", 0), S.f("C10", "disappears")
    road_look = {
        **SAM,
        "xray": {
            "at": ["hipR", "kneeR", "hipL", "kneeL"],
            "r": 0.16,
            "amount": [(0, 0.85)],
            "show": ["bone", "muscle"],
            "glass": 0.86,
            "fire": {"at": ["hipR", "kneeR", "hipL", "kneeL"], "r": 0.12, "amount": [(0, 1.0)], "power": 2.4, "color": "#ff621c"},
        },
    }
    gym_look = {
        **SAM,
        "xray": {
            "at": ["hipR", "kneeR", "hipL", "kneeL"],
            "r": 0.16,
            "amount": [(0, 0.82), (S.l("C10", "disappears") + 10, 0.25)],
            "show": ["bone", "muscle"],
            "glass": 0.86,
            "fire": {
                "at": ["hipR", "kneeR", "hipL", "kneeL"],
                "r": 0.12,
                "amount": [(0, 0.92), (S.l("C10", "disappears") + 10, 0.15)],
                "power": 2.2,
                "color": "#ff8838",
            },
        },
    }
    road_mv = moves.run(2.9, in_place=True, frm=(-0.92, 0.0, 0.0), yaw=0.0, effort=0.72, face="strain", seed=7)
    S.person("road_sam", look=road_look, seed=7, **road_mv)

    gym_mv = _treadmill_runner(
        S, "gym_sam", gym_look, at=(0.92, 0.0, 0.0), yaw=0.0, speed=2.9, effort=0.14, face="calm",
        keys=[
            (f0, {**moves.mood("focus", 0.55), "look": (0.92, -1.6, 1.38)}, 5),
            (dis_f, {**moves.mood("joy", 0.88), "look": (0.72, -1.9, 1.50)}, 6),
        ],
        seed=7,
    )
    moves.gesture(gym_mv, "wave", dis_f - 4, 24, "R")
    S.track("comp_mid", lambda g: Vector((0.0, 0.0, 1.18)))
    if S.ghost:
        return

    gym_window(S, people_bg=False)
    tm = Q.treadmill("gym_tm", (0.92, 0.0, 0.0), 0.0)
    tm.run(S, gym_mv.belt)
    # Dark asphalt strip under Road Sam for clean visual split
    k = Kit().box((1.25, 2.2, 0.015), (-0.92, 0.0, 0.008), places.asphalt_mat("comp_asphalt", wet=0.08))
    k.box((0.04, 1.9, 0.017), (-0.92, 0.0, 0.010), col("comp_stripe", (0.75, 0.72, 0.62), rough=0.5))
    k.ob("comp_strip")
    # Glowing amber mist cushion stays strong on Road Sam; vanishes on Gym Sam!
    bow_wave_arcs(S, "c10_road_wave", at=(-0.92, -0.25, 1.12), color=(1.0, 0.56, 0.24), glow=1.2, alpha=0.20, spread=0.44, count=6, width=0.007)
    bow_wave_arcs(
        S, "c10_gym_wave", at=(0.92, -0.25, 1.24), color=(0.82, 0.92, 1.0), glow=1.0,
        alpha_fn=lambda g: 0.16 * (1.0 - ramp(g, dis_f - 6, dis_f + 12)),
        spread=0.42, count=6, width=0.0065,
    )


def c11_sweat(S):
    """Macro: Sam sweating heavily with zero wind inside vs Priya outside dried by breeze."""
    f0, cant_f, sweat_f = S.f("C11", 0), S.f("C11", "can't"), S.f("C11", "sweat")
    sam_mv = _treadmill_runner(
        S, "sam", SAM, at=(0.0, 0.0, 0.0), yaw=0.0, speed=2.9, effort=0.58, face="tired",
        keys=[
            (f0, {**moves.mood("tired", 0.85), "jaw": 0.32, "brow": 0.55}, 5),
            (cant_f - 4, {**moves.mood("strain", 0.70), "look": (-1.2, -1.5, 1.4)}, 6),
        ],
        seed=7,
    )
    priya_mv = moves.run(2.9, in_place=True, frm=(4.75, 0.0, 0.0), yaw=0.0, effort=0.32, face="relief", seed=12)
    S.person(
        "priya", look=PRIYA_OUT, seed=12, size=0.94,
        keys=[(cant_f, {**moves.mood("relief", 0.85), "jaw": 0.14}, 6)],
        **priya_mv,
    )
    if S.ghost:
        return

    gym_window(S, people_bg=False)
    tm = Q.treadmill("sam_tm", (0.0, 0.0, 0.0), 0.0)
    tm.run(S, sam_mv.belt)
    sweat_beads(S, "sam_sweat", lambda g: S.joint("sam", "eyes", g), drop_f=sweat_f + 4, count=8, dry=False)
    sweat_beads(S, "priya_sweat", lambda g: S.joint("priya", "eyes", g), drop_f=None, count=6, dry=True)
    mist_ribbons(S, "c11_breeze", count=14, color=(0.82, 0.94, 1.0), glow=0.75, alpha=0.10,
                 length=2.2, width=0.005, speed=4.4, origin=(4.75, 0.35, 1.56), spread=(0.55, 0.35), seed=27)


def c13_tilt(S):
    """Sam turns standing gym fan toward his face, taps 1% incline (deck lifts beside coin!), speeds up in sync with Priya."""
    f0, fan_f, tilt_f, fast_f = S.f("C13", 0), S.f("C13", "fan"), S.f("C13", "tilt"), S.f("C13", "fast")
    sam_mv = _treadmill_runner(
        S, "sam", SAM, at=(0.0, 0.0, 0.0), yaw=0.0, speed=3.15, effort=0.32, face="relief",
        keys=[
            (f0, {**moves.mood("focus", 0.55), "look": (-0.95, -1.25, 1.15)}, 5),
            (fan_f, {**moves.mood("relief", 0.92), "look": (-0.35, -1.8, 1.42)}, 6),
            (fast_f, {**moves.mood("focus", 0.72), "look": (4.5, -0.4, 1.38)}, 6),
        ],
        seed=7,
    )
    priya_mv = moves.run(3.15, in_place=True, frm=(4.35, 0.42, 0.0), yaw=0.0, effort=0.72, face="focus", seed=12)
    S.person("priya", look=PRIYA_OUT, seed=12, size=0.94, **priya_mv)

    S.track("fan_face", lambda g: Vector((-0.38, -0.58, 1.32)))
    S.track("deck_front", lambda g: Vector((0.32, -0.92, 0.11)))
    S.track("pair_mid", lambda g: Vector((1.28, 0.16, 1.32)))
    if S.ghost:
        return

    gym_window(S, people_bg=True)
    tm = Q.treadmill("sam_tm", (0.0, 0.0, 0.0), 0.0)
    tm.run(S, sam_mv.belt)
    # Visible 1% lift animation (slightly exaggerated ~2.8° so it clearly reads on mobile macro!)
    S.move(
        tm.root,
        lambda g: Matrix.Translation((0.0, 0.78, 0.0))
        @ Matrix.Rotation(math.radians(-2.6 * ramp(g, tilt_f, tilt_f + 16)), 4, "X")
        @ Matrix.Translation((0.0, -0.78, 0.0)),
    )
    coin_prop("c13_coin", at=(0.48, -0.90, 0.002))
    places.soft((0.85, -1.35, 0.45), (0.42, -0.90, 0.06), 16, (1.0, 0.94, 0.84), 0.35)
    # Standing gym fan turning toward Sam
    gym_fan(
        S, "c13_fan", at=(-0.92, -1.28, 0.0), yaw=-28.0,
        spin_fn=lambda g: (g / FPS) * (4.0 + 18.0 * ramp(g, f0, fan_f + 6)),
        head_yaw_fn=lambda g: -25.0 + 25.0 * ramp(g, f0, fan_f + 6),
    )
    mist_ribbons(S, "c13_fan_air", count=14, color=(0.76, 0.94, 1.0), glow=0.95,
                 alpha_fn=lambda g: 0.14 * ramp(g, f0 + 4, fan_f + 8),
                 length=1.4, width=0.006, speed=3.8, origin=(-0.45, -0.72, 1.18), spread=(0.45, 0.42), seed=31)


def c14_loop(S):
    """Seamless loop closing frame: belt-level match to C01, rising to Sam & Priya laughing side by side; new runner outside."""
    f0, pace_f, wind_f = S.f("C14", 0), S.f("C14", "pace"), S.f("C14", "wind")
    sam_mv = _treadmill_runner(
        S, "sam", SAM, at=(0.0, 0.0, 0.0), yaw=0.0, speed=2.9, effort=0.14, face="joy",
        keys=[
            (f0, {**moves.mood("calm", 0.7), "look": (0.0, -2.0, 1.48)}, 5),
            (pace_f, {**moves.mood("joy", 0.85), "look": (-1.3, 0.0, 1.46)}, 6),
        ],
        seed=7,
    )
    priya_mv = _treadmill_runner(
        S, "priya", PRIYA_IN, at=(-1.38, 0.05, 0.0), yaw=0.0, speed=2.9, effort=0.14, face="joy", size=0.94,
        keys=[
            (f0, {**moves.mood("relief", 0.8), "look": (0.0, 0.0, 1.48)}, 6),
            (wind_f - 4, {**moves.mood("joy", 0.95), "look": (3.25, -0.2, 1.45)}, 6),
        ],
        seed=12,
    )
    # New runner outside fighting wind (looping echo of C01!)
    ext_mv = moves.run(2.9, in_place=True, frm=(4.75, 0.25, 0.0), yaw=0.0, effort=0.80, face="strain", seed=41)
    S.person("new_ext", look=EXTRA_ROAD, seed=41, **ext_mv)

    S.track("sam_feet", lambda g: Vector((0.0, 0.0, TOP + 0.14)))
    S.track("both_feet", lambda g: Vector((-0.68, 0.02, TOP + 0.14)))
    S.track("both_faces", lambda g: Vector((-0.68, 0.0, 1.46)))
    if S.ghost:
        return

    gym_window(S, people_bg=False)
    tm1 = Q.treadmill("sam_tm", (0.0, 0.0, 0.0), 0.0)
    tm1.run(S, sam_mv.belt)
    tm2 = Q.treadmill("priya_tm", (-1.38, 0.05, 0.0), 0.0)
    tm2.run(S, priya_mv.belt)
    blowing_leaves(S, "c14_leaves", window_x=3.25, count=10, at_y=0.2, gust_fn=lambda _g: 0.72, seed=43)
    mist_ribbons(S, "c14_gust", count=14, color=(0.86, 0.93, 1.0), glow=0.85, alpha=0.11,
                 length=2.6, width=0.008, speed=5.6, origin=(4.75, 0.0, 1.15), spread=(0.85, 1.2), part_x=0.32, seed=45)
    # Subtle rotating floor fan off to side completing the loop lesson
    gym_fan(S, "c14_fan", at=(1.05, -1.35, 0.0), yaw=28.0, spin_fn=lambda g: (g / FPS) * 18.0)
