"""Các sân khấu trong phòng thí nghiệm (`cramp_lab`): C07, C08feet, C13."""
import math

import moves
import places
import props as Q
from cramp_kit import (
    LAB_TECH,
    MARCUS_LAB,
    VOL_B,
    hold_on,
    juice_cup,
    leg_xray,
    pickle_jar,
    ramp01,
    stim_box,
)
from mathutils import Matrix, Vector


def _exam_bed(name="exam_bed", x=0.0, y=0.0, h=0.72):
    k = Q.Kit()
    vinyl = Q.col("lab_vinyl_teal", (0.05, 0.22, 0.26), rough=0.40)
    frame = Q.col("lab_bed_blk", (0.04, 0.042, 0.046), rough=0.38)
    alu = Q.col("lab_bed_alu", (0.50, 0.52, 0.54), rough=0.32, metal=0.92)
    pillow = Q.col("lab_pillow", (0.88, 0.89, 0.90), rough=0.75)
    k.box((0.72, 2.02, 0.10), (x, y, h - 0.05), vinyl, 0.04)
    k.box((0.66, 1.94, 0.05), (x, y, h - 0.12), frame, 0.01)
    k.box((0.46, 0.28, 0.09), (x, y + 0.78, h + 0.045), pillow, 0.04)
    for sx in (-0.28, 0.28):
        for sy in (-0.78, 0.78):
            k.box((0.05, 0.05, h - 0.14), (x + sx, y + sy, (h - 0.14) * 0.5), alu, 0.004)
    return k.ob(name)


def _foot_frame(name="foot_frame", x=-0.115, y=-0.84, z=0.72):
    k = Q.Kit()
    foam = Q.col("ff_foam", (0.14, 0.16, 0.18), rough=0.72)
    pad = Q.col("elec_pad", (0.92, 0.93, 0.95), rough=0.45)
    k.box((0.24, 0.16, 0.05), (x, y + 0.08, z + 0.025), foam, 0.018)
    k.box((0.030, 0.030, 0.006), (x + 0.052, y + 0.05, z + 0.115), pad, 0.002)
    # Thin wire leading out to stimulator cart
    k.tube([(x + 0.055, y + 0.05, z + 0.115), (x - 0.35, y + 0.16, z + 0.16), (x - 0.68, y + 0.25, z + 0.16)], 0.0035, Q.col("elec_wire", (0.08, 0.08, 0.09), rough=0.45), n=6)
    return k.ob(name)


def c07(S):
    """Quiet evening university lab: gloved hand turns dial -> bare foot arches & curls, nerve glows."""
    f0, nerve_f = S.f("C07", 0), S.f("C07", "nerve")
    lie_base = moves.bases(0.0)["LIE"]
    bed_h = 0.72

    def marcus_lie(f):
        curl = ramp01((f - nerve_f + 4) / 10.0)
        return {
            "ftrR": (24.0 + 34.0 * curl, -4.0, 0.0),
            "mtpR": 28.0 * curl,
            "headr": (14.0 * curl, 0.0, 0.0),
        }

    look = {
        **MARCUS_LAB,
        "xray": leg_xray(
            ["kneeR", "ankleR"],
            [(S.l("C07", 0), 0.0), (S.l("C07", "nerve") - 4, 0.0), (S.l("C07", "nerve") + 4, 0.90), (S.l("C07", 1), 0.92)],
            [(S.l("C07", "nerve") - 3, 0.0), (S.l("C07", "nerve") + 3, 1.0), (S.l("C07", 1), 1.0)],
            color="#ff5a1c",
            r=0.105,
            fire_r=0.075,
            power=2.6,
        ),
    }
    m_mv = moves.Move(lie_base, moves.drives(marcus_lie, ["ftrR", "mtpR", "headr"]), root=lambda _g: Matrix.Translation((0.0, 0.0, bed_h)))
    S.person("hero", look=look, seed=7, keys=[
        (f0, moves.mood("calm", 0.7), 6),
        (nerve_f, {**moves.mood("pain", 0.9), "brow": 0.75, "jaw": 0.42}, 5),
    ], **m_mv)

    # Researcher standing left of table (seen only as back/side & gloved hand turning dial!)
    t_mv = moves.stand("relaxed", seed=44, at=(-0.92, -0.45, 0.0), yaw=-82.0, look=(0.0, -0.25, 0.95))
    dial_pt = Vector((-0.76, -0.62, 0.94))
    hand = moves.hand_on(lambda _g: dial_pt, "R", root=t_mv["root"], had=(0.8, 0.2, -0.4), hap=(0.0, 0.0, -1.0), curl=0.65, down=(0.2, -0.85, -0.45), out=0.45, body=t_mv.pose)
    t_mv = t_mv.but("R", **hand)
    S.person("tech", look=LAB_TECH, seed=44, **t_mv)

    S.track("bed7", lambda _g: Vector((-0.18, -0.35, bed_h + 0.14)))
    S.track("foot7", lambda g: S.bone("hero", "footR", g) @ moves.J["ballR"])
    if S.ghost:
        return
    places.sport_lab(S, time="evening", treadmill=None, bed=False, plates=False, people=False)
    _exam_bed("exam_bed", 0.0, 0.0, bed_h)
    _foot_frame("foot_frame", -0.115, -0.84, bed_h)
    # Stimulator cart next to tech
    k = Q.Kit()
    k.box((0.46, 0.36, 0.86), (-0.82, -0.58, 0.43), Q.col("stim_cart", (0.76, 0.78, 0.80), rough=0.35), 0.015).ob("stim_cart")
    _st, knob = stim_box("stim_box")
    _st.location = (-0.82, -0.58, 0.865)
    S.value(knob, "rotation_euler", lambda g: math.radians(-65 + 140 * ramp01((g - f0 - 8) / 28.0)), index=1)
    places.haze(S)


def c08feet(S):
    """Side-by-side comparison: Marcus's blocked foot lets go at ~3s; ghost copy stays curled at 56s."""
    _f0, lab_f, three_f, not_f = S.f("C08", 0), S.f("C08", "lab"), S.f("C08", "three"), S.f("C08", "not")
    lie_base = moves.bases(0.0)["LIE"]
    bed_h = 0.72

    def real_foot(f):
        # Curls briefly then drops open smoothly around "three seconds"
        c = ramp01((f - lab_f - 4) / 8.0) * (1.0 - ramp01((f - three_f) / 14.0))
        lift = ramp01((f - not_f + 4) / 14.0)
        return {"ftrR": (22.0 + 34.0 * c, -4.0, 0.0), "mtpR": 30.0 * c, "headr": (26.0 * lift, 0.0, 0.0)}

    m_mv = moves.Move(lie_base, moves.drives(real_foot, ["ftrR", "mtpR", "headr"]), root=lambda _g: Matrix.Translation((0.0, 0.0, bed_h)))
    S.person("hero", look=MARCUS_LAB, seed=7, keys=[
        (lab_f, moves.mood("focus", 0.6), 5),
        (not_f, {**moves.mood("surprise", 1.0), "brow": 0.65, "jaw": 0.25}, 6),
    ], **m_mv)

    watch_pt = Vector((0.08, -0.84, bed_h + 0.30))
    S.track("watch8", lambda _g: watch_pt)
    if S.ghost:
        return
    places.sport_lab(S, time="evening", treadmill=None, bed=False, plates=False, people=False)
    _exam_bed("exam_bed", 0.0, 0.0, bed_h)

    # Analog stopwatch sweeping 0 -> 3s quickly, then leaping to ~56s, mounted on slim metal stand
    def sec_fn(g):
        if g < not_f:
            return 3.0 * ramp01((g - lab_f) / max(1.0, not_f - lab_f))
        return 3.0 + 53.0 * ramp01((g - not_f) / 36.0)
    sw = Q.stopwatch(S, sec_fn, name="sw_c08")
    sw.root.location = watch_pt
    sw.root.scale = (1.50, 1.50, 1.50)
    sw.root.rotation_mode, sw.root.rotation_euler = "XYZ", (math.radians(-26), 0.0, 0.0)
    Q.Kit().tube([(watch_pt.x, watch_pt.y + 0.015, bed_h), (watch_pt.x, watch_pt.y + 0.015, watch_pt.z - 0.05)], 0.008, Q.col("sw_stand", (0.28, 0.30, 0.34), rough=0.35, metal=0.9), n=10).ob("sw_stand")

    # Translucent glowing ghost foot beside the real foot showing the 56s curled cramp
    gm = Q.col("ghost_cramp_foot", (1.0, 0.34, 0.12), rough=0.18, alpha=0.52, glow=1.6)
    kg = Q.Kit()
    kg.ball((0.0, 0.0, 0.0), 1.0, gm, 16, (0.048, 0.125, 0.042))
    # Curled big toe & arch ball
    kg.ball((0.030, -0.115, -0.025), 0.024, gm, 12, (0.9, 1.35, 0.8))
    kg.tube([(0.0, 0.06, 0.02), (0.0, 0.11, 0.19)], 0.040, gm, n=12)
    gf = kg.ob("ghost_foot_56s")
    gf.location = (0.26, -0.84, bed_h + 0.14)
    gf.rotation_mode, gf.rotation_euler = "XYZ", (math.radians(-42), 0.0, math.radians(-10))
    places.soft((0.0, -1.25, bed_h + 0.70), watch_pt, 22, (1.0, 0.90, 0.78), 1.1)
    places.haze(S)


def c13(S):
    """Pickle juice test: two beds side by side; Marcus drinks sour green juice, winces, toe releases; water volunteer stays curled."""
    f0, juice_f, fast_f = S.f("C13", 0), S.f("C13", "juice"), S.f("C13", "faster")
    lie_base = moves.bases(0.0)["LIE"]
    bed_h = 0.72

    def marcus_c13(f):
        uncurl = ramp01((f - fast_f + 4) / 14.0)
        head_up = 1.0 - ramp01((f - juice_f - 18) / 14.0)
        return {
            "ftrR": (54.0 - 30.0 * uncurl, -4.0, 0.0),
            "mtpR": 28.0 * (1.0 - uncurl),
            "headr": (28.0 * head_up, 0.0, 0.0),
        }

    m_mv = moves.Move(lie_base, moves.drives(marcus_c13, ["ftrR", "mtpR", "headr"]), root=lambda _g: Matrix.Translation((-0.56, 0.0, bed_h)))
    # Marcus brings right hand up to mouth holding tiny pickle juice cup!
    def cup_pt(g):
        u = ramp01((g - f0 - 4) / 10.0) * (1.0 - ramp01((g - juice_f - 10) / 12.0))
        return Vector((-0.56 - 0.14 * (1 - u), 0.42 + 0.24 * u, bed_h + 0.26 + 0.18 * u))
    hR = moves.hand_on(cup_pt, "R", root=m_mv["root"], had=(0.0, -0.5, 0.85), hap=(0.95, 0.0, 0.0), curl=0.82, down=(0.2, -0.85, -0.45), out=0.45, body=m_mv.pose)
    m_mv = m_mv.but("R", **hR)
    S.person("hero", look=MARCUS_LAB, seed=7, keys=[
        (f0, moves.mood("curious", 0.7), 5),
        (juice_f - 2, {**moves.mood("pain", 1.0), "shut": 0.92, "brow": 0.95, "jaw": 0.35}, 4),
        (fast_f + 4, {**moves.mood("surprise", 0.95), "shut": 0.0, "brow": 0.55}, 6),
    ], **m_mv)

    # Second volunteer on right bed: water cup, toe stays curled, looks over jealous
    def vol_c13(f):
        return {"ftrR": (56.0, -4.0, 0.0), "mtpR": 30.0, "headr": (20.0, -28.0 * ramp01((f - fast_f) / 12.0), 0.0)}
    v_mv = moves.Move(lie_base, moves.drives(vol_c13, ["ftrR", "mtpR", "headr"]), root=lambda _g: Matrix.Translation((0.56, 0.0, bed_h)))
    S.person("vol_b", look=VOL_B, seed=29, keys=[
        (f0, moves.mood("strain", 0.75), 6),
        (fast_f, {**moves.mood("doubt", 1.0), "brow": 0.70, "look": (-1.1, 0.2, bed_h + 0.3)}, 6),
    ], **v_mv)

    S.track("feet13", lambda _g: Vector((0.0, -0.85, bed_h + 0.14)))
    if S.ghost:
        return
    places.sport_lab(S, time="day", treadmill=None, bed=False, plates=False, people=False)
    _exam_bed("bed_left", -0.56, 0.0, bed_h)
    _exam_bed("bed_right", 0.56, 0.0, bed_h)

    # Small cart with BIG pickle jar right beside Marcus's hip so jar + cup + sour face share frame
    Q.Kit().box((0.42, 0.36, 0.86), (-1.04, 0.14, 0.43), Q.col("lab_cart_w", (0.80, 0.82, 0.84), rough=0.35), 0.014).ob("pickle_cart")
    jar = pickle_jar("pickle_jar")
    jar.location = (-1.02, 0.12, 0.865)
    jar.scale = (1.35, 1.35, 1.35)

    # Tiny green pickle juice cup locked to Marcus's handR bone
    pcup = juice_cup("pickle_cup", cloudy_green=True)
    S.move(pcup, hold_on(S, "hero", "handR", (0.0, -0.02, -0.02), (0, 0, 0)))

    # Clear water cup resting near second volunteer's hand
    wcup = juice_cup("water_cup", cloudy_green=False)
    wcup.location = (1.06, 0.18, bed_h + 0.02)
    places.haze(S)
