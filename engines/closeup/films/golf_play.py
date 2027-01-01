"""Modern morning golf course stages: c01, c01macro, c02, c05, c06, c06macro, c20."""
import math

import moves
import places
import props as Q
import rig as R
from golf_kit import (
    MAYA,
    MAYA_SZ,
    WALT,
    WALT_SZ,
    dimpled_ball,
    face_fill,
    hold_in_hand,
    mixf,
    pond_duck,
    raise_hand_pose,
    ramp,
    ramp_ab,
    smooth_ball,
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
    wm = moves.stand("relaxed", seed=8, at=(2.35, 1.45, 0), yaw=135, size=WALT_SZ, face="joy")
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, keys=[(f0, {"look": wm.own((0.0, 14.0, 3.0))}, 1)], **wm)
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
    splash_crown(S, "pond_splash", (land_pt.x, land_pt.y, -0.52), splash_f)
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
    f0 = S.f("C05", 0)
    hit = f0 + 16
    m = moves.golf(hit, tee=0.050, speed=52.0, launch=15.0, at=(0, 0, 0), yaw=90.0, size=WALT_SZ, face="focus")
    S.person("walt", look=WALT, size=WALT_SZ, seed=8, **m)
    mm = moves.stand("curious", seed=3, at=(1.95, -0.55, 0), yaw=155, size=MAYA_SZ, face="curious", look=(0.0, 20.0, 2.2))
    S.person("maya", look=MAYA, size=MAYA_SZ, seed=3, **mm)
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    _place_club(S, "walt", m, "driver", "walt_driver")
    t = Q.tee("walt_tee")
    S.move(t.root, lambda g: Vector((m.p0.x, m.p0.y, 0.0)))
    p0 = m.p0
    b = dimpled_ball(0.0214, name="walt_ball", subdiv=5)
    S.move(b, lambda g: Matrix.Translation(Vector(p0) if g < hit else Vector(p0) + Vector((0.02 * (g - hit), 1.7 * (g - hit), 0.46 * (g - hit)))))
    face_fill(S, "walt", power=16.0)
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
    S.track("shot", lambda g: Vector(p0) + Vector((0.0, 7.0, 0.5)) * moves.st5((g - hit) / 20.0))    # máy lia theo hướng bóng bay, không giật theo quả bóng
    S.track("maya_head", lambda g: Vector((0.0, 0.0, 1.48)))
    if S.ghost:
        return
    places.golf_course(S, time="morning", links=False, cart=True)
    _place_club(S, "maya", m, "driver", "c20_driver")
    t = Q.tee("c20_tee")
    S.move(t.root, lambda g: Vector((p0.x, p0.y, 0.0)))
    db = dimpled_ball(0.032, name="c20_dimpled", subdiv=6, depth=0.034)
    S.move(db, lambda g: Matrix.Translation(dball(g)) @ turn_m(-(g - hit) * 0.30, 0, 0))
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
