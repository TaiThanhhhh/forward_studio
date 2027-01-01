"""Modern shaft stages: C02 (15-story fall), C15 (mid-air jump vs pit), C19 (wedge brake)."""
import math

import elevator_kit as K
import elevator_parts as EP
import moves
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, grain


# ================================================================ C02
def shaft_fall(S):
    f0 = S.f("C02", 0)
    f_72 = S.f("C02", "seventy-two")

    pl = places.lift_shaft(S, floors=22, cable=False)

    def car_z(g):
        # rơi thật tới lúc cắt cảnh, sau đó quay chậm 7 m/s: đi cùng thang ở 26 m/s thì đèn mỗi tầng chớp 9 lần/giây
        return -0.5 - K.fall_y(min(g, f_72), f0 - 6, accel=9.2, vmax=26.5) - 7.0 * max(0.0, g - f_72) / K.FPS

    S.track("car", lambda g: Vector((0.0, 0.0, car_z(g))))

    if S.ghost:
        return

    S.move(pl.car, lambda g: Vector((0.0, 0.0, car_z(g))))
    # Warm rim + chase light travelling with falling car so steel reads sharply
    li = R.area((0.95, -1.35, 1.9), (0.0, 0.0, 1.1), 85.0, (1.0, 0.86, 0.68), 1.4)
    li.parent = pl.car
    li.visible_camera = li.visible_glossy = False

    # Lit office door cracks with tiny silhouette life (cleaner, copier duo, noodle eater)
    warm = col("office_slice", (1.0, 0.86, 0.62), glow=10.0)
    sil = col("office_sil", (0.06, 0.05, 0.04), rough=0.8)
    k = Kit()
    for i in range(1, 14):
        z = -pl.floor * i
        k.box((1.22, 0.03, 0.09), (0, -1.21, z + 0.06), warm)
        if i in (3, 6, 9, 12):
            k.box((0.24, 0.02, 0.34), (-0.28 + 0.16 * (i % 3), -1.19, z + 0.22), sil)
    k.ob("office_cracks")

    # Upward rushing air-flow ribbons around falling car (NOT snow particles!)
    streaks = K.air_streaks(S, center=(0, 0, 1.2), spread=(2.4, 2.2, 6.5), count=38, speed=28.0, alpha=0.28, name="shaft_air_c02")
    streaks.parent = pl.car
    _ = f_72


# ================================================================ C15
def shaft_midair(S, pit=False):
    f0 = S.f("C15", 0)
    f_still = S.f("C15", "still")

    # Dan tucked mid-air inside falling shaft car, moving toward buffer springs
    def car_z(g):
        # Slow-motion descent near bottom of shaft so pit springs rush up menacingly
        u = K.clamp((g - f0) / 124.0)
        return -8.5 - 15.6 * (u ** 1.25)

    def dan_root(g):
        z = car_z(g) + 0.42 + 0.08 * math.sin(K.clamp((g - f0) / 80.0) * math.pi)
        return Matrix.Translation((0.0, 0.05, z)) @ Matrix.Rotation(math.radians(10), 4, "Z")

    m_tuck = moves.stand("waiting", seed=15, pose="TUCK", at=(0.0, 0.0, 0.0), yaw=0.0)
    S.person("hero", base=m_tuck["base"], drive=m_tuck["drive"], root=dan_root, keys=[
        (f0, {**moves.mood("strain", 0.8), "look": (0.0, -1.2, -0.8)}, 6),
        (f_still, {**moves.mood("fear", 0.95), "look": (0.0, -1.0, -1.0)}, 6),
    ], look=K.DAN, seed=15)
    S.track("car", lambda g: Vector((0.0, 0.0, car_z(g))))

    if S.ghost:
        return

    # Build 3-sided cutaway shaft (open on -y and +x) so profile camera sees Dan & pit clearly
    places.begin(S, far=120.0, exposure=0.25)
    S.sky((0.03, 0.035, 0.045), 1.0)
    pit_z = -29.7
    conc = grain("mid_conc", (0.14, 0.14, 0.145), (0.28, 0.275, 0.265), scale=1.6, bump=0.45, dist=0.01, rough=0.88)
    steel_r = col("mid_rail_st", (0.42, 0.43, 0.46), rough=0.26, metal=1.0)
    sk = Kit()
    sk.box((0.25, 2.8, 36.0), (-1.42, 0.0, -12.0), conc)
    sk.box((2.8, 0.25, 36.0), (0.0, 1.42, -12.0), conc)
    sk.box((3.2, 3.2, 0.4), (0.0, 0.0, pit_z - 0.2), conc)
    for x in (-1.22, 1.22):
        sk.box((0.06, 0.10, 36.0), (x, 0.0, -12.0), steel_r)
    for z in range(-28, 6, 3):
        sk.box((2.6, 0.12, 0.12), (0.0, 1.28, float(z)), col("mid_beam", (0.08, 0.085, 0.09), rough=0.45, metal=0.8))
    sk.ob("cut_shaft_c15")

    car = Q.empty("open_car_root_c15")
    st = col("mid_steel", (0.40, 0.42, 0.45), rough=0.35, metal=0.8)
    yel = col("mid_yel", (0.86, 0.54, 0.04), rough=0.40)
    k = Kit()
    k.box((2.05, 1.85, 0.08), (0, 0, -0.04), st, 0.01)
    k.box((2.05, 1.85, 0.08), (0, 0, 2.48), st, 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            if sx == 1 and sy == -1:
                continue
            k.box((0.065, 0.065, 2.52), (sx * 1.0, sy * 0.9, 1.24), st, 0.006)
    k.ob("open_car_c15", car)
    S.move(car, lambda g: Vector((0.0, 0.0, car_z(g))))

    # Prominent yellow coil buffer springs in pit floor
    sp = Kit()
    for sx in (-0.52, 0.52):
        sp.lathe([(0, 0), (0.20, 0), (0.20, 0.14), (0.16, 0.14), (0.16, 0.04)], st, (sx, 0, pit_z), n=24)
        pts = [(sx + 0.13 * math.cos(q * 0.65), 0.13 * math.sin(q * 0.65), pit_z + 0.14 + 0.032 * q) for q in range(38)]
        sp.tube(pts, 0.022, yel, n=10)
        sp.lathe([(0, pit_z + 1.35), (0.19, pit_z + 1.35), (0.19, pit_z + 1.48), (0, pit_z + 1.48)], st, (sx, 0, 0), n=24)
    sp.ob("buffer_springs_c15")

    # Warm hero key travelling with Dan + pit uplight
    li = R.area((1.6, -1.6, 1.8), (0.0, 0.0, 1.1), 85.0, (1.0, 0.88, 0.72), 1.4)
    li.parent = car
    li.visible_camera = li.visible_glossy = False
    R.area((0.8, -1.2, pit_z + 2.8), (0.0, 0.0, pit_z + 0.6), 120.0, (1.0, 0.78, 0.38), 2.0).visible_camera = False
    if pit:                                                                        # góc nhìn từ đáy giếng: đóng kín bốn vách, gầm thang có dầm và guốc
        k = Kit().box((2.8, 0.25, 36.0), (0.0, -1.42, -12.0), conc).box((0.25, 2.8, 36.0), (1.42, 0.0, -12.0), conc)
        for z in range(-28, 6, 3):
            k.box((0.9, 0.03, 0.05), (0, 1.20, float(z) + 0.4), col("pit_seam", (1.0, 0.76, 0.44), glow=7.0))
        k.ob("pit_walls")
        q, dark = Kit(), col("under_dark", (0.06, 0.062, 0.066), rough=0.5, metal=0.8)
        for y in (-0.6, 0.0, 0.6):
            q.box((2.05, 0.10, 0.16), (0, y, -0.14), dark, 0.006)
        for x in (-0.52, 0.52):
            q.box((0.34, 0.34, 0.05), (x, 0, -0.245), yel, 0.01).box((0.10, 1.85, 0.12), (x, 0, -0.12), dark, 0.006)
        q.ob("under_car", car)
        lo = R.area((0.0, 0.0, -0.9), (0.0, 0.0, 0.0), 26.0, (1.0, 0.86, 0.66), 1.2)
        lo.parent, lo.visible_camera = car, False


def shaft_pit(S):
    return shaft_midair(S, pit=True)


# ================================================================ C19
def shaft_brake(S):
    f0 = S.f("C19", 0)
    f_fast = S.f("C19", "fast")
    f_clamp = S.f("C19", "clamp")

    pl = places.lift_shaft(S, floors=6, cable=True)
    S.exposure = 0.05
    if S.ghost:
        return

    # Hide default car box so we showcase gleaming modern governor & wedge brake cleanly
    for ob in list(pl.car.children):
        ob.hide_render = True
        ob.hide_viewport = True

    steel = grain("brk_steel", (0.36, 0.38, 0.40), (0.56, 0.58, 0.62), scale=40, bump=0.12, dist=0.001, rough=0.26, metal=1.0)
    dark = col("brk_housing", (0.08, 0.09, 0.10), rough=0.38, metal=0.85)
    red = grain("brk_lever", (0.36, 0.035, 0.015), (0.52, 0.07, 0.03), scale=50, bump=0.25, dist=0.001, rough=0.42, metal=0.3)
    yel = col("brk_warn", (0.62, 0.36, 0.02), rough=0.45)
    rail_x = pl.width / 2 - 0.115

    # Open-spoked modern governor sheave wheel at z = 4.05
    wheel_root = Kit().tube([
        (0.36 * math.cos(a), 0.0, 0.36 * math.sin(a))
        for a in [i * math.tau / 48 for i in range(49)]
    ], 0.042, steel, n=12).ob("gov_wheel")
    spoke_k = Kit()
    spoke_k.lathe([(0, -0.06), (0.075, -0.06), (0.075, 0.06), (0, 0.06)], dark, (0, 0, 0), "Y", 24)
    for i in range(6):
        a = i * math.tau / 6
        spoke_k.box((0.66, 0.030, 0.044), (0, 0, 0), dark, 0.005, (0, a, 0))
    spoke_k.box((0.18, 0.09, 0.05), (0.14, -0.04, 0.0), red, 0.006)
    spoke_k.ob("gov_spokes", wheel_root)
    wheel_root.location = Vector((0.0, 0.0, 4.05))

    def wheel_rot(g):
        if g < f_clamp:
            t = max(0.0, (g - f0) / K.FPS)
            ang = 12.0 * t + 6.0 * max(0.0, (g - f_fast) / K.FPS) ** 2
        else:
            ang = 12.0 * (f_clamp - f0) / K.FPS + 6.0 * max(0.0, (f_clamp - f_fast) / K.FPS) ** 2
        return Matrix.Translation((0.0, 0.0, 4.05)) @ Matrix.Rotation(ang, 4, "Y")

    S.move(wheel_root, wheel_rot)

    # Thin governor rope descending from wheel rim to brake lever
    Kit().tube([(0.36, 0.0, 4.05), (rail_x - 0.14, 0.0, 0.12)], 0.011, steel, n=8).ob("gov_rope")

    # Open U-shaped steel brake housing on back (+y) so BOTH red hardened wedges are 100% VISIBLE from -y!
    bk = Kit()
    bk.box((0.36, 0.05, 0.34), (rail_x - 0.02, 0.13, 0.0), dark, 0.008)
    bk.box((0.05, 0.24, 0.34), (rail_x - 0.18, 0.02, 0.0), dark, 0.008)
    bk.box((0.05, 0.24, 0.34), (rail_x + 0.14, 0.02, 0.0), dark, 0.008)
    bk.box((0.38, 0.06, 0.055), (rail_x - 0.02, 0.02, 0.18), yel, 0.006)
    for sz in (-0.11, 0.11):
        for sx in (-0.14, 0.10):
            bk.lathe([(0, -0.015), (0.016, -0.015), (0.016, 0.015), (0, 0.015)], steel, (rail_x + sx, 0.10, sz), "Y", 6)
    bk.ob("brake_housing")

    # Two bright red hardened steel wedges visibly sliding IN & UP to clamp the rail on "clamp"
    wedges = []
    for sx in (-1, 1):
        wk = Kit()
        wk.add([
            (sx * 0.02, -0.08, -0.12),
            (sx * 0.10, -0.08, -0.12),
            (sx * 0.055, -0.08, 0.12),
            (sx * 0.02, -0.08, 0.12),
            (sx * 0.02, 0.08, -0.12),
            (sx * 0.10, 0.08, -0.12),
            (sx * 0.055, 0.08, 0.12),
            (sx * 0.02, 0.08, 0.12),
        ], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], red, False)
        ob = wk.ob(f"brake_wedge_{sx}")
        wedges.append((sx, ob))

    for sx, ob in wedges:
        def wfn(g, sx=sx):
            u = K.sm((g - f_clamp + 6) / 10.0)
            return Vector((rail_x + sx * (0.095 - 0.062 * u), 0.0, -0.07 + 0.11 * u))
        S.move(ob, wfn)

    # Shower of hot sparks when wedges clamp rail
    EP.sparks(S, (rail_x, -0.05, 0.0), f_clamp - 1, f_clamp + 34)

    # Crisp balanced lighting for wheel & brake macro readability
    R.area((0.85, -1.25, 4.4), (0.0, 0.0, 4.05), 42.0, (1.0, 0.90, 0.74), 1.1).visible_camera = False
    R.area((0.55, -0.95, 0.35), (rail_x, 0.0, 0.02), 36.0, (1.0, 0.88, 0.72), 0.9).visible_camera = False
    R.area((1.45, 0.85, 0.55), (rail_x, 0.0, 0.02), 32.0, (0.55, 0.76, 1.0), 1.1).visible_camera = False
