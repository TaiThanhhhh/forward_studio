"""Các sân khấu bên trong pin Li-ion của phim phone: bat_xray, bat_warm, bat_power, bat_cold, bat_coat, bat_queue, bat_surge, bat_fail, bat_plate."""
import math

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from phone_kit import emit_mat, frost_mat, glass_shell_mat, mix_val, s5


def _dark_world(S, bg=(0.012, 0.018, 0.032), exposure=0.25):
    Q.tag(S.name)
    w = bpy.data.worlds.new(f"{S.name}_world")
    w.use_nodes = True
    nt = w.node_tree
    b = nt.nodes["Background"]
    b.inputs[0].default_value = (*bg, 1.0)
    b.inputs[1].default_value = 1.0
    S.world = w
    S.far = 60.0
    S.near = 0.004
    S.exposure = exposure


def _build_cell_chamber(S, cold=0.0):
    """Dựng buồng điện hoá Li-ion tỉ lệ lớn (rộng x ∈ [-1.6, 1.6], sâu y ∈ [-2.4, 2.4], cao z ∈ [-1.2, 1.2]):
    hai bức tường lớp than chì (trái x=-1.45) và oxit (phải x=+1.45), màng ngăn có lỗ tròn giữa x=0, thanh dẫn đồng bên ngoài.
    """
    k = Q.Kit()
    an_col = (0.08, 0.11, 0.16) if cold > 0.4 else (0.11, 0.12, 0.14)
    ca_col = (0.12, 0.18, 0.28) if cold > 0.4 else (0.20, 0.15, 0.12)
    an_m = Q.grain("cell_anode", an_col, tuple(c + 0.09 for c in an_col), scale=12.0, bump=0.35, dist=0.008, rough=0.45, metal=0.45)
    ca_m = Q.grain("cell_cathode", ca_col, tuple(c + 0.10 for c in ca_col), scale=10.0, bump=0.35, dist=0.008, rough=0.40, metal=0.55)
    sep_m = Q.col("cell_sep", (0.58, 0.72, 0.84) if cold > 0.4 else (0.76, 0.82, 0.88), rough=0.35, coat=0.5)
    sep_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.62
    cu_m = Q.col("cell_copper", (0.82, 0.44, 0.20), rough=0.22, metal=0.98)
    floor_m = Q.col("cell_floor", (0.018, 0.045, 0.082) if cold > 0.4 else (0.024, 0.055, 0.072), rough=0.18, coat=0.9)
    # Sàn & trần phản quang nhẹ
    k.box((4.4, 6.2, 0.08), (0, 0.2, -1.24), floor_m)
    k.box((4.4, 6.2, 0.08), (0, 0.2, 1.24), floor_m)
    # Hai bức tường nhiều lớp song song (graphene/oxide sheets)
    for i in range(9):
        z = -0.96 + i * 0.24
        k.box((0.55, 5.2, 0.068), (-1.52, 0.2, z), an_m, 0.012)
        k.box((0.55, 5.2, 0.068), (1.52, 0.2, z), ca_m, 0.012)
    # Thanh góp dòng đồng dọc vách ngoài
    k.box((0.08, 5.4, 2.35), (-1.86, 0.2, 0.0), cu_m, 0.012)
    k.box((0.08, 5.4, 2.35), (1.86, 0.2, 0.0), cu_m, 0.012)
    # Màng ngăn xốp ở giữa x=0 có 3 khe tròn rộng để máy đi xuyên qua
    for y in (-1.75, -0.55, 0.65, 1.85):
        k.box((0.04, 0.62, 2.35), (0.0, y, 0.0), sep_m, 0.008)
    for z in (-0.98, 0.98):
        k.box((0.04, 5.0, 0.36), (0.0, 0.2, z), sep_m, 0.008)
    k.box((0.04, 5.0, 0.16), (0.0, 0.2, 0.0), sep_m, 0.006)
    if cold > 0.25:
        fm = frost_mat("cell_frost", (0.72, 0.88, 1.0), glow_s=0.18 * cold)
        rnd = R.rng(53)
        for _ in range(int(90 * cold)):
            sx = rnd.choice((-1, 1))
            k.ball((sx * rnd.uniform(1.18, 1.48), rnd.uniform(-2.0, 2.2), rnd.uniform(-1.05, 1.05)),
                   rnd.uniform(0.05, 0.14), fm, 7, (0.7, 1.2, 0.8))
    return k.ob("cell_chamber")


def _ion_swarm(S, name, positions_fn, r=0.072, color=(1.0, 0.56, 0.12), glow=5.5, count=24):
    m = emit_mat(f"{name}_mat", color, glow, rough=0.12)
    obs = []
    for i in range(count):
        ob = Q.Kit().ball((0, 0, 0), r, m, 14).ob(f"{name}_{i}")
        ob.visible_shadow = False
        S.move(ob, lambda g, i=i: Matrix.Translation(positions_fn(i, g)))
        obs.append(ob)
    return obs


def _spark_strip(S, name, x_pos=1.82, z_base=-1.0, count=14, speed=0.06, gap_fn=None, color=(0.24, 0.78, 1.0), glow=9.5):
    m = emit_mat(f"{name}_mat", color, glow, rough=0.1)
    for i in range(count):
        ob = Q.Kit().ball((0, 0, 0), 0.055, m, 10, (0.65, 2.2, 0.65)).ob(f"{name}_{i}")
        ob.visible_shadow = False

        def move_sp(g, i=i):
            u = ((i / count) + (g - S.film[0]) * speed / 30.0) % 1.0
            y = -2.2 + 4.8 * u
            z = z_base + 0.15 * math.sin(i * 1.9 + g * 0.08) + 0.9
            vis = 1.0
            if gap_fn is not None:
                vis = gap_fn(i, g)
            return Matrix.Translation((x_pos, y, z)) @ Matrix.Scale(vis, 4)
        S.move(ob, move_sp, scale=True)


def _cell_lights(cold=0.0):
    c_main = (0.48, 0.74, 1.0) if cold > 0.4 else (1.0, 0.78, 0.46)
    c_rim = (0.28, 0.56, 1.0) if cold > 0.4 else (0.36, 0.76, 1.0)
    l1 = R.area((-0.6, -2.5, 0.95), (0.0, 0.5, 0.0), 42.0, c_main, 2.4)
    l2 = R.area((1.0, 1.8, -0.6), (0.0, -0.2, 0.0), 34.0, c_rim, 2.2)
    l1.visible_camera = l2.visible_camera = False


# ================================================================ C03: Bay xuyên mặt kính vào viên pin còn đầy điện
def bat_xray(S):
    f0, f_ch = S.f("C03", 0), S.f("C03", "charge")
    _dark_world(S, (0.015, 0.022, 0.036), exposure=0.22)
    k = Q.Kit()
    pcb = Q.col("xr_pcb", (0.03, 0.14, 0.09), rough=0.32, metal=0.25)
    chip_m = Q.col("xr_chip", (0.06, 0.065, 0.075), rough=0.28, metal=0.35)
    gold = Q.col("xr_gold", (0.85, 0.64, 0.22), rough=0.22, metal=0.98)
    alu = Q.col("xr_alu", (0.28, 0.30, 0.34), rough=0.25, metal=0.95)
    # Khung thân máy điện thoại đặt đứng trước máy quay
    k.box((0.92, 0.08, 1.88), (0, 0.04, 0), alu, 0.045)
    # Bo mạch chữ L bên phải & trên
    k.box((0.28, 0.03, 1.68), (0.28, -0.01, 0), pcb, 0.008)
    k.box((0.80, 0.03, 0.32), (0.0, -0.01, 0.68), pcb, 0.008)
    for cz in (-0.52, -0.18, 0.18, 0.68):
        k.box((0.16, 0.032, 0.18), (0.26 if cz < 0.6 else -0.16, -0.032, cz), chip_m, 0.006)
    for i in range(6):
        k.box((0.02, 0.008, 1.45), (0.14 + i * 0.03, -0.028, 0.0), gold)
    k.ob("xr_chassis")

    # Vỏ pin bạc bán trong suốt dần khi tới từ 'charge'
    pouch_m = glass_shell_mat("xr_pouch", (0.64, 0.72, 0.80), alpha=0.55, rough=0.18)
    pouch_ob = Q.Kit().box((0.52, 0.075, 1.24), (-0.14, -0.04, -0.14), pouch_m, 0.022).ob("xr_pouch_cover")
    S.value(pouch_m.node_tree.nodes["Principled BSDF"].inputs["Alpha"], "default_value", lambda g: mix_val(0.92, 0.18, s5((g - f_ch + 6) / 14.0)))
    del pouch_ob

    # Hàng trăm hạt hổ phách sáng rực dày đặc bên trong nửa dưới pin (rõ ràng CHƯA hết pin!)
    rnd = R.rng(71)
    ion_m = emit_mat("xr_ion", (1.0, 0.58, 0.10), 4.2, rough=0.15)
    ki = Q.Kit()
    for _ in range(180):
        ix = rnd.uniform(-0.36, 0.08)
        iy = rnd.uniform(-0.06, -0.02)
        iz = rnd.uniform(-0.70, 0.42)
        ki.ball((ix, iy, iz), rnd.uniform(0.015, 0.024), ion_m, 8)
    ions_ob = ki.ob("xr_ions")
    ions_ob.visible_shadow = False
    S.value(Q.glow(ion_m), "default_value", lambda g: 0.4 + 6.5 * s5((g - f_ch + 8) / 12.0))

    # Vài tinh thể sương giá quanh viền khung
    fm = frost_mat("xr_frost", (0.76, 0.90, 1.0), glow_s=0.14)
    kf = Q.Kit()
    for _ in range(42):
        side = rnd.choice((-1, 1))
        kf.ball((side * rnd.uniform(0.38, 0.48), -0.04, rnd.uniform(-0.92, 0.92)), rnd.uniform(0.018, 0.045), fm, 7)
    kf.ob("xr_frost_rim")

    l1 = R.area((-0.8, -1.6, 1.0), (-0.1, 0, -0.1), 24.0, (0.72, 0.86, 1.0), 1.4)
    l2 = R.area((0.9, -1.1, -0.4), (-0.1, 0, -0.1), 16.0, (1.0, 0.70, 0.36), 1.2)
    l1.visible_camera = l2.visible_camera = False
    S.track("core", lambda g: Vector((-0.14, -0.04, -0.12)))
    S.track("board", lambda g: Vector((0.20, -0.04, 0.35)))
    del f0


# ================================================================ C04: Pin ấm — ion lithium bơi nhanh qua chất lỏng trong suốt
def bat_warm(S):
    f0 = S.f("C04", 0)
    _dark_world(S, (0.018, 0.036, 0.048), exposure=0.28)
    _build_cell_chamber(S, cold=0.0)
    _cell_lights(cold=0.0)
    rnd = R.rng(104)
    seeds = [(rnd.uniform(-0.9, 0.9), rnd.uniform(-0.75, 0.75), rnd.uniform(0, 1)) for _ in range(28)]

    def pos(i, g):
        py, pz, ph = seeds[i]
        u = (ph + (g - f0) * 0.020) % 1.0
        # Đi xuyên lỗ màng ngăn tại y = -1.15, 0.05, 1.25; x từ -1.25 → +1.25
        y_gate = -1.15 + 1.20 * (i % 3)
        y = mix_val(py + y_gate * 0.2, y_gate, math.exp(-((u - 0.5) / 0.22) ** 2))
        x = -1.22 + 2.44 * u
        z = pz + 0.07 * math.sin(g * 0.14 + i)
        return Vector((x, y, z))

    _ion_swarm(S, "w_ion", pos, r=0.076, color=(1.0, 0.58, 0.12), glow=5.8, count=28)
    _spark_strip(S, "w_sp", x_pos=1.78, count=14, speed=0.82)
    S.track("stream", lambda g: Vector((0.0, 0.05, 0.0)))
    S.track("hero", lambda g: pos(1, g))


# ================================================================ C05: Ion chảy đều → tia điện xanh bật màn hình sáng ấm
def bat_power(S):
    f0, f_pow = S.f("C05", 0), S.f("C05", "power")
    _dark_world(S, (0.020, 0.032, 0.052), exposure=0.26)
    _build_cell_chamber(S, cold=0.0)
    _cell_lights(cold=0.0)
    rnd = R.rng(105)
    seeds = [(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.7, 0.7), rnd.uniform(0, 1)) for _ in range(26)]

    def pos(i, g):
        py, pz, ph = seeds[i]
        u = (ph + (g - f0) * 0.022) % 1.0
        x = -1.18 + 2.36 * u
        y = -0.55 + 1.20 * (i % 2) + 0.16 * py
        z = pz + 0.06 * math.cos(g * 0.15 + i)
        return Vector((x, y, z))

    _ion_swarm(S, "p_ion", pos, r=0.075, color=(1.0, 0.60, 0.12), glow=6.0, count=26)
    _spark_strip(S, "p_sp", x_pos=1.74, count=16, speed=1.05, color=(0.24, 0.84, 1.0), glow=11.0)
    # Tấm màn hình rực sáng ấm ở phía cuối thanh dẫn đồng (+y), có viền tối để nhận ra rõ màn hình
    bezel_m = Q.col("p_bezel", (0.04, 0.045, 0.055), rough=0.28, metal=0.8)
    scr_m = emit_mat("p_screen", (1.0, 0.68, 0.28), 2.2)
    Q.Kit().box((3.5, 0.12, 2.4), (0.3, 3.12, 0.1), bezel_m, 0.08).ob("p_screen_bezel")
    Q.Kit().box((3.1, 0.10, 2.0), (0.3, 3.04, 0.1), scr_m, 0.04).ob("p_screen_back")
    S.value(Q.glow(scr_m), "default_value", lambda g: 0.7 + 2.4 * s5((g - f_pow + 10) / 14.0))
    S.track("strip", lambda g: Vector((1.55, 0.25, 0.05)))
    S.track("screen", lambda g: Vector((0.45, 2.85, 0.10)))


# ================================================================ C06: Lạnh làm đặc chất lỏng — ion bò chậm rề rề
def bat_cold(S):
    f0, f_th = S.f("C06", 0), S.f("C06", "thickens")
    _dark_world(S, (0.010, 0.022, 0.048), exposure=0.26)
    _build_cell_chamber(S, cold=0.85)
    _cell_lights(cold=0.85)
    # Dải gợn chất lỏng sánh đặc như mật ong lạnh giữa hai bức tường
    syrup_m = glass_shell_mat("c_syrup", (0.28, 0.56, 0.88), alpha=0.42, rough=0.14)
    ks = Q.Kit()
    for j in range(4):
        xs = np.linspace(-1.12, 1.12, 18)
        ys = np.linspace(-2.0, 2.2, 20)
        z0 = -0.58 + j * 0.38
        grid = [[(x, y, z0 + 0.065 * math.sin(x * 3.1 + j) * math.cos(y * 1.9 + j)) for x in xs] for y in ys]
        ks.grid(grid, syrup_m)
    sob = ks.ob("c_syrup_waves")
    sob.visible_shadow = False

    rnd = R.rng(106)
    seeds = [(rnd.uniform(-1.05, 0.55), rnd.uniform(-1.3, 1.4), rnd.uniform(-0.75, 0.75)) for _ in range(28)]

    def pos(i, g):
        px, py, pz = seeds[i]
        # Rất chậm, giật nhẹ rồi đứng
        creep = 0.0022 * max(0.0, g - f0) + 0.018 * math.sin((g - f0) * 0.14 + i)
        x = min(0.95, px + creep * (0.6 if g > f_th else 1.4))
        return Vector((x, py, pz + 0.012 * math.sin(g * 0.06 + i)))

    _ion_swarm(S, "c_ion", pos, r=0.075, color=(1.0, 0.50, 0.10), glow=4.4, count=28)
    _spark_strip(S, "c_sp", x_pos=1.78, count=6, speed=0.14,
                 gap_fn=lambda i, g: 1.0 if (i % 3 == 0 and math.sin(g * 0.18 + i) > 0.2) else 0.0,
                 color=(0.35, 0.68, 1.0), glow=6.5)
    S.track("edge", lambda g: Vector((-1.15, -0.8, 0.25)))
    S.track("stream", lambda g: Vector((-0.15, -0.1, 0.0)))


# ================================================================ C07: Một ion đơn lẻ mặc "áo khoác" phân tử — cởi từng cái để chui vào khe
def bat_coat(S):
    f0, f_take = S.f("C07", 0), S.f("C07", "take")
    _dark_world(S, (0.014, 0.028, 0.046), exposure=0.30)
    k = Q.Kit()
    wall_m = Q.grain("ct_wall", (0.14, 0.18, 0.24), (0.28, 0.34, 0.42), scale=8.0, bump=0.3, dist=0.008, rough=0.40, metal=0.50)
    # Hai phiến điện cực tạo thành khe hẹp vừa khít ion trần
    k.box((1.35, 2.8, 0.34), (1.15, 0.0, -0.44), wall_m, 0.04)
    k.box((1.35, 2.8, 0.34), (1.15, 0.0, 0.44), wall_m, 0.04)
    k.ob("ct_gap_wall")

    ion_m = emit_mat("ct_hero_ion", (1.0, 0.60, 0.12), 7.2, rough=0.12)
    ion = Q.Kit().ball((0, 0, 0), 0.155, ion_m, 24).ob("ct_ion")
    ion.visible_shadow = False

    def ion_x(g):
        u = s5((g - f0) / max(1.0, (f_take + 16) - f0))
        return mix_val(-0.98, 0.78, u)

    S.move(ion, lambda g: Matrix.Translation((ion_x(g), 0.0, 0.0)))

    # 5 phân tử dung môi hình hạt đậu bám quanh ion, bật rời từng cái ở 'take off'
    coat_m = glass_shell_mat("ct_coat", (0.36, 0.80, 1.0), alpha=0.58, rough=0.06)
    coat_rim = emit_mat("ct_coat_rim", (0.36, 0.82, 1.0), 1.8, rough=0.15)
    for i in range(5):
        ang = i * math.tau / 5.0 + 0.35
        kc = Q.Kit()
        kc.ball((0, 0, 0), 0.095, coat_m, 16, (1.45, 0.85, 0.85))
        kc.ball((0, 0, 0), 0.036, coat_rim, 10)
        ob = kc.ob(f"ct_mol_{i}")
        ob.visible_shadow = False

        def mol_pos(g, i=i, ang=ang):
            ix = ion_x(g)
            pop_at = f_take - 8 + i * 5.0
            d = s5((g - pop_at) / 9.0)
            a_now = ang + (g - f0) * 0.025 * (1.0 - d)
            rad = 0.255 + 0.85 * d
            oy = math.cos(a_now) * rad * (1.0 + 0.25 * d)
            oz = math.sin(a_now) * rad * (1.0 + 0.45 * d)
            ox = ix - 0.55 * d
            return Matrix.Translation((ox, oy, oz)) @ Matrix.Rotation(a_now, 4, "X")
        S.move(ob, mol_pos)

    l1 = R.area((-1.4, -1.8, 1.2), (0.0, 0.0, 0.0), 38.0, (0.95, 0.85, 0.72), 1.8)
    l2 = R.area((0.8, 1.6, 0.6), (0.0, 0.0, 0.0), 32.0, (0.42, 0.78, 1.0), 1.6)
    l1.visible_camera = l2.visible_camera = False
    S.track("ion", lambda g: Vector((ion_x(g), 0.0, 0.0)))
    S.track("gap", lambda g: Vector((0.45, 0.0, 0.0)))


# ================================================================ C08: Lạnh — áo bám cứng bật ngược lại, cả hàng dài xếp hàng ngoài khe
def bat_queue(S):
    f0, f_off, f_hard = S.f("C08", 0), S.f("C08", "off"), S.f("C08", "harder")
    _dark_world(S, (0.008, 0.018, 0.042), exposure=0.28)
    k = Q.Kit()
    wall_m = Q.grain("cq_wall", (0.08, 0.14, 0.24), (0.18, 0.26, 0.40), scale=8.0, bump=0.35, dist=0.008, rough=0.38, metal=0.55)
    fm = frost_mat("cq_frost", (0.72, 0.88, 1.0), glow_s=0.18)
    for y in (-1.4, 0.0, 1.4):
        k.box((1.2, 1.15, 0.30), (1.15, y, -0.44), wall_m, 0.04)
        k.box((1.2, 1.15, 0.30), (1.15, y, 0.44), wall_m, 0.04)
    rnd = R.rng(108)
    for _ in range(48):
        k.ball((rnd.uniform(0.54, 0.85), rnd.uniform(-1.9, 1.9), rnd.choice((-0.44, 0.44)) + rnd.uniform(-0.14, 0.14)),
               rnd.uniform(0.04, 0.09), fm, 7)
    k.ob("cq_wall")

    ion_m = emit_mat("cq_ion", (1.0, 0.52, 0.10), 5.6, rough=0.15)
    coat_m = glass_shell_mat("cq_coat", (0.42, 0.82, 1.0), alpha=0.66, rough=0.05)

    def make_wrapped(name, pos_fn, stretch_fn=None):
        ion = Q.Kit().ball((0, 0, 0), 0.135, ion_m, 18).ob(f"{name}_core")
        ion.visible_shadow = False
        S.move(ion, lambda g: Matrix.Translation(pos_fn(g)))
        for j in range(5):
            ang = j * math.tau / 5.0 + 0.25
            ob = Q.Kit().ball((0, 0, 0), 0.082, coat_m, 12, (1.35, 0.85, 0.85)).ob(f"{name}_m{j}")
            ob.visible_shadow = False

            def mp(g, j=j, ang=ang):
                p = pos_fn(g)
                pull = stretch_fn(g, j) if stretch_fn else 0.0
                r = 0.225 + pull
                return Matrix.Translation((p.x - pull * 0.4, p.y + math.cos(ang) * r, p.z + math.sin(ang) * r))
            S.move(ob, mp)

    # Ion đầu hàng húc vào khe rồi bật ngược lại
    def hero_pos(g):
        u = math.sin(max(0.0, g - f0) * 0.16)
        bump = 0.12 * max(0.0, u)
        return Vector((0.18 + bump, 0.0, 0.0))

    def snap_back(g, j):
        if j != 0:
            return 0.0
        # Căng ra gần đứt ở 'off' rồi bật giật trở lại
        t = (g - (f_off - 12)) / 24.0
        if 0.0 < t < 1.0:
            return 0.22 * math.sin(t * math.pi) ** 1.4
        return 0.0

    make_wrapped("cq_hero", hero_pos, snap_back)
    # Hàng dài phía sau chờ ngoài khe
    for idx in range(1, 11):
        row = idx % 3
        col = idx // 3
        bx = -0.35 - col * 0.52
        by = (row - 1) * 0.62 + 0.08 * math.sin(idx * 1.7)
        bz = 0.14 * math.cos(idx * 2.1)
        make_wrapped(f"cq_q{idx}", lambda g, bx=bx, by=by, bz=bz, idx=idx: Vector((bx + 0.025 * math.sin(g * 0.12 + idx), by, bz)))

    l1 = R.area((-1.5, -2.0, 1.0), (0.0, 0.0, 0.0), 36.0, (0.48, 0.74, 1.0), 2.0)
    l2 = R.area((0.8, 1.6, 0.5), (0.0, 0.0, 0.0), 22.0, (1.0, 0.68, 0.36), 1.6)
    l1.visible_camera = l2.visible_camera = False
    S.track("hero", hero_pos)
    S.track("queue", lambda g: Vector((-0.65, 0.0, 0.0)))
    del f_hard


# ================================================================ C11 (Setup 2): Chip sáng rực kéo mạnh dòng điện từ pin lạnh
def bat_surge(S):
    f0, f_burst = S.f("C11", 0), S.f("C11", "burst")
    _dark_world(S, (0.012, 0.020, 0.036), exposure=0.25)
    k = Q.Kit()
    pcb = Q.col("sg_pcb", (0.025, 0.12, 0.085), rough=0.30, metal=0.25)
    cu = Q.col("sg_cu", (0.85, 0.46, 0.20), rough=0.22, metal=0.98)
    chip_m = Q.col("sg_chip", (0.05, 0.06, 0.075), rough=0.25, metal=0.4)
    core_m = emit_mat("sg_core", (1.0, 0.55, 0.12), 2.2)
    k.box((2.4, 3.6, 0.08), (0, 0.2, 0.0), pcb, 0.01)
    k.box((0.72, 0.72, 0.16), (0.0, 0.95, 0.12), chip_m, 0.02)
    k.box((0.50, 0.50, 0.03), (0.0, 0.95, 0.205), core_m, 0.01)
    for sx in (-0.28, -0.09, 0.09, 0.28):
        k.box((0.055, 1.95, 0.032), (sx, -0.35, 0.056), cu, 0.006)
    k.ob("sg_board")

    S.value(Q.glow(core_m), "default_value", lambda g: 1.5 + 14.0 * s5((g - f_burst + 10) / 8.0))
    # Khối tia năng lượng bị hút từ pin (-y) về chip (+y)
    sp_m = emit_mat("sg_spark", (0.30, 0.85, 1.0), 10.5)
    for i in range(18):
        ob = Q.Kit().ball((0, 0, 0), 0.048, sp_m, 10, (0.7, 2.8, 0.6)).ob(f"sg_sp_{i}")
        ob.visible_shadow = False
        lane = (-0.28, -0.09, 0.09, 0.28)[i % 4]
        S.move(ob, lambda g, i=i, lane=lane: Matrix.Translation((lane, -1.2 + 2.0 * (((i / 18) + (g - f0) * 0.038) % 1.0), 0.095)))
    l1 = R.area((-1.2, -1.5, 1.8), (0.0, 0.3, 0.1), 32.0, (0.62, 0.82, 1.0), 2.0)
    l1.visible_camera = False
    S.track("chip", lambda g: Vector((0.0, 0.92, 0.18)))
    S.track("strip", lambda g: Vector((0.0, -0.35, 0.10)))


# ================================================================ C12: Pin không kịp cấp → đèn bo mạch tắt theo hàng → công tắc ngắt bảo vệ
def bat_fail(S):
    f0, f_so, f_shut, f_prot = S.f("C12", 0), S.f("C12", "so"), S.f("C12", "shuts"), S.f("C12", "protect")
    _dark_world(S, (0.008, 0.014, 0.028), exposure=0.26)
    _build_cell_chamber(S, cold=0.80)
    _cell_lights(cold=0.80)
    rnd = R.rng(112)
    seeds = [(rnd.uniform(-0.9, -0.15), rnd.uniform(-1.3, 1.3), rnd.uniform(-0.65, 0.65)) for _ in range(24)]

    def ion_pos(i, g):
        px, py, pz = seeds[i]
        fast = i < 3
        drift = (0.010 if fast else 0.0018) * max(0.0, g - f0)
        return Vector((min(0.95, px + drift), py, pz + 0.018 * math.sin(g * 0.18 + i)))

    _ion_swarm(S, "fl_ion", ion_pos, r=0.072, color=(1.0, 0.54, 0.10), glow=5.0, count=24)
    _spark_strip(S, "fl_sp", x_pos=1.78, count=10, speed=0.32,
                 gap_fn=lambda i, g: (1.0 - s5((g - f_shut) / 8.0)) if i % 2 == 0 else 0.0,
                 color=(0.30, 0.78, 1.0), glow=8.0)

    # Bảng mạch phía sau với 6 khối đèn LED tắt gọn gàng từng khối
    pcb = Q.col("fl_pcb", (0.025, 0.10, 0.08), rough=0.32, metal=0.25)
    Q.Kit().box((2.4, 0.10, 1.6), (0.0, 2.25, 0.0), pcb, 0.02).ob("fl_board")
    for idx in range(6):
        lm = emit_mat(f"fl_led_{idx}", (0.28, 0.90, 0.72), 6.0)
        bx = -0.80 + (idx % 3) * 0.80
        bz = 0.34 if idx < 3 else -0.34
        Q.Kit().box((0.52, 0.045, 0.34), (bx, 2.18, bz), lm, 0.02).ob(f"fl_block_{idx}")
        off_t = f_shut - 4 + idx * 4.2
        S.value(Q.glow(lm), "default_value", lambda g, ot=off_t: 6.0 * (1.0 - s5((g - ot) / 5.0)))

    # Công tắc bảo vệ đồng nhỏ mở dứt khoát tại 'protect'
    sw_m = Q.col("fl_sw_metal", (0.86, 0.56, 0.24), rough=0.18, metal=0.98)
    Q.Kit().box((0.18, 0.14, 0.14), (-0.42, 1.62, 0.0), sw_m, 0.02).box((0.18, 0.14, 0.14), (0.42, 1.62, 0.0), sw_m, 0.02).ob("fl_sw_pads")
    arm = Q.Kit().box((0.76, 0.09, 0.055), (0.34, 0.0, 0.0), sw_m, 0.012).ob("fl_sw_arm")
    S.move(arm, lambda g: Matrix.Translation((-0.36, 1.56, 0.0)) @ Matrix.Rotation(math.radians(-42.0 * s5((g - f_prot + 2) / 9.0)), 4, "Y"))

    S.track("ions", lambda g: Vector((-0.35, -0.1, 0.0)))
    S.track("board", lambda g: Vector((0.0, 2.15, 0.0)))
    S.track("switch", lambda g: Vector((0.0, 1.56, 0.0)))
    del f_so


# ================================================================ C14 (Setup 2): Sạc lúc đóng băng → lớp lithium xám nhọn (dendrite) bám chết ngoài cực
def bat_plate(S):
    f0, f_ruin = S.f("C14", 0), S.f("C14", "ruin")
    _dark_world(S, (0.010, 0.016, 0.032), exposure=0.26)
    k = Q.Kit()
    wall_m = Q.grain("pl_wall", (0.09, 0.14, 0.22), (0.18, 0.24, 0.34), scale=9.0, bump=0.35, dist=0.008, rough=0.40, metal=0.50)
    for i in range(6):
        z = -0.68 + i * 0.27
        k.box((0.85, 3.6, 0.09), (1.05, 0.0, z), wall_m, 0.015)
    k.ob("pl_wall")

    # Gai kim loại xám lithium bám dày mọc ra từ mặt cực
    crust_m = Q.grain("pl_crust", (0.42, 0.44, 0.48), (0.68, 0.70, 0.74), scale=16.0, bump=0.55, dist=0.012, rough=0.24, metal=0.96)
    rnd = R.rng(114)
    for i in range(28):
        py = rnd.uniform(-1.35, 1.35)
        pz = rnd.uniform(-0.72, 0.72)
        h = rnd.uniform(0.32, 0.78)
        ob = Q.Kit().lathe([(0.068, 0), (0.042, h * 0.45), (0.018, h * 0.85), (0, h)], crust_m, (0, 0, 0), "X", 8).ob(f"pl_spike_{i}")
        grow_start = f_ruin - 16 + i * 0.6
        S.move(ob, lambda g, py=py, pz=pz, gs=grow_start: Matrix.Translation((0.66, py, pz)) @ Matrix.Rotation(math.pi, 4, "Z") @ Matrix.Scale(max(0.01, s5((g - gs) / 14.0)), 4), scale=True)

    # Ion bị ép lao tới đập thẳng vào lớp vỏ xám và kẹt lại
    ion_m = emit_mat("pl_ion", (1.0, 0.56, 0.12), 5.2)
    for i in range(20):
        py = rnd.uniform(-1.2, 1.2)
        pz = rnd.uniform(-0.6, 0.6)
        ob = Q.Kit().ball((0, 0, 0), 0.068, ion_m, 12).ob(f"pl_ion_{i}")
        ob.visible_shadow = False
        start_x = -1.25 - 0.15 * (i % 5)
        S.move(ob, lambda g, py=py, pz=pz, sx=start_x: Matrix.Translation((min(0.42, sx + 0.042 * max(0.0, g - f0 - 50)), py, pz)))

    l1 = R.area((-1.6, -1.8, 1.0), (0.4, 0.0, 0.0), 38.0, (0.64, 0.82, 1.0), 2.0)
    l2 = R.area((0.2, 1.6, -0.5), (0.4, 0.0, 0.0), 20.0, (1.0, 0.62, 0.34), 1.6)
    l1.visible_camera = l2.visible_camera = False
    S.track("crust", lambda g: Vector((0.36, 0.0, 0.0)))
