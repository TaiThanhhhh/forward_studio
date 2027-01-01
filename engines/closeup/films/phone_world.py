"""Hai sân khấu ngoài thế giới rộng của phim phone: battery_lab (C09) và mars_night (C10)."""
import math

import body_kit as BK
import moves
import numpy as np
import places
import props as Q
import rig as R
import tug_parts as P
from clips_things import _text
from mathutils import Matrix, Vector
from phone_kit import TECH, TECH_SIZE, frost_mat, pouch_cell, rime_mat, s5


def _tester(S, name, at, percent, lit):
    """Máy đo xả pin: vỏ thép sơn, màn số bảy vạch đếm phần trăm, đui đèn sợi đốt trên nóc (đèn còn sáng = pin còn chạy)."""
    x, y, z = at
    k = Q.Kit()
    shell = Q.grain("ts_shell", (0.080, 0.090, 0.105), (0.130, 0.145, 0.165), scale=70, bump=0.12, dist=0.0004, rough=0.46)
    face, black = Q.grain("ts_face", (0.34, 0.35, 0.35), (0.48, 0.49, 0.49), scale=60, axis=(0.3, 1, 6), bump=0.06, dist=0.0003, rough=0.40, metal=0.8), Q.col("ts_black", (0.010, 0.011, 0.012), rough=0.30, coat=0.4)
    red, brass = Q.col("ts_red", (0.55, 0.020, 0.015), rough=0.35, coat=0.3), Q.col("ts_brass", (0.70, 0.48, 0.20), rough=0.28, metal=1.0)
    k.box((0.250, 0.150, 0.150), (0, 0, 0.083), shell, 0.008).box((0.236, 0.004, 0.136), (0, -0.0755, 0.083), face, 0.002)
    k.box((0.166, 0.004, 0.084), (-0.024, -0.0785, 0.098), black, 0.003)
    for sx in (-0.10, 0.10):
        for sy in (-0.055, 0.055):
            k.lathe([(0.010, 0), (0.012, 0.008), (0, 0.008)], black, (sx, sy, 0), "Z", 14)
    for sx, m in ((-0.090, red), (-0.050, black)):
        k.lathe([(0.0085, 0), (0.0095, 0.012), (0.0095, 0.018), (0, 0.018)], m, (sx, -0.077, 0.034), "Y", 18, Matrix.Translation((0, -0.017, 0)))
    k.lathe([(0, 0), (0.016, 0.001), (0.018, 0.014), (0, 0.014)], black, (0.092, -0.091, 0.062), "Y", 24)
    for q in range(-1, 2):
        k.box((0.0025, 0.002, 0.009), (0.092 + q * 0.0, -0.092, 0.069), face)
    k.lathe([(0.030, 0.158), (0.030, 0.166), (0.017, 0.170), (0.0165, 0.196), (0, 0.196)], brass, n=26)
    for q in range(4):
        k.lathe([(0.0165, 0.172 + q * 0.006), (0.0182, 0.175 + q * 0.006), (0.0165, 0.178 + q * 0.006)], brass, n=26)
    k.ob(name, None, at)
    glass = Q.clear_glass("ts_glass", (0.97, 0.97, 0.96))
    Q.Kit().lathe([(0.0150, 0.196), (0.0175, 0.208), (0.0290, 0.232), (0.0335, 0.252), (0.0290, 0.274), (0.0150, 0.286), (0, 0.288)], glass, n=36).ob(f"{name}_bulb", None, at)
    wire = Q.mat(f"{name}_fil", lambda n: R.solid(n, (0.30, 0.20, 0.12), rough=0.4, glow=0.0))
    wire.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.52, 0.16, 1)
    q = Q.Kit()
    q.tube([(-0.006, 0, 0.196), (-0.014, 0, 0.246)], 0.0007, brass, n=6).tube([(0.006, 0, 0.196), (0.014, 0, 0.246)], 0.0007, brass, n=6)
    q.tube([(-0.014 + 0.028 * i / 60, 0.0022 * math.cos(i * 1.6), 0.246 + 0.0022 * math.sin(i * 1.6)) for i in range(61)], 0.0007, wire, n=6)
    q.ob(f"{name}_wire", None, at).visible_shadow = False
    S.value(Q.glow(wire), "default_value", lambda g: 60.0 * lit(g))
    li = BK.lamp((x, y, z + 0.25), (x, y - 1, z + 0.2), 1.0, (1.0, 0.66, 0.34), 0.05)
    S.value(li.data, "energy", lambda g: 0.002 + 1.6 * lit(g))
    num = Q.col("ts_num", (0.02, 0.10, 0.05), rough=0.4)
    p = num.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.20, 1.0, 0.45, 1), 2.6
    for v in range(0, 101, 5):
        w = len(str(v)) * 0.0345
        ob = P.digits(str(v), num, (0, 0, 0), 0.046, f"{name}_{v}")
        S.move(ob, lambda g, v=v, w=w: Matrix.Translation((x + 0.018 - w, y - 0.0815, z + 0.076)) @ Matrix.Scale(1.0 if 5 * int(percent(g) / 5 + 1e-6) == v else 0.0001, 4), scale=True)
    _text("%", 0.044, num, (x + 0.040, y - 0.0812, z + 0.098))
    return (x - 0.090, y - 0.097, z + 0.034), (x - 0.050, y - 0.097, z + 0.034)


# ================================================================ C09: Phòng thí nghiệm pin — pin 0°F chỉ chạy được nửa vòng
def battery_lab(S):
    f0, f_only, f_half = S.f("C09", 0), S.f("C09", "gives"), S.f("C09", "half")
    places.sport_lab(S, time="evening", treadmill=None, bed=False, plates=False, people=False)
    by, bz, fx, wx = 0.45, 0.86, -0.30, 0.30
    tech_m = moves.stand("relaxed", seed=41, at=(0.02, 1.32, 0.0), yaw=0.0, size=TECH_SIZE, face="focus")
    S.person("tech", look=TECH, size=TECH_SIZE, seed=41,
             keys=[(f0, {**moves.mood("focus", 0.7), "look": tech_m.own((fx, 0.35, 0.98))}, 8), (f_half + 4, {**moves.mood("curious", 0.8), "look": tech_m.own((wx, 0.30, 0.98))}, 9)], **tech_m)
    S.track("freezer", lambda g: Vector((fx, by, bz + 0.22)))
    S.track("both", lambda g: Vector((0.0, by - 0.20, bz + 0.17)))
    if S.ghost:
        return
    k = Q.Kit()
    top = Q.grain("bl_top", (0.20, 0.21, 0.23), (0.30, 0.31, 0.33), scale=6.0, bump=0.08, dist=0.001, rough=0.34, coat=0.4)
    leg, white = Q.col("bl_leg", (0.10, 0.11, 0.13), rough=0.4, metal=0.6), Q.grain("bl_white", (0.52, 0.54, 0.56), (0.66, 0.68, 0.70), scale=30, bump=0.05, dist=0.0005, rough=0.36, coat=0.3)
    liner, gasket = Q.grain("bl_liner", (0.40, 0.46, 0.52), (0.60, 0.67, 0.73), scale=14, bump=0.25, dist=0.002, rough=0.45), Q.col("bl_gasket", (0.05, 0.055, 0.06), rough=0.7)
    steel = Q.grain("bl_steel", (0.44, 0.45, 0.46), (0.66, 0.67, 0.68), scale=60, bump=0.06, dist=0.0004, rough=0.28, metal=1.0)
    k.box((1.50, 0.80, 0.045), (0, by, bz - 0.0225), top, 0.006)
    for sx in (-0.69, 0.69):
        for sy in (-0.34, 0.34):
            k.box((0.045, 0.045, bz - 0.04), (sx, by + sy, (bz - 0.04) / 2), leg, 0.004)
    w, h, d, t, y1 = 0.44, 0.46, 0.34, 0.035, by + 0.10                             # tủ đông để bàn: vỏ dày, ruột bám tuyết
    for sx in (-1, 1):
        k.box((t, d, h), (fx + sx * (w - t) / 2, y1, bz + h / 2), white, 0.008).box((0.004, d * 0.94, h - 2 * t), (fx + sx * (w / 2 - t - 0.002), y1, bz + h / 2), liner)
    k.box((w, d, t), (fx, y1, bz + t / 2), white, 0.008).box((w, d, t), (fx, y1, bz + h - t / 2), white, 0.008).box((w, t, h), (fx, y1 + d / 2 - t / 2, bz + h / 2), white, 0.008)
    k.box((w - 2 * t, 0.004, h - 2 * t), (fx, y1 + d / 2 - t - 0.002, bz + h / 2), liner)
    k.box((w - 2 * t, d * 0.9, 0.004), (fx, y1, bz + t + 0.002), liner)
    yf = y1 - d / 2
    for sx in (-1, 1):                                                             # gioăng, khung cửa kính
        k.box((0.026, 0.020, h - 0.010), (fx + sx * (w / 2 - 0.020), yf - 0.010, bz + h / 2), gasket, 0.004)
    for sz in (0.022, h - 0.022):
        k.box((w - 0.010, 0.020, 0.026), (fx, yf - 0.010, bz + sz), gasket, 0.004)
    k.tube([(fx + w / 2 - 0.022, yf - 0.020, bz + 0.13), (fx + w / 2 - 0.022, yf - 0.050, bz + 0.15), (fx + w / 2 - 0.022, yf - 0.050, bz + 0.31), (fx + w / 2 - 0.022, yf - 0.020, bz + 0.33)], 0.006, steel, n=10, res=4)
    for q in range(9):                                                             # giá lưới trong tủ
        k.tube([(fx - 0.180 + q * 0.045, yf + 0.03, bz + 0.105), (fx - 0.180 + q * 0.045, y1 + 0.12, bz + 0.105)], 0.0018, steel, n=6)
    for q in range(2):
        k.tube([(fx - 0.185, yf + 0.05 + q * 0.18, bz + 0.102), (fx + 0.185, yf + 0.05 + q * 0.18, bz + 0.102)], 0.0024, steel, n=6)
    cells = {"cold": Vector((fx, y1 - 0.04, bz + 0.108)), "warm": Vector((wx, y1 - 0.04, bz + 0.002))}
    for c in cells.values():                                                       # đế kẹp pin
        k.box((0.090, 0.050, 0.014), (c.x, c.y, c.z + 0.007), leg, 0.003)
        for sx in (-1, 1):
            k.box((0.006, 0.030, 0.060), (c.x + sx * 0.046, c.y, c.z + 0.032), leg, 0.002)
    k.box((0.118, 0.006, 0.052), (fx, yf - 0.021, bz + h - 0.022 + 0.0), gasket, 0.003)   # ô hiện nhiệt độ trên khung cửa
    k.ob("bl_bench_freezer")
    num = Q.col("bl_num", (0.02, 0.06, 0.10), rough=0.4)
    p = num.node_tree.nodes["Principled BSDF"]
    p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (0.30, 0.75, 1.0, 1), 3.0
    P.digits("0", num, (fx - 0.030, yf - 0.0255, bz + h - 0.036), 0.028, "bl_zero")
    _text("\u00b0F", 0.030, num, (fx + 0.018, yf - 0.0255, bz + h - 0.022))
    Q.Kit().box((w - 0.05, 0.004, h - 0.05), (0, 0, 0), Q.clear_glass("bl_glass", (0.90, 0.95, 1.0))).ob("bl_door", None, (fx, yf - 0.008, bz + h / 2))
    Q.Kit().box((w - 0.05, 0.0004, h - 0.05), (0, 0, 0), rime_mat("bl_rime", (w / 2 - 0.025, h / 2 - 0.025), 0.42)).ob("bl_door_rime", None, (fx, yf - 0.0108, bz + h / 2))
    for key, c in cells.items():
        cell = pouch_cell(f"c09_{key}", 0.85 if key == "cold" else 0.0, (0.080, 0.012, 0.125))
        cell.root.location = c + Vector((0, 0, 0.0765))

    def cold_pc(g):
        return min(50.0, 50.0 * max(0.0, (g - f0) / (f_half - f0)) ** 0.9)

    def warm_pc(g):
        return min(100.0, 100.0 * max(0.0, (g - f0) / (f_half + 24 - f0)) ** 0.9)
    lit_c, lit_w = lambda g: (0.45 + 0.05 * math.sin(g * 1.9)) * (1 - s5((g - f_half + 2) / 9)), lambda g: 1.0
    wires = Q.Kit()
    red, black = Q.col("bl_wr", (0.50, 0.020, 0.016), rough=0.4), Q.col("bl_wk", (0.018, 0.019, 0.022), rough=0.4)
    for key, x, pc, lit in (("cold", fx, cold_pc, lit_c), ("warm", wx, warm_pc, lit_w)):
        plugs = _tester(S, f"c09_{key}_ts", (x, by - 0.27, bz), pc, lit)
        c = cells[key]
        for sx, m, plug in ((-1, red, plugs[0]), (1, black, plugs[1])):
            tab, side = c + Vector((sx * 0.026, -0.004, 0.147)), x - 0.20 - 0.02 * sx
            wires.box((0.010, 0.012, 0.020), tuple(tab), m, 0.002)
            pts = [tab, tab + Vector((-0.02, -0.03, 0.035)), Vector((side + 0.05, yf + 0.03, bz + 0.20)), Vector((side + 0.030, yf - 0.03, bz + 0.030)), Vector((side, by - 0.24, bz + 0.006)), Vector((x - 0.17, by - 0.40, bz + 0.006)), Vector(plug) + Vector((0, -0.05, -0.012)), Vector(plug)]
            wires.tube([tuple(v) for v in pts], 0.0024, m, n=8, res=6)
    wires.ob("bl_wires")
    mist = Q.steam(S, (fx, yf - 0.03, bz + 0.05), h=0.16, r=0.16, strength=0.22, name="c09_mist")
    mist.visible_shadow = False
    R.area((fx, yf + 0.05, bz + h - 0.045), (fx, y1, bz), 3.2, (0.50, 0.80, 1.0), 0.30).visible_camera = False
    R.area((0.45, by - 1.2, bz + 0.85), (0.05, by - 0.2, bz + 0.10), 9.0, (1.0, 0.84, 0.66), 0.9).visible_camera = False
    del f_only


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

    # Trực thăng Ingenuity: thân hộp bọc màng nhiệt bạc vàng, bốn chân sợi carbon, hai tầng cánh ngược chiều, tấm pin mặt trời trên đỉnh.
    # Mặt trước mở nắp cho thấy sáu viên pin trụ quấn màng sưởi, nệm bọt cách nhiệt vây quanh.
    k = Q.Kit()
    foil = Q.grain("ing_foil", (0.36, 0.30, 0.20), (0.82, 0.76, 0.62), scale=34, bump=0.85, dist=0.004, rough=0.24, metal=1.0)
    carbon = Q.grain("ing_carbon", (0.014, 0.015, 0.017), (0.040, 0.042, 0.046), scale=160, bump=0.12, dist=0.0004, rough=0.34, coat=0.5)
    metal, solar = Q.col("ing_metal", (0.56, 0.56, 0.56), rough=0.28, metal=1.0), Q.col("ing_solar", (0.012, 0.022, 0.070), rough=0.16, metal=0.4, coat=1.0)
    foam, sleeve = Q.grain("ing_foam", (0.46, 0.40, 0.30), (0.66, 0.60, 0.48), scale=90, bump=0.7, dist=0.002, rough=0.9), Q.col("ing_sleeve", (0.030, 0.090, 0.200), rough=0.32, coat=0.5)
    z0, W, D, H = 0.27, 0.150, 0.150, 0.200
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(sx * 0.058, sy * 0.058, z0 + 0.085), (sx * 0.150, sy * 0.150, z0 - 0.060), (sx * 0.272, sy * 0.272, 0.020)], 1.0, carbon, n=10, radii=[0.0075, 0.0065, 0.0048], res=3)
            k.lathe([(0, 0), (0.017, 0.003), (0.020, 0.010), (0.010, 0.018), (0, 0.019)], metal, (sx * 0.274, sy * 0.274, 0.006), "Z", 18)
    t = 0.007
    k.box((W, t, H), (0, D / 2, z0), foil, 0.003).box((W, D, t), (0, 0, z0 + H / 2), foil, 0.003).box((W, D, t), (0, 0, z0 - H / 2), foil, 0.003)
    for sx in (-1, 1):
        k.box((t, D, H), (sx * W / 2, 0, z0), foil, 0.003)
        k.box((0.013, D * 0.86, H * 0.94), (sx * (W / 2 - 0.010), 0.004, z0), foam, 0.004)
    k.box((W * 0.86, D * 0.86, 0.040), (0, 0.004, z0 + H / 2 - 0.024), foam, 0.005).box((W * 0.86, D * 0.86, 0.040), (0, 0.004, z0 - H / 2 + 0.024), foam, 0.005)
    k.box((W * 0.9, 0.012, H * 0.94), (0, D / 2 - 0.012, z0), foam, 0.003)
    rad, ln = 0.0175, 0.098
    for ix in (-1, 0, 1):                                                          # sáu viên trụ, ba viên một hàng
        for iy in (0, 1):
            c = (ix * 0.0375, -0.034 + iy * 0.038, z0 - ln / 2)
            k.lathe([(0, 0), (rad - 0.001, 0), (rad, 0.002), (rad, ln - 0.003), (rad - 0.0015, ln - 0.001)], sleeve, c, "Z", 36)
            k.lathe([(rad - 0.0015, ln - 0.001), (rad - 0.005, ln), (0.006, ln), (0.006, ln + 0.003), (0, ln + 0.003)], metal, c, "Z", 36)
        k.box((0.010, 0.050, 0.0012), (ix * 0.0375, -0.015, z0 + ln / 2 + 0.0042), metal)
    k.box((0.084, 0.009, 0.0012), (0, -0.034, z0 + ln / 2 + 0.0050), metal)
    k.tube([(0.040, -0.036, z0 + ln / 2 + 0.005), (0.056, -0.050, z0 + 0.040), (0.058, -0.045, z0 - 0.04), (0.054, -0.02, z0 - 0.07)], 0.0016, Q.col("ing_red", (0.5, 0.02, 0.015), rough=0.4), n=8, res=5)
    k.tube([(-0.040, -0.036, z0 + ln / 2 + 0.005), (-0.056, -0.050, z0 + 0.035), (-0.058, -0.045, z0 - 0.04), (-0.054, -0.02, z0 - 0.07)], 0.0016, Q.col("ing_blk", (0.015, 0.015, 0.017), rough=0.4), n=8, res=5)
    k.lathe([(0.012, z0 + H / 2), (0.012, z0 + 0.345), (0, z0 + 0.345)], carbon, n=20)   # trục, đầu cánh
    for rz, yaw, tw in ((z0 + 0.185, 0.35, 1), (z0 + 0.270, 1.92, -1)):
        k.lathe([(0.026, -0.012), (0.030, -0.004), (0.030, 0.010), (0.020, 0.018)], metal, (0, 0, rz), "Z", 28)
        for s in (0, math.pi):
            mx = Matrix.Translation((0, 0, rz)) @ Matrix.Rotation(yaw + s, 4, "Z")
            k.box((0.050, 0.016, 0.010), (0.045, 0, 0), metal, 0.002, mx=mx)
            rows = []
            for r in np.linspace(0.065, 0.600, 26):                                # cánh thật: bản rộng dần rồi thuôn, xoắn, mặt cắt cánh
                c = 0.030 + 0.042 * math.sin(min(1.0, (r - 0.065) / 0.30) * math.pi / 2) - 0.045 * max(0.0, (r - 0.34) / 0.26) ** 1.6
                a = math.radians(tw * (20 - 22 * (r - 0.065) / 0.535))
                sec = [(0.5, 0), (0.30, 0.040), (0.05, 0.062), (-0.25, 0.040), (-0.5, 0), (-0.25, -0.006), (0.05, -0.014), (0.30, -0.010)]
                rows.append([tuple(mx @ Vector((r, c * (u * math.cos(a) - v * math.sin(a)), c * (u * math.sin(a) + v * math.cos(a))))) for u, v in sec])
            k.add([v for row in rows for v in row], [(i * 8 + q, i * 8 + (q + 1) % 8, i * 8 + 8 + (q + 1) % 8, i * 8 + 8 + q) for i in range(25) for q in range(8)], carbon)
    k.box((0.425, 0.165, 0.007), (0, 0, z0 + 0.350), carbon, 0.002)
    for a in range(8):
        for b in range(3):
            k.box((0.049, 0.050, 0.002), (-0.182 + a * 0.052, -0.053 + b * 0.053, z0 + 0.3545), solar, 0.0008)
    k.lathe([(0.0022, z0 + 0.35), (0.0014, z0 + 0.46), (0, z0 + 0.462)], metal, (0.06, 0.05, 0), "Z", 8)
    k.ob("ingenuity")

    # Màng sưởi Kapton hổ phách quấn ngang thân sáu viên, sợi điện trở ấm dần lên
    kap = Q.col("ing_kapton", (0.62, 0.20, 0.020), rough=0.22, coat=0.8)
    heat_m = Q.mat("ing_heater", lambda n: R.solid(n, (0.60, 0.16, 0.03), rough=0.4, glow=0.0))
    heat_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.26, 0.035, 1)

    def wrap(o, z, n=8):                                                           # đường ôm mặt trước ba viên pin
        pts = []
        for ix in (-1, 0, 1):
            for q in range(n + 1):
                a = math.radians(200 + 140 * q / n)
                pts.append((ix * 0.0375 + (rad + o) * math.cos(a), -0.034 + (rad + o) * math.sin(a), z))
        return pts
    kh = Q.Kit()
    kh.grid([wrap(0.0006, z0 + dz) for dz in np.linspace(-0.030, 0.030, 5)], kap)
    kh.ob("ing_kapton")
    kw = Q.Kit()
    for q in range(6):
        kw.tube(wrap(0.0014, z0 - 0.024 + q * 0.0096), 0.0011, heat_m, n=6)
    kw.ob("ing_heater").visible_shadow = False
    S.value(Q.glow(heat_m), "default_value", lambda g: 0.55 * s5((g - f_warm + 6) / 26.0))
    box_z = z0

    # Gió bụi mỏng bay ngang qua chân trực thăng
    dust = Q.steam(S, (0.0, -0.55, 0.10), h=0.22, r=0.55, strength=0.30, name="mars_dust")
    dust.visible_shadow = False
    S.move(dust, lambda g: Matrix.Translation((-0.6 + 0.018 * (g - f0), -0.45, 0.08)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))

    # Đèn ấm bên trong khoang pin đối lập ánh xanh băng giá ngoài Sao Hoả
    core_l = R.area((0, -0.16, box_z), (0, 0.02, box_z), 0.05, (1.0, 0.46, 0.14), 0.10)
    S.value(core_l.data, "energy", lambda g: 0.05 + 0.22 * s5((g - f_warm + 6) / 26.0))
    moon_l = R.area((-2.5, -2.0, 3.2), (0, 0, 0.25), 55.0, (0.50, 0.72, 1.0), 2.4)
    rim_l = R.area((2.0, 2.5, 1.2), (0, 0, 0.25), 34.0, (0.85, 0.48, 0.28), 2.0)
    core_l.visible_camera = moon_l.visible_camera = rim_l.visible_camera = False

    S.track("heli", lambda g: Vector((0.0, 0.0, 0.30)))
    S.track("bay", lambda g: Vector((0.0, -0.045, box_z)))
