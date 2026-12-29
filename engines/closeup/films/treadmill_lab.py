"""Các sân khấu phòng ống gió và phòng thí nghiệm nhiệt độ cao của phim `treadmill`."""
import math

import moves
import places
from mathutils import Matrix, Vector
from props import Kit, col
from treadmill_kit import (
    CYC_LEFT,
    CYC_RIGHT,
    FPS,
    RESEARCHER,
    TUNNEL_RUNNER,
    glowing_heart_orb,
    gym_fan,
    mist_ribbons,
    packed_mist_balls,
    ramp,
    spin_bike,
)

TOP = 0.185


def _oxygen_mask(S, head_fn):
    """Simple modern sports lab oxygen mask & flexible hose hiding the tunnel runner's face."""
    blk = col("oxy_mask_blk", (0.04, 0.045, 0.052), rough=0.35)
    teal = col("oxy_mask_teal", (0.14, 0.56, 0.72), rough=0.32, coat=0.4)
    k = Kit()
    k.lathe([(0.0, -0.055), (0.052, -0.038), (0.064, 0.015), (0.0, 0.015)], teal, (0.0, -0.035, -0.032), "Y", 20)
    k.box((0.042, 0.028, 0.042), (0.0, -0.11, -0.038), blk, 0.008)
    k.tube([(0.0, -0.12, -0.038), (0.04, -0.18, -0.14), (0.12, -0.16, -0.34)], 0.016, blk, n=8)
    ob = k.ob("oxy_mask")
    S.move(ob, lambda g: Matrix.Translation(head_fn(g)))
    return ob


def _speed_dial(S, name, at=(1.32, -1.05, 1.32), needle_fn=None):
    """Clear 1→2 wind-speed dial beside observation window in wind tunnel."""
    blk = col(f"{name}_blk", (0.03, 0.032, 0.036), rough=0.4, metal=0.5)
    face = col(f"{name}_face", (0.90, 0.92, 0.94), rough=0.25, glow=0.4)
    red = col(f"{name}_red", (0.92, 0.18, 0.08), rough=0.25, glow=1.6)
    green = col(f"{name}_grn", (0.16, 0.72, 0.36), rough=0.3, glow=0.8)
    k = Kit()
    k.box((0.36, 0.08, 0.44), (0, 0, 0), blk, 0.02)
    k.lathe([(0, -0.042), (0.13, -0.042), (0.13, -0.048), (0, -0.048)], face, (0, 0, 0.02), "Y", 32)
    # Green zone (1x) left, Red zone (2x) right
    k.box((0.055, 0.008, 0.022), (-0.058, -0.050, 0.095), green, 0.003, (0, 0.55, 0))
    k.box((0.055, 0.008, 0.022), (0.058, -0.050, 0.095), red, 0.003, (0, -0.55, 0))
    k.ob(f"{name}_body", None, at)
    kn = Kit().box((0.012, 0.008, 0.105), (0, -0.056, 0.042), red, 0.002)
    needle = kn.ob(f"{name}_needle", None, (at[0], at[1], at[2] + 0.02))
    if needle_fn is not None:
        S.move(needle, lambda g: Matrix.Translation((at[0], at[1], at[2] + 0.02)) @ Matrix.Rotation(math.radians(needle_fn(g)), 4, "Y"))
    return needle


def c06_tunnel(S):
    """Wind tunnel: fan ramps up, dial goes 1→2, packed mist balls hit chest 1x → 4x together!"""
    _f0, dbl_f, four_f = S.f("C06", 0), S.f("C06", "double"), S.f("C06", "four")
    runner_mv = moves.treadmill(3.0, frm=(0.0, 0.0, TOP), yaw=0.0, effort=0.78, face="focus", seed=17)
    S.person("runner", look=TUNNEL_RUNNER, seed=17, **runner_mv)
    # Researcher operating dial beside observation glass (cleanly to side of dial so face is visible!)
    res_mv = moves.stand("waiting", seed=23, at=(1.55, -0.45, 0.0), yaw=-38.0, face="focus")
    res_mv.but("L", **moves.hand_on(lambda _g: Vector((1.18, -0.58, 1.24)), "L", root=res_mv["root"], body=res_mv.pose))
    S.person("researcher", look=RESEARCHER, seed=23, size=0.94, **res_mv)

    S.track("tunnel_mid", lambda g: Vector((0.0, 0.0, TOP + 1.12)))
    S.track("dial_focus", lambda g: Vector((1.24, -0.56, 1.34)))
    S.track("tunnel_chest", lambda g: Vector((0.0, -0.15, TOP + 1.16)))
    if S.ghost:
        return

    ns = places.wind_tunnel(S, kind="sport", wind=26.0, treadmill=True)
    if ns.treadmill:
        ns.treadmill.run(S, runner_mv.belt)
    _oxygen_mask(S, lambda g: S.joint("runner", "eyes", g))
    # Dial needle swings smoothly from 1 (-42°) to 2 (+42°) on "double"
    _speed_dial(S, "wt_dial", at=(1.10, -0.58, 1.32), needle_fn=lambda g: -42.0 + 84.0 * ramp(g, dbl_f - 4, dbl_f + 12))
    # Packed mist balls: 1 before "double", 4 hitting chest together on "four"!
    packed_mist_balls(
        S, "c06_balls",
        count_fn=lambda g: 1.0 if g < four_f - 4 else 4.0,
        origin=(0.0, -0.18, TOP + 1.18),
        color=(0.74, 0.90, 1.0),
        glow=3.6,
    )
    mist_ribbons(S, "c06_wind", count=18, color=(0.78, 0.92, 1.0), glow=0.85, alpha=0.12,
                 length=3.2, width=0.007, speed=6.4, origin=(0.0, 0.0, 1.2), spread=(1.6, 1.5), part_x=0.42, seed=29)
    places.soft((-1.4, -2.8, 2.2), (0.0, 0.0, 1.2), 75, (1.0, 0.90, 0.76), 1.8)


def c12_heat(S):
    """Orange heat lab: two cyclists side by side; left heart races +16% sweating, right heart stays steady +4% with cooling fan!"""
    f0, heart_f, fan_f = S.f("C12", 0), S.f("C12", "hearts"), S.f("C12", "four")
    left_look = {
        **CYC_LEFT,
        "xray": {
            "at": "chest",
            "r": 0.14,
            "amount": [(0, 0.0), (S.l("C12", "hearts") - 4, 0.0), (S.l("C12", "hearts") + 8, 0.90)],
            "show": ["bone", "heart"],
            "glass": 0.85,
        },
    }
    right_look = {
        **CYC_RIGHT,
        "xray": {
            "at": "chest",
            "r": 0.14,
            "amount": [(0, 0.0), (S.l("C12", "hearts") - 4, 0.0), (S.l("C12", "hearts") + 8, 0.90)],
            "show": ["bone", "heart"],
            "glass": 0.85,
        },
    }
    # Place cyclists cleanly on spin bikes (seated pose) side by side
    l_mv = moves.cycle(3.6, at=(-0.72, 0.0, 0.0), yaw=0.0, face="strain", seed=13)
    # Lock root in place for stationary indoor spin bike while legs keep pedaling!
    l_mv["root"] = lambda _g: Matrix.Translation((-0.72, 0.0, 0.0))
    S.person(
        "cyc_left", look=left_look, seed=13,
        keys=[(f0, {**moves.mood("strain", 0.88), "jaw": 0.36, "brow": 0.65}, 6)],
        **l_mv,
    )
    r_mv = moves.cycle(3.6, at=(0.72, 0.0, 0.0), yaw=0.0, face="relief", seed=17)
    r_mv["root"] = lambda _g: Matrix.Translation((0.72, 0.0, 0.0))
    S.person(
        "cyc_right", look=right_look, seed=17,
        keys=[
            (f0, {**moves.mood("focus", 0.55)}, 6),
            (fan_f, {**moves.mood("relief", 0.92)}, 6),
        ],
        **r_mv,
    )
    # Researcher in back observing both cyclists
    res_mv = moves.stand("waiting", seed=25, at=(0.0, 1.85, 0.0), yaw=0.0, face="focus")
    S.person("researcher", look=RESEARCHER, seed=25, size=0.94, **res_mv)

    S.track("bikes_mid", lambda g: Vector((0.0, 0.0, 1.18)))
    S.track("hearts_mid", lambda g: Vector((0.0, -0.05, 1.24)))
    S.track("cyc_right", lambda g: Vector((0.72, 0.0, 1.18)))
    if S.ghost:
        return

    places.sport_lab(S, time="evening", treadmill=None, bed=False, plates=False, people=False)
    # Warm orange heat-lab lighting tint
    places.soft((-1.5, -2.8, 2.4), (0.0, 0.0, 1.1), 120, (1.0, 0.56, 0.24), 2.4)
    places.soft((1.8, -2.6, 2.2), (0.7, 0.0, 1.1), 70, (0.78, 0.90, 1.0), 1.8)

    spin_bike(S, "bike_left", at=(-0.72, 0.0, 0.0), accent=(0.82, 0.22, 0.12), pedal_fn=lambda g: (g / FPS) * 5.2)
    spin_bike(S, "bike_right", at=(0.72, 0.0, 0.0), accent=(0.14, 0.56, 0.72), pedal_fn=lambda g: (g / FPS) * 5.2)

    # Glowing hearts pulsing at clearly different rates (16% faster racing red vs steady cool coral!)
    h_left = glowing_heart_orb(
        S, "left",
        lambda g: S.joint("cyc_left", "chest", g),
        lambda g: 92.0 + 58.0 * ramp(g, heart_f - 4, heart_f + 16),
        color=(1.0, 0.18, 0.12), scale=0.072,
    )
    h_right = glowing_heart_orb(
        S, "right",
        lambda g: S.joint("cyc_right", "chest", g),
        lambda _g: 88.0,
        color=(1.0, 0.44, 0.28), scale=0.068,
    )
    S.value(h_left, "hide_render", lambda g: g < heart_f - 6)
    S.value(h_right, "hide_render", lambda g: g < heart_f - 6)

    # Cooling floor fan aimed at right cyclist!
    gym_fan(
        S, "lab_fan", at=(1.42, -1.35, 0.0), yaw=32.0,
        spin_fn=lambda g: (g / FPS) * (4.0 + 20.0 * ramp(g, fan_f - 6, fan_f + 6)),
    )
    mist_ribbons(S, "c12_fan_cool", count=14, color=(0.74, 0.94, 1.0), glow=0.9,
                 alpha_fn=lambda g: 0.14 * ramp(g, fan_f - 6, fan_f + 6),
                 length=1.4, width=0.006, speed=4.0, origin=(0.92, -0.58, 1.18), spread=(0.45, 0.45), seed=37)
    # Warm heat haze shimmer rising cleanly above left cyclist's head (clear of face!)
    mist_ribbons(S, "c12_heat_haze", count=10, color=(1.0, 0.54, 0.22), glow=0.85, alpha=0.10,
                 length=0.8, width=0.006, speed=0.8, origin=(-0.72, -0.05, 1.78), spread=(0.38, 0.28), seed=39)
