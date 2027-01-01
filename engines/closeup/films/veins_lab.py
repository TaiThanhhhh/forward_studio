"""Sports lab & historical 1628 Harvey study stages for `veins`: C02 lab/pen, C07 squats/tubes, C08 MRI/slice, C12 Harvey."""
import math

import body_kit as BK
import moves
import numpy as np
import places
import props as Q
import rig as R
import veins_real as VR
from mathutils import Matrix, Vector
from veins_inside import _wipe
from veins_kit import (
    DOC_A,
    DOC_B,
    LIFTER80,
    TAU,
    VOL_A,
    VOL_B,
    attach_barbell,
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
    k.box((0.50, 0.11, 0.86), (0.0, -0.735, 0.745), red, 0.03, (math.radians(45), 0, 0))
    k.box((0.10, 0.10, 0.62), (0.0, -0.80, 0.31), blk, 0.01).box((0.10, 1.10, 0.08), (0.0, -0.40, 0.04), blk, 0.01)
    for sx in (-0.335, 0.335):
        k.tube([(sx, -0.42, 0.46), (sx, -0.30, 0.545), (sx, -0.16, 0.48)], 0.014, st_m, n=10)
    # Angled guide rails climbing toward +Y/+Z
    for sx in (-0.42, 0.42):
        k.tube([(sx, -0.02, 0.60), (sx, 1.26, 1.88)], 0.032, st_m, n=12)
        k.box((0.08, 0.08, 0.62), (sx, 0.02, 0.31), blk, 0.01)
        k.box((0.08, 1.6, 0.12), (sx, 0.72, 0.06), blk, 0.01)
        k.box((0.08, 0.08, 1.85), (sx, 1.26, 0.93), blk, 0.01)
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
    # Máy ép chân 45 độ: lưng ngả trên tựa, hai bàn chân áp phẳng vào bàn đạp, chân duỗi thì bàn đạp trượt lên ray
    way, hip = Vector((0.0, -0.7071, 0.7071)), Vector((0.0, 0.0, 0.553))

    def reach(g):
        return lerp(0.47, 0.755, st((g - f0) / max(1.0, cut - f0 + 10)))

    def drive(f):
        d, out = reach(f), {"pel": hip, "pelr": (-44.0, 0, 0), "sp": (-2.0, 0, 0), "ch": (4.0, 0, 0), "headr": (22.0, 0, 0)}
        for q, x in (("R", -1), ("L", 1)):
            out |= {f"ft{q}": hip + way * d + Vector((x * 0.15, 0, 0)), f"ftr{q}": (-135.0, 0, 0), f"on{q}": 0.0, f"curl{q}": 0.95,
                    f"ha{q}": Vector((x * 0.335, -0.10, 0.60)), f"had{q}": (0.0, -0.75, -0.66), f"hap{q}": (-x * 1.0, 0, 0), f"pol{q}": (x * 0.35, 0.80, -0.30)}
        return out
    base = {**moves.seat_pose(0.45, look=(0.0, -2.5, 2.4), hands="hang"), **moves.mood("strain")}
    m_lift = moves.Move(base, moves.drives(drive, list(drive(f0))), root=lambda _g: Matrix.Translation((0.0, -0.35, 0.0)) @ Matrix.Rotation(math.pi, 4, "Z"))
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
    ks.box((0.92, 0.05, 0.62), (0.0, 0.0, 0.0), blk, 0.012, (math.radians(45), 0, 0))
    for sgn in (-1, 1):
        ks.tube([(sgn * 0.48, 0.0, 0.0), (sgn * 0.78, 0.0, 0.0)], 0.025, st_m, n=10)
        for j in range(3):
            Q._plate(ks, sgn * (0.54 + 0.062 * j), 0.225, 0.052, Q.col(f"p80_{j}", (0.36, 0.04, 0.03) if j == 0 else (0.04, 0.06, 0.20), rough=0.5), st_m)
    sled = ks.ob("legpress_sled")

    def sled_pos(g):
        d = reach(g) + moves.SOLE + moves.SHOE + 0.025
        return Matrix.Translation((0.0, -0.35 + 0.7071 * d - 0.05, hip.z + 0.7071 * d + 0.05))

    S.move(sled, sled_pos)
    # Thin sensor line dropped cleanly from lifter's elbow down along the floor to the chart recorder desk
    kl = Q.Kit()
    kl.tube([(-0.34, -0.62, 0.72), (-0.52, -0.30, 0.06), (-1.20, 1.15, 0.04), (-1.45, 1.48, 0.76)], 0.0045, Q.col("sensor_line", (0.75, 0.75, 0.72), rough=0.45), n=6)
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
    m1 = moves.lift("squat", f0 - 18, reps=2, down=22, up=20, rest=8, effort=0.65, at=(-0.36, -0.15, 0.0), yaw=-16, size=1.0, face="strain")
    m2 = moves.lift("squat", f0 - 16, reps=2, down=22, up=20, rest=8, effort=0.65, at=(0.62, 1.35, 0.0), yaw=16, size=0.94, face="strain")
    S.person("vol_a", look=VOL_A, seed=31, size=1.0, **m1)
    S.person("vol_b", look=VOL_B, seed=32, size=0.94, **m2)
    # Spotters standing cleanly behind them (no clipping into barbells!)
    ms1 = moves.stand("waiting", seed=41, at=(-1.10, 1.00, 0.0), yaw=-15, size=1.0)
    ms2 = moves.stand("waiting", seed=42, at=(0.95, 2.25, 0.0), yaw=15, size=0.94)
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
    places.soft((0.0, 1.4, 0.3), (0.0, 0.0, 0.0), 45, (0.95, 0.97, 1.0), 2.8)
    # Rack bar base + two crystal-clear spun glass tubes
    glass_m = Q.clear_glass("tube_glass", (0.95, 0.98, 0.99))
    rbc_m = Q.col("spun_rbc", (0.20, 0.008, 0.008), rough=0.30, coat=0.3)
    plas_m = Q.col("spun_plasma", (0.80, 0.56, 0.14), rough=0.10, coat=0.6, alpha=0.80)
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
    line_m = Q.col("ref_line", (1.0, 0.42, 0.14), glow=1.2)
    k.box((0.28, 0.004, 0.003), (0.0, -0.038, -0.192 + 0.17 + 0.22), line_m)
    k.box((0.12, 0.004, 0.003), (0.095, -0.038, -0.192 + 0.17 + 0.171), Q.col("ref_low", (0.20, 0.85, 1.0), glow=1.2))
    k.ob("hematocrit_tubes")
    places.soft((-0.4, -0.9, 0.25), (0.0, 0.0, 0.04), 14, (1.0, 0.92, 0.80), 0.9)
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
    m_slide = m.ride(lambda g: Matrix.Translation((0.0, lerp(-0.85, 0.55, st((g - f0) / max(1.0, cut - f0 + 18))), 0.80)) @ Matrix.Rotation(math.pi, 4, "Z"))     # chụp đùi: chân vào trước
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
        [(0.48, -0.72), (0.52, -0.66), (0.52, 0.66), (0.48, 0.72), (1.12, 0.72), (1.20, 0.62), (1.20, -0.62), (1.12, -0.72), (0.56, -0.735), (0.48, -0.72)],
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


def _cuff(root, c, r):
    """Cổ tay áo ren trắng xếp ly và ống tay len sẫm."""
    lace, wool = Q.col("lace1628", (0.80, 0.76, 0.66), rough=0.85), Q.fabric("wool1628", (0.030, 0.026, 0.030), 700)
    th = np.linspace(0, TAU, 120, endpoint=False)

    def tube(rows, mat, name):
        co = np.array([[(c.x + math.cos(t) * (q + w * math.sin(k * t)), c.y + math.sin(t) * (q + w * math.sin(k * t)), c.z + z) for t in th] for q, z, w, k in rows])
        ob = BK.mesh(Q.tagged(name), co, BK.grid_faces(len(rows), 120), mat)
        ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.0012
        ob.parent = root
    tube([(r * 1.62, -0.052, 0.0050, 22), (r * 1.50, -0.040, 0.0042, 22), (r * 1.30, -0.022, 0.0026, 22), (r * 1.14, -0.006, 0.0008, 22), (r * 1.12, 0.010, 0.0, 22)], lace, "lace")
    tube([(r * 1.20, -0.012, 0.0, 5), (r * 1.30, 0.004, 0.0010, 5), (r * 1.42, 0.060, 0.0022, 5), (r * 1.70, 0.150, 0.0030, 5), (r * 2.0, 0.300, 0.0040, 5)], wool, "sleeve")


def c12_harvey(S):
    """London 1628, đèn nến: cẳng tay người thử buộc băng trên khuỷu nằm trên bàn, hai bàn tay William Harvey (chỉ thấy tay) đè và vuốt gân. Quyển sách mở hình vẽ đúng thí nghiệm đó."""
    showed, end = S.f("C12", "showed"), S.f("C12", 1)
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.30)
    S.sky((0.014, 0.018, 0.032), 0.5)
    oak = Q.grain("oak1628", (0.10, 0.055, 0.026), (0.22, 0.125, 0.062), scale=2.8, axis=(8.0, 1.0, 8.0), bump=0.35, dist=0.003, rough=0.50, coat=0.15)
    stone = Q.col("stone1628", (0.12, 0.11, 0.10), rough=0.88)
    places.shell(S, -3.2, 3.2, -3.2, 2.8, 2.8, stone, oak, ceiling=oak)
    k = Q.Kit().box((2.2, 1.5, 0.08), (0.0, 0.10, -0.04), oak, 0.012)
    leather, parch, ink = Q.col("book_leather", (0.16, 0.055, 0.030), rough=0.60, coat=0.1), Q.grain("parchment", (0.66, 0.55, 0.36), (0.80, 0.70, 0.50), scale=14, bump=0.08, rough=0.85), Q.col("ink1628", (0.085, 0.050, 0.030), rough=0.8)
    # sách mở: hai chồng trang cong về gáy, trang phải vẽ cánh tay buộc băng với các dây tĩnh mạch
    bk = Matrix.Translation((-0.30, 0.12, 0.0)) @ Matrix.Rotation(math.radians(8), 4, "Z")
    k.box((0.42, 0.29, 0.007), (0, 0, 0.0035), leather, 0.002, mx=bk)
    page = lambda x: 0.010 + 0.024 * math.sin(min(1.0, abs(x) / 0.10) * math.pi / 2) - 0.012 * max(0.0, abs(x) - 0.10) / 0.10   # noqa: E731
    for s in (-1, 1):
        xs = np.linspace(0.002, 0.198, 26) * s
        k.grid([[bk @ Vector((x, y, page(x))) for y in np.linspace(-0.138, 0.138, 4)] for x in xs], parch)
        for j in range(5):
            k.tube([bk @ Vector((s * 0.198, -0.138, 0.008 + 0.004 * j)), bk @ Vector((s * 0.198, 0.138, 0.008 + 0.004 * j))], 0.0007, ink if j % 2 else parch, n=4)
    draw = lambda pts, w=0.0007: k.tube([bk @ Vector((x, y, page(x) + 0.0008)) for x, y in pts], w, ink, n=5, res=4)   # noqa: E731
    t = np.linspace(0, 1, 16)
    for y0 in (-0.062, 0.066):                                                      # hai hình vẽ: trước và sau khi vuốt
        draw([(0.030 + 0.150 * u, y0 + 0.021 + 0.008 * math.sin(3 * u)) for u in t], 0.0009)
        draw([(0.030 + 0.150 * u, y0 - 0.021 - 0.010 * math.sin(2.6 * u + 0.4)) for u in t], 0.0009)
        for q, a_ in ((0.004, 0.0), (-0.010, 1.4), (0.013, 2.5)):
            draw([(0.040 + 0.128 * u, y0 + q + 0.006 * math.sin(5 * u + a_)) for u in t if not (y0 > 0 and q == 0.004 and 0.35 < u < 0.7)], 0.0008)
        for dx in (0.158, 0.163, 0.168):
            draw([(dx, y0 - 0.026), (dx + 0.002, y0), (dx, y0 + 0.028)], 0.0007)
        for i in range(4):
            draw([(0.030, y0 - 0.016 + 0.010 * i), (0.014, y0 - 0.018 + 0.011 * i), (0.006, y0 - 0.017 + 0.011 * i)], 0.0008)
        for u in np.linspace(0.05, 0.95, 26):
            draw([(0.030 + 0.150 * u, y0 - 0.022 - 0.010 * math.sin(2.6 * u + 0.4)), (0.034 + 0.150 * u, y0 - 0.013 - 0.008 * math.sin(2.6 * u + 0.4))], 0.00035)
    rnd = np.random.RandomState(2)
    for i in range(24):                                                            # dòng chữ chép tay ở trang trái, chỉ là nét gợn
        y, x1 = 0.118 - i * 0.0102, -0.030 + rnd.uniform(-0.012, 0.004)
        draw([(x, y + 0.0014 * math.sin(x * 900 + i) * (0.6 + 0.4 * math.sin(x * 210 + i))) for x in np.arange(-0.180, x1, 0.0016)], 0.00035)
    # nến mỡ trên đế đồng, bút lông và lọ mực
    brass, wax, flame = Q.col("brass1628", (0.62, 0.44, 0.16), rough=0.28, metal=1.0), Q.col("wax1628", (0.86, 0.80, 0.64), rough=0.45), Q.col("flame1628", (1.0, 0.60, 0.20), glow=26.0)
    cx, cy = -0.21, 0.42
    k.lathe([(0.0, 0.0), (0.068, 0.0), (0.070, 0.006), (0.052, 0.010), (0.016, 0.026), (0.020, 0.045), (0.022, 0.060), (0.0, 0.060)], brass, (cx, cy, 0.0), n=36)
    k.lathe([(0.0, 0.055), (0.0155, 0.055), (0.0150, 0.170), (0.0135, 0.182), (0.0085, 0.178), (0.0, 0.176)], wax, (cx, cy, 0.0), n=26)
    for a_, ln in ((0.4, 0.045), (2.2, 0.070), (4.1, 0.030)):
        k.tube([(cx + 0.0150 * math.cos(a_), cy + 0.0150 * math.sin(a_), 0.180), (cx + 0.0165 * math.cos(a_), cy + 0.0165 * math.sin(a_), 0.180 - ln)], 0.0026, wax, n=8, radii=[0.8, 1.2])
    k.tube([(cx, cy, 0.176), (cx + 0.001, cy, 0.188)], 0.0009, ink, n=6)
    k.lathe([(0, 0), (0.024, 0), (0.026, 0.020), (0.014, 0.036), (0.016, 0.042), (0.011, 0.042), (0.0, 0.030)], Q.col("inkwell", (0.05, 0.055, 0.06), rough=0.3, metal=0.6), (-0.06, 0.40, 0), n=26)
    k.ob("harvey_study")
    fl = Q.Kit().lathe([(0, 0), (0.0040, 0.004), (0.0052, 0.011), (0.0034, 0.022), (0.0008, 0.036), (0, 0.038)], flame, n=18).ob("flame")
    S.move(fl, lambda g: Matrix.Translation((cx, cy, 0.182)) @ Matrix.Rotation(0.07 * math.sin(g * 0.42) + 0.04 * math.sin(g * 0.97), 4, "Y") @ Matrix.Diagonal((1, 1, 1 + 0.10 * math.sin(g * 0.7), 1)), scale=True)
    # cẳng tay nằm ngửa trên bàn: khuỷu phía xa, bàn tay về phía máy
    z_ = VR.FRONT
    y_ = Vector((0, 0, 1))
    turn = Matrix((y_.cross(z_), y_, z_)).to_4x4()                                 # hàng = trục đích: FRONT → lên trên, dọc tay → +y
    lay = Matrix.Translation((0.10, 0.06, 0.050)) @ Matrix.Rotation(math.radians(-9), 4, "Z") @ turn
    linen = Q.fabric("linen1628", (0.62, 0.57, 0.46), 900)

    def arm(prog):
        a = VR.forearm(S, "arm12", "#cf9a78", swell=lambda _g: 0.35, veins=lambda _g: 1.05, wipe=prog, at=lay)
        VR.band(a, 0.128, 0.150, 0.0030, Q.fabric("tourniquet", (0.42, 0.11, 0.075), 900), "tourniquet", folds=0.0003)
        VR.band(a, 0.172, 0.232, 0.0100, linen, "rolled_sleeve", rows=22, folds=0.0011, flare=0.006)
        return a
    _wipe(S, "harvey", showed - 6, showed + 8, end - 16, "#d9ac8c", cuff=_cuff, arm=arm, enter=showed)
    li = R.area((cx, cy, 0.215), (0.10, 0.06, 0.04), 3.2, (1.0, 0.62, 0.28), 0.05)
    li.visible_camera = False
    S.value(li.data, "energy", lambda g: 3.2 + 0.35 * math.sin(g * 0.42) + 0.20 * math.sin(g * 0.91))
    places.soft((-0.55, -0.30, 0.50), (0.05, 0.05, 0.04), 5.0, (1.0, 0.78, 0.52), 0.35)
    places.soft((0.75, 0.75, 0.75), (0.10, 0.06, 0.04), 7.5, (0.46, 0.66, 1.0), 0.5)
