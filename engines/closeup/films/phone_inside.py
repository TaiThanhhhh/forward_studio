"""Bên trong điện thoại và viên pin của phim phone: máy mở nắp, ngăn pin lithium-ion ở cỡ phân tử (cell_kit), cụm máy ảnh chớp đèn, bản mạch bảo vệ."""
import math

import body_kit as BK
import cell_kit as CK
import props as Q
import rig as R
from mathutils import Matrix, Vector
from phone_kit import camera_phone, mix_val, pouch_cell, rime_mat, s5


def _studio(S, *, cold=0.0, exposure=0.0, at=(0, 0, 0), s=1.0, key=60):
    """Bàn chụp đồ vật nền tối, đèn mềm lớn ba phía."""
    Q.tag(S.name)
    S.sky((0.012, 0.014, 0.020), 1.0)
    S.far, S.near, S.exposure = 60.0, 0.004, exposure
    c, a = Vector(at), tuple(p * (1 - cold) + q * cold for p, q in zip((1.0, 0.88, 0.74), (0.62, 0.80, 1.0), strict=True))
    BK.lamp(c + Vector((-1.5, -1.5, 1.7)) * s, c, key * s * s, a, 1.5 * s)
    BK.lamp(c + Vector((1.7, -0.5, 0.7)) * s, c, key * 0.55 * s * s, (0.74, 0.86, 1.0), 1.2 * s)
    BK.lamp(c + Vector((0.2, 1.5, 1.4)) * s, c, key * 0.7 * s * s, (0.80, 0.88, 1.0), 1.2 * s)


# ================================================================ C03: máy mở nắp, viên pin nằm giữa · trong cực âm vẫn đầy ion
def bat_xray(S):
    f0 = S.f("C03", 0)
    _studio(S, cold=0.5, key=140)
    al = Q.grain("xr_alu", (0.30, 0.31, 0.33), (0.52, 0.53, 0.55), scale=40, axis=(0.2, 1, 6), bump=0.12, dist=0.001, rough=0.30, metal=1.0)
    pcb, mask = Q.col("xr_pcb", (0.008, 0.050, 0.034), rough=0.35, coat=0.5), Q.col("xr_black", (0.016, 0.017, 0.019), rough=0.45)
    can = Q.grain("xr_can", (0.40, 0.41, 0.42), (0.66, 0.67, 0.68), scale=60, axis=(6, 1, 0.3), bump=0.10, dist=0.001, rough=0.32, metal=1.0)
    flex, gold = Q.col("xr_flex", (0.36, 0.115, 0.020), rough=0.30, coat=0.5), Q.col("xr_gold", (0.85, 0.60, 0.24), rough=0.24, metal=1.0)
    glass, steel = Q.col("xr_lens", (0.004, 0.005, 0.010), rough=0.03, coat=1.0), Q.col("xr_steel", (0.60, 0.60, 0.60), rough=0.26, metal=1.0)
    k = Q.Kit()
    k.box((0.94, 0.035, 1.94), (0, 0.055, 0), al, 0.012)                            # đáy khung
    for x in (-0.462, 0.462):
        k.box((0.030, 0.13, 1.96), (x, 0.0, 0), al, 0.012)
    for z in (-0.966, 0.966):
        k.box((0.94, 0.13, 0.030), (0, 0.0, z), al, 0.012)
    k.box((0.255, 0.018, 1.20), (0.310, 0.010, 0.05), pcb, 0.004).box((0.86, 0.018, 0.40), (0.0, 0.010, 0.735), pcb, 0.004)
    for x, z, w, h in ((0.310, 0.42, 0.20, 0.24), (0.310, 0.14, 0.20, 0.22), (0.310, -0.16, 0.20, 0.28), (0.250, 0.74, 0.30, 0.24)):
        k.box((w, 0.030, h), (x, -0.012, z), can, 0.006)
        for i in range(int(w / 0.03)):                                             # hàng tụ, điện trở quanh nắp chắn
            k.box((0.014, 0.014, 0.008), (x - w / 2 + 0.016 + i * 0.030, 0.0, z - h / 2 - 0.016), gold if i % 3 else mask, 0.001)
    k.box((0.36, 0.055, 0.36), (-0.22, -0.018, 0.735), mask, 0.018)                 # cụm máy ảnh
    for x, z in ((-0.305, 0.82), (-0.305, 0.65), (-0.135, 0.735)):
        k.lathe([(0, 0.0), (0.072, 0.0), (0.072, 0.030), (0, 0.030)], steel, (x, -0.074, z), "Y", 36)
        k.lathe([(0, 0.0), (0.056, 0.002), (0.056, 0.02), (0, 0.02)], glass, (x, -0.0785, z), "Y", 36)
    k.box((0.40, 0.050, 0.155), (-0.20, -0.004, -0.85), can, 0.010).box((0.38, 0.050, 0.155), (0.22, -0.004, -0.85), mask, 0.010)
    for i in range(9):
        k.ball((0.075 + i * 0.036, -0.030, -0.85), 0.009, glass, 8, (1, 0.4, 1))
    k.tube([(0.02, -0.02, 0.49), (0.10, -0.045, 0.50), (0.16, -0.03, 0.40)], 1.0, flex, n=6, radii=[0.03] * 3)
    k.box((0.060, 0.006, 0.86), (0.152, -0.004, -0.17), flex, 0.002).box((0.34, 0.006, 0.05), (0.0, -0.030, -0.735), flex, 0.002)
    for x, z in ((-0.42, 0.93), (0.42, 0.93), (-0.42, -0.93), (0.42, -0.74), (0.42, 0.56), (-0.42, 0.50), (0.21, -0.60)):
        k.lathe([(0, 0), (0.017, 0.001), (0.017, 0.010), (0, 0.010)], steel, (x, -0.018, z), "Y", 16)
        k.box((0.020, 0.002, 0.003), (x, -0.0185, z), mask).box((0.003, 0.002, 0.020), (x, -0.0185, z), mask)
    k.ob("xr_phone")
    cell = pouch_cell("xr_cell", 0.0, (0.52, 0.075, 1.12))
    cell.root.location = (-0.155, -0.010, -0.115)
    Q.Kit().box((0.93, 0.001, 1.93), (0, -0.068, 0), rime_mat("xr_rime", (0.465, 0.965), 0.30)).ob("xr_rime")
    S.track("core", lambda g: Vector((-0.155, -0.05, -0.12)))
    S.track("board", lambda g: Vector((0.02, -0.04, 0.05)))
    del f0


def bat_full(S):
    """Cực âm than chì: ion lithium vẫn nằm đầy giữa các lớp, không đi đâu cả."""
    CK.studio(S, cold=0.45)
    CK.electrodes(S)
    CK.separator()
    CK.solvent(S, n=120, warm=0.15)
    CK.stored(S, -1, share=0.97, warm=0.2)
    S.track("full", lambda g: Vector((-1.12, -0.5, 0.0)))


# ================================================================ C04, C05: pin ấm, ion bơi qua màng rồi chui vào cực dương; máy sáng lên
def bat_warm(S):
    f0 = S.f("C04", 0)
    CK.cell(S, lambda g: (g - f0) * 0.0060, warm=1.0, n=30)
    S.track("stream", lambda g: Vector((0.0, -0.30, 0.0)))


def bat_power(S):
    f0 = S.f("C05", 0)
    CK.cell(S, lambda g: 0.31 + (g - f0) * 0.0075, warm=1.1, n=34, crowd=120)
    S.track("gate", lambda g: Vector((0.72, -0.35, 0.0)))


def _stand(S, name, screen, *, frosty=0.0, pic="ivy", tilt=0.0):
    """Điện thoại dựng đứng trên mặt bàn đen bóng, phóng to 10 lần cho dễ đặt đèn."""
    ph = camera_phone(name, frosty=frosty, mode=pic, screen_fn=screen, S=S)
    S.move(ph.root, lambda g: Matrix.Translation((0, 0, 0.80)) @ Matrix.Rotation(math.radians(-7), 4, "X") @ Matrix.Rotation(math.radians(tilt), 4, "Z") @ Matrix.Scale(10, 4), scale=True)
    Q.Kit().box((9, 9, 0.05), (0, 2.0, -0.012), Q.grain("st_top", (0.018, 0.020, 0.024), (0.036, 0.039, 0.045), scale=3, bump=0.06, dist=0.002, rough=0.22, coat=0.5)).ob("st_table")
    S.track("phone", lambda g: Vector((0, 0, 0.80)))


def phone_on(S):
    f_pow = S.f("C05", "phone")
    _studio(S, at=(0, 0, 0.8), s=1.2, key=34)
    _stand(S, "on_phone", lambda g: 1.15 * s5((g - f_pow + 4) / 7.0), tilt=-14)


# ================================================================ C06: lạnh, chất lỏng đặc lại, ion bò
def bat_cold(S):
    f0, f_th = S.f("C06", 0), S.f("C06", "thickens")

    def phase(g):                                                                  # đang chạy thì khựng dần
        t = g - f0
        u = max(0.0, t - (f_th - f0))
        return 0.0060 * min(t, f_th - f0) + 0.0060 * 16 * (1 - math.exp(-u / 16)) + 0.00055 * u
    CK.cell(S, phase, warm=0.14, cold=1.0, n=34, crowd=260, share=0.9)
    S.track("syrup", lambda g: Vector((-0.30, -0.42, 0.0)))
    S.track("stream", lambda g: Vector((0.0, -0.30, 0.0)))


# ================================================================ C07, C08: cởi áo trước cửa cực dương
def _gate(S, cold):
    CK.studio(S, cold=cold)
    CK.electrodes(S)
    CK.stored(S, 1, share=0.16, seed=9, warm=1 - cold)
    CK.solvent(S, n=90, warm=1 - 0.88 * cold, x=(-1.3, 0.42), clear=lambda p: p[1] < 0.05 and abs(p[2]) < 0.62)


def bat_coat(S):
    f0, f_take = S.f("C07", 0), S.f("C07", "take")
    _gate(S, 0.0)

    def pos(g):
        a = s5((g - f0) / (f_take - 6 - f0))
        return Vector((mix_val(-0.55, 0.30, a) + 0.72 * s5((g - f_take - 13) / 20), -0.40, 0.012 * math.sin(g * 0.10) * (1 - s5((g - f_take) / 12))))
    CK.undress(S, pos, lambda g, i: s5((g - f_take + 4 - i * 4.5) / 24))
    S.track("ion", pos)
    S.track("gap", lambda g: Vector((0.52, -0.40, 0.0)))


def bat_queue(S):
    f0, f_off = S.f("C08", 0), S.f("C08", "off")
    _gate(S, 1.0)

    def pos(g):                                                                    # chen tới, bị bật lại
        t = max(0.0, g - f0)
        return Vector((0.255 + 0.030 * math.sin(t * 0.17) + 0.045 * s5((g - f_off + 10) / 10) * (1 - s5((g - f_off - 6) / 8)), -0.40, 0.008 * math.sin(t * 0.09)))

    def tug(g, i):
        if i != 1:
            return 0.0
        a, b = s5((g - f0 - 6) / 16) * (1 - s5((g - f0 - 24) / 5)), s5((g - f_off + 14) / 14) * (1 - s5((g - f_off - 4) / 5))
        return 0.55 * a + 0.95 * b
    CK.undress(S, pos, lambda g, i: 0.0, tug=tug, warm=0.35)
    rows = [(-0.42, -0.42, 0.30), (-0.44, -0.36, -0.32), (-0.98, -0.44, 0.02), (-0.10, 0.34, 0.36), (-0.62, 0.28, 0.04), (0.12, 0.30, -0.34), (-1.12, 0.10, 0.44), (-1.10, 0.05, -0.46), (0.20, -0.36, 0.72), (0.18, -0.34, -0.74), (-0.42, -0.10, 0.86), (-0.46, -0.10, -0.90)]
    for n, p in enumerate(rows):                                                   # hàng dài đứng chờ
        CK.undress(S, lambda g, p=p, n=n: Vector(p) + Vector((0.022 * math.sin((g - f0) * 0.15 + n), 0.010 * math.sin(g * 0.11 + n * 2), 0.012 * math.cos(g * 0.09 + n))), lambda g, i: 0.0, warm=0.3, name=f"q{n}")
    S.track("hero", lambda g: Vector((0.20, -0.40, 0.0)))
    S.track("queue", lambda g: Vector((-0.28, -0.30, 0.0)))


# ================================================================ C11: chạm nút chụp, đèn flash hút một luồng điện mạnh
def phone_flash(S):
    f_b = S.f("C11", "burst")
    _studio(S, cold=0.6, at=(0, 0, 0), s=1.0, key=30)
    back = Q.grain("fl_back", (0.030, 0.034, 0.042), (0.052, 0.058, 0.070), scale=70, bump=0.06, dist=0.0004, rough=0.42, metal=0.3, coat=0.25)
    ring, black = Q.grain("fl_ring", (0.36, 0.37, 0.38), (0.62, 0.63, 0.64), scale=80, bump=0.08, dist=0.0005, rough=0.24, metal=1.0), Q.col("fl_black", (0.008, 0.008, 0.010), rough=0.45)
    lens, dome = Q.col("fl_lens", (0.010, 0.012, 0.030), rough=0.04, coat=1.0), Q.clear_glass("fl_glass", (0.90, 0.93, 1.0))
    coat = Q.col("fl_coat", (0.055, 0.020, 0.115), rough=0.08, metal=0.6, coat=1.0)
    k = Q.Kit()
    k.box((3.2, 0.10, 4.2), (0.62, 0.060, -1.05), back, 0.05).box((1.62, 0.10, 1.62), (0, -0.020, 0), back, 0.05)
    for x, z in ((-0.36, 0.36), (-0.36, -0.36), (0.36, 0.0)):
        k.lathe([(0.30, 0.0), (0.315, 0.010), (0.315, 0.15), (0.30, 0.15)], ring, (x, -0.19, z), "Y", 72)
        k.lathe([(0.300, 0.0), (0.262, 0.006), (0.250, 0.030)], ring, (x, -0.19, z), "Y", 72)
        for i, (r, d) in enumerate(((0.250, 0.030), (0.205, 0.048), (0.165, 0.066), (0.130, 0.084))):   # vòng bậc trong ống kính
            k.lathe([(r, d), (r - 0.012, d + 0.004), (r - 0.045, d + 0.010), (r - 0.045, d + 0.018)], black if i % 2 == 0 else coat, (x, -0.19, z), "Y", 72)
        k.lathe([(0, 0.080), (0.045, 0.083), (0.088, 0.096), (0.088, 0.11)], lens, (x, -0.19, z), "Y", 48)
        k.lathe([(0, 0.004), (0.255, 0.004)], dome, (x, -0.19, z), "Y", 48)
    k.lathe([(0.105, 0.0), (0.112, 0.006), (0.112, 0.05), (0.105, 0.05)], ring, (0.40, -0.085, 0.52), "Y", 48)
    k.ob("fl_phone")
    led = Q.mat("fl_led", lambda n: R.solid(n, (0.62, 0.50, 0.20), rough=0.35, coat=0.6, glow=0.0))
    p = led.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value = (1.0, 0.93, 0.82, 1)
    q = Q.Kit()
    for i in range(6):                                                             # thấu kính Fresnel của đèn
        q.lathe([(0.016 * i, 0.0), (0.016 * i + 0.013, 0.005), (0.016 * i + 0.016, 0.0)], led, (0.40, -0.080, 0.52), "Y", 40)
    q.ob("fl_flash")

    def burst(g):
        t = g - f_b
        return 0.0 if t < 0 else min(1.0, t / 2.0) * math.exp(-max(0.0, t - 5) / 7.0)
    S.value(Q.glow(led), "default_value", lambda g: 26.0 * burst(g))
    li = BK.lamp((0.40, -0.55, 0.52), (0.0, 0.0, 0.0), 1.0, (1.0, 0.93, 0.84), 0.25)
    S.value(li.data, "energy", lambda g: 0.01 + 26.0 * burst(g))
    S.track("cams", lambda g: Vector((0.04, -0.10, 0.10)))
    S.track("led", lambda g: Vector((0.30, -0.10, 0.36)))


# ================================================================ C12: pin lạnh không kịp cấp · máy tắt · bản mạch bảo vệ ngắt
def bat_jam(S):
    f0 = S.f("C12", 0)
    CK.cell(S, lambda g: 0.10 + (g - f0) * 0.0006, warm=0.12, cold=1.0, n=40, crowd=170, share=0.95)
    S.track("jam", lambda g: Vector((0.05, -0.32, 0.0)))


def phone_off(S):
    f_shut = S.f("C12", "shuts")
    _studio(S, cold=0.8, at=(0, 0, 0.8), s=1.2, key=30)
    _stand(S, "off_phone", lambda g: 1.1 * (1 - s5((g - f_shut) / 4.0)), frosty=0.55, tilt=12)


def bat_guard(S):
    """Đầu viên pin: bản mạch bảo vệ. Dòng điện (vệt hổ phách trên đường đồng) dừng lại khi hai công tắc bán dẫn mở."""
    f0, f_p = S.f("C12", "shuts"), S.f("C12", "protect")
    _studio(S, cold=0.4, key=85)
    pcb = Q.grain("gd_pcb", (0.006, 0.050, 0.030), (0.012, 0.085, 0.052), scale=30, bump=0.05, dist=0.0005, rough=0.34, coat=0.5)
    cu, chip = Q.col("gd_cu", (0.80, 0.42, 0.16), rough=0.26, metal=1.0), Q.grain("gd_chip", (0.014, 0.015, 0.017), (0.032, 0.033, 0.036), scale=120, bump=0.2, dist=0.0005, rough=0.46)
    tin, ink = Q.col("gd_tin", (0.62, 0.62, 0.60), rough=0.24, metal=1.0), Q.col("gd_ink", (0.55, 0.56, 0.56), rough=0.6)
    ni, foil = Q.grain("gd_ni", (0.44, 0.43, 0.41), (0.70, 0.69, 0.66), scale=30, bump=0.2, dist=0.002, rough=0.30, metal=1.0), Q.grain("gd_foil", (0.018, 0.019, 0.022), (0.046, 0.048, 0.054), scale=16, bump=0.35, dist=0.006, rough=0.36, metal=0.55)
    cap, res = Q.col("gd_cap", (0.40, 0.25, 0.13), rough=0.4), Q.col("gd_res", (0.020, 0.021, 0.024), rough=0.3, coat=0.5)
    k = Q.Kit()
    k.box((3.6, 2.6, 0.62), (0, 1.75, -0.12), foil, 0.12)                           # thân pin phía sau
    k.box((3.1, 0.78, 0.05), (0, 0, 0), pcb, 0.008)
    for s in (-1, 1):                                                              # tai cực hàn điểm
        k.box((0.46, 0.95, 0.022), (s * 1.24, 0.34, 0.040), ni, 0.006)
        for a in range(6):
            k.ball((s * 1.24 + (a % 3 - 1) * 0.11, -0.02 + (a // 3) * 0.13, 0.052), 0.026, tin, 10, (1, 1, 0.25))
    for y in (-0.10, 0.10):
        k.box((2.06, 0.075, 0.006), (0, y, 0.028), cu, 0.002)
    for x in (-0.40, 0.40):                                                        # hai MOSFET
        k.box((0.44, 0.40, 0.115), (x, 0.0, 0.096), chip, 0.016).ball((x - 0.16, -0.14, 0.153), 0.018, ink, 10, (1, 1, 0.12))
        for a in range(4):
            for s in (-1, 1):
                k.box((0.050, 0.10, 0.022), (x - 0.15 + a * 0.10, s * 0.235, 0.040), tin, 0.006)
        for a in range(3):
            k.box((0.18 - 0.05 * a, 0.018, 0.001), (x + 0.02, 0.06 - 0.06 * a, 0.1545), ink)
    k.box((0.26, 0.22, 0.09), (0.0, -0.24, 0.074), chip, 0.012)
    for a in range(5):
        x = -0.92 + a * 0.46
        k.box((0.10, 0.055, 0.05), (x, 0.31, 0.052), cap if a % 2 else res, 0.006)
        for s in (-1, 1):
            k.box((0.028, 0.060, 0.054), (x + s * 0.050, 0.31, 0.053), tin, 0.006)
    k.ob("gd_board")
    am = Q.mat("gd_flow", lambda n: R.solid(n, (1.0, 0.36, 0.05), rough=0.4, glow=2.4))
    for i in range(16):                                                            # điện tích chạy trên đường đồng, đứng khựng rồi tắt
        ob, y = Q.Kit().box((0.060, 0.022, 0.006), (0, 0, 0), am, 0.002).ob(f"gd_e{i}"), (-0.10, 0.10)[i % 2]

        def at(g, i=i, y=y):
            t = min(g, f_p) - f0
            x = -1.02 + 2.04 * ((i / 16 + t * 0.011) % 1.0)
            return Matrix.Translation((x, y, 0.034)) @ Matrix.Scale(max(0.001, 1 - s5((g - f_p - (x + 1.0) * 2.0) / 5)), 4)
        S.move(ob, at, scale=True)
    S.track("switch", lambda g: Vector((0.0, -0.02, 0.06)))


# ================================================================ C14: sạc lúc đóng băng, lithium bám thành cành kim loại
def bat_plate(S):
    f0 = S.f("C14", "that")
    CK.studio(S, cold=0.7)
    CK.electrodes(S)
    CK.separator(y0=-0.35)
    CK.stored(S, -1, share=0.35, warm=0.2)
    CK.solvent(S, n=70, warm=0.2, x=(-0.10, 0.5))
    CK.dendrites(S, lambda g: s5((g - f0 + 14) / 62))
    rnd, me = R.rng(114), Q.shared("li", CK.ion_mesh)
    for i in range(26):                                                            # ion đi ngược về than chì rồi bám ngoài mặt
        y, z, d, end = rnd.uniform(-0.56, 0.4), rnd.uniform(-1.3, 1.3), rnd.uniform(-22, 34), rnd.uniform(-0.56, -0.30)
        S.move(Q.put(f"pl_{i}", me), lambda g, y=y, z=z, d=d, end=end: Matrix.Translation((mix_val(0.75, end, s5((g - f0 - d + 14) / 40)), y, z + 0.02 * math.sin(g * 0.1 + z))) @ Matrix.Scale(max(0.001, 1 - s5((g - f0 - d - 26) / 10)), 4), scale=True)
    S.track("crust", lambda g: Vector((-0.40, -0.35, 0.0)))
