"""D-057 — phim "thói quen": bàn thí nghiệm có chú chuột (C07, C08) và bên trong não (C06). Dùng qua habit.py."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from habit_beast import _mix, _stp, Beast, F, FPS, glowing, lit, ramp, S_curve, see_through, T, TAU, turn
from mathutils import Matrix, Vector
from props import col, grain, Kit


# ================================================================ chuột phòng thí nghiệm, thân 13 cm
def rat_color(p):
    x, y, z = p.T
    c = _mix(_stp(z, 0.020, 0.048), (0.40, 0.33, 0.25), (0.150, 0.082, 0.040))
    pink = np.clip(_stp(y, 0.088, 0.096) + (z < 0.0085) * (np.abs(x) > 0.010) + (y < -0.1165), 0, 1)
    return c * (1 - pink[:, None]) + np.array((0.62, 0.34, 0.29)) * pink[:, None]


def rat_len(p):
    x, y, z = p.T
    n = np.interp(-y, [-0.09, -0.07, 0.0, 0.05, 0.075, 0.095, 0.115, 0.122], [0.004, 0.010, 0.0095, 0.0085, 0.0045, 0.0026, 0.0012, 0.0006])
    n = np.where((z < 0.014) & (np.abs(x) > 0.010), np.interp(z, [0.0075, 0.014], [0.0, 0.004]), n)
    eye = np.hypot((np.abs(x) - 0.0118) / 0.006, np.hypot((z - 0.0490) / 0.0048, (y + 0.0935) / 0.0052)) < 0.95
    return np.where((y > 0.090) | (y < -0.118) | eye, 0, n)


def rat_flow(p):
    x, y, z = p.T
    f = np.c_[x * 4, np.ones(len(p)), -0.30 * np.ones(len(p))]
    f[(z < 0.018) & (np.abs(x) > 0.010)] = (0, 0.4, -1)
    return f


RAT = {
    "joints": {"H": (0, 0.055, 0.040), "L": (0, 0.020, 0.044), "C": (0, -0.022, 0.037), "N": (0, -0.052, 0.041), "A": (0, -0.070, 0.045), "M": (0, -0.119, 0.038), "T0": (0, 0.088, 0.032), "T1": (0, 0.138, 0.017), "T2": (0, 0.188, 0.009), "T3": (0, 0.250, 0.005),
               "fS": (0.015, -0.043, 0.030), "fE": (0.021, -0.028, 0.017), "fW": (0.016, -0.043, 0.0065), "fP": (0.016, -0.056, 0.003), "hS": (0.018, 0.055, 0.031), "hK": (0.028, 0.028, 0.020), "hH": (0.024, 0.062, 0.0075), "hF": (0.024, 0.040, 0.004), "hP": (0.024, 0.024, 0.003)},
    "girth": {"pelvis": 0.030, "loin": 0.028, "chest": 0.024, "neck": 0.018, "head": 0.018, "t0": 0.007, "t1": 0.007, "t2": 0.007, "fu": 0.009, "fl": 0.0065, "fp": 0.006, "hu": 0.016, "hl": 0.008, "hm": 0.006, "hp": 0.006},
    "solids": [
        ("e", (0, 0.048, 0.039), (0.0285, 0.043, 0.0300), (0.10, 0, 0)), ("e", (0, 0.005, 0.039), (0.0255, 0.045, 0.0265), (-0.05, 0, 0)), ("e", (0, -0.030, 0.036), (0.0205, 0.030, 0.0215), (0, 0, 0)), ("t", [(0, -0.035, 0.040), (0, -0.055, 0.042), (0, -0.075, 0.044)], [0.0195, 0.0175, 0.0155]),
        ("e", (0, -0.082, 0.0445), (0.0152, 0.0225, 0.0148), (0.10, 0, 0)), ("t", [(0, -0.092, 0.0420), (0, -0.108, 0.0385), (0, -0.1195, 0.0365)], [0.0122, 0.0088, 0.0048]), ("e", (0.0065, -0.106, 0.0365), (0.0058, 0.0085, 0.0056), (0, 0, 0), "both"),
        ("t", [(0.013, -0.043, 0.030), (0.020, -0.029, 0.018)], [0.0095, 0.0060], "both"), ("t", [(0.021, -0.028, 0.017), (0.016, -0.043, 0.0065)], [0.0052, 0.0030], "both"), ("e", (0.016, -0.0495, 0.0032), (0.0042, 0.0070, 0.0024), (0, 0, 0), "both"),
        ("e", (0.021, 0.046, 0.026), (0.0125, 0.024, 0.019), (0.3, 0, 0), "both"), ("t", [(0.027, 0.030, 0.019), (0.025, 0.046, 0.012), (0.024, 0.062, 0.0075)], [0.0085, 0.0062, 0.0038], "both"), ("t", [(0.024, 0.063, 0.0065), (0.024, 0.045, 0.0038), (0.024, 0.024, 0.0030)], [0.0033, 0.0036, 0.0036], "both"),
        *[("t", [(0.016 + d * 0.5, -0.053, 0.003), (0.016 + d, -0.0605, 0.0018)], [0.0014, 0.0011], "both") for d in (-0.0042, -0.0014, 0.0014, 0.0042)], *[("t", [(0.024 + d * 0.6, 0.026, 0.003), (0.024 + d, 0.0135, 0.0018)], [0.0016, 0.0012], "both") for d in (-0.0045, -0.0015, 0.0015, 0.0045)],
        ("t", [(0, 0.080, 0.034), (0, 0.112, 0.0235), (0, 0.138, 0.017), (0, 0.188, 0.009), (0, 0.250, 0.005)], [0.0072, 0.0046, 0.0039, 0.0030, 0.0018])],
    "voxel": 0.00105, "smooth": 8, "hairs": 130000, "width": 0.000115, "lift": 0.30, "color": rat_color, "length": rat_len, "flow": rat_flow, "under": 0.75,
    "glass": lambda p: _stp(-p[:, 1], 0.058, 0.074) * _stp(p[:, 2], 0.030, 0.0365) * (1 - _stp(-p[:, 1], 0.102, 0.110))}

REST = {"H": (0, 0.055, 0.040), "hr": (0, 0, 0), "C": (0, -0.022, 0.037), "cr": (0, 0, 0), "A": (0, -0.070, 0.045), "hd": (0, -1, -0.12), "tail": (0, 0, 0), "wag": [0], "eb": (0.5, 1, -0.2), "hm": (0, 1, 0.16), "kn": (0.45, -1, 0.5), "PR": (0, -1, -0.27), "PL": (0, -1, -0.27), "QR": (0, -1, -0.05), "QL": (0, -1, -0.05)}
DESK = 0.930                                                                       # mặt sàn hộp thí nghiệm
LEVERS = (Vector((0.055, -0.0165, DESK + 0.0265)), Vector((0.150, -0.0165, DESK + 0.0265)), Vector((0.245, -0.0165, DESK + 0.0265)))


def track_at(d):
    """Đường chuột chạy: dọc +x, quá cần thứ ba thì rẽ về phía máy. d = mét."""
    a = -0.42 * S_curve((d - 0.17) / 0.10)
    n = 24
    x = y = 0.0
    for i in range(n):
        q = d * (i + 0.5) / n
        b = -0.42 * S_curve((q - 0.17) / 0.10)
        x, y = x + math.cos(b) * d / n, y + math.sin(b) * d / n
    return Matrix.Translation((x, y, DESK)) @ turn(0, 0, math.pi / 2 + a)


DISH = track_at(0.268) @ Vector((0, -0.117, 0))                                     # đúng dưới mũi khi chuột dừng


def rat(S, dist, press, sniff=None, lick=None):
    """dist(g) = quãng đường; press = [(khung chạm, khung nhả, cần)] chân phải trước nhấn cần; sniff, lick = hàm 0..1."""
    stride, out = 0.062, {}

    def root(g):
        return track_at(dist(g))

    def paw(k, g, x, y, ph):
        d = dist(g)
        s = d / stride + ph
        i, u = math.floor(s), s - math.floor(s)
        spot = lambda n: track_at((n + 0.32 - ph) * stride) @ Vector((x, y, 0))
        a, b = spot(i), spot(i + 1)
        w = S_curve((u - 0.55) / 0.45)
        return a.lerp(b, w), 0.010 * math.sin(math.pi * w)

    def pose(g):
        p, t = {k: list(v) for k, v in REST.items()}, g / FPS
        inv, d = root(g).inverted(), dist(g)
        go = min(1.0, abs(dist(g + 1) - dist(g - 1)) / 2 / 0.004)
        bob = math.sin(d / stride * TAU * 2)
        for k, x, y, z, ph in (("WR", -0.016, -0.043, 0.0065, 0.0), ("WL", 0.016, -0.043, 0.0065, 0.5), ("FR", -0.024, 0.040, 0.004, 0.5), ("FL", 0.024, 0.040, 0.004, 0.0)):
            q, up = paw(k, g, x, y, ph)
            p[k] = inv @ q + Vector((0, 0, z + up * go))
        p["H"][2] += 0.0012 * bob * go + 0.0004 * math.sin(t * 19)
        p["C"][2] += -0.0012 * bob * go + 0.0005 * math.sin(t * 19)
        sn = sniff(g) if sniff else 0.0
        p["hd"] = [0.10 * math.sin(t * 2.1) * sn, -1, -0.12 + sn * (0.34 + 0.07 * math.sin(t * 38)) + 0.03 * math.sin(t * 5)]
        p["A"][2] += 0.006 * sn
        for f0, f1, i in press:                                                    # nhổm ngực lên, chân phải đặt lên cần rồi ấn xuống
            w, dn = ramp(g, f0 - 8, f0 - 2) * (1 - ramp(g, f1, f1 + 6)), ramp(g, f0 - 2, f0 + 1) * (1 - ramp(g, f1 - 2, f1 + 2))
            top = inv @ (LEVERS[i] + Vector((0, 0, 0.0085 - 0.0070 * dn + 0.012 * (1 - ramp(g, f0 - 5, f0 - 2)))))
            p["WR"] = Vector(p["WR"]).lerp(top + Vector((0, 0.010, 0.002)), w)
            p["C"][2] += 0.0100 * w
            p["C"][1] += 0.004 * w
            p["cr"][0] -= 13 * w
            p["A"] = [p["A"][0], p["A"][1] + 0.002 * w, p["A"][2] + 0.013 * w - 0.003 * dn]
            p["hd"][2] -= 0.10 * w
        lk = lick(g) if lick else 0.0
        p["A"] = [p["A"][0], p["A"][1] - 0.004 * lk, p["A"][2] - 0.010 * lk]
        p["hd"][2] -= lk * (0.52 + 0.07 * math.sin(t * 26))
        p["wag"] = [5 * math.sin(t * 2.0 + 1) + 4 * bob * go]
        return p
    b = Beast(S, "rat", RAT, pose, root)
    out["paw"] = b
    S.track("rat", lambda g: b.at("head", g) @ Vector((0, -0.088, 0.045)))
    S.track("ratnose", lambda g: b.at("head", g) @ Vector((0, -0.120, 0.037)))
    return b


def rat_face(b, glow, fade):
    """Mắt đen bóng, tai hồng mỏng, mũi, ria rung; trong đầu là não nhỏ có lõi sáng. glow, fade = hàm(khung)."""
    b.build()
    b.fade(fade)
    bead, pink, ear = col("rat_eye", (0.004, 0.003, 0.003), rough=0.04, coat=1.0), col("rat_nose", (0.62, 0.27, 0.23), rough=0.35, coat=0.4), R.flesh(Q.tagged("rat_ear"), (0.42, 0.20, 0.16), (0.66, 0.38, 0.31), scale=200, bump=0.1, dist=0.0002, sss_scale=0.004, wet=0.1)
    k = Kit()
    for x in (-1, 1):
        k.ball((x * 0.0119, -0.0940, 0.0492), 0.0036, bead, 20)
        k.ball((x * 0.0018, -0.1230, 0.0372), 0.0019, pink, 12)
    b.wear(k.ob("rat_eyes"))
    for x in (-1, 1):
        g = []
        for a in np.linspace(0, 1.35, 9):
            g.append([Vector((math.sin(a) * math.cos(t) * 0.0098, 0.0060 * (1 - math.cos(a)), math.sin(a) * math.sin(t) * 0.0112 + 0.0085)) for t in np.linspace(0, TAU, 25)])
        k = Kit().grid(g, ear).tube(g[-1], 0.0005, ear, n=6)
        ob = k.ob(f"rat_ear{x}")
        place = Matrix.Translation((x * 0.0105, -0.0705, 0.0535)) @ turn(0.25, x * 0.55, x * 0.65)
        b.wear(ob, local=lambda g, x=x, place=place: place @ Matrix.Rotation(0.07 * math.sin(g * 0.35 + x) + (0.10 if int(g) % 41 in (3, 4, 5) else 0), 4, "Z"))
    for x in (-1, 1):
        k = Kit()
        for i in range(11):
            p = Vector((x * (0.0050 + 0.0006 * (i % 3)), -0.1120 + 0.0022 * (i % 4), 0.0375 - 0.0014 * (i // 4)))
            d = Vector((x * 1.0, -0.35 + 0.13 * i, 0.30 - 0.075 * i)).normalized()
            ln = 0.026 + 0.010 * ((i * 0.618) % 1)
            k.tube([p, p + d * ln * 0.5 + Vector((0, 0, 0.0008)), p + d * ln + Vector((0, 0.002, -0.002))], 0.000085, col("rat_whisker", (0.72, 0.70, 0.66), rough=0.35), n=4, res=3, radii=[1, 0.7, 0.3])
        b.wear(k.ob(f"rat_whisk{x}"), local=lambda g, x=x: Matrix.Translation((x * 0.005, -0.112, 0.037)) @ Matrix.Rotation(x * 0.10 * math.sin(g * 1.55), 4, "Z") @ Matrix.Translation((-x * 0.005, 0.112, -0.037)))
    lobe = R.solid(Q.tagged("rat_brain"), (0.80, 0.42, 0.36), rough=0.35, coat=0.5, alpha=0.26, noise=0.3, scale=600)
    core = lit("rat_core", (1.0, 0.27, 0.035), 1.0)
    k = Kit()
    for x in (-1, 1):
        k.ball((x * 0.0049, -0.0815, 0.0492), 1.0, lobe, 20, (0.0054, 0.0112, 0.0056)).ball((x * 0.0022, -0.0955, 0.0462), 1.0, lobe, 14, (0.0022, 0.0045, 0.0022))
    k.ball((0, -0.0680, 0.0490), 1.0, lobe, 16, (0.0062, 0.0042, 0.0044))
    b.wear(k.ob("rat_lobes"))
    k = Kit()
    for x in (-1, 1):
        k.ball((x * 0.0031, -0.0775, 0.0478), 1.0, core, 14, (0.0021, 0.0036, 0.0025))
    b.wear(k.ob("rat_core"), local=lambda g: Matrix.Translation((0, -0.0775, 0.0478)) @ Matrix.Scale(1 + 0.05 * min(6.0, glow(g) / 6), 4) @ Matrix.Translation((0, 0.0775, -0.0478)))
    glowing(b.S, core, lambda g: 0.8 + 0.17 * glow(g))
    halo = R.area((0, 0, 0), (0, 0, 1), 0.001, (1.0, 0.45, 0.12), 0.008)           # lõi loé hắt sáng ra bàn
    halo.visible_camera = False
    b.S.move(halo, lambda g: Matrix.Translation(b.at("head", g) @ Vector((0, -0.0775, 0.066))) @ turn(0, 0, 0))
    b.S.value(halo.data, "energy", lambda g: 0.0005 + 0.0022 * glow(g))


def lab_room(S, press):
    """Bàn thí nghiệm hiện đại: hộp mica trong, ba cần nhấn, núm nhỏ sữa; phía sau kệ kính, cây, cửa sổ."""
    places.begin(S, far=60.0, exposure=0.25)
    places.outside(S, "garden", "morning")
    wall, st, wht, blk, gls = places.plaster("lab_wall", (0.52, 0.43, 0.33)), col("steel", (0.50, 0.50, 0.505), rough=0.30, metal=1.0), col("lab_white", (0.70, 0.70, 0.68), rough=0.35, coat=0.2), col("matt_black", (0.016, 0.016, 0.017), rough=0.45), Q.glass("mica", (0.93, 0.96, 0.96))
    places.shell(S, -2.6, 2.8, -2.6, 2.9, 2.8, wall, places.tiles("lab_floor", (0.40, 0.40, 0.38), (0.30, 0.30, 0.29), (0.6, 0.6), 0.3, 0.0), windows=[("N", 0.3, 2.2, 1.0, 2.4, 2, 0)], sill=wht)
    k = Kit().box((2.6, 0.78, 0.035), (0.2, 0.0, 0.9025), wht, 0.006).box((2.5, 0.70, 0.60), (0.2, 0.0, 0.58), col("lab_cab", (0.10, 0.17, 0.19), rough=0.4), 0.004).box((0.86, 0.30, 0.010), (0.16, 0.0, DESK - 0.005), col("lab_mat", (0.30, 0.29, 0.26), rough=0.7, noise=0.2, scale=300), 0.003)
    k.box((0.86, 0.004, 0.115), (0.16, 0.115, DESK + 0.0575), gls).box((0.004, 0.23, 0.115), (0.59, 0.0, DESK + 0.0575), gls)
    for x in (-0.27, 0.16, 0.59):
        k.box((0.010, 0.010, 0.122), (x, 0.115, DESK + 0.061), st, 0.002)
    k.box((0.87, 0.008, 0.006), (0.16, 0.115, DESK + 0.118), st, 0.002)
    for p in LEVERS:                                                               # trụ cần nhấn
        k.box((0.022, 0.012, 0.0205), (p.x + 0.004, p.y - 0.018, DESK + 0.01025), blk, 0.002).lathe([(0.0022, -0.009), (0.0022, 0.009)], st, (p.x + 0.004, p.y - 0.012, DESK + 0.0215), "X", 12)
        k.tube([(p.x + 0.004 + 0.0032 * math.cos(a), p.y - 0.003 + 0.0032 * math.sin(a), DESK + 0.001 + 0.018 * a / 38) for a in np.linspace(0, 38, 150)], 0.0005, st, n=5)
    k.tube([(DISH.x + 0.05, DISH.y + 0.02, DESK + 0.13), (DISH.x + 0.045, DISH.y + 0.015, DESK + 0.085), (DISH.x + 0.012, DISH.y + 0.004, DESK + 0.050), (DISH.x + 0.004, DISH.y, DESK + 0.040)], 0.0028, st, n=12, res=6)
    for j, z in enumerate((1.35, 1.75, 2.15)):                                     # kệ kính phía sau
        k.box((2.4, 0.28, 0.025), (-1.25, 2.72, z), wht, 0.003)
        for i in range(9):
            x, c = -2.3 + 0.25 * i, ((0.75, 0.32, 0.06), (0.08, 0.30, 0.42), (0.35, 0.50, 0.12), (0.60, 0.10, 0.08))[(i * 2 + j) % 4]
            if (i + j) % 3 == 0:
                k.lathe([(0, 0), (0.055, 0), (0.058, 0.01), (0.022, 0.12), (0.022, 0.16), (0.026, 0.165)], gls, (x, 2.70, z + 0.013), n=20).lathe([(0, 0.004), (0.052, 0.006), (0.036, 0.062), (0, 0.062)], col(f"fluid{c}", c, rough=0.1, glow=0.15), (x, 2.70, z + 0.013), n=20)
            elif (i + j) % 3 == 1:
                k.box((0.16, 0.20, 0.16), (x, 2.70, z + 0.093), col(f"labbox{i % 2}", ((0.60, 0.58, 0.52), (0.10, 0.22, 0.26))[i % 2], rough=0.5), 0.008)
            else:
                k.lathe([(0, 0), (0.035, 0), (0.035, 0.15), (0.032, 0.15)], gls, (x, 2.70, z + 0.013), n=20).lathe([(0, 0.004), (0.031, 0.004), (0.031, 0.085), (0, 0.085)], col(f"fluid{c}", c, rough=0.1, glow=0.15), (x, 2.70, z + 0.013), n=20)
    k.box((2.4, 0.60, 0.04), (-1.25, 2.55, 0.90), wht, 0.005).box((2.4, 0.55, 0.86), (-1.25, 2.58, 0.44), col("lab_cab", (0.10, 0.17, 0.19), rough=0.4), 0.004)
    k.ob("lab")
    for i, p in enumerate(LEVERS):
        k = Kit().box((0.021, 0.030, 0.0035), (0, 0.012, 0), col("lever_steel", (0.66, 0.64, 0.60), rough=0.22, metal=1.0), 0.0014).box((0.017, 0.014, 0.0012), (0, 0.018, 0.0022), col("lever_pad", (0.85, 0.36, 0.05), rough=0.5), 0.0006)
        hits = [(a, b) for a, b, j in press if j == i]

        def tip(g, p=p, hits=hits):
            dn = max([ramp(g, a - 2, a + 1) * (1 - ramp(g, b - 2, b + 2)) for a, b in hits] or [0.0])
            return Matrix.Translation((p.x + 0.004, p.y - 0.012, DESK + 0.0240)) @ Matrix.Rotation(-0.30 * dn, 4, "X")
        S.move(k.ob(f"lever{i}"), tip)
    places.big_plant("lab_plant", (1.55, 2.3, 0), 1.7, 19, 5, S=S)
    places.sunlight((38, 30), 4.0, (1.0, 0.84, 0.62), 0.8)
    for at, look, p, c, s in (((1.2, 2.6, 1.8), (0.2, 0, 0.95), 70, (1.0, 0.90, 0.74), 1.6), ((-1.2, 1.6, 2.5), (-1.2, 2.7, 1.5), 26, (1.0, 0.78, 0.50), 0.8), ((-0.7, -1.1, 1.75), (0.15, 0, 0.95), 13, (1.0, 0.80, 0.58), 0.7), ((0.9, -0.9, 1.35), (0.2, 0, 0.95), 4, (0.75, 0.86, 1.0), 0.6)):
        R.area(at, look, p, c, s).visible_camera = False
    places.dust(S, (0.9, 0.8, 0.4), 60, (0.006, 0.004, 0.006), (0.2, 0.1, 1.1), 0.0006, (1.0, 0.86, 0.62), 1.3)


def dish(S):
    """Bát sứ nhỏ đựng giọt sữa sô-cô-la."""
    k = Kit().lathe([(0, 0), (0.010, 0), (0.0165, 0.0075), (0.0175, 0.0085), (0.0160, 0.0080), (0.0095, 0.0022), (0, 0.0020)], col("dish_white", (0.74, 0.74, 0.72), rough=0.2, coat=0.6), n=36).ball((0, 0, 0.0042), 1.0, col("choco", (0.150, 0.062, 0.026), rough=0.12, coat=1.0), 20, (0.0115, 0.0115, 0.0026))
    ob = k.ob("dish")
    ob.location = DISH


def lab(S):
    """C07: chuột tới bên cần, bàn tay đeo găng đặt bát xuống; đầu trong như kính, lõi loé đúng lúc chân nhấn cần."""
    a, fire, deep = T(S, "C07"), T(S, "C07", "fire"), T(S, "C07", "cells")
    press = [(fire, fire + 40, 0)]
    dist = lambda g: -0.17 + 0.170 * ramp(g, a - 26, a + 44) + 0.0
    b = rat(S, dist, press, sniff=lambda g: ramp(g, a + 24, a + 40) * (1 - ramp(g, fire - 16, fire - 6)))
    at = Vector((-1.05, 1.98, 0))                                                  # người làm ở kệ phía sau, đang xếp lại một bình
    m = moves.stand("relaxed", seed=8, at=tuple(at), yaw=172, look=(0.2, -0.8, 1.45), size=0.95)
    m = m.but("R", **moves.hand_on(lambda g: Vector((-0.86, 2.50, 1.46 + 0.05 * math.sin((g - a) / 30 * 1.5))), "R", had=(0, -0.95, 0.3), hap=(0.9, 0.2, 0.0), root=m["root"], body=m.pose, curl=0.6))
    S.person("doc", look={"build": "woman", "hairdo": "ponytail", "hair": "#2a1a12", "skin": "#8a5a3c", "suit": "lab", "gloves": "#5f8fb0", "bottom": "trousers:#2d3440"}, keys=[], **m)
    if S.ghost:
        return
    lab_room(S, press)
    rat_face(b, lambda g: 26 * math.exp(-max(0.0, g - fire) / 16) * ramp(g, fire - 1, fire + 1) + (0.8 + 0.5 * math.sin(g * 0.5)) * ramp(g, deep, deep + 12), lambda g: ramp(g, deep - 4, deep + 10))
    dish(S)


def lab_run(S):
    """C08: cần, cần, rẽ, giọt sữa — lõi tắt suốt đoạn giữa rồi loé lần hai; vệt sáng của cả đoạn gấp thành một gói."""
    a, end, pack, done = T(S, "C08"), T(S, "C08", "ends"), T(S, "C08", "like"), T(S, "C08", "move")
    press = [(a - 4, a + 4, 0), (a + 14, a + 19, 1), (a + 29, a + 34, 2)]
    path = moves.through([(a - 4, {"d": 0.0}), (a + 5, {"d": 0.012}), (a + 13, {"d": 0.095}), (a + 19, {"d": 0.102}), (a + 28, {"d": 0.190}), (a + 34, {"d": 0.197}), (end - 4, {"d": 0.268}), (end + 200, {"d": 0.268})])
    dist = lambda g: float(path(g)["d"][0])
    b = rat(S, dist, press, lick=lambda g: ramp(g, end - 7, end - 1) * (1 - ramp(g, pack + 6, pack + 20)), sniff=lambda g: ramp(g, pack + 10, pack + 26))
    S.track("pack", lambda _g: DISH + Vector((-0.004, 0.012, 0.128)))
    if S.ghost:
        return
    lab_room(S, press)
    dish(S)
    flash = lambda g: 10 * math.exp(-max(0.0, g - a) / 7) + 28 * math.exp(-max(0.0, g - end) / 13) * ramp(g, end - 1, end + 1)
    rat_face(b, flash, lambda _g: 1.0)
    glow_, n, L = lit("trail", (1.0, 0.50, 0.14), 7.0), 54, 0.0078
    line = [track_at(0.268 * i / (n - 1)) @ Vector((0, -0.060, 0.074 + 0.012 * math.exp(-((0.268 * i / (n - 1) - 0.0) / 0.018) ** 2) + 0.020 * math.exp(-((0.268 * i / (n - 1) - 0.098) / 0.018) ** 2) + 0.020 * math.exp(-((0.268 * i / (n - 1) - 0.194) / 0.018) ** 2))) for i in range(n)]
    seen = [next((f for f in range(int(a) - 6, int(end) + 2) if dist(f) >= 0.268 * i / (n - 1) - 1e-5), end) for i in range(n)]
    home = S.tracks["pack"](0)
    seg = Kit().box((L, 0.0042, 0.0016), (0, 0, 0), glow_, 0.0007).mesh("seg")
    for i in range(n):                                                             # mỗi khúc vệt sáng bay về chỗ của mình trong chồng gấp
        ob = Q.put(f"seg{i}", seg)
        d = (line[min(n - 1, i + 1)] - line[max(0, i - 1)]).normalized()
        q0 = basis_x(line[i] + Vector((0, -0.006, 0.010)), d)
        row, layer = i % 6, i // 6
        q1 = Matrix.Translation(home + Vector(((row - 2.5) * 0.0068 * (1 if layer % 2 else -1), 0.0, -0.014 + 0.0035 * layer))) @ turn(0, 0, 0.0)
        f0 = pack + 3 + (n - 1 - i) * 0.30

        def fn(g, q0=q0, q1=q1, f0=f0, i=i):
            u = ramp(g, f0, f0 + 15)
            p = q0.translation.lerp(q1.translation, u) + Vector((0, 0, 0.035 * math.sin(math.pi * u)))
            s = ramp(g, seen[i] - 1, seen[i] + 2) * (1 - ramp(g, done - 4, done + 1))
            return Matrix.LocRotScale(p, q0.to_quaternion().slerp(q1.to_quaternion(), u), Vector((1, 1 + 4.5 * u, 1)) * max(1e-4, s))
        S.move(ob, fn, scale=True)
        ob.visible_shadow = False
    wrap, bow = grain("parcel", (0.42, 0.26, 0.13), (0.62, 0.42, 0.24), scale=160, bump=0.25, dist=0.0003, rough=0.75), lit("bow", (1.0, 0.42, 0.10), 3.0)
    k = Kit().box((0.046, 0.034, 0.030), (0, 0, 0), wrap, 0.0022).box((0.0468, 0.0050, 0.0308), (0, 0, 0), bow, 0.0008).box((0.0050, 0.0348, 0.0308), (0, 0, 0), bow, 0.0008)
    for s in (-1, 1):
        k.tube([(0, 0, 0.0155), (s * 0.008, 0.002, 0.0235), (s * 0.0150, 0.0, 0.0215), (s * 0.0125, -0.002, 0.0160), (0, 0, 0.0155)], 0.0016, bow, n=8, res=6).tube([(0, 0, 0.0155), (s * 0.006, -0.007, 0.0170), (s * 0.011, -0.013, 0.0160)], 0.0014, bow, n=8, res=5, radii=[1, 1, 0.5])
    ob = k.ob("parcel")

    def pop(g):
        u = ramp(g, done - 5, done + 3)
        s = u * (1 + 0.16 * math.sin(max(0.0, g - done) * 0.62) * math.exp(-max(0.0, g - done) / 6))
        return Matrix.Translation(home + Vector((0, 0, 0.002 * math.sin(g * 0.12)))) @ turn(0.12, 0, 0.45 + 0.012 * (g - done)) @ Matrix.Scale(max(1e-4, s), 4)
    S.move(ob, pop, scale=True)
    R.area(tuple(home + Vector((-0.10, -0.22, 0.14))), tuple(home), 0.55, (1.0, 0.82, 0.6), 0.12).visible_camera = False


def basis_x(at, d):
    return Matrix.Translation(at) @ F._frame(d, Vector((0, 0, 1))).to_4x4() @ turn(math.pi / 2, 0, 0)


# ================================================================ bên trong não: một bức tranh của ý tưởng, không phải ảnh chụp não
def brain(S):
    """Đồng dây thần kinh ban đêm; những đốm sáng dò đường, rồi lõi ở giữa kéo chúng về và cho đi thành hàng."""
    a, own = T(S, "C06"), T(S, "C06", "on")
    rnd = R.rng(21)
    hub = Vector((0, 9.0, 1.55))
    land = lambda x, y: 0.55 * math.sin(x * 0.42 + 1) * math.cos(y * 0.30) + 0.25 * math.sin(x * 0.9 + y * 0.7)
    cells = [Vector((x, y, land(x, y))) for x, y in ((rnd.uniform(-8.5, 8.5), rnd.uniform(-2.5, 20)) for _ in range(74)) if (Vector((x, y, 0)) - Vector((0, 9.0, 0))).length > 2.3 and not (abs(x) < 0.9 and y < 6)]
    cells = [c for i, c in enumerate(cells) if all((c - d).length > 1.0 for d in cells[:i])]
    wires = []
    for i, c in enumerate(cells):
        near = sorted((q for q in cells if q is not c), key=lambda q: (q - c).length)[:3]
        for q in near[: 2 + i % 2]:
            u, v = c.lerp(q, 0.33), c.lerp(q, 0.67)
            wires.append([c, u + Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(0.15, 0.7))), v + Vector((rnd.uniform(-0.35, 0.35), rnd.uniform(-0.35, 0.35), rnd.uniform(0.1, 0.6))), q])
    for i in range(30):                                                            # bó sợi lớn từ mọi phía chụm vào lõi
        t = i * 2.399
        far = hub + Vector((math.cos(t) * rnd.uniform(6, 9), math.sin(t) * rnd.uniform(6, 9), rnd.uniform(-2.2, 2.6)))
        if (far - hub).normalized().dot(Vector((-0.42, -0.86, 0.22))) > 0.55:       # chừa khoảng trống trước ống kính
            continue
        near = hub + Vector((math.cos(t) * 1.0, math.sin(t) * 1.0, rnd.uniform(-0.5, 0.5)))
        wires.append([far, far.lerp(near, 0.35) + Vector((0, 0, rnd.uniform(-0.5, 0.9))), far.lerp(near, 0.70) + Vector((0, 0, rnd.uniform(-0.3, 0.6))), near])
    main = [Vector((0.15, -3.4, 0.95)), Vector((0.35, -1.0, 0.80)), Vector((-0.30, 1.5, 1.05)), Vector((0.25, 4.0, 0.95)), Vector((-0.05, 6.4, 1.35)), hub]
    wires.append(main)

    def spline(p, u):
        n = len(p) - 1
        i = min(n - 1, max(0, int(u * n)))
        w = u * n - i
        q = [p[max(0, i - 1)], p[i], p[i + 1], p[min(n, i + 2)]]
        return 0.5 * (2 * q[1] + (q[2] - q[0]) * w + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * w * w + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * w ** 3)
    lead = moves.through([(a - 5, {"u": 0.05}), (a + 24, {"u": 0.20}), (a + 34, {"u": 0.36}), (a + 40, {"u": 0.355}), (a + 50, {"u": 0.52}), (own, {"u": 0.62}), (own + 22, {"u": 0.985})])
    S.track("lead", lambda g: spline(main, float(lead(g)["u"][0])) + Vector((0, 0, 0.10)))
    S.track("hub", lambda _g: hub)
    if S.ghost:
        return
    Q.tag(S.name)
    places.begin(S, far=90.0, exposure=0.35)
    places.dome(S, sun=(20, 12), stops=[(0.0, (0.030, 0.034, 0.085)), (0.4, (0.010, 0.011, 0.035)), (1.0, (0.004, 0.004, 0.016))], air=(0.026, 0.030, 0.080), sunny=(0.10, 0.045, 0.05))
    axon, soma, core = (R.flesh(Q.tagged(n), d, li, scale=s, bump=0.5, dist=di, sss_scale=0.10, wet=0.7) for n, d, li, s, di in (("nerve", (0.10, 0.075, 0.17), (0.33, 0.22, 0.36), 9, 0.03), ("soma", (0.16, 0.075, 0.15), (0.52, 0.27, 0.34), 5, 0.05), ("hubm", (0.24, 0.085, 0.075), (0.72, 0.34, 0.24), 3.4, 0.10)))
    k = Kit()
    for w in wires:
        big = w is main
        k.tube(w, 0.062 if big else rnd.uniform(0.028, 0.058), axon, n=10, res=12 if not big else 16, radii=[1.5, 0.8, 0.8, 1.4] if len(w) == 4 else None)
        if big or rnd.random() < 0.5:                                              # bao myelin: từng đốt phình
            for j in range(2, 22 if big else 12):
                u = j / (23 if big else 13)
                p, q = spline(w, u - (0.0195 if big else 0.034)), spline(w, u + (0.0195 if big else 0.034))
                k.tube([p, p.lerp(q, 0.12), p.lerp(q, 0.88), q], 0.098 if big else 0.074, axon, n=12, res=5, radii=[0.60, 1, 1, 0.60])
    for c in cells:
        r = rnd.uniform(0.20, 0.34)
        k.ball(c, r, soma, 24, (1, 1, 0.85))
        for _j in range(9):
            t, e = rnd.uniform(0, TAU), rnd.uniform(-0.5, 1.2)
            d = Vector((math.cos(t) * math.cos(e), math.sin(t) * math.cos(e), math.sin(e)))
            p1, p2 = c + d * r * 2.2 + Vector((0, 0, rnd.uniform(-0.1, 0.2))), c + d * r * 4 + Vector([rnd.uniform(-0.25, 0.25) for _ in range(3)])
            k.tube([c + d * r * 0.6, p1, p2], 0.050, soma, n=8, res=5, radii=[1.5, 0.7, 0.15])
            for _ in range(2):
                k.tube([p1, p1.lerp(p2, 0.5) + Vector([rnd.uniform(-0.2, 0.2) for _ in range(3)]), p1 + (p2 - p1) * 1.1 + Vector([rnd.uniform(-0.45, 0.45) for _ in range(3)])], 0.022, soma, n=6, res=4, radii=[1, 0.6, 0.15])
    k.ob("wires")
    g = [[(x, y, land(x, y) - 1.15 + 0.10 * math.sin(x * 2.3) * math.sin(y * 1.9)) for x in np.linspace(-26, 26, 90)] for y in np.linspace(-8, 60, 110)]
    Kit().grid(g, R.flesh(Q.tagged("bed"), (0.030, 0.022, 0.060), (0.11, 0.070, 0.15), scale=1.6, bump=0.6, dist=0.10, sss=0.2, wet=0.5)).ob("bed")
    def shell(s, d):                                                               # mặt lõi theo hướng d: thuỳ trái / phải, rãnh cuộn
        fold = 0.085 * math.sin(7 * d.z + 2.6 * math.sin(4 * d.x + s) + 3 * d.y) + 0.045 * math.sin(13 * d.y + 3 * math.sin(6 * d.z + s))
        r = 0.92 + fold
        return hub + Vector((s * 0.52 + d.x * r * 0.74, d.y * r * 1.12, d.z * r * 0.86))
    k = Kit()                                                                      # lõi: hai thuỳ như quả óc chó
    for s in (-1, 1):
        rows = []
        for i in range(56):
            t = math.pi * i / 55
            rows.append([shell(s, Vector((math.sin(t) * math.cos(TAU * j / 96), math.sin(t) * math.sin(TAU * j / 96), math.cos(t)))) for j in range(96)])
        k.grid(rows, core, wrap=True)
    k.ob("hub")
    heart = lit("hub_glow", (1.0, 0.38, 0.08), 1.0)
    k = Kit()
    for i in range(22):                                                            # dải sợi sáng nằm sát mặt lõi, chạy dọc như vân
        s, t0 = (-1 if i % 2 else 1), 0.35 + 2.4 * (i // 2) / 10
        p = [shell(s, Vector((math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t)))) for t, f in ((t0 + 0.10 * math.sin(2 * f + i), f) for f in (-2.95 + 0.17 * j for j in range(17)))]
        k.tube(p, 0.016, heart, n=6, res=3, radii=[0.1, 0.6] + [1] * 13 + [0.6, 0.1])
    k.ob("hub_lines")
    glowing(S, heart, lambda g: 0.4 + 7.5 * ramp(g, own - 4, own + 20))
    hot, tail = lit("spark", (1.0, 0.52, 0.16), 26), lit("spark_tail", (1.0, 0.40, 0.10), 9)
    lamps = 0
    routes = [(main, lambda g: float(lead(g)["u"][0]), 1.0)]
    for i in range(46):
        w, seed, v = wires[(i * 7) % (len(wires) - 1)], rnd.uniform(0, 9), rnd.uniform(0.25, 0.6)
        routes.append((w, lambda g, seed=seed, v=v: min(0.98, max(0.02, 0.5 + 0.46 * math.sin((g - a) / 30 * v * 2.4 + seed) + 0.05 * math.sin((g - a) * 0.35 + seed))), rnd.uniform(0.55, 0.9)))
    for i, (w, u, r) in enumerate(routes):
        t0, gone = own + 2 + (i * 5) % 17, i % 3 == 0

        def at(g, w=w, u=u, t0=t0, i=i):
            p = spline(w, u(g)) + Vector((0, 0, 0.09))
            if i == 0:
                return p
            q = ramp(g, t0, t0 + 20) ** 1.3
            return p.lerp(hub + Vector((0.2 * math.sin(i), -0.9, 0.2 * math.cos(i))), q) + Vector((0, 0, 0.7 * math.sin(math.pi * q)))
        for j in range(7 if i == 0 else 4):
            ob = Kit().ball((0, 0, 0), (0.066 if i == 0 else 0.052) * r * (1 - 0.14 * j), hot if j == 0 else tail, 12).ob(f"sp{i}_{j}")
            S.move(ob, lambda g, j=j, at=at, t0=t0, i=i: Matrix.Translation(at(g - 1.3 * j)) @ Matrix.Scale(max(1e-4, (1 - ramp(g, t0 + 18, t0 + 22)) if i else 1 - ramp(g, own + 19, own + 23)), 4), scale=True)
            ob.visible_shadow = False
        if i == 0 or (gone and lamps < 7):
            lamps += 1
            li = R.area((0, 0, 0), (0, 0, -1), 5.5 if i == 0 else 4.0, (1.0, 0.52, 0.20), 0.25, "DISK")
            li.visible_camera = False
            S.move(li, lambda g, at=at: Matrix.Translation(at(g) + Vector((0, -0.05, 0.42))))
    for i in range(9):                                                             # sau lõi: đi thành hàng, đều nhau
        ob = Kit().ball((0, 0, 0), 0.075, hot, 14).ob(f"row{i}")
        out = [hub + Vector((0.3, -1.0, 0.35)), hub + Vector((1.6, -2.9, 0.75)), hub + Vector((2.2, -5.5, 0.9)), hub + Vector((2.4, -9.0, 1.1))]

        def march(g, i=i, out=out):
            u = (g - own - 9 - 2.6 * i) / 34
            return Matrix.Translation(spline(out, min(1.0, max(0.0, u)))) @ Matrix.Scale(max(1e-4, ramp(u, 0, 0.04)), 4)
        S.move(ob, march, scale=True)
        ob.visible_shadow = False
    for at_, look, p, c, s in (((-9, 14, 9), (0, 6, 0), 1500, (0.42, 0.50, 1.0), 6), ((8, -3, 6), (0, 6, 0.5), 420, (0.70, 0.45, 0.95), 4), ((2.5, 5.0, 4.2), (0, 9, 1.5), 150, (1.0, 0.62, 0.38), 1.6)):
        R.area(at_, look, p, c, s).visible_camera = False
    li = R.area(tuple(hub + Vector((0, -1.6, 1.3))), tuple(hub + Vector((0, -4, -1))), 1, (1.0, 0.46, 0.16), 1.0)
    li.visible_camera = False
    S.value(li.data, "energy", lambda g: 5 + 210 * ramp(g, own - 2, own + 20))
    places.haze(S, 5, 24)


STAGES = {"lab": lab, "lab_run": lab_run, "brain": brain}
__all__ = ["STAGES", "see_through"]
