"""Historical stages: Empire State Building 1945 (C10-C13) & Crystal Palace 1854 (C16-C18)."""
import math

import elevator_kit as K
import moves
import places
import props
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, grain


# ================================================================ C10
def ny_1945(S):
    f_plane = S.f("C10", "plane")

    # Foggy 1945 morning street with vintage rounded cars & stepped Art Deco tower (NO wreck/fire/injuries!)
    places.begin(S, far=500.0, exposure=0.05)
    places.dome(S, sun=(-30, 26), nishita=0.07, air=(0.56, 0.59, 0.65), sunny=(0.95, 0.92, 0.88), clouds=0.92, lit=(0.88, 0.86, 0.84), shade=(0.38, 0.42, 0.48))

    if S.ghost:
        return

    stone = grain("esb_limestone", (0.28, 0.27, 0.25), (0.44, 0.42, 0.39), scale=2.2, bump=0.35, dist=0.012, rough=0.84)
    win = col("esb_win", (0.04, 0.05, 0.07), rough=0.22, metal=0.5)
    road = grain("ny_asphalt", (0.06, 0.062, 0.068), (0.13, 0.132, 0.14), scale=10, bump=0.35, dist=0.008, rough=0.86)
    walk = grain("ny_walk", (0.28, 0.27, 0.25), (0.38, 0.37, 0.34), scale=6, bump=0.2, dist=0.006, rough=0.82)

    # Street & sidewalks + vintage lamppost
    k = Kit()
    k.box((60, 80, 0.1), (0, 20, -0.05), road)
    for sx in (-1, 1):
        k.box((8, 80, 0.16), (sx * 10, 20, 0.08), walk)
    # Iconic stepped Art Deco stone tower rising into thick morning fog
    k.box((24, 18, 22), (0, 32, 11.0), stone, 0.25)
    k.box((18, 15, 34), (0, 32, 39.0), stone, 0.25)
    k.box((13, 12, 38), (0, 32, 75.0), stone, 0.20)
    for i in range(6):
        k.box((0.95, 18.6, 22), (-9.5 + i * 3.8, 32, 11.0), stone, 0.08)
    for r in range(2, 18):
        w_half = 4 if r < 6 else 3
        y_f = 22.88 if r < 6 else (24.38 if r < 14 else 25.88)
        for c in range(-w_half, w_half + 1):
            k.box((1.15, 0.18, 1.95), (c * 2.1, y_f, r * 3.8), win)
    k.ob("ny_1945_tower")

    # Vintage 1940s style rounded cars parked along wet foggy street
    car_m = (col("car45_a", (0.10, 0.12, 0.14), rough=0.32, coat=0.7), col("car45_b", (0.24, 0.10, 0.07), rough=0.32, coat=0.7), col("car45_c", (0.14, 0.16, 0.12), rough=0.34, coat=0.7))
    wh_m = col("car45_tire", (0.03, 0.03, 0.032), rough=0.78)
    chr_m = col("car45_chrome", (0.72, 0.74, 0.76), rough=0.18, metal=1.0)
    for idx, (cx, cy) in enumerate(((-3.8, 2.2), (4.0, 4.8), (-1.4, 9.5))):
        ck = Kit()
        ck.box((1.85, 4.4, 0.72), (cx, cy, 0.62), car_m[idx], 0.24)
        ck.box((1.62, 2.2, 0.56), (cx, cy + 0.2, 1.24), car_m[idx], 0.22)
        ck.box((1.68, 0.16, 0.14), (cx, cy - 2.22, 0.42), chr_m, 0.04)
        for sx in (-0.88, 0.88):
            for sy in (-1.35, 1.35):
                ck.lathe([(0, -0.10), (0.34, -0.10), (0.34, 0.10), (0, 0.10)], wh_m, (cx + sx, cy + sy, 0.34), "X", 20)
        ck.ob(f"vintage_car_{idx}")

    # Loose sheets of paper drifting softly downward through thick fog after "plane"
    rnd = R.rng(1945)
    for i in range(32):
        x0 = rnd.uniform(-6.5, 6.5)
        y0 = rnd.uniform(5.0, 17.0)
        z0 = rnd.uniform(8.0, 34.0)
        ph = rnd.uniform(0, math.tau)
        pg = props.paper(name=f"esb_paper_{i}", curl=0.018)

        def pfn(g, x0=x0, y0=y0, z0=z0, ph=ph):
            t = max(0.0, (g - f_plane) / K.FPS)
            return Matrix.Translation((x0 + 0.9 * math.sin(t * 1.4 + ph), y0 + 0.4 * math.cos(t + ph), max(0.5, z0 - 2.4 * t))) @ Matrix.Rotation(t * 1.2 + ph, 4, "Z") @ Matrix.Rotation(0.5 * math.sin(t * 2.1 + ph), 4, "X") @ Matrix.Diagonal((1.4, 1.4, 1.4, 1.0))

        S.move(pg.root, pfn, scale=True)

    places.haze(S, start=8.0, depth=46.0, top=0.98)


# ================================================================ C11
def esb_car(S):
    f0 = S.f("C11", 0)
    f_snap = S.f("C11", "snapped")

    places.begin(S, far=80.0, exposure=0.22)
    S.sky((0.035, 0.032, 0.028), 1.0)

    # Betty Lou Oliver — STRICTLY FROM BEHIND (cap, uniform shoulder, hand clearly on brass lever, NO FACE)
    lever_pos = Vector((0.44, -0.58, 1.15))
    m_betty = moves.stand("relaxed", seed=45, at=(0.18, -0.22, 0.0), yaw=12.0)
    m_betty = m_betty.but("R", **moves.hand_on(lambda _g: lever_pos, "R", root=m_betty["root"], body=m_betty.pose))
    S.person("betty", base=m_betty["base"], drive=m_betty["drive"], root=m_betty["root"], keys=[
        (f0, {**moves.mood("calm"), "look": (0.15, -1.6, 1.38)}, 8),
        (f_snap, {**moves.mood("focus", 0.5), "look": (0.20, -1.4, 1.25)}, 6),
    ], look=K.BETTY_BACK, seed=45)

    if S.ghost:
        return

    wood = grain("deco_wood", (0.18, 0.09, 0.045), (0.34, 0.18, 0.085), scale=8, rough=0.35, coat=0.45)
    brass = col("deco_brass", (0.76, 0.56, 0.22), rough=0.22, metal=1.0)
    steel = col("cab_steel", (0.28, 0.29, 0.31), rough=0.36, metal=1.0)
    dark = col("deco_dark", (0.04, 0.04, 0.045), rough=0.45, metal=0.7)
    k = Kit()
    k.box((2.0, 1.8, 0.06), (0, 0, -0.03), dark)
    k.box((2.0, 1.8, 0.06), (0, 0, 2.45), steel)
    k.box((0.05, 1.8, 2.45), (-1.0, 0, 1.225), wood)
    k.box((0.05, 1.8, 2.45), (1.0, 0, 1.225), wood)
    k.box((2.0, 0.05, 2.45), (0, -0.9, 1.225), wood)
    # Brass operator control panel + lever handle
    k.box((0.28, 0.04, 0.56), (0.44, -0.84, 1.12), brass, 0.01)
    k.tube([(0.44, -0.82, 1.15), (0.44, -0.58, 1.15)], 0.018, brass, n=12)
    k.ball((0.44, -0.56, 1.15), 0.035, dark, 16)
    # Folding brass gate bars across front
    for i in range(9):
        k.box((0.022, 0.022, 2.15), (-0.72 + 0.14 * i, -0.86, 1.10), brass, 0.002)
    k.ob("deco_car_c11")

    # Hanging brass dome lamp that swings on "snapped"
    lamp = Kit().tube([(0, 0, 0), (0, 0, -0.26)], 0.008, brass).ball((0, 0, -0.32), 0.11, col("lamp_bulb", (1.0, 0.80, 0.45), glow=14.0), 20, (1.1, 1.1, 0.65)).ob("brass_lamp")
    S.move(lamp, lambda g: Matrix.Translation((0, -0.1, 2.42)) @ Matrix.Rotation(math.radians(22.0 * math.sin((g - f_snap) / 4.5) * K.sm((g - f_snap) / 3.0)), 4, "Y"))

    # 6 steel hoist cables atop car roof shivering & whipping upward on "snapped"
    for i in range(6):
        cx = -0.25 + 0.10 * i
        cb = Kit().tube([(0, 0, 0), (0, 0, 1.6)], 0.014, steel, n=10).ob(f"esb_cable_{i}")

        def cfn(g, cx=cx, i=i):
            vib = 0.012 * math.sin(g * 1.4 + i) if g < f_snap else 0.0
            lift = 2.8 * K.sm((g - f_snap - i * 1.5) / 14.0)
            curl = math.radians(38.0 * K.sm((g - f_snap - i) / 10.0))
            return Matrix.Translation((cx + vib, 0.0, 2.46 + lift)) @ Matrix.Rotation(curl * (1 if i % 2 else -1), 4, "Y")

        S.move(cb, cfn)

    # Lighting: warm brass lamp inside + dramatic steel rim on roof cables
    R.area((0.0, -0.2, 2.2), (0.0, 0.0, 1.2), 75.0, (1.0, 0.84, 0.56), 1.0).visible_camera = False
    R.area((0.65, -0.95, 3.2), (0.0, 0.0, 2.8), 90.0, (0.85, 0.90, 1.0), 1.2).visible_camera = False


# ================================================================ C12
def esb_shaft(S):
    f0 = S.f("C12", 0)
    f_and = S.f("C12", "and")

    places.begin(S, far=160.0, exposure=0.22)
    S.sky((0.012, 0.014, 0.018), 1.0)

    # Basement rescuer facing RIGHT (+x) toward Betty Lou's uniform-sleeved hand (yaw=+78 deg!)
    clasp = Vector((-0.02, -0.02, -72.0))
    S.track("clasp", lambda _g: clasp)

    m_res = moves.stand("waiting", seed=12, at=(-0.50, -0.02, -73.0), yaw=78.0)
    m_res = m_res.but("R", **moves.hand_on(lambda _g: clasp + Vector((-0.04, 0.0, 0.0)), "R", root=m_res["root"], body=m_res.pose))
    S.person("rescuer", base=m_res["base"], drive=m_res["drive"], root=m_res["root"], keys=[
        (f0, {**moves.mood("focus", 0.9), "look": (0.2, 0.0, -71.9)}, 6),
        (f_and + 18, {**moves.mood("relief", 0.95), "look": (0.1, -0.1, -71.8)}, 10),
    ], look=K.RESCUER_1945, seed=12)

    if S.ghost:
        return

    # Dark brick 75-floor shaft tube + glowing falling car dot
    brick = grain("esb_brick", (0.045, 0.032, 0.028), (0.11, 0.065, 0.052), scale=2.6, bump=0.65, dist=0.015, rough=0.92)
    k = Kit()
    k.box((0.25, 2.8, 86.0), (-1.4, 0.0, -36.0), brick)
    k.box((0.25, 2.8, 86.0), (1.4, 0.0, -36.0), brick)
    k.box((2.8, 0.25, 86.0), (0.0, 1.4, -36.0), brick)
    k.box((3.0, 3.0, 0.4), (0.0, 0.0, -73.2), brick)
    k.ob("esb_brick_shaft")

    car_dot = Kit().box((1.3, 1.2, 0.12), (0, 0, 0), col("esb_dot", (1.0, 0.78, 0.36), glow=16.0)).ob("esb_car_dot")
    S.move(car_dot, lambda g: Vector((0.0, 0.0, -6.0 - 62.0 * K.clamp((g - f0) / 58.0))))

    # Betty Lou's uniformed forearm extending from dark right doorway edge to firmly touch rescuer's glove
    sleeve_m = col("betty_sleeve", (0.12, 0.17, 0.24), rough=0.72)
    cuff_m = col("betty_cuff", (0.76, 0.76, 0.72), rough=0.55)
    skin_m = col("betty_skin", (0.72, 0.50, 0.38), rough=0.58)
    arm_k = Kit()
    arm_k.tube([(1.12, -0.02, -71.92), (0.06, -0.02, -71.99)], 0.048, sleeve_m, n=16)
    arm_k.tube([(0.07, -0.02, -71.99), (0.02, -0.02, -72.0)], 0.046, cuff_m, n=14)
    arm_k.box((0.085, 0.036, 0.072), (-0.04, -0.02, -72.0), skin_m, 0.014)
    for fi in range(4):
        arm_k.box((0.046, 0.016, 0.015), (-0.09, -0.028, -72.025 + 0.016 * fi), skin_m, 0.005)
    arm_k.ob("betty_hand_clasp")

    # Warm flashlight beams slicing through dark basement
    R.area((0.35, -1.35, -71.4), (-0.15, 0.05, -71.9), 75.0, (1.0, 0.86, 0.60), 0.75).visible_camera = False
    R.area((-0.85, -0.85, -71.1), (-0.35, 0.10, -71.5), 32.0, (0.65, 0.82, 1.0), 1.0).visible_camera = False


# ================================================================ C13
def esb_cushion(S):
    f0 = S.f("C13", 0)
    f_pile = S.f("C13", "pile")

    places.begin(S, far=90.0, exposure=0.25)
    S.sky((0.035, 0.040, 0.052), 1.0)

    def car_z(g):
        if g < f_pile:
            return -2.0 - 11.2 * K.sm((g - f0) / (f_pile - f0))
        u = K.sm((g - f_pile) / 60.0)
        return -13.2 - 2.3 * u + 0.28 * math.sin(u * math.pi * 2.0) * (1.0 - u)

    S.track("car", lambda g: Vector((0.0, 0.0, car_z(g))))

    if S.ghost:
        return

    brick = grain("esb_cut_brick", (0.16, 0.11, 0.09), (0.28, 0.19, 0.15), scale=2.5, bump=0.45, dist=0.01, rough=0.88)
    steel = col("esb_cut_st", (0.38, 0.40, 0.42), rough=0.34, metal=1.0)
    k = Kit()
    k.box((0.25, 2.5, 24.0), (-1.28, 0.0, -6.0), brick)
    k.box((2.8, 0.25, 24.0), (0.0, 1.28, -6.0), brick)
    k.box((3.0, 3.0, 0.3), (0.0, 0.0, -17.5), brick)
    k.ob("esb_cutaway_shaft")

    car = Kit().box((2.05, 1.85, 2.35), (0, 0, 1.18), grain("deco_car_cut", (0.28, 0.20, 0.14), (0.44, 0.32, 0.22), scale=10, rough=0.45, metal=0.4), 0.04).ob("esb_cut_car")
    S.move(car, lambda g: Vector((0.0, 0.0, car_z(g))))

    # Soft translucent cyan air-pressure cushion bands beneath car (never blown-out white slabs!)
    def _air_mat(n):
        import bpy
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = (0.30, 0.72, 1.0, 1.0)
        em.inputs[1].default_value = 2.6
        mix.inputs[0].default_value = 0.28
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m

    air_m = props.mat("air_cushion_soft", _air_mat)
    for i in range(6):
        pts = [
            (0.95 * math.cos(a), 0.82 * math.sin(a), 0.0)
            for a in [q * math.tau / 28 for q in range(29)]
        ]
        ring = Kit().tube(pts, 0.032, air_m, n=8).ob(f"air_band_{i}")
        ring.visible_shadow = False
        S.move(ring, lambda g, i=i: Matrix.Translation((0.0, 0.0, car_z(g) - 0.18 - 0.24 * i * (1.0 - 0.55 * K.sm((g - f0) / 80.0)))) @ Matrix.Diagonal((1.0 + 0.06 * i, 1.0 + 0.04 * i, 1.0, 1.0)), scale=True)

    # Coiled loose steel cable spring piled in pit floor (-17.4 to -15.4)
    ck = Kit()
    for c_i in range(4):
        pts = [
            ((0.55 + 0.12 * c_i) * math.cos(q * 0.48 + c_i), (0.48 + 0.10 * c_i) * math.sin(q * 0.48 + c_i), -17.3 + 0.055 * q)
            for q in range(34)
        ]
        ck.tube(pts, 0.022, steel, n=10)
    coils = ck.ob("loose_cable_coils")
    S.move(coils, lambda g: Matrix.Translation((0, 0, -17.35)) @ Matrix.Diagonal((1.0, 1.0, 1.0 - 0.48 * K.sm((g - f_pile) / 55.0), 1.0)) @ Matrix.Translation((0, 0, 17.35)), scale=True)

    R.area((2.8, -2.5, -10.0), (0.0, 0.0, -12.0), 180.0, (1.0, 0.90, 0.72), 2.5).visible_camera = False
    R.area((1.8, -2.2, -15.0), (0.0, 0.0, -16.4), 130.0, (0.65, 0.85, 1.0), 2.0).visible_camera = False


# ================================================================ C16
def palace_1854(S):
    f0 = S.f("C16", 0)
    f_1854 = S.f("C16", "eighteen")

    places.crystal_palace(S, hoist=True, crowd_=True)
    m_dan = moves.stand("curious", seed=16, at=(0.0, 0.0, 0.0), yaw=180.0)
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("curious", 0.75), "look": (0.0, 7.5, 4.5)}, 8),
        (f_1854, {**moves.mood("surprise", 0.85), "look": (0.0, 7.5, 7.0)}, 8),
    ], look=K.DAN, seed=16)

    if S.ghost:
        return

    R.area((0.8, -2.2, 2.2), (0.0, 0.0, 1.55), 55.0, (1.0, 0.90, 0.74), 1.5).visible_camera = False


# ================================================================ C17
def otis_cut(S):
    f0 = S.f("C17", 0)
    f_rope = S.f("C17", "rope")
    f_cut = S.f("C17", "cut")

    pl = places.crystal_palace(S, hoist=True, crowd_=True)
    plat_z = 5.2

    # Elisha Otis — STRICTLY FROM BEHIND (yaw=180 faces +y toward hoist racks / glass hall, NEVER face!)
    m_otis = moves.stand("relaxed", seed=17, at=(0.0, 7.5, plat_z + 0.03), yaw=180.0)
    S.person("otis", base=m_otis["base"], drive=m_otis["drive"], root=m_otis["root"], keys=[
        (f0, {**moves.mood("calm"), "look": (0.0, 12.0, 6.8)}, 8),
    ], look=K.OTIS_BACK, seed=17)

    # Helper standing near upper hoist beam (silhouette cutting rope)
    m_hlp = moves.stand("waiting", seed=18, at=(-0.48, 7.65, 7.70), yaw=-85.0)
    S.person("helper", base=m_hlp["base"], drive=m_hlp["drive"], root=m_hlp["root"], keys=[
        (f0, {**moves.mood("focus", 0.7), "look": (0.0, 7.5, 8.2)}, 8),
    ], look=K.HELPER_1854, seed=18)

    if S.ghost:
        return

    rope_m = grain("hemp_rope", (0.44, 0.34, 0.20), (0.64, 0.50, 0.30), scale=28, bump=0.6, dist=0.008, rough=0.92)
    blade_m = col("axe_steel", (0.64, 0.66, 0.68), rough=0.22, metal=1.0)
    # Thick hemp rope parting at z = 8.22 on "cut"
    r_low = Kit().tube([(0, 7.5, 7.90), (0, 7.5, 8.22)], 0.032, rope_m, n=14).ob("rope_lower")
    r_top = Kit().tube([(0, 7.5, 8.22), (0, 7.5, 10.35)], 0.032, rope_m, n=14).ob("rope_upper")
    S.move(r_low, lambda g: Vector((0, 0, -0.06 * K.sm((g - f_cut) / 6.0))))
    S.move(r_top, lambda g: Vector((0, 0, 0.14 * K.sm((g - f_cut) / 6.0))))

    # Axe blade swinging across rope at f_rope -> f_cut (beveled forged head + tapered wooden haft)
    axe_k = Kit()
    axe_k.add([(-0.08, -0.018, -0.055), (-0.08, 0.018, -0.055), (0.14, 0.002, -0.085), (0.14, -0.002, -0.085),
               (-0.08, -0.018, 0.055), (-0.08, 0.018, 0.055), (0.14, 0.002, 0.085), (0.14, -0.002, 0.085)],
              [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], blade_m, False)
    axe_k.tube([(-0.07, 0, 0), (-0.58, 0, 0.14)], 0.022, grain("axe_wood", (0.28, 0.16, 0.08), (0.42, 0.26, 0.14), scale=10, rough=0.65))
    axe = axe_k.ob("cut_axe")
    S.move(axe, lambda g: Matrix.Translation((-0.34 + 0.36 * K.sm((g - f_rope) / 9.0), 7.5, 8.22)) @ Matrix.Rotation(math.radians(-28 + 38 * K.sm((g - f_rope) / 9.0)), 4, "Y"))
    _ = pl


# ================================================================ C18
def otis_catch(S):
    f0 = S.f("C18", 0)
    f_teeth = S.f("C18", "teeth")
    f_drop = S.f("C18", "dropped")

    pl = places.crystal_palace(S, hoist=True, crowd_=True)

    def plat_z(g):
        if g < f_teeth:
            return 5.20
        u = K.sm((g - f_teeth) / 9.0)
        bounce = 0.025 * math.sin((g - f_teeth) * 0.9) * math.exp(-max(0, g - f_teeth) / 10.0)
        return 5.20 - 0.16 * u + bounce

    # Otis strictly from behind (yaw=0 faces crowd at -y when viewed from behind at +y!)
    # Wait: camera in C18 Cam 37 is at (-0.52, 8.65, 7.05) looking toward (0, 1.8, 1.5), so yaw=0 puts his BACK to camera!
    m_otis = moves.stand("relaxed", seed=17, at=(0.0, 7.5, 0.03), yaw=0.0)
    m_otis = moves.gesture(m_otis, "wave", f_drop, 45, "R")
    S.person("otis", base=m_otis["base"], drive=m_otis["drive"], root=lambda g: Matrix.Translation((0.0, 7.5, plat_z(g) + 0.03)), keys=[
        (f0, {**moves.mood("calm"), "look": (0.0, 0.0, 1.2)}, 8),
    ], look=K.OTIS_BACK, seed=17)

    if S.ghost:
        return

    S.move(pl.platform, lambda g: Vector((0.0, 7.5, plat_z(g))))

    # Leaf spring & two iron pawls snapping outward into the iron rack teeth at z = plat_z + 2.48
    iron = grain("pawl_iron", (0.14, 0.14, 0.15), (0.30, 0.30, 0.32), scale=28, bump=0.35, dist=0.002, rough=0.45, metal=0.95)
    brass = col("pawl_pin", (0.76, 0.56, 0.22), rough=0.25, metal=1.0)
    for sx in (-1, 1):
        pawl = Kit().box((0.28, 0.08, 0.06), (sx * 0.12, 0.0, 0.0), iron, 0.008).lathe([(0, -0.05), (0.025, -0.05), (0.025, 0.05), (0, 0.05)], brass, (0, 0, 0), "Y", 16).ob(f"otis_pawl_{sx}")

        def pfn(g, sx=sx):
            u = K.sm((g - f_teeth + 2) / 6.0)
            return Matrix.Translation((sx * 1.18, 7.5, plat_z(g) + 2.46)) @ Matrix.Rotation(math.radians(sx * (28.0 - 30.0 * u)), 4, "Y")

        S.move(pawl, pfn)

    R.area((0.8, 6.2, 8.2), (1.36, 7.5, 7.66), 75.0, (1.0, 0.90, 0.70), 1.0).visible_camera = False
