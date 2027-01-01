"""NASA Zero-G Drop Tower stages: C06, C07, C08, C09."""
import math

import bpy
import elevator_kit as K
import elevator_parts as EP
import moves
import numpy as np
import places
import rig as R
from mathutils import Vector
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

    # Dan đứng ngoài vành thùng, mặt hướng vào giữa, xoè lòng bàn tay đầy hạt xốp
    palm = Vector((-0.60, -3.46, bz + 0.30))
    S.track("palm", lambda _g: palm)
    m_dan = moves.stand("relaxed", seed=8, at=(-0.80, -3.90, bz - 1.05), yaw=180.0)
    m_dan = m_dan.but("R", **moves.hand_on(lambda _g: palm, "R", had=(-0.25, -1, 0.05), hap=(0.05, 0.10, 1), root=m_dan["root"], body=m_dan.pose, curl=0.35))
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("surprise", 0.7), "look": (0.0, 0.0, bz + 0.8)}, 7),
        (f_foam, {**moves.mood("curious", 0.85), "look": tuple(palm)}, 7),
    ], look=K.DAN_NASA, seed=8)

    if S.ghost:
        return

    # Silver drop vehicle decelerates smoothly deep into the foam bead bin (slow-mo)
    def car_z(g):
        u = K.sm((g - f0) / 56.0)
        return (bz + 1.85) - 2.35 * u

    S.move(pl.car, lambda g: Vector((0.0, 0.0, car_z(g))))

    EP.spray(S, (0.0, 0.0, bz - 0.35), f0 + 2, n=820)
    rnd = np.random.RandomState(9)
    a, r = rnd.uniform(0, math.tau, 9000), 3.25 * np.sqrt(rnd.uniform(0.02, 1, 9000))      # lớp hạt thật trên mặt thùng, nhìn ra từng viên
    from places_kit import fbm  # noqa: PLC0415
    x, y = r * np.cos(a), r * np.sin(a)
    EP.balls("eps_top", np.stack([x, y, bz - 0.55 + 0.35 * fbm(x * 0.8, y * 0.8, 3, 4) + rnd.uniform(0.0, 0.022, 9000)], -1), rnd.uniform(0.010, 0.018, 9000), EP.bead_mat(), 6)
    # vốc hạt trong lòng bàn tay, vài hạt lăn qua kẽ tay rơi xuống
    q = rnd.normal(0, 1, (230, 2)) * 0.0165
    d = np.linalg.norm(q, axis=1)
    q, d = q[d < 0.040], d[d < 0.040]
    EP.balls("eps_palm", np.stack([palm.x + q[:, 0], palm.y + q[:, 1], palm.z - 0.016 + rnd.uniform(0, 1, len(q)) * 0.026 * np.exp(-(d / 0.022) ** 2) + 0.30 * d ** 1.0 * 0.4], -1), rnd.uniform(0.0032, 0.0048, len(q)), EP.bead_mat(), 9)
    for i in range(26):
        ph, dx, dy = rnd.uniform(-10, 34), rnd.uniform(-0.035, 0.035), rnd.uniform(0.0, 0.045)
        ob = Kit().ball((0, 0, 0), 0.0040, EP.bead_mat(), 9).ob(f"eps_slip{i}")
        S.move(ob, lambda g, ph=ph, dx=dx, dy=dy: palm + Vector((dx, dy, 0.004 - 1.1 * max(0.0, (g - f_foam - ph) / K.FPS) ** 1.4)))
    R.area((0.15, -2.6, bz + 0.95), (-0.72, -3.75, bz + 0.45), 34.0, (1.0, 0.92, 0.80), 1.0).visible_camera = False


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

    # Dan đứng sau bàn, mỗi tay một quả trứng, thả cùng lúc: một quả xuống khay hạt xốp, một quả xuống mặt thép
    drop, hit, x_, y_ = S.f("C09", "fall") + 1, S.f("C09", "fast"), 0.185, -0.04
    far = 1.40 - 0.9315
    m_dan = moves.stand("curious", seed=9, at=(0.0, 0.56, 0.0), yaw=0.0)
    for q, sx in (("R", -1), ("L", 1)):
        m_dan = m_dan.but(q, **moves.hand_on(lambda g, sx=sx: Vector((sx * x_, y_ + 0.004, 1.405 + 0.05 * K.sm((g - drop) / 14.0))), q, had=(-0.10 * sx, -1, -0.25), hap=(0, 0.15, -1), root=m_dan["root"], body=m_dan.pose, curl=lambda g: 0.62 - 0.45 * K.sm((g - drop + 2) / 5.0)))
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("curious", 0.75), "look": (0.0, -0.25, 1.36)}, 7),
        (f_stop - 8, {**moves.mood("pain", 0.80), "look": (0.12, -0.30, 1.00)}, 5),
        (f_stop + 14, {**moves.mood("relief", 0.75), "look": (-0.12, -0.35, 1.05)}, 10),
    ], look=K.DAN_NASA, seed=9)

    if S.ghost:
        return

    # Solid lab deck floor slab closing the shaft mouth under Dan & workbench
    Kit().box((6.5, 6.5, 0.08), (0.0, 0.0, -0.04), grain("lab_deck", (0.14, 0.145, 0.155), (0.24, 0.245, 0.255), scale=12, bump=0.18, dist=0.004, rough=0.55)).ob("nasa_lab_floor")

    # Modern stainless steel workbench + deep foam-bead tray (left) + bare steel target (right)
    st = grain("bench_steel", (0.42, 0.43, 0.45), (0.60, 0.62, 0.64), scale=35, bump=0.08, dist=0.001, rough=0.30, metal=1.0)
    dark = col("bench_leg", (0.08, 0.085, 0.09), rough=0.45, metal=0.8)
    k = Kit()
    k.box((1.30, 0.62, 0.045), (0, 0.0, 0.88), st, 0.008)
    for sx in (-0.58, 0.58):
        for sy in (-0.24, 0.24):
            k.box((0.05, 0.05, 0.86), (sx, sy, 0.43), dark, 0.005)
    import props as Q  # noqa: PLC0415
    acr = Q.clear_glass("tray_acrylic", (0.90, 0.95, 0.97))
    for a, b in (((0.250, 0.005, 0.085), (0, -0.115)), ((0.250, 0.005, 0.085), (0, 0.115)), ((0.005, 0.230, 0.085), (-0.125, 0)), ((0.005, 0.230, 0.085), (0.125, 0))):
        k.box(a, (-x_ + b[0], y_ + b[1], 0.945), acr, 0.001)
    k.ob("egg_workbench")
    rnd = np.random.RandomState(4)
    n = 5200                                                                       # khay đầy hạt xốp thật: lớp mặt và lớp sát thành trong suốt
    px, py, pz = rnd.uniform(-0.119, 0.119, n), rnd.uniform(-0.109, 0.109, n), rnd.uniform(0.0, 0.060, n)
    top_, side = np.arange(n) < 3000, np.arange(n) >= 3000
    pz[top_] = 0.058 + rnd.uniform(0, 0.007, 3000)
    py[side] = -0.109 + rnd.uniform(0, 0.006, n - 3000)
    EP.balls("tray_beads", np.stack([-x_ + px, y_ + py, 0.907 + pz], -1), rnd.uniform(0.0030, 0.0046, n), EP.bead_mat(), 7)
    for i in range(46):                                                            # vài hạt nảy lên quanh quả trứng
        a, v, u = rnd.uniform(0, math.tau), rnd.uniform(0.05, 0.22), rnd.uniform(0.25, 0.75)
        ob = Kit().ball((0, 0, 0), 0.0038, EP.bead_mat(), 8).ob(f"hop{i}")

        def hop(g, a=a, v=v, u=u):
            t = max(0.0, (g - hit + 5) / K.FPS) * 0.8
            return Vector((-x_ + math.cos(a) * (0.022 + v * t), y_ + math.sin(a) * (0.022 + v * t), max(0.972, 0.970 + u * t - 1.6 * t * t)))
        S.move(ob, hop)
    fall = lambda g: 1.40 - far * max(0.0, (g - drop) / (hit - drop)) ** 2   # noqa: E731
    f_soft = drop + (hit - drop) * math.sqrt((1.40 - 1.001) / far)
    EP.egg(S, "egg_left", (-x_, y_), lambda g: fall(g) if g < f_soft else 1.001 - 0.026 * (1 - math.exp(-(g - f_soft) / 4.0)))
    EP.egg(S, "egg_right", (x_, y_), lambda g: fall(min(g, hit)), crack=hit)

    # Warm key angled slightly under hard-hat brim on eggs and Dan's face
    R.area((0.35, -1.6, 1.38), (0.0, 0.35, 1.42), 70.0, (1.0, 0.92, 0.80), 1.5).visible_camera = False
