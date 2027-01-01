"""Sân khấu vi mô & phòng toán học Oxford của phim 'tug': c08 (băng phân tử), c09 (cao su bám gờ), c15 & c16_puppets (mô hình rối gỗ Oxford)."""
import math

import bmesh
import bpy
import moves
import numpy as np
import places
import props as Q
import tug_parts as P
from mathutils import Matrix, Vector
from tug_kit import (
    OX_A,
    OX_B,
    herm01,
    quint01,
)


# ================================================================ C08: băng tới từng phân tử — bên dưới xếp lục giác, lớp trên cùng lỏng
def c08(S):
    f_so = S.f("C08", "so")
    sweep = lambda g: 0.10 * herm01((g - f_so + 60) / 70.0) + 2.3 * herm01((g - f_so) / 60.0) ** 1.3  # noqa: E731
    S.track("ice_top", lambda _g: Vector((0.0, 0.0, 0.16)))
    if S.ghost:
        return
    P.micro_light(S, (0.020, 0.040, 0.060))
    P.ice_lattice()
    P.loose_water(S, sweep)
    P.sole_chains(S, sweep)


# ================================================================ C09: cao su lún theo từng gờ nền rồi níu chặt
def c09(S):
    f_sq, f_hold = S.f("C09", "squashes"), S.f("C09", "holds")
    S.track("peaks", lambda _g: Vector((0.0, -0.42, 0.24)))
    if S.ghost:
        return
    P.micro_light(S)
    P.press(S, lambda g: 0.56 - 0.56 * herm01((g - f_sq + 6) / 62.0), lambda g: 0.24 * herm01((g - f_hold + 2) / 16.0))


def c12_micro(S):
    """Cùng một gai đế: nhẹ chỉ tựa vài đỉnh cao, nặng thêm thì ép tới cả những gờ thấp."""
    f_press, f_real = S.f("C12", "presses"), S.f("C12", "real")
    S.track("peaks", lambda _g: Vector((0.0, -0.42, 0.24)))
    if S.ghost:
        return
    P.micro_light(S)
    P.press(S, lambda g: 0.285 - 0.165 * herm01((g - f_press - 6) / max(20.0, f_real - f_press + 4)))


# ================================================================ C15 & C16_puppets: Phòng toán học Oxford (không lộ mặt nhà nghiên cứu!)
def _clear(lo, hi, keep):
    """Dọn đồ của phòng mượn trong một khối hộp (giữ sàn): bàn, ghế, đèn cũ không chồng lên bàn thí nghiệm."""
    for ob in set(bpy.data.objects) - keep:
        if ob.type == "LIGHT" and all(a <= c <= b for a, c, b in zip(lo, ob.location, hi, strict=True)):
            ob.hide_render = True
        if ob.type != "MESH" or not ob.data.vertices:
            continue
        me, m = ob.data, np.array(ob.matrix_world)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        w = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        hit = np.flatnonzero(((w >= lo) & (w <= hi)).all(1))
        if len(hit):
            bm = bmesh.new()
            bm.from_mesh(me)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.verts[int(i)] for i in hit], context="VERTS")
            bm.to_mesh(me)
            bm.free()


def _math_room_set(S):
    """Phòng làm việc đại học ấm áp dựa trên patent_office, có bảng đen vẽ phác hai người rối nghiêng + bàn gỗ."""
    had = set(bpy.data.objects)                                                    # người đã dựng thì giữ nguyên
    room = places.patent_office(S, time="day")
    bpy.context.view_layer.update()
    _clear((-0.75, -1.20, 0.012), (1.98, 1.30, 1.60), had)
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
    lean_l = lambda g: 30.0 - 24.0 * quint01((g - f_eases + 30.0) / 18.0)
    lean_r = lambda g: 28.0 + 26.0 * quint01((g - f_eases + 24.0) / 20.0)
    _, hl = _wooden_puppet(S, "left", -0.22, -1, lean_l, size=1.05, accent=(0.86, 0.66, 0.14))
    _, hr = _wooden_puppet(S, "right", 0.22, 1, lean_r, size=1.22, accent=(0.20, 0.42, 0.64))
    sag = lambda g: 0.08 * quint01((g - f_eases + 28.0) / 16.0)
    Q.rope(S, lambda g: [hl(g), hl(g).lerp(hr(g), 0.5) + Vector((0, 0, -sag(g))), hr(g)], r=0.0055, color=(0.86, 0.78, 0.62), name="puppet_string")
