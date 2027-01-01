"""Historical stages: Empire State Building 1945 (C10-C13) & Crystal Palace 1854 (C16-C18)."""
import math

import elevator_kit as K
import elevator_parts as EP
import moves
import numpy as np
import places
import props
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, grain


# ================================================================ C10
def _fog(S):
    places.begin(S, far=1500.0, exposure=0.0)
    places.dome(S, sun=(-62, 24), nishita=0.05, air=(0.42, 0.46, 0.52), sunny=(0.90, 0.84, 0.76), clouds=0.85, lit=(0.74, 0.73, 0.72), shade=(0.34, 0.38, 0.45))


TOWER = (-78.0, 300.0)


def ny_1945(S):
    """New York sáng sương 28/7/1945: phố gạch, xe đời 1940, người mặc áo khoác ngước nhìn; tòa Empire State vươn lên khỏi mái nhà, ngọn chìm trong mây."""
    f0 = S.f("C10", 0)
    _fog(S)
    old = [{"build": "man", "skin": "#c99674", "hair": "#2b1e16", "hairdo": "short", "top": "coat:#4a4238", "bottom": "trousers:#2a2824", "shoes": "boots:#1c1612", "hat": "flatcap:#3c362c"},
           {"build": "woman", "skin": "#dfb092", "hair": "#3a2518", "hairdo": "bun", "top": "coat:#5a2f30", "bottom": "trousers:#2a2626", "shoes": "boots:#1a1512"},
           {"build": "man", "skin": "#8a5a3c", "hair": "#16110e", "hairdo": "short", "top": "coat:#2c333c", "bottom": "trousers:#22252a", "shoes": "boots:#17130f", "hat": "flatcap:#26292e"}]
    for i, (x, y, yaw) in enumerate(((-4.6, 3.6, 150), (-5.6, 5.0, 172), (4.9, 8.5, 188))):
        S.person(f"old{i}", look=old[i], extra=True, **moves.extras_cycle("watch" if i else "stand", 0.3 * i, at=(x, y, 0.16), yaw=yaw))
    if S.ghost:
        return
    road = grain("ny_asphalt", (0.045, 0.046, 0.050), (0.105, 0.106, 0.110), scale=5, bump=0.4, dist=0.006, rough=0.62, coat=0.25)
    walk = grain("ny_walk", (0.24, 0.23, 0.215), (0.34, 0.33, 0.31), scale=5, bump=0.25, dist=0.005, rough=0.82)
    k = Kit().box((9.0, 420, 0.1), (0, 180, -0.05), road)
    for sx in (-1, 1):
        k.box((4.2, 420, 0.16), (sx * 6.6, 180, 0.08), walk).box((0.18, 420, 0.17), (sx * 4.55, 180, 0.085), col("curb45", (0.30, 0.29, 0.27), rough=0.8), 0.02)
        for i in range(9):                                                         # đèn đường gang
            y = 4 + 22 * i
            k.tube([(sx * 4.95, y, 0.1), (sx * 4.95, y, 4.0)], 0.055, col("iron45", (0.025, 0.035, 0.030), rough=0.5), n=10, radii=[1.7, 0.8]).ball((sx * 4.95, y, 4.25), 0.19, col("globe45", (1.0, 0.90, 0.72), glow=1.6), 18)
    for i in range(16):
        k.box((0.12, 2.6, 0.012), (0, 2 + 7.5 * i, 0.003), col("paint45", (0.42, 0.40, 0.34), rough=0.8))
    k.ob("street45")
    y = [-14.0, -14.0]
    for i in range(18):                                                            # hai dãy nhà gạch
        s, bays, fl = i % 2, 5 + (i * 5) % 4, 5 + (i * 7) % 5
        w = bays * 3.0
        b = places.tower(seed=60 + i, bays=bays, floors=fl, depth=14, lit=0.12, style="brick", wall=((0.30, 0.14, 0.09), (0.34, 0.27, 0.20), (0.22, 0.12, 0.09), (0.40, 0.36, 0.30))[i % 4], shop=True)
        props.put(f"block45_{i}", b, None, ((-8.7, 8.7)[s], y[s] + w / 2, 0), (0, 0, math.radians((90, -90)[s])))
        y[s] += w + 0.05
    EP.empire(S, (*TOWER, 0))
    for i, (x, yy, c, yaw) in enumerate(((3.35, 4.2, (0.045, 0.055, 0.050), 180), (-3.35, 9.0, (0.16, 0.022, 0.018), 0), (3.35, 12.0, (0.020, 0.030, 0.060), 180), (-3.35, 17.0, (0.10, 0.095, 0.08), 0))):
        EP.car45(f"car45_{i}", c, (x, yy, 0), yaw)
    go = EP.car45("car45_go", (0.018, 0.018, 0.020), (0, 0, 0))
    S.move(go, lambda g: Matrix.Translation((-1.15, 34 - 6.5 * (g - f0) / K.FPS, 0)))
    places.haze(S, start=25.0, depth=640.0, top=0.80)


def ny_plane(S):
    """Trên cao, trong mây: chiếc B-25 lạc trong sương bay về phía tầng 79. Cắt trước lúc va chạm."""
    f0 = S.f("C10", "plane")
    _fog(S)
    at = lambda g: Vector((TOWER[0] + 74 - 0.52 * (g - f0), TOWER[1] - 2.0, 283 - 0.03 * (g - f0)))   # noqa: E731
    S.track("bomber", at)
    if S.ghost:
        return
    EP.empire(S, (*TOWER, 0))
    b = EP.bomber()
    S.move(b, lambda g: Matrix.Translation(at(g)) @ Matrix.Rotation(math.radians(7 + 2 * math.sin(g * 0.06)), 4, "X") @ Matrix.Rotation(math.radians(-2), 4, "Y"))
    rnd = R.rng(5)
    for i in range(26):                                                            # nóc nhà thành phố ló trong sương phía dưới
        t = places.tower(seed=80 + i % 5, bays=6 + i % 4, floors=16 + (i * 7) % 15, depth=18, lit=0.15, style="flat", wall=(0.33, 0.29, 0.24))
        props.put(f"roof45_{i}", t, None, (rnd.uniform(-240, 260), TOWER[1] + rnd.uniform(60, 420), rnd.uniform(-10, 30)), (0, 0, 0))
    li = R.area((40, 180, 330), (*TOWER, 290), 60000.0, (1.0, 0.86, 0.68), 60)
    li.visible_camera = False
    places.haze(S, start=60.0, depth=430.0, top=0.90)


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

    # Lighting: warm brass lamp inside + dramatic steel rim on roof cables
    R.area((0.0, -0.2, 2.2), (0.0, 0.0, 1.2), 75.0, (1.0, 0.84, 0.56), 1.0).visible_camera = False
    R.area((0.65, -0.95, 3.2), (0.0, 0.0, 2.8), 90.0, (0.85, 0.90, 1.0), 1.2).visible_camera = False


def esb_rope(S):
    """Sáu sợi cáp treo bằng thép bện trên nóc thang: căng rung, rồi ở "snapped" đứt từng sợi, tao cáp bung xoè và quật lên."""
    f_snap = S.f("C11", "snapped")
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.15)
    S.sky((0.030, 0.032, 0.038), 1.0)
    brick = places.tiles("rope_brick", (0.16, 0.085, 0.060), (0.075, 0.066, 0.058), (0.21, 0.068), 0.9, turn=(math.pi / 2, 0, 0))
    iron = grain("rope_iron", (0.05, 0.05, 0.053), (0.13, 0.125, 0.12), scale=18, bump=0.35, dist=0.002, rough=0.55, metal=0.8)
    k = Kit().box((4.0, 0.2, 9.0), (0, 0.95, 0), brick)
    for x in (-0.95, 0.95):                                                        # ray dẫn chữ T bắt vào vách
        k.box((0.020, 0.16, 9.0), (x, 0.70, 0), iron, 0.002).box((0.13, 0.020, 9.0), (x, 0.79, 0), iron, 0.002)
        for z in (-1.3, 0.35, 2.0):
            k.box((0.30, 0.05, 0.11), (x, 0.82, z), iron, 0.004)
    k.ob("rope_shaft")
    for i in range(6):
        EP.snapping(S, f"hoist{i}", -0.1375 + 0.055 * i, 0.02 * (i % 2), 0.05 * math.sin(i * 2.1), 0.0125, f_snap + (3, 0, 7, 1, 10, 5)[i], seed=i)
    places.soft((0.9, -1.1, 0.7), (0, 0, 0), 60, (1.0, 0.86, 0.66), 0.7)
    places.soft((-1.0, -0.5, 0.9), (0, 0.1, 0), 80, (0.60, 0.76, 1.0), 0.6)
    places.soft((0.2, -0.6, -1.4), (0, 0.9, 0.2), 10, (1.0, 0.70, 0.42), 0.8)


# ================================================================ C12
def esb_shaft(S):
    """Giếng thang 75 tầng nhìn từ trên: buồng thang sáng đèn rơi hun hút qua từng cửa tầng."""
    f0 = S.f("C12", 0)
    car_z = lambda g: -7.0 - 13.0 * max(0.0, (g - f0) / K.FPS) - 7.5 * max(0.0, (g - f0) / K.FPS) ** 2   # noqa: E731
    S.track("car", lambda g: Vector((0, 0, car_z(g))))
    if S.ghost:
        return
    places.begin(S, far=400.0, exposure=0.55)
    S.sky((0.020, 0.024, 0.032), 1.0)
    brick = places.tiles("shaft_brick", (0.20, 0.105, 0.075), (0.085, 0.075, 0.066), (0.21, 0.068), 0.9, turn=(math.pi / 2, 0, 0))
    brick2 = places.tiles("shaft_brick2", (0.20, 0.105, 0.075), (0.085, 0.075, 0.066), (0.21, 0.068), 0.9, turn=(math.pi / 2, 0, math.pi / 2))
    iron, seam = grain("shaft_iron", (0.06, 0.06, 0.063), (0.15, 0.145, 0.14), scale=12, bump=0.3, dist=0.002, rough=0.5, metal=0.85), col("door_seam", (1.0, 0.72, 0.38), glow=7.0)
    H, D = 3.7, 120.0
    k = Kit()
    k.box((2.9, 0.25, D), (0, 1.45, -D / 2 + 4), brick).box((2.9, 0.25, D), (0, -1.45, -D / 2 + 4), brick).box((0.25, 2.9, D), (-1.45, 0, -D / 2 + 4), brick2).box((0.25, 2.9, D), (1.45, 0, -D / 2 + 4), brick2)
    for x in (-1.22, 1.22):
        k.box((0.05, 0.09, D), (x, 0, -D / 2 + 4), iron)
    for i in range(int(D / H)):
        z = 2 - H * i
        k.box((2.66, 0.10, 0.18), (0, 1.28, z), iron, 0.01).box((1.15, 0.05, 2.15), (0, 1.30, z + 1.25), iron, 0.01).box((0.012, 0.012, 2.05), (0, 1.268, z + 1.25), seam).box((1.10, 0.012, 0.014), (0, 1.268, z + 0.20), seam)
    k.ob("shaft75")
    q, root = Kit(), props.empty("fall_car")
    q.box((2.1, 1.9, 0.10), (0, 0, 2.45), iron, 0.01).box((2.2, 0.20, 0.24), (0, 0, 2.72), iron, 0.01).box((0.5, 0.42, 0.04), (0.55, -0.55, 2.52), iron, 0.005).box((2.0, 1.8, 2.4), (0, 0, 1.2), grain("deco_skin", (0.16, 0.10, 0.06), (0.30, 0.19, 0.11), scale=8, rough=0.45), 0.02)
    q.tube([(0.2, -0.3, 2.5), (0.2, -0.3, 2.66)], 0.03, iron).ball((0.2, -0.3, 2.72), 0.075, col("roof_bulb", (1.0, 0.78, 0.46), glow=30.0), 16)
    q.ob("fall_car_body", root)
    S.move(root, lambda g: Vector((0, 0, car_z(g))))
    for z, w in ((3.6, 150.0), (1.0, 30.0)):
        li = R.area((0.2, -0.3, z), (0.2, 1.4, z + 2.0), w, (1.0, 0.76, 0.46), 0.9)
        li.parent, li.visible_camera, li.visible_glossy = root, False, False
    for i in range(5):
        EP.rope(f"loose{i}", [(-0.16 + 0.08 * i, 0.03, 4), (-0.15 + 0.08 * i, 0.05 * math.sin(i), -2.0 - 0.7 * i)], 0.013, n=120)


def esb_rescue(S):
    """Dưới hầm: lính cứu hộ nắm tay Betty Lou Oliver (chỉ thấy lưng và vai cô), nhẹ người."""
    f_and, z0 = S.f("C12", "and"), 0.0
    clasp = Vector((-0.02, -0.06, 1.06))
    S.track("clasp", lambda _g: clasp)
    m = moves.stand("waiting", seed=12, at=(-0.46, -0.02, z0), yaw=82.0)
    m = m.but("R", **moves.hand_on(lambda _g: clasp + Vector((-0.018, 0, -0.006)), "R", had=(-0.18, -1, -0.05), hap=(0.55, 0, 0.85), root=m["root"], body=m.pose, curl=0.75))
    S.person("rescuer", base=m["base"], drive=m["drive"], root=m["root"], keys=[
        (f_and - 4, {**moves.mood("focus", 0.8), "look": (0.10, -0.06, 1.30)}, 6),
        (f_and + 14, {**moves.mood("relief", 0.95), "look": (0.46, 0.04, 1.52)}, 10),
    ], look=K.RESCUER_1945, seed=12)
    b = moves.stand("relaxed", seed=5, at=(0.44, 0.06, z0), yaw=-84.0)
    b = b.but("R", **moves.hand_on(lambda _g: clasp + Vector((0.020, 0, 0.012)), "R", had=(-0.18, -1, -0.10), hap=(0.30, 0, -0.95), root=b["root"], body=b.pose, curl=0.6))
    S.person("betty", base=b["base"], drive=b["drive"], root=b["root"], keys=[(f_and - 4, {**moves.mood("calm"), "look": (-0.46, -0.02, 1.60)}, 6)], look=K.BETTY_BACK, seed=5)
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.25)
    S.sky((0.022, 0.026, 0.034), 1.0)
    brick = places.tiles("cellar_brick", (0.20, 0.110, 0.080), (0.090, 0.080, 0.070), (0.21, 0.068), 0.9, turn=(math.pi / 2, 0, math.pi / 2))
    brick2 = places.tiles("cellar_brick2", (0.20, 0.110, 0.080), (0.090, 0.080, 0.070), (0.21, 0.068), 0.9, turn=(math.pi / 2, 0, 0))
    iron = grain("cellar_iron", (0.07, 0.07, 0.073), (0.16, 0.155, 0.15), scale=12, bump=0.3, dist=0.002, rough=0.5, metal=0.85)
    k = Kit().box((0.25, 6, 3.4), (-2.3, 0, 1.7), brick).box((6, 0.25, 3.4), (0, 2.0, 1.7), brick2).box((6, 6, 0.1), (0, 0, -0.05), grain("cellar_floor", (0.08, 0.078, 0.075), (0.17, 0.165, 0.155), scale=5, bump=0.4, dist=0.006, rough=0.8))
    for x, zt in ((-2.05, 2.6), (-2.02, 2.85)):                                    # ống nước, thang sắt cứu hộ
        k.tube([(x, -3, zt), (x, 3, zt)], 0.055, iron, n=14)
    for y in (0.75, 1.15):
        k.tube([(-2.1, y, 0), (-1.75, y, 3.4)], 0.022, iron, n=10)
    for i in range(10):
        a = 0.3 + 0.3 * i
        k.tube([(-2.1 + 0.35 * a / 3.4, 0.75, a), (-2.1 + 0.35 * a / 3.4, 1.15, a)], 0.014, iron, n=8)
    k.ob("cellar")
    lamp = Kit().lathe([(0.0, 0.10), (0.02, 0.10), (0.11, 0.0), (0.105, 0.0), (0.0, 0.085)], iron, n=26).ball((0, 0, 0.02), 0.032, col("cellar_bulb", (1.0, 0.80, 0.50), glow=40.0), 16).tube([(0, 0, 0.10), (0, 0, 1.4)], 0.004, iron, n=6).ob("cellar_lamp")
    S.move(lamp, lambda g: Matrix.Translation((-1.25, 0.75, 2.25)) @ Matrix.Rotation(0.05 * math.sin(g * 0.10), 4, "Y"))
    R.area((0.30, -1.30, 2.05), (-0.45, 0.0, 1.45), 26.0, (1.0, 0.84, 0.60), 0.8).visible_camera = False
    R.area((-1.5, 1.2, 2.2), (-0.1, 0.0, 1.35), 30.0, (1.0, 0.74, 0.44), 0.5).visible_camera = False
    R.area((1.6, 1.3, 2.3), (0.4, 0.0, 1.5), 26.0, (0.55, 0.72, 1.0), 0.9).visible_camera = False


# ================================================================ C13
def esb_cushion(S):
    f0 = S.f("C13", 0)
    f_pile = S.f("C13", "pile")

    places.begin(S, far=90.0, exposure=0.25)
    S.sky((0.035, 0.040, 0.052), 1.0)

    def car_z(g):
        if g < f_pile:
            return -6.0 - 7.2 * K.sm((g - f0) / (f_pile - f0))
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

    wood = grain("deco_car_cut", (0.20, 0.12, 0.07), (0.36, 0.23, 0.13), scale=8, axis=(4, 4, 0.6), rough=0.42, coat=0.25)
    ck = Kit().box((2.0, 1.8, 2.30), (0, 0, 1.25), wood, 0.03)
    for x in (-1.02, 1.02):                                                        # khung thép treo, dầm đáy, tấm guốc trượt
        ck.box((0.07, 0.16, 2.75), (x, 0, 1.22), steel, 0.006)
        for z in (-0.02, 2.5):
            ck.box((0.12, 0.22, 0.20), (x, 0, z), steel, 0.01)
    for y in (-0.62, 0, 0.62):
        ck.box((2.12, 0.09, 0.16), (0, y, 0.02), steel, 0.006)
    for z in (0.55, 1.25, 1.95):
        ck.box((2.04, 1.84, 0.035), (0, 0, z), col("deco_trim_cut", (0.46, 0.33, 0.13), rough=0.3, metal=1.0), 0.004)
    car = ck.ob("esb_cut_car")
    S.move(car, lambda g: Vector((0.0, 0.0, car_z(g))))
    EP.cushion(S, car_z, -17.33)
    # đống cáp thép đứt cuộn chồng lên nhau dưới đáy giếng, lún xuống khi bị đè
    rnd, coils = R.rng(13), []
    for c in range(7):
        r0, x0, y0, lean = rnd.uniform(0.42, 0.78), rnd.uniform(-0.16, 0.16), rnd.uniform(-0.14, 0.14), rnd.uniform(0, math.tau)
        pts = [((r0 + 0.07 * math.sin(2.3 * a + c)) * math.cos(a) + x0, (r0 * 0.9 + 0.06 * math.cos(1.7 * a + c)) * math.sin(a) + y0, -17.30 + 0.17 * c + 0.10 * a / math.tau + (0.10 + 0.03 * c) * math.sin(a + lean) + 0.03 * math.sin(3 * a)) for a in np.linspace(0, math.tau * rnd.uniform(1.6, 2.6), 90)]
        coils.append(EP.rope(f"pile{c}", pts, 0.017, wires=5, n=520))
    press = lambda g: 1.0 - 0.45 * K.sm((g - f_pile - 8) / 42.0)   # noqa: E731
    for ob in coils:
        S.move(ob, lambda g: Matrix.Translation((0, 0, -17.33)) @ Matrix.Diagonal((1.0 + 0.10 * (1 - press(g)), 1.0 + 0.10 * (1 - press(g)), press(g), 1.0)) @ Matrix.Translation((0, 0, 17.33)), scale=True)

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
    # Thick hemp rope parting at z = 8.22 on "cut"
    r_low = EP.rope("rope_lower", [(0, 7.5, 7.70), (0, 7.5, 8.22)], 0.030, strands=3, wires=8, pitch=0.16, mat=rope_m, n=90)
    r_top = EP.rope("rope_upper", [(0, 7.5, 8.22), (0, 7.5, 10.35)], 0.030, strands=3, wires=8, pitch=0.16, mat=rope_m, n=260)
    S.move(r_low, lambda g: Vector((0, 0, -0.06 * K.sm((g - f_cut) / 6.0))))
    S.move(r_top, lambda g: Vector((0, 0, 0.14 * K.sm((g - f_cut) / 6.0))))

    # Axe blade swinging across rope at f_rope -> f_cut (beveled forged head + tapered wooden haft)
    axe = EP.axe()
    chop = lambda g: K.sm((g - f_cut + 8) / 8.0)   # noqa: E731
    S.move(axe, lambda g: Matrix.Translation((-0.62 + 0.50 * chop(g), 7.5, 8.20 + 0.16 * (1 - chop(g)))) @ Matrix.Rotation(math.radians(-62 + 68 * chop(g)), 4, "Y"))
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
