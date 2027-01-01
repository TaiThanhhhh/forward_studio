"""Xe hơi, xe nền xa, xe đạp (D-057). Dùng qua `props`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import rig as R
from mathutils import Matrix, Vector
from props_kit import clear_glass, col, empty, fabric, glass, glow, Kit, mat, pchip, put, shared, tagged

SEAT, GRIPS, BB, PEDAL = Vector((0, 0.205, 0.955)), (Vector((-0.235, -0.415, 0.995)), Vector((0.235, -0.415, 0.995))), Vector((0, 0, 0.285)), 0.170
# ---------------------------------------------------------------- xe hơi
PAINTS = {"white": (0.70, 0.70, 0.68), "silver": (0.42, 0.43, 0.44), "black": (0.010, 0.010, 0.012), "red": (0.42, 0.012, 0.010), "blue": (0.015, 0.055, 0.20), "gray": (0.09, 0.095, 0.10),
          "green": (0.018, 0.075, 0.050), "orange": (0.62, 0.13, 0.012), "yellow": (0.70, 0.36, 0.015), "beige": (0.42, 0.34, 0.23), "teal": (0.012, 0.13, 0.15)}
#        t     nóc   rìa   vai   nửa-rộng  nửa-rộng-nóc
SEDAN = ((0.00, 0.66, 0.625, 0.56, 0.70, 0.60), (0.06, 0.705, 0.668, 0.60, 0.768, 0.64), (0.25, 0.768, 0.735, 0.68, 0.848, 0.70), (0.60, 0.83, 0.80, 0.755, 0.895, 0.74), (1.00, 0.893, 0.868, 0.825, 0.915, 0.76),
         (1.24, 0.94, 0.91, 0.862, 0.92, 0.765), (1.48, 1.082, 0.992, 0.882, 0.92, 0.735), (1.78, 1.245, 1.145, 0.892, 0.92, 0.68), (2.12, 1.392, 1.318, 0.90, 0.92, 0.615), (2.38, 1.437, 1.378, 0.905, 0.92, 0.59),
         (2.80, 1.45, 1.392, 0.912, 0.92, 0.585), (3.22, 1.424, 1.362, 0.922, 0.92, 0.59), (3.55, 1.347, 1.268, 0.932, 0.918, 0.61), (3.88, 1.205, 1.115, 0.942, 0.912, 0.66), (4.10, 1.105, 1.042, 0.947, 0.905, 0.70),
         (4.40, 1.078, 1.04, 0.945, 0.885, 0.71), (4.62, 1.062, 1.022, 0.93, 0.855, 0.69), (4.70, 1.02, 0.985, 0.90, 0.822, 0.665))
HATCH = ((0.00, 0.70, 0.66, 0.59, 0.70, 0.60), (0.06, 0.745, 0.705, 0.64, 0.765, 0.64), (0.25, 0.82, 0.785, 0.72, 0.84, 0.69), (0.55, 0.90, 0.865, 0.81, 0.875, 0.72), (0.90, 0.965, 0.935, 0.885, 0.89, 0.735),
         (1.05, 0.995, 0.965, 0.905, 0.89, 0.735), (1.30, 1.16, 1.065, 0.92, 0.89, 0.71), (1.60, 1.335, 1.235, 0.932, 0.89, 0.655), (1.88, 1.455, 1.385, 0.94, 0.89, 0.605), (2.20, 1.50, 1.442, 0.947, 0.89, 0.585),
         (2.70, 1.505, 1.447, 0.96, 0.89, 0.585), (3.20, 1.485, 1.422, 0.975, 0.888, 0.59), (3.55, 1.44, 1.372, 0.99, 0.88, 0.595), (3.75, 1.36, 1.285, 1.0, 0.868, 0.605), (3.93, 1.16, 1.10, 1.0, 0.85, 0.64),
         (4.02, 1.03, 0.995, 0.96, 0.835, 0.66), (4.08, 0.98, 0.95, 0.90, 0.80, 0.64))
SUV = ((0.00, 0.86, 0.82, 0.72, 0.76, 0.66), (0.06, 0.925, 0.885, 0.78, 0.825, 0.70), (0.25, 1.00, 0.965, 0.87, 0.90, 0.75), (0.60, 1.055, 1.025, 0.95, 0.94, 0.785), (1.00, 1.095, 1.07, 1.00, 0.955, 0.80),
       (1.22, 1.13, 1.10, 1.03, 0.96, 0.80), (1.45, 1.295, 1.20, 1.045, 0.96, 0.775), (1.75, 1.485, 1.38, 1.055, 0.96, 0.72), (2.04, 1.635, 1.56, 1.06, 0.96, 0.675), (2.35, 1.69, 1.63, 1.067, 0.96, 0.655),
       (2.90, 1.70, 1.642, 1.075, 0.96, 0.655), (3.50, 1.685, 1.625, 1.085, 0.96, 0.655), (4.05, 1.65, 1.585, 1.095, 0.955, 0.66), (4.30, 1.58, 1.51, 1.10, 0.95, 0.67), (4.50, 1.40, 1.33, 1.10, 0.94, 0.70),
       (4.62, 1.20, 1.155, 1.08, 0.925, 0.73), (4.70, 1.12, 1.08, 1.02, 0.89, 0.72))
KINDS = {"sedan": NS(p=SEDAN, wheel=(0.93, 3.73), r=0.335, glassf=(1.27, 2.08), glassb=(3.36, 4.06), side=(1.60, 3.80), pillars=(2.60, 3.42), doors=(1.42, 2.60, 3.30), head=(0.545, 0.645), tail=(0.79, 0.90), seat=(2.32, 3.10, 0.42), ride=0.17),
         "hatch": NS(p=HATCH, wheel=(0.80, 3.34), r=0.325, glassf=(1.08, 1.84), glassb=(3.60, 3.99), side=(1.40, 3.62), pillars=(2.30, 3.02), doors=(1.24, 2.30, 2.93), head=(0.585, 0.69), tail=(0.86, 0.985), seat=(2.05, 2.80, 0.46), ride=0.18),
         "suv": NS(p=SUV, wheel=(0.95, 3.75), r=0.375, glassf=(1.25, 2.00), glassb=(4.30, 4.60), side=(1.58, 4.30), pillars=(2.58, 3.45), doors=(1.44, 2.58, 3.28), head=(0.70, 0.80), tail=(0.90, 1.08), seat=(2.30, 3.15, 0.60), ride=0.23)}


def _wheel_mesh(r, w=0.215):
    def make(n):
        k, rub = Kit(), col("tyre", (0.016, 0.016, 0.017), rough=0.75)
        al, dark, st = col("alloy", (0.50, 0.50, 0.51), rough=0.28, metal=1.0), col("dark", (0.006, 0.006, 0.007), rough=0.8), col("disc", (0.30, 0.29, 0.28), rough=0.35, metal=1.0)
        h, q = w / 2, r * 0.70
        k.lathe([(q, -h), (q + 0.012, -h - 0.004), (r - 0.03, -h - 0.004), (r - 0.008, -h + 0.02), (r, -h + 0.05), (r, h - 0.05), (r - 0.008, h - 0.02), (r - 0.03, h + 0.004), (q + 0.012, h + 0.004), (q, h)], rub, axis="X", n=56)
        for s in (-1, 1):
            k.lathe([(q + 0.004, s * h * 0.98), (q - 0.014, s * h * 0.96), (q - 0.022, s * h * 0.7), (q - 0.03, 0)], al, axis="X", n=48)
            k.lathe([(q * 0.80, s * 0.028), (q * 0.30, s * 0.028)], st, axis="X", n=32)
            for i in range(10):                                                    # năm cặp nan
                a = (i // 2) * math.tau / 5 + (0.17 if i % 2 else -0.17)
                b = (i // 2) * math.tau / 5 + (0.24 if i % 2 else -0.24)
                x0, x1 = s * h * 0.62, s * h * 0.86
                k.tube([(x0, 0.04 * math.cos(a), 0.04 * math.sin(a)), (x1, q * 0.55 * math.cos(a), q * 0.55 * math.sin(a)), (x1, (q - 0.012) * math.cos(b), (q - 0.012) * math.sin(b))], 0.0165, al, n=6, radii=[1.5, 1.0, 1.25])
            k.lathe([(0.075, s * h * 0.45), (0.07, s * h * 0.72), (0.035, s * h * 0.82), (0, s * h * 0.82)], al, axis="X", n=20)
        k.lathe([(q - 0.03, -0.01), (0, -0.01)], dark, axis="X", n=24)
        return k.mesh(n)
    return shared(f"wheel{r}", make)


def _car_mesh(kind):
    K = KINDS[kind]
    a = np.array(K.p)
    zt, zr, zs, wd, wr = (pchip(a[:, 0], a[:, i]) for i in range(1, 6))
    L, B, top = a[-1, 0], K.ride, NS()
    names = ("paint", "glass", "dark", "gap", "lamp", "drl", "brake", "chrome", "seat")
    P = {n: bpy.data.materials.get(tagged(f"car_{n}")) for n in names}
    ra, cz = K.r + 0.045, K.r
    n = int(L / 0.032)
    ts = sorted({round(t, 4) for t in np.linspace(0, L, n)} | {round(d + e, 4) for d in K.doors for e in (-0.0035, 0.0035)})
    s1 = np.linspace(0, 1, 17)
    flank = pchip([0, 0.12, 0.30, 0.55, 0.80, 0.92, 1.0], [0.945, 0.975, 0.992, 1.0, 0.992, 0.978, 0.955])

    def low(t):
        return B + 0.05 * max(0, 1 - t / 0.5) ** 2 + 0.09 * max(0, (t - L + 0.7) / 0.7) ** 2

    def half(t):
        """Nửa mặt cắt từ tâm gầm lên tâm nóc."""
        w, z0, z1, z2, z3, w2 = wd(t), low(t), zs(t), zr(t), zt(t), wr(t)
        pts = [(0, z0), (w * 0.6, z0), (w * 0.90, z0)] + [(w * flank(s), z0 + 0.012 + (z1 - z0 - 0.012) * s) for s in s1]
        x0 = w * 0.955
        for q in np.linspace(0, 1, 10)[1:]:                                        # vai → mép nóc: hơi phồng
            pts.append((x0 + (w2 - x0) * q + 0.035 * math.sin(math.pi * q) * min(1, (z2 - z1) / 0.3), z1 + (z2 - z1) * q))
        for q in np.linspace(0, 1, 11)[1:]:
            pts.append((w2 * (1 - q), z2 + (z3 - z2) * (1 - (1 - q) ** 2.4)))
        return np.array(pts)

    H = np.array([half(t) for t in ts])                                            # [trạm, điểm, (x, z)]
    T = np.repeat(np.array(ts)[:, None], H.shape[1], 1)
    for wy in K.wheel:                                                             # hốc bánh: kéo lưới bám đúng vòng tròn
        d = np.hypot(T - wy, H[..., 1] - cz)
        side = np.zeros_like(d, bool)
        side[:, 3:20] = True
        near = side & (abs(d - ra) < 0.024)
        T = np.where(near, wy + (T - wy) * ra / np.maximum(d, 1e-6), T)
        H[..., 1] = np.where(near, cz + (H[..., 1] - cz) * ra / np.maximum(d, 1e-6), H[..., 1])

    def skin(c, _i, j):
        t, z = c[1] + L / 2, c[2]
        jj = j if j < 38 else 75 - j
        if jj < 2:
            return P["dark"] if not any(math.hypot(t - wy, z - cz) < ra for wy in K.wheel) else None
        if jj < 19:
            if any(math.hypot(t - wy, z - cz) < ra - 0.004 for wy in K.wheel):
                return None
            if any(abs(t - d) < 0.003 for d in K.doors) and z > B + 0.10:
                return P["gap"]
            if z < B + 0.075:
                return P["dark"]
        if 19 <= jj < 28 and K.side[0] < t < K.side[1] and zr(t) - zs(t) > 0.13:
            if jj in (19, 27):
                return P["dark"] if jj == 19 else P["paint"]
            return P["dark"] if any(abs(t - q) < 0.035 for q in K.pillars) else P["glass"]
        if jj >= 29 and (K.glassf[0] < t < K.glassf[1] or K.glassb[0] < t < K.glassb[1]):
            return P["glass"]
        return P["paint"]

    k = Kit()
    rows = []
    for i in range(len(ts)):
        right = [(x, t - L / 2, z) for (x, z), t in zip(H[i], T[i])]
        rows.append(right + [(-x, y, z) for x, y, z in reversed(right[:-1])])
    k.grid(rows, skin)
    for end, row in ((-1, rows[0]), (1, rows[-1])):                                # mũi và đuôi: mặt cong khum
        m = len(row) // 2
        cap = []
        for j in range(2, m + 1):
            x, y, z = row[j]
            cap.append([(x * u, y + end * 0.075 * (1 - u * u) * math.sin(math.pi * min(1, max(0, (z - row[2][2]) / max(1e-6, row[m][2] - row[2][2]))) * 0.92 + 0.12), z) for u in np.linspace(-1, 1, 25)])

        def face(c, _i, _j, end=end):
            x, z = abs(c[0]), c[2]
            if end < 0:
                g = K.head[0]
                return P["dark"] if (g - 0.27 < z < g - 0.10 and x < 0.60) or (g - 0.02 < z < K.head[1] - 0.012 and x < 0.38) or z < B + 0.075 else P["paint"]
            return P["dark"] if z < B + 0.20 else P["paint"]
        k.grid(cap, face)
    F, G, g = -L / 2, L / 2, K.head[0]
    for i in range(5):                                                             # nan lưới tản nhiệt
        k.box((1.10 - 0.05 * i, 0.02, 0.008), (0, F - 0.066, g - 0.125 - 0.032 * i), P["gap"], 0.002)
    k.box((0.72, 0.012, 0.012), (0, F - 0.080, (g + K.head[1]) / 2 - 0.004), P["chrome"], 0.004)
    k.box((0.34, 0.012, 0.10), (0, F - 0.085, g - 0.075), P["chrome"], 0.004)
    k.box((0.36, 0.012, 0.11), (0, G + 0.083, K.tail[0] - 0.13), P["chrome"], 0.004)
    for end, z, hh, u0, m in ((-1, K.head[1] - 0.012, 0.005, 0.57, P["drl"]), (1, (K.tail[0] + K.tail[1]) / 2 + 0.012, 0.016, 0.41, P["brake"])):   # dải đèn LED nối hai cụm đèn
        col_ = np.array((rows[0] if end < 0 else rows[-1])[2:39])
        bulge = lambda u, q, col_=col_: 0.075 * (1 - u * u) * (math.sin(math.pi * np.clip((q - col_[0, 2]) / (col_[-1, 2] - col_[0, 2]), 0, 1)) * 0.92 + 0.12)
        k.grid([[(u * float(np.interp(q, col_[:, 2], col_[:, 0])), end * (L / 2 + 0.006 + bulge(u, q)), q) for q in (z - hh, z, z + hh)] for u in np.linspace(-u0, u0, 31)], m)
    for s in (-1, 1):
        for end, z0, z1, u0, reach, m in ((-1, K.head[0], K.head[1], 0.56, 0.36, P["lamp"]), (1, K.tail[0], K.tail[1], 0.40, 0.27, P["brake"])):
            row, strip = rows[0] if end < 0 else rows[-1], []                      # cụm đèn ôm góc xe, viền gọn: tính thẳng trên mặt vỏ
            col_ = np.array(row[2:39])
            zlo, zhi = row[2][2], row[38][2]
            for q in np.linspace(0, 1, 30):
                w = math.sin(math.pi * min(1.0, 0.16 + 0.84 * q)) ** 0.55 if q > 0.4 else 0.86 + 0.14 * min(1, q / 0.25)
                w = max(0.12, w)
                line = []
                for h in np.linspace(-1, 1, 7):
                    t = max(0.0, (q - 0.42) / 0.58) * reach
                    z = (z0 + z1) / 2 + h * (z1 - z0) / 2 * w + (0.30 * t if end < 0 else 0.06 * t)
                    if q <= 0.42:
                        u, xw = u0 + (1 - u0) * q / 0.42, float(np.interp(z, col_[:, 2], col_[:, 0]))
                        line.append((s * (u * xw + 0.003 * u), end * (L / 2 + 0.006) + end * 0.075 * (1 - u * u) * (math.sin(math.pi * np.clip((z - zlo) / (zhi - zlo), 0, 1)) * 0.92 + 0.12), z))
                    else:
                        sec = half(t if end < 0 else L - t)[2:]
                        line.append((s * (float(np.interp(z, sec[:, 1], sec[:, 0])) + 0.005), end * (L / 2 - t), z))
                strip.append(line)
            k.grid(strip, m)
            mid = [strip[i][3] for i in (3, 7, 11)]
            if end < 0:
                for q in mid[:2]:
                    k.ball(Vector(q) + Vector((0, 0.010, 0.004)), 0.024, P["drl"], 12, (1, 0.7, 1))
                k.tube([Vector(r[0]) + Vector((s * 0.002, -0.004, 0.006)) for r in strip[1:24:2]], 0.0045, P["drl"], n=5)
        for wy in K.wheel:
            x = wd(wy) * 0.995
            arc = [(s * x, wy - L / 2 + (ra + 0.004) * math.cos(q), cz + (ra + 0.004) * math.sin(q)) for q in np.linspace(-0.30, math.pi + 0.30, 26)]
            k.tube(arc, 0.013, P["dark"] if kind == "suv" else P["paint"], n=6)
            well = [[(s * u, wy - L / 2 + ra * math.cos(q), cz + ra * math.sin(q)) for q in np.linspace(-0.35, math.pi + 0.35, 20)] for u in (x - 0.01, x - 0.36)]
            k.grid(well, P["gap"]).box((0.01, ra * 2, ra * 2), (s * (x - 0.36), wy - L / 2, cz + 0.02), P["gap"])
        my = K.glassf[0] + 0.40 - L / 2                                            # gương chiếu hậu
        x, z = wd(my + L / 2) * 0.955, zs(my + L / 2)
        k.tube([(s * (x - 0.02), my, z + 0.015), (s * (x + 0.07), my, z + 0.055)], 0.016, P["dark"], n=6)
        k.ball((s * (x + 0.125), my + 0.005, z + 0.085), 0.10, P["paint"], 16, (1.0, 0.62, 0.66))
        k.box((0.150, 0.006, 0.090), (s * (x + 0.125), my + 0.062, z + 0.085), P["chrome"], 0.002)
        for d in K.doors[1:]:
            t = d - 0.16
            k.box((0.026, 0.17, 0.022), (s * (wd(t) * float(flank(0.86)) + 0.010), t - L / 2, low(t) + (zs(t) - low(t)) * 0.86), P["paint"], 0.008)
        k.tube([(s * 0.52, G - 0.02, B + 0.115), (s * 0.52, G + 0.095, B + 0.115)], 0.036, P["chrome"], n=12)
        for t in K.seat[:2]:                                                       # ghế, tựa đầu nhìn thấy qua kính
            z = K.seat[2]
            k.box((0.50, 0.50, 0.14), (s * 0.36, t - L / 2, z), P["seat"], 0.05).box((0.48, 0.13, 0.62), (s * 0.36, t - L / 2 + 0.30, z + 0.34), P["seat"], 0.05, (-0.22, 0, 0))
            k.box((0.26, 0.09, 0.17), (s * 0.36, t - L / 2 + 0.41, z + 0.74), P["seat"], 0.035, (-0.15, 0, 0))
    t = K.seat[0] - 0.72
    k.box((1.42, 0.42, 0.20), (0, t - L / 2, K.seat[2] + 0.30), P["gap"], 0.05).box((1.5, 2.6, 0.02), (0, K.seat[0] + 0.3 - L / 2, B + 0.10), P["gap"])
    ring = [(0.36 + 0.185 * math.cos(q), t + 0.28 - L / 2 - 0.05 * math.sin(q), K.seat[2] + 0.36 + 0.17 * math.sin(q)) for q in np.linspace(0, math.tau, 25)]
    k.tube(ring, 0.014, P["dark"], n=6)
    top.mesh = k.mesh(tagged(f"car_{kind}"))
    return top.mesh


def driver(k, at, shirt, skin, hair):
    """Người ngồi lái ở hậu cảnh: đầu, cổ, vai, tay đặt vô lăng."""
    x, y, z = at
    k.ball((x, y + 0.02, z + 0.72), 0.105, skin, 14, (0.82, 0.95, 1.18)).ball((x, y + 0.045, z + 0.765), 0.108, hair, 14, (0.90, 0.95, 1.0))
    k.tube([(x, y + 0.05, z + 0.50), (x, y + 0.03, z + 0.64)], 0.052, skin)
    k.tube([(x, y + 0.06, z + 0.02), (x, y + 0.09, z + 0.30), (x, y + 0.06, z + 0.46), (x, y + 0.05, z + 0.54)], 0.17, shirt, n=12, radii=[1.0, 1.08, 1.05, 0.40])
    for s in (-1, 1):
        k.tube([(x + s * 0.17, y + 0.06, z + 0.46), (x + s * 0.23, y - 0.10, z + 0.26), (x + s * 0.15, y - 0.36, z + 0.36)], 0.045, shirt, radii=[1.2, 1.0, 0.75])
        k.ball((x + s * 0.145, y - 0.40, z + 0.375), 0.042, skin, 10)


def car(color="silver", kind="sedan", people=1, clear=True, name="car"):
    """Xe hơi thật: kind = sedan | hatch | suv. people = số người trong xe (0–2; người lái ngồi bên trái xe). Mũi xe hướng −y, gốc ở mặt đường giữa xe.

    .brake: vật liệu đèn phanh RIÊNG của xe → S.value(props.glow(c.brake), "default_value", fn) (0.35 = chỉ sáng nhẹ, 10 = đang phanh)
    .steer: hai cổ bánh trước (xoay z); .wheels: bốn bánh (xoay quanh x, + = tiến); .drive(S, fn) làm hết mọi việc trên."""
    K, rgb = KINDS[kind], PAINTS.get(color, color)
    paint = _paint(color, rgb)
    car_mats()
    glass("car_glass_dark", (0.03, 0.03, 0.035))
    me = bpy.data.meshes.get(tagged(f"car_{kind}")) or _car_mesh(kind)
    root = empty(name)
    body = put(f"{name}_body", me, root)
    brake = R.solid(tagged(f"brake_{name}"), (0.42, 0.008, 0.005), rough=0.18, coat=1.0, glow=0.35)
    brake.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.035, 0.012, 1)
    brake.cycles.emission_sampling = "NONE"
    for q in body.material_slots:
        what = q.material.name.split("|")[1]
        if what in ("car_paint", "car_brake") or (what == "car_glass" and not clear):
            q.link = "OBJECT"
            q.material = {"car_paint": paint, "car_brake": brake}.get(what) or bpy.data.materials[tagged("car_glass_dark")]
    L, wheels, steer = K.p[-1][0], [], []
    for i, wy in enumerate(K.wheel):
        for s in (-1, 1):
            at = (s * (pchip([q[0] for q in K.p], [q[4] for q in K.p])(wy) - 0.125), wy - L / 2, K.r)
            up = root
            if i == 0:
                up = empty(f"{name}_steer", at, root)
                steer.append(up)
            w = put(f"{name}_wheel", _wheel_mesh(K.r), up, (0, 0, 0) if i == 0 else at)
            wheels.append(w)
    if people:
        rnd = R.rng(sum(map(ord, name)) + len(bpy.data.objects))
        k = Kit()
        for s in (1, -1)[:people]:
            c = rnd.choice(((0.30, 0.05, 0.04), (0.05, 0.12, 0.22), (0.45, 0.42, 0.36), (0.06, 0.06, 0.07), (0.10, 0.20, 0.12)))
            tone = rnd.choice(((0.45, 0.24, 0.15), (0.24, 0.12, 0.07), (0.55, 0.32, 0.22)))
            driver(k, (s * 0.36, K.seat[0] - L / 2, K.seat[2] + 0.07), fabric(f"shirt{c}", c), col(f"face{tone}", tone, rough=0.5), col("hair", (0.02, 0.012, 0.008), rough=0.6))
        k.ob(f"{name}_people", root)
    out = NS(root=root, body=body, wheels=wheels, steer=steer, brake=brake, paint=paint, length=L, height=max(q[1] for q in K.p), seat=Vector((0.36, K.seat[0] - L / 2, K.seat[2] + 0.07)), r=K.r)

    def drive(S, fn, brake_fn=None):
        """fn(g) → (x, y, hướng độ, quãng đường đã đi m [, góc lái độ]). Hướng 0 = mũi xe về −y, dương = quay ngược chiều kim đồng hồ."""
        rows = {g: (*fn(g), 0.0)[:5] for g in S.film}
        S.move(root, lambda g: Matrix.Translation((rows[g][0], rows[g][1], 0)) @ Matrix.Rotation(math.radians(rows[g][2]), 4, "Z"))
        for w in wheels:
            here = w.location.copy()
            roll(S, w, lambda g: rows[g][3] / K.r, here)
        for w in steer:
            here = w.location.copy()
            S.move(w, lambda g, here=here: Matrix.Translation(here) @ Matrix.Rotation(math.radians(rows[g][4]), 4, "Z"))
        if brake_fn:
            S.value(glow(brake), "default_value", brake_fn)
        return out
    out.drive = drive
    return out


def roll(S, ob, angle, at=(0, 0, 0), axis="X"):
    """Quay đều một vật quanh trục riêng: khoá góc Euler (không bị quaternion rút ngắn khi quay nhanh)."""
    ob.rotation_mode = "XYZ"
    ob.location = at
    S.value(ob, "rotation_euler", angle, "XYZ".index(axis))
    return ob


def car_far(color="silver", kind="sedan", braking=False, lamps=True, name="far_car"):
    """Xe nền: một vật duy nhất, lưới dùng chung (thân + bánh, kính tối). Cùng gốc, cùng hướng với car()."""
    K = KINDS[kind]
    car_mats()
    key = tagged(f"car_far_{kind}")
    me = bpy.data.meshes.get(key)
    if not me:
        k, body, wh = Kit(), bpy.data.meshes.get(tagged(f"car_{kind}")) or _car_mesh(kind), _wheel_mesh(K.r)
        L, wd = K.p[-1][0], pchip([q[0] for q in K.p], [q[4] for q in K.p])
        for src, at in [(body, (0, 0, 0))] + [(wh, (s * (wd(wy) - 0.125), wy - L / 2, K.r)) for wy in K.wheel for s in (-1, 1)]:
            n = len(k.v)
            k.keep(src, n)
            k.v += [tuple(Vector(at) + v.co) for v in src.vertices]
            k.f += [tuple(i + n for i in p.vertices) for p in src.polygons]
            k.m += [k.slot(src.materials[p.material_index]) for p in src.polygons]
            k.s += [p.use_smooth for p in src.polygons]
        me = k.mesh(key)
    ob, rgb = put(name, me), PAINTS.get(color, color)
    red = col(f"tail_{'on' if braking else 'off'}", (1.0, 0.035, 0.012), rough=0.2, glow=9.0 if braking else 0.7)
    for q in ob.material_slots:
        what = q.material.name.split("|")[1]
        if what in ("car_paint", "car_brake", "car_glass"):
            q.link = "OBJECT"
            q.material = _paint(color, rgb) if what == "car_paint" else red if what == "car_brake" else glass("car_glass_dark", (0.03, 0.03, 0.035))
        elif what == "car_drl" and not lamps:
            q.link, q.material = "OBJECT", bpy.data.materials[tagged("car_lamp")]
    return ob


def _paint(color, rgb):
    key = color if isinstance(color, str) else "x".join(f"{c:.3f}" for c in color)
    return mat(f"paint_{key}", lambda n: R.solid(n, rgb, rough=0.38, metal=0.25 if max(rgb) < 0.6 else 0.0, coat=1.0))


def car_mats():
    clear_glass("car_glass", (0.62, 0.66, 0.66))
    for n, c, kw in (("dark", (0.012, 0.012, 0.013), {"rough": 0.6}), ("gap", (0.004, 0.004, 0.005), {"rough": 0.7}), ("lamp", (0.62, 0.64, 0.66), {"rough": 0.10, "metal": 0.6, "coat": 1.0}),
                     ("chrome", (0.55, 0.55, 0.55), {"rough": 0.22, "metal": 0.8}), ("seat", (0.030, 0.027, 0.025), {"rough": 0.7}), ("paint", (0.5, 0.5, 0.5), {}), ("brake", (0.30, 0.006, 0.004), {}), ("drl", (1.0, 0.95, 0.86), {"glow": 6.0})):
        col(f"car_{n}", c, **kw)


# ---------------------------------------------------------------- xe đạp
def bicycle(color=(0.02, 0.16, 0.20), name="bike"):
    """Xe đạp phố, người ngồi mặt về −y. Gốc: mặt đường, ngay dưới trục giữa. SEAT, GRIPS, BB, PEDAL là toạ độ để đặt người."""
    paint = mat(f"bike{color}", lambda n: R.solid(n, color, rough=0.25, coat=1.0, metal=0.2))
    rub, al = col("bike_rubber", (0.018, 0.018, 0.019), rough=0.7), col("bike_alloy", (0.55, 0.55, 0.55), rough=0.25, metal=1.0)
    lea, dark = col("saddle_black", (0.014, 0.014, 0.015), rough=0.55), col("bike_dark", (0.015, 0.015, 0.016), rough=0.45, metal=0.4)
    root, r = empty(name), 0.34

    def wheel(n):
        k = Kit()
        for rr, rad, m in ((r - 0.020, 0.020, rub), (r - 0.046, 0.013, col("bike_rim", (0.016, 0.016, 0.018), rough=0.32, coat=0.4))):
            k.lathe([(rr + rad * math.cos(a), rad * math.sin(a)) for a in np.linspace(0, math.tau, 11)], m, axis="X", n=72)
        k.lathe([(0, -0.05), (0.012, -0.05), (0.018, -0.03), (0.012, -0.02), (0.012, 0.02), (0.018, 0.03), (0.012, 0.05), (0, 0.05)], al, axis="X", n=14)
        k.lathe([(0.052, -0.0290), (0.080, -0.0290), (0.080, -0.0272), (0.052, -0.0272), (0.052, -0.0290)], al, axis="X", n=60)   # đĩa phanh khoan lỗ
        for i in range(24):
            a = i * math.tau / 24
            k.lathe([(0.0030, -0.0293), (0, -0.0294)], dark, (0, (0.060 + 0.012 * (i % 2)) * math.cos(a), (0.060 + 0.012 * (i % 2)) * math.sin(a)), "X", 8)
        for i in range(6):
            a = i * math.tau / 6
            k.tube([(-0.0281, 0.014 * math.cos(a), 0.014 * math.sin(a)), (-0.0281, 0.056 * math.cos(a + 0.4), 0.056 * math.sin(a + 0.4))], 0.0028, dark, n=5)
        for i in range(28):
            a, s = i * math.tau / 28, -1 if i % 2 else 1
            b = a + (0.55 if i % 4 < 2 else -0.55)
            k.tube([(s * 0.028, 0.016 * math.cos(b), 0.016 * math.sin(b)), (0, (r - 0.055) * math.cos(a), (r - 0.055) * math.sin(a))], 0.0010, dark, n=4)
        k.box((0.008, 0.030, 0.055), (0, 0.0, 0.17), col("reflector", (0.9, 0.30, 0.03), rough=0.2, coat=1.0), 0.003)
        return k.mesh(n)
    me = shared("bike_wheel", wheel)
    rear, axle = Vector((0, 0.435, r)), Vector((0, -0.625, r))
    head0, head1 = Vector((0, -0.455, 0.70)), Vector((0, -0.405, 0.87))                # ống cổ
    k, st = Kit(), SEAT + Vector((0, 0, -0.10))
    k.tube([BB, st], 0.0155, paint, n=12).tube([BB, head0 + Vector((0, 0.008, 0.02))], 0.019, paint, n=12).tube([BB.lerp(st, 0.86), head1 + Vector((0, 0.008, -0.02))], 0.0155, paint, n=12)
    k.tube([head0, head1], 0.021, paint, n=12).lathe([(0.030, -0.036), (0.030, 0.036)], al, BB, "X", 16)
    for s in (-1, 1):
        k.tube([BB + Vector((s * 0.03, 0.02, 0)), rear + Vector((s * 0.062, 0, 0))], 0.0095, paint).tube([BB.lerp(st, 0.84) + Vector((s * 0.014, 0, 0)), rear + Vector((s * 0.062, 0, 0))], 0.0080, paint)
    k.tube([st, SEAT + Vector((0, 0.005, -0.04))], 0.0125, al)
    seat = [[(w * u, y, z - 0.035 * abs(u) ** 2.2) for u in np.linspace(-1, 1, 11)] for w, y, z in ((0.012, -0.155, -0.012), (0.024, -0.14, 0), (0.030, -0.06, -0.002), (0.050, 0.03, 0.002), (0.078, 0.09, 0.010), (0.072, 0.125, 0.012), (0.03, 0.135, 0.0))]
    k.grid(seat, lea, mx=Matrix.Translation(SEAT))
    k.tube([rear + Vector((-0.045, 0, 0.034)), Vector((-0.045, 0.0, BB.z + 0.052))], 0.0035, dark, n=5).tube([rear + Vector((-0.045, 0, -0.034)), Vector((-0.045, 0.0, BB.z - 0.052))], 0.0035, dark, n=5)
    k.lathe([(0.034, -0.045), (0.034, -0.050), (0, -0.050)], dark, rear, "X", 20)
    for i in range(6):                                                             # líp nhiều tầng, cùi đề, ngàm phanh sau, đèn LED sau
        k.lathe([(0.052 - 0.006 * i, -0.030 - 0.0032 * i), (0.052 - 0.006 * i, -0.0315 - 0.0032 * i), (0.02, -0.0315 - 0.0032 * i)], al if i % 2 else dark, rear, "X", 30)
    k.box((0.020, 0.030, 0.052), rear + Vector((-0.062, 0.028, -0.052)), dark, 0.005, (0.35, 0, 0)).lathe([(0.017, -0.003), (0.017, 0.003), (0, 0.003)], dark, rear + Vector((-0.052, 0.036, -0.088)), "X", 18).box((0.018, 0.040, 0.030), rear + Vector((-0.040, -0.062, 0.048)), dark, 0.005)
    k.box((0.020, 0.016, 0.034), SEAT + Vector((0, 0.022, -0.105)), dark, 0.005).box((0.014, 0.003, 0.028), SEAT + Vector((0, 0.031, -0.105)), col("bike_tail", (1.0, 0.03, 0.015), glow=5.0), 0.001)
    k.ob(f"{name}_frame", root)
    wheel_r = put(f"{name}_wheel_r", me, root, rear)
    axis = (head1 - head0).normalized()
    front = empty(f"{name}_front", head0, root)                                     # toạ độ cục bộ: z = trục lái
    tilt = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
    base = Matrix.Translation(head0) @ tilt
    front.matrix_basis = base
    inv, k = base.inverted(), Kit()
    for s in (-1, 1):
        k.tube([inv @ (head0 + Vector((s * 0.050, 0, -0.025))), inv @ (axle.lerp(head0, 0.45) + Vector((s * 0.052, 0, 0))), inv @ (axle + Vector((s * 0.050, 0, 0)))], 0.0125, paint, radii=[1.1, 1.0, 0.75])
    k.tube([inv @ (head0 + Vector((-0.055, 0, -0.022))), inv @ (head0 + Vector((0.055, 0, -0.022)))], 0.016, paint)
    k.tube([inv @ head1, inv @ (head1 + axis * 0.085), inv @ (head1 + axis * 0.10 + Vector((0, -0.045, 0)))], 0.0135, al, res=4)
    c = head1 + axis * 0.10 + Vector((0, -0.045, 0))
    k.tube([inv @ q for q in ((GRIPS[0] + Vector((-0.06, 0.02, -0.004))), GRIPS[0], c + Vector((-0.10, 0.004, 0.012)), c, c + Vector((0.10, 0.004, 0.012)), GRIPS[1], GRIPS[1] + Vector((0.06, 0.02, -0.004)))], 0.0115, al, n=10, res=5)
    for q, s in zip(GRIPS, (-1, 1)):
        k.tube([inv @ (q + Vector((-s * 0.05, -0.012, 0.003))), inv @ (q + Vector((s * 0.062, 0.021, -0.004)))], 0.0165, rub, n=12)
        k.tube([inv @ (q + Vector((-s * 0.065, -0.02, 0.0))), inv @ (q + Vector((-s * 0.02, -0.055, -0.012))), inv @ (q + Vector((s * 0.045, -0.040, -0.018)))], 0.005, dark, n=6)
    t = Matrix.Translation(inv @ (c + Vector((0, -0.038, -0.006)))) @ tilt.inverted()   # đèn LED trước, ngàm phanh, dây dầu
    k.box((0.034, 0.056, 0.026), (0, 0, 0), dark, 0.008, mx=t).box((0.026, 0.003, 0.016), (0, -0.0285, 0), col("bike_led", (1.0, 0.96, 0.88), glow=7.0), 0.001, mx=t)
    t = Matrix.Translation(inv @ axle) @ tilt.inverted()
    k.box((0.022, 0.034, 0.050), (-0.036, 0.062, 0.050), dark, 0.006, (-0.7, 0, 0), mx=t)
    k.tube([inv @ (GRIPS[0] + Vector((0.05, -0.03, -0.006))), inv @ (c + Vector((-0.09, -0.055, -0.03))), inv @ (head0 + Vector((-0.035, -0.055, -0.02))), inv @ (axle + Vector((-0.050, 0.055, 0.085)))], 0.0026, dark, n=6, res=7)
    k.ob(f"{name}_bar", front)
    wheel_f = put(f"{name}_wheel_f", me, front, inv @ axle)
    wheel_f.rotation_mode = "QUATERNION"
    hold = empty(f"{name}_axle", (0, 0, 0), front)
    hold.matrix_basis = Matrix.Translation(inv @ axle) @ tilt.inverted()
    wheel_f.parent, wheel_f.location = hold, (0, 0, 0)
    crank = empty(f"{name}_crank", BB, root)
    k = Kit()
    k.lathe([(0.052, -0.043), (0.090, -0.043), (0.094, -0.045), (0.090, -0.047), (0.052, -0.047), (0.052, -0.043)], dark, axis="X", n=40)
    for i in range(5):
        a = i * math.tau / 5
        k.tube([(-0.046, 0, 0), (-0.046, 0.075 * math.cos(a), 0.075 * math.sin(a))], 0.006, al, n=6)
    for s in (-1, 1):
        k.tube([(s * 0.058, 0, 0), (s * 0.066, 0, -s * PEDAL)], 0.0105, al, n=8, radii=[1.3, 0.9])
    k.ob(f"{name}_arms", crank)
    pedals = []
    for s in (-1, 1):                                                              # bàn đạp phải (x âm) ở trên khi góc = 0
        p = empty(f"{name}_pedal", (s * 0.115, 0, -s * PEDAL), crank)
        Kit().box((0.090, 0.085, 0.020), (0, 0, 0), dark, 0.006).box((0.100, 0.012, 0.024), (0, -0.040, 0), al, 0.003).box((0.100, 0.012, 0.024), (0, 0.040, 0), al, 0.003).ob(f"{name}_pad", p)
        pedals.append(p)
    out = NS(root=root, front=front, wheel_f=wheel_f, wheel_r=wheel_r, crank=crank, pedals=pedals, rest=base, r=r)
    out.pedal = lambda side, a: BB + Vector((side * 0.115, side * PEDAL * math.sin(a), -side * PEDAL * math.cos(a)))   # side −1 = chân phải (x âm); a = góc đùi đĩa (rad)

    def ride(S, dist, steer=lambda _g: 0.0, gear=2.6):
        """dist(g) = quãng đường (m); steer(g) = góc lái độ. Trả về hàm góc đùi đĩa theo khung (rad) để đặt bàn chân."""
        for w in (wheel_f, wheel_r):
            roll(S, w, lambda g: dist(g) / r, w.location.copy())
        turn = lambda g: dist(g) / (r * gear)
        roll(S, crank, turn, BB)
        for p in pedals:
            roll(S, p, lambda g: -turn(g), p.location.copy())
        S.move(front, lambda g: base @ Matrix.Rotation(math.radians(steer(g)), 4, "Z"))
        return turn
    out.ride = ride
    return out
