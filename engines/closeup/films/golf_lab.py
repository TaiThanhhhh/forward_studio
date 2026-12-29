"""University wind tunnel, cutaway workbench, polishing range & dual wake payoff: c07–c14."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from golf_kit import (
    MAYA_LAB,
    MAYA_SZ,
    TECH,
    TECH_SZ,
    animate_flow,
    cut_ball,
    dimpled_ball,
    face_fill,
    flow_mat,
    glow_mat,
    mixf,
    raise_hand_pose,
    ramp,
    ramp_ab,
    ribbon_sheet,
    smooth_ball,
    soft_light,
    sphere_stream_curve,
    spring_scale,
    turn_m,
    wake_swirls,
)
from mathutils import Matrix, Vector


def _laser_sheet(S, z_center=1.25, h=1.15, length=2.4, x=0.0):
    """Thin luminous green laser sheet slicing vertically along the wind tunnel flow."""
    m = glow_mat("laser_green", (0.14, 1.0, 0.44), power=1.1, alpha=0.08)
    k = Q.Kit()
    k.add([
        (x, -length * 0.45, z_center - h * 0.5),
        (x, length * 0.65, z_center - h * 0.5),
        (x, length * 0.65, z_center + h * 0.5),
        (x, -length * 0.45, z_center + h * 0.5),
    ], [(0, 1, 2, 3)], m, False)
    ob = k.ob("laser_sheet")
    ob.visible_shadow = False
    return ob


def _hide_obj(name):
    ob = bpy.data.objects.get(name)
    if ob:
        ob.hide_render = True
        ob.hide_viewport = True


def _maya_at_glass(S, name="maya", at=(2.16, -0.35, 0.0), yaw=-90.0, face="curious", keys=(), hands_fn=None, lean_back=None):
    base = moves.stand("curious", seed=3, at=at, yaw=yaw, size=MAYA_SZ, face=face, arms=False)
    if hands_fn is not None:
        base = hands_fn(base)
    if lean_back is not None:
        add = lambda q: (lambda g: (1.0, tuple(v * lean_back(g) for v in q)))
        base = base.plus({"+sp": add((-4, 0, 0)), "+ch": add((-6, 0, 0)), "+pel": add((0.06, 0, 0))})
    S.person(name, look=MAYA_LAB, size=MAYA_SZ, seed=3, keys=keys, **base)


def _tunnel_lights(S, z_c=1.25):
    soft_light((-1.0, -1.6, z_c + 0.5), (0.0, 0.0, z_c), 34.0, (0.55, 1.0, 0.72), 1.4)
    soft_light((0.9, -1.1, z_c + 0.6), (0.0, 0.0, z_c), 24.0, (0.94, 0.98, 1.0), 1.2)
    soft_light((-0.8, 1.4, z_c - 0.1), (0.0, 0.0, z_c), 18.0, (0.28, 0.72, 1.0), 1.2)


# ================================================================ C07: wind tunnel glass + green sheet turns on
def c07(S):
    f0, f_hide, f_skin = S.f("C07", 0), S.f("C07", "hides"), S.f("C07", "skin")
    _maya_at_glass(S, at=(2.18, -0.35, 0.0), yaw=-90.0, face="curious", keys=[
        (f0, {"look": (0.0, 0.0, 1.25), **moves.mood("curious")}, 6),
        (f_skin, {"look": (0.0, 0.0, 1.38), **moves.mood("surprise", 0.7)}, 7),
    ])
    ball_pos = Vector((0.0, 0.0, 1.25))
    S.track("ball", lambda g: ball_pos)
    S.track("skin", lambda g: ball_pos + Vector((0.0, -0.02, 0.25)))
    if S.ghost:
        return
    places.wind_tunnel(S, kind="model", wind=20.0)
    r = 0.24
    db = dimpled_ball(r, name="c07_ball", subdiv=6, depth=0.032)
    S.move(db, lambda g: Matrix.Translation(ball_pos))
    sheet = _laser_sheet(S, z_center=1.25, h=1.15, length=2.2)
    S.value(Q.glow(sheet.data.materials[0]), "default_value", lambda g: 0.2 + 2.8 * ramp_ab(g, f_hide - 2, f_skin + 4))
    # Thin glowing skin of air clinging right on the upper curve
    sk_m = flow_mat("c07_skin", (0.72, 1.0, 0.85), power=4.4, stripes=3.5, duty=0.72, alpha=0.90)
    animate_flow(S, sk_m, speed=1.8)
    wrap = Q.empty("c07_wrap")
    S.move(wrap, lambda g: Matrix.Translation(ball_pos))
    curves = [sphere_stream_curve(-0.75, 0.85, z0, r, n=48, curl_amp=0.008) for z0 in (0.02, 0.05, 0.09, -0.03)]
    rb = ribbon_sheet("c07_ribbons", curves, width=0.026, mat=sk_m, normal=(1, 0, 0), parent=wrap)
    S.value(Q.glow(sk_m), "default_value", lambda g: 0.0 + 4.4 * ramp_ab(g, f_skin - 6, f_skin + 4))
    _ = rb
    _tunnel_lights(S)
    face_fill(S, "maya", dist=0.95, side=0.25, power=36.0, color=(1.0, 0.86, 0.72))


# ================================================================ C08: smooth ball — neat parallel laminar layers
def c08(S):
    f0 = S.f("C08", 0)
    ball_pos = Vector((0.0, 0.0, 1.25))
    _maya_at_glass(S, at=(2.18, -0.35, 0.0), yaw=-90.0, face="focus", keys=[
        (f0, {"look": (0.0, 0.0, 1.32), **moves.mood("focus")}, 6),
    ])
    S.track("ball", lambda g: ball_pos)
    S.track("layers", lambda g: ball_pos + Vector((0.0, -0.05, 0.34)))
    if S.ghost:
        return
    places.wind_tunnel(S, kind="model", wind=18.0)
    r = 0.27
    sb = smooth_ball(r, color=(0.90, 0.91, 0.92), name="c08_smooth", subdiv=6, rough=0.08, coat=1.0)
    S.move(sb, lambda g: Matrix.Translation(ball_pos))
    _laser_sheet(S, z_center=1.25, h=1.25, length=2.4)
    wrap = Q.empty("c08_wrap")
    S.move(wrap, lambda g: Matrix.Translation(ball_pos))
    # Stacked parallel laminar sheets: lowest slowest, each above faster — NEVER mixing lanes!
    for i, (z0, spd, col) in enumerate((
        (0.285, 0.55, (0.58, 1.0, 0.76)),
        (0.325, 0.95, (0.72, 1.0, 0.88)),
        (0.370, 1.40, (0.82, 0.98, 1.0)),
        (0.420, 1.85, (0.90, 0.98, 1.0)),
        (0.475, 2.30, (0.95, 1.0, 1.0)),
    )):
        fm = flow_mat(f"c08_lam_{i}", col, power=3.6, stripes=3.6, duty=0.58, alpha=0.84)
        animate_flow(S, fm, speed=spd, phase=i * 0.35)
        pts = sphere_stream_curve(-0.95, 1.05, z0, r, n=52, separate=False)
        ribbon_sheet(f"c08_sheet_{i}", [pts], width=0.024, mat=fm, normal=(1, 0, 0), parent=wrap)
    # Matching lower sheets
    bm = flow_mat("c08_lam_bot", (0.68, 0.98, 0.88), power=3.0, stripes=3.2, duty=0.52, alpha=0.72)
    animate_flow(S, bm, speed=1.35)
    ribbon_sheet("c08_bot", [sphere_stream_curve(-0.95, 1.05, z0, r, n=48) for z0 in (-0.295, -0.35, -0.415)],
                 width=0.024, mat=bm, normal=(1, 0, 0), parent=wrap)
    _tunnel_lights(S)
    face_fill(S, "maya", dist=0.95, side=0.25, power=30.0)


# ================================================================ C09: smooth ball breaks away early + wide wake
def c09(S):
    _f0, f_wake = S.f("C09", 0), S.f("C09", "leaves")
    ball_pos = Vector((0.0, 0.0, 1.25))
    # Maya pulls back slightly from the glass when she sees the wide turbulent wake!
    _maya_at_glass(S, at=(2.20, -0.25, 0.0), yaw=-90.0, face="curious",
                   lean_back=lambda g: ramp_ab(g, f_wake - 2, f_wake + 16),
                   keys=[(f_wake + 2, {**moves.mood("surprise", 0.85), "look": (0.0, 0.55, 1.25)}, 6)])
    S.track("ball", lambda g: ball_pos)
    S.track("sep", lambda g: ball_pos + Vector((0.0, 0.04, 0.30)))
    S.track("wake", lambda g: ball_pos + Vector((0.0, 0.65, 0.0)))
    if S.ghost:
        return
    places.wind_tunnel(S, kind="model", wind=20.0)
    r = 0.27
    sb = smooth_ball(r, color=(0.90, 0.91, 0.92), name="c09_smooth", subdiv=6, rough=0.08, coat=1.0)
    S.move(sb, lambda g: Matrix.Translation(ball_pos))
    _laser_sheet(S, z_center=1.25, h=1.45, length=2.8)
    wrap = Q.empty("c09_wrap")
    S.move(wrap, lambda g: Matrix.Translation(ball_pos))
    # Early separation near equator (sep_y = -0.02!) bursting into wide billowing wake
    fm = flow_mat("c09_sep", (0.76, 1.0, 0.92), power=2.6, stripes=2.2, duty=0.68, alpha=0.82)
    animate_flow(S, fm, speed=1.9)
    curves = [sphere_stream_curve(-0.90, 1.35, z0, r, n=56, separate=True, sep_y=-0.02, wake_spread=1.35, curl_amp=0.036, curl_freq=7.0)
              for z0 in (0.285, 0.33, 0.385, -0.285, -0.33, -0.385)]
    ribbon_sheet("c09_ribbons", curves, width=0.028, mat=fm, normal=(1, 0, 0), parent=wrap)
    # Wide churning low-pressure wake coils
    wm = flow_mat("c09_wake_m", (0.36, 0.80, 1.0), power=3.0, stripes=2.6, duty=0.60, alpha=0.72)
    animate_flow(S, wm, speed=-0.95)
    wake_swirls("c09_swirls", (0, 0, 0), r, length=1.05, wide=r * 1.15, mat=wm, count=8, seed=11, parent=wrap)
    _tunnel_lights(S)
    face_fill(S, "maya", dist=0.95, side=0.25, power=34.0)


# ================================================================ C10: low pressure sucks confetti + rod bends & spring stretches
def c10(S):
    f0, f_drag = S.f("C10", 0), S.f("C10", "drags")
    pull = lambda g: 0.14 * ramp_ab(g, f_drag - 8, f_drag + 20)
    ball_pos = lambda g: Vector((0.0, pull(g), 1.25))
    _maya_at_glass(S, at=(2.18, -0.25, 0.0), yaw=-90.0, face="focus", keys=[
        (f_drag + 4, {**moves.mood("relief", 0.5), "brow": 0.45, "look": (0.0, 0.35, 1.25)}, 7),
    ])
    S.track("ball", ball_pos)
    S.track("spring", lambda g: Vector((0.0, 0.52, 1.25)))
    if S.ghost:
        return
    places.wind_tunnel(S, kind="model", wind=20.0)
    _hide_obj("sting")
    r = 0.25
    sb = smooth_ball(r, color=(0.90, 0.91, 0.92), name="c10_smooth", subdiv=6, rough=0.08, coat=1.0)
    S.move(sb, lambda g: Matrix.Translation(ball_pos(g)))
    # Custom flexing vertical strut + horizontal spring scale behind ball!
    steel = Q.col("flex_rod", (0.50, 0.52, 0.55), rough=0.28, metal=0.95)
    rod = Q.Kit().tube([(0, 0, 0), (0, 0, 1.25)], 0.014, steel, n=12).ob("flex_rod")
    S.move(rod, lambda g: Matrix.Translation((0.0, 0.92, 0.0)) @ turn_m(-0.10 * pull(g) * 6.0, 0, 0))
    sc = spring_scale("drag_spring")
    S.move(sc["root"], lambda g: Matrix.Translation((0.0, 0.25 + pull(g), 1.25)))
    # Coil stretches to 1.0 + 1.15 * ramp!
    S.value(sc["coil"], "scale", lambda g: 1.0 + 1.15 * ramp_ab(g, f_drag - 8, f_drag + 20), 1)
    # Paper confetti sucked FORWARD (-y) into the low-pressure pocket behind the ball!
    paper_m = Q.col("confetti_paper", (0.94, 0.88, 0.72), rough=0.65)
    rnd = R.rng(23)
    for i in range(14):
        ox = rnd.uniform(-0.18, 0.18)
        oz = rnd.uniform(-0.18, 0.18)
        start_y = rnd.uniform(0.75, 1.25)
        delay = i * 2.5
        cf = Q.Kit().box((0.042, 0.004, 0.032), (0, 0, 0), paper_m, 0.001).ob(f"confetti_{i}")
        S.move(cf, lambda g, ox=ox, oz=oz, sy=start_y, d=delay, i=i: Matrix.Translation((
            ox * (1.0 - 0.5 * ramp((g - f0 - d) / 42.0)),
            mixf(sy, 0.26 + pull(g), ramp((g - f0 - d) / 42.0)),
            1.25 + oz * (1.0 - 0.45 * ramp((g - f0 - d) / 42.0)) + 0.03 * math.sin((g - f0) * 0.25 + i),
        )) @ turn_m((g - f0) * 0.12 + i, (g - f0) * 0.09, i * 0.7))
    # Swirling low-pressure wake behind ball
    wm = flow_mat("c10_wake", (0.34, 0.76, 1.0), power=2.8, stripes=2.5, alpha=0.62)
    animate_flow(S, wm, speed=-0.9)
    wrap = Q.empty("c10_wrap")
    S.move(wrap, lambda g: Matrix.Translation(ball_pos(g)))
    wake_swirls("c10_swirls", (0, 0, 0), r, length=0.95, wide=r * 1.12, mat=wm, count=7, seed=19, parent=wrap)
    _tunnel_lights(S)
    face_fill(S, "maya", dist=0.95, side=0.25, power=34.0)


# ================================================================ C11: workbench cutaway ball + depth gauge + 3 paper sheets
def c11(S):
    f0, f_hun = S.f("C11", 0), S.f("C11", "hundredth")
    bz = 0.88
    ball_pt = Vector((0.0, -0.28, bz + 0.14))
    # Maya stands behind workbench squinting and laughing at how tiny 0.01 inch is!
    mm = moves.stand("curious", seed=3, at=(-0.18, 0.36, 0.0), yaw=-8, size=MAYA_SZ, face="curious", look=(0.0, -0.28, bz + 0.14))
    S.person("maya", look=MAYA_LAB, size=MAYA_SZ, seed=3, keys=[
        (f_hun - 4, {**moves.mood("joy", 0.92), "squint": 0.48}, 7),
    ], **mm)
    # Lab technician stands to the right side clearly separated
    tm = moves.stand("waiting", seed=25, at=(0.95, 0.18, 0.0), yaw=-45, size=TECH_SZ, face="calm", look=(0.0, -0.28, bz + 0.14))
    S.person("tech", look=TECH, size=TECH_SZ, seed=25, **tm)
    S.track("cut", lambda g: ball_pt)
    S.track("gauge", lambda g: ball_pt + Vector((0.0, -0.02, 0.125)))
    if S.ghost:
        return
    wall_m = Q.grain("lab_wall_c11", (0.28, 0.31, 0.34), (0.38, 0.41, 0.44), scale=2.5, bump=0.04, rough=0.45)
    floor_m = Q.grain("lab_fl_c11", (0.09, 0.095, 0.105), (0.15, 0.16, 0.17), scale=12, bump=0.05, rough=0.38)
    places.shell(S, -3.2, 3.2, -2.5, 2.4, 3.0, wall_m, floor_m, windows=[("N", -1.4, 1.4, 1.0, 2.4, 2, 0)])
    S.sky((0.06, 0.09, 0.13), 1.0)
    # Workbench table
    top_m = Q.grain("bench_top", (0.22, 0.17, 0.12), (0.34, 0.27, 0.20), scale=5, rough=0.42)
    steel = Q.col("bench_steel", (0.24, 0.26, 0.28), rough=0.35, metal=0.85)
    k = Q.Kit()
    k.box((2.4, 0.85, 0.06), (0.1, -0.32, bz - 0.03), top_m, 0.01)
    for lx in (-0.98, 1.18):
        for ly in (-0.66, 0.02):
            k.box((0.06, 0.06, bz - 0.06), (lx, ly, (bz - 0.06) * 0.5), steel)
    # Stand cradle for cutaway golf ball
    k.lathe([(0, 0), (0.065, 0), (0.050, 0.025), (0.028, 0.048), (0.028, 0.065), (0, 0.065)], steel, (ball_pt.x, ball_pt.y, bz), n=24)
    # Tray of spare white golf balls on left
    k.box((0.36, 0.28, 0.028), (-0.56, -0.28, bz + 0.014), Q.col("tray_blk", (0.05, 0.052, 0.06), rough=0.45), 0.008)
    # Stack of THREE crisp office paper sheets right next to the ball for 0.01" visual comparison!
    paper_m = Q.col("office_paper", (0.94, 0.93, 0.90), rough=0.65)
    for i in range(3):
        k.box((0.20, 0.14, 0.0018), (0.24, -0.30, bz + 0.001 + i * 0.0022), paper_m, 0.0004)
    # Brass depth gauge frame aligned directly over the top dimple of the cutaway ball
    brass = Q.col("gauge_brass", (0.72, 0.54, 0.22), rough=0.28, metal=0.92)
    k.box((0.028, 0.028, 0.37), (0.14, ball_pt.y, bz + 0.185), brass, 0.004)
    k.box((0.18, 0.026, 0.026), (0.06, ball_pt.y, bz + 0.35), brass, 0.004)
    k.ob("c11_bench")
    # Spare white balls neatly in tray
    for i in range(6):
        sb = dimpled_ball(0.022, name=f"tray_b_{i}", subdiv=5, depth=0.030)
        S.move(sb, lambda g, i=i: Matrix.Translation((-0.64 + (i % 3) * 0.08, -0.34 + (i // 3) * 0.08, bz + 0.044)))
    # Cutaway hero golf ball rotating slowly under bench lamp!
    cb = cut_ball(0.12, name="c11_cut_ball")
    S.move(cb, lambda g: Matrix.Translation(ball_pt) @ turn_m(0.0, 0.0, 0.18 * math.sin((g - f0) / 28.0)))
    # Moving fine measuring needle seated straight through the brass arm into the top dimple!
    needle = Q.Kit().lathe([(0, 0), (0.0012, 0.015), (0.0045, 0.095), (0.0045, 0.125), (0.016, 0.132), (0.016, 0.155), (0, 0.155)], brass, n=18).ob("gauge_needle")
    S.move(needle, lambda g: Matrix.Translation((ball_pt.x, ball_pt.y, bz + 0.286 - 0.028 * ramp_ab(g, f_hun - 10, f_hun + 8))))
    # Warm architect desk lamp + cool background rim (balanced exposure so red core & rim read crisply!)
    soft_light((-0.38, -0.58, 1.55), ball_pt, 28.0, (1.0, 0.84, 0.62), 0.55, gloss=True)
    soft_light((0.65, 0.85, 1.95), ball_pt, 18.0, (0.55, 0.78, 1.0), 1.3)
    face_fill(S, "maya", power=16.0)


# ================================================================ C12: dimpled ball — skin tumbles & hugs around rear!
def c12(S):
    f0 = S.f("C12", 0)
    ball_pos = Vector((0.0, 0.0, 1.25))
    _maya_at_glass(S, at=(2.18, -0.35, 0.0), yaw=-90.0, face="curious", keys=[
        (f0 + 25, {**moves.mood("joy", 0.6), "brow": 0.45}, 7),
    ])
    S.track("ball", lambda g: ball_pos)
    S.track("rim", lambda g: ball_pos + Vector((0.0, -0.02, 0.28)))
    if S.ghost:
        return
    places.wind_tunnel(S, kind="model", wind=22.0)
    r = 0.28
    db = dimpled_ball(r, name="c12_dimpled", subdiv=7, dimples=360, depth=0.042, rad=0.102)
    S.move(db, lambda g: Matrix.Translation(ball_pos))
    _laser_sheet(S, z_center=1.25, h=1.40, length=2.6)
    wrap = Q.empty("c12_wrap")
    S.move(wrap, lambda g: Matrix.Translation(ball_pos))
    # Turbulent curling boundary layer hugging PAST the equator (sep_y = +0.18!) into a narrow rear tail!
    fm = flow_mat("c12_tumble", (0.76, 1.0, 0.88), power=2.8, stripes=2.6, duty=0.68, alpha=0.86)
    animate_flow(S, fm, speed=2.2)
    curves = [sphere_stream_curve(-0.92, 1.28, z0, r, n=64, separate=True, sep_y=0.18, wake_spread=0.42, curl_amp=0.020, curl_freq=14.0)
              for z0 in (0.295, 0.33, 0.37, -0.295, -0.33, -0.37)]
    ribbon_sheet("c12_ribbons", curves, width=0.026, mat=fm, normal=(1, 0, 0), parent=wrap)
    # Compact narrow tail swirls
    wm = flow_mat("c12_tail", (0.34, 0.86, 1.0), power=2.8, stripes=3.0, alpha=0.65)
    animate_flow(S, wm, speed=-1.1)
    wake_swirls("c12_swirls", (0, 0, 0), r, length=0.72, wide=r * 0.45, mat=wm, count=6, seed=7, parent=wrap)
    _tunnel_lights(S)
    face_fill(S, "maya", dist=0.95, side=0.25, power=32.0)


# ================================================================ C13bench: polishing wheel lifts breath of white dust
def c13bench(S):
    f0, f_th = S.f("C13", 0), S.f("C13", "thousandth")
    bz = 0.90
    wheel_pt = Vector((0.0, 0.0, bz + 0.16))
    S.track("polish", lambda g: wheel_pt + Vector((0.0, -0.14, 0.02)))
    if S.ghost:
        return
    wall_m = Q.grain("pol_wall", (0.20, 0.23, 0.27), (0.30, 0.33, 0.38), scale=2.5, rough=0.45)
    floor_m = Q.grain("pol_fl", (0.08, 0.085, 0.095), (0.14, 0.15, 0.16), scale=12, rough=0.40)
    places.shell(S, -2.8, 2.8, -2.4, 2.4, 2.8, wall_m, floor_m)
    S.sky((0.05, 0.07, 0.10), 1.0)
    k = Q.Kit()
    k.box((2.0, 0.9, 0.06), (0, 0, bz - 0.03), Q.grain("pol_top", (0.18, 0.14, 0.10), (0.28, 0.22, 0.16), scale=6, rough=0.45), 0.01)
    felt = Q.col("polish_felt", (0.64, 0.59, 0.52), rough=0.85)
    hub = Q.col("polish_hub", (0.28, 0.30, 0.32), rough=0.32, metal=0.9)
    k.ob("pol_bench")
    wheel = Q.Kit().lathe([(0, -0.038), (0.145, -0.038), (0.155, 0), (0.145, 0.038), (0, 0.038)], felt, axis="X", n=48).lathe([(0, -0.046), (0.05, -0.046), (0.05, 0.046), (0, 0.046)], hub, axis="X", n=24).ob("polish_wheel")
    S.move(wheel, lambda g: Matrix.Translation(wheel_pt) @ turn_m((g - f0) * 0.45, 0, 0))
    # Dimpled ball kissing the front of the wheel
    db = dimpled_ball(0.085, name="pol_ball", subdiv=7, depth=0.038)
    S.move(db, lambda g: Matrix.Translation(wheel_pt + Vector((0.0, -0.236, 0.0))) @ turn_m(0.15, (g - f0) * 0.02, 0.0))
    # Delicate translucent plume of white dust rising off contact point
    dust_m = glow_mat("pol_dust", (0.94, 0.96, 1.0), power=2.2, alpha=0.42)
    curves = [[Vector((math.sin(u * 9 + i) * 0.035, -0.155 - u * 0.14, bz + 0.17 + u * 0.24)) for u in np.linspace(0, 1, 20)] for i in range(4)]
    ribbon_sheet("pol_plume", curves, width=0.028, mat=dust_m, normal=(1, 0, 0))
    soft_light((-0.5, -0.9, 1.65), wheel_pt, 32.0, (1.0, 0.88, 0.72), 0.7, gloss=True)
    soft_light((0.8, 0.6, 1.5), wheel_pt, 20.0, (0.58, 0.80, 1.0), 0.9)
    _ = f_th


# ================================================================ C13range: open test range — robot club launches 2 split arcs!
def c13range(S):
    f_and, f_cmp, f_end = S.f("C13", "and"), S.f("C13", "completely"), S.f("C13", 1)
    hit_hi = f_and + 12
    hit_lo = f_and + 22
    # Maya watches beside robot arm turning head confused between high and low trajectories
    mm = moves.stand("curious", seed=3, at=(-2.1, -0.4, 0.0), yaw=168, size=MAYA_SZ, face="curious", look=(0.0, 16.0, 3.0))
    S.person("maya", look=MAYA_LAB, size=MAYA_SZ, seed=3, keys=[
        (f_cmp - 4, {"look": (0.0, 28.0, 12.0), **moves.mood("doubt", 0.9)}, 8),
        (f_cmp + 16, {"look": (0.0, 28.0, 2.0), **moves.mood("surprise", 0.8)}, 8),
    ], **mm)

    def arc_hi(g):
        if g < hit_hi:
            return Vector((0.0, 0.25, 0.08))
        u = min(1.0, (g - hit_hi) / max(1.0, f_end - hit_hi))
        return Vector((mixf(0.0, -1.8, u), mixf(0.25, 68.0, u), mixf(0.08, 16.0, u) + 14.0 * u * (1.0 - u)))

    def arc_lo(g):
        if g < hit_lo:
            return Vector((0.18, 0.25, 0.08))
        u = min(1.0, (g - hit_lo) / max(1.0, f_end - hit_lo))
        return Vector((mixf(0.18, 2.2, u), mixf(0.25, 58.0, u), mixf(0.08, 0.8, u) + 5.8 * u * (1.0 - u)))

    S.track("mid", lambda g: (arc_hi(g) + arc_lo(g)) * 0.5)
    S.track("robot", lambda g: Vector((0.0, 0.0, 1.0)))
    if S.ghost:
        return
    places.golf_course(S, time="evening", links=False, cart=False)
    # Articulated modern white robot test club arm on steel plinth!
    rob_w = Q.col("rob_white", (0.82, 0.84, 0.86), rough=0.22, coat=0.7)
    rob_d = Q.col("rob_dark", (0.14, 0.16, 0.18), rough=0.35, metal=0.8)
    base = Q.Kit().box((0.95, 0.95, 0.14), (0, -0.55, 0.07), rob_d, 0.02).lathe([(0, 0.14), (0.24, 0.14), (0.20, 0.95), (0.16, 1.15), (0, 1.15)], rob_w, (0, -0.55, 0), n=24).ob("robot_base")
    _ = base
    arm_pivot = Q.empty("robot_arm_piv")
    club = Q.club("driver", "rob_club")
    club.root.parent = arm_pivot
    club.root.location = (0.0, 0.12, -0.05)
    # Swings smoothly forward at hit_hi
    S.move(arm_pivot, lambda g: Matrix.Translation((0.0, -0.35, 1.12)) @ turn_m(0.0, -0.95 + 1.95 * ramp_ab(g, hit_hi - 14, hit_hi + 10), 1.57))
    # Two balls launching and peeling starkly apart!
    bh = dimpled_ball(0.045, name="range_hi", subdiv=5)
    bl = dimpled_ball(0.045, name="range_lo", subdiv=5)
    S.move(bh, lambda g: Matrix.Translation(arc_hi(g)))
    S.move(bl, lambda g: Matrix.Translation(arc_lo(g)))
    hi_m = glow_mat("arc_hi_m", (0.45, 0.96, 1.0), power=3.2, alpha=0.82)
    lo_m = glow_mat("arc_lo_m", (1.0, 0.52, 0.22), power=3.2, alpha=0.82)
    ribbon_sheet("arc_hi_rib", [[arc_hi(f) for f in range(int(hit_hi), int(f_end) + 1, 2)]], width=0.14, mat=hi_m, normal=(1, 0, 0))
    ribbon_sheet("arc_lo_rib", [[arc_lo(f) for f in range(int(hit_lo), int(f_end) + 1, 2)]], width=0.14, mat=lo_m, normal=(1, 0, 0))
    face_fill(S, "maya", power=34.0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C14: KEY PAYOFF — smooth top (wide wake, 2x drag) vs dimpled bottom (narrow wake, 0.5x drag)!
def c14(S):
    f0, f_sh, f_dr = S.f("C14", 0), S.f("C14", "shrinks"), S.f("C14", "drops")
    z_top, z_bot = 1.66, 0.94
    r = 0.20
    # Maya steps back, BOTH hands raised cleanly beside her head (yaw=-90: RIGHT is +Y, LEFT is -Y -> never cross!)
    def awe_hands(m):
        w = lambda g: ramp_ab(g, f_dr - 6, f_dr + 8)
        m = raise_hand_pose(m, "R", lambda g: Vector((2.06, -0.08, 1.54)), had=(0.0, -0.72, 0.68), hap=(-0.45, -0.45, 0.72), down=(0.2, -0.82, -0.48), curl=0.35, w=w)
        return raise_hand_pose(m, "L", lambda g: Vector((2.06, -0.48, 1.54)), had=(0.0, -0.72, 0.68), hap=(0.45, -0.45, 0.72), down=(-0.2, -0.82, -0.48), curl=0.35, w=w)

    _maya_at_glass(S, at=(2.26, -0.28, 0.0), yaw=-90.0, face="surprise",
                   hands_fn=awe_hands,
                   lean_back=lambda g: 0.75 * ramp_ab(g, f_dr - 8, f_dr + 10),
                   keys=[(f_dr - 2, {**moves.mood("surprise", 1.0), "look": (0.0, 0.2, 1.30)}, 6),
                         (f_dr + 18, {**moves.mood("joy", 0.95), "brow": 0.65}, 8)])
    S.track("both", lambda g: Vector((0.0, 0.28, 1.30)))
    S.track("tail", lambda g: Vector((0.0, 0.42, z_bot)))
    if S.ghost:
        return
    places.wind_tunnel(S, kind="model", wind=22.0)
    _hide_obj("sting")
    # Smooth ball on TOP (y pushed back slightly for higher drag)
    sb = smooth_ball(r, color=(0.90, 0.91, 0.92), name="c14_smooth", subdiv=6, rough=0.08, coat=1.0)
    S.move(sb, lambda g: Matrix.Translation((0.0, 0.06, z_top)))
    # Dimpled ball on BOTTOM (relaxes forward when drag drops to HALF!)
    db = dimpled_ball(r, name="c14_dimpled", subdiv=6, depth=0.040, rad=0.10)
    S.move(db, lambda g: Matrix.Translation((0.0, -0.04 * ramp_ab(g, f_dr - 10, f_dr + 8), z_bot)))
    _laser_sheet(S, z_center=1.30, h=1.55, length=2.8)
    # Matching horizontal support rods + color-coded tension spring scales!
    rod_m = Q.col("c14_rod", (0.48, 0.50, 0.52), rough=0.28, metal=0.92)
    Q.Kit().tube([(0, 0.88, 0.02), (0, 0.88, z_top + 0.06)], 0.014, rod_m, n=10).ob("c14_post")
    top_sc = spring_scale("top_spring", mat_coil=glow_mat("top_coil", (1.0, 0.34, 0.16), power=2.2))
    bot_sc = spring_scale("bot_spring", mat_coil=glow_mat("bot_coil", (0.20, 0.96, 0.56), power=2.2))
    S.move(top_sc["root"], lambda g: Matrix.Translation((0.0, 0.28, z_top)))
    S.move(bot_sc["root"], lambda g: Matrix.Translation((0.0, 0.20, z_bot)))
    # TOP spring stays stretched 1.85x; BOTTOM spring relaxes cleanly to HALF (0.92x)!
    S.value(top_sc["coil"], "scale", lambda g: 1.85, 1)
    S.value(bot_sc["coil"], "scale", lambda g: mixf(1.65, 0.90, ramp_ab(g, f_dr - 10, f_dr + 8)), 1)
    # Airflow ribbons: TOP smooth = wide early separation; BOTTOM dimpled = hugs & narrow tail!
    top_fm = flow_mat("c14_top_f", (1.0, 0.62, 0.44), power=3.6, stripes=3.4, alpha=0.82)
    bot_fm = flow_mat("c14_bot_f", (0.56, 1.0, 0.78), power=4.0, stripes=3.8, alpha=0.88)
    animate_flow(S, top_fm, speed=1.9)
    animate_flow(S, bot_fm, speed=2.1)
    w_top = Q.empty("c14_wtop")
    w_top.location = (0.0, 0.06, z_top)
    ribbon_sheet("c14_top_rib", [sphere_stream_curve(-0.72, 1.25, z0, r, n=52, separate=True, sep_y=-0.02, wake_spread=1.35, curl_amp=0.055, curl_freq=10.0)
                                 for z0 in (0.215, 0.26, -0.215, -0.26)], width=0.024, mat=top_fm, normal=(1, 0, 0), parent=w_top)
    wake_swirls("c14_top_wake", (0, 0, 0), r, length=1.02, wide=r * 1.15, mat=top_fm, count=7, seed=4, parent=w_top)

    w_bot = Q.empty("c14_wbot")
    w_bot.location = (0.0, 0.0, z_bot)
    ribbon_sheet("c14_bot_rib", [sphere_stream_curve(-0.72, 1.25, z0, r, n=52, separate=True, sep_y=0.14, wake_spread=0.38, curl_amp=0.024, curl_freq=20.0)
                                 for z0 in (0.215, 0.255, -0.215, -0.255)], width=0.022, mat=bot_fm, normal=(1, 0, 0), parent=w_bot)
    wake_swirls("c14_bot_wake", (0, 0, 0), r, length=0.62, wide=r * 0.42, mat=bot_fm, count=5, seed=9, parent=w_bot)
    _ = f0, f_sh
    _tunnel_lights(S, z_c=1.30)
    face_fill(S, "maya", dist=1.0, side=0.25, power=38.0)
