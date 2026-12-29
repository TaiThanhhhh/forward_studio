"""Sân khấu vi mô & phòng toán học Oxford của phim 'tug': c08 (băng phân tử), c09 (cao su bám gờ), c15 & c16_puppets (mô hình rối gỗ Oxford)."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from tug_kit import (
    OX_A,
    OX_B,
    herm01,
    quint01,
)


def _micro_studio(S, bg_tint=(0.04, 0.08, 0.14)):
    S.sky(bg_tint, 1.0)
    S.far = 60.0
    S.exposure = 0.20
    # Ánh chính ấm chéo + viền lạnh rõ khối cầu phân tử / gờ cao su
    key = R.area((-2.2, -3.2, 2.8), (0.0, 0.0, 0.4), 220, (1.0, 0.86, 0.68), 2.8)
    key.visible_camera = False
    rim = R.area((2.6, 2.8, 2.4), (0.0, 0.0, 0.3), 180, (0.48, 0.78, 1.0), 2.6)
    rim.visible_camera = False
    fill = R.area((0.4, -2.6, 0.6), (0.0, 0.0, 0.35), 70, (0.75, 0.88, 1.0), 2.0)
    fill.visible_camera = False


# ================================================================ C08: Phân tử nước trên mặt băng lỏng lẻo, đế da trượt trơn
def c08(S):
    f0, f_top, f_so = S.f("C08", 0), S.f("C08", "top"), S.f("C08", "so")
    _micro_studio(S, (0.03, 0.08, 0.15))
    # Lưới tinh thể băng trật tự ở dưới (2 tầng sâu, liên kết xanh băng)
    ice_m = Q.col("ice_mol", (0.46, 0.80, 1.0), rough=0.14, coat=0.8)
    bond_m = Q.col("ice_bond", (0.28, 0.60, 0.82), rough=0.25)
    loose_m = Q.col("ice_loose", (0.68, 0.90, 1.0), rough=0.08, coat=1.0, glow=0.45)
    k = Q.Kit()
    nx, ny = 9, 5
    dx, dy, dz = 0.28, 0.28, 0.23
    for iz in range(2):
        z = -0.22 + iz * dz
        for ix in range(nx):
            for iy in range(ny):
                x = (ix - (nx - 1) * 0.5) * dx + (0.14 if iz % 2 else 0.0)
                y = (iy - (ny - 1) * 0.5) * dy
                k.ball((x, y, z), 0.072, ice_m, 16)
                if ix + 1 < nx:
                    k.tube([(x, y, z), (x + dx, y, z)], 0.015, bond_m, n=6)
                if iy + 1 < ny:
                    k.tube([(x, y, z), (x, y + dy, z)], 0.015, bond_m, n=6)
    k.ob("ice_crystal")
    # Lớp phân tử trên cùng: mất trật tự, rung và lăn như bi khi đế giày trượt ngang!
    for ix in range(nx):
        for iy in range(ny):
            x0 = (ix - (nx - 1) * 0.5) * dx + 0.08
            y0 = (iy - (ny - 1) * 0.5) * dy
            ob = Q.Kit().ball((0, 0, 0), 0.074, loose_m, 16).ob(f"loose_{ix}_{iy}")
            def mv(g, x0=x0, y0=y0, ix=ix, iy=iy):
                t = (g - f0) / 30.0
                jit = 0.4 + 0.9 * herm01((g - f_top) / 18.0)
                drift = 0.35 * quint01((g - f_so) / 48.0) * (1.0 if (ix + iy) % 2 == 0 else 0.6)
                p = Vector((
                    x0 - drift + 0.038 * jit * math.sin(t * 7.2 + ix * 1.9 + iy),
                    y0 + 0.028 * jit * math.cos(t * 6.4 + iy * 2.3),
                    0.26 + 0.022 * jit * math.sin(t * 9.0 + ix * 0.8 + iy * 1.5),
                ))
                return Matrix.Translation(p)
            S.move(ob, mv)
    # Đế giày da trơn cong nhẹ có gót và mũi rõ ràng (không giống hai khối gạch)
    sole_m = Q.grain("micro_leather", (0.18, 0.10, 0.05), (0.34, 0.20, 0.11), scale=28, bump=0.25, dist=0.002, rough=0.36, coat=0.4)
    upper_m = Q.col("shoe_upper_brown", (0.14, 0.08, 0.04), rough=0.28, coat=0.5)
    sk = Q.Kit()
    sk.box((1.58, 0.90, 0.18), (0.0, 0.0, 0.45), sole_m, 0.05)
    sk.box((0.52, 0.88, 0.12), (0.50, 0.0, 0.38), sole_m, 0.03)
    sk.box((1.44, 0.84, 0.42), (0.04, 0.0, 0.72), upper_m, 0.16)
    sole_ob = sk.ob("leather_sole")
    S.move(sole_ob, lambda g: Matrix.Translation((0.65 - 1.55 * quint01((g - f_so + 10.0) / 56.0), 0.0, -0.02 * herm01((g - f_top) / 14.0))))
    S.track("ice_top", lambda _g: Vector((0.0, 0.0, 0.28)))


# ================================================================ C09: Cao su mềm ép lún vào từng gờ nhỏ và bám chặt
def c09(S):
    f_sq, f_hold = S.f("C09", "squashes"), S.f("C09", "holds")
    _micro_studio(S, (0.09, 0.06, 0.04))
    # Địa hình gồ ghề vi mô tương phản mạnh: đỉnh đá/thảm ấm cao rõ ràng để thấy cao su ép lún xuống khe!
    ground_m = Q.grain("micro_bump_mat", (0.34, 0.25, 0.19), (0.56, 0.43, 0.34), scale=14, bump=0.75, dist=0.015, rough=0.88)
    peaks = [(-1.05, 0.0, 0.36), (-0.68, 0.10, 0.46), (-0.32, -0.06, 0.42), (0.04, 0.05, 0.50), (0.40, -0.05, 0.44), (0.76, 0.08, 0.47), (1.10, -0.04, 0.38)]
    xs = np.linspace(-1.7, 1.7, 48)
    ys = np.linspace(-0.9, 0.9, 24)
    rows = []
    for y in ys:
        row = []
        for x in xs:
            z = -0.08
            for px, py, ph in peaks:
                z += ph * math.exp(-((x - px) ** 2 / 0.045 + (y - py) ** 2 / 0.14))
            row.append((float(x), float(y), float(z)))
        rows.append(row)
    Q.Kit().grid(rows, ground_m).ob("rough_surface")
    # Khối cao su đế giày biến dạng ôm trọn vào từng đỉnh nhám (hình dạng tạo bằng 2 lưới ép lún + nghiêng nhẹ khi kéo)
    rub_m = Q.grain("lug_rubber", (0.04, 0.042, 0.048), (0.10, 0.105, 0.115), scale=30, bump=0.45, dist=0.005, rough=0.76)
    glow_m = Q.col("grip_glow", (1.0, 0.62, 0.16), glow=5.0)
    glow_m.cycles.emission_sampling = "NONE"
    # Lưới khối cao su ôm đỉnh khi bị ép
    lug_k = Q.Kit()
    lug_xs = np.linspace(-1.25, 1.25, 42)
    lug_ys = np.linspace(-0.52, 0.52, 16)
    bottom_rows = []
    for y in lug_ys:
        brow = []
        for x in lug_xs:
            z = -0.04
            for px, py, ph in peaks:
                z += ph * math.exp(-((x - px) ** 2 / 0.048 + (y - py) ** 2 / 0.15))
            brow.append((float(x), float(y), float(z + 0.015)))
        bottom_rows.append(brow)
    top_rows = [[(float(x), float(y), 0.72) for x in lug_xs] for y in lug_ys]
    lug_k.grid(bottom_rows[::-1], rub_m)
    lug_k.grid(top_rows, rub_m)
    lug_k.grid([bottom_rows[0], top_rows[0]], rub_m)
    lug_k.grid([top_rows[-1], bottom_rows[-1]], rub_m)
    lug_k.box((2.50, 1.04, 0.28), (0.0, 0.0, 0.86), Q.col("boot_lug_cap", (0.18, 0.12, 0.08), rough=0.5), 0.04)
    lug_ob = lug_k.ob("rubber_lug")
    def lug_mv(g):
        press = quint01((g - f_sq + 8.0) / 26.0)
        shear = 0.08 * math.sin(herm01((g - f_hold + 4.0) / 20.0) * math.pi * 0.5)
        return Matrix.Translation((shear, 0.0, 0.34 * (1.0 - press))) @ Matrix.Rotation(math.radians(-4.5 * shear * 10.0), 4, "Y")
    S.move(lug_ob, lug_mv)
    # Điểm phát sáng ấm ở mép trước nơi cao su khoá chặt vào từng gờ nhám
    gk = Q.Kit()
    for px, py, ph in peaks[1:-1]:
        gk.ball((px, py - 0.54, ph - 0.08 + 0.03), 0.055, glow_m, 10, (1.5, 0.9, 0.55))
    go = gk.ob("grip_points")
    S.move(go, lambda g: Matrix.Scale(max(0.001, quint01((g - f_hold + 6.0) / 18.0)), 4), scale=True)
    S.track("peaks", lambda _g: Vector((0.0, 0.0, 0.34)))


# ================================================================ C15 & C16_puppets: Phòng toán học Oxford (không lộ mặt nhà nghiên cứu!)
def _math_room_set(S):
    """Phòng làm việc đại học ấm áp dựa trên patent_office, có bảng đen vẽ phác hai người rối nghiêng + bàn gỗ."""
    room = places.patent_office(S, time="day")
    wood = places.oak("table_oak", (0.28, 0.17, 0.09), (0.46, 0.31, 0.18), "X")
    board = Q.col("chalkboard", (0.045, 0.085, 0.062), rough=0.92)
    chalk = Q.col("chalk_white", (0.86, 0.85, 0.80), rough=0.95)
    k = Q.Kit()
    # Bàn thí nghiệm gỗ ở giữa gốc (0, 0.2, 0..0.78)
    k.box((1.55, 0.72, 0.045), (0.0, 0.20, 0.755), wood, 0.008)
    for sx in (-0.68, 0.68):
        for sy in (-0.10, 0.50):
            k.box((0.055, 0.055, 0.74), (sx, sy, 0.37), wood, 0.006)
    # Thảm cỏ mô hình nhỏ trên mặt bàn
    k.box((1.22, 0.44, 0.018), (0.0, 0.20, 0.786), Q.grain("mini_lawn", (0.05, 0.14, 0.04), (0.11, 0.24, 0.06), scale=40, bump=0.45, dist=0.002, rough=0.88), 0.004)
    # Bảng đen phía sau vẽ hình gậy kéo co bằng phấn (chỉ hình học, KHÔNG chữ)
    k.box((2.10, 0.05, 1.15), (0.0, 2.08, 1.68), board, 0.01)
    k.box((2.18, 0.07, 0.05), (0.0, 2.08, 1.10), wood)
    for side, _ang in ((-1, 0.35), (1, -0.35)):
        bx = side * 0.48
        k.tube([(bx, 2.04, 1.38), (bx + side * 0.22, 2.04, 1.72)], 0.010, chalk, n=6)
        k.tube([(bx, 2.04, 1.38), (bx - side * 0.10, 2.04, 1.56)], 0.008, chalk, n=5)
        k.ball((bx + side * 0.25, 2.04, 1.79), 0.055, chalk, 10)
        k.tube([(bx + side * 0.14, 2.04, 1.64), (bx - side * 0.18, 2.04, 1.58)], 0.008, chalk, n=5)
    k.tube([(-0.42, 2.04, 1.58), (0.42, 2.04, 1.58)], 0.007, Q.col("chalk_gold", (0.95, 0.72, 0.22), rough=0.9), n=5)
    k.ob("math_table_and_board")
    return room


def _wooden_puppet(S, name, x_base, side, lean_fn, size=1.0, accent=(0.86, 0.66, 0.14)):
    """Con rối gỗ khớp bản lề làm từ các thanh tròn (chân, thân, tay, đầu + mũ màu nhỏ phân biệt bé & anh)."""
    w_m = places.oak(f"puppet_{name}", (0.46, 0.30, 0.16), (0.66, 0.48, 0.28), "Z")
    a_m = Q.col(f"puppet_cap_{name}", accent, rough=0.6)
    j_m = Q.col("brass_pin", (0.58, 0.44, 0.18), rough=0.3, metal=1.0)
    k = Q.Kit()
    # Chân đế bản lề tại gốc (0, 0, 0)
    k.box((0.07, 0.10, 0.020), (0.0, 0.0, 0.010), w_m, 0.004)
    # Thanh chân + thân + đầu + mũ màu
    k.tube([(0.0, -0.024, 0.020), (0.0, -0.024, 0.19 * size)], 0.015 * size, w_m, n=10)
    k.tube([(0.0, 0.024, 0.020), (0.0, 0.024, 0.19 * size)], 0.015 * size, w_m, n=10)
    k.tube([(0.0, 0.0, 0.19 * size), (0.0, 0.0, 0.36 * size)], 0.026 * size, a_m, n=12)
    k.ball((0.0, 0.0, 0.42 * size), 0.036 * size, w_m, 14)
    k.ball((0.0, 0.0, 0.44 * size), 0.034 * size, a_m, 12, (1.05, 1.05, 0.55))
    k.ball((0.0, 0.0, 0.19 * size), 0.020 * size, j_m, 10)
    # Hai tay vươn về phía giữa dây
    reach = -side * 0.13 * size
    k.tube([(0.0, -0.026, 0.33 * size), (reach, -0.012, 0.29 * size)], 0.011 * size, w_m, n=8)
    k.tube([(0.0, 0.026, 0.33 * size), (reach, 0.012, 0.29 * size)], 0.011 * size, w_m, n=8)
    ob = k.ob(f"puppet_{name}")
    def mat(g):
        ang = math.radians(lean_fn(g) * side)
        return Matrix.Translation((x_base, 0.20, 0.795)) @ Matrix.Rotation(ang, 4, "Y")
    S.move(ob, mat)
    def hand_fn(g):
        return mat(g) @ Vector((reach, 0.0, 0.29 * size))
    return ob, hand_fn


def c15(S):
    f_model, f_found = S.f("C15", "model"), S.f("C15", "found")
    # Hai nhà toán học đứng gọn tránh bàn có sẵn của patent_office (x=0.17..1.87, y=-0.81..0.11) và không chắn cận cảnh rối gỗ
    a_m = moves.stand("waiting", seed=70, at=(-0.60, -0.20, 0.0), yaw=135, look=(0.0, 0.20, 1.00))
    a_m = moves.gesture(a_m, "point", f_model - 6, 48, side="R")
    b_m = moves.stand("curious", seed=71, at=(0.56, 0.72, 0.0), yaw=180, look=(0.0, 0.20, 1.00))
    b_m = moves.gesture(b_m, "chin", f_found - 4, 42, side="L")
    S.person("ox_a", look=OX_A, seed=70, extra=True, **a_m)
    S.person("ox_b", look=OX_B, seed=71, extra=True, **b_m)
    S.track("puppets", lambda _g: Vector((0.0, 0.20, 1.06)))
    if S.ghost:
        return
    _math_room_set(S)
    lean_l = lambda g: 18.0 + 12.0 * herm01((g - f_model + 4.0) / 22.0)
    lean_r = lambda g: 18.0 + 10.0 * herm01((g - f_model) / 24.0)
    _, hl = _wooden_puppet(S, "left", -0.22, -1, lean_l, size=1.05, accent=(0.86, 0.66, 0.14))
    _, hr = _wooden_puppet(S, "right", 0.22, 1, lean_r, size=1.22, accent=(0.20, 0.42, 0.64))
    Q.rope(S, lambda g: [hl(g), hl(g).lerp(hr(g), 0.5) + Vector((0, 0, -0.04 * (1.0 - herm01((g - f_model) / 16.0)))), hr(g)], r=0.0055, color=(0.86, 0.78, 0.62), name="puppet_string")


def c16_puppets(S):
    """Đầu câu C16: cảnh cắt khớp trực tiếp với rối gỗ nới dây trước khi cắt sang Priya và anh trai trên bãi cỏ."""
    f_eases = S.f("C16", "eases")
    S.track("puppets", lambda _g: Vector((0.0, 0.20, 1.06)))
    if S.ghost:
        return
    _math_room_set(S)
    lean_l = lambda g: 30.0 - 24.0 * quint01((g - f_eases + 12.0) / 18.0)
    lean_r = lambda g: 28.0 + 26.0 * quint01((g - f_eases + 6.0) / 20.0)
    _, hl = _wooden_puppet(S, "left", -0.22, -1, lean_l, size=1.05, accent=(0.86, 0.66, 0.14))
    _, hr = _wooden_puppet(S, "right", 0.22, 1, lean_r, size=1.22, accent=(0.20, 0.42, 0.64))
    sag = lambda g: 0.08 * quint01((g - f_eases + 10.0) / 16.0)
    Q.rope(S, lambda g: [hl(g), hl(g).lerp(hr(g), 0.5) + Vector((0, 0, -sag(g))), hr(g)], r=0.0055, color=(0.86, 0.78, 0.62), name="puppet_string")
