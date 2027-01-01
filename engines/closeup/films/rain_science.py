"""Các sân khấu khoa học của phim rain: C05 (quỹ đạo sao), C06 (Thames 1729), C08 (MythBusters), C09-C10 (hai nhà khí tượng)."""
import math

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from rain_kit import (
    BRADLEY,
    FPS,
    TESTER_A,
    TESTER_B,
    WEATHER_A,
    WEATHER_B,
    calm,
    hanger,
    hollow,
    mix_val,
    ramp,
    slanted_rain,
    street_setup,
)


# ================================================================ C05: ánh sao rơi thẳng, Trái Đất lao ngang nên tia sáng thành ra xiên · ống kính phải nghiêng theo
def c05(S):
    f0, f_fly = S.f("C05", 0), S.f("C05", "flies")
    pos = lambda g: Vector((-3.2 + 0.034 * (g - f0) + 0.030 * max(0.0, g - f_fly), 0.0, 0.0))  # noqa: E731
    S.track("earth", pos)
    if S.ghost:
        return
    places.begin(S, far=400.0, exposure=0.2)
    S.near, S.sun_dir = 0.02, (-112, 14)
    places.dome(S, sun=(0, 5), stops=[(0.0, (0, 0, 0)), (1.0, (0, 0, 0))], air=(0, 0, 0), sunny=(0, 0, 0), stars=0.6)
    turn = Q.empty("earth_way")
    ob = places._globe(S, 1.0, (0, 0, 0), 0.05)
    ob.parent = bpy.data.objects["planet_air"].parent = turn
    S.move(turn, lambda g: Matrix.Translation(pos(g)))
    places.sunlight((-112, 14), 5.0, (1.0, 0.97, 0.92), 0.5)
    places.soft((2.0, -3.5, -2.6), (0, 0, 0), 30, (0.45, 0.62, 1.0), 3.0)
    m = Q.col("star_ray", (0.80, 0.90, 1.0), glow=1.3, alpha=0.55)                 # từng gói sáng rơi thẳng xuống, thưa và mảnh
    rn = np.random.default_rng(31)
    for i in range(26):
        x, y, ph, ln = rn.uniform(-4.6, 6.0), rn.uniform(-1.3, 2.6), rn.uniform(0, 1), rn.uniform(0.5, 1.1)
        q = Q.Kit().tube([(0, 0, -ln / 2), (0, 0, 0), (0, 0, ln / 2)], 1.0, m, n=6, radii=[0.0045, 0.0045, 0.0008]).ob(f"ray_{i}")
        q.visible_shadow = False

        def fall(g, x=x, y=y, ph=ph):
            z = 3.4 - 6.8 * ((ph + (g - f0) * 0.016) % 1.0)
            return Matrix.Translation((x, y, z)) @ Matrix.Scale(0.0001 if math.hypot(x - pos(g).x, y, z) < 1.12 or (z < 0 and math.hypot(x - pos(g).x, y) < 1.0) else 1.0, 4)
        S.move(q, fall, scale=True)


def c05_scope(S):
    """Đồi cỏ đêm: kính thiên văn đồng phải nghiêng một chút về hướng Trái Đất bay thì mới bắt được ánh sao."""
    f_lean = S.f("C05", "lean")
    S.track("scope", lambda _g: Vector((0.0, 0.0, 1.45)))
    if S.ghost:
        return
    places.begin(S, far=400.0, exposure=1.15)
    places.dome(S, sun=(-60, 3), stops=[(0.0, (0.060, 0.075, 0.130)), (0.18, (0.018, 0.026, 0.060)), (1.0, (0.004, 0.007, 0.022))], air=(0.05, 0.07, 0.12), sunny=(0.10, 0.10, 0.14), stars=1.0)
    lawn = places.lawn_mat("hill_lawn", (0.018, 0.034, 0.012), (0.044, 0.070, 0.024))
    xs, ys = places.spread(6.0, 0.25, 90, 1.12), places.spread(6.0, 0.25, 90, 1.12)
    X, Y = np.meshgrid(xs, ys)
    places.field("hill", xs, ys, (places.fbm(X * 0.10, Y * 0.10, 5, 4) - 0.5) * 1.2 * np.clip(np.hypot(X, Y) / 8, 0, 1), lawn)
    places.grass(S, "tuft", (-4, 4, -3, 7), 46, 0.10, colors=((0.012, 0.026, 0.008), (0.040, 0.066, 0.020)))
    places.trees(S, "ridge", [(-16, 30, 0, 1.2), (-9, 36, 0, 1.1), (11, 33, 0, 1.3), (19, 28, 0, 1.0)], "oak", "summer", variants=2)
    brass, dark = Q.grain("sc_brass", (0.42, 0.25, 0.085), (0.74, 0.50, 0.20), scale=30, axis=(1, 1, 0.1), bump=0.06, dist=0.0006, rough=0.24, metal=1.0), Q.col("sc_dark", (0.030, 0.018, 0.012), rough=0.35, coat=0.5)
    oak = Q.grain("sc_oak", (0.13, 0.065, 0.030), (0.28, 0.150, 0.070), scale=16, axis=(3, 3, 0.3), bump=0.2, dist=0.001, rough=0.42, coat=0.3)
    k = Q.Kit()
    for a in (0.4, 2.5, 4.6):                                                      # chân gỗ ba càng
        foot = (0.52 * math.cos(a), 0.52 * math.sin(a), 0.0)
        k.tube([(0.05 * math.cos(a), 0.05 * math.sin(a), 1.22), foot], 1.0, oak, n=8, radii=[0.022, 0.016]).ball(foot, 0.018, brass, 10)
    k.lathe([(0.070, 1.20), (0.075, 1.225), (0.050, 1.25), (0.024, 1.28), (0.020, 1.40), (0, 1.40)], brass, n=30)
    for q in range(3):
        a = 0.4 + 2.1 * q
        k.tube([(0.30 * math.cos(a), 0.30 * math.sin(a), 0.62), (0, 0, 0.62)], 0.004, brass, n=6)
    k.ob("tripod")
    t = Q.Kit()                                                                    # ống kính: ba đoạn lồng nhau, loa che sương, thị kính
    t.lathe([(0.0, -0.60), (0.014, -0.60), (0.018, -0.575), (0.014, -0.55), (0.020, -0.535), (0.020, -0.42), (0.027, -0.415), (0.027, -0.40), (0.024, -0.395)], brass, n=36)
    t.lathe([(0.030, -0.40), (0.034, -0.395), (0.034, -0.12), (0.040, -0.115), (0.040, -0.095)], brass, n=36)
    t.lathe([(0.041, -0.10), (0.041, 0.52)], dark, n=40)
    for z in (-0.10, 0.02, 0.50):
        t.lathe([(0.041, z), (0.0455, z + 0.004), (0.0455, z + 0.018), (0.041, z + 0.022)], brass, n=40)
    t.lathe([(0.046, 0.52), (0.052, 0.53), (0.052, 0.66), (0.047, 0.66), (0.047, 0.54)], brass, n=40)
    t.lathe([(0, 0.605), (0.046, 0.598)], Q.col("sc_lens", (0.010, 0.018, 0.045), rough=0.03, coat=1.0), n=40)
    t.box((0.030, 0.030, 0.10), (0, 0, -0.02), brass, 0.004)
    tube = t.ob("tube")
    lean = lambda g: math.radians(4 + 17 * ramp((g - f_lean - 2) / 20.0))  # noqa: E731
    S.move(tube, lambda g: Matrix.Translation((0, 0, 1.45)) @ Matrix.Rotation(lean(g), 4, "Y"))
    star = Q.col("near_star", (0.86, 0.93, 1.0), glow=14.0)                          # vài sao sáng dịch theo cùng một phía
    rn = np.random.default_rng(12)
    q = Q.Kit()
    for _ in range(34):
        q.ball((rn.uniform(-9, 9), rn.uniform(20, 24), rn.uniform(4.0, 19.0)), rn.uniform(0.016, 0.044), star, 8)
    field = q.ob("stars_near")
    field.visible_shadow = False
    S.move(field, lambda g: Matrix.Translation((1.5 * ramp((g - f_lean) / 24.0), 0, 0)))
    for a, look, pw, c, sz in (((-1.6, -2.0, 2.4), (0, 0, 1.4), 44, (0.66, 0.80, 1.0), 1.2), ((1.8, 1.6, 2.2), (0, 0, 1.5), 34, (0.58, 0.74, 1.0), 1.0), ((1.2, -1.8, 0.8), (0, 0, 1.3), 16, (1.0, 0.72, 0.42), 0.5)):
        R.area(a, look, pw, c, sz).visible_camera = False


# ================================================================ C06: sông Thames 1729 — James Bradley chỉ quay sau lưng!
def c06(S):
    f0 = S.f("C06", 0)
    # Nhà thiên văn (không bao giờ quay mặt về máy!) đứng ở lan can tàu quay lưng về -y
    brad_m = moves.stand("relaxed", seed=7, at=(-0.15, -0.65, 0.32), yaw=180.0, size=1.0, look=(0.0, 4.0, 3.8), face="calm")
    S.person("bradley", look=BRADLEY, size=1.0, seed=7, **brad_m)
    if S.ghost:
        return
    places.begin(S, far=320.0, exposure=0.22)
    places.dome(S, sun=(-35, 6), stops=[(0.0, (0.20, 0.17, 0.24)), (0.25, (0.08, 0.10, 0.20)), (1.0, (0.02, 0.03, 0.08))],
                air=(0.14, 0.15, 0.24), sunny=(0.35, 0.26, 0.22), stars=0.85)
    water_m = Q.mat("thames_w", lambda n: R.solid(n, (0.02, 0.04, 0.065), rough=0.06, coat=1.0))
    wood = Q.grain("boat_oak", (0.16, 0.10, 0.06), (0.28, 0.18, 0.10), scale=12, axis=(6, 1, 1), bump=0.28, rough=0.72)
    sail = Q.grain("boat_sail", (0.36, 0.32, 0.25), (0.54, 0.49, 0.40), scale=26, axis=(1, 1, 0.2), bump=0.25, dist=0.003, rough=0.88)
    seam = Q.col("boat_seam", (0.24, 0.21, 0.16), rough=0.9)
    brick = Q.grain("shore_brick", (0.20, 0.14, 0.11), (0.30, 0.22, 0.17), scale=10, bump=0.3, rough=0.9)
    rope_m = Q.col("rope", (0.42, 0.32, 0.20), rough=0.9)

    wk = Q.Kit()
    wk.box((120, 120, 0.1), (0, 20, -0.05), water_m)
    # Bờ sông xa với nhà gạch & ống khói
    wk.box((90, 14, 2.2), (0, 28, 0.9), brick)
    for i in range(9):
        hx = -26 + 6.4 * i
        hh = 4.6 + 1.8 * (i % 3)
        wk.box((5.6, 4.8, hh), (hx, 25.0, 1.8 + hh / 2), brick)
        wk.box((0.68, 0.68, 2.1), (hx + 1.6, 25.2, 1.8 + hh + 0.9), brick)
        if i % 2 == 0:
            Q.steam(S, (hx + 1.6, 25.2, 1.8 + hh + 2.0), h=4.2, r=0.65, strength=0.45, name=f"chim_smoke_{i}")
    wk.ob("thames_env")

    # Thuyền buồm gỗ xoay nhẹ khi gió giữ nguyên
    boat = Q.empty("thames_boat")
    bk = Q.Kit()
    bk.box((2.4, 5.8, 0.52), (0, 0.6, 0.06), wood, 0.18)
    bk.box((2.2, 5.4, 0.08), (0, 0.6, 0.30), wood, 0.02)
    for sx in (-1.08, 1.08):
        bk.box((0.12, 5.2, 0.88), (sx, 0.6, 0.72), wood, 0.02)
    bk.tube([(0, 0.85, 0.3), (0, 0.85, 4.4)], 0.09, wood, n=12, radii=[1.0, 0.65])
    bk.box((2.15, 0.07, 0.07), (0, 0.82, 3.12), wood, 0.015)
    bk.box((2.15, 0.07, 0.07), (0, 0.82, 1.66), wood, 0.015)
    # Cánh buồm vải phồng gió cong tự nhiên (không phẳng như tấm ván)
    bk.grid([[(x, 0.78 - 0.28 * math.sin(math.pi * v) * math.cos(math.pi * x / 2.2), 1.68 + 1.44 * v) for x in np.linspace(-0.98, 0.98, 13)] for v in np.linspace(0, 1, 9)], sail)
    belly = lambda x, v: (x, 0.772 - 0.28 * math.sin(math.pi * v) * math.cos(math.pi * x / 2.2), 1.68 + 1.44 * v)  # noqa: E731
    for x in np.linspace(-0.98, 0.98, 7):                                          # đường may các khổ vải, hàng dây cuốn buồm
        bk.tube([belly(x, v) for v in np.linspace(0, 1, 12)], 0.0045, seam, n=5)
    for v in (0.33, 0.62):
        bk.tube([belly(x, v) for x in np.linspace(-0.98, 0.98, 16)], 0.004, seam, n=5)
        for x in np.linspace(-0.85, 0.85, 8):
            p = belly(x, v)
            bk.tube([p, (p[0] + 0.01, p[1] - 0.02, p[2] - 0.10)], 0.0035, rope_m, n=5)
    for sx in (-1.0, 1.0):
        bk.tube([(sx, 0.85, 1.15), (0, 0.85, 4.2)], 0.012, rope_m, n=5)
    bk.ob("thames_hull", boat)

    # Cờ nhỏ đỉnh cột buồm đổi hướng theo con thuyền
    flag = Q.Kit()
    flag.grid([[(0.72 * u, 0.03 * math.sin(u * 5.0), -0.16 + 0.32 * v) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 10)], Q.col("mast_flag", (0.76, 0.22, 0.18), rough=0.7))
    fob = flag.ob("mast_flag_ob", boat, (0, 0.85, 4.25))
    S.move(fob, lambda g: Matrix.Translation((0, 0.85, 4.25)) @ Matrix.Rotation(math.radians(mix_val(15.0, -58.0, ramp((g - f0 - 15) / 52.0))), 4, "Z"))
    S.move(boat, lambda g: Matrix.Translation((0, 0, 0.04 * math.sin(g * 0.14))) @ Matrix.Rotation(math.radians(mix_val(-8.0, 16.0, ramp((g - f0 - 12) / 60.0))), 4, "Z"))

    # Ánh trăng lạnh và đèn lồng ấm sau lưng Bradley
    moon = R.area((4.0, 8.0, 7.0), (0, 0, 1.4), 190, (0.64, 0.78, 1.0), 2.4)
    moon.visible_camera = False
    lant = R.area((-1.5, -1.5, 1.9), (-0.15, -0.65, 1.6), 26, (1.0, 0.74, 0.42), 0.8)
    lant.visible_camera = False


def c06_orbit(S):
    """Nhìn từ ngoài: Trái Đất đi trên quỹ đạo quanh Mặt Trời."""
    f_e = S.f("C06", "Earth")
    way = lambda g: math.radians(-42 + 0.55 * (g - f_e + 14))  # noqa: E731
    pos = lambda g: Vector((4.4 * math.cos(way(g)), 4.4 * math.sin(way(g)), 0.0))  # noqa: E731
    S.track("earth", pos)
    if S.ghost:
        return
    places.begin(S, far=400.0, exposure=0.1)
    S.near, S.sun_dir = 0.02, (-73, 0)
    places.dome(S, sun=(0, 5), stops=[(0.0, (0, 0, 0)), (1.0, (0, 0, 0))], air=(0, 0, 0), sunny=(0, 0, 0), stars=0.6)

    def fire(n):                                                                   # mặt Mặt Trời: hạt sôi, vết đen, rìa sẫm dần
        m, nt, p = R._nodes(n)
        v = R._coords(nt, (1, 1, 1))
        a, b = R._noise(nt, v, 9.0, 8, 0.7), R._noise(nt, v, 1.7, 4, 0.5)
        mix = nt.nodes.new("ShaderNodeMath")
        mix.operation, mix.inputs[1].default_value = "MULTIPLY_ADD", 0.72
        nt.links.new(a, mix.inputs[0])
        half = nt.nodes.new("ShaderNodeMath")
        half.operation, half.inputs[1].default_value = "MULTIPLY", 0.34
        nt.links.new(b, half.inputs[0])
        nt.links.new(half.outputs[0], mix.inputs[2])
        nt.links.new(R._ramp(nt, mix.outputs[0], [(0.36, (0.30, 0.030, 0.002)), (0.48, (0.95, 0.20, 0.015)), (0.60, (1.0, 0.46, 0.08)), (0.74, (1.0, 0.78, 0.34))]), p.inputs["Emission Color"])
        p.inputs["Base Color"].default_value = (0, 0, 0, 1)
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs[0].default_value = 0.30
        dim = nt.nodes.new("ShaderNodeMath")
        dim.operation, dim.inputs[1].default_value, dim.inputs[2].default_value = "MULTIPLY_ADD", -1.9, 3.0
        nt.links.new(lw.outputs["Facing"], dim.inputs[0])
        nt.links.new(dim.outputs[0], p.inputs["Emission Strength"])
        return m
    sun = Q.Kit().ball((0, 0, 0), 0.95, Q.mat("sun_fire", fire), 96).ob("sun")
    sun.visible_shadow = False
    S.move(sun, lambda g: Matrix.Rotation(g * 0.0022, 4, "Z"))
    li = bpy.data.lights.new(Q.tagged("sunlamp"), "POINT")
    li.energy, li.color, li.shadow_soft_size = 1500, (1.0, 0.94, 0.86), 0.9
    Q.put("sunlamp", li)
    turn = Q.empty("earth_way")
    ob = places._globe(S, 0.36, (0, 0, 0), 0.25)
    ob.parent = bpy.data.objects["planet_air"].parent = turn
    S.move(turn, lambda g: Matrix.Translation(pos(g)) @ Matrix.Rotation(math.radians(23.4), 4, "X"))
    Q.Kit().tube([(4.4 * math.cos(a), 4.4 * math.sin(a), 0) for a in np.linspace(0, math.tau, 220)], 0.0055, Q.col("orbit_line", (0.62, 0.74, 0.95), glow=0.55, alpha=0.7), n=6).ob("orbit").visible_shadow = False


def _hung(x, y, z):
    """Dáng treo: tay buông thẳng, đung đưa rất nhẹ quanh móc. z(g) = độ nâng của cả bộ đồ."""
    m = moves.stand("relaxed", seed=33, at=(x, y, 0.0), yaw=0.0)
    base = m["root"]
    m["root"] = lambda g: Matrix.Translation((x, y, z(g) + 1.50)) @ Matrix.Rotation(0.030 * math.sin(g * 0.07 + x * 3), 4, "Y") @ Matrix.Translation((-x, -y, -1.50)) @ base(g)
    return m


# ================================================================ C08: MythBusters — xưởng phun nước → mưa thật → cân treo
def c08(S):
    f0, f_chg = S.f("C08", 0), S.f("C08", "changed")
    # Hai người thử mặc đồ liền đỏ trùm mũ, CHỈ QUAY SAU LƯNG (không lộ mặt!)
    t_run = moves.run(2.8, frm=(-0.55, 0.2), to=(-0.55, 8.2), start=f0 - 5)
    t_walk = moves.walk(1.15, frm=(0.55, 0.2), to=(0.55, 4.6), start=f0 - 5)
    S.person("tester_a", look=TESTER_A, size=0.99, seed=31, **t_run)
    S.person("tester_b", look=TESTER_B, size=0.99, seed=32, **t_walk)
    for n, x, way in (("suit_r", 1.40, -1), ("suit_w", 2.30, 1)):                   # hai bộ đồ ướt treo hai đầu cân: bên nặng hơn trĩu xuống
        S.person(n, look=TESTER_A, seed=33, **_hung(x, 1.60, lambda g, way=way: 0.665 - way * 0.035 * ramp((g - f_chg + 4) / 16.0)))
    # Giá treo cân & bảng kẹp ở khu cân đồ (x=1.85, y=1.6)
    S.track("scale", lambda _g: Vector((1.85, 1.60, 1.62)))
    if S.ghost:
        return
    places.sports_hall(S, kind="warehouse", people=False)

    # Cân treo & hai bộ đồ đỏ thật có tay/ống quần treo bằng móc thép (trước "real": chạy nặng hơn; sau "changed": đi nặng hơn!)
    st = Q.col("sc_steel", (0.55, 0.56, 0.58), rough=0.28, metal=0.9)
    dial = Q.col("sc_dial", (0.94, 0.92, 0.88), rough=0.35)
    needle_m = Q.col("sc_red", (0.78, 0.12, 0.10), rough=0.4)
    tick_m = Q.col("sc_tick", (0.14, 0.14, 0.15), rough=0.5)
    sk = Q.Kit()
    sk.tube([(1.85, 1.60, 0.0), (1.85, 1.60, 2.25)], 0.032, st, n=10)
    sk.tube([(1.10, 1.60, 2.25), (2.60, 1.60, 2.25)], 0.025, st, n=10)
    sk.lathe([(0.16, -0.03), (0.16, 0.03), (0, 0.03)], dial, (1.85, 1.56, 1.92), "Y", 28)
    for j in range(9):
        a = math.radians(-120 + 30 * j)
        sk.box((0.008, 0.008, 0.024), (1.85 + 0.128 * math.sin(a), 1.525, 1.92 + 0.128 * math.cos(a)), tick_m, 0.0, (0, a, 0))
    sk.ob("scale_frame")

    for n in ("suit_r", "suit_w"):
        hollow(n, ("hoodie", "joggers"))
    hk = Q.Kit()
    for x in (1.40, 2.30):
        hanger(hk, (x, 1.60, 2.17), st)
    hk.ob("hangers")
    drops = Q.mat("drip_w", lambda n: R.solid(n, (0.80, 0.88, 0.94), rough=0.03, coat=1.0))
    for i in range(14):                                                            # nước nhỏ giọt từ gấu quần, tay áo
        x, ph = (1.40, 2.30)[i % 2] + (0.10, -0.10, 0.24, -0.24)[(i // 2) % 4], (i * 0.618) % 1.0
        ob = Q.Kit().ball((0, 0, 0), 0.0045, drops, 8, (0.8, 0.8, 1.5)).ob(f"drip_{i}")
        z0 = 0.72 if abs(x - round(x * 10) / 10) < 0.2 and (i // 2) % 4 < 2 else 1.42
        S.move(ob, lambda g, x=x, ph=ph, z0=z0: Matrix.Translation((x, 1.58, z0 - 4.9 * (((g / FPS * 1.5 + ph) % 1.0) / 1.5) ** 2 * 3.0)))

    # Kim đồng hồ cân quay từ trái sang phải khi đổi kết luận
    nd = Q.Kit().box((0.014, 0.012, 0.13), (0, -0.035, 0.06), needle_m, 0.002).ob("scale_needle")
    S.move(nd, lambda g: Matrix.Translation((1.85, 1.56, 1.92)) @ Matrix.Rotation(math.radians(mix_val(-38.0, 42.0, ramp((g - f_chg + 6) / 14.0))), 4, "Y"))


def c08_rain(S):
    """Mưa thật ngoài phố: người thử áo đỏ chạy rồi đi, nhìn từ sau lưng."""
    f_real = S.f("C08", "real")
    m = moves.run(2.9, frm=(-0.35, -1.6), to=(-0.35, 12.0), start=f_real - 30)
    S.person("tester_r", look=TESTER_A, size=0.99, seed=31, **m)
    S.track("tester", calm(lambda g: m["root"](g).translation))
    if S.ghost:
        return
    street_setup(S, weather="rain", time="evening", extras=False)
    R.area((0.8, -1.5, 2.8), (-0.3, 3.0, 1.0), 110, (1.0, 0.88, 0.72), 1.6).visible_camera = False


# ================================================================ C09: hai nhà khí tượng trong bộ nỉ xám (sau lưng, trùm mũ)
def c09(S):
    f_one = S.f("C09", "one")
    # Hai người quay lưng về máy (yaw=180 nhìn dọc đường +y) — không bao giờ lộ mặt!
    m_run = moves.run(3.5, frm=(-0.55, 0.0), to=(-0.55, 14.0), start=f_one - 4)
    m_walk = moves.walk(1.18, frm=(0.55, 0.0), to=(0.55, 5.2), start=f_one + 12)
    S.person("wm_run", look=WEATHER_A, size=0.98, seed=41, **m_run)
    S.person("wm_walk", look=WEATHER_B, size=0.99, seed=42, **m_walk)
    if S.ghost:
        return
    places.begin(S, far=380.0, exposure=0.22)
    places.dome(S, sun=(-20, 22), stops=[(0.0, (0.52, 0.56, 0.62)), (0.45, (0.36, 0.41, 0.48)), (1.0, (0.24, 0.29, 0.36))],
                air=(0.54, 0.58, 0.64), sunny=(0.68, 0.72, 0.78), clouds=0.8)
    grass = places.lawn_mat("wo_lawn", (0.04, 0.08, 0.02), (0.09, 0.14, 0.04))
    path = Q.grain("wo_path", (0.22, 0.22, 0.21), (0.34, 0.34, 0.32), scale=12, bump=0.2, rough=0.35, coat=0.5)
    brick = Q.grain("wo_brick", (0.30, 0.18, 0.14), (0.42, 0.26, 0.20), scale=8, bump=0.25, rough=0.85)
    white = Q.col("wo_white", (0.86, 0.87, 0.88), rough=0.55)
    steel = Q.col("wo_steel", (0.48, 0.50, 0.52), rough=0.3, metal=0.9)

    k = Q.Kit()
    k.box((120, 140, 0.1), (0, 30, -0.05), grass)
    k.box((2.4, 80, 0.06), (0, 26, -0.02), path)
    # Vạch xuất phát trắng
    k.box((2.3, 0.10, 0.01), (0, 0.0, 0.015), white)
    # Tòa nhà trạm khí tượng bên trái với cửa sổ sáng ấm
    k.box((7.5, 16.0, 5.2), (-6.8, 12.0, 2.6), brick, 0.04)
    for wy in (7.5, 11.5, 15.5):
        k.box((0.12, 1.8, 1.4), (-3.02, wy, 1.85), Q.col("wo_win", (1.0, 0.84, 0.56), glow=2.4))
    # Hộp đo thời tiết trắng (Stevenson screen) bên phải
    for sx in (-0.32, 0.32):
        for sy in (-0.28, 0.28):
            k.tube([(3.1 + sx, 4.6 + sy, 0.0), (3.1 + sx, 4.6 + sy, 1.1)], 0.03, white, n=6)
    k.box((0.88, 0.72, 0.68), (3.1, 4.6, 1.44), white, 0.02)
    k.box((0.98, 0.82, 0.08), (3.1, 4.6, 1.82), white, 0.015)
    # Cột máy đo gió
    k.tube([(3.8, 8.2, 0.0), (3.8, 8.2, 3.6)], 0.04, steel, n=10)
    k.ob("wo_env")
    # Cánh máy đo gió quay tít
    cups = Q.Kit()
    for i in range(3):
        a = i * math.tau / 3
        cups.tube([(0, 0, 0), (0.34 * math.cos(a), 0.34 * math.sin(a), 0)], 0.012, steel, n=6)
        cups.ball((0.36 * math.cos(a), 0.36 * math.sin(a), 0), 0.055, white, 10)
    cob = cups.ob("anemometer_cups")
    S.move(cob, lambda g: Matrix.Translation((3.8, 8.2, 3.62)) @ Matrix.Rotation(g * 0.28, 4, "Z"))

    places.trees(S, "wo_trees", [(-12, 28, 0, 1.2), (10, 26, 0, 1.1), (14, 38, 0, 1.3), (-4, 42, 0, 1.2)], "oak", "summer", variants=2)
    places.hills("wo_hills", grass, y=140, height=22, width=420, depth=120)
    slanted_rain(S, "c09_rain", box=(10, 18, 6), n=950, speed=9.8, vx_fn=0.8, vy_fn=0.0, center_fn=Vector((0, 7, 2.8)), r=0.0032, length=0.28, seed=47)
    places.soft((1.8, -4.5, 2.6), (0, 2.0, 1.2), 120, (0.86, 0.90, 0.96), 2.4)


# ================================================================ C10: vắt áo nỉ xám vào hai bình thuỷ tinh (4.5 vs 7.5 — ít hơn 40%!)
def c10(S):
    f0, f_forty = S.f("C10", 0), S.f("C10", "forty")
    xs = (-0.33, 0.33)                                                             # trái = người chạy, phải = người đi bộ
    for n, x, seed in (("sweat_r", xs[0], 41), ("sweat_w", xs[1], 42)):
        S.person(n, look=WEATHER_A, seed=seed, **_hung(x, 0.02, lambda _g: 0.47))
    S.track("jars", lambda _g: Vector((0.0, -0.04, 1.02)))
    if S.ghost:
        return
    for n in ("sweat_r", "sweat_w"):
        hollow(n, ("hoodie",))
    places.begin(S, far=60.0, exposure=0.12)
    S.sky((0.30, 0.36, 0.44), 0.55)
    wall, bench = Q.grain("laundry_wall", (0.30, 0.32, 0.32), (0.40, 0.42, 0.41), scale=6, bump=0.12, rough=0.78), Q.grain("laundry_oak", (0.20, 0.115, 0.055), (0.38, 0.24, 0.13), scale=12, axis=(0.25, 3, 3), bump=0.15, dist=0.001, rough=0.42, coat=0.25)
    steel, frame = Q.col("c10_bar", (0.52, 0.54, 0.56), rough=0.26, metal=1.0), Q.col("c10_frame", (0.62, 0.62, 0.60), rough=0.45)
    glass, ink = Q.clear_glass("jar_glass", (0.94, 0.98, 1.0)), Q.col("jar_tick", (0.70, 0.74, 0.78), rough=0.5)
    water = Q.mat("jar_water", lambda n: R.solid(n, (0.36, 0.60, 0.70), rough=0.04, coat=0.6))
    p = water.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value = 0.86, 1.333
    k = Q.Kit()
    k.box((3.2, 0.62, 0.05), (0, 0.05, 0.875), bench, 0.006).box((3.2, 0.03, 0.10), (0, -0.24, 0.80), bench, 0.004)
    k.tube([(-1.5, 0.02, 2.045), (1.5, 0.02, 2.045)], 0.013, steel, n=16)
    for sx in (-1, 1):                                                             # tường, khung cửa sổ mở ra trời mưa
        k.box((1.2, 0.12, 3.2), (sx * 1.50, 0.86, 1.5), wall).box((0.06, 0.09, 1.55), (sx * 0.88, 0.80, 1.80), frame, 0.006)
    k.box((1.82, 0.12, 1.05), (0, 0.86, 0.52), wall).box((1.82, 0.12, 0.7), (0, 0.86, 2.92), wall)
    for z in (1.05, 1.80, 2.56):
        k.box((1.80, 0.08, 0.050), (0, 0.80, z), frame, 0.006)
    k.box((0.045, 0.08, 1.5), (0, 0.80, 1.80), frame, 0.006).box((1.90, 0.20, 0.035), (0, 0.76, 1.03), frame, 0.006)
    k.ob("laundry_env")
    tile, grout = Q.grain("c10_tile", (0.40, 0.39, 0.36), (0.54, 0.52, 0.48), scale=5, bump=0.06, dist=0.001, rough=0.35, coat=0.2), Q.col("c10_grout", (0.24, 0.24, 0.23), rough=0.9)
    fl = Q.Kit().box((4.4, 5.0, 0.02), (0, -1.6, -0.014), grout)                   # sàn gạch và tủ gỗ dưới mặt bàn
    for ix in range(-5, 6):
        for iy in range(12):
            fl.box((0.392, 0.392, 0.012), (ix * 0.40, 0.60 - iy * 0.40, 0.0), tile, 0.004)
    fl.box((3.2, 0.03, 0.10), (0, 0.79, 0.05), frame, 0.004)
    for ix in range(4):
        fl.box((0.76, 0.03, 0.62), (-1.17 + ix * 0.78, -0.16, 0.43), bench, 0.006).box((0.16, 0.02, 0.014), (-1.17 + ix * 0.78, -0.187, 0.68), steel, 0.004)
    fl.box((3.14, 0.40, 0.10), (0, 0.08, 0.06), Q.col("c10_kick", (0.10, 0.10, 0.10), rough=0.7)).box((3.14, 0.40, 0.70), (0, 0.06, 0.46), wall)
    fl.ob("c10_floor")
    Q.Kit().box((14, 0.1, 7), (0, 9.0, 2.5), Q.col("c10_out", (0.20, 0.26, 0.31), glow=0.55)).ob("c10_out")
    places.trees(S, "c10_trees", [(-2.6, 7.0, -0.6, 0.55), (2.2, 6.6, -0.6, 0.6), (0.2, 8.0, -0.6, 0.6)], "oak", "summer", variants=1, leaves=7000)
    slanted_rain(S, "c10_rain", box=(4, 3, 4), n=420, speed=9.8, vx_fn=0.6, vy_fn=0.0, center_fn=Vector((0, 3.0, 2.0)), r=0.0022, length=0.24, seed=48)
    hk = Q.Kit()
    for x in xs:
        hanger(hk, (x, 0.02, 1.975), steel)
    hk.ob("hangers")
    for i, x in enumerate(xs):
        jk = Q.Kit()                                                               # ống đong: đế, thân, miệng loe
        jk.lathe([(0, 0), (0.098, 0.0), (0.100, 0.006), (0.090, 0.014), (0.080, 0.020), (0.080, 0.275), (0.086, 0.288), (0.083, 0.289), (0.0765, 0.276), (0.0765, 0.022), (0, 0.020)], glass, n=56)
        for lv in range(1, 21):
            w = 0.6 if lv % 5 == 0 else 0.34
            jk.tube([(0.0806 * math.cos(a), 0.0806 * math.sin(a), 0.020 + lv * 0.0118) for a in np.linspace(-math.pi / 2, -math.pi / 2 + w, 8)], 0.0008, ink, n=5)
        jk.ob(f"jar_{i}", None, (x, -0.02, 0.90))
        top = 0.236 if i else 0.236 * 0.6                                          # người chạy ngấm ít hơn đúng 40%
        wk = Q.Kit().lathe([(0, 0), (0.0758, 0.0), (0.0758, 1.0), (0.074, 1.0), (0, 1.0)], water, n=48).ob(f"jar_water_{i}")
        rise = lambda g, top=top: max(0.004, top * ramp((g - f0 + 20) / max(1, f_forty + 6 - f0 + 20)))  # noqa: E731
        S.move(wk, lambda g, x=x, rise=rise: Matrix.Translation((x, -0.02, 0.921)) @ Matrix.Diagonal((1.0, 1.0, rise(g), 1.0)), scale=True)
        for d in range(9):                                                         # nước từ gấu áo rơi vào ống đong
            ph, dx, dy = (d * 0.618 + i * 0.3) % 1.0, 0.045 * math.sin(d * 2.4), 0.035 * math.cos(d * 1.7)
            ob = Q.Kit().ball((0, 0, 0), 0.0042, water, 10, (0.8, 0.8, 1.5)).ob(f"drip_{i}_{d}")

            def fall(g, x=x, ph=ph, dx=dx, dy=dy, rise=rise):
                u = (g / FPS * 1.6 + ph) % 1.0
                z = 1.335 - 4.9 * (u / 1.6) ** 2 * 1.9
                low = 0.921 + rise(g)
                return Matrix.Translation((x + dx, -0.02 + dy, max(z, low))) @ Matrix.Scale(1.0 if z > low and g < f_forty + 26 + 20 * ph else 0.0001, 4)
            S.move(ob, fall, scale=True)
    for a, look, pw, c, sz in (((-1.3, -1.5, 2.1), (0, 0, 1.3), 44, (1.0, 0.88, 0.74), 1.1), ((1.4, -1.2, 1.5), (0, 0, 1.1), 16, (0.78, 0.88, 1.0), 0.9), ((0.0, 0.62, 1.7), (0, -0.4, 1.0), 26, (0.76, 0.88, 1.0), 1.2)):
        R.area(a, look, pw, c, sz).visible_camera = False
