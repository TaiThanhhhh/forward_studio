"""Gym and macro forearm stages for `veins`: C01, C03, C04 face, C10 test, C14 macro, C15 rest, C16 normal, C17 loop."""
import math

import moves
import places
import props as Q
from mathutils import Euler, Matrix
from veins_kit import (
    ANA,
    LEO,
    attach_bottle,
    attach_dumbbell,
    build_forearm_macro,
    clamp,
    face_mood,
    finger_mesh,
    gym_backdrop_people,
    lerp,
    setup_macro_lighting,
    st,
)


def _gym_shell_soft(S, time="evening", people=True):
    return places.gym(S, time=time, mirror="W", people=people, rack=True)


def _towel_neck(S, who, color=(0.82, 0.80, 0.76), name="towel"):
    """Soft rolled gym towel resting around the character's shoulders/neck."""
    tm = Q.col(f"towel_{name}", color, rough=0.92)
    k = Q.Kit()
    pts = [
        (-0.085, -0.06, 0.02),
        (-0.092, -0.01, 0.045),
        (-0.075, 0.065, 0.062),
        (0.0, 0.088, 0.068),
        (0.075, 0.065, 0.062),
        (0.092, -0.01, 0.045),
        (0.085, -0.06, 0.02),
    ]
    k.tube(pts, 0.024, tm, n=10)
    k.tube([(-0.085, -0.06, 0.02), (-0.095, -0.095, -0.11)], 0.022, tm, n=8)
    k.tube([(0.085, -0.06, 0.02), (0.095, -0.095, -0.11)], 0.022, tm, n=8)
    ob = k.ob(name)
    off = Matrix.Translation((0.0, -0.068, 1.335))
    S.move(ob, lambda g: S.bone(who, "chest", g) @ off)
    return ob


def _sweat_drop(S, who, g_start, g_end, side=-1):
    """Tiny glossy sweat bead resting near Leo's temple (no streaking offset)."""
    sm = Q.col("sweat", (0.94, 0.97, 1.0), rough=0.04, coat=1.0, alpha=0.65)
    ob = Q.Kit().ball((0, 0, 0), 0.0038, sm, 12, (0.85, 0.72, 1.30)).ob("sweat_drop")

    def at(g):
        u = clamp((g - g_start) / max(1.0, g_end - g_start))
        return S.bone(who, "head", g) @ Matrix.Translation((side * 0.064, -0.105, 1.540 - 0.012 * u))

    S.move(ob, at)


def c01_macro(S):
    """Opening macro glide along Leo's inner forearm: muscle belly swells, two blue-green cords lift under the skin."""
    f0 = S.f("C01", 0)
    veins_w = S.f("C01", "veins")
    pop_w = S.f("C01", "pop")
    if S.ghost:
        return
    places.begin(S, far=120.0, exposure=-0.15)
    S.sky((0.032, 0.036, 0.048), 0.6)
    # Soft warm/cool out-of-focus gym bokeh lights far behind
    k = Q.Kit()
    k.box((14.0, 0.2, 6.0), (0.0, 4.2, 0.5), Q.col("bg_c01", (0.035, 0.038, 0.046), rough=0.85))
    k.ball((-1.2, 3.6, 0.9), 0.22, Q.col("bok_w01", (1.0, 0.78, 0.50), glow=6.0), 12)
    k.ball((1.4, 3.6, 0.6), 0.18, Q.col("bok_c01", (0.42, 0.68, 1.0), glow=5.5), 12)
    k.ob("bokeh_c01")

    build_forearm_macro(
        S,
        "c01m",
        skin_hex=LEO["skin"],
        muscle_fn=lambda g: 0.25 + 0.75 * st((g - f0 - 2) / max(1.0, pop_w - f0 + 6)),
        vein_fn=lambda g: 0.20 + 0.95 * st((g - veins_w + 5) / 14.0),
        wet=0.30,
        at=(0.0, 0.0, 0.0),
        rot_xyz=(math.radians(-18), 0.0, 0.0),
    )
    setup_macro_lighting(S, (0.17, 0.0, 0.0), key_warm=1.6, rim_cool=1.4)


def c01_gym(S):
    """Leo curling a heavy 16 kg dumbbell in evening gym, eyes dropping to forearm in surprise."""
    f0 = S.f("C01", 0)
    pop_w = S.f("C01", "pop")
    out_w = S.f("C01", "out")
    m = moves.curl(
        f0 - 12,
        reps=2,
        sides="R",
        alternate=False,
        tempo=(26, 22),
        effort=0.78,
        at=(0.0, 0.0, 0.0),
        yaw=12,
        size=1.0,
        look=(-0.25, -2.5, 1.32),
        face="strain",
    )
    S.person(
        "leo",
        look=LEO,
        seed=7,
        size=1.0,
        keys=[
            (pop_w, {**face_mood("surprise", 0.92), "look": (-0.24, -0.34, 1.04)}, 5),
            (out_w, {**face_mood("surprise", 1.0), "look": (-0.24, -0.32, 1.08), "jaw": 0.34}, 6),
        ],
        **m,
    )
    gym_backdrop_people(S)
    if S.ghost:
        return
    _gym_shell_soft(S, "evening", people=True)
    attach_dumbbell(S, "leo", "R", 7, "leo_db_c01", move=m)
    _sweat_drop(S, "leo", f0, out_w + 18, side=-1)
    # Warm key on Leo's face from camera-left-front
    places.soft((-0.9, -1.8, 2.05), (0.0, 0.0, 1.42), 26, (1.0, 0.88, 0.72), 1.1)


def c03_rest(S):
    """Contrast and calm: Leo sits on gym bench facing camera (-X) with evening window behind, towel on neck, arm relaxed."""
    f0 = S.f("C03", 0)
    still = S.f("C03", "still")
    sit = {**moves.seat_pose(0.43, lean=-4.0, look=(-1.8, -0.2, 1.25), hands="thighs"), "elbR": 12.0, "elbL": 12.0}
    m = moves.stand("seated", seed=11, at=(1.55, 0.15, 0.0), yaw=-90, size=1.0, pose=sit, face="relief", arms=False)
    S.person(
        "leo",
        look=LEO,
        seed=11,
        size=1.0,
        keys=[(still, {**face_mood("calm", 0.9), "brow": 0.04, "shut": 0.0}, 12)],
        **m,
    )
    if S.ghost:
        return
    _gym_shell_soft(S, "evening", people=True)
    _towel_neck(S, "leo", name="towel_c03")
    # Warm soft fill from -X camera side so face is crystal clear against window
    places.soft((-0.2, -0.7, 1.85), (1.55, 0.15, 1.20), 34, (1.0, 0.88, 0.74), 1.3)
    places.soft((2.9, 0.5, 1.7), (1.55, 0.15, 1.15), 26, (0.55, 0.72, 1.0), 1.4)
    _ = f0


def c04_face(S):
    """Push-in on Leo curling hard: cheeks full, breath held, temple vein raised, then releasing breath."""
    f0 = S.f("C04", "climbs")
    m = moves.curl(
        f0 - 24,
        reps=1,
        sides="R",
        alternate=False,
        tempo=(26, 30),
        effort=0.58,
        at=(0.0, 0.0, 0.0),
        yaw=10,
        size=1.0,
        look=(-0.2, -2.5, 1.42),
        face="strain",
    )
    S.person(
        "leo",
        look=LEO,
        seed=14,
        size=1.0,
        keys=[
            (f0 - 4, {**face_mood("strain", 0.95), "jaw": 0.06, "brow": -0.45, "squint": 0.25}, 5),
            (f0 + 18, {**face_mood("relief", 0.75), "jaw": 0.28, "brow": -0.05}, 8),
        ],
        **m,
    )
    gym_backdrop_people(S)
    if S.ghost:
        return
    _gym_shell_soft(S, "evening", people=True)
    attach_dumbbell(S, "leo", "R", 7, "leo_db_c04", move=m)
    _sweat_drop(S, "leo", f0 - 10, f0 + 25, side=-1)
    places.soft((0.75, -1.4, 1.95), (0.0, 0.0, 1.50), 28, (1.0, 0.86, 0.70), 0.9)


def c10_wipe(S):
    """Macro skim along Leo's forearm: Ana's fingertip presses near wrist, thumb strokes toward elbow, vein stays flat!"""
    press_f = S.f("C10", "press")
    wipe_f = S.f("C10", "wipe")
    elbow_f = S.f("C10", "elbow")
    if S.ghost:
        return
    places.begin(S, far=120.0, exposure=-0.15)
    S.sky((0.032, 0.036, 0.048), 0.6)
    k = Q.Kit()
    k.box((14.0, 0.2, 6.0), (0.0, 4.2, 0.5), Q.col("bg_c10", (0.035, 0.038, 0.046), rough=0.85))
    k.ball((-1.2, 3.6, 0.85), 0.22, Q.col("bok_w10", (1.0, 0.78, 0.50), glow=6.0), 12)
    k.ball((1.3, 3.6, 0.70), 0.20, Q.col("bok_c10", (0.42, 0.68, 1.0), glow=5.5), 12)
    k.ob("bokeh_c10")

    arm = build_forearm_macro(
        S,
        "c10m",
        skin_hex=LEO["skin"],
        muscle_fn=lambda _g: 0.72,
        vein_fn=lambda _g: 1.0,
        wipe_fn=lambda g: st((g - wipe_f) / max(1.0, elbow_f - wipe_f)),
        wet=0.18,
        at=(0.0, 0.0, 0.0),
        rot_xyz=(math.radians(-16), 0.0, 0.0),
    )
    # Ana's holding fingertip presses near wrist (u=0.18) throughout
    f_hold = finger_mesh("ana_hold_finger", skin_hex=ANA["skin"])
    f_wipe = finger_mesh("ana_wipe_thumb", skin_hex=ANA["skin"])
    tip_rot = Euler((math.radians(78), 0.0, 0.0), "XYZ").to_matrix().to_4x4()

    def hold_pos(g):
        down = st((g - press_f + 4) / 8.0)
        p = arm["main_pt"](0.18, lift=0.022 * (1.0 - down) + 0.005)
        return Matrix.Translation(p) @ tip_rot

    def wipe_pos(g):
        u_prog = st((g - wipe_f) / max(1.0, elbow_f - wipe_f))
        u_pos = lerp(0.22, 0.60, u_prog)
        lift = 0.024 * (1.0 - st((g - wipe_f + 6) / 6.0)) + 0.022 * st((g - elbow_f) / 8.0)
        p = arm["main_pt"](u_pos, lift=lift + 0.005)
        return Matrix.Translation(p) @ tip_rot @ Matrix.Rotation(math.radians(14), 4, "Y")

    S.move(f_hold, hold_pos)
    S.move(f_wipe, wipe_pos)
    setup_macro_lighting(S, (0.17, 0.0, 0.0), key_warm=1.6, rim_cool=1.4)


def c10_faces(S):
    """Two-shot close-up of Leo and Ana side-by-side on the gym bench, looking down at his forearm."""
    flat_f = S.f("C10", "stays")
    leo_sit = {**moves.seat_pose(0.43, lean=4.0, look=(-0.35, -0.35, 0.78), hands="thighs"), "elbR": 12.0, "elbL": 12.0}
    ana_sit = {**moves.seat_pose(0.43, lean=5.0, look=(-0.25, 0.45, 0.80), hands="thighs"), "elbR": 12.0, "elbL": 12.0}
    m_leo = moves.stand("seated", seed=12, at=(1.55, 0.40, 0.0), yaw=-82, size=1.0, pose=leo_sit, face="curious", arms=False)
    m_ana = moves.stand("seated", seed=22, at=(1.55, -0.14, 0.0), yaw=-98, size=0.94, pose=ana_sit, face="joy", arms=False)
    m_ana = m_ana.but(base={"look": m_ana.own((1.15, 0.48, 0.78))})                    # nhìn xuống cẳng tay Leo
    S.person(
        "leo",
        look=LEO,
        seed=12,
        size=1.0,
        keys=[(flat_f, {**face_mood("surprise", 0.88), "jaw": 0.28}, 6)],
        **m_leo,
    )
    S.person(
        "ana",
        look=ANA,
        seed=22,
        size=0.94,
        keys=[(flat_f, face_mood("joy", 0.78), 8)],
        **m_ana,
    )
    if S.ghost:
        return
    _gym_shell_soft(S, "evening", people=True)
    places.soft((-0.1, 0.15, 1.95), (1.55, 0.13, 1.18), 75, (1.0, 0.88, 0.74), 1.4)
    places.soft((2.9, 0.6, 1.75), (1.55, 0.13, 1.18), 46, (0.55, 0.74, 1.0), 1.4)


def c14_macro(S):
    """Hair-height outside macro skim along Leo's real forearm as the swollen cord pushes the skin ridge upward."""
    against_f = S.f("C14", "against")
    if S.ghost:
        return
    places.begin(S, far=120.0, exposure=-0.15)
    S.sky((0.032, 0.036, 0.048), 0.6)
    k = Q.Kit()
    k.box((14.0, 0.2, 6.0), (0.0, 4.2, 0.5), Q.col("bg_c14", (0.035, 0.038, 0.046), rough=0.85))
    k.ball((-1.0, 3.6, 0.8), 0.22, Q.col("bok_w14", (1.0, 0.78, 0.50), glow=6.0), 12)
    k.ball((1.2, 3.6, 0.7), 0.20, Q.col("bok_c14", (0.42, 0.68, 1.0), glow=5.5), 12)
    k.ob("bokeh_c14")

    build_forearm_macro(
        S,
        "c14m",
        skin_hex=LEO["skin"],
        muscle_fn=lambda g: 0.45 + 0.55 * st((g - against_f + 8) / 14.0),
        vein_fn=lambda g: 0.30 + 0.88 * st((g - against_f + 4) / 12.0),
        hairs=True,
        wet=0.26,
        at=(0.0, 0.0, 0.0),
        rot_xyz=(math.radians(-18), 0.0, 0.0),
    )
    setup_macro_lighting(S, (0.17, 0.0, 0.0), key_warm=1.6, rim_cool=1.4)


def c15_rest(S):
    """Leo rests on the gym bench, towel round neck, shoulders dropping in relief as evening gym empties."""
    rest_f = S.f("C15", "rest")
    sit = {**moves.seat_pose(0.43, lean=-6.0, look=(-1.8, -0.1, 1.15), hands="thighs"), "elbR": 12.0, "elbL": 12.0}
    m = moves.stand("tired", seed=15, at=(1.55, 0.15, 0.0), yaw=-90, size=1.0, pose=sit, face="tired", arms=False)
    S.person(
        "leo",
        look=LEO,
        seed=15,
        size=1.0,
        keys=[(rest_f + 4, {**face_mood("relief", 0.92), "headr": (6, 0, 0)}, 10)],
        **m,
    )
    # Ana stacking plates quietly near the rack behind
    m_ana = moves.stand("relaxed", seed=31, at=(2.95, 2.35, 0.0), yaw=-150, size=0.94, face="calm")
    S.person("ana_bg", extra=True, look=ANA, seed=31, size=0.94, **m_ana)
    if S.ghost:
        return
    _gym_shell_soft(S, "evening", people=False)
    _towel_neck(S, "leo", name="towel_c15")
    places.soft((-0.15, -0.5, 1.85), (1.55, 0.15, 1.18), 65, (1.0, 0.85, 0.68), 1.3)
    places.soft((2.9, 0.5, 1.7), (1.55, 0.15, 1.15), 42, (0.50, 0.68, 1.0), 1.4)


def c16_normal(S):
    """Ana drops beside Leo on the bench holding a sport water bottle; both smile warmly, relieved."""
    normal_f = S.f("C16", "normal")
    leo_sit = {**moves.seat_pose(0.43, lean=-2.0, look=(-0.3, -0.3, 1.15), hands="thighs"), "elbR": 12.0, "elbL": 12.0}
    ana_sit = {
        **moves.seat_pose(0.43, lean=2.0, look=(-0.3, 0.3, 1.15), hands="thighs"),
        "elbL": 12.0,
        "haR": (-0.18, -0.34, 0.88),
        "hadR": (0.10, -0.88, 0.15),
        "hapR": (0.88, 0.12, 0.10),
        "curlR": 0.85,
        "onR": 0.0,
    }
    m_leo = moves.stand("seated", seed=16, at=(1.55, 0.42, 0.0), yaw=-84, size=1.0, pose=leo_sit, face="relief", arms=False)
    m_ana = moves.stand("seated", seed=26, at=(1.55, -0.14, 0.0), yaw=-96, size=0.94, pose=ana_sit, face="joy", arms=False)
    m_ana = m_ana.but(base={"look": m_ana.own((1.15, 0.36, 1.15))})
    S.person(
        "leo",
        look=LEO,
        seed=16,
        size=1.0,
        keys=[(normal_f - 4, {**face_mood("joy", 0.85), "smile": 0.58}, 8)],
        **m_leo,
    )
    S.person(
        "ana",
        look=ANA,
        seed=26,
        size=0.94,
        keys=[(normal_f - 6, {**face_mood("joy", 0.90), "headr": (0, 0, -5)}, 8)],
        **m_ana,
    )
    if S.ghost:
        return
    _gym_shell_soft(S, "evening", people=True)
    _towel_neck(S, "leo", name="towel_c16")
    attach_bottle(S, "ana", "R", "ana_bottle_c16")
    places.soft((-0.1, 0.15, 1.95), (1.55, 0.14, 1.18), 36, (1.0, 0.88, 0.74), 1.4)
    places.soft((2.9, 0.6, 1.75), (1.55, 0.14, 1.18), 26, (0.55, 0.74, 1.0), 1.4)


def c17_loop(S):
    """Exact mirror of c01_macro: veins start quiet on 'didn't pop', muscle swells FIRST, then veins lift to loop seamlessly!"""
    mus_w = S.f("C17", "muscle")
    push_w = S.f("C17", "pushed")
    if S.ghost:
        return
    places.begin(S, far=120.0, exposure=-0.15)
    S.sky((0.032, 0.036, 0.048), 0.6)
    k = Q.Kit()
    k.box((14.0, 0.2, 6.0), (0.0, 4.2, 0.5), Q.col("bg_c17", (0.035, 0.038, 0.046), rough=0.85))
    k.ball((-1.2, 3.6, 0.9), 0.22, Q.col("bok_w17", (1.0, 0.78, 0.50), glow=6.0), 12)
    k.ball((1.4, 3.6, 0.6), 0.18, Q.col("bok_c17", (0.42, 0.68, 1.0), glow=5.5), 12)
    k.ob("bokeh_c17")

    build_forearm_macro(
        S,
        "c17m",
        skin_hex=LEO["skin"],
        muscle_fn=lambda g: 0.10 + 0.90 * st((g - mus_w + 6) / 14.0),
        vein_fn=lambda g: 0.14 + 1.01 * st((g - push_w + 2) / 14.0),
        wet=0.30,
        at=(0.0, 0.0, 0.0),
        rot_xyz=(math.radians(-18), 0.0, 0.0),
    )
    setup_macro_lighting(S, (0.17, 0.0, 0.0), key_warm=1.6, rim_cool=1.4)
