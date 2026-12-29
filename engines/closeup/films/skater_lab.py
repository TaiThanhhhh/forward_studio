"""Balance lab stage (C04) for `skater`: dim sports lab, motorized rotating chair, Maya in eye-tracking goggles,
control girl holding the wall, researcher giving her water, and dual glowing eye-trace comparison screens."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, put
from skater_kit import (
    CONTROL_GIRL,
    FPS,
    MAYA_LAB,
    RESEARCHER,
    SHOE_SOLE,
    attach_to_bone,
    ease,
    glow_mat,
    goggles,
    sit_pose,
)


def _trace_screen(S, name, at, wave_amp, line_color, f_hl, boost_low=False, w=1.75, h=0.98):
    """Wall monitor showing a clean eye-movement trace (lines only, no text!)."""
    blk = col("trace_frame", (0.02, 0.022, 0.025), rough=0.35)
    bg = col("trace_bg", (0.010, 0.020, 0.032), rough=0.18, coat=0.4, glow=0.45)
    grid_m = col("trace_grid", (0.08, 0.16, 0.22), glow=0.55)
    line_m = glow_mat(f"{name}_line", line_color, strength=5.0)
    k = Kit()
    k.box((w + 0.04, 0.035, h + 0.04), (0, 0.018, 0), blk, 0.006)
    k.box((w, 0.004, h), (0, 0, 0), bg)
    # Minimal reference grid lines
    for gi in (-0.30, -0.15, 0.0, 0.15, 0.30):
        k.box((w * 0.90, 0.002, 0.003), (0, -0.002, gi), grid_m)
    for gx in np.linspace(-0.76, 0.76, 9):
        k.box((0.003, 0.002, h * 0.84), (gx, -0.002, 0), grid_m)
    root = empty(name)
    root.location = at
    k.ob(f"{name}_panel", root)

    # Scrolling waveform segments (bars/curve dots baked smoothly so trace feels alive)
    n_seg = 56
    pts = []
    for i in range(n_seg):
        u = i / (n_seg - 1)
        x = -w * 0.44 + w * 0.88 * u
        # Vestibulo-ocular nystagmus sawtooth-like swings!
        cyc = (u * 5.2) % 1.0
        saw = (cyc * 1.45 - 0.55) if cyc < 0.72 else (0.49 - (cyc - 0.72) * 3.8)
        z = wave_amp * h * 0.44 * saw
        pts.append((x, -0.006, z))
    w_ob = Kit().tube(pts, 0.010, line_m, n=8).ob(f"{name}_wave", root)
    w_ob.visible_shadow = False

    # Bright scanning cursor dot sweeping left->right
    cur_m = glow_mat(f"{name}_cur", (1.0, 1.0, 1.0), strength=9.0)
    cur = Kit().ball((0, 0, 0), 0.018, cur_m, 10).ob(f"{name}_cursor", root)
    cur.visible_shadow = False

    def cur_mx(g):
        u = ((g / FPS) * 0.42) % 1.0
        idx = u * (n_seg - 1)
        i0 = int(idx)
        i1 = min(n_seg - 1, i0 + 1)
        p = Vector(pts[i0]).lerp(Vector(pts[i1]), idx - i0)
        return Matrix.Translation(Vector(at) + p)

    S.move(cur, cur_mx)
    if boost_low:
        # Pulsing emphasis glow on Maya's calmer lower curve on "thirty percent weaker"
        nt = line_m.node_tree
        em = next((nd for nd in nt.nodes if nd.type == "EMISSION"), None)
        if em:
            S.value(em.inputs["Strength"], "default_value", lambda g: 4.5 + 4.5 * ease((g - f_hl + 4) / 14.0))
    return root


def c04(S):
    """Dim sports balance lab:
    - Setup 1: Maya sits in a slowly rotating motorized research chair wearing sleek eye-tracking goggles, calm focus.
    - Setup 2: Over researcher's shoulder (handing water bottle), control girl holding the wall pale/dizzy,
      two glowing eye-trace screens comparing tall control swings vs ~30% lower skater swings."""
    f0 = S.f("C04", 0.0)
    f_ref = S.f("C04", "reflex")
    f_thirty = S.f("C04", "thirty")

    # Chair center at (0, -0.35, 0), slowly spinning CCW
    chair_pos = Vector((0.0, -0.35, 0.0))

    def chair_ang(g):
        return 0.72 * ((g - f0) / FPS)

    def chair_mx(g):
        return Matrix.Translation(chair_pos) @ Matrix.Rotation(chair_ang(g), 4, "Z")

    # Maya seated calmly in the motorized chair, facing toward camera (-y) at midpoint of Setup 1
    def maya_root(g):
        return chair_mx(g) @ Matrix.Rotation(math.radians(-18), 4, "Z") @ Matrix.Scale(0.93, 4)

    maya_pose = sit_pose(seat_h=0.50, feet_up=True, legs_spread=0.11)
    # Relaxed hands resting on armrests
    maya_pose["haR"] = (-0.28, -0.08, 0.67)
    maya_pose["haL"] = (0.28, -0.08, 0.67)
    maya_pose["curlR"] = 0.55
    maya_pose["curlL"] = 0.55
    maya_pose["look"] = (0.0, -3.5, 1.25)

    S.person(
        "maya",
        base=maya_pose,
        look=MAYA_LAB,
        size=0.93,
        root=maya_root,
        keys=[
            (f0, {**moves.mood("calm", 0.8), "headr": (0, 0, 0)}, 6),
            (f_ref, {**moves.mood("focus", 0.45), "headr": (0, 6, 0)}, 10),
        ],
        seed=11,
    )

    # Control girl leaning weakly near the wall right below the right screen
    ctrl_base = moves.stand("tired", seed=21, at=(1.15, 2.55, 0.0), yaw=22.0, size=0.92, face="pain")
    S.person(
        "ctrl",
        base=ctrl_base["base"],
        drive=ctrl_base["drive"],
        root=ctrl_base["root"],
        look=CONTROL_GIRL,
        size=0.92,
        keys=[
            (f0, {**moves.mood("tired", 0.85), "headr": (8, -14, -10)}, 8),
            (f_ref, {**moves.mood("fear", 0.35), "headr": (12, -18, -12)}, 10),
        ],
        seed=21,
    )

    # Researcher in lab coat handing her a water bottle, clearly visible under the screens
    res_m = moves.stand("relaxed", seed=31, at=(0.48, 1.95, 0.0), yaw=128.0, size=1.0, face="calm")
    S.person(
        "researcher",
        base=res_m["base"],
        drive=res_m["drive"],
        root=res_m["root"],
        look=RESEARCHER,
        keys=[(f0, moves.mood("calm"), 6)],
        seed=31,
    )

    S.track("chair", lambda _g: Vector((0.0, -0.35, 1.18)))
    S.track("screens_mid", lambda _g: Vector((0.0, 4.2, 1.92)))
    if S.ghost:
        return

    places.sport_lab(S, time="dim", treadmill=None, bed=False, plates=False, people=False)

    # Motorized turntable base + modern lab swivel chair
    ch = Q.office_chair((0.06, 0.08, 0.11), name="rotary_chair")
    ch.root.location = chair_pos
    S.move(ch.seat, lambda g: Matrix.Rotation(chair_ang(g), 4, "Z"))
    # Sleek motorized cylindrical plinth under the chair
    pl_m = col("plinth_alu", (0.18, 0.20, 0.23), rough=0.35, metal=0.75)
    ring_m = glow_mat("plinth_led", (0.15, 0.85, 1.0), strength=3.6)
    Kit().lathe([(0, 0), (0.46, 0), (0.46, 0.05), (0.42, 0.075), (0, 0.075)], pl_m, (0, -0.35, 0), n=36).lathe(
        [(0.464, 0.015), (0.464, 0.032)], ring_m, (0, -0.35, 0), n=36
    ).ob("motor_base")

    # Sleek eye-tracking goggles mounted precisely at eyes in head-bone rest coords (figure.J)!
    gog = goggles("maya_goggles")
    attach_to_bone(S, gog, "maya", "head", Matrix.Translation((0.0, -0.158, 1.518)))

    # Water bottle held in researcher's right hand (rest coords via shoot.AT)
    import shoot  # noqa: PLC0415
    bot = Q.bottle((0.18, 0.56, 0.72), name="water_bot", style="sport")
    attach_to_bone(S, bot.root, "researcher", "handR", Matrix.Translation(shoot.AT["handR"][1] + Vector((0.0, -0.02, -0.08))))

    # Two prominent glowing eye-trace comparison screens on the far dark wall (y = 4.30)
    # Left screen: Control girl (tall orange/coral swings)
    _trace_screen(S, "scr_ctrl", (-1.00, 4.24, 1.98), wave_amp=0.88, line_color=(1.0, 0.36, 0.16), f_hl=f_thirty, boost_low=False)
    # Right screen: Skater Maya (clearly ~30% lower calm teal swings)
    _trace_screen(S, "scr_maya", (1.02, 4.24, 1.98), wave_amp=0.58, line_color=(0.14, 0.90, 0.78), f_hl=f_thirty, boost_low=True)

    # Warm soft face key light tracking Maya's front + cool rim from screens
    li_m = bpy.data.lights.new("maya_face_key", "AREA")
    li_m.energy, li_m.color, li_m.size = 58.0, (1.0, 0.89, 0.76), 1.4
    ob_lm = put("maya_face_key", li_m, None, (0.95, -2.5, 2.05))
    R.aim(ob_lm, (0.0, -0.35, 1.18))

    li_c = bpy.data.lights.new("ctrl_key", "AREA")
    li_c.energy, li_c.color, li_c.size = 42.0, (0.76, 0.88, 1.0), 1.6
    ob_lc = put("ctrl_key", li_c, None, (1.2, -0.2, 2.2))
    R.aim(ob_lc, (2.05, 1.55, 1.25))

    # Avoid unused import warnings
    _ = SHOE_SOLE
