"""Moon 1971, lunar balls, Maya breath, airliner wing VG fins & ballpark: c15–c19."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from golf_kit import (
    ASTRO,
    ASTRO_SZ,
    CATCHER,
    FPS,
    G_MOON,
    KID,
    KID_SZ,
    MAYA,
    MAYA_PLANE,
    MAYA_SZ,
    PITCHER,
    PLAYER_SZ,
    airliner_wing,
    animate_flow,
    baseball,
    dimpled_ball,
    face_fill,
    flow_mat,
    glow_mat,
    hold_in_hand,
    mixf,
    raise_hand_pose,
    ramp,
    ramp_ab,
    ribbon_sheet,
    smooth_ball,
    soft_light,
    turn_m,
)
from mathutils import Matrix, Vector


# ================================================================ C15: Apollo 14 1971 — astronaut swings one-handed on Moon
def c15(S):
    f0, f_golf = S.f("C15", 0), S.f("C15", "golfed")
    hit = f_golf + 10
    # Full white Apollo suit with gold visor closed (no face visible — historical figure rule!)
    m = moves.golf(hit, tee=0.04, speed=26.0, launch=18.0, at=(0, 0, 0), yaw=90.0, size=ASTRO_SZ, face="calm")
    S.person("astro", look=ASTRO, size=ASTRO_SZ, seed=14, **m)
    p0 = Vector(m.p0)

    def moon_ball(g):
        if g < f0 + 18:
            return Vector((-0.34, 0.35, 0.92))
        if g < hit:
            # Slow lunar drop (g = 1.62 m/s^2!)
            t = (g - (f0 + 18)) / FPS
            return Vector((mixf(-0.34, p0.x, min(1.0, t / 0.95)), mixf(0.35, p0.y, min(1.0, t / 0.95)), max(p0.z, 0.92 - 0.5 * G_MOON * t * t)))
        t = (g - hit) / FPS
        return Vector((p0.x + 1.0 * t, p0.y + 18.0 * t, p0.z + 8.5 * t - 0.5 * G_MOON * t * t))

    S.track("ball", moon_ball)
    S.track("astro", lambda g: Vector((0.0, 0.0, 1.15)))
    if S.ghost:
        return
    places.moon(S, sun=(-58, 16), lander=True, earth=True, flag=True, prints=True)
    # Improvised long sampling shaft + club head attached cleanly to m.club(g)!
    cl = Q.club("iron", "moon_club")
    S.move(cl.root, lambda g: m.club(g))
    db = dimpled_ball(0.032, name="moon_ball", subdiv=6, depth=0.034)
    S.move(db, lambda g: Matrix.Translation(moon_ball(g)))
    # Ballistic fan of lunar dust grains (NO cloud — pure vacuum arcs!)
    dust_m = Q.col("moon_dust_grain", (0.28, 0.27, 0.26), rough=0.95)
    for i in range(18):
        ang = -0.55 + i * 0.065
        spd = 1.8 + 1.6 * abs(math.sin(i * 1.9))
        vz = 1.4 + 1.2 * abs(math.cos(i * 1.4))
        gr = R.ball((0, 0, 0), 0.016, dust_m, seg=6)
        gr.name = f"mdust_{i}"
        S.move(gr, lambda g, a=ang, s=spd, vz=vz: Matrix.Translation((
            p0.x + math.sin(a) * s * max(0.0, (g - hit) / FPS),
            p0.y + math.cos(a) * s * max(0.0, (g - hit) / FPS),
            p0.z + vz * max(0.0, (g - hit) / FPS) - 0.5 * G_MOON * max(0.0, (g - hit) / FPS) ** 2,
        )) @ Matrix.Scale(1.0 if hit <= g <= hit + 60 else 0.0001, 4), scale=True)


# ================================================================ C16moon: dimpled & smooth side-by-side in lunar vacuum
def c16moon(S):
    f0, f_dim, f_no = S.f("C16", 0), S.f("C16", "dimples"), S.f("C16", "nothing")
    land_f = f_no + 6

    def flight_y(g):
        u = min(1.0, (g - f0) / max(1.0, land_f - f0))
        return mixf(-4.0, 12.0, u)

    def flight_z(g):
        u = min(1.0, (g - f0) / max(1.0, land_f - f0))
        return max(0.05, 0.05 + 3.2 * (1.0 - (2.0 * u - 1.0) ** 2))

    # Both fly EXACTLY level, turn-for-turn, landing together!
    S.track("pair", lambda g: Vector((0.0, flight_y(g), flight_z(g))))
    S.track("dimp", lambda g: Vector((-0.18, flight_y(g), flight_z(g))))
    if S.ghost:
        return
    places.moon(S, sun=(-68, 12), lander=False, earth=True, flag=False, prints=False)
    r = 0.085
    db = dimpled_ball(r, name="m_dimpled", subdiv=7, depth=0.042, rad=0.102)
    sb = smooth_ball(r, name="m_smooth", subdiv=6)
    S.move(db, lambda g: Matrix.Translation((-0.18, flight_y(g), flight_z(g))) @ turn_m(-(g - f0) * 0.14, 0, 0))
    S.move(sb, lambda g: Matrix.Translation((0.18, flight_y(g), flight_z(g))) @ turn_m(-(g - f0) * 0.14, 0, 0))
    # Twin vacuum dust fans on landing
    dust_m = Q.col("moon_dust_twin", (0.30, 0.29, 0.28), rough=0.95)
    for side_x in (-0.18, 0.18):
        for i in range(10):
            ang = i * math.tau / 10
            spd = 0.8 + 0.6 * abs(math.sin(i * 2.3))
            gr = R.ball((0, 0, 0), 0.014, dust_m, seg=6)
            S.move(gr, lambda g, sx=side_x, a=ang, s=spd: Matrix.Translation((
                sx + math.cos(a) * s * max(0.0, (g - land_f) / FPS),
                12.0 + math.sin(a) * s * max(0.0, (g - land_f) / FPS),
                0.05 + 0.9 * max(0.0, (g - land_f) / FPS) - 0.5 * G_MOON * max(0.0, (g - land_f) / FPS) ** 2,
            )) @ Matrix.Scale(1.0 if land_f <= g <= land_f + 40 else 0.0001, 4), scale=True)
    _ = f_dim


# ================================================================ C16earth: back on Earth, Maya breathes mist on dimpled ball
def c16earth(S):
    f_no = S.f("C16", "nothing")
    base = moves.stand("relaxed", seed=3, at=(0, 0, 0), yaw=0, size=MAYA_SZ, face="joy", arms=False)
    m = raise_hand_pose(base, "R", lambda g: Vector((-0.08, -0.32, 1.44)), had=(0.15, -0.82, 0.55), hap=(0.65, -0.35, 0.65), curl=0.52)
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (f_no - 2, {"look": (-0.08, -0.32, 1.44), **moves.mood("joy", 0.95)}, 6),
    ], **m)
    S.track("ball", lambda g: S.bone("maya", "handR", g) @ (moves.J["haR"] + Vector((0.0, -0.025, 0.016))))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=False)
    db = dimpled_ball(0.028, name="earth_breath_ball", subdiv=6, depth=0.036)
    hold_in_hand(S, "maya", "R", db, offset=(0.0, -0.025, 0.016))
    # Visible soft breath curl wrapping around the dimpled ball!
    bm = glow_mat("breath_curl", (0.88, 0.94, 1.0), power=1.8, alpha=0.38)
    curves = [[Vector((-0.08 + 0.03 * math.sin(u * 6 + i), -0.18 - u * 0.22, 1.48 - u * 0.05 + 0.018 * math.cos(u * 8 + i)))
               for u in np.linspace(0, 1, 20)] for i in range(4)]
    rb = ribbon_sheet("breath_rib", curves, width=0.022, mat=bm, normal=(1, 0, 0))
    S.value(Q.glow(bm), "default_value", lambda g: 0.0 + 2.2 * ramp_ab(g, f_no - 2, f_no + 10))
    _ = rb
    face_fill(S, "maya", power=34.0)
    places.haze(S, 22, 420, 0.94)


# ================================================================ C17: airliner window seat — golf ball to wing VG fins!
def c17(S):
    _f0, f_tiny = S.f("C17", 0), S.f("C17", "tiny")
    # Maya seated on modern airliner seat near oval window on +x side, holding dimpled ball up toward window
    sit = {**moves.seat_pose(0.45), "look": (0.9, -0.15, 1.22), **moves.mood("curious")}
    m = moves.Move(sit, {}, lambda g: Matrix.Translation((0.0, 0.0, 0.0)) @ turn_m(0, 0, -math.radians(65)))
    m = raise_hand_pose(m, "R", lambda g: Vector((0.36, -0.14, 1.18)), had=(0.35, -0.78, 0.45), hap=(0.65, -0.3, 0.6), curl=0.52)
    S.person("maya", look=MAYA_PLANE, size=MAYA_SZ, seed=3, keys=[
        (f_tiny - 4, {**moves.mood("joy", 0.7), "look": (2.5, 0.6, 1.15)}, 7),
    ], **m)
    # Curious kid peeking from the aisle seat behind/beside Maya
    ksit = {**moves.seat_pose(0.38), "look": (0.9, 0.2, 1.10), **moves.mood("curious", 0.95)}
    S.person("kid", look=KID, size=KID_SZ, seed=33, base=ksit, at=(-0.62, 0.16, 0.0), yaw=-58)
    wing_root_pos = Vector((0.85, 0.85, 0.78))
    S.track("ball", lambda g: S.bone("maya", "handR", g) @ (moves.J["haR"] + Vector((0.0, -0.025, 0.015))))
    S.track("fins", lambda g: wing_root_pos + Vector((3.4, 0.05, 0.50)))
    if S.ghost:
        return
    # Golden late-afternoon sky outside!
    places.begin(S, far=2000.0, exposure=0.22)
    places.dome(S, sun=(-55, 11), nishita=0.11, air=(0.88, 0.68, 0.52), sunny=(2.5, 1.45, 0.82), clouds=0.45, lit=(1.6, 1.25, 0.95))
    # Modern sleek airliner cabin shell + curved oval window on +x wall (clear_glass!)
    cab_m = Q.col("cabin_wall", (0.76, 0.75, 0.72), rough=0.42)
    seat_m = Q.fabric("cabin_seat", (0.14, 0.22, 0.34), 300)
    trim_m = Q.col("cabin_trim", (0.48, 0.50, 0.54), rough=0.32, metal=0.5)
    k = Q.Kit()
    # Floor, ceiling, aisle wall, back bulkhead
    k.box((3.2, 4.4, 0.12), (-0.8, 0.0, -0.06), Q.col("cabin_carpet", (0.12, 0.14, 0.19), rough=0.85))
    k.box((3.2, 4.4, 0.14), (-0.8, 0.0, 2.25), cab_m)
    k.box((0.12, 4.4, 2.4), (-2.35, 0.0, 1.1), cab_m)
    k.box((3.2, 0.12, 2.4), (-0.8, 2.15, 1.1), cab_m)
    # Right cabin wall (+x = 0.68) with clean window cutout framed by a matching rounded bezel
    wx = 0.68
    k.box((0.12, 4.4, 0.82), (wx, 0.0, 0.41), cab_m)
    k.box((0.12, 4.4, 0.78), (wx, 0.0, 1.88), cab_m)
    k.box((0.12, 1.75, 0.70), (wx, -1.32, 1.16), cab_m)
    k.box((0.12, 1.75, 0.70), (wx, 1.32, 1.16), cab_m)
    # Matching window bezel covering all 4 rectangular cutout edges cleanly
    for by, bz, sx, sy, sz in (
        (0.0, 0.83, 0.16, 0.96, 0.07),
        (0.0, 1.49, 0.16, 0.96, 0.07),
        (-0.44, 1.16, 0.16, 0.08, 0.72),
        (0.44, 1.16, 0.16, 0.08, 0.72),
    ):
        k.box((sx, sy, sz), (wx - 0.02, by, bz), trim_m, 0.022)
    # Modern contoured seats for Maya & Kid
    for sx, sy in ((0.0, 0.0), (-0.62, 0.16)):
        k.box((0.48, 0.50, 0.12), (sx, sy, 0.39), seat_m, 0.04)
        k.box((0.48, 0.12, 0.72), (sx - 0.16, sy + 0.18, 0.78), seat_m, 0.05, (0.0, 0.0, -1.1))
    k.ob("cabin_shell")
    # Clear pane (low reflection!)
    gp = Q.Kit().add([(wx, -0.44, 0.82), (wx, 0.44, 0.82), (wx, 0.44, 1.49), (wx, -0.44, 1.49)], [(0, 1, 2, 3)], Q.clear_glass("win_pane", (0.97, 0.98, 0.99)), False).ob("win_pane")
    gp.visible_shadow = False
    # Held dimpled golf ball in Maya's right hand
    db = dimpled_ball(0.024, name="plane_ball", subdiv=6, depth=0.034)
    hold_in_hand(S, "maya", "R", db, offset=(0.0, -0.024, 0.015))
    # Swept airliner wing + finger-long metal vortex generator fins OUTSIDE window!
    wing, fins = airliner_wing("jet_wing")
    wing.location = wing_root_pos
    # Corkscrew cloud wisps spiraling right behind each tiny VG fin!
    v_mat = flow_mat("vg_wisp", (0.92, 0.96, 1.0), power=2.8, stripes=4.0, duty=0.58, alpha=0.80)
    animate_flow(S, v_mat, speed=3.2)
    curves = []
    for i, fp in enumerate(fins):
        sgn = 1.0 if i % 2 == 0 else -1.0
        pts = []
        for u in np.linspace(0.0, 1.0, 32):
            ang = sgn * u * 3.8 * math.tau
            rad = 0.035 + 0.028 * u
            pts.append(wing_root_pos + fp + Vector((rad * math.cos(ang), u * 1.45, rad * math.sin(ang) * 0.65 - 0.02 * u)))
        curves.append(pts)
    ribbon_sheet("vg_corkscrews", curves, width=0.020, mat=v_mat, normal=(1, 0, 0))
    soft_light((-0.5, -0.8, 1.8), (0.1, 0.0, 1.25), 22.0, (1.0, 0.86, 0.68), 1.0)
    face_fill(S, "maya", dist=0.95, power=16.0)


# ================================================================ C18: evening ballpark — spinning baseball seam trips air!
def _build_ballpark(S, bleachers=True):
    places.soccer_field(S, time="evening", people=False)
    # Add dirt infield diamond, pitcher's mound & home plate
    dirt = Q.grain("infield_dirt", (0.28, 0.17, 0.09), (0.42, 0.28, 0.16), scale=12, bump=0.45, rough=0.92)
    chalk = Q.col("plate_white", (0.86, 0.85, 0.82), rough=0.65)
    k = Q.Kit()
    k.lathe([(0, 0), (1.8, 0), (1.2, 0.12), (0, 0.18)], dirt, (0.0, -7.5, 0.0), n=28)
    k.box((14.0, 4.5, 0.015), (0.0, 0.0, 0.008), dirt)
    k.box((0.46, 0.46, 0.025), (0.0, 0.0, 0.018), chalk, 0.005)
    if bleachers:
        wood = Q.grain("bleach_wood", (0.24, 0.17, 0.11), (0.38, 0.28, 0.18), scale=5, rough=0.72)
        st = Q.col("bleach_steel", (0.14, 0.15, 0.17), rough=0.45, metal=0.8)
        for row in range(4):
            z = 0.42 + row * 0.44
            y = 4.2 + row * 0.72
            k.box((12.0, 0.42, 0.06), (0.0, y, z), wood, 0.01)
            k.box((12.0, 0.08, z), (0.0, y, z * 0.5), st)
    k.ob("ballpark_extra")


def c18(S):
    f0, _f_st = S.f("C18", 0), S.f("C18", "stitches")
    # Pitcher winds up at mound (0, -7.5); catcher crouches at (0, 0.6)
    pm = moves.shot_put(f0 + 14, at=(0.0, -7.5, 0.16), yaw=180.0, size=PLAYER_SZ, face="focus")
    S.person("pitcher", look=PITCHER, size=PLAYER_SZ, seed=41, **pm)
    cm = moves.stand("waiting", seed=43, at=(0.0, 0.85, 0.0), yaw=0.0, size=PLAYER_SZ, pose="CROUCH", face="focus", look=(0.0, -7.5, 1.4))
    S.person("catcher", look=CATCHER, size=PLAYER_SZ, seed=43, **cm)

    # Spinning hero baseball streaking cleanly from pitcher toward catcher
    def bb_pos(g):
        u = ramp_ab(g, f0 + 4, f0 + 68)
        return Vector((0.0, mixf(-6.2, 0.2, u), 1.32 - 0.16 * u + 0.14 * math.sin(u * math.pi)))

    S.track("bb", bb_pos)
    if S.ghost:
        return
    _build_ballpark(S, bleachers=True)
    # Scaled slightly larger (0.075m) in macro/tracking so red raised stitches read vividly on phone!
    bb = baseball(0.078, name="pitch_bb")
    S.move(bb, lambda g: Matrix.Translation(bb_pos(g)) @ turn_m(-(g - f0) * 0.34, 0.25, 0.12))
    # Luminous air ribbon tripping over the raised red double stitches!
    am = flow_mat("bb_trip", (0.78, 0.96, 1.0), power=4.0, stripes=4.0, duty=0.60, alpha=0.88)
    animate_flow(S, am, speed=2.6)
    wrap = Q.empty("bb_wrap")
    S.move(wrap, lambda g: Matrix.Translation(bb_pos(g)))
    curves = [[Vector((0.01 * k, y, 0.095 + 0.025 * k + 0.022 * math.sin(y * 28.0) * ramp((y + 0.02) / 0.12)))
               for y in np.linspace(-0.28, 0.38, 36)] for k in range(3)]
    ribbon_sheet("bb_air", curves, width=0.018, mat=am, normal=(1, 0, 0), parent=wrap)
    # Floodlight rim on stitches
    soft_light((-0.8, -4.0, 2.6), (0.0, -3.0, 1.3), 120.0, (1.0, 0.94, 0.84), 1.8)


# ================================================================ C19: Maya closes eyes, thumb feels raised red seam, passes to kid!
def c19(S):
    _f0, f_feel = S.f("C19", 0), S.f("C19", "feel")
    # Maya seated on front-row bleachers facing -y toward camera/field
    sit_m = {**moves.seat_pose(0.45), "look": (0.0, -0.32, 1.08), **moves.mood("calm")}
    mb = moves.Move(sit_m, {}, lambda g: Matrix.Translation((-0.22, 4.18, 0.0)))
    # Left hand cradles baseball; right thumb drags cleanly across raised red stitches (forward y <= -0.28!)
    mb = raise_hand_pose(mb, "L", lambda g: Vector((-0.14, 3.84, 1.05)), had=(-0.15, -0.82, 0.55), hap=(-0.65, -0.35, 0.65), curl=0.58)
    mb = raise_hand_pose(mb, "R", lambda g: Vector((-0.16 + 0.024 * math.sin((g - f_feel) * 0.22), 3.80, 1.09)),
                         had=(0.25, -0.78, -0.35), hap=(0.65, -0.25, -0.60), curl=0.45)
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, keys=[
        (f_feel - 4, {**moves.mood("relief", 0.95), "shut": 0.92, "smile": 0.72}, 8),
        (f_feel + 26, {**moves.mood("joy", 0.92), "shut": 0.0, "look": (0.42, 3.92, 1.02)}, 8),
    ], **mb)
    # Curious kid right beside her on the bleachers watching with huge eyes!
    ksit = {**moves.seat_pose(0.36), "look": (-0.14, 3.84, 1.06), **moves.mood("surprise", 0.78)}
    S.person("kid", look=KID, size=KID_SZ, seed=33, base=ksit, at=(0.44, 4.18, 0.06), yaw=-28)
    S.track("bb", lambda g: S.bone("maya", "handL", g) @ (moves.J["haL"] + Vector((0.0, -0.024, 0.022))))
    S.track("both", lambda g: Vector((0.08, 4.02, 1.18)))
    if S.ghost:
        return
    _build_ballpark(S, bleachers=True)
    bb = baseball(0.044, name="hand_bb")
    hold_in_hand(S, "maya", "L", bb, offset=(0.0, -0.024, 0.022), rot=(0.4, 0.2, 0.0))
    # Warm front-row evening light + soft ballpark floodlight bokeh behind (balanced exposure!)
    soft_light((-0.55, 2.85, 1.85), (-0.05, 4.0, 1.12), 32.0, (1.0, 0.86, 0.68), 1.3)
    soft_light((0.85, 5.2, 2.2), (0.0, 4.1, 1.2), 20.0, (0.68, 0.84, 1.0), 1.4)
    face_fill(S, "maya", power=14.0)
    face_fill(S, "kid", power=12.0)
