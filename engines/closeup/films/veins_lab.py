"""Sports lab & historical 1628 Harvey study stages for `veins`: C02 lab/pen, C07 squats/tubes, C08 MRI/slice, C12 Harvey."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector
from veins_kit import (
    ANA,
    DOC_A,
    DOC_B,
    LEO,
    LIFTER80,
    TAU,
    VOL_A,
    VOL_B,
    attach_barbell,
    build_forearm_macro,
    clamp,
    face_mood,
    finger_mesh,
    lerp,
    st,
)


def _lab80_room(S):
    """1980s wood-panelled sports physiology lab."""
    places.begin(S, far=120.0, exposure=0.28)
    S.sky((0.045, 0.040, 0.036), 0.6)
    wood = Q.grain("wood80", (0.16, 0.092, 0.048), (0.30, 0.18, 0.098), scale=2.6, axis=(10, 10, 0.6), bump=0.28, dist=0.004, rough=0.58)
    tile = Q.grain("tile80", (0.28, 0.27, 0.24), (0.38, 0.36, 0.33), scale=5, bump=0.08, rough=0.45)
    cream = Q.col("plaster80", (0.58, 0.55, 0.48), rough=0.72)
    places.shell(S, -4.0, 4.0, -4.5, 3.8, 3.2, {"N": wood, "S": cream, "E": wood, "W": cream}, tile, ceiling=cream)
    # Fluorescent overhead banks & wood slat accents
    k = Q.Kit()
    led = Q.col("tube80", (1.0, 0.92, 0.78), glow=7.0)
    for y in (-1.2, 1.5):
        k.box((2.8, 0.35, 0.05), (0.0, y, 3.12), led)
    # Double leg-press machine frame at center (0, 0.5, 0)
    blk = Q.col("lp_blk", (0.035, 0.038, 0.042), rough=0.42, metal=0.45)
    red = Q.col("lp_red", (0.48, 0.08, 0.06), rough=0.42)
    st_m = Q.col("lp_steel", (0.56, 0.56, 0.58), rough=0.24, metal=1.0)
    # Angled seat & backrest
    k.box((0.56, 0.85, 0.09), (0.0, -0.35, 0.42), red, 0.03)
    k.box((0.56, 0.12, 0.72), (0.0, -0.78, 0.74), red, 0.03, (math.radians(-22), 0, 0))
    # Angled guide rails climbing toward +Y/+Z
    for sx in (-0.42, 0.42):
        k.tube([(sx, -0.05, 0.32), (sx, 1.45, 1.88)], 0.032, st_m, n=12)
        k.box((0.08, 1.6, 0.12), (sx, 0.72, 0.06), blk, 0.01)
        k.box((0.08, 0.08, 1.85), (sx, 1.45, 0.93), blk, 0.01)
    # Desk for chart recorder at (-1.45, 1.55)
    k.box((1.35, 0.72, 0.04), (-1.45, 1.55, 0.78), wood, 0.008)
    for sx in (-0.60, 0.60):
        k.box((0.05, 0.62, 0.76), (-1.45 + sx, 1.55, 0.38), blk)
    k.ob("lab80_room")
    # Warm key + cool rim
    places.soft((-1.5, -2.2, 2.4), (0.0, 0.4, 0.95), 95, (1.0, 0.86, 0.68), 1.8)
    places.soft((2.2, 2.2, 2.2), (0.0, 0.4, 1.0), 70, (0.58, 0.76, 1.0), 1.6)


def c02_lab80(S):
    """1980s sports lab: strong lifter (face turned away) drives a loaded leg-press sled upward with thin sensor line at elbow."""
    f0 = S.f("C02", 0)
    cut = S.f("C02", "blood")
    # Strong lifter seated facing AWAY (+Y, yaw=180) with feet planted squarely on the angled leg-press sled
    sit = {
        **moves.seat_pose(0.45, lean=-18.0, look=(0.0, 2.5, 1.8), hands="thighs"),
        "ftR": (-0.16, -0.62, 0.78),
        "ftL": (0.16, -0.62, 0.78),
        "ftrR": (46, 0, 0),
        "ftrL": (46, 0, 0),
    }
    m_lift = moves.stand("seated", seed=8, at=(0.0, -0.35, 0.0), yaw=180, size=1.0, pose=sit, face="strain")
    S.person("lifter", look=LIFTER80, seed=8, size=1.0, **m_lift)
    # Two researchers in white lab coats watching the recorder cleanly off to the side
    m_d1 = moves.stand("waiting", seed=18, at=(-1.85, 1.95, 0.0), yaw=-28, size=1.0, face="focus")
    m_d2 = moves.stand("relaxed", seed=28, at=(1.55, 1.85, 0.0), yaw=48, size=0.94, face="curious")
    S.person("doc_a", look=DOC_A, seed=18, size=1.0, **m_d1)
    S.person("doc_b", look=DOC_B, seed=28, size=0.94, **m_d2)
    if S.ghost:
        return
    _lab80_room(S)
    # Moving loaded leg-press sled riding up the steel rails
    ks = Q.Kit()
    blk = Q.col("sled_blk", (0.032, 0.035, 0.040), rough=0.42, metal=0.5)
    st_m = Q.col("sled_st", (0.56, 0.56, 0.58), rough=0.24, metal=1.0)
    ks.box((0.92, 0.08, 0.58), (0.0, 0.0, 0.0), blk, 0.015, (math.radians(-45), 0, 0))
    for sgn in (-1, 1):
        ks.tube([(sgn * 0.48, 0.0, 0.0), (sgn * 0.78, 0.0, 0.0)], 0.025, st_m, n=10)
        for j in range(3):
            Q._plate(ks, sgn * (0.54 + 0.062 * j), 0.225, 0.052, Q.col(f"p80_{j}", (0.36, 0.04, 0.03) if j == 0 else (0.04, 0.06, 0.20), rough=0.5), st_m)
    sled = ks.ob("legpress_sled")

    def sled_pos(g):
        u = st((g - f0) / max(1.0, cut - f0 + 10))
        return Matrix.Translation((0.0, lerp(0.36, 0.72, u), lerp(0.84, 1.20, u)))

    S.move(sled, sled_pos)
    # Thin sensor line dropped cleanly from lifter's elbow down along the floor to the chart recorder desk
    kl = Q.Kit()
    kl.tube([(-0.34, -0.25, 0.72), (-0.42, 0.15, 0.08), (-1.20, 1.15, 0.04), (-1.45, 1.48, 0.76)], 0.0045, Q.col("sensor_line", (0.75, 0.75, 0.72), rough=0.45), n=6)
    kl.ob("sensor_wire")


def c02_pen(S):
    """Macro on the 1980s analog chart recorder: scrolling ruled paper roll and red ink pen slamming past 400!"""
    four_f = S.f("C02", "four")
    if S.ghost:
        return
    places.begin(S, far=40.0, exposure=0.28)
    S.sky((0.04, 0.036, 0.032), 0.6)
    k = Q.Kit()
    # Dark brushed metal chart recorder housing + cream graph paper strip
    metal = Q.col("rec_metal", (0.09, 0.095, 0.10), rough=0.38, metal=0.6)
    brass = Q.col("rec_brass", (0.72, 0.54, 0.22), rough=0.22, metal=1.0)
    paper = Q.col("rec_paper", (0.94, 0.90, 0.80), rough=0.82)
    grid_m = Q.col("rec_grid", (0.72, 0.42, 0.36), rough=0.8)
    ink_m = Q.col("rec_ink", (0.82, 0.06, 0.04), rough=0.35)
    k.box((1.20, 0.12, 0.72), (0.0, 0.12, 0.0), metal, 0.015)
    k.box((0.96, 0.02, 0.52), (0.0, 0.04, 0.0), paper, 0.002)
    # Ruled horizontal lines (no numbers/text — clean scientific chart bars!)
    for i in range(11):
        z = -0.22 + i * 0.044
        k.box((0.94, 0.002, 0.0025 if i % 5 else 0.005), (0.0, 0.028, z), grid_m)
    for i in range(15):
        x = -0.42 + i * 0.06
        k.box((0.002, 0.002, 0.48), (x, 0.028, 0.0), grid_m)
    k.ob("recorder_body")

    # Drawn red ink trace scrolling left and spiking dramatically to the top edge on "four"
    trace_pts = []
    for i in range(42):
        x = -0.44 + i * 0.021
        u = i / 41.0
        base_z = -0.14 + 0.03 * math.sin(i * 1.9)
        spike = 0.34 * st((u - 0.56) / 0.14)
        z = min(0.23, base_z + spike + 0.015 * math.sin(i * 3.8) * st((u - 0.56) / 0.10))
        trace_pts.append((x, 0.024, z))
    trace_ob = Q.Kit().tube(trace_pts, 0.0042, ink_m, n=6).ob("ink_trace")
    S.move(trace_ob, lambda g: Matrix.Translation((lerp(0.18, -0.02, st((g - four_f + 16) / 22.0)), 0.0, 0.0)))

    # Brass pivot arm & red stylus tip slamming to the top edge on "four hundred"
    ka = Q.Kit()
    ka.box((0.28, 0.018, 0.016), (-0.14, 0.0, 0.0), brass, 0.003)
    ka.lathe([(0.0, -0.01), (0.008, -0.01), (0.003, 0.024), (0.0, 0.024)], ink_m, (-0.28, 0.0, 0.0), "Y", 12)
    arm = ka.ob("pen_arm")

    def arm_move(g):
        k_up = st((g - four_f + 6) / 10.0)
        ang = lerp(-0.48, 0.72, k_up) + 0.04 * math.sin(g * 1.8) * k_up
        return Matrix.Translation((0.30, 0.005, 0.02)) @ Matrix.Rotation(ang, 4, "Y")

    S.move(arm, arm_move)
    places.soft((-0.45, -1.1, 0.55), (0.0, 0.0, 0.02), 24, (1.0, 0.88, 0.68), 0.9)
    places.soft((0.7, -0.8, -0.2), (0.0, 0.0, 0.0), 14, (0.55, 0.75, 1.0), 0.8)


def c07_squat(S):
    """Brighter 1990s university sports lab: two volunteers squat in sync under loaded barbells, spotters behind."""
    f0 = S.f("C07", 0)
    m1 = moves.lift("squat", f0 - 18, reps=2, down=22, up=20, rest=8, effort=0.65, at=(-0.95, 0.15, 0.0), yaw=-18, size=1.0, face="strain")
    m2 = moves.lift("squat", f0 - 16, reps=2, down=22, up=20, rest=8, effort=0.65, at=(0.95, 0.35, 0.0), yaw=18, size=0.94, face="strain")
    S.person("vol_a", look=VOL_A, seed=31, size=1.0, **m1)
    S.person("vol_b", look=VOL_B, seed=32, size=0.94, **m2)
    # Spotters standing cleanly behind them (no clipping into barbells!)
    ms1 = moves.stand("waiting", seed=41, at=(-1.12, 1.12, 0.0), yaw=-15, size=1.0)
    ms2 = moves.stand("waiting", seed=42, at=(1.12, 1.28, 0.0), yaw=15, size=0.94)
    S.person("spot_a", extra=True, look=DOC_A, seed=41, size=1.0, **ms1)
    S.person("spot_b", extra=True, look=DOC_B, seed=42, size=0.94, **ms2)
    if S.ghost:
        return
    places.sport_lab(S, time="day", treadmill=None, bed=False, plates=True, people=False)
    # Barbells attached cleanly to each lifter's S.bone left/right hand midpoint!
    attach_barbell(S, "vol_a", plates=(20, 10), name="bar_a")
    attach_barbell(S, "vol_b", plates=(15, 10), name="bar_b")


def c07_tubes(S):
    """Macro on two spun hematocrit centrifuge glass tubes held up against daylight window: before vs after (-22% yellow plasma!)."""
    f0 = S.f("C07", "twenty-two")
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.22)
    places.outside(S, "city", "day", 2, (0, 1))
    # Bright clean window daylight behind
    places.soft((0.0, 1.4, 0.3), (0.0, 0.0, 0.0), 180, (0.95, 0.97, 1.0), 2.8)
    # Rack bar base + two crystal-clear spun glass tubes
    glass_m = Q.clear_glass("tube_glass", (0.95, 0.98, 0.99))
    rbc_m = Q.col("spun_rbc", (0.34, 0.015, 0.015), rough=0.18, coat=0.7)
    plas_m = Q.col("spun_plasma", (0.96, 0.84, 0.42), rough=0.06, coat=1.0, alpha=0.72, glow=0.42)
    cap_m = Q.col("tube_cap", (0.14, 0.34, 0.46), rough=0.4)
    steel_m = Q.col("rack_st", (0.58, 0.60, 0.62), rough=0.25, metal=1.0)
    k = Q.Kit()
    k.box((0.46, 0.10, 0.02), (0.0, 0.0, -0.22), steel_m, 0.004)
    # Tube 1 (Left — BEFORE: 100% plasma height = 0.22)
    # Tube 2 (Right — AFTER: 22% less plasma = 0.171!)
    for cx, rbc_h, plas_h in ((-0.095, 0.17, 0.22), (0.095, 0.17, 0.171)):
        k.lathe([(0.0, -0.20), (0.032, -0.195), (0.032, 0.22), (0.035, 0.232), (0.029, 0.232)], glass_m, (cx, 0.0, 0.0), "Z", 32)
        k.lathe([(0.0, -0.192), (0.028, -0.188), (0.028, -0.192 + rbc_h), (0.0, -0.192 + rbc_h)], rbc_m, (cx, 0.0, 0.0), "Z", 24)
        k.lathe([(0.0, -0.192 + rbc_h), (0.028, -0.192 + rbc_h), (0.028, -0.192 + rbc_h + plas_h), (0.0, -0.192 + rbc_h + plas_h)], plas_m, (cx, 0.0, 0.0), "Z", 24)
        k.lathe([(0.0, 0.225), (0.036, 0.225), (0.036, 0.255), (0.0, 0.255)], cap_m, (cx, 0.0, 0.0), "Z", 24)
    # Subtle glowing horizontal reference line showing the exact drop (-22%)
    line_m = Q.col("ref_line", (1.0, 0.42, 0.14), glow=3.2)
    k.box((0.28, 0.004, 0.003), (0.0, -0.038, -0.192 + 0.17 + 0.22), line_m)
    k.box((0.12, 0.004, 0.003), (0.095, -0.038, -0.192 + 0.17 + 0.171), Q.col("ref_low", (0.20, 0.85, 1.0), glow=3.0))
    k.ob("hematocrit_tubes")
    places.soft((-0.4, -0.9, 0.25), (0.0, 0.0, 0.04), 52, (1.0, 0.92, 0.80), 0.9)
    _ = f0


def c08_mri(S):
    """Clinical bright MRI scanner bore: volunteer slides legs-first into the glowing humming ring."""
    f0 = S.f("C08", 0)
    cut = S.f("C08", "thigh")
    lie = {
        **moves.bases()["LIE"],
        "look": (0.0, -0.4, 2.2),
    }
    m = moves.stand("lying", seed=51, at=(0.0, 0.0, 0.0), yaw=0, size=1.0, pose=lie, face="calm")
    m_slide = m.ride(lambda g: Matrix.Translation((0.0, lerp(-0.85, 0.55, st((g - f0) / max(1.0, cut - f0 + 18))), 0.80)))
    S.person("vol", look=VOL_A, seed=51, size=1.0, **m_slide)
    if S.ghost:
        return
    places.begin(S, far=80.0, exposure=0.25)
    S.sky((0.08, 0.10, 0.12), 0.6)
    white = Q.col("mri_white", (0.86, 0.88, 0.90), rough=0.24, coat=0.45)
    floor_m = Q.grain("mri_floor", (0.36, 0.39, 0.42), (0.48, 0.50, 0.54), scale=40, bump=0.03, rough=0.25, coat=0.35)
    places.shell(S, -4.0, 4.0, -4.8, 4.4, 3.2, Q.col("mri_wall", (0.58, 0.63, 0.68), rough=0.65), floor_m, ceiling=white)
    # Sculpted curved MRI gantry ring at y = 1.05
    k = Q.Kit()
    k.lathe(
        [(0.48, -0.72), (0.52, -0.66), (0.52, 0.66), (0.48, 0.72), (1.12, 0.72), (1.20, 0.62), (1.20, -0.62), (1.12, -0.72)],
        white,
        (0.0, 1.05, 1.02),
        "Y",
        48,
    )
    # Soft cyan interior bore ring LED
    led = Q.col("mri_led", (0.28, 0.78, 1.0), glow=6.5)
    k.tube([(0.495 * math.cos(a), 0.44, 1.02 + 0.495 * math.sin(a)) for a in np.linspace(0, TAU, 48)], 0.016, led, n=8)
    k.tube([(0.495 * math.cos(a), 1.64, 1.02 + 0.495 * math.sin(a)) for a in np.linspace(0, TAU, 48)], 0.016, led, n=8)
    k.ob("mri_gantry")
    # Sliding MRI table synced to volunteer
    kt = Q.Kit()
    kt.box((0.62, 2.2, 0.08), (0.0, 0.0, 0.78), Q.col("mri_pad", (0.14, 0.22, 0.28), rough=0.55), 0.025)
    table = kt.ob("mri_table")
    S.move(table, lambda g: Matrix.Translation((0.0, lerp(-0.85, 0.55, st((g - f0) / max(1.0, cut - f0 + 18))), 0.0)))
    places.soft((-1.6, -2.5, 2.5), (0.0, 0.8, 1.0), 85, (0.94, 0.97, 1.0), 1.8)
    places.soft((1.8, 0.0, 1.8), (0.0, 0.8, 1.0), 65, (0.45, 0.76, 1.0), 1.5)


def c08_slice(S):
    """Illuminated cross-sectional MRI thigh slice: working front quads expand past 'before' outline (+10%) while hamstrings stay put!"""
    ten_f = S.f("C08", "ten")
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.28)
    S.sky((0.015, 0.024, 0.036), 0.6)
    k = Q.Kit()
    femur = Q.col("mri_bone", (0.10, 0.12, 0.16), rough=0.45)
    marrow = Q.col("mri_marrow", (0.94, 0.90, 0.80), glow=1.1)
    ham = Q.col("mri_ham", (0.18, 0.24, 0.34), rough=0.48, glow=0.35)
    outline_m = Q.col("mri_outline", (0.18, 0.86, 1.0), glow=3.8)
    quad_m = Q.col("mri_quad", (0.86, 0.30, 0.22), rough=0.42, glow=0.55)
    # Posterior hamstrings (unchanged! staggered slightly in Y to prevent z-fighting)
    for idx, (bx, bz) in enumerate(((-0.16, -0.18), (0.15, -0.17), (0.0, -0.26))):
        dy = idx * 0.004
        k.lathe([(0.0, -0.025 + dy), (0.155, -0.025 + dy), (0.155, 0.025 + dy), (0.0, 0.025 + dy)], ham, (bx, 0.0, bz), "Y", 28)
    # Central femur bone + bright marrow
    k.lathe([(0.0, -0.036), (0.082, -0.036), (0.082, 0.036), (0.0, 0.036)], femur, (0.0, 0.0, 0.02), "Y", 24)
    k.lathe([(0.0, -0.039), (0.044, -0.039), (0.044, 0.039), (0.0, 0.039)], marrow, (0.0, 0.0, 0.02), "Y", 20)
    # Crisp cyan "BEFORE" outline ring hovering slightly in front
    k.tube([(0.44 * math.cos(a), -0.042, 0.46 * math.sin(a)) for a in np.linspace(0, TAU, 64)], 0.0085, outline_m, n=8)
    k.ob("mri_base_slice")

    # Working anterior quads — expand upward & outward clearly past the cyan outline on "ten percent bigger"!
    # Stagger each lobe slightly along Y to avoid coplanar overlap z-fighting triangles.
    kq = Q.Kit()
    for idx, (bx, bz, r) in enumerate(((-0.155, 0.16, 0.165), (0.155, 0.16, 0.165), (0.0, 0.245, 0.135))):
        dy = -0.004 * idx
        kq.lathe([(0.0, -0.026 + dy), (r, -0.026 + dy), (r, 0.026 + dy), (0.0, 0.026 + dy)], quad_m, (bx, 0.0, bz), "Y", 28)
    quads = kq.ob("mri_quads")
    S.move(
        quads,
        lambda g: Matrix.Translation((0.0, 0.0, 0.036 * st((g - ten_f + 6) / 16.0)))
        @ Matrix.Diagonal((1.0 + 0.08 * st((g - ten_f + 6) / 16.0), 1.0, 1.0 + 0.10 * st((g - ten_f + 6) / 16.0), 1.0)),
        scale=True,
    )
    places.soft((0.0, -1.8, 0.8), (0.0, 0.0, 0.0), 75, (0.90, 0.96, 1.0), 1.8)


def c12_harvey(S):
    """London 1628 candlelit study: strictly hands ONLY (no face of Harvey!). Open book drawing + arm tied with band + lace-cuffed finger wiping vein flat."""
    showed_f = S.f("C12", "showed")
    end_f = S.f("C12", 1)
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.22)
    S.sky((0.014, 0.018, 0.032), 0.5)
    oak = Q.grain("oak1628", (0.12, 0.068, 0.032), (0.24, 0.14, 0.072), scale=2.8, axis=(1.0, 8.0, 8.0), bump=0.35, dist=0.005, rough=0.62)
    stone = Q.col("stone1628", (0.12, 0.11, 0.10), rough=0.88)
    places.shell(S, -3.2, 3.2, -3.2, 2.8, 2.8, stone, oak, ceiling=oak)

    # Heavy oak study table centered at y=0, tabletop z = 0.0
    k = Q.Kit()
    k.box((2.2, 1.2, 0.08), (0.0, 0.0, -0.04), oak, 0.012)
    # Open leather-bound anatomical book on the left (-0.36, -0.08)
    leather = Q.col("book_leather", (0.18, 0.06, 0.035), rough=0.65)
    parch = Q.col("parchment", (0.76, 0.66, 0.46), rough=0.85)
    ink = Q.col("ink1628", (0.09, 0.06, 0.04), rough=0.8)
    k.box((0.46, 0.34, 0.024), (-0.38, -0.08, 0.012), leather, 0.004, (0, 0, math.radians(-12)))
    for sgn in (-1, 1):
        k.box((0.20, 0.31, 0.016), (-0.38 + sgn * 0.105, -0.08, 0.028), parch, 0.002, (0, -sgn * 0.06, math.radians(-12)))
    # Drawn anatomical arm & branching veins ink sketch on the right page (NO text!)
    sk_base = Matrix.Translation((-0.28, -0.08, 0.038)) @ Matrix.Rotation(math.radians(-12), 4, "Z")
    k.tube([sk_base @ Vector((0.0, -0.11, 0.0)), sk_base @ Vector((0.0, 0.11, 0.0))], 0.016, ink, n=6)
    k.tube([sk_base @ Vector((-0.025, -0.09, 0.002)), sk_base @ Vector((-0.01, 0.0, 0.002)), sk_base @ Vector((-0.022, 0.09, 0.002))], 0.0032, ink, n=5)
    k.tube([sk_base @ Vector((0.018, -0.08, 0.002)), sk_base @ Vector((0.012, 0.02, 0.002)), sk_base @ Vector((0.025, 0.09, 0.002))], 0.0030, ink, n=5)
    # Small-paned rainy window behind table at y = 1.4
    lead = Q.col("lead_pane", (0.04, 0.04, 0.045), rough=0.5, metal=0.6)
    moon_pane = Q.col("moon_pane", (0.20, 0.32, 0.56), glow=1.6)
    k.box((1.2, 0.02, 1.1), (0.35, 1.45, 0.85), moon_pane)
    for gx in np.linspace(-0.25, 0.95, 5):
        k.box((0.02, 0.04, 1.1), (gx, 1.43, 0.85), lead)
    for gz in np.linspace(0.30, 1.40, 5):
        k.box((1.2, 0.04, 0.02), (0.35, 1.43, gz), lead)
    # Tallow candle in brass holder
    brass = Q.col("brass1628", (0.62, 0.44, 0.16), rough=0.28, metal=1.0)
    wax = Q.col("wax1628", (0.86, 0.80, 0.64), rough=0.55)
    flame = Q.col("flame1628", (1.0, 0.68, 0.24), glow=24.0)
    k.lathe([(0.0, 0.0), (0.068, 0.0), (0.060, 0.018), (0.018, 0.045), (0.024, 0.06)], brass, (-0.12, 0.26, 0.0), "Z", 20)
    k.lathe([(0.0, 0.058), (0.018, 0.058), (0.016, 0.22), (0.0, 0.22)], wax, (-0.12, 0.26, 0.0), "Z", 18)
    k.ball((-0.12, 0.26, 0.248), 0.016, flame, 12, (0.7, 0.7, 1.9))
    # Wooden staff gripped by subject at wrist end
    staff_m = Q.grain("staff1628", (0.14, 0.08, 0.04), (0.28, 0.16, 0.08), scale=6, bump=0.35, rough=0.7)
    k.tube([(0.02, -0.18, 0.04), (0.02, 0.16, 0.10)], 0.018, staff_m, n=12)
    # Cloth tourniquet band tied above the elbow
    band_m = Q.col("linen_band", (0.72, 0.66, 0.56), rough=0.9)
    k.lathe([(0.048, 0.26), (0.056, 0.26), (0.056, 0.305), (0.048, 0.305)], band_m, (0.04, -0.02, 0.075), "X", 28)
    k.ob("harvey_study")

    # Forearm resting on oak table
    arm = build_forearm_macro(
        S,
        "c12m",
        skin_hex=LEO["skin"],
        muscle_fn=lambda _g: 0.72,
        vein_fn=lambda _g: 1.0,
        wipe_fn=lambda g: st((g - showed_f) / max(1.0, end_f - showed_f - 10)),
        wet=0.14,
        at=(0.04, -0.02, 0.075),
        rot_xyz=(math.radians(-16), 0.0, 0.0),
    )
    # Harvey's hand/finger emerging from a crisp white lace cuff & dark wool sleeve (NO face anywhere!)
    doc_finger = finger_mesh("harvey_finger", skin_hex="#d4a486", lace_cuff=True)
    tip_rot = Euler((math.radians(78), 0.0, 0.0), "XYZ").to_matrix().to_4x4()

    def h_pos(g):
        u_prog = st((g - showed_f) / max(1.0, end_f - showed_f - 12))
        u = lerp(0.20, 0.58, u_prog)
        lift = 0.026 * (1.0 - st((g - showed_f + 8) / 8.0))
        return Matrix.Translation(arm["main_pt"](u, lift=lift + 0.005)) @ tip_rot

    S.move(doc_finger, h_pos)
    # Flickering warm candle key + cool moonlight window rim
    candle_li = R.area((-0.12, 0.26, 0.29), (0.14, -0.02, 0.08), 18, (1.0, 0.68, 0.34), 0.14)
    candle_li.visible_camera = False
    S.value(candle_li.data, "energy", lambda g: 18.0 + 3.2 * math.sin(g * 0.42) + 1.8 * math.sin(g * 0.91))
    places.soft((-0.45, -0.75, 0.52), (0.02, -0.02, 0.06), 24, (1.0, 0.78, 0.52), 0.7)
    places.soft((0.35, 1.15, 0.75), (0.12, -0.02, 0.08), 22, (0.42, 0.64, 1.0), 0.8)
    _ = (ANA, face_mood, clamp)
