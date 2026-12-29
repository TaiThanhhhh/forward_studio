"""Modern morning golf course stages: c01, c01macro, c02, c05, c06, c06macro, c20."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from golf_kit import (
    MAYA,
    MAYA_SZ,
    WALT,
    WALT_SZ,
    animate_flow,
    dimpled_ball,
    face_fill,
    flow_mat,
    glow_mat,
    hold_in_hand,
    mixf,
    pond_duck,
    raise_hand_pose,
    ramp,
    ramp_ab,
    ribbon_sheet,
    smooth_ball,
    sphere_stream_curve,
    splash_crown,
    turn_m,
    water_rings,
)
from mathutils import Matrix, Vector


def _place_club(S, who, m, kind="driver", name="club"):
    cl = Q.club(kind, name)
    S.move(cl.root, lambda g: m.club(g))
    return cl


# ================================================================ C01: Maya holds dimpled + smooth balls
def c01(S):
    f0, f_d = S.f("C01", 0), S.f("C01", "dimples")
    base = moves.stand("curious", seed=3, at=(0, 0, 0), yaw=0, size=MAYA_SZ, face="curious", arms=False)

    # Keep BOTH hands cleanly in front of chest (y <= -0.36) framing her face inside 9:16!
    def right_pt(g):
        lift = 0.02 * math.sin((g - f0) / 14.0)
        return Vector((-0.17, -0.38, 1.24 + lift))

    def left_pt(g):
        lift = 0.02 * math.cos((g - f0) / 14.0)
        return Vector((0.17, -0.38, 1.24 + lift))

    m = raise_hand_pose(base, "R", right_pt, had=(0.05, -0.82, 0.56), hap=(0.0, -0.25, 0.96), down=(-0.28, -0.45, -0.85), curl=0.45, out=0.25)
    m = raise_hand_pose(m, "L", left_pt, had=(-0.05, -0.82, 0.56), hap=(0.0, -0.25, 0.96), down=(0.28, -0.45, -0.85), curl=0.45, out=0.25)
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (f0, {"look": (0.0, -2.5, 1.44), **moves.mood("curious")}, 6),
        (f_d - 4, {"look": (0.0, -2.5, 1.48), **moves.mood("curious", 1.0)}, 8),
    ], **m)
    # Walt stands cleanly behind right
    wm = moves.stand("relaxed", seed=8, at=(1.35, 1.45, 0), yaw=-28, size=WALT_SZ, face="calm", look=(-0.3, -1.5, 1.42))
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, **wm)
    S.track("pair", lambda g: Vector((0.0, -0.36, 1.40)))
    S.track("dball", lambda g: S.bone("maya", "handR", g) @ (moves.J["haR"] + Vector((0.0, -0.028, 0.018))))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    db = dimpled_ball(0.024, name="maya_dimpled", subdiv=6, depth=0.032)
    sb = smooth_ball(0.024, name="maya_smooth", subdiv=5)
    hold_in_hand(S, "maya", "R", db, offset=(0.0, -0.028, 0.018))
    hold_in_hand(S, "maya", "L", sb, offset=(0.0, -0.028, 0.018))
    # Walt leans next to a golf bag behind
    bag = Q.Kit()
    bag.lathe([(0, 0), (0.11, 0), (0.12, 0.80), (0.105, 0.82)], Q.fabric("walt_bag", (0.07, 0.16, 0.22), 300), n=18)
    for i in range(4):
        a = i * 1.4
        bag.tube([(0.04 * math.cos(a), 0.04 * math.sin(a), 0.72), (0.08 * math.cos(a), 0.08 * math.sin(a), 1.05 + 0.05 * i)], 0.006, Q.col("iron_shaft", (0.55, 0.56, 0.58), rough=0.25, metal=1.0), n=6)
    bag.ob("walt_bag", None, (1.68, 1.38, 0.0))
    face_fill(S, "maya", power=11.0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C01macro: crater fly-over on dimples
def c01macro(S):
    f0 = S.f("C01", "dimples")
    S.track("ball", lambda g: Vector((0.0, 0.0, 1.40)))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=False)
    b = dimpled_ball(0.26, name="macro_dimpled", subdiv=7, dimples=360, depth=0.036, rad=0.098)
    S.move(b, lambda g: Matrix.Translation((0.0, 0.0, 1.40)) @ turn_m(0.18, (g - f0) * 0.008, 0.35))
    # Warm raking sun highlight on crater rims
    li = R.area((-1.8, -0.7, 1.68), (0.0, 0.0, 1.42), 30.0, (1.0, 0.78, 0.48), 0.55)
    li.visible_camera = False
    rim = R.area((1.4, 0.8, 1.28), (0.0, 0.0, 1.42), 18.0, (0.62, 0.80, 1.0), 0.7)
    rim.visible_camera = False
    places.haze(S, 22, 420, 0.94)


# ================================================================ C02: smooth ball swings & drops halfway into pond
def c02(S):
    f0, _f_fly, f_half = S.f("C02", 0), S.f("C02", "fly"), S.f("C02", "half")
    hit = f0 + 18
    # Note: golf() shoots along +x; rotate yaw=-90 so +x points along +y toward the pond & green!
    # Wait: Matrix.Rotation(yaw, "Z") @ (1, 0, 0) = (cos yaw, sin yaw, 0) -> yaw=+90 sends +x to +y!
    # Wait: check facing! Default facing is -y; rotating +90 sends -y -> +x (right). That's facing right toward the pond?
    # Better: yaw=90 faces +x (camera on -x/+x or behind); ball flies toward +y straight over the pond!
    m = moves.golf(hit, tee=0.050, speed=36.0, launch=16.0, at=(0, 0, 0), yaw=90.0, size=MAYA_SZ, face="joy")
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (hit + 12, moves.mood("curious"), 6),
        (f_half - 2, {**moves.mood("surprise", 0.9), "look": (0, 20, 2.0)}, 6),
    ], **m)
    wm = moves.stand("relaxed", seed=8, at=(2.35, 1.45, 0), yaw=135, size=WALT_SZ, face="joy", look=(0.0, 0.0, 1.3))
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, **wm)
    splash_f = f_half + 4
    p0 = m.p0
    land_pt = Vector((6.0, 52.0, -0.52))

    def sball(g):
        if g < hit:
            return Vector(p0)
        u = min(1.0, (g - hit) / max(1.0, splash_f - hit))
        # High brisk launch that dies early and plops halfway into pond
        x = mixf(p0.x, land_pt.x, u)
        y = mixf(p0.y, land_pt.y, u ** 0.86)
        z = mixf(p0.z, land_pt.z, u) + 12.5 * u * (1.0 - u) * (1.0 - 0.35 * u)
        return Vector((x, y, z))

    S.track("ball", sball)
    S.track("splash", lambda g: land_pt + Vector((0, 0, 0.3)))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    _place_club(S, "maya", m, "driver", "maya_driver")
    t = Q.tee("maya_tee")
    S.move(t.root, lambda g: Vector((p0.x, p0.y, 0.0)))
    sb = smooth_ball(0.032, name="fly_smooth", subdiv=5)
    S.move(sb, lambda g: Matrix.Translation(sball(g)) @ turn_m(-(g - hit) * 0.25, 0.0, 0.0))
    # Splash rings & crown on pond
    water_rings(S, "pond_ring", (land_pt.x, land_pt.y, -0.52), splash_f, max_r=5.2)
    splash_crown(S, "pond_splash", (land_pt.x, land_pt.y, -0.52), splash_f, count=12)
    # Offended duck paddling away from splash
    dk = pond_duck("duck")
    S.move(dk, lambda g: Matrix.Translation((
        land_pt.x + 2.2 + 1.8 * ramp((g - splash_f) / 38.0),
        land_pt.y - 1.6 + 0.6 * ramp((g - splash_f) / 38.0),
        -0.55 + 0.02 * math.sin(g / 6.0),
    )) @ turn_m(0, 0, -2.0 + 0.25 * math.sin(g / 5.0)))
    face_fill(S, "maya", power=28.0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C05: Walt hits dimpled ball + backspin lift ribbons
def c05(S):
    f0, f_bs, f_from = S.f("C05", 0), S.f("C05", "backspin"), S.f("C05", "from")
    hit = f0 + 16
    m = moves.golf(hit, tee=0.050, speed=52.0, launch=15.0, at=(0, 0, 0), yaw=90.0, size=WALT_SZ, face="focus")
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, **m)
    mm = moves.stand("curious", seed=3, at=(1.95, -0.55, 0), yaw=155, size=MAYA_SZ, face="curious", look=(0.0, 20.0, 2.2))
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, **mm)
    # Slow-mo hero flight ball hovering high over the pond with backspin air ribbons!
    p0 = Vector((1.5, 42.0, 9.5))

    def hero_pos(g):
        u = ramp_ab(g, f_bs - 10, f0 + 135)
        return p0 + Vector((0.0, u * 4.5, 2.2 * u + 0.25 * math.sin(u * math.pi)))

    S.track("lift_ball", hero_pos)
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    _place_club(S, "walt", m, "driver", "walt_driver")
    t = Q.tee("walt_tee")
    S.move(t.root, lambda g: Vector((m.p0.x, m.p0.y, 0.0)))
    # Scaled hero dimpled ball high over pond so backspin & air cushion are unmistakable on phone
    r = 0.26
    db = dimpled_ball(r, name="lift_dimpled", subdiv=7, depth=0.034)
    # Backspin: top moves back toward golfer (-y), so rotation about +X is negative? Wait:
    # Right-hand rule around +X: +Z goes to -Y for NEGATIVE angle around +X!
    S.move(db, lambda g: Matrix.Translation(hero_pos(g)) @ turn_m(-(g - f0) * 0.22, 0.0, 0.0))
    # Flowing morning mist ribbons: fast curved downwash behind (+y), slower packed golden cushion below!
    top_m = flow_mat("lift_top", (0.78, 0.94, 1.0), power=3.6, stripes=3.2, duty=0.58, alpha=0.82)
    bot_m = flow_mat("lift_bot", (1.0, 0.78, 0.34), power=3.8, stripes=2.6, duty=0.64, alpha=0.80)
    animate_flow(S, top_m, speed=1.9)
    animate_flow(S, bot_m, speed=0.85)
    top_curves, bot_curves = [], []
    for z0 in (0.12, 0.22, 0.33, 0.45):
        pts = sphere_stream_curve(-1.15, 1.35, z0, r, n=48, curl_amp=0.015, curl_freq=9.0)
        # Bend downward behind (+y) to show Magnus lift reaction!
        pts = [Vector((p.x, p.y, p.z - 0.32 * ramp((p.y - 0.08) / 0.95) ** 1.2)) for p in pts]
        top_curves.append(pts)
    for z0 in (-0.12, -0.22, -0.33, -0.44):
        pts = sphere_stream_curve(-1.15, 1.35, z0, r, n=48)
        pts = [Vector((p.x, p.y, p.z - 0.24 * ramp((p.y - 0.02) / 0.95) ** 1.2)) for p in pts]
        bot_curves.append(pts)
    wrap_r = Q.empty("lift_ribbons")
    S.move(wrap_r, lambda g: Matrix.Translation(hero_pos(g)))
    ribbon_sheet("lift_top_rib", top_curves, width=0.042, mat=top_m, normal=(1, 0, 0), parent=wrap_r)
    ribbon_sheet("lift_bot_rib", bot_curves, width=0.048, mat=bot_m, normal=(1, 0, 0), parent=wrap_r)
    # Soft upward pressure glow disc below ball during "from below"
    cushion_m = glow_mat("lift_cushion", (1.0, 0.72, 0.25), power=2.6, alpha=0.35)
    cush = R.ball((0, 0, -r * 1.48), r * 0.85, cushion_m, seg=24)
    cush.scale = (1.1, 1.35, 0.26)
    cush.parent = wrap_r
    cush.visible_shadow = False
    S.value(cush, "scale", lambda g: 0.7 + 0.5 * ramp_ab(g, f_from - 12, f_from + 6), 0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C06: smooth vs dimpled lift comparison + tee reaction
def c06(S):
    f0, f_give = S.f("C06", 0), S.f("C06", "give")
    # Pointing reaction shot on tee
    base = moves.stand("curious", seed=3, at=(0, 0, 0), yaw=180, size=MAYA_SZ, face="joy", arms=False)
    # Maya faces +y toward green (yaw=180), raising right arm forward to point up at the soaring ball!
    m = raise_hand_pose(base, "R", lambda g: Vector((0.18, 0.42, 1.56)), had=(0.0, -0.78, 0.62), down=(0.15, -0.82, -0.52), curl=0.25)
    m = raise_hand_pose(m, "L", lambda g: Vector((-0.20, 0.30, 1.46)), had=(-0.3, -0.75, 0.45), down=(-0.15, -0.82, -0.52), curl=0.4)
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (f_give - 4, {"look": (0.2, 20.0, 5.5), **moves.mood("joy", 0.9)}, 6),
    ], **m)
    wm = moves.stand("relaxed", seed=8, at=(-1.15, -0.35, 0), yaw=172, size=WALT_SZ, face="joy", look=(0.0, 20.0, 5.5))
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, keys=[
        (f_give + 4, {"headr": (8, 0, 0)}, 6), (f_give + 14, {"headr": (-2, 0, 0)}, 7),
    ], **wm)

    # Dual balls high in morning sky
    base_pt = Vector((0.0, 24.0, 6.2))
    r = 0.24

    def dim_pos(g):
        u = ramp_ab(g, f0, f_give)
        return base_pt + Vector((0.38, u * 4.0, 0.95 * u))

    def sm_pos(g):
        u = ramp_ab(g, f0, f_give)
        return base_pt + Vector((-0.38, u * 3.8, -0.72 * u))

    S.track("pair", lambda g: (dim_pos(g) + sm_pos(g)) * 0.5)
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    db = dimpled_ball(r, name="cmp_dimpled", subdiv=6, depth=0.034)
    sb = smooth_ball(r, name="cmp_smooth", subdiv=5)
    S.move(db, lambda g: Matrix.Translation(dim_pos(g)) @ turn_m(-(g - f0) * 0.22, 0, 0))
    S.move(sb, lambda g: Matrix.Translation(sm_pos(g)) @ turn_m(-(g - f0) * 0.22, 0, 0))
    # Subtle wake difference ribbons
    dm_mat = flow_mat("cmp_dm_flow", (0.75, 0.95, 1.0), power=3.2, stripes=3.0, alpha=0.72)
    animate_flow(S, dm_mat, speed=1.7)
    dwrap = Q.empty("cmp_dwrap")
    S.move(dwrap, lambda g: Matrix.Translation(dim_pos(g)))
    ribbon_sheet("cmp_drib", [
        [Vector((0, y, 0.28 - 0.36 * ramp((y + 0.05) / 0.85))) for y in np.linspace(-0.7, 0.95, 28)],
        [Vector((0, y, -0.26 - 0.20 * ramp((y + 0.05) / 0.85))) for y in np.linspace(-0.7, 0.95, 28)],
    ], width=0.036, mat=dm_mat, normal=(1, 0, 0), parent=dwrap)
    face_fill(S, "maya", dist=1.2, side=-0.35, power=32.0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C06macro: air dipping into a spinning dimple
def c06macro(S):
    f0 = S.f("C06", "dimples")
    r = 0.42
    S.track("rim", lambda g: Vector((0.0, 0.0, 8.0 + r)))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=False)
    db = dimpled_ball(r, name="c06_big_ball", subdiv=7, dimples=360, depth=0.042, rad=0.102)
    S.move(db, lambda g: Matrix.Translation((0.0, 0.0, 8.0)) @ turn_m(-(g - f0) * 0.015, 0.0, 0.0))
    am = flow_mat("c06_curl", (0.80, 0.96, 1.0), power=4.0, stripes=2.8, duty=0.62, alpha=0.88)
    animate_flow(S, am, speed=1.8)
    curves = []
    for k, dz in enumerate((0.035, 0.075, 0.125)):
        pts = []
        for y in np.linspace(-0.75, 0.75, 48):
            ang = y / r
            dip = -0.024 * math.exp(-((y - 0.0) / 0.08) ** 2) if k == 0 else 0.0
            curl = 0.020 * math.sin(y * 18.0) * ramp((y + 0.08) / 0.25)
            z = 8.0 + r * math.cos(min(1.0, abs(ang)) * 0.88) + dz + dip + curl - 0.08 * ramp((y - 0.12) / 0.45)
            pts.append(Vector(((k - 1) * 0.03, y, z)))
        curves.append(pts)
    ribbon_sheet("c06_mist", curves, width=0.028, mat=am, normal=(1, 0, 0))
    places.haze(S, 22, 420, 0.94)


# ================================================================ C20: loop finale — dimpled ball clears pond onto green!
def c20(S):
    f0, f_d, f_tw, f_as = S.f("C20", 0), S.f("C20", "those"), S.f("C20", "twice"), S.f("C20", "as")
    hit = f_d + 22
    m = moves.golf(hit, tee=0.050, speed=58.0, launch=14.0, at=(0, 0, 0), yaw=90.0, size=MAYA_SZ, face="joy")
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (f0, {"look": (0.2, -0.3, 1.35), **moves.mood("focus")}, 5),
        (hit + 12, {**moves.mood("joy", 1.0), "look": (0, 20, 3.0)}, 8),
    ], **m)
    # Walt stands cleanly on the far unobstructed side and tips his cap when it lands on green!
    wm = moves.stand("relaxed", seed=8, at=(1.85, -0.85, 0), yaw=165, size=WALT_SZ, face="joy", arms=False)
    wm = raise_hand_pose(wm, "R", lambda g: Vector((1.75, -1.08, 1.66)), had=(0.15, -0.75, 0.6), down=(0.18, -0.82, -0.48), curl=0.45,
                         w=lambda g: ramp_ab(g, f_tw - 4, f_tw + 8))
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, **wm)
    p0 = m.p0
    green_pt = Vector((6.0, 148.0, 1.75))

    def dball(g):
        if g < hit:
            return Vector(p0)
        u = min(1.0, (g - hit) / max(1.0, f_as - hit))
        x = mixf(p0.x, green_pt.x, u)
        y = mixf(p0.y, green_pt.y, u)
        z = mixf(p0.z, green_pt.z, u) + 22.0 * u * (1.0 - u)
        return Vector((x, y, z))

    S.track("ball", dball)
    S.track("maya_head", lambda g: Vector((0.0, 0.0, 1.48)))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    _place_club(S, "maya", m, "driver", "c20_driver")
    t = Q.tee("c20_tee")
    S.move(t.root, lambda g: Vector((p0.x, p0.y, 0.0)))
    db = dimpled_ball(0.032, name="c20_dimpled", subdiv=6, depth=0.034)
    S.move(db, lambda g: Matrix.Translation(dball(g)) @ turn_m(-(g - hit) * 0.30, 0, 0))
    # Subtle glowing flight trail across the pond past the old splash ring
    tr_m = glow_mat("c20_trail", (1.0, 0.92, 0.72), power=2.4, alpha=0.65)
    pts_tr = [dball(f) for f in range(int(hit), int(f_as) + 1, 2)]
    ribbon_sheet("c20_ribbon", [pts_tr], width=0.065, mat=tr_m, normal=(1, 0, 0))
    # Subtle pale ring where the smooth ball fell earlier
    water_rings(S, "old_ring", (6.0, 52.0, -0.52), f0 - 30, color=(0.70, 0.78, 0.84), max_r=3.6)
    face_fill(S, "maya", power=34.0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C20loop: exact loop closer matching C01!
def c20loop(S):
    f0 = S.f("C20", "as")
    base = moves.stand("curious", seed=3, at=(0, 0, 0), yaw=0, size=MAYA_SZ, face="joy", arms=False)
    m = raise_hand_pose(base, "R", lambda g: Vector((-0.17, -0.38, 1.24 + 0.02 * math.sin((g - f0) / 14.0))),
                        had=(0.05, -0.82, 0.56), hap=(0.0, -0.25, 0.96), down=(-0.28, -0.45, -0.85), curl=0.45, out=0.25)
    m = raise_hand_pose(m, "L", lambda g: Vector((0.17, -0.38, 1.24)),
                        had=(-0.05, -0.82, 0.56), hap=(0.0, -0.25, 0.96), down=(0.28, -0.45, -0.85), curl=0.45, out=0.25)
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (f0, {"look": (0.0, -2.5, 1.44), **moves.mood("joy", 0.9)}, 6),
        (f0 + 18, {"look": (0.0, -2.5, 1.48), **moves.mood("curious", 1.0)}, 8),
    ], **m)
    wm = moves.stand("relaxed", seed=8, at=(1.35, 1.45, 0), yaw=-28, size=WALT_SZ, face="joy", arms=False)
    wm = raise_hand_pose(wm, "R", lambda g: Vector((1.25, 1.18, 1.66 + 0.04 * ramp_ab(g, f0, f0 + 10))),
                         had=(0.15, -0.75, 0.6), down=(-0.22, -0.55, -0.80), curl=0.45)
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, **wm)
    S.track("pair", lambda g: Vector((0.0, -0.36, 1.40)))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    db = dimpled_ball(0.024, name="loop_dimpled", subdiv=6, depth=0.032)
    sb = smooth_ball(0.024, name="loop_smooth", subdiv=5)
    hold_in_hand(S, "maya", "R", db, offset=(0.0, -0.028, 0.018))
    hold_in_hand(S, "maya", "L", sb, offset=(0.0, -0.028, 0.018))
    face_fill(S, "maya", power=11.0)
    places.haze(S, 22, 420, 0.94)
