"""Hai sân khấu ngoài thế giới rộng của phim phone: battery_lab (C09) và mars_night (C10)."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from phone_kit import TECH, TECH_SIZE, emit_mat, frost_mat, hand_matrix, pouch_cell, s5


def _mini_carousel(name, at=(0, 0, 0), color=(0.90, 0.24, 0.18), S=None, spin_fn=None):
    """Đu quay đồ chơi mini nối dây với viên pin để so sánh rõ rệt pin lạnh vs pin ấm."""
    k = Q.Kit()
    base = Q.col(f"{name}_base", (0.16, 0.17, 0.20), rough=0.35, metal=0.45)
    pole = Q.col(f"{name}_pole", (0.72, 0.74, 0.78), rough=0.20, metal=0.95)
    top_m = Q.col(f"{name}_top", color, rough=0.30, coat=0.6)
    stripe = Q.col(f"{name}_str", (0.92, 0.90, 0.84), rough=0.35)
    k.lathe([(0, 0), (0.088, 0), (0.082, 0.025), (0.048, 0.032), (0, 0.032)], base, n=26)
    root = Q.empty(name, at)
    k.ob(f"{name}_base_ob", root)

    kr = Q.Kit()
    kr.lathe([(0.008, 0.030), (0.008, 0.220), (0, 0.232)], pole, n=12)
    kr.lathe([(0, 0.215), (0.125, 0.168), (0.118, 0.160), (0, 0.180)], top_m, n=24)
    for i in range(6):
        a = i * math.tau / 6.0
        px, py = 0.095 * math.cos(a), 0.095 * math.sin(a)
        kr.tube([(px, py, 0.068), (px, py, 0.172)], 0.004, pole, n=6)
        kr.ball((px, py, 0.092), 0.017, stripe if i % 2 else top_m, 10, (1.25, 0.75, 0.9))
    rotor = kr.ob(f"{name}_rotor", root)
    if S is not None and spin_fn is not None:
        S.move(rotor, lambda g: Matrix.Translation(at) @ Matrix.Rotation(spin_fn(g), 4, "Z"))
        rotor.parent = None
    return root


# ================================================================ C09: Phòng thí nghiệm pin — pin 0°F chỉ chạy được nửa vòng
def battery_lab(S):
    f0, f_half = S.f("C09", 0), S.f("C09", "half")
    places.sport_lab(S, time="evening", treadmill=None, bed=False, plates=False, people=False)
    # Đặt bàn thí nghiệm ở giữa phòng (y = 0.55) với tủ đông cửa kính bên trái và bệ ấm bên phải
    bx, by, bz = 0.0, 0.45, 0.86

    # Kỹ thuật viên đứng sau bàn, hơi chếch phải phía sau để không che mất hai đu quay so sánh
    tech_m = moves.stand("relaxed", seed=41, at=(0.0, 1.22, 0.0), yaw=0.0, size=TECH_SIZE, look=(0.0, 0.45, 1.02), face="focus")
    reach = tech_m.but("R", **moves.hand_on(
        lambda g: Vector((-0.36, 0.52, 0.96)),
        "R", root=tech_m["root"], had=(-0.2, -0.92, -0.15), hap=(0.0, 0.1, -0.98),
        curl=0.55, down=(0.2, -0.85, -0.45), out=0.45, body=tech_m.pose,
    ))
    set_in = moves.blend(reach, tech_m, f_half - 34, f_half - 16)
    S.person("tech", look=TECH, size=TECH_SIZE, seed=41,
             keys=[
                 (f0, {**moves.mood("focus", 0.85), "look": (-0.36, 0.45, 0.96)}, 6),
                 (f_half, {**moves.mood("curious", 0.9), "look": (-0.28, 0.42, 0.98)}, 6),
             ], **set_in)

    S.track("freezer", lambda g: Vector((-0.36, 0.46, 1.04)))
    S.track("both", lambda g: Vector((0.0, 0.45, 0.98)))
    if S.ghost:
        return

    k = Q.Kit()
    bench_top = Q.grain("bl_top", (0.24, 0.25, 0.27), (0.36, 0.37, 0.40), scale=6.0, bump=0.1, rough=0.35, coat=0.4)
    leg_m = Q.col("bl_leg", (0.12, 0.13, 0.15), rough=0.4, metal=0.6)
    k.box((1.55, 0.72, 0.045), (bx, by, bz - 0.022), bench_top, 0.008)
    for sx in (-0.68, 0.68):
        for sy in (-0.28, 0.28):
            k.box((0.045, 0.045, bz - 0.04), (bx + sx, by + sy, (bz - 0.04) / 2), leg_m, 0.004)
    # Tủ đông mini cửa kính phát ánh xanh lạnh dịu bên trái bàn (không bị cháy sáng)
    fr_body = Q.col("bl_fr_body", (0.62, 0.68, 0.74), rough=0.32, metal=0.35)
    fr_glow = emit_mat("bl_fr_led", (0.20, 0.64, 1.0), 1.8)
    glass = Q.clear_glass("bl_fr_glass", (0.82, 0.92, 1.0))
    fx = -0.36
    k.box((0.60, 0.03, 0.48), (fx, by + 0.26, bz + 0.24), fr_body, 0.008)
    k.box((0.03, 0.52, 0.48), (fx - 0.285, by, bz + 0.24), fr_body, 0.008)
    k.box((0.03, 0.52, 0.48), (fx + 0.285, by, bz + 0.24), fr_body, 0.008)
    k.box((0.60, 0.52, 0.03), (fx, by, bz + 0.465), fr_body, 0.008)
    k.box((0.52, 0.02, 0.02), (fx, by + 0.20, bz + 0.435), fr_glow)
    k.box((0.54, 0.010, 0.44), (fx, by - 0.255, bz + 0.24), glass)
    # Dây nối pin sang hai đu quay
    wire_b = Q.col("bl_wire", (0.04, 0.045, 0.05), rough=0.45)
    k.tube([(fx - 0.14, by + 0.02, bz + 0.05), (fx + 0.06, by + 0.02, bz + 0.02)], 0.005, wire_b, n=6)
    k.tube([(0.24, by + 0.02, bz + 0.05), (0.44, by + 0.02, bz + 0.02)], 0.005, wire_b, n=6)
    k.ob("bl_bench_freezer")

    # Pin lạnh có sương giá + pin ấm
    cold_cell = pouch_cell("c09_cold_cell", frosty=1.0, size=(0.095, 0.012, 0.14))
    S.move(cold_cell.root, lambda g: hand_matrix(S, "tech", "R", g, (0.0, -0.02, -0.01), (0.2, 0.0, 0.0)) if g < f_half - 30 else Matrix.Translation((fx - 0.14, by + 0.02, bz + 0.085)) @ Matrix.Rotation(math.radians(-18), 4, "Z"))
    warm_cell = pouch_cell("c09_warm_cell", frosty=0.0, size=(0.095, 0.012, 0.14), glow_amber=0.65)
    warm_cell.root.location = (0.22, by + 0.02, bz + 0.085)

    # Đu quay trái (lạnh) dừng đúng giữa câu tại 'half'; đu quay phải (ấm) vẫn quay vèo vèo!
    _mini_carousel("c09_cold_spin", (fx + 0.14, by - 0.02, bz), (0.22, 0.62, 0.92), S,
                   lambda g: (f_half - f0) * 0.12 * (1.0 - math.exp(-(g - f0) / 36.0)) if g < f_half else (f_half - f0) * 0.12 * 0.94)
    _mini_carousel("c09_warm_spin", (0.34, by - 0.02, bz), (0.96, 0.42, 0.16), S,
                   lambda g: (g - f0) * 0.14)

    # Hơi lạnh tràn nhẹ từ cửa tủ đông
    mist = Q.steam(S, (fx, by - 0.24, bz + 0.12), h=0.28, r=0.22, strength=0.35, name="c09_mist")
    mist.visible_shadow = False
    cold_fill = R.area((fx, by - 0.15, bz + 0.38), (fx, by, bz), 5.5, (0.34, 0.74, 1.0), 0.42)
    warm_fill = R.area((0.48, by - 0.85, bz + 0.55), (0.28, by, bz + 0.08), 11.0, (1.0, 0.80, 0.54), 0.85)
    cold_fill.visible_camera = warm_fill.visible_camera = False


# ================================================================ C10: Đêm Sao Hoả — trực thăng Ingenuity tự sưởi 6 viên pin
def mars_night(S):
    f0, f_warm = S.f("C10", 0), S.f("C10", "warm")
    Q.tag(S.name)
    S.far = 500.0
    S.exposure = 0.45
    # Bầu trời Sao Hoả chạng vạng xanh lạnh sát chân trời, trời đêm đầy sao trên đỉnh
    places.dome(
        S, sun=(-22, 3),
        stops=[(0.0, (0.14, 0.24, 0.46)), (0.14, (0.045, 0.068, 0.155)), (0.48, (0.008, 0.012, 0.032)), (1.0, (0.002, 0.004, 0.014))],
        air=(0.16, 0.26, 0.44), sunny=(0.30, 0.44, 0.68), clouds=0.0, stars=0.55,
    )
    # Mặt cát đỏ Sao Hoả có gợn sóng và đá sỏi đóng băng
    xs = places.spread(4.0, 0.12, 140, 1.12)
    ys = places.spread(4.0, 0.12, 140, 1.12)
    X, Y = np.meshgrid(xs, ys)
    Z = (places.fbm(X * 0.16, Y * 0.16, 7, 4) - 0.5) * 0.42 * np.clip(np.hypot(X, Y) / 6.0, 0, 1) + (places.fbm(X * 1.4, Y * 1.4, 11, 3) - 0.5) * 0.03
    sand = Q.grain("mars_sand", (0.28, 0.11, 0.06), (0.52, 0.22, 0.11), scale=3.8, bump=0.55, dist=0.012, rough=0.92)
    places.field("mars_ground", xs, ys, Z, sand)

    rock_m = Q.grain("mars_rock", (0.22, 0.09, 0.055), (0.42, 0.19, 0.11), scale=8.0, bump=0.6, dist=0.015, rough=0.90)
    fm = frost_mat("mars_frost", (0.76, 0.88, 1.0), glow_s=0.14)
    rnd = R.rng(91)
    kr = Q.Kit()
    for _ in range(55):
        ang = rnd.uniform(0, math.tau)
        dist = rnd.uniform(0.65, 9.0)
        rx, ry = math.cos(ang) * dist, math.sin(ang) * dist
        rr = rnd.uniform(0.05, 0.24)
        kr.ball((rx, ry, rr * 0.35), rr, rock_m, 9, (1.3, 1.0, 0.58))
        if dist < 4.5:
            kr.ball((rx, ry, rr * 0.62), rr * 0.52, fm, 7, (1.1, 0.9, 0.28))
    kr.ob("mars_rocks")

    # Trực thăng Sao Hoả Ingenuity: 4 chân carbon, hộp thân bạc mặt trước cắt mở lộ 6 pin + phim sưởi cam ấm
    k = Q.Kit()
    gold_foil = Q.col("ing_foil", (0.72, 0.56, 0.24), rough=0.28, metal=0.92)
    carbon = Q.col("ing_carbon", (0.045, 0.048, 0.055), rough=0.35, metal=0.25)
    solar = Q.col("ing_solar", (0.04, 0.08, 0.22), rough=0.18, metal=0.65, coat=0.9)
    cell_m = Q.col("ing_cell", (0.68, 0.72, 0.78), rough=0.22, metal=0.95)
    inner_wall = Q.col("ing_inner", (0.14, 0.16, 0.22), rough=0.45, metal=0.5)
    box_z = 0.27
    # 4 chân mảnh choãi ra từ góc dưới hộp
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 0.095, sy * 0.095, box_z - 0.055), (sx * 0.28, sy * 0.28, 0.025)], 0.0085, carbon, n=8)
            k.ball((sx * 0.285, sy * 0.285, 0.022), 0.018, carbon, 10, (1.2, 1.2, 0.6))
    # Hộp thân (để hở mặt -y cho camera nhìn thẳng vào 6 viên pin)
    k.box((0.20, 0.016, 0.15), (0, 0.088, box_z), gold_foil, 0.006)
    k.box((0.016, 0.18, 0.15), (-0.096, 0.0, box_z), gold_foil, 0.006)
    k.box((0.016, 0.18, 0.15), (0.096, 0.0, box_z), gold_foil, 0.006)
    k.box((0.20, 0.18, 0.016), (0, 0.0, box_z + 0.072), gold_foil, 0.006)
    k.box((0.20, 0.18, 0.016), (0, 0.0, box_z - 0.072), gold_foil, 0.006)
    k.box((0.17, 0.01, 0.12), (0, 0.072, box_z), inner_wall)
    # 6 viên pin hình trụ xếp gọn 3 × 2
    for ix in (-0.048, 0.0, 0.048):
        for iz in (-0.026, 0.026):
            k.lathe([(0.018, 0), (0.018, 0.092), (0, 0.092)], cell_m, (ix, -0.02, box_z + iz), "Y", 14)
    # Sương giá bám mặt ngoài vỏ hộp (dừng trước lớp sưởi)
    for _ in range(36):
        k.ball((rnd.choice((-0.105, 0.105)), rnd.uniform(-0.08, 0.08), box_z + rnd.uniform(-0.07, 0.07)),
               rnd.uniform(0.010, 0.022), fm, 7)
    # Trục cánh quạt đồng trục + 2 cặp cánh dài đứng yên + tấm pin mặt trời trên đỉnh
    k.tube([(0, 0, box_z + 0.07), (0, 0, box_z + 0.29)], 0.012, carbon, n=12)
    for rz, yaw in ((box_z + 0.17, 0.35), (box_z + 0.24, 1.92)):
        mx = Matrix.Translation((0, 0, rz)) @ Matrix.Rotation(yaw, 4, "Z")
        k.box((1.18, 0.068, 0.008), (0, 0, 0), carbon, 0.003, mx=mx)
    k.box((0.40, 0.15, 0.008), (0, 0, box_z + 0.305), solar, 0.002)
    k.ob("ingenuity")

    # Tấm phim sưởi mỏng bọc trên/dưới/hông (để hở mặt trước cho thấy rõ cả 6 viên pin trụ!)
    heat_m = emit_mat("ing_heater", (1.0, 0.44, 0.08), 1.0)
    kh = Q.Kit()
    kh.box((0.155, 0.095, 0.006), (0, 0.02, box_z - 0.056), heat_m, 0.002)
    kh.box((0.155, 0.095, 0.006), (0, 0.02, box_z + 0.056), heat_m, 0.002)
    kh.box((0.006, 0.095, 0.112), (-0.078, 0.02, box_z), heat_m, 0.002)
    kh.box((0.006, 0.095, 0.112), (0.078, 0.02, box_z), heat_m, 0.002)
    hob = kh.ob("ing_heater_film")
    hob.visible_shadow = False
    S.value(Q.glow(heat_m), "default_value", lambda g: 0.4 + 2.2 * s5((g - f_warm + 8) / 14.0))

    # Gió bụi mỏng bay ngang qua chân trực thăng
    dust = Q.steam(S, (0.0, -0.55, 0.10), h=0.22, r=0.55, strength=0.30, name="mars_dust")
    dust.visible_shadow = False
    S.move(dust, lambda g: Matrix.Translation((-0.6 + 0.018 * (g - f0), -0.45, 0.08)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))

    # Đèn ấm bên trong khoang pin đối lập ánh xanh băng giá ngoài Sao Hoả
    core_l = R.area((0, -0.18, box_z), (0, 0.02, box_z), 0.4, (1.0, 0.48, 0.12), 0.14)
    S.value(core_l.data, "energy", lambda g: 0.4 + 2.8 * s5((g - f_warm + 8) / 14.0))
    moon_l = R.area((-2.5, -2.0, 3.2), (0, 0, 0.25), 55.0, (0.50, 0.72, 1.0), 2.4)
    rim_l = R.area((2.0, 2.5, 1.2), (0, 0, 0.25), 34.0, (0.85, 0.48, 0.28), 2.0)
    core_l.visible_camera = moon_l.visible_camera = rim_l.visible_camera = False

    S.track("heli", lambda g: Vector((0.0, 0.0, 0.30)))
    S.track("bay", lambda g: Vector((0.0, -0.02, box_z)))
