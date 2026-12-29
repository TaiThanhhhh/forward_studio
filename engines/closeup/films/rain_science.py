"""Các sân khấu khoa học của phim rain: C05 (quỹ đạo sao), C06 (Thames 1729), C08 (MythBusters), C09-C10 (hai nhà khí tượng)."""
import math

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
    clamp,
    mix_val,
    ramp,
    slanted_rain,
)


# ================================================================ C05: quang sai ánh sao trên quỹ đạo Trái Đất
def c05(S):
    f0, f_lean = S.f("C05", 0), S.f("C05", "lean")

    def ship_pos(g):
        u = clamp((g - f0) / max(1, f_lean - f0))
        return Vector((mix_val(-2.8, 2.8, u), 0.0, 0.25 * math.sin(u * math.pi)))
    S.track("ship", ship_pos)
    if S.ghost:
        return
    # Nửa đầu: quỹ đạo Trái Đất với các sợi sáng sao nghiêng theo hướng bay
    places.orbit(S, sun=(-62, 18), night=0.95, spin=0.012, planet=True)
    beam_mat = Q.col("star_thread", (0.86, 0.93, 1.0), glow=3.8, alpha=0.68)
    bk = Q.Kit()
    rn = np.random.default_rng(31)
    for _ in range(95):
        x = rn.uniform(-6.5, 6.5)
        y = rn.uniform(-3.0, 9.0)
        z = rn.uniform(-1.5, 5.5)
        bk.tube([(x, y, z + 3.2), (x, y, z - 3.2)], 0.0048, beam_mat, n=5)
    beams = bk.ob("star_threads")
    beams.visible_shadow = False

    def beam_xf(g):
        if g >= f_lean - 1:
            return Matrix.Translation((0, 0, 80.0))
        u = clamp((g - f0) / max(1, f_lean - f0))
        # Góc nghiêng tăng dần khi "Earth flies along"
        tilt = math.radians(mix_val(0.0, 26.0, ramp(u)))
        return Matrix.Translation((0, 0, -((g / FPS * 2.2) % 2.4))) @ Matrix.Rotation(-tilt, 4, "Y")
    S.move(beams, beam_xf)

    # Bến sông London ban đêm xa ở phía dưới (phục vụ cắt cuối xuống mặt nước)
    rk = Q.Kit()
    water = Q.col("c05_water", (0.015, 0.032, 0.065), rough=0.05, coat=1.0)
    bank = Q.grain("c05_bank", (0.09, 0.08, 0.07), (0.16, 0.14, 0.12), scale=8, rough=0.9)
    rk.box((48.0, 48.0, 0.1), (0, 6.0, -0.05), water)
    rk.box((16.0, 48.0, 1.1), (-11.0, 6.0, 0.45), bank)
    # Các dải gạch ven sông và đốm đèn vàng xa ở London 1729
    for i in range(6):
        rk.box((4.2, 4.6, 3.8 + 1.4 * (i % 3)), (-5.2, -2.0 + 7.2 * i, 2.2), bank)
        rk.box((0.25, 0.65, 0.90), (-3.05, -2.0 + 7.2 * i, 2.6), Q.col("c05_win", (1.0, 0.72, 0.36), glow=4.5))
    for i in range(28):
        a = i * 1.17
        rk.lathe([(0, 0.008), (0.045, 0.008), (0.045, 0.012), (0, 0.012)], Q.col("star_refl", (0.90, 0.95, 1.0), glow=10.0), (1.0 + 4.8 * math.sin(a), 1.0 + 14.0 * ((i * 7) % 11) / 10.0, 0.0), n=10)
    rob = rk.ob("c05_river")
    S.move(rob, lambda g: Matrix.Translation((0, 0, -40.0 if g < f_lean - 1 else 0.0)))


# ================================================================ C06: sông Thames 1729 — James Bradley chỉ quay sau lưng!
def c06(S):
    f0, f_circ = S.f("C06", 0), S.f("C06", "circles")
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
    sail = Q.col("boat_sail", (0.76, 0.72, 0.64), rough=0.85)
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
    for sx in (-1.0, 1.0):
        bk.tube([(sx, 0.85, 1.15), (0, 0.85, 4.2)], 0.012, rope_m, n=5)
    bk.ob("thames_hull", boat)

    # Cờ nhỏ đỉnh cột buồm đổi hướng theo con thuyền
    flag = Q.Kit()
    flag.grid([[(0.72 * u, 0.03 * math.sin(u * 5.0), -0.16 + 0.32 * v) for v in np.linspace(0, 1, 4)] for u in np.linspace(0, 1, 10)], Q.col("mast_flag", (0.76, 0.22, 0.18), rough=0.7))
    fob = flag.ob("mast_flag_ob", boat, (0, 0.85, 4.25))
    S.move(fob, lambda g: Matrix.Translation((0, 0.85, 4.25)) @ Matrix.Rotation(math.radians(mix_val(15.0, -58.0, ramp((g - f0 - 15) / 52.0))), 4, "Z"))
    S.move(boat, lambda g: Matrix.Translation((0, 0, 0.04 * math.sin(g * 0.14))) @ Matrix.Rotation(math.radians(mix_val(-8.0, 16.0, ramp((g - f0 - 12) / 60.0))), 4, "Z"))

    # Phản chiếu sao vẽ một vòng tròn nhỏ ngay trên mặt sông đen thoáng bên phải tàu
    st = Q.Kit().lathe([(0, 0.01), (0.16, 0.01), (0.16, 0.025), (0, 0.025)], Q.col("loop_star", (1.0, 0.96, 0.82), glow=24.0), n=16).ob("loop_star")
    st.visible_shadow = False
    S.move(st, lambda g: Matrix.Translation((2.05 + 0.48 * math.cos((g - f_circ) * 0.18), 4.4 + 0.48 * math.sin((g - f_circ) * 0.18), 0.02)))

    # Ánh trăng lạnh và đèn lồng ấm sau lưng Bradley
    moon = R.area((4.0, 8.0, 7.0), (0, 0, 1.4), 190, (0.64, 0.78, 1.0), 2.4)
    moon.visible_camera = False
    lant = R.area((-0.6, -1.6, 2.2), (0.0, 0.2, 1.2), 95, (1.0, 0.74, 0.42), 0.8)
    lant.visible_camera = False


# ================================================================ C08: MythBusters — xưởng phun nước → mưa thật → cân treo
def c08(S):
    f0, f_real, f_chg = S.f("C08", 0), S.f("C08", "real"), S.f("C08", "changed")
    # Hai người thử mặc đồ liền đỏ trùm mũ, CHỈ QUAY SAU LƯNG (không lộ mặt!)
    t_run = moves.run(2.8, frm=(-0.55, 0.2), to=(-0.55, 8.2), start=f0 - 5)
    t_walk = moves.walk(1.15, frm=(0.55, 0.2), to=(0.55, 4.6), start=f0 - 5)
    S.person("tester_a", look=TESTER_A, size=0.99, seed=31, **t_run)
    S.person("tester_b", look=TESTER_B, size=0.99, seed=32, **t_walk)
    # Giá treo cân & bảng kẹp ở khu cân đồ (x=1.85, y=1.6)
    S.track("scale", lambda _g: Vector((1.85, 1.60, 1.62)))
    if S.ghost:
        return
    places.sports_hall(S, kind="warehouse", people=False)

    # Sân mưa xám thật ngay sau cửa cuốn (che kín bức tường bê tông nhà xưởng!)
    yk = Q.Kit()
    yk.box((4.8, 0.08, 4.4), (5.5, 21.82, 2.2), Q.col("yard_sky", (0.32, 0.38, 0.46), glow=1.6))
    yk.box((4.8, 0.08, 1.15), (5.5, 21.76, 0.55), Q.col("yard_wet", (0.11, 0.12, 0.14), rough=0.14, coat=1.0))
    yk.ob("yard_backdrop")
    # Cửa cuốn mở ra sân mưa thật
    door_mat = Q.col("c08_door", (0.28, 0.30, 0.32), rough=0.45, metal=0.6)
    dk = Q.Kit()
    dk.box((4.8, 0.14, 4.4), (5.5, 21.55, 2.2), door_mat, 0.01)
    dob = dk.ob("roll_door")
    S.move(dob, lambda g: Matrix.Translation((0, 0, 3.8 * ramp((g - f_real + 8) / 28.0))))
    # Mưa ngoài cửa cuốn
    slanted_rain(S, "c08_yard_rain", box=(6.0, 5.0, 4.8), n=950, speed=9.8, vx_fn=2.4, vy_fn=0.0, center_fn=Vector((5.5, 19.6, 2.2)), r=0.0022, length=0.28, seed=41)

    # Cân treo & hai bộ đồ đỏ thật có tay/ống quần treo bằng móc thép (trước "real": chạy nặng hơn; sau "changed": đi nặng hơn!)
    st = Q.col("sc_steel", (0.55, 0.56, 0.58), rough=0.28, metal=0.9)
    dial = Q.col("sc_dial", (0.94, 0.92, 0.88), rough=0.35)
    needle_m = Q.col("sc_red", (0.78, 0.12, 0.10), rough=0.4)
    tick_m = Q.col("sc_tick", (0.14, 0.14, 0.15), rough=0.5)
    sk = Q.Kit()
    sk.tube([(1.85, 1.60, 0.0), (1.85, 1.60, 2.25)], 0.032, st, n=10)
    sk.tube([(1.30, 1.60, 2.25), (2.40, 1.60, 2.25)], 0.025, st, n=10)
    sk.lathe([(0.16, -0.03), (0.16, 0.03), (0, 0.03)], dial, (1.85, 1.56, 1.92), "Y", 28)
    for j in range(9):
        a = math.radians(-120 + 30 * j)
        sk.box((0.008, 0.008, 0.024), (1.85 + 0.128 * math.sin(a), 1.525, 1.92 + 0.128 * math.cos(a)), tick_m, 0.0, (0, a, 0))
    sk.ob("scale_frame")

    def _overall_mesh(name, col_c):
        om = Q.col(name, col_c, rough=0.35, coat=0.55)
        ok = Q.Kit()
        # Móc treo thép nối thẳng lên thanh ngang
        ok.tube([(0, 0, 0.12), (0, 0, 0.0), (-0.17, 0, -0.08), (0.17, 0, -0.08), (0, 0, 0.0)], 0.006, st, n=6)
        # Vai, thân, hai ống tay rũ xuống, hai ống quần
        ok.tube([(-0.14, 0, -0.09), (0.14, 0, -0.09)], 0.048, om, n=10)
        ok.box((0.26, 0.10, 0.34), (0, 0, -0.25), om, 0.035)
        for sx in (-1, 1):
            ok.tube([(sx * 0.14, 0, -0.10), (sx * 0.17, 0.01, -0.36)], 0.038, om, n=10)
            ok.tube([(sx * 0.068, 0, -0.40), (sx * 0.072, 0.01, -0.72)], 0.052, om, n=10)
        return ok.ob(name)

    suit_r = _overall_mesh("suit_hang_r", (0.56, 0.12, 0.10))
    suit_w = _overall_mesh("suit_hang_w", (0.44, 0.09, 0.08))
    S.move(suit_r, lambda g: Matrix.Translation((1.48, 1.60, mix_val(1.94, 2.08, ramp((g - f_chg + 6) / 14.0)))))
    S.move(suit_w, lambda g: Matrix.Translation((2.22, 1.60, mix_val(2.08, 1.92, ramp((g - f_chg + 6) / 14.0)))))

    # Kim đồng hồ cân quay từ trái sang phải khi đổi kết luận
    nd = Q.Kit().box((0.014, 0.012, 0.13), (0, -0.035, 0.06), needle_m, 0.002).ob("scale_needle")
    S.move(nd, lambda g: Matrix.Translation((1.85, 1.56, 1.92)) @ Matrix.Rotation(math.radians(mix_val(-38.0, 42.0, ramp((g - f_chg + 6) / 14.0))), 4, "Y"))

    # Bảng kẹp giấy cạnh cân
    cb = Q.Kit()
    cb.box((0.24, 0.018, 0.32), (1.42, 1.15, 1.38), Q.grain("clip_wood", (0.34, 0.22, 0.12), (0.48, 0.34, 0.20), scale=12), 0.005)
    cb.box((0.20, 0.006, 0.26), (1.42, 1.135, 1.37), Q.col("clip_paper", (0.94, 0.92, 0.88), rough=0.85))
    cb.ob("clipboard")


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
    if S.ghost:
        return
    places.begin(S, far=40.0, exposure=0.28)
    S.sky((0.55, 0.62, 0.72), 1.1)

    wall = Q.grain("laundry_wall", (0.76, 0.75, 0.72), (0.84, 0.83, 0.80), scale=6, rough=0.72)
    bench = Q.grain("laundry_oak", (0.42, 0.28, 0.16), (0.54, 0.38, 0.24), scale=12, rough=0.42)
    cotton = Q.grain("grey_cotton", (0.14, 0.15, 0.17), (0.22, 0.23, 0.25), scale=34, bump=0.45, rough=0.68)
    steel_bar = Q.col("c10_bar", (0.52, 0.54, 0.56), rough=0.28, metal=0.9)
    glass = Q.clear_glass("jar_glass", (0.94, 0.98, 1.0))
    water = Q.col("jar_water", (0.24, 0.58, 0.82), rough=0.05, coat=1.0, alpha=0.84)

    k = Q.Kit()
    # Bàn gỗ, thanh phơi inox trên cao và vách sau có cửa sổ sáng mưa rơi
    k.box((2.4, 0.9, 0.06), (0, 0, 0.87), bench, 0.01)
    k.tube([(-0.65, 0.0, 1.32), (0.65, 0.0, 1.32)], 0.012, steel_bar, n=10)
    k.box((0.9, 0.9, 2.2), (-1.15, 0.45, 1.4), wall)
    k.box((0.9, 0.9, 2.2), (1.15, 0.45, 1.4), wall)
    k.box((1.4, 0.08, 1.6), (0, 0.65, 1.75), Q.col("c10_win", (0.80, 0.86, 0.94), glow=2.4))
    k.box((1.4, 0.10, 0.045), (0, 0.62, 1.75), Q.col("win_bar", (0.22, 0.23, 0.24), rough=0.4))
    k.box((0.045, 0.10, 1.6), (0, 0.62, 1.75), Q.col("win_bar", (0.22, 0.23, 0.24), rough=0.4))
    k.ob("laundry_env")

    # Hai bình thuỷ tinh giống hệt nhau: bên trái = RUNNER (4.5), bên phải = WALKER (7.5)
    jar_xs = (-0.115, 0.115)
    jars = []
    for i, _x in enumerate(jar_xs):
        jk = Q.Kit()
        jk.lathe([(0, 0.0), (0.062, 0.0), (0.066, 0.01), (0.066, 0.21), (0.062, 0.22), (0.059, 0.22), (0.059, 0.012), (0, 0.012)], glass, n=32)
        job = jk.ob(f"jar_{i}")
        jars.append(job)
        # Vạch mực mảnh mặt trước bình (không chữ!)
        mk = Q.Kit()
        for lv in range(1, 8):
            mk.box((0.022, 0.003, 0.0028), (0.0, -0.067, 0.016 + lv * 0.024), Q.col("jar_tick", (0.12, 0.14, 0.18), rough=0.5))
        mk.ob(f"jar_ticks_{i}", job)

        # Cột nước xanh trong rõ đúng tỷ lệ 4.5 (trái) so với 7.5 (phải) -> runner ít hơn đúng 40%!
        wk = Q.Kit()
        wk.lathe([(0, 0.0), (0.056, 0.0), (0.056, 1.0), (0, 1.0)], water, n=28)
        wob = wk.ob(f"jar_water_{i}", job, (0, 0, 0.014))
        target_h = 0.104 if i == 0 else 0.174
        S.move(wob, lambda g, th=target_h: Matrix.Translation((0, 0, 0.014)) @ Matrix.Diagonal((1.0, 1.0, max(0.005, th * ramp((g - f0) / max(1, f_forty - f0))), 1.0)), scale=True)

    # Sau "forty", bình phải đầy hơn trượt nhẹ sang bên nhấn mạnh chênh lệch
    S.move(jars[0], lambda _g: Matrix.Translation((jar_xs[0], 0.0, 0.90)))
    S.move(jars[1], lambda g: Matrix.Translation((jar_xs[1] + 0.048 * ramp((g - f_forty - 6) / 18.0), 0.0, 0.90)))

    # Hai áo nỉ xám ướt sẫm treo gập vắt lên thanh inox phía trên nhỏ giọt xuống hai bình
    for i, x in enumerate(jar_xs):
        cl = Q.Kit()
        cl.tube([(0, 0, 0.08), (-0.04, 0.01, -0.02), (0.04, -0.01, -0.02), (0, 0, 0.08)], 0.030, cotton, n=12, radii=[0.85, 1.15, 1.15, 0.85])
        cl.box((0.09, 0.06, 0.14), (0, 0, -0.05), cotton, 0.024)
        cob = cl.ob(f"wring_cloth_{i}")
        S.move(cob, lambda g, x=x, i=i: Matrix.Translation((x, 0, 1.25 - 0.006 * math.sin(g * 0.45 + i))) @ Matrix.Rotation(0.10 * math.sin(g * 0.35 + i), 4, "Y"))
        # Dòng nước chảy mảnh (tắt dần sau "forty")
        stk = Q.Kit().tube([(0, 0, 0.0), (0, 0, -0.22)], 0.0042 if i == 1 else 0.0028, water, n=8).ob(f"drip_stream_{i}")
        S.move(stk, lambda g, x=x: Matrix.Translation((x, 0, 1.18)) @ Matrix.Diagonal((1.0, 1.0, max(0.01, 1.0 - ramp((g - f_forty) / 12.0)), 1.0)), scale=True)

    # Hai đèn mềm tạo bóng lung linh qua bình nước
    key = R.area((-0.6, -0.7, 1.5), (0, 0, 1.0), 42, (1.0, 0.92, 0.82), 0.8)
    key.visible_camera = False
    rim = R.area((0.3, 0.9, 1.6), (0, 0, 1.0), 65, (0.76, 0.88, 1.0), 1.0)
    rim.visible_camera = False
