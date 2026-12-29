"""NASA Zero-G Drop Tower stages: C06, C07, C08, C09."""
import math

import bpy
import elevator_kit as K
import moves
import places
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, grain


# ================================================================ C06
def nasa_drop(S):
    f0 = S.f("C06", 0)
    f_drop = S.f("C06", "dropping")

    pl = places.drop_tower(S, depth=132.0, people=True)

    # Dan with borrowed yellow hard hat watching from railing
    m_dan = moves.stand("curious", seed=6, at=(-1.85, -1.85, 0.0), yaw=-135.0)
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("surprise", 0.75), "look": (0.0, 0.0, 1.55)}, 8),
        (f_drop, {**moves.mood("curious", 0.85), "look": (0.0, 0.0, -2.5)}, 8),
    ], look=K.DAN_NASA, seed=6)

    def car_z(g):
        return 0.0 - K.fall_y(g, f_drop, accel=9.81, vmax=50.5)

    S.track("car", lambda g: Vector((0.0, 0.0, car_z(g))))
    S.track("water", lambda g: Vector((0.0, 0.0, car_z(g))) + pl.box)

    if S.ghost:
        return

    S.move(pl.car, lambda g: Vector((0.0, 0.0, car_z(g))))
    K.water_blob(S, lambda g: Vector((0.0, 0.0, car_z(g))) + pl.box, r=0.052, name="water_c06")
    # Overhead release clamp jaws that open cleanly on "dropping"
    clamp_m = col("clamp_steel", (0.36, 0.38, 0.40), rough=0.32, metal=1.0)
    for sx in (-1, 1):
        jaw = Kit().box((0.08, 0.16, 0.38), (sx * 0.10, 0.0, 2.75), clamp_m, 0.01).ob(f"clamp_{sx}")
        S.move(jaw, lambda g, sx=sx: Vector((sx * 0.12 * K.sm((g - f_drop + 2) / 10.0), 0.0, 0.0)))


# ================================================================ C07
def nasa_fall(S):
    f0 = S.f("C07", 0)
    pl = places.drop_tower(S, depth=132.0, people=False)

    def car_z(g):
        u = K.clamp((g - f0) / 110.0)
        return -18.0 - 102.5 * (u ** 1.15)

    S.track("car", lambda g: Vector((0.0, 0.0, car_z(g))))

    if S.ghost:
        return

    S.move(pl.car, lambda g: Vector((0.0, 0.0, car_z(g))))
    K.water_blob(S, lambda g: Vector((0.0, 0.0, car_z(g))) + pl.box, r=0.056, name="water_c07")
    # Chase light inside shaft illuminating sleek silver vehicle & window
    li = R.area((1.4, -1.8, 2.0), (0.0, 0.0, 1.4), 130.0, (0.94, 0.97, 1.0), 1.6)
    li.parent = pl.car
    li.visible_camera = li.visible_glossy = False
    # Subtle speed ribbons rushing past vehicle
    st = K.air_streaks(S, center=(0, 0, 1.2), spread=(3.2, 3.0, 7.0), count=32, speed=36.0, color=(0.86, 0.94, 1.0), alpha=0.22, name="nasa_air_c07")
    st.parent = pl.car


# ================================================================ C08
def nasa_beads(S):
    f0 = S.f("C08", 0)
    f_foam = S.f("C08", "foam")
    pl = places.drop_tower(S, depth=132.0, people=True)
    bz = pl.bin

    # Dan standing by bin rim holding & showing a white foam bead clearly
    m_dan = moves.stand("relaxed", seed=8, at=(-0.65, -2.55, bz - 0.15), yaw=-10.0)
    m_dan = moves.carry(m_dan, "phone", "R")
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("surprise", 0.7), "look": (0.0, 0.0, bz + 0.8)}, 7),
        (f_foam, {**moves.mood("curious", 0.85), "look": (-0.60, -3.15, bz + 1.38)}, 7),
    ], look=K.DAN_NASA, seed=8)

    if S.ghost:
        return

    # Silver drop vehicle decelerates smoothly deep into the foam bead bin (slow-mo)
    def car_z(g):
        u = K.sm((g - f0) / 56.0)
        return (bz + 1.85) - 2.35 * u

    S.move(pl.car, lambda g: Vector((0.0, 0.0, car_z(g))))

    # Rich fountain of white polystyrene bead clusters splashing outward around the nose
    bead_m = col("eps_bead", (0.94, 0.95, 0.96), rough=0.55)
    rnd = R.rng(88)
    for i in range(110):
        ang = rnd.uniform(0, math.tau)
        spd = rnd.uniform(0.45, 1.85)
        h_v = rnd.uniform(1.4, 3.6)
        rad = rnd.uniform(0.036, 0.078)
        ob = Kit().ball((0, 0, 0), rad, bead_m, 9).ob(f"bead_splash_{i}")

        def bfn(g, ang=ang, spd=spd, h_v=h_v):
            t = max(0.0, (g - f0 - 6) / K.FPS)
            if t <= 0:
                return Vector((0.4 * math.cos(ang), 0.4 * math.sin(ang), bz - 0.5))
            r_xy = 0.42 + spd * t
            z = bz - 0.25 + h_v * t - 3.6 * t * t
            return Vector((r_xy * math.cos(ang), r_xy * math.sin(ang), max(bz - 0.35, z)))

        S.move(ob, bfn)

    # Hero foam bead held between Dan's right thumb & finger
    hero_bead = Kit().ball((0, 0, 0), 0.026, bead_m, 20).ob("hero_foam_bead")

    def hbfn(g):
        hand = S.joint("hero", "handR", g)
        sq = 1.0 - 0.28 * math.sin(K.clamp((g - f_foam) / 28.0) * math.pi)
        return Matrix.Translation(hand + Vector((0.0, -0.04, 0.03))) @ Matrix.Diagonal((1.0 / sq, 1.0, sq, 1.0))

    S.move(hero_bead, hbfn, scale=True)
    # Warm key angled slightly upward under hard-hat brim so Dan's eyes read cleanly
    R.area((-0.25, -3.5, bz + 1.45), (-0.65, -2.55, bz + 1.42), 55.0, (1.0, 0.92, 0.80), 1.4).visible_camera = False


# ================================================================ C09
def nasa_eggs(S):
    f0 = S.f("C09", 0)
    f_stop = S.f("C09", "stop")

    places.drop_tower(S, depth=30.0, people=False)
    # Hide floating vehicle
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith("drop_car") or ob.name.startswith("drop_vehicle"):
            ob.hide_render = True
            ob.hide_viewport = True

    # Dan standing behind workbench dropping two eggs side by side
    m_dan = moves.stand("curious", seed=9, at=(0.0, 0.62, 0.0), yaw=0.0)
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("curious", 0.75), "look": (0.0, -0.25, 1.36)}, 7),
        (f_stop - 8, {**moves.mood("pain", 0.80), "look": (0.12, -0.65, 1.42)}, 5),
        (f_stop + 14, {**moves.mood("relief", 0.75), "look": (-0.12, -0.65, 1.46)}, 10),
    ], look=K.DAN_NASA, seed=9)

    if S.ghost:
        return

    # Solid lab deck floor slab closing the shaft mouth under Dan & workbench
    Kit().box((6.5, 6.5, 0.08), (0.0, 0.0, -0.04), grain("lab_deck", (0.14, 0.145, 0.155), (0.24, 0.245, 0.255), scale=12, bump=0.18, dist=0.004, rough=0.55)).ob("nasa_lab_floor")

    # Modern stainless steel workbench + deep foam-bead tray (left) + bare steel target (right)
    st = grain("bench_steel", (0.42, 0.43, 0.45), (0.60, 0.62, 0.64), scale=35, bump=0.08, dist=0.001, rough=0.30, metal=1.0)
    dark = col("bench_leg", (0.08, 0.085, 0.09), rough=0.45, metal=0.8)
    tray_m = col("tray_rim", (0.16, 0.34, 0.56), rough=0.42)
    foam_m = grain("tray_foam", (0.86, 0.87, 0.88), (0.95, 0.96, 0.96), scale=140, bump=0.65, dist=0.008, rough=0.65)
    k = Kit()
    k.box((1.30, 0.62, 0.045), (0, 0.0, 0.88), st, 0.008)
    for sx in (-0.58, 0.58):
        for sy in (-0.24, 0.24):
            k.box((0.05, 0.05, 0.86), (sx, sy, 0.43), dark, 0.005)
    # Left tray filled with soft foam beads
    k.box((0.40, 0.36, 0.14), (-0.24, -0.04, 0.97), tray_m, 0.01)
    k.box((0.36, 0.32, 0.11), (-0.24, -0.04, 0.985), foam_m, 0.01)
    k.ob("egg_workbench")

    shell_m = col("egg_shell", (0.88, 0.78, 0.66), rough=0.38, coat=0.3)
    yolk_m = col("egg_yolk", (0.96, 0.58, 0.04), rough=0.14, coat=0.9)
    egg_l = Kit().ball((0, 0, 0), 0.032, shell_m, 20, (0.82, 0.82, 1.12)).ob("egg_left")
    egg_r = Kit().ball((0, 0, 0), 0.032, shell_m, 20, (0.82, 0.82, 1.12)).ob("egg_right")
    yolk = Kit().ball((0, 0, 0), 0.035, yolk_m, 18, (1.4, 1.4, 0.18)).ob("egg_yolk")

    f_hit = f_stop - 10

    def egg_z(g):
        if g < f0 + 8:
            return 1.38
        t = (g - (f0 + 8)) / K.FPS
        return max(0.935, 1.38 - 4.9 * t * t)

    S.move(egg_l, lambda g: Vector((-0.24, -0.04, max(1.015, egg_z(g) - 0.03 * K.sm((g - f_hit) / 10.0)))))
    S.move(egg_r, lambda g: Matrix.Translation((0.22, -0.04, egg_z(g))) @ Matrix.Diagonal((1.0 + 0.4 * K.sm((g - f_hit) / 3.0), 1.0 + 0.4 * K.sm((g - f_hit) / 3.0), 1.0 - 0.65 * K.sm((g - f_hit) / 3.0), 1.0)), scale=True)
    S.move(yolk, lambda g: Matrix.Translation((0.22, -0.04, 0.908)) @ Matrix.Diagonal((s, s, s, 1.0)) if (s := max(0.001, K.sm((g - f_hit) / 5.0) * 1.4)) > 0 else Matrix.Identity(4), scale=True)

    # Warm key angled slightly under hard-hat brim on eggs and Dan's face
    R.area((0.35, -1.6, 1.38), (0.0, 0.35, 1.42), 70.0, (1.0, 0.92, 0.80), 1.5).visible_camera = False
