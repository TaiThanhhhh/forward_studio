"""Nơi chốn thể thao, phòng thử (D-057): sân băng, sân golf, phòng thí nghiệm thể thao, ống gió, thành cổ có đại bác. Dùng qua `places`."""
import math
import os
from types import SimpleNamespace as NS

import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from places_air import streaks
from places_in import oak, outside, shell
from places_kit import begin, dome, dust, fbm, field, grass, haze, hills, imported, _leafmat, lawn_mat, plane, plaster, scatter, skyline, soft, spread, stands, sunlight, tiles, TOWN, trees
from props import col, fabric, grain, Kit, put


def _lit(at, look, power, color, size, size_y=None, gloss=False):
    """Đèn mặt không hiện hình; gloss=True thì có vệt phản chiếu (đèn thật trong cảnh: đèn đường, đèn tiệm)."""
    li = R.area(at, look, power, color, size, size_y=size_y)
    li.visible_camera, li.visible_glossy = False, gloss
    return li


# ================================================================ sân băng
def _ice(name="ice"):
    """Mặt băng: trắng xanh, bóng mờ, chằng chịt vết lưỡi giày cong."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        cloudy = R._noise(nt, v, 0.7, 6, 0.6)
        nt.links.new(R._ramp(nt, cloudy, [(0.3, (0.40, 0.52, 0.60)), (0.7, (0.62, 0.71, 0.77))]), p.inputs["Base Color"])
        cuts = None
        for sc, w, off in ((0.9, 0.010, 0.0), (1.7, 0.012, 3.1), (3.4, 0.016, 7.7)):   # vết cong = đường đồng mức mảnh của nhiễu trơn
            q = R._noise(nt, R._coords(nt, (sc, sc * 0.55, 1)), 1.0, 0, 0.0)
            nt.nodes["Mapping"].name = f"cut{off}"
            nt.nodes[f"cut{off}"].inputs["Location"].default_value = (off, off * 2, 0)
            a = nt.nodes.new("ShaderNodeMath")
            a.operation, a.inputs[1].default_value = "PINGPONG", 0.035
            nt.links.new(q, a.inputs[0])
            b = nt.nodes.new("ShaderNodeMath")
            b.operation, b.inputs[1].default_value = "LESS_THAN", w * 0.16
            nt.links.new(a.outputs[0], b.inputs[0])
            if cuts is None:
                cuts = b.outputs[0]
            else:
                c = nt.nodes.new("ShaderNodeMath")
                c.operation = "MAXIMUM"
                nt.links.new(cuts, c.inputs[0])
                nt.links.new(b.outputs[0], c.inputs[1])
                cuts = c.outputs[0]
        nt.links.new(R._ramp(nt, cuts, [(0.0, (0.11, 0.11, 0.11)), (1.0, (0.62, 0.62, 0.62))]), p.inputs["Roughness"])
        R._bump(nt, p, cuts, 0.5, -0.0025)
        p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.35, 0.05
        return m
    return Q.mat(name, make)


def ice_rink(S, style="neighborhood", people=8):
    """Sân băng, gốc ở giữa mặt băng (z = 0), dài 56 m theo x, rộng 26 m theo y, ván quanh sân có kính.

    style = "neighborhood" (nhà băng khu phố: khung thép, đèn LED dài, ghế gỗ, quầy ca cao, xe mài băng) | "stadium" (nhà thi đấu tối, một vũng sáng ở gốc, vài trăm người) | "fair" (ngoài trời lúc chạng vạng: đèn dây, quầy hàng gỗ, cây thông)."""
    fair, big = style == "fair", style == "stadium"
    begin(S, far=600.0, exposure=0.42 if big else 0.32 if fair else 0.05)
    hx, hy, rad = 28.0, 13.0, 8.5
    if fair:
        dome(S, sun=(-30, 1), nishita=0.045, air=(0.24, 0.26, 0.40), sunny=(0.85, 0.50, 0.40), clouds=0.35, stars=0.12)
    else:
        S.sky((0.012, 0.014, 0.018) if big else (0.10, 0.11, 0.12), 1.0)
    rim = lambda d: [(math.copysign(hx - rad, math.cos(a)) + (rad + d) * math.cos(a), math.copysign(hy - rad, math.sin(a)) + (rad + d) * math.sin(a)) for a in np.linspace(0.001, math.tau + 0.001, 97)]
    k, ice = Kit(), _ice()
    k.add([(x, y, 0) for x, y in rim(0)[:-1]], [tuple(range(96))], ice, False)
    white, yel, cap = col("board_white", (0.62, 0.63, 0.64), rough=0.35, coat=0.3), col("kick_yellow", (0.62, 0.42, 0.03), rough=0.45), col("cap_blue", (0.03, 0.10, 0.26), rough=0.4)
    band = lambda z0, z1, d0, d1, m: k.grid([[(*a, z0), (*b, z1)] for a, b in zip(rim(d0), rim(d1))], m)
    band(0, 0.20, 0, 0, yel)
    band(0.20, 1.02, 0, 0, white)
    band(1.02, 1.02, 0, 0.12, cap)
    band(1.02, 0.0, 0.12, 0.12, white)
    if not fair:
        band(1.02, 2.35, 0.06, 0.06, Q.clear_glass("rink_glass", (0.94, 0.97, 0.97)))
        st = col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0)
        for i, (x, y) in enumerate(rim(0.06)):
            if i % 3 == 0:
                k.box((0.03, 0.03, 1.36), (x, y, 1.70), st)
        red, blue = col("line_red", (0.52, 0.03, 0.03), rough=0.12, coat=0.5), col("line_blue", (0.03, 0.11, 0.42), rough=0.12, coat=0.5)
        k.box((0.30, 2 * hy, 0.0012), (-9.0, 0, 0.0008), blue).box((0.30, 2 * hy, 0.0012), (9.0, 0, 0.0008), blue)
        if not big:
            k.grid([[(4.5 * math.cos(a) * q, 4.5 * math.sin(a) * q, 0.0012) for q in (0.988, 1.0)] for a in np.linspace(0, math.tau, 80)], blue).box((0.30, 2 * hy, 0.0012), (-20, 0, 0.0008), red)
    k.ob("rink")
    rnd = R.rng(15)
    if big:
        for n, c in (("n", lambda u: ((-34 + 68 * u, 16.5), (0, 1))), ("s", lambda u: ((34 - 68 * u, -16.5), (0, -1))), ("w", lambda u: ((-32.5, -14 + 28 * u), (-1, 0))), ("e", lambda u: ((32.5, 14 - 28 * u), (1, 0)))):
            stands(f"tier_{n}", c, rows=18, S=S, fill=0.30, seat=(0.05, 0.07, 0.15), seed=ord(n))
        k, tr = Kit(), col("truss", (0.06, 0.062, 0.068), rough=0.5, metal=0.6)
        for x in np.linspace(-30, 30, 9):
            k.tube([(x, -36, 17), (x, 0, 20), (x, 36, 17)], 0.14, tr, n=6).tube([(x, -36, 15.4), (x, 0, 18.4), (x, 36, 15.4)], 0.10, tr, n=6)
            for i in range(24):
                y = -34.5 + 3.0 * i
                k.tube([(x, y, 15.4 + 3 * (1 - abs(y) / 36)), (x, y + 1.5, 17 + 3 * (1 - abs(y + 1.5) / 36))], 0.05, tr, n=4)
        k.box((9, 5, 3.4), (0, 0, 14.5), tr, 0.1)                                    # khối màn hình treo giữa nhà
        for s in (-1, 1):
            k.box((7.6, 0.1, 2.6), (0, s * 2.52, 14.5), col("cube_screen", (0.05, 0.16, 0.26), glow=0.9), 0.02)
        k.ob("roof")
        for i, (x, y, p) in enumerate(((-7, -9, 6500), (8, -7, 5200), (0, 11, 6200))):
            import bpy  # noqa: PLC0415
            li = bpy.data.lights.new(f"follow{i}", "SPOT")
            li.energy, li.color, li.spot_size, li.spot_blend, li.shadow_soft_size = p, ((1.0, 0.93, 0.82), (1.0, 0.90, 0.78), (0.72, 0.85, 1.0))[i], 0.42, 0.35, 0.25
            R.aim(put(f"follow{i}", li, None, (x, y, 15.5)), (0, 0, 0.6))
        _lit((0, 0, 17), (0, 0, 0), 3600, (0.50, 0.64, 1.0), 40, 34)
        dust(S, (5, 5, 5), 160, (0.02, 0.01, 0.02), (0, 0, 2.4), 0.0022, (0.9, 0.95, 1.0), 1.4)
        haze(S, 14, 160)
        return NS(ice=ice, half=(hx, hy), pool=3.6)
    if not fair:                                                                   # nhà khung thép khu phố
        k, frame, clad, wood = Kit(), col("frame_blue", (0.05, 0.13, 0.20), rough=0.45), grain("cladding", (0.40, 0.41, 0.42), (0.52, 0.53, 0.54), scale=1.4, axis=(6, 6, 0.2), bump=0.5, dist=0.02, rough=0.5, metal=0.3), oak("bench_oak", (0.24, 0.155, 0.085), (0.42, 0.29, 0.17), "X")
        k.box((74, 40, 0.1), (0, 0, -0.06), grain("rubber_floor", (0.016, 0.016, 0.017), (0.045, 0.045, 0.047), scale=9, bump=0.25, dist=0.002, rough=0.72))
        for y in (-19.5, 19.5):
            k.box((74, 0.2, 5.5), (0, y, 5.2), clad).box((74, 0.25, 2.5), (0, y, 1.25), tiles("block_wall", (0.50, 0.49, 0.46), (0.30, 0.295, 0.28), (0.40, 0.20), 0.75, turn=(math.pi / 2, 0, 0)))
            for i in range(9):
                k.box((3.4, 0.12, 1.5), (-32 + 8 * i, y - math.copysign(0.12, y), 6.4), col("high_window", (0.72, 0.82, 0.95), glow=1.6)).box((3.5, 0.14, 0.06), (-32 + 8 * i, y - math.copysign(0.13, y), 6.4), frame)
        for x in (-36.5, 36.5):
            k.box((0.2, 40, 8), (x, 0, 4), clad)
        for i in range(10):                                                        # vì kèo cong gỗ dán
            x = -36 + 8 * i
            pts = [(x, 19.3 * math.sin(a), 5.6 + 5.2 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 22)]
            k.tube(pts, 0.22, oak("glulam", (0.30, 0.19, 0.10), (0.48, 0.33, 0.19), "Y"), n=4).box((0.35, 0.35, 5.6), (x, 19.2, 2.8), frame).box((0.35, 0.35, 5.6), (x, -19.2, 2.8), frame)
        k.grid([[(x, 19.6 * math.sin(a), 5.75 + 5.3 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 22)] for x in (-37, 37)], col("roof_inner", (0.42, 0.43, 0.43), rough=0.8))
        led = col("rink_led", (0.95, 0.97, 1.0), glow=8.0)
        for y in (-9, 0, 9):
            for i in range(9):
                k.box((3.0, 0.30, 0.08), (-32 + 8 * i, y, 9.6 - 0.011 * y * y), led, 0.01)
        for x in np.arange(-26, 27, 4.4):                                             # băng ghế, tủ đựng giày
            k.box((3.4, 0.36, 0.05), (x, 15.6, 0.46), wood, 0.008).box((0.06, 0.32, 0.44), (x - 1.4, 15.6, 0.22), frame).box((0.06, 0.32, 0.44), (x + 1.4, 15.6, 0.22), frame)
        sx = -8.5                                                                  # quầy ca cao nóng
        k.box((5.0, 0.7, 1.08), (sx, 16.6, 0.54), oak("oak_white", axis="Z"), 0.01).box((5.2, 0.85, 0.05), (sx, 16.6, 1.10), col("quartz", (0.62, 0.61, 0.58), rough=0.2), 0.006).box((5.2, 0.10, 0.55), (sx, 16.9, 2.85), col("stall_red", (0.40, 0.05, 0.035), rough=0.5), 0.01)
        for i in range(12):
            k.lathe([(0, 0), (0.030, 0), (0.040, 0.10), (0.038, 0.10)], col("cup_paper", (0.66, 0.65, 0.61), rough=0.6), (sx - 1.6 + 0.12 * i, 16.5, 1.125 + 0.0), n=16)
        for i in range(5):
            k.ball((sx - 2.0 + i, 16.6, 2.42), 0.075, col("bulb", (1.0, 0.80, 0.52), glow=16), 12).tube([(sx - 2.0 + i, 16.6, 2.5), (sx - 2.0 + i, 16.6, 3.0)], 0.006, frame)
        zx, zy = 17.5, 15.7                                                         # xe mài băng
        k.box((3.6, 1.9, 0.95), (zx, zy, 1.05), white, 0.14).box((1.5, 1.8, 0.85), (zx - 0.9, zy, 1.85), cap, 0.12).box((0.9, 1.9, 0.75), (zx + 2.0, zy, 0.62), white, 0.08).box((0.6, 0.7, 0.12), (zx + 0.9, zy, 1.75), col("seat_black", (0.02, 0.02, 0.022), rough=0.6), 0.04).box((0.12, 0.7, 0.6), (zx + 1.25, zy, 2.0), col("seat_black", (0.02, 0.02, 0.022)), 0.04)
        for x in (-1.1, 1.0):
            for y in (-0.92, 0.92):
                k.lathe([(0, -0.14), (0.26, -0.14), (0.42, -0.12), (0.44, 0), (0.42, 0.12), (0.26, 0.14), (0, 0.14)], col("tyre", (0.018, 0.018, 0.019), rough=0.78), (zx + x, zy + y, 0.44), "Y", 32)
        k.ob("hall")
        for y in (-9, 0, 9):
            _lit((0, y, 9.0), (0, y, 0), 1500, (0.95, 0.97, 1.0), 44, 0.8)
        soft((3.0, -5.0, 2.9), (0, 0, 1.1), 130, (1.0, 0.92, 0.84), 2.4)
        _lit((-3.0, 5.0, 3.6), (0, 0, 1.2), 160, (0.62, 0.78, 1.0), 1.6)
        haze(S, 22, 420)
    else:                                                                          # hội chợ mùa đông
        snow_ = grain("park_snow", (0.50, 0.55, 0.65), (0.74, 0.78, 0.85), scale=2.2, bump=0.45, dist=0.010, rough=0.88)
        plane("snow", -160, 160, -120, 200, snow_, -0.04)
        k, wood = Kit(), grain("stall_wood", (0.20, 0.115, 0.06), (0.38, 0.245, 0.14), scale=4, axis=(9, 9, 0.6), bump=0.35, dist=0.003, rough=0.75)
        for i in range(8):
            x, y = -24.5 + 7 * i, 18.0
            c = ((0.42, 0.06, 0.04), (0.05, 0.16, 0.14), (0.46, 0.29, 0.05))[i % 3]
            k.box((4.2, 0.10, 1.05), (x, y - 1.2, 0.52), wood, 0.006).box((4.5, 0.65, 0.06), (x, y - 1.25, 1.08), oak("oak_white", axis="X"), 0.006).box((4.2, 0.08, 2.5), (x, y + 1.2, 1.25), col("stall_glow", (0.70, 0.42, 0.20), rough=0.8, glow=0.35))
            for s in (-1, 1):
                k.box((0.10, 2.4, 2.5), (x + s * 2.1, y, 1.25), wood).box((5.0, 1.75, 0.07), (x, y + s * 0.80, 2.98), fabric(f"stall_top{i % 3}", c, 300), 0, (-s * 0.55, 0, 0)).box((5.02, 1.6, 0.10), (x, y + s * 0.84, 3.07), snow_, 0.04, (-s * 0.55, 0, 0))
            for j in range(9):
                k.ball((x - 1.8 + 0.45 * j, y - 1.55, 2.50 - 0.05 * math.sin(j * math.pi / 8)), 0.042, col("fairy", (1.0, 0.66, 0.32), glow=22), 8)
                k.box((0.22, 0.22, 0.20), (x - 1.8 + 0.45 * j, y - 1.2, 1.21), col(f"goods{(i + j) % 4}", ((0.45, 0.22, 0.08), (0.52, 0.06, 0.04), (0.60, 0.52, 0.36), (0.06, 0.20, 0.16))[(i + j) % 4], rough=0.6), 0.03)
        wire = col("post_iron", (0.020, 0.022, 0.024), rough=0.4, metal=0.5)
        for i in range(7):                                                         # đèn dây giăng ngang sân
            x = -24 + 8 * i
            for y in (-14.2, 14.2):
                k.tube([(x, y, 0), (x, y, 5.4)], 0.06, wire, n=8)
            pts = [(x, -14.2 + 28.4 * u, 5.3 - 1.3 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 34)]
            k.tube(pts, 0.009, wire, n=4)
            for q in pts[1:-1]:
                k.ball(Vector(q) - Vector((0, 0, 0.06)), 0.052, col("fairy", (1.0, 0.66, 0.32), glow=22), 7)
        k.ob("fair")
        trees(S, "firs", [(-34 + 4.8 * i, 27 + (i * 7) % 9, 0, rnd.uniform(0.9, 1.5)) for i in range(15)], "pine", "snowy", variants=2, wind=0)
        skyline("town", y=95, n=22, width=280, lit=0.42, tall=(2, 6), deep=50, sort=TOWN)
        for x in (-18, 0, 18):
            _lit((x, 14.5, 3.2), (x, 8, 0), 520, (1.0, 0.70, 0.40), 7, 0.6)
        _lit((-3.4, -3.0, 5.0), (0, 0, 0.9), 210, (1.0, 0.76, 0.50), 2.4)
        _lit((4.0, 5.5, 4.4), (0, 0, 1.0), 190, (0.50, 0.64, 1.0), 2.2)
        haze(S, 18, 260)
    for i in range(people):                                                        # người trượt vòng quanh gốc, giữ khoảng giữa trống
        r, ph, v = 7.6 + 0.75 * (i % 4), i * math.tau / people, 0.30 + 0.05 * (i % 3)

        def path(g, r=r, ph=ph, v=v):
            a = ph + v * (g / 30)
            return (1.55 * r * math.cos(a), r * math.sin(a), math.degrees(a) + 180, 0.62 * g / 30)
        Q.bystander(S, path, "walk", shirt=((0.45, 0.07, 0.04), (0.06, 0.14, 0.30), (0.58, 0.54, 0.45), (0.05, 0.24, 0.20), (0.55, 0.32, 0.05))[i % 5], pants=(0.04, 0.045, 0.06), hair=((0.40, 0.06, 0.04), (0.50, 0.48, 0.42), (0.05, 0.10, 0.22))[i % 3], seed=i, size=(1.0, 0.94, 0.66)[i % 3], name=f"skater{i}")
    return NS(ice=ice, half=(hx, hy))


# ================================================================ sân golf
def golf_course(S, time="morning", links=False, cart=True):
    """Sân golf: gốc = ô phát bóng (người đánh đứng ở gốc, bóng bay về +y), hồ có sương ở y 34–86, bãi cát, gò xanh và cờ ở y = 150, rừng cây hai bên. links = True: sân cổ Scotland ven biển, cỏ dài, nhà đá, biển xám.

    .z(x, y) = cao độ, .tee = z mặt ô phát bóng (0), .green = chân cờ, .ball = chỗ đặt bóng (0.55, −0.05, 0)."""
    sun = (-46, 19) if time == "morning" else (-50, 7) if time == "evening" else (-50, 40)
    begin(S, far=2500.0, exposure=0.34 if not links else 0.26)
    if links:
        dome(S, sun=(-40, 26), stops=[(0.0, (0.60, 0.65, 0.70)), (0.25, (0.44, 0.50, 0.57)), (1.0, (0.22, 0.28, 0.36))], air=(0.62, 0.67, 0.72), sunny=(0.95, 0.93, 0.88), clouds=0.75, lit=(0.95, 0.95, 0.94), shade=(0.36, 0.40, 0.46))
    else:
        dome(S, sun=sun, nishita=0.095, air=(0.82, 0.76, 0.68) if time == "morning" else (0.68, 0.74, 0.82), sunny=(2.3, 1.5, 0.85) if sun[1] < 25 else (1.5, 1.4, 1.2), clouds=0.38, lit=(1.5, 1.2, 0.95))
    way = lambda y: 6.0 * np.sin(np.asarray(y, float) * 0.021)
    pond = lambda x, y: ((x - 6) / 30) ** 2 + ((y - 60) / 25) ** 2

    def z(x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        r, d = np.hypot(x, y), abs(x - way(y))
        h = (fbm(x * 0.022, y * 0.022, 6, 5) - 0.5) * (9.0 if not links else 7.0) * np.clip((r - 7) / 40, 0, 1) * np.clip(0.35 + d / 34, 0, 1.3)
        h += (fbm(x * 0.12, y * 0.12, 9, 3) - 0.5) * (1.6 if links else 0.5) * np.clip((d - 12) / 10, 0, 1)
        if not links:
            h = np.where(pond(x, y) < 1.7, h * np.clip((pond(x, y) - 0.95) / 0.75, 0, 1) - 2.4 * np.clip(1.12 - pond(x, y), 0, 0.5) * 2, h)
        h += 1.6 * np.exp(-((x - way(150)) ** 2 + (y - 150) ** 2) / 190)
        for bx, by, br in ((-9, 137, 5.0), (11, 142, 4.4), (-13, 104, 6.0)):
            h -= 1.1 * np.exp(-(((x - bx - way(by)) / br) ** 2 + ((y - by) / (br * 0.7)) ** 2) ** 2)
        return h
    xs, ys = spread(8, 0.4, 900, 1.07), spread(14, 0.45, 900, 1.055)
    X, Y = np.meshgrid(xs, ys)
    Z = z(X, Y)

    def turf(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        a, b = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name, b.attribute_name = "cut", "sand"
        fine = R._noise(nt, v, 7, 6, 0.7)
        rough = R._ramp(nt, fine, [(0.3, (0.12, 0.105, 0.035) if links else (0.036, 0.060, 0.014)), (0.7, (0.30, 0.25, 0.105) if links else (0.115, 0.135, 0.035))])
        fair = R._ramp(nt, fine, [(0.3, (0.060, 0.090, 0.022) if links else (0.034, 0.090, 0.016)), (0.7, (0.135, 0.165, 0.050) if links else (0.090, 0.180, 0.036))])
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.inputs["Scale"].default_value = 0.055
        nt.links.new(v, wave.inputs["Vector"])
        mix = lambda f, c, d: _mix2(nt, f, c, d)
        shade = mix(R._ramp(nt, wave.outputs["Fac"], [(0.47, (0, 0, 0)), (0.53, (0.55, 0.55, 0.55))]) if not links else 0.0, fair, (0.115, 0.215, 0.046))
        nt.links.new(mix(b.outputs["Fac"], mix(a.outputs["Fac"], rough, shade), (0.62, 0.52, 0.36)), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 1.0
        R._bump(nt, p, R._noise(nt, v, 30, 5, 0.7), 0.7, 0.03)
        return m
    land = field("course", xs, ys, Z, Q.mat("golf_turf", turf))
    cut = np.clip((13.0 + 2.5 * np.sin(Y * 0.05) - abs(X - way(Y))) / 1.2, 0, 1) * ((Y > -6) & (Y < 172))
    sand = np.zeros_like(X)
    for bx, by, br in ((-9, 137, 5.0), (11, 142, 4.4), (-13, 104, 6.0)):
        sand = np.maximum(sand, np.clip((1.0 - (((X - bx - way(by)) / br) ** 2 + ((Y - by) / (br * 0.7)) ** 2)) * 6, 0, 1))
    for n, q in (("cut", cut), ("sand", sand)):
        land.data.attributes.new(n, "FLOAT", "POINT").data.foreach_set("value", q.reshape(-1).astype(np.float32))
    one = lambda x, y: float(z(np.array([x]), np.array([y]))[0])
    if not links:
        wm = Q.mat("pond", lambda n: R.solid(n, (0.016, 0.034, 0.030), rough=0.04, coat=0.5))
        plane("pond", -40, 50, 28, 92, wm, -0.55)
        k = Kit()
        reed = _leafmat("reed", (0.10, 0.11, 0.03), (0.30, 0.28, 0.09))
        rn = np.random.default_rng(4)
        for _ in range(16):
            a, q = rn.uniform(0, 6.28), rn.uniform(0.02, 0.22)
            p, t = Vector((q * math.cos(a), q * math.sin(a), 0)), rn.uniform(0.8, 1.5)
            k.tube([p, p + Vector((0.05 * math.cos(a), 0.05 * math.sin(a), t * 0.6)), p + Vector((0.22 * math.cos(a), 0.22 * math.sin(a), t))], 0.010, reed, n=3, radii=[1, 0.9, 0.2])
        c = k.ob("reed")
        S.move(c, lambda g: Matrix.Rotation(0.03 * math.sin(g / 30 * 1.6), 4, "X"))
        spots = []
        for a in np.linspace(0, math.tau, 190):
            q = 1.04 + 0.05 * math.sin(a * 9)
            if math.sin(a * 3.3) > -0.35:
                spots.append((6 + 30 * q * math.cos(a), 60 + 25 * q * math.sin(a), -0.62, a * 7, 0.7 + 0.5 * abs(math.sin(a * 11))))
        scatter("reeds", c, spots)
    grass(S, "tee_grass", (-7, 7, -8, 12), 170, 0.032 if not links else 0.05, falloff=7, z=z, colors=((0.040, 0.105, 0.018), (0.150, 0.255, 0.050)) if not links else ((0.075, 0.095, 0.028), (0.235, 0.235, 0.090)), wind=2)
    far_ = lambda x, y: abs(x - way(y)) > 13.5
    grass(S, "rough", (-34, 34, -6, 34), 9 if not links else 14, 0.34 if not links else 0.48, far_, falloff=60, z=z, colors=((0.05, 0.085, 0.018), (0.24, 0.23, 0.075)) if not links else ((0.16, 0.12, 0.04), (0.46, 0.36, 0.16)), wind=7 if not links else 16, seed=8)
    k = Kit()                                                                      # cờ, cọc phát bóng
    gx, gy = float(way(150)), 150.0
    gz = one(gx, gy)
    k.tube([(gx, gy, gz), (gx, gy, gz + 2.3)], 0.014, col("flagpole", (0.75, 0.74, 0.70), rough=0.4), n=8)
    for s in (-1, 1):
        k.ball((s * 1.75, 0.35, 0.05), 0.055, col("tee_marker", (0.05, 0.16, 0.34) if not links else (0.45, 0.42, 0.36), rough=0.35, coat=0.5), 18)
    k.ob("course_kit")
    flag = put("flag", Kit().grid([[(0.62 * u, 0, 2.28 - 0.42 * v) for v in np.linspace(0, 1, 5)] for u in np.linspace(0, 1, 12)], col("flag_red", (0.62, 0.04, 0.02), rough=0.7)).mesh(Q.tagged("flag")))
    S.move(flag, lambda g: Matrix.Translation((gx, gy, gz)) @ Matrix.Rotation(0.5 + 0.22 * math.sin(g / 30 * 2.7), 4, "Z"))
    rnd = R.rng(12)
    if not links:
        spots = [(s * rnd.uniform(24, 60) + float(way(y)) * 1.0 + (22 if s > 0 and 30 < y < 92 else 0), y) for s in (-1, 1) for y in np.arange(-12, 190, 7.5)]
        trees(S, "oaks", [(x, y, one(x, y) - 0.1, rnd.uniform(1.0, 1.7)) for i, (x, y) in enumerate(spots) if i % 3], "oak", variants=2)
        trees(S, "pines", [(x, y, one(x, y) - 0.1, rnd.uniform(1.0, 1.7)) for i, (x, y) in enumerate(spots) if i % 3 == 0] + [(-60 + 6 * i, 205 + (i * 5) % 14, 2, 1.8) for i in range(22)], "pine", variants=2)
        hills("back", lawn_mat("farhill", (0.030, 0.050, 0.020), (0.085, 0.105, 0.045), 0.1), y=620, height=95, width=2600, seed=8, scale=0.0034, depth=420)
        if cart:                                                                   # xe điện chở gậy
            k, st, w = Kit(), col("cart_steel", (0.05, 0.052, 0.056), rough=0.4, metal=0.6), col("cart_white", (0.62, 0.62, 0.60), rough=0.25, coat=0.6)
            k.box((1.18, 2.25, 0.24), (0, 0, 0.42), w, 0.08).box((1.16, 0.55, 0.42), (0, -0.92, 0.62), w, 0.12, (0.18, 0, 0)).box((1.10, 0.48, 0.16), (0, 0.22, 0.74), col("cart_seat", (0.40, 0.35, 0.27), rough=0.6), 0.05).box((1.10, 0.12, 0.45), (0, 0.50, 0.98), col("cart_seat", (0.40, 0.35, 0.27)), 0.05, (-0.15, 0, 0)).box((1.24, 1.75, 0.06), (0, -0.05, 1.88), w, 0.03)
            for sx in (-1, 1):
                for a, b in ((-0.85, -0.62), (0.62, 0.55)):
                    k.tube([(sx * 0.54, a, 0.80), (sx * 0.55, b, 1.86)], 0.016, st, n=8)
                for y in (-0.80, 0.78):
                    k.lathe([(0, -0.09), (0.12, -0.09), (0.13, -0.08), (0.22, -0.09), (0.235, 0), (0.22, 0.09), (0, 0.09)], col("tyre", (0.018, 0.018, 0.019), rough=0.78), (sx * 0.54, y, 0.235), "X", 28).lathe([(0.12, 0.094), (0, 0.098)], w, (sx * 0.54, y, 0.235), "X", 24)
            k.lathe([(0, 0), (0.13, 0), (0.14, 0.80), (0.12, 0.80)], fabric("golf_bag", (0.05, 0.10, 0.16), 500), (0.25, 0.98, 0.62), n=20)
            for i in range(6):
                a = i * 1.05
                k.tube([(0.25 + 0.05 * math.cos(a), 0.98 + 0.05 * math.sin(a), 1.2), (0.25 + 0.09 * math.cos(a), 0.98 + 0.09 * math.sin(a), 1.62 + 0.05 * (i % 3))], 0.006, col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), n=6).box((0.075, 0.03, 0.05), (0.25 + 0.10 * math.cos(a), 0.98 + 0.09 * math.sin(a), 1.65 + 0.05 * (i % 3)), st, 0.012)
            q = k.ob("cart", None, (5.4, 6.5, one(5.4, 6.5)))
            q.rotation_euler = (0, 0, 2.5)
        Q.bystander(S, lambda _g: (-6.2, 9.5, 25, 0), "stand", shirt=(0.55, 0.52, 0.45), pants=(0.16, 0.14, 0.10), seed=2, name="partner")
    else:                                                                          # biển xám, nhà đá, người mũ nồi
        sea = Q.mat("sea", lambda n: R.solid(n, (0.055, 0.085, 0.095), rough=0.16, noise=0.5, scale=0.3))
        plane("sea", -2200, -46, -300, 2200, sea, -1.6)
        plane("sea2", -2200, 2200, 260, 2200, sea, -1.6)
        k, stone, slate = Kit(), tiles("club_stone", (0.33, 0.30, 0.25), (0.20, 0.185, 0.16), (0.42, 0.20), 0.9, turn=(math.pi / 2, 0, 0)), grain("slate", (0.055, 0.062, 0.072), (0.12, 0.13, 0.145), scale=10, bump=0.8, dist=0.01, rough=0.8)
        for x, w, h in ((0, 15, 5.2), (-10.5, 7, 6.8)):
            k.box((w, 9, h), (x, 4.5, h / 2), stone)
            for s in (-1, 1):
                k.box((w + 0.5, 5.9, 0.18), (x, 4.5 + s * 2.4, h + 1.45), slate, 0, (-s * 0.56, 0, 0))
            for i in range(int(w / 2.6)):
                for q in (1.6, 4.0) if h > 6 else (1.6,):
                    k.box((1.0, 0.1, 1.5), (x - w / 2 + 1.5 + 2.5 * i, -0.02, q + 0.3), col("sash", (0.52, 0.50, 0.44), rough=0.55), 0.01).box((0.86, 0.1, 1.34), (x - w / 2 + 1.5 + 2.5 * i, -0.04, q + 0.3), col("pane_dark", (0.03, 0.04, 0.05), rough=0.05, coat=1.0))
            k.box((1.3, 0.9, 2.4), (x + w / 2 - 1.2, 4.5, h + 3.1), stone)
        k.ob("clubhouse", None, (26, 60, one(26, 60) - 0.4)).rotation_euler = (0, 0, -0.35)
        for i, (x, y, a) in enumerate(((-3.0, 8.6, 20), (-4.0, 9.2, -15), (4.8, 10.5, 35), (6.0, 11, -30))):
            Q.bystander(S, lambda g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.13, 0.10, 0.065), (0.09, 0.085, 0.075), (0.16, 0.12, 0.08), (0.10, 0.11, 0.09))[i], pants=(0.10, 0.085, 0.06), hair=(0.11, 0.09, 0.065), seed=i, size=(1, 1, 0.98, 0.78)[i], name=f"tweed{i}")
    if links:
        sunlight((-40, 30), 1.6, (1.0, 0.96, 0.90), 3.0)
    else:
        sunlight(sun, 4.8, (1.0, 0.82, 0.58) if sun[1] < 25 else (1.0, 0.93, 0.82), 0.6)
    soft((2.8, -4.4, 2.6), (0, 0, 1.1), 75, (1.0, 0.92, 0.82), 2.6)
    _lit((-2.6, 3.6, 3.0), (0, 0, 1.2), 70, (0.72, 0.86, 1.0), 1.5)
    dust(S, (6, 8, 3), 60, (0.05, 0.03, 0.02), (0, 0.5, 1.3), 0.002, (1.0, 0.90, 0.68), 0.8)
    haze(S, 22, 420 if not links else 700, 0.94)
    return NS(z=one, tee=0.0, green=Vector((gx, gy, gz)), ball=Vector((0.55, -0.05, 0)), flag=flag)


def _mix2(nt, fac, a, b):
    from places_kit import _mix  # noqa: PLC0415
    return _mix(nt, fac, a, b)


# ================================================================ phòng thí nghiệm thể thao
def _graph(k, t, w, h, seed, tone=0):
    """Màn hình phần mềm đo (ảnh của scripts/films/screens.py: lưới, trục số, đơn vị). t = ma trận tâm màn (x sang phải người xem, mặt −y)."""
    import bpy  # noqa: PLC0415
    k.box((w + 0.03, 0.028, h + 0.03), (0, 0.016, 0), col("frame_black", (0.022, 0.023, 0.025), rough=0.4), 0.004, mx=t)
    n = (seed + tone) % 3
    m = bpy.data.materials.get(f"lab_screen{n}")
    if not m:
        m = R.solid(f"lab_screen{n}", (0.01, 0.01, 0.012), rough=0.25)
        nt = m.node_tree
        p, tx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "screens", f"screen_{n}.png"), check_existing=True)
        nt.links.new(tx.outputs["Color"], p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = 1.3
    ob = R.mesh_from(f"screen{seed}", [tuple(t @ Vector((x * w / 2, -0.0008, z * h / 2))) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], m)
    uv = ob.data.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", (0, 0, 1, 0, 1, 1, 0, 1))


def sport_lab(S, time="day", treadmill="center", bed=False, plates=True, people=True):
    """Phòng thí nghiệm vận động hiện đại: sàn sáng có tấm đo lực chìm, giàn camera bắt chuyển động vòng đèn, màn đồ thị lớn, bàn máy tính, vách kính, cửa sổ rộng bên trái.

    treadmill = "center" (gốc ở giữa băng, mặt băng z = 0.185) | "back" | None. bed = giường nệm khám bên phải (mặt nệm z = 0.72, tâm .bed). time = "day" | "evening" | "dim" (tối, chỉ màn hình và đèn camera)."""
    dim, even = time == "dim", time in ("evening", "dim")
    begin(S, far=300.0, exposure=0.45 if dim else 0.22 if even else 0.08)
    outside(S, "city", "evening" if even else "day", 2, (-1, 0))
    x0, x1, y0, y1, h = -4.2, 4.2, -5.2, 4.4, 3.5
    wal, deep = plaster("lab_wall", (0.60, 0.61, 0.61)), plaster("lab_deep", (0.085, 0.125, 0.150))
    shell(S, x0, x1, y0, y1, h, {"N": deep, "S": wal, "E": wal, "W": wal}, grain("lab_floor", (0.33, 0.34, 0.345), (0.44, 0.45, 0.455), scale=60, bump=0.03, rough=0.22, coat=0.4), windows=[("W", -3.6, 2.6, 0.7, 3.0, 4, 0)], doors=[("E", -4.4, -3.4, 2.15)], ceiling=col("lab_ceiling", (0.10, 0.105, 0.11), rough=0.8), skirting=col("skirt_dark", (0.05, 0.052, 0.056), rough=0.5))
    k, blk, st = Kit(), col("frame_black", (0.022, 0.023, 0.025), rough=0.4), col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0)
    if plates:
        for i in range(2):
            y = -0.62 + 0.0 + 0.62 * i if treadmill != "center" else -2.1 + 0.62 * i
            k.box((0.42, 0.60, 0.004), (0.0, y, 0.0025), col("force_plate", (0.10, 0.105, 0.11), rough=0.55, metal=0.3), 0.002).box((0.44, 0.62, 0.003), (0.0, y, 0.001), st, 0.001)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    k.lathe([(0.008, 0.0048), (0, 0.005)], st, (sx * 0.18, y + sy * 0.27, 0), n=10)
        for s in (-1, 1):                                                          # băng keo chỉ đường đi
            k.box((0.045, 6.5, 0.001), (s * 0.75, -1.2, 0.0012), col("tape", (0.05, 0.42, 0.48), rough=0.5))
    for x in (-3.4, 3.4):                                                           # giàn nhôm
        k.box((0.06, y1 - y0 - 0.2, 0.06), (x, (y0 + y1) / 2, h - 0.42), st, 0.004)
    for y in (-3.6, 0.2, 3.7):
        k.box((6.86, 0.06, 0.06), (0, y, h - 0.42), st, 0.004)
        for x in (-3.4, 3.4):
            k.tube([(x, y, h - 0.42), (x, y, h)], 0.012, st, n=8)
    for x, y in ((-3.4, 3.4), (-1.3, 3.7), (1.3, 3.7), (3.4, 3.4), (-3.4, 0.2), (3.4, 0.2), (-3.4, -3.2), (3.4, -3.2)):   # camera vòng LED đỏ
        aim = (Vector((0, 0, 1.0)) - Vector((x, y, h - 0.62))).normalized().to_track_quat("-Y", "Z").to_matrix().to_4x4()
        t = Matrix.Translation((x, y, h - 0.62)) @ aim
        k.box((0.105, 0.12, 0.105), (0, 0.03, 0), blk, 0.012, mx=t).lathe([(0.052, -0.030), (0.052, -0.040), (0.026, -0.040)], col("cam_ring", (1.0, 0.06, 0.03), glow=6.0), axis="Y", n=28, mx=t).lathe([(0.025, -0.038), (0.025, -0.055), (0.021, -0.055), (0, -0.046)], col("cam_lens", (0.01, 0.01, 0.02), rough=0.03, coat=1.0), axis="Y", n=24, mx=t).tube([(x, y, h - 0.45), (x, y, h - 0.56)], 0.012, blk, n=8)
    _graph(k, Matrix.Translation((-0.95, y1 - 0.06, 1.95)), 1.75, 0.98, 3)
    _graph(k, Matrix.Translation((1.05, y1 - 0.06, 1.95)), 1.75, 0.98, 8, 1)
    k.box((4.4, 0.75, 0.035), (0.05, y1 - 0.50, 0.75), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X", 0.5), 0.006)
    for x in (-2.0, 0.05, 2.1):
        k.box((0.05, 0.62, 0.73), (x, y1 - 0.50, 0.365), blk, 0.004)
    for i, x in enumerate((-1.35, -0.55, 1.25)):
        _graph(k, Matrix.Translation((x, y1 - 0.42, 1.05)) @ Matrix.Rotation(0.12 * (i - 1), 4, "Z"), 0.58, 0.34, 20 + i, i)
        k.box((0.05, 0.03, 0.14), (x, y1 - 0.38, 0.84), blk).box((0.42, 0.14, 0.014), (x, y1 - 0.72, 0.775), blk, 0.004)
    for i in range(3):                                                             # tủ thiết bị, xe đẩy, dây cáp dán sàn
        k.box((0.60, 0.62, 1.85), (3.72, 1.2 + 0.66 * i, 0.93), col("rack_lab", (0.15, 0.155, 0.165), rough=0.4, metal=0.4), 0.01)
        for j in range(7):
            k.box((0.006, 0.52, 0.18), (3.415, 1.2 + 0.66 * i, 0.22 + 0.23 * j), blk, 0.003)
            for q in range(5):
                k.box((0.004, 0.012, 0.006), (3.411, 1.0 + 0.66 * i + 0.05 * q, 0.27 + 0.23 * j), col(f"rack_led{(i + j + q) % 3}", ((0.1, 1.0, 0.4), (0.15, 0.5, 1.0), (1.0, 0.4, 0.05))[(i + j + q) % 3], glow=6.0))
    k.tube([(3.4, 1.6, 0.012), (2.2, 1.3, 0.012), (1.1, 0.6, 0.012), (0.45, 0.2, 0.012)], 0.009, blk, n=6, res=8).box((0.62, 0.46, 0.03), (-2.55, 2.55, 0.84), st, 0.006).box((0.62, 0.46, 0.03), (-2.55, 2.55, 0.30), st, 0.006)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.tube([(-2.55 + sx * 0.28, 2.55 + sy * 0.20, 0.06), (-2.55 + sx * 0.28, 2.55 + sy * 0.20, 0.95)], 0.012, st, n=8).ball((-2.55 + sx * 0.28, 2.55 + sy * 0.20, 0.035), 0.035, blk, 12)
    for i in range(3):
        k.box((3.8, 0.10, 0.04), (0, -3.2 + 2.6 * i, h - 0.10), blk).box((3.76, 0.075, 0.01), (0, -3.2 + 2.6 * i, h - 0.123), col("lab_led", (0.92, 0.96, 1.0), glow=0.6 if dim else 8.0))
    bedat = None
    if bed:
        bx, by = 1.45, 0.15
        k.box((0.68, 1.95, 0.10), (bx, by, 0.67), col("vinyl_teal", (0.05, 0.20, 0.23), rough=0.42), 0.04).box((0.62, 1.88, 0.05), (bx, by, 0.60), blk, 0.01)
        for sy in (-1, 1):
            k.box((0.05, 0.05, 0.56), (bx - 0.26, by + sy * 0.78, 0.30), st, 0.004).box((0.05, 0.05, 0.56), (bx + 0.26, by + sy * 0.78, 0.30), st, 0.004).box((0.57, 0.04, 0.04), (bx, by + sy * 0.78, 0.16), st)
        bedat = Vector((bx, by, 0.72))
    k.ob("lab")
    top, by = 0.768, y1 - 0.50                                                      # đồ quét thật trên bàn dài: kính hiển vi, chai lọ, giấy bút
    imported("industrial_microscope", 0.50, (2.02, by, top), 0.35)
    imported("chemistry_set", None, (0.36, by + 0.10, top), 0.0)
    imported("office_notepads", None, (-0.95, by - 0.18, top), 0.3, part="yellow_pad")
    imported("office_notepads", None, (1.72, by - 0.20, top), -0.2, part="a4_stack")
    imported("stationery_supplies", None, (-0.96, by + 0.08, top), 0.0, part="pencilcup")
    lap = Q.laptop("trolley_laptop")
    lap.root.location, lap.root.rotation_mode, lap.root.rotation_euler = (-2.55, 2.55, 0.856), "XYZ", (0, 0, 0.5)
    tm = None
    if treadmill:
        tm = Q.treadmill("lab_treadmill", (0, 0, 0) if treadmill == "center" else (-2.3, 0.6, 0), 0 if treadmill == "center" else 60)
    if people:
        for i, (x, y, a) in enumerate(((-1.3, 3.0, 175), (2.35, 2.6, 60))):
            Q.bystander(S, lambda _g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.62, 0.62, 0.60), (0.06, 0.16, 0.20))[i], pants=(0.05, 0.06, 0.09), seed=i, name=f"researcher{i}")
    if dim:
        _lit((-0.95, y1 - 0.2, 1.95), (0, 0, 1.0), 26, (0.35, 0.80, 0.95), 1.6, 0.9)
        _lit((1.05, y1 - 0.2, 1.95), (0, 0, 1.0), 26, (1.0, 0.62, 0.36), 1.6, 0.9)
        soft((1.8, -3.4, 2.4), (0, 0, 1.0), 26, (0.72, 0.84, 1.0), 1.6)
    else:
        for i in range(3):
            _lit((0, -3.2 + 2.6 * i, h - 0.14), (0, -3.2 + 2.6 * i, 0), 70, (0.95, 0.97, 1.0), 3.6, 0.10)
        _lit((x0 + 0.1, -0.5, 1.9), (0, 0, 1.0), 60 if even else 190, (0.60, 0.62, 1.0) if even else (0.92, 0.96, 1.0), 6.0, 2.2)
        soft((2.0, -4.0, 2.6), (0, 0, 1.1), 62, (1.0, 0.90, 0.80), 2.2)
        if not even:
            sunlight((-104, 34), 4.0, (1.0, 0.92, 0.80), 0.8)
    dust(S, (5, 5, 2.6), 50, (0.01, 0.01, 0.012), (0, 0, 1.4), 0.0014, (0.9, 0.95, 1.0), 0.9)
    return NS(treadmill=tm, bed=bedat, screens=(Vector((-0.95, y1 - 0.06, 1.95)), Vector((1.05, y1 - 0.06, 1.95))))


# ================================================================ ống gió
def wind_tunnel(S, kind="vertical", wind=22.0, treadmill=True):
    """Ống gió. kind:

    "vertical" — buồng bay trong nhà bằng kính (đường kính 4.3 m): gốc = tâm người đang nằm trên gió, lưới thép ở z = −1.35, hành lang người xem quanh kính, vệt gió bay lên.
    "sport"    — ống gió thể thao: gốc trên băng chạy (mặt băng .top), quạt lớn sau lưới tổ ong ở +y hút gió từ trước mặt người (−y) ra sau; vách phải là kính có bàn điều khiển.
    "model"    — như sport nhưng không có máy chạy, giữa ống có cần đỡ mảnh: đặt vật thử (bóng golf, xe) ở .mount.
    wind = tốc độ gió (m/s) của vệt gió; .fan = cánh quạt."""
    begin(S, far=120.0, exposure=0.18)
    S.sky((0.02, 0.026, 0.034), 1.0)
    st, dark, blk = col("alu_rib", (0.42, 0.43, 0.44), rough=0.32, metal=1.0), col("tunnel_dark", (0.045, 0.052, 0.060), rough=0.5, metal=0.4), col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    if kind == "vertical":
        k, r, zf = Kit(), 2.15, -1.35
        gl = Q.clear_glass("chamber_glass", (0.90, 0.95, 0.96))
        k.lathe([(r, zf), (r, zf + 4.4)], gl, n=48).lathe([(r + 0.02, zf - 0.02), (r + 0.14, zf - 0.02), (r + 0.14, zf + 0.14), (r + 0.02, zf + 0.14), (r + 0.02, zf - 0.02)], st, n=48)
        k.lathe([(r, zf + 4.4), (r + 0.10, zf + 4.45), (r + 0.55, zf + 7.2), (r + 0.6, zf + 9.5)], col("diffuser", (0.52, 0.54, 0.56), rough=0.35), n=48).lathe([(r + 0.02, zf + 4.30), (r + 0.16, zf + 4.30), (r + 0.16, zf + 4.52), (r + 0.02, zf + 4.52), (r + 0.02, zf + 4.30)], st, n=48)
        for i in range(12):
            a = i * math.tau / 12 + 0.13
            k.box((0.045, 0.06, 4.4), ((r + 0.03) * math.cos(a), (r + 0.03) * math.sin(a), zf + 2.2), st, 0.005, (0, 0, a))
        led = col("ring_led", (0.20, 0.62, 1.0), glow=9.0)
        for z in (zf + 0.17, zf + 4.25):
            k.lathe([(r + 0.05, z - 0.02), (r + 0.09, z - 0.02), (r + 0.09, z + 0.02), (r + 0.05, z + 0.02), (r + 0.05, z - 0.02)], led, n=60)
        for i in range(62):                                                        # lưới dây thép căng
            q = -r + 2 * r * (i + 0.5) / 62
            w = math.sqrt(max(0, r * r - q * q))
            k.tube([(q, -w, zf), (q, w, zf)], 0.0024, st, n=4).tube([(-w, q, zf + 0.004), (w, q, zf + 0.004)], 0.0024, st, n=4)
        k.lathe([(r, zf - 0.05), (r - 0.10, zf - 1.4), (r - 0.45, zf - 3.6)], dark, n=48).lathe([(r - 0.45, zf - 3.6), (0, zf - 3.6)], col("plenum", (0.05, 0.16, 0.26), glow=0.5), n=32)
        R1 = 7.5                                                                   # hành lang người xem, tường cong, ghế, đèn trần
        k.grid([[(q * math.cos(a), q * math.sin(a), zf - 0.02) for q in (r + 0.14, R1)] for a in np.linspace(0, math.tau, 60)], grain("gallery_floor", (0.045, 0.048, 0.052), (0.10, 0.105, 0.112), scale=20, bump=0.05, rough=0.30, coat=0.3))
        k.lathe([(R1, zf), (R1, zf + 4.6)], grain("gallery_wall", (0.10, 0.125, 0.15), (0.16, 0.19, 0.22), scale=2, bump=0.05, rough=0.7), n=60).lathe([(R1, zf + 4.6), (r + 0.3, zf + 4.6)], col("gallery_ceiling", (0.05, 0.055, 0.06), rough=0.8), n=60)
        for i in range(14):
            a = i * math.tau / 14
            k.box((0.10, 1.6, 0.03), (5.2 * math.cos(a), 5.2 * math.sin(a), zf + 4.58), col("gallery_led", (1.0, 0.86, 0.68), glow=7.0), 0, (0, 0, a))
            k.box((0.03, 1.7, 2.3), ((R1 - 0.03) * math.cos(a), (R1 - 0.03) * math.sin(a), zf + 1.75), col(f"mural{i % 2}", ((0.05, 0.22, 0.32), (0.50, 0.20, 0.04))[i % 2], rough=0.6), 0.004, (0, 0, a))
        for i in range(9):
            a = 0.35 + i * 0.31
            k.box((0.42, 1.25, 0.06), (4.6 * math.cos(a), 4.6 * math.sin(a), zf + 0.45), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "Y"), 0.01, (0, 0, a)).box((0.36, 1.1, 0.42), (4.6 * math.cos(a), 4.6 * math.sin(a), zf + 0.21), blk, 0.01, (0, 0, a))
        k.ob("chamber")
        for i, a in enumerate((0.75, 1.15, 1.95, 2.35, 2.75, 0.30)):
            x, y = 3.35 * math.cos(a), 3.35 * math.sin(a)
            q = Q.bystander(S, lambda _g, x=x, y=y, a=a: (x, y, math.degrees(a) - 90, 0), "stand", shirt=((0.45, 0.10, 0.05), (0.55, 0.53, 0.46), (0.06, 0.18, 0.30), (0.12, 0.12, 0.13), (0.52, 0.34, 0.06), (0.05, 0.24, 0.18))[i], pants=(0.04, 0.05, 0.08), seed=i, size=(1, 0.96, 1.02, 0.7, 1, 0.94)[i], name=f"viewer{i}")
            q.root.parent = Q.empty(f"gallery{i}", (0, 0, zf))
        streaks(S, 260, wind, (3.6, 3.6, 6.0), True, (0, 0, 0.8), 0.0020, (0.75, 0.90, 1.0), 1.2)
        _lit((0, 0, zf - 1.2), (0, 0, 1), 120, (0.45, 0.72, 1.0), 2.6)
        _lit((0, 0, zf + 6.8), (0, 0, 0), 420, (1.0, 0.93, 0.84), 2.4)
        soft((2.6, -4.6, 1.6), (0, 0, 0), 120, (1.0, 0.86, 0.70), 1.6)
        _lit((-3.4, 3.8, 1.9), (0, 0, 0), 130, (0.45, 0.68, 1.0), 1.2)
        for a in (0.9, 1.6, 2.3):
            _lit((5.0 * math.cos(a), 5.0 * math.sin(a), zf + 4.4), (4.4 * math.cos(a), 4.4 * math.sin(a), zf), 60, (1.0, 0.84, 0.66), 1.2)
        return NS(net=zf, radius=r, fan=None)
    k, w, h, y1 = Kit(), 3.4, 3.1, 6.2                                                # ống chữ nhật nằm dọc y
    wal, flo = grain("tunnel_wall", (0.42, 0.44, 0.45), (0.54, 0.56, 0.57), scale=2, bump=0.03, rough=0.35, coat=0.2), grain("tunnel_floor", (0.060, 0.064, 0.070), (0.13, 0.136, 0.145), scale=50, bump=0.08, dist=0.0008, rough=0.45)
    k.box((w + 0.4, 15, 0.1), (0, -1.0, -0.05), flo).box((w + 0.4, 15, 0.1), (0, -1.0, h + 0.05), wal).box((0.12, 15, h), (-w / 2 - 0.06, -1.0, h / 2), wal)
    for y in np.arange(-8, 6.4, 1.2):
        k.box((0.006, 0.012, h), (-w / 2 + 0.002, y, h / 2), blk).box((w, 0.012, 0.006), (0, y, h - 0.002), blk)
    k.box((0.12, 15, 0.75), (w / 2 + 0.06, -1.0, 0.375), wal).box((0.12, 15, 0.45), (w / 2 + 0.06, -1.0, h - 0.225), wal)
    for y in np.arange(-8, 6.4, 2.4):
        k.box((0.13, 0.12, h), (w / 2 + 0.06, y, h / 2), blk, 0.01)
    k.add([(w / 2 + 0.04, -8, 0.75), (w / 2 + 0.04, 6.4, 0.75), (w / 2 + 0.04, 6.4, h - 0.45), (w / 2 + 0.04, -8, h - 0.45)], [(0, 1, 2, 3)], Q.clear_glass("chamber_glass", (0.90, 0.95, 0.96)), False)
    led = col("lab_led", (0.92, 0.96, 1.0), glow=8.0)
    for s in (-1, 1):
        k.box((0.09, 13, 0.012), (s * (w / 2 - 0.35), -1.2, h - 0.008), led)
    R0 = 1.42                                                                      # miệng quạt tròn, lưới tổ ong
    cy = h / 2
    sq = [(w / 2 * max(-1, min(1, 1.42 * math.cos(a))), h / 2 * max(-1, min(1, 1.42 * math.sin(a)))) for a in np.linspace(0, math.tau, 72, endpoint=False)]
    k.grid([[(x, y1 - 0.9, cy + z) for x, z in sq], [(R0 * math.cos(a), y1, cy + R0 * math.sin(a)) for a in np.linspace(0, math.tau, 72, endpoint=False)]], wal, wrap=True).lathe([(R0, 0), (R0 + 0.02, 0.05), (R0, 0.10), (R0, 1.6)], dark, (0, y1, cy), "Y", 64)
    for i in range(17):
        q = -w / 2 + w * (i + 0.5) / 17
        k.box((0.012, 0.10, h), (q, y1 - 1.05, cy), st).box((w, 0.10, 0.012), (0, y1 - 1.05, h * (i + 0.5) / 17), st)
    k.ob("tunnel")
    f = Kit().lathe([(0, -0.42), (0.16, -0.34), (0.30, -0.10), (0.32, 0.25), (0, 0.25)], col("fan_hub", (0.50, 0.14, 0.02), rough=0.35, coat=0.4), axis="Y", n=36)
    for i in range(9):
        a = i * math.tau / 9
        rows = [[(e * (0.20 + 0.10 * u) * math.cos(1.05 - 0.65 * u), e * (0.20 + 0.10 * u) * math.sin(1.05 - 0.65 * u), 0.28 + 1.09 * u) for e in (-1, -0.3, 0.4, 1)] for u in np.linspace(0, 1, 9)]
        f.grid(rows, col("fan_blade", (0.12, 0.125, 0.135), rough=0.3, metal=0.6), mx=Matrix.Rotation(a, 4, "Y"))
    fan = f.ob("fan", None, (0, y1 + 0.62, cy))
    Q.roll(S, fan, lambda g: g / 30 * 9.0, (0, y1 + 0.62, cy), "Y")
    Kit().lathe([(1.4, 0), (0, 0)], col("fan_glow", (0.10, 0.22, 0.32), glow=0.8), (0, y1 + 1.55, cy), "Y", 40).ob("fan_back")
    k = Kit()                                                                      # phòng điều khiển sau kính
    k.box((3.6, 15, 0.1), (w / 2 + 2.0, -1.0, -0.05), grain("lab_floor", (0.33, 0.34, 0.345), (0.44, 0.45, 0.455), scale=60, bump=0.03, rough=0.22, coat=0.4)).box((0.1, 15, 3.4), (w / 2 + 3.8, -1.0, 1.7), plaster("lab_deep", (0.085, 0.125, 0.150))).box((3.6, 15, 0.1), (w / 2 + 2.0, -1.0, 3.45), dark)
    k.box((0.75, 3.6, 0.04), (w / 2 + 0.75, 1.0, 0.76), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "Y"), 0.006)
    for i in range(3):
        _graph(k, Matrix.Translation((w / 2 + 0.55, -0.1 + 1.1 * i, 1.10)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 0.62, 0.36, 40 + i, i)
        k.box((0.03, 0.05, 0.16), (w / 2 + 0.52, -0.1 + 1.1 * i, 0.86), blk)
        k.box((0.04, 1.3, 0.8), (w / 2 + 3.73, -2.6 + 2.6 * i, 1.75), blk, 0.01).box((0.045, 1.22, 0.72), (w / 2 + 3.72, -2.6 + 2.6 * i, 1.75), col(f"wall_scr{i % 2}", ((0.04, 0.20, 0.28), (0.24, 0.10, 0.03))[i % 2], glow=1.2))
    k.ob("control")
    for i, (x, y, a) in enumerate(((w / 2 + 1.35, 0.4, -90), (w / 2 + 1.5, 1.9, -75))):
        Q.bystander(S, lambda _g, x=x, y=y, a=a: (x, y, a, 0), "stand", shirt=((0.62, 0.62, 0.60), (0.06, 0.16, 0.20))[i], pants=(0.05, 0.06, 0.09), seed=i, name=f"operator{i}")
    tm = mount = None
    if kind == "sport" and treadmill:
        tm = Q.treadmill("tunnel_treadmill")
    if kind == "model":
        k = Kit().box((0.34, 0.50, 0.03), (0, 0.18, 0.015), st, 0.006).tube([(0, 0.30, 0.02), (0, 0.30, 1.16), (0, 0.26, 1.24), (0, 0.10, 1.25), (0, 0.021, 1.25)], 0.009, st, n=14, res=6, radii=[2.2, 1.6, 1.0, 0.6, 0.35])
        k.ob("sting")
        mount = Vector((0, 0, 1.25))
    streaks(S, 240, wind, (2.8, 2.6, 8.0), False, (0, 0, 1.45), 0.0020, (0.80, 0.92, 1.0), 1.3)
    for s in (-1, 1):
        _lit((s * (w / 2 - 0.35), -0.8, h - 0.05), (s * 0.4, -0.4, 0), 130, (0.95, 0.97, 1.0), 0.12, 9.0)
    _lit((0, y1 - 1.6, cy), (0, 0, 1.2), 130, (0.40, 0.66, 1.0), 2.4)
    _lit((w / 2 + 2.0, 0.6, 3.2), (w / 2 + 1.4, 0.6, 0.8), 60, (1.0, 0.84, 0.64), 1.2, 3.0)
    soft((-1.1, -4.2, 2.3), (0, 0, 1.1), 62, (1.0, 0.88, 0.74), 1.4)
    return NS(fan=fan, treadmill=tm, top=tm.top if tm else 0.0, mount=mount)


# ================================================================ thành cổ có đại bác
def castle_wall(S, time="day", gun=True, elevation=12.0):
    """Mặt thành đá thế kỷ 17 trên vách biển: lối tuần tra lát đá, lỗ châu mai ở phía +y, tháp canh tròn, cờ, vịnh biển và làng dưới xa; đại bác bên phải chĩa ra biển (+y).

    Gốc: giữa lối tuần tra, mặt nền z = 0. .cannon = NS của props.cannon (quay 180°): .aim(S, fn) để ngẩng nòng; miệng nòng thế giới = .muzzle(độ)."""
    even = time == "evening"
    sun = (-52, 9) if even else (-58, 36)
    begin(S, far=4000.0, exposure=0.15 if not even else 0.28)
    dome(S, sun=sun, nishita=0.10, air=(0.78, 0.58, 0.48) if even else (0.66, 0.75, 0.85), sunny=(2.6, 1.4, 0.65) if even else (1.6, 1.45, 1.2), clouds=0.48, lit=(1.5, 1.15, 0.9))
    stone = tiles("castle_stone", (0.40, 0.335, 0.245), (0.21, 0.175, 0.13), (0.62, 0.34), 0.92, 0.5, turn=(math.pi / 2, 0, 0))
    flag_ = tiles("castle_paving", (0.36, 0.31, 0.24), (0.17, 0.145, 0.11), (0.75, 0.52), 0.85, 0.5)
    cap = grain("cap_stone", (0.30, 0.25, 0.18), (0.48, 0.41, 0.31), scale=5, bump=0.6, dist=0.012, rough=0.95)
    k = Kit().box((60, 6.4, 0.5), (0, 0.0, -0.25), flag_).box((60, 1.1, 14), (0, 3.6, -6.2), stone)
    for i in range(23):                                                            # lỗ châu mai vát, đá úp
        x = -27.5 + 2.5 * i
        k.box((1.62, 0.85, 1.75), (x, 3.62, 0.87), stone, 0.03).box((1.74, 1.02, 0.14), (x, 3.62, 1.80), cap, 0.04).box((0.90, 0.85, 0.72), (x + 1.25, 3.62, 0.36), stone, 0.02).box((0.94, 1.0, 0.09), (x + 1.25, 3.62, 0.76), cap, 0.025)
    k.box((60, 0.55, 0.45), (0, -3.35, 0.22), stone, 0.02)
    tx, ty = -8.8, 4.6                                                              # tháp canh tròn, mái nón
    k.lathe([(2.3, -14), (2.15, 3.4), (2.45, 3.9), (2.45, 5.3), (2.25, 5.3), (2.25, 4.4), (0, 4.4)], tiles("tower_stone", (0.40, 0.335, 0.245), (0.21, 0.175, 0.13), (0.62, 0.34), 0.92, 0.5, turn=(math.pi / 2, 0, 0)), (tx, ty, 0), n=48)
    for i in range(12):
        a = i * math.tau / 12
        k.box((0.75, 0.40, 0.70), (tx + 2.32 * math.cos(a), ty + 2.32 * math.sin(a), 5.6), stone, 0.02, (0, 0, a + math.pi / 2))
    for a in (-1.35, -0.4, -2.2):
        k.box((0.22, 0.30, 1.1), (tx + 2.12 * math.cos(a), ty + 2.12 * math.sin(a), 2.2), col("arrow_slit", (0.006, 0.005, 0.004), rough=1.0), 0.0, (0, 0, a + math.pi / 2))
    k.tube([(tx, ty, 4.4), (tx, ty, 10.6)], 0.06, grain("pole_wood", (0.10, 0.06, 0.035), (0.24, 0.155, 0.09), scale=6, rough=0.7), n=10)
    for i in range(3):                                                             # đống đạn, thùng thuốc, xô, chổi thông nòng
        for j in range(3 - i):
            for q in range(3 - i):
                k.ball((3.35 + 0.15 * j + 0.075 * i, 1.15 + 0.15 * q + 0.075 * i, 0.075 + 0.106 * i), 0.075, grain("cast_iron", (0.022, 0.021, 0.021), (0.12, 0.115, 0.11), scale=60, bump=0.5, dist=0.0015, rough=0.5, metal=0.75), 18)
    wood = grain("carriage_oak", (0.085, 0.050, 0.026), (0.24, 0.150, 0.080), scale=5, axis=(7, 0.8, 7), bump=0.5, dist=0.003, rough=0.7)
    for x, y in ((-2.9, 2.55), (-3.55, 2.2)):
        k.lathe([(0, 0), (0.24, 0), (0.29, 0.22), (0.30, 0.40), (0.29, 0.58), (0.24, 0.80), (0, 0.80)], wood, (x, y, 0), n=28)
        for z in (0.10, 0.28, 0.54, 0.70):
            rr = 0.24 + 0.062 * math.sin(math.pi * z / 0.80)
            k.lathe([(rr + 0.004, z - 0.022), (rr + 0.009, z), (rr + 0.004, z + 0.022)], grain("wrought", (0.018, 0.018, 0.019), (0.055, 0.053, 0.050), scale=26, bump=0.5, dist=0.0015, rough=0.6, metal=0.9), (x, y, 0), n=28)
    k.tube([(-2.2, 3.0, 0.02), (-1.95, 3.17, 1.95)], 0.022, wood, n=10).lathe([(0, -0.14), (0.055, -0.13), (0.06, 0), (0.055, 0.13), (0, 0.14)], fabric("swab", (0.40, 0.36, 0.28), 200), (-1.94, 3.175, 2.03), n=18)
    k.ob("rampart")
    cloth = put("banner", Kit().grid([[(0.05 + 2.3 * u, 0.13 * u * math.sin(u * 7), 10.4 - 1.25 * v * (1 - 0.25 * u)) for v in np.linspace(0, 1, 7)] for u in np.linspace(0, 1, 24)], lambda _c, _i, j: col("banner_red", (0.45, 0.04, 0.025), rough=0.8) if j < 3 else col("banner_gold", (0.62, 0.40, 0.06), rough=0.8)).mesh(Q.tagged("banner")), None, (tx, ty, 0))
    S.move(cloth, lambda g: Matrix.Translation((tx, ty, 0)) @ Matrix.Rotation(0.35 + 0.13 * math.sin(g / 30 * 2.1), 4, "Z"))
    cn = None
    if gun:
        cn = Q.cannon("cannon", "bronze", elevation)
        cn.root.location, cn.root.rotation_mode, cn.root.rotation_euler = (1.98, 1.30, 0), "XYZ", (0, 0, math.pi)
    sea = Q.mat("sea", lambda n: R.solid(n, (0.020, 0.075, 0.105), rough=0.14, noise=0.5, scale=0.08))
    plane("sea", -4000, 4000, -200, 4000, sea, -32)
    cliff = grain("cliff", (0.20, 0.165, 0.115), (0.42, 0.36, 0.265), scale=0.35, bump=1.0, dist=0.8, rough=1.0)
    xs, ys = np.linspace(-260, 260, 220), np.linspace(-120, 210, 150)
    X, Y = np.meshgrid(xs, ys)
    shore = 6 + 34 * fbm(X * 0.012, X * 0 + 3, 4, 5) + 120 * np.clip((-X - 70) / 150, 0, 1) ** 1.4
    Z = np.where(Y < shore, -2.2 + 7 * (fbm(X * 0.02, Y * 0.02, 6, 5) - 0.4) * np.clip((np.hypot(X, Y) - 22) / 40, 0, 1), -2.2 - np.clip((Y - shore) / 13, 0, 1) ** 0.7 * 33 + 3 * (fbm(X * 0.09, Y * 0.09, 8, 4) - 0.5))
    Z = np.where((abs(X) < 34) & (Y > -4), np.minimum(Z, -9), Z)
    field("headland", xs, ys, Z, cliff)
    top = lawn_mat("downs", (0.070, 0.085, 0.022), (0.19, 0.19, 0.065), 0.4)
    hills("far_coast", top, y=1700, height=210, width=4200, seed=4, scale=0.0016, depth=700, base=-40, x=-900)
    k = Kit().box((7, 9, 5), (0, 0, 2.5), col("town_wall", (0.55, 0.50, 0.42), rough=0.8)).box((4.9, 9.6, 0.3), (-1.9, 0, 6.2), col("roof_tile", (0.32, 0.11, 0.06), rough=0.8), 0, (0, -0.62, 0)).box((4.9, 9.6, 0.3), (1.9, 0, 6.2), col("roof_tile", (0.32, 0.11, 0.06)), 0, (0, 0.62, 0))
    hs, rnd = k.ob("hut"), R.rng(9)
    spots = []
    for _ in range(90):
        x, y = rnd.uniform(-230, -78), rnd.uniform(20, 120)
        j, i = min(149, int((y + 120) / 330 * 149)), int((x + 260) / 520 * 219)
        if y < shore[j, i] - 6:
            spots.append((x, y, float(Z[j, i]), rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2)))
    scatter("village", hs, spots or [(-120, 40, 0, 0, 1)])
    ship = Kit().grid([[(9 * u, 2.4 * v * (1 - u ** 4) ** 0.5, -1.2 + 2.6 * abs(v) ** 1.6 + 1.1 * abs(u) ** 3) for v in np.linspace(-1, 1, 11)] for u in np.linspace(-0.995, 0.995, 26)], wood)   # thuyền buồm ngoài vịnh
    for x, hh in ((-4.5, 13), (0.5, 16), (5, 12)):
        ship.tube([(x, 0, 0), (x, 0, hh)], 0.16, wood, n=8)
        for i, z in enumerate((0.36, 0.68)):
            w = 4.2 - 1.0 * i
            ship.grid([[(x + 0.9 * math.sin(math.pi * v) + 0.2, w * u, hh * (z + 0.26 * v - 0.08)) for v in np.linspace(0, 1, 7)] for u in np.linspace(-1, 1, 9)], col("sail", (0.66, 0.60, 0.47), rough=0.9))
    so = ship.ob("ship")
    S.move(so, lambda g: Matrix.Translation((90 - 1.6 * g / 30, 420, -31)) @ Matrix.Rotation(math.pi + 0.3, 4, "Z") @ Matrix.Rotation(0.03 * math.sin(g / 30 * 0.8), 4, "X"))
    Q.bystander(S, lambda g: (11 - 1.0 * (g - S.total / 2) / 30, 1.4, -90, 1.0 * g / 30), "walk", shirt=(0.30, 0.055, 0.035), pants=(0.36, 0.32, 0.25), hair=(0.05, 0.035, 0.02), seed=3, name="guard")
    sunlight(sun, 4.9 if not even else 4.2, (1.0, 0.92, 0.78) if not even else (1.0, 0.56, 0.28), 0.6)
    soft((2.4, -4.4, 2.6), (0, 0, 1.1), 78, (1.0, 0.90, 0.78), 2.6)
    dust(S, (6, 6, 3), 60, (0.10, 0.04, 0.02), (0, 0, 1.4), 0.002, (1.0, 0.90, 0.70), 0.8)
    haze(S, 40, 1500, 0.95)
    muzzle = (lambda deg: Matrix.Translation((1.98, 1.30, 0)) @ Matrix.Rotation(math.pi, 4, "Z") @ cn.muzzle(deg)) if cn else None
    return NS(cannon=cn, muzzle=muzzle)
