"""Các sân khấu phòng ống gió và phòng thí nghiệm nhiệt độ cao của phim `treadmill`."""

import moves
import numpy as np
import places
import smoke_kit as K
from mathutils import Matrix, Vector
from props import Kit, col
from treadmill_kit import (
    CYC_LEFT,
    CYC_RIGHT,
    FPS,
    RESEARCHER,
    TUNNEL_RUNNER,
    board,
    gym_fan,
    mist_ribbons,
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


def c06_tunnel(S):
    """Wind tunnel: fan ramps up, dial goes 1→2, packed mist balls hit chest 1x → 4x together!"""
    _f0, dbl_f, four_f = S.f("C06", 0), S.f("C06", "double"), S.f("C06", "four")
    runner_mv = moves.treadmill(3.0, frm=(0.0, 0.0, TOP), yaw=0.0, effort=0.78, face="focus", seed=17)
    S.person("runner", look=TUNNEL_RUNNER, seed=17, **runner_mv)
    # Researcher operating dial beside observation glass (cleanly to side of dial so face is visible!)
    res_mv = moves.stand("waiting", seed=23, at=(1.55, -0.45, 0.0), yaw=-38.0, face="focus")
    res_mv = res_mv.but("L", **moves.hand_on(lambda _g: Vector((1.18, -0.58, 1.24)), "L", root=res_mv["root"], body=res_mv.pose))
    S.person("researcher", look=RESEARCHER, seed=23, size=0.94, **res_mv)

    S.track("tunnel_mid", lambda g: Vector((0.0, 0.0, TOP + 1.12)))
    S.track("dial_focus", lambda g: Vector((1.17, -0.56, 1.34)))
    S.track("tunnel_chest", lambda g: Vector((0.0, -0.15, TOP + 1.16)))
    if S.ghost:
        return

    ns = places.wind_tunnel(S, kind="sport", wind=26.0, treadmill=True)
    if ns.treadmill:
        ns.treadmill.run(S, runner_mv.belt)
    _oxygen_mask(S, lambda g: S.joint("runner", "eyes", g))
    # Bảng số: hàng trên tốc độ gió 10 → 20, hàng dưới lực cản 1 → 4 vạch
    board(S, "c06_board", [((0.45, 0.86, 1.0), ["10", "20"], lambda g: int(g >= dbl_f + 4), None),
                           ((1.0, 0.50, 0.16), ["1", "4"], lambda g: int(g >= four_f - 17), lambda g: 1 + int(min(3, max(0, (g - four_f + 25) // 4))))],
          (1.06, -0.62, 1.42), yaw=8.0)
    K.slab(S, "c06_air", K.Flow(**K.BODY, u=0.15), 0.25, lambda _g: Vector((0.0, 0.0, TOP + 1.14)), lines=np.linspace(-3.4, 3.4, 38), box=(-4.0, 7.5, -3.6, 3.6), px=95, alpha=0.8)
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

    for n, x, c, top in (("left", -0.72, (1.0, 0.24, 0.12), 162), ("right", 0.72, (0.40, 0.92, 1.0), 146)):                       # nhịp tim: 140 → +16 % và +4 %
        vals = [str(v) for v in range(140, top + 1, 2)]
        board(S, f"bpm_{n}", [(c, vals, lambda g, top=top, vals=vals: round((len(vals) - 1) * ramp(g, heart_f - 2, heart_f + 34)), None)], (x, 0.95, 2.02), w=0.50)
    # Cooling floor fan aimed at right cyclist!
    gym_fan(
        S, "lab_fan", at=(1.72, -0.95, 0.0), yaw=48.0,
        spin_fn=lambda g: (g / FPS) * (4.0 + 20.0 * ramp(g, fan_f - 6, fan_f + 6)),
    )
    mist_ribbons(S, "c12_fan_cool", count=14, color=(0.74, 0.94, 1.0), glow=0.9,
                 alpha_fn=lambda g: 0.14 * ramp(g, fan_f - 6, fan_f + 6),
                 length=1.4, width=0.006, speed=4.0, origin=(0.92, -0.58, 1.18), spread=(0.45, 0.45), seed=37)
    # Warm heat haze shimmer rising cleanly above left cyclist's head (clear of face!)
    mist_ribbons(S, "c12_heat_haze", count=10, color=(1.0, 0.54, 0.22), glow=0.85, alpha=0.10,
                 length=0.8, width=0.006, speed=0.8, origin=(-0.72, -0.05, 1.78), spread=(0.38, 0.28), seed=39)
