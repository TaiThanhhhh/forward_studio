"""Đồ nghề của phim `coaster`: đường ray thật (tính từ góc dốc), đoàn tàu, công viên phía dưới, người ngồi, tóc bay, dép, bánh mì.

Ray nằm trong mặt phẳng x = 0, tàu chạy về −y. Mọi chỗ trên tàu tính trong hệ của hàng ghế: x ngang, y về phía sau, z vuông góc mặt ray; `row(s)` đưa ra thế giới."""
import math

import belly_body as B
import belly_water as W
import body_kit as BK
import bmesh
import bpy
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from moves import mood
from props import col, Kit

G = 9.81
ease, path = B.ease, B.path
NINA = {"build": "woman", "skin": "#d9a27c", "hair": "#5a2f1c", "hairdo": "long", "top": "tee:#f0b429", "bottom": "shorts:#2f5d8c", "shoes": "bare"}
THEO = {"build": "man", "skin": "#8a5a3c", "hair": "#17100b", "hairdo": "curly", "beard": "stubble", "top": "tee:#2f8f83", "bottom": "jeans:#33435c", "shoes": "sneakers:#e8e4da"}
RIDERS = [
    {"build": "man", "skin": "#d8a583", "hair": "#8a5a30", "top": "polo:#d9d2c0", "bottom": "shorts:#3d4a3a", "shoes": "sneakers"},
    {"build": "woman", "skin": "#6b4028", "hair": "#120d0a", "hairdo": "ponytail", "top": "tee:#d9574a", "bottom": "jeans:#22304a", "shoes": "sneakers"},
    {"build": "teen", "skin": "#c98f6a", "hair": "#2b1a10", "top": "hoodie:#7a5a96", "bottom": "jeans:#2a3a52", "shoes": "sneakers"},
    {"build": "woman", "skin": "#e0b090", "hair": "#b0703a", "hairdo": "bob", "top": "tee:#35608a", "bottom": "shorts:#ddd6c4", "shoes": "sneakers"},
]
SIZE = {"woman": 0.94, "teen": 0.93, "kid": 0.68, "man": 1.0}

# ================================================================ đường ray
DS = 0.25
FLOOR, SEAT = 0.42, 0.40                                                           # sàn toa trên mặt ray, mặt nệm trên sàn
PITCH, SIDE = 1.16, 0.29                                                           # hai hàng ghế cách nhau, chỗ ngồi lệch tâm
_LEGS = [(0, 0), (32, 0), (50, 27), (150, 27), (166, 6), (186, -76), (217, -76), (250, 0), (268, 36), (282, 36), (322, -36), (336, -36), (360, 0), (380, 27), (408, 27), (426, 0), (520, 0)]   # (mét dọc ray, góc dốc)


def _track():
    s = np.arange(0, _LEGS[-1][0] + DS, DS)
    th = np.interp(s, *zip(*_LEGS, strict=True))
    k = np.exp(-0.5 * (np.arange(-24, 25) / 9.0) ** 2)                             # góc dốc đổi êm: không có chỗ gãy
    th = np.radians(np.convolve(np.pad(th, 24, mode="edge"), k / k.sum(), "valid"))
    y = -np.concatenate([[0], np.cumsum(np.cos((th[1:] + th[:-1]) / 2) * DS)])
    z = 2.2 + np.concatenate([[0], np.cumsum(np.sin((th[1:] + th[:-1]) / 2) * DS)])
    return s, th, y, z


S_, TH, Y_, Z_ = _track()
Z_ = Z_ + max(0.0, 2.2 - float(Z_.min()))                                          # chỗ thấp nhất vẫn trên mặt đất
END = float(S_[-1])
CREST = float(S_[np.argmax(Z_)])                                                   # đỉnh dốc lớn
HOP = float(S_[(S_ > 260) & (S_ < 340)][np.argmax(Z_[(S_ > 260) & (S_ < 340)])])  # đỉnh đồi thấp chạy nhanh
LOW = float(S_[(S_ > 190) & (S_ < 270)][np.argmin(Z_[(S_ > 190) & (S_ < 270)])])  # đáy dốc


def at(s):
    return Vector((0, float(np.interp(s, S_, Y_)), float(np.interp(s, S_, Z_))))


def slope(s):
    return float(np.interp(s, S_, TH))


def row(s):
    """Hệ của hàng ghế có tâm ở mét thứ s: x ngang, y về sau, z lên theo mặt ray."""
    c, q = math.cos(slope(s)), math.sin(slope(s))
    m = Matrix(((1, 0, 0), (0, c, q), (0, -q, c))).to_4x4()
    m.translation = at(s)
    return m


def ride(rows):
    """rows = [(khung phim, mét)] → hàm(khung) → mét, chạy êm qua các mốc."""
    f = path(rows) if len(rows) > 2 else None
    (a, x), (b, y) = rows[0], rows[-1]
    return f or (lambda g: x + (y - x) * (g - a) / (b - a))


def roll(f0, s0, v0, *, slow=1.0, drag=0.985):
    """Thả tàu chạy theo thế năng: mét thứ s0 ở khung f0, tốc độ v0 m/s; slow = quay chậm mấy phần. Tính cả lùi về trước f0."""
    dt = slow / 30 / 8
    fw, bw = [s0], [s0]
    for out, sign in ((fw, 1), (bw, -1)):
        s, e = s0, 0.5 * v0 * v0 + G * at(s0).z
        for i in range(8 * 260):
            v = math.sqrt(max(1.0, 2 * (e * 1.0 - G * at(s).z))) * drag
            s = min(END - 12, max(12.0, s + sign * v * dt))
            if i % 8 == 7:
                out.append(s)
    n = len(fw) - 1
    return lambda g: float(np.interp(g - f0, np.arange(-n, n + 1), [*bw[:0:-1], *fw]))


def rail_mats(warm=1.0):
    return (Q.grain("rail_paint", (0.50 * warm, 0.045, 0.030), (0.66 * warm, 0.075, 0.045), scale=3, bump=0.05, rough=0.32, coat=0.5),
            col("rail_run", (0.52, 0.53, 0.55), rough=0.22, metal=0.95), col("post_white", (0.70, 0.69, 0.66), rough=0.42, coat=0.2))


def track(a=0.0, b=END, *, posts=True, catwalk=True):
    """Ray thép ống: hai ray chạy, dầm hộp bên dưới, tà vẹt chữ V, trụ chữ A, lối đi có lan can ở dốc kéo."""
    red, run, white = rail_mats()
    s = np.arange(max(0, a), min(END, b), 0.5)
    fr = [row(x) for x in s]
    k = Kit()

    def sweep(x, z, r, m, n=12, sq=False):
        ring = [(math.cos(math.tau * (i + 0.5) / n), math.sin(math.tau * (i + 0.5) / n)) for i in range(n)]
        if sq:
            ring = [(math.copysign(min(1, abs(p) * 1.35), p), math.copysign(min(1, abs(q) * 1.35), q)) for p, q in ring]
        k.grid([[tuple(f @ Vector((x + p * r, 0, z + q * r))) for p, q in ring] for f in fr], m, wrap=True)
    for q in (-1, 1):
        sweep(q * 0.55, 0.0, 0.062, red)
        k.grid([[tuple(f @ Vector((q * 0.55 + p * 0.030, 0, 0.0635 - 0.006 * abs(p)))) for p in (-1, 0, 1)] for f in fr], run)   # vệt bánh xe mài bóng
    sweep(0, -0.62, 0.20, red, 16, True)
    for x in np.arange(math.ceil(max(0, a)), min(END, b), 1.05):
        f = row(x)
        for q in (-1, 1):
            k.tube([f @ Vector((q * 0.16, 0, -0.50)), f @ Vector((q * 0.55, 0, -0.03))], 0.042, red, n=8)
        k.tube([f @ Vector((-0.50, 0, -0.045)), f @ Vector((0.50, 0, -0.045))], 0.032, red, n=8)
    k.ob("track")
    if posts:
        k = Kit()
        for x in np.arange(math.ceil(max(6, a) / 11) * 11, min(END, b), 11):
            f = row(x)
            p = f @ Vector((0, 0, -0.80))
            if p.z < 1.0:
                continue
            tall, out = p.z, 0.16 * p.z + 0.35
            lean = Vector((0, 0.0, 0))
            for q in (-1, 1):
                foot = Vector((q * out, p.y, 0)) + lean
                k.tube([p, foot], 0.13 + 0.0016 * tall, white, n=14).lathe([(0.42, 0), (0.42, 0.18), (0.20, 0.24)], white, foot, n=16)
                k.lathe([(0.34, 0.0), (0.34, 0.03), (0.0, 0.03)], run, foot + Vector((0, 0, 0.18)), n=12)
            for z in np.arange(9, tall - 4, 11):                                   # giằng ngang
                w = out * (1 - z / tall)
                k.tube([(-w, p.y, z), (w, p.y, z)], 0.065, white, n=10)
        k.ob("supports")
    if catwalk and a < 158 and b > 40:
        k, st = Kit(), col("walk_steel", (0.30, 0.31, 0.32), rough=0.5, metal=0.8)
        xs = np.arange(max(a, 36), min(b, 160), 0.5)
        k.grid([[tuple(row(x) @ Vector((u, 0, -0.05))) for u in (0.85, 1.45)] for x in xs], st, smooth=False)
        for h in (0.50, 1.0):
            k.tube([row(x) @ Vector((1.47, 0, h)) for x in xs[::3]], 0.018, st, n=6)
        for x in xs[::4]:
            k.tube([row(x) @ Vector((1.47, 0, -0.05)), row(x) @ Vector((1.47, 0, 1.0))], 0.018, st, n=6).tube([row(x) @ Vector((0.2, 0, -0.60)), row(x) @ Vector((1.45, 0, -0.07))], 0.03, st, n=6)
        k.ob("catwalk")


# ================================================================ đoàn tàu
def _closed(k, rings, m):
    """Lưới nhiều vòng khép kín cả hai đầu: khối đặc thật, mặt nào cũng biết quay ra ngoài."""
    a = np.array(rings, float)
    ends = [np.repeat(a[i].mean(0)[None], a.shape[1], 0) for i in (0, -1)]
    k.grid(np.concatenate([ends[0][None], a, ends[1][None]]), m, wrap=True)


def _shell(prof, m, k):
    """Vỏ nhựa lượn: prof = [(y, [(x, z)…])] đối xứng qua x = 0."""
    _closed(k, [[(x, y, z) for x, z in r] + [(-x, y, z) for x, z in r[::-1]] for y, r in prof], m)


def right(me):
    """Quay mọi mặt ra ngoài: hộp vát cạnh của Kit có nửa số mặt quay ngược, phép đo lún hiểu nhầm là đang ở trong vật."""
    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.to_mesh(me)
    b.free()
    return me


def _row_mesh(n, nose=False):
    """Một toa một hàng hai ghế. Gốc = tâm mặt ray dưới hông người ngồi."""
    blue, trim = col("car_blue", (0.020, 0.075, 0.26), rough=0.22, coat=0.9), col("car_gold", (0.80, 0.46, 0.05), rough=0.3, coat=0.7)
    pad, foam = Q.grain("seat_vinyl", (0.030, 0.030, 0.034), (0.070, 0.070, 0.076), scale=160, bump=0.35, dist=0.0008, rough=0.42), col("seat_edge", (0.62, 0.34, 0.03), rough=0.45)
    steel, dark, tyre = col("bogie", (0.36, 0.37, 0.39), rough=0.35, metal=0.9), col("car_floor", (0.045, 0.047, 0.05), rough=0.7), col("urethane", (0.42, 0.045, 0.035), rough=0.35)
    k = Kit()
    k.box((1.16, 1.02, 0.05), (0, -0.10, FLOOR - 0.03), dark, 0.012)
    for i in range(9):                                                             # sàn nhôm gân chống trượt
        k.box((1.06, 0.012, 0.004), (0, -0.56 + 0.055 * i, FLOOR - 0.003), steel, 0.001)
    for q in (-1, 1):                                                              # hông xe thấp: từ ngoài nhìn thấy đùi và nệm
        _closed(k, [[(q * (0.585 + b), y, z) for b, z in ((-0.03, 0.30), (0.035, 0.34), (0.050, 0.47), (0.040, h), (0.0, h + 0.020), (-0.035, h), (-0.035, FLOOR - 0.02))] for y, h in ((-0.64, 0.60), (-0.50, 0.585), (-0.25, 0.60), (0.0, 0.66), (0.18, 0.80), (0.36, 0.86), (0.42, 0.80))], blue)
        k.tube([(q * 0.638, -0.62, 0.475), (q * 0.642, -0.2, 0.475), (q * 0.640, 0.16, 0.50), (q * 0.634, 0.41, 0.56)], 0.011, trim, n=8, res=5)
    for q in (-1, 1):
        x, top = q * SIDE, FLOOR + SEAT
        cut = lambda y, d, w=0.200, x=x, top=top: [(x + u * w, y, top + z) for u, z in ((-1.06, d - 0.030), (-0.97, d - 0.007), (-0.80, d), (-0.4, d), (0, d), (0.4, d), (0.80, d), (0.97, d - 0.007), (1.06, d - 0.030), (1.06, -0.105), (0.95, -0.118), (-0.95, -0.118), (-1.06, -0.105))]  # noqa: E731
        _closed(k, [cut(-0.292, -0.045, 0.190), cut(-0.284, -0.018), cut(-0.262, -0.005), cut(-0.20, -0.002), cut(-0.12, -0.008), cut(-0.05, -0.024), cut(0.02, -0.038), cut(0.10, -0.040), cut(0.18, -0.036)], pad)   # nệm lòng chảo: lún chỗ mông
        k.box((0.40, 0.40, 0.26), (x, -0.02, top - 0.235), dark, 0.02)
        for u in (-1, 1):                                                          # má nệm hai bên
            k.box((0.046, 0.43, 0.085), (x + u * 0.232, -0.03, top - 0.046), foam, 0.021)
        ring = [(-0.06, 0.205), (0.10, 0.215), (0.30, 0.220), (0.46, 0.205), (0.56, 0.150), (0.62, 0.130), (0.74, 0.135), (0.82, 0.120), (0.845, 0.07)]
        us = np.linspace(-1, 1, 9)
        _closed(k, [[(x + u * w, 0.152 + 0.165 * (z - 0.1) - 0.048 * abs(u) ** 2.2, top + z) for u in us] + [(x - u * (w + 0.012), 0.207 + 0.175 * (z - 0.1) + 0.030 * (1 - abs(u) ** 2), top + z) for u in us] for z, w in ring],
                lambda _c, _i, j: pad if j < 8 else blue)
        for u in (-1, 1):                                                          # viền nối hai mặt lưng ghế
            pts = [(x + u * w, 0.167 + 0.170 * (z - 0.1), top + z) for z, w in ((-0.06, 0.208), (0.10, 0.219), (0.30, 0.225), (0.46, 0.210), (0.56, 0.156), (0.62, 0.136), (0.74, 0.140), (0.82, 0.124))]
            k.tube(pts, 0.022, foam, n=8, res=4)
        k.tube([(x - 0.115, 0.293, top + 0.84), (x, 0.298, top + 0.862), (x + 0.115, 0.293, top + 0.84)], 0.022, foam, n=8, res=5)
        k.box((0.10, 0.12, 0.10), (x, -0.545, FLOOR + 0.04), steel, 0.012)          # ổ trục thanh chắn
    for q in (-1, 1):                                                              # cụm bánh: chạy trên, kẹp hông, giữ dưới
        for y in (-0.36, 0.20):
            k.lathe([(0.0, -0.045), (0.085, -0.045), (0.135, -0.040), (0.140, 0.0), (0.135, 0.040), (0.085, 0.045), (0.0, 0.045)], tyre, (q * 0.55, y, 0.205), "X", 26)
            k.lathe([(0.0, -0.05), (0.060, -0.05), (0.060, 0.05), (0.0, 0.05)], steel, (q * 0.55, y, 0.205), "X", 14)
        k.lathe([(0.0, -0.035), (0.080, -0.035), (0.085, 0.0), (0.080, 0.035), (0.0, 0.035)], tyre, (q * 0.55, -0.08, -0.150), "X", 22)
        k.lathe([(0.0, -0.035), (0.070, -0.035), (0.074, 0.0), (0.070, 0.035), (0.0, 0.035)], tyre, (q * 0.690, -0.08, 0.0), "Z", 20)
        k.box((0.050, 0.72, 0.10), (q * 0.655, -0.08, 0.23), steel, 0.012).box((0.045, 0.16, 0.42), (q * 0.775, -0.08, 0.02), steel, 0.012).box((0.16, 0.12, 0.035), (q * 0.70, -0.08, 0.215), steel, 0.008)
        k.box((0.22, 0.09, 0.04), (q * 0.665, -0.08, -0.20), steel, 0.008)
    k.tube([(0, 0.42, 0.28), (0, 0.62, 0.28)], 0.035, steel, n=10)                 # móc nối
    if nose:
        prof = [(-0.62, [(0.0, 0.92), (0.30, 0.91), (0.55, 0.84), (0.63, 0.66), (0.60, 0.36), (0.40, 0.26), (0.0, 0.24)]), (-0.86, [(0.0, 0.90), (0.28, 0.885), (0.50, 0.80), (0.58, 0.64), (0.55, 0.38), (0.36, 0.27), (0.0, 0.25)]),
                (-1.10, [(0.0, 0.80), (0.22, 0.78), (0.40, 0.70), (0.46, 0.58), (0.44, 0.40), (0.28, 0.30), (0.0, 0.28)]), (-1.30, [(0.0, 0.64), (0.13, 0.625), (0.24, 0.58), (0.28, 0.51), (0.26, 0.42), (0.16, 0.36), (0.0, 0.345)]), (-1.40, [(0.0, 0.52), (0.03, 0.52), (0.05, 0.51), (0.06, 0.49), (0.05, 0.47), (0.03, 0.46), (0.0, 0.46)])]
        _shell(prof, blue, k)
        rim = [(x * 0.965, 0.60 + (z - 0.60) * 0.965) for x, z in prof[0][1]]        # vách trước chân đúng dáng miệng mũi xe, góc không thò ra ngoài
        rim = rim + [(-x, z) for x, z in rim[::-1]]
        _closed(k, [[(x, y, z) for x, z in rim] for y in (-0.590, -0.640)], dark)
        for q in (-1, 1):
            k.tube([(q * 0.60, -0.62, 0.62), (q * 0.55, -0.88, 0.60), (q * 0.44, -1.11, 0.55), (q * 0.27, -1.31, 0.49)], 0.014, trim, n=8, res=6)
    return right(k.mesh(n))


BAR = Vector((0, -0.215, SEAT + 0.362))                                            # tâm thanh đệm, tính từ (x ghế, sàn)


def _bar_mesh(n):
    """Thanh chắn đùi: cần thép từ sàn vòng lên, thanh đệm ngang, hai tay nắm."""
    steel, pad, grip = col("bar_steel", (0.50, 0.51, 0.53), rough=0.26, metal=0.95), Q.grain("bar_foam", (0.030, 0.030, 0.033), (0.066, 0.066, 0.070), scale=140, bump=0.3, dist=0.0008, rough=0.5), col("bar_grip", (0.72, 0.36, 0.03), rough=0.45)
    k = Kit()
    k.tube([(0, -0.545, 0.05), (0, -0.560, 0.30), (0, -0.510, SEAT + 0.235), (0, -0.37, SEAT + 0.360), tuple(BAR)], 0.022, steel, n=12, res=7)
    k.tube([(-0.170, BAR.y, BAR.z), (0.170, BAR.y, BAR.z)], 0.040, pad, n=20)
    for q in (-1, 1):
        k.ball((q * 0.170, BAR.y, BAR.z), 0.040, pad, 16)
        k.tube([(q * 0.105, BAR.y - 0.01, BAR.z + 0.020), (q * 0.112, BAR.y - 0.045, BAR.z + 0.085), (q * 0.095, BAR.y - 0.060, BAR.z + 0.135)], 0.0155, grip, n=12, res=6)
        k.ball((q * 0.095, BAR.y - 0.060, BAR.z + 0.135), 0.0175, grip, 12)
    return right(k.mesh(n))


HOLD = {q: Vector((x * 0.086, BAR.y - 0.064, BAR.z + 0.086)) for q, x in (("R", -1), ("L", 1))}   # giữa tay nắm


def train(S, s, rows=6, *, bar=None, skip=()):
    """Đoàn tàu: s(khung) = mét của hàng đầu; hàng i ở s − i·PITCH. bar(khung) = độ mở thanh chắn (độ)."""
    for i in range(rows):
        if i in skip:
            continue
        me = Q.shared("coaster_nose" if i == 0 else "coaster_row", lambda n, i=i: _row_mesh(n, i == 0))
        ob = Q.put(f"row{i}", me)
        S.move(ob, lambda g, i=i: row(s(g) - i * PITCH))
        for q in (-1, 1):
            b = Q.put(f"bar{i}{q}", Q.shared("coaster_bar", _bar_mesh))
            piv = Vector((q * SIDE, -0.545, FLOOR + 0.05))
            S.move(b, lambda g, i=i, q=q, piv=piv: row(s(g) - i * PITCH) @ Matrix.Translation(piv) @ Matrix.Rotation(math.radians(bar(g, i, q) if bar else 0.0), 4, "X") @ Matrix.Translation(Vector((q * SIDE, 0, FLOOR)) - piv))


def place_of(s, i, q, size=1.0, lift=None):
    """Chỗ của người ngồi hàng i, bên q (−1 trái ảnh, +1): hông ngay trên nệm, bay lên lift(khung) mét."""
    return lambda g: row(s(g) - i * PITCH) @ Matrix.Translation((q * SIDE, 0.008, FLOOR + (SEAT - SEAT * size) + (lift(g) if lift else 0.0))) @ Matrix.Scale(size, 4)


def sit(**kw):
    return {**moves.seat_pose(SEAT, 0.0 if kw.pop("bare", False) else moves.SHOE, **kw)}


def rider(S, name, look, s, i, q, *, keys=(), lift=None, hands="RL", extra=False, up=None, seed=3, gaze=(0, -4, 1.1), feet=0.0, more=None, shod=False):
    """Người ngồi trên tàu: hai tay nắm tay cầm của thanh chắn, up(khung) 0..1 = giơ hai tay lên trời; feet = chân nhấc theo độ bay; shod = chân trần nhưng đi dép."""
    size = SIZE[look["build"]]
    root = place_of(s, i, q, size, lift)
    base = sit(bare=look.get("shoes") == "bare" and not shod, look=gaze)
    m = moves.Move(base, {}, root).plus(moves.idle("seated", seed, arms=False, look=False, k=0.8))
    if lift:
        k = feet or 1.0
        m = m.plus({"+ftR": lambda g: (1.0, (0, -0.35 * k * lift(g), 0.75 * k * lift(g) + 0.008 * math.sin(g * 0.13 + seed))), "+ftL": lambda g: (1.0, (0, -0.10 * k * lift(g), 0.45 * k * lift(g) + 0.008 * math.sin(g * 0.11 + 2 + seed))),
                    "+headr": lambda g: (1.0, (-26 * lift(g), 0, 0))})
    if more:
        m = m.plus(more)
    seat = lambda g: row(s(g) - i * PITCH) @ Matrix.Translation((q * SIDE, 0, FLOOR))  # noqa: E731
    for h in "RL":
        x = -1 if h == "R" else 1
        high = Vector((x * 0.30, -0.16, SEAT + 1.18 * size))

        def to(g, h=h, high=high, x=x):
            u = up(g) if up else 0.0
            return seat(g) @ (HOLD[h].lerp(high, u) + Vector((x * 0.05 * math.sin(g * 0.21 + x), 0.03 * math.sin(g * 0.17 + 2 * x), 0.05 * math.sin(g * 0.19 + x + 1))) * u)
        if h in hands or up:
            v = up or (lambda _g: 0.0)
            m = m.but(h, **moves.hand_on(to, h, root=m["root"], body=m.pose, curl=lambda g, v=v: 0.98 - 0.70 * v(g), out=0.55, had=lambda g, v=v, x=x: Vector((-x * 0.86, -0.42, 0.10)).lerp(Vector((x * 0.10, -0.25, 1.0)), v(g)),
                                         hap=lambda g, v=v, x=x: Vector((-x * 0.10, -0.62, -0.76)).lerp(Vector((-x * 0.2, -0.95, -0.1)), v(g))))
    S.person(name, look=look, keys=keys, extra=extra, **m)
    return m


def fill(S, s, rows, taken=(), *, lift=None, up=None):
    """Khách ở các hàng khác: người nền có xương, mỗi người một nhịp."""
    n = 0
    for i in rows:
        for q in (-1, 1):
            if (i, q) in taken:
                continue
            lk = RIDERS[n % 4]
            rider(S, f"guest{n}", lk, s, i, q, extra=True, lift=lift, up=(lambda g, n=n: (up(g) if up else 0.0) * (0.0 if n % 3 == 1 else 1.0)), seed=11 + n, keys=[(S.film[0] - 5, mood(("joy", "fear", "surprise", "joy")[n % 4], 0.9), 0)])
            n += 1


# ================================================================ tóc bay
def loose_hair(S, who, amount, *, up=(0, 0.25, 1.0), reach=0.80):
    """Tóc sợi mất trọng lượng: xoè ra và dựng lên theo chiều dài sợi. amount(khung) 0..1; up tính trong hệ của đầu."""
    if S.ghost:
        return
    for ob in [o for o in bpy.data.objects if o.type == "CURVES" and f"{who}:" in o.name and "hair" in o.name]:
        g = bpy.data.node_groups.new(f"float|{who}", "GeometryNodeTree")
        g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        N = lambda k: g.nodes.new(k)  # noqa: E731, B023
        i, o, put, pos, par, ln = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeSetPosition"), N("GeometryNodeInputPosition"), N("GeometryNodeSplineParameter"), N("ShaderNodeValue")
        clock = N("ShaderNodeValue")
        S.value(ln.outputs[0], "default_value", amount)
        S.value(clock.outputs[0], "default_value", lambda f: f / 30 * 0.55)

        def m_(op, a, b=None, g=g):
            n = g.nodes.new("ShaderNodeMath")
            n.operation = op
            for j, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, (int, float)):
                    n.inputs[j].default_value = v
                else:
                    g.links.new(v, n.inputs[j])
            return n.outputs[0]

        def v_(op, a, b=None, scale=None, g=g):
            n = g.nodes.new("ShaderNodeVectorMath")
            n.operation = op
            for j, v in enumerate((a, b)):
                if v is None:
                    continue
                if isinstance(v, tuple):
                    n.inputs[j].default_value = v
                else:
                    g.links.new(v, n.inputs[j])
            if scale is not None:
                g.links.new(scale, n.inputs["Scale"])
            return n.outputs[0]
        noise = N("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 9.0, 2.0
        g.links.new(pos.outputs[0], noise.inputs["Vector"])
        g.links.new(clock.outputs[0], noise.inputs["W"])
        away = v_("SUBTRACT", pos.outputs[0], (0.0, -0.060, 1.500))                # ra xa tâm đầu
        away = v_("NORMALIZE", v_("MULTIPLY", away, (1.0, 1.0, 0.25)))
        dirn = v_("ADD", v_("MULTIPLY", away, (0.62, 0.62, 0.62)), tuple(up))
        dirn = v_("ADD", dirn, v_("MULTIPLY", v_("SUBTRACT", noise.outputs["Color"], (0.5, 0.5, 0.5)), (1.5, 1.5, 1.1)))
        w = m_("MULTIPLY", m_("POWER", par.outputs["Factor"], 1.35), m_("MULTIPLY", ln.outputs[0], par.outputs["Length"]))
        w = m_("MULTIPLY", w, reach)
        w = m_("MINIMUM", w, 0.34)
        g.links.new(v_("SCALE", dirn, None, w), put.inputs["Offset"])
        g.links.new(i.outputs[0], put.inputs["Geometry"])
        g.links.new(put.outputs[0], o.inputs[0])
        ob.modifiers.new("float", "NODES").node_group = g


# ================================================================ đồ bay: dép, bánh mì
def _flop_mesh(n):
    """Dép xỏ ngón: đế hai lớp, quai chữ Y. Gốc = giữa đế, mũi về −y."""
    top, sole, strap = Q.grain("flop_foot", (0.03, 0.30, 0.34), (0.06, 0.44, 0.47), scale=90, bump=0.35, dist=0.0006, rough=0.75), col("flop_sole", (0.78, 0.74, 0.62), rough=0.7), col("flop_strap", (0.62, 0.16, 0.05), rough=0.4)
    k = Kit()
    u = np.linspace(0, math.tau, 49)[:-1]
    ed = np.stack([(0.043 + 0.0065 * np.sin(u + 0.2) * -1) * np.cos(u) * (1 + 0.10 * np.maximum(0, -np.sin(u))), 0.130 * np.sin(u)], 1)
    for z0, z1, m in ((-0.011, -0.002, sole), (-0.002, 0.007, top)):
        k.grid([[(0, 0, z0)] * 48, [(x * 0.96, y * 0.985, z0) for x, y in ed], [(x, y, z0 + 0.0015) for x, y in ed], [(x, y, z1 - 0.0015) for x, y in ed], [(x * 0.97, y * 0.988, z1) for x, y in ed], [(0, 0, z1)] * 48], m, wrap=True)
    for q in (-1, 1):
        k.tube([(q * 0.038, 0.030, 0.006), (q * 0.034, 0.000, 0.030), (q * 0.018, -0.050, 0.036), (0.0, -0.078, 0.020)], 0.0052, strap, n=10, res=7)
    k.tube([(0, -0.078, 0.022), (0, -0.080, 0.006)], 0.0040, strap, n=8)
    return right(k.mesh(n))


def flop(name="flop"):
    return Q.put(name, Q.shared("flipflop", _flop_mesh))


def _flop_right(n):
    """Chiếc phải: lưới soi gương rồi lật lại mặt. Soi bằng ma trận thì mặt lưới lộn vào trong, máy đo chỗ lún hiểu nhầm."""
    me = _flop_mesh(n)
    me.transform(Matrix.Diagonal((-1, 1, 1, 1)))
    me.flip_normals()
    return me


def wear(S, who="nina", sides="LR"):
    """Dép xỏ ngón đi ở hai chân. Người phải để "shoes": "bare"."""
    for q in sides:
        x = 1 if q == "L" else -1
        fit = Matrix.Translation((x * 0.100, -0.112, -0.006)) @ Matrix.Rotation(x * 0.10, 4, "Z")
        ob = flop("flop_L") if x > 0 else Q.put("flop_R", Q.shared("flipflop_r", _flop_right))
        S.move(ob, lambda g, q=q, fit=fit: S.bone(who, f"foot{q}", g) @ fit, scale=True)


def _sandwich_mesh(n):
    """Bánh mì kẹp cắt chéo: hai lát bánh mì vỏ nâu, xà lách, cà chua, phô mai, thịt nguội."""
    crumb = Q.grain("crumb", (0.46, 0.25, 0.10), (0.78, 0.56, 0.31), scale=55, bump=0.9, dist=0.0030, rough=0.85)
    crust, leaf, tom = Q.grain("crust", (0.22, 0.085, 0.025), (0.44, 0.20, 0.07), scale=22, bump=0.5, dist=0.002, rough=0.65), Q.grain("lettuce", (0.07, 0.20, 0.02), (0.26, 0.44, 0.07), scale=30, bump=0.6, dist=0.002, rough=0.4), col("tomato", (0.52, 0.035, 0.018), rough=0.2, coat=0.6)
    cheese, ham = col("cheese", (0.80, 0.46, 0.06), rough=0.38), Q.grain("ham", (0.52, 0.20, 0.17), (0.70, 0.36, 0.31), scale=18, bump=0.2, rough=0.35, coat=0.3)
    k = Kit()
    tri = lambda e: [(-0.070 - e, 0.040 + e), (0.070 + e, 0.040 + e), (0.0, -0.055 - 1.5 * e)]  # noqa: E731

    def slab(e, z0, z1, m, edge, wave=0.0, seed=1):
        p, out = tri(e), []
        for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1], strict=True):
            for t in np.linspace(0, 1, 15)[:-1]:
                x, y = ax + (bx - ax) * t, ay + (by - ay) * t
                r = 0.10 * (1 - min(1, 7 * min(t, 1 - t))) ** 2
                out.append((x * (1 - r), y * (1 - r)))
        w = [wave * math.sin(i * 1.9 + seed) + wave * 0.6 * math.sin(i * 0.83 + 2 * seed) for i in range(len(out))]
        zm = (z0 + z1) / 2
        k.grid([[(0, 0.008, zm + (z1 - z0) / 2)] * len(out), [(x * 0.93, y * 0.93 + 0.0005, z1) for x, y in out]], m, wrap=True)
        k.grid([[(x * 0.93, y * 0.93 + 0.0005, z1 + q * 0.3) for (x, y), q in zip(out, w, strict=True)], [(x, y, z1 - 0.003 + q) for (x, y), q in zip(out, w, strict=True)], [(x, y, z0 + 0.003 + q) for (x, y), q in zip(out, w, strict=True)], [(x * 0.93, y * 0.93, z0 + q * 0.3) for (x, y), q in zip(out, w, strict=True)]], edge, wrap=True)
        k.grid([[(x * 0.93, y * 0.93, z0) for x, y in out], [(0, 0.008, zm - (z1 - z0) / 2)] * len(out)], m, wrap=True)
    slab(0.0, 0.000, 0.017, crumb, crust)
    slab(0.004, 0.018, 0.021, ham, ham, 0.0012, 2)
    slab(0.002, 0.021, 0.024, cheese, cheese, 0.0008, 4)
    for x, y in ((-0.030, 0.018), (0.028, 0.020), (0.0, -0.014)):
        k.lathe([(0, 0), (0.020, 0), (0.0215, 0.002), (0.020, 0.005), (0, 0.005)], tom, (x, y, 0.0245), n=22)
    slab(0.007, 0.030, 0.0325, leaf, leaf, 0.0032, 7)
    slab(0.0, 0.035, 0.052, crumb, crust)
    return right(k.mesh(n))


def sandwich(name="lunch"):
    return Q.put(name, Q.shared("sandwich", _sandwich_mesh))


# ================================================================ công viên phía dưới
SUN = (-58, 13)


def park(S, *, sun=SUN, near=None, trees=True, crowd=True, haze=True, rides=True, exposure=0.0):
    """Công viên giải trí lúc nắng xiên: cỏ, lối đi, lều sọc, đu quay, hồ, cây, đám đông; ray nằm giữa. near = (x, y) chỗ máy đứng dưới đất: cỏ thật mọc ở đó."""
    P.begin(S, far=1400, exposure=exposure)
    P.dome(S, sun=sun, nishita=0.13, clouds=0.24, lit=(1.0, 0.80, 0.58), shade=(0.62, 0.50, 0.52), sunny=(1.0, 0.62, 0.30), air=(0.90, 0.62, 0.46))
    if haze:
        P.haze(S, 60, 700)
    P.sunlight(sun, 4.6, (1.0, 0.74, 0.48), 0.8)
    pave = Q.grain("park_pave", (0.30, 0.25, 0.20), (0.46, 0.39, 0.32), scale=1.2, bump=0.2, rough=0.85)
    lawn = P.lawn_mat("park_lawn", (0.018, 0.072, 0.012), (0.060, 0.165, 0.030), 0.8)
    xs, ys = np.linspace(-520, 520, 90), np.linspace(-760, 460, 100)
    X, Y = np.meshgrid(xs, ys)
    P.field("park_ground", xs, ys, -0.03 - 0.0 * X + 9.0 * np.clip((np.hypot(X, Y + 150) - 330) / 260, 0, 1) ** 2 * P.fbm(X * 0.012 + 4, Y * 0.012, 5, 3), lawn)
    k = Kit()

    def way(pts, w):
        p = np.array(pts, float)
        x = np.linspace(0, len(p) - 1, 60)
        c = np.stack([np.interp(x, np.arange(len(p)), p[:, j]) for j in (0, 1)], 1)
        for _ in range(12):
            c[1:-1] = (c[:-2] + 2 * c[1:-1] + c[2:]) / 4
        d = np.gradient(c, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        k.grid([[(c[i, 0] - d[i, 1] * w * u, c[i, 1] + d[i, 0] * w * u, 0.0) for u in (-1, 1)] for i in range(60)], pave)
    way([(9, 60), (10, -40), (13, -110), (9, -170), (14, -260), (30, -380)], 3.2)
    way([(9, -170), (40, -160), (80, -130), (120, -150)], 2.6)
    way([(-9, 30), (-12, -60), (-10, -140), (-14, -210), (-30, -330)], 2.8)
    way([(-150, -90), (-60, -100), (-12, -110), (-4, -112), (13, -110)], 2.8)
    way([(-140, -230), (-70, -205), (-14, -210), (12, -205), (60, -180)], 2.8)
    way([(-95, 20), (-80, -100), (-72, -205), (-90, -330)], 2.4)
    way([(-150, -90), (-120, -160), (-140, -230), (-190, -260)], 2.2)
    way([(48, 30), (44, -60), (40, -160)], 2.4)
    for x, y, r in ((-72, -148, 15), (-34, -86, 11), (-118, -160, 11), (44, -60, 11), (13, -110, 8)):
        k.lathe([(0, 0.004), (r, 0.004)], pave, (x, y, 0), n=48)
    k.ob("paths")
    lake = Kit()
    lake.grid([[(62 + r * 30 * math.cos(a) * (1 + 0.16 * math.sin(3 * a)), -215 + r * 20 * math.sin(a) * (1 + 0.2 * math.cos(2 * a)), 0.02) for a in np.linspace(0, math.tau, 60)] for r in (0, 0.5, 1)], col("lake", (0.05, 0.085, 0.095), rough=0.30))
    lake.ob("lake")
    rnd = R.rng(8)
    tents, c = Kit(), [col("tent_red", (0.62, 0.075, 0.05), rough=0.7), col("tent_cream", (0.76, 0.70, 0.58), rough=0.7), col("tent_teal", (0.04, 0.32, 0.34), rough=0.7), col("tent_gold", (0.78, 0.44, 0.06), rough=0.7)]
    for i in range(120):
        q = 1 if i % 3 == 0 else -1
        x, y, r = q * (17 + 135 * rnd.random() ** 1.3), rnd.uniform(-340, 40), rnd.uniform(2.2, 4.6)
        if 28 < x < 98 and -245 < y < -185:
            continue
        n = 12
        for j in range(n):
            a, b, m = math.tau * j / n, math.tau * (j + 1) / n, c[1] if j % 2 else c[(0, 2, 3)[i % 3]]
            p = lambda t, rr, z, x=x, y=y: (x + rr * math.cos(t), y + rr * math.sin(t), z)  # noqa: E731
            tents.add([p(a, r, 2.3), p(b, r, 2.3), p(b, r * 0.4, 3.3), p(a, r * 0.4, 3.3), (x, y, 4.6)], [(0, 1, 2, 3), (3, 2, 4)], m, False).add([p(a, r, 2.3), p(b, r, 2.3), p(b, r, 0), p(a, r, 0)], [(0, 1, 2, 3)], c[1] if j % 2 else m, False)
    tents.ob("tents")
    if rides:
        wheel(S, (74, -120, 0), 21)
        carousel(S, (-34, -86, 0))
        carousel(S, (-118, -160, 0))
        swings(S, (-72, -148, 0))
        wheel(S, (-165, -215, 0), 26)
    if trees:
        spots = []
        while len(spots) < 780:
            x, y = rnd.uniform(-210, 210), rnd.uniform(-460, 150)
            if abs(x) > 18 + 16 * rnd.random() and not (30 < x < 96 and -240 < y < -100) and math.hypot(x + 34, y + 86) > 14 and math.hypot(x + 72, y + 148) > 19 and math.hypot(x + 118, y + 160) > 14:
                spots.append((x, y, 0, rnd.uniform(0.8, 1.35)))
        P.trees(S, "park_oak", spots[::4], "oak", "summer", 2, 0.0, 17000)             # trộn loại: toàn sồi tán dù thì trông như thảo nguyên
        P.trees(S, "park_birch", spots[1::4] + spots[2::4], "birch", "summer", 2, 0.0, 15000)
        P.trees(S, "park_pine", spots[3::4], "pine", "summer", 1, 0.0, 9000)
        P.trees(S, "park_bush", [(x + rnd.uniform(-5, 5), y + rnd.uniform(-5, 5), 0, 1.2 + q) for x, y, _z, q in spots], "bush", "summer", 2, 0.0, 9000)
    if crowd:
        people(S, near=near)


def people(S, *, near=None, n=900, up=None):
    """Đám đông trên lối đi: sáu người thật cử động, rải thành trăm người."""
    acts, kids = ("walk", "stand", "phone", "stand", "stroll", "watch"), []
    looks = FANS
    for i in range(6):
        m = moves.extras_cycle(acts[i], 0.13 + 0.16 * i)
        if up:
            m = m.but("look", base={"look": (0.1 * (i - 2), -4.0, up), **mood(("surprise", "joy")[i % 2], 0.9)})
        S.person(f"fan{i}", look=looks[i], extra=True, size=SIZE.get(looks[i]["build"], 1.0), **m)
        kids.append(next(o for o in bpy.data.objects if o.name.startswith(f"fan{i}:") and o.type == "MESH"))
    rnd, rows = R.rng(31), [[] for _ in kids]
    for i in range(n):
        side = rnd.choice((1, 1, -1))
        y = rnd.uniform(-330, 50)
        x = (10.5 if side > 0 else -11.5) + rnd.uniform(-2.6, 2.6)
        if i % 2:                                                                  # nửa đám đông ở các quảng trường, lối ngang phía xa
            x, y = rnd.choice(((-72, -148), (-34, -86), (-118, -160), (44, -60), (-78, -190), (-66, -104)))
            x, y = x + rnd.gauss(0, 8), y + rnd.gauss(0, 8)
        rows[i % 6].append((x, y, 0.0, rnd.uniform(0, 6.28), rnd.uniform(0.94, 1.05)))
    if near:
        rows = [r + near[j::6] for j, r in enumerate(rows)]
    for j, r in enumerate(rows):
        P.scatter(f"fans{j}", kids[j], r)


FANS = [
    {"build": "man", "skin": "#c89070", "hair": "#2a1c12", "top": "tee:#35608a", "bottom": "jeans:#2a3a52", "shoes": "sneakers"},
    {"build": "woman", "skin": "#e0b090", "hair": "#6b4426", "top": "tee:#d9674a", "bottom": "shorts:#ddd6c4", "shoes": "sneakers"},
    {"build": "man", "skin": "#8a5a3c", "hair": "#120d0a", "top": "polo:#e4ded0", "bottom": "shorts:#3d4a3a", "shoes": "sneakers", "hat": "cap:#b8372a"},
    {"build": "woman", "skin": "#a8714c", "hair": "#1a110c", "top": "shirt_rolled:#3f8f86", "bottom": "jeans:#33435c", "shoes": "sneakers", "hairdo": "ponytail"},
    {"build": "teen", "skin": "#d8a583", "hair": "#4a3020", "top": "hoodie:#7a5a96", "bottom": "jeans:#22304a", "shoes": "sneakers"},
    {"build": "kid", "skin": "#c98f6a", "hair": "#2b1a10", "top": "tee:#e6b730", "bottom": "shorts:#2f5fa0", "shoes": "sneakers"},
]


def wheel(S, at_, r=20):
    """Đu quay đứng: vành kép, nan hoa, cabin."""
    st, cab = col("wheel_white", (0.72, 0.71, 0.68), rough=0.4), [col(f"cabin{i}", c, rough=0.35, coat=0.5) for i, c in enumerate(((0.60, 0.07, 0.05), (0.80, 0.50, 0.06), (0.04, 0.30, 0.36), (0.72, 0.70, 0.64)))]
    k, hub = Kit(), Vector((0, 0, r + 4))
    for x in (-1.1, 1.1):
        for q in (r, r * 0.86):
            k.tube([(x, q * math.cos(a), q * math.sin(a)) for a in np.linspace(0, math.tau, 73)], 0.13, st, n=6)
        for i in range(20):
            a = math.tau * i / 20
            k.tube([(x, 0, 0), (x, r * math.cos(a), r * math.sin(a))], 0.06, st, n=5)
    for i in range(20):
        a = math.tau * i / 20
        k.tube([(-1.1, r * math.cos(a), r * math.sin(a)), (1.1, r * math.cos(a), r * math.sin(a))], 0.08, st, n=5)
        k.ball((0, r * math.cos(a), r * math.sin(a) - 0.9), 1.0, cab[i % 4], 12, (0.9, 0.9, 1.0))
    w = k.ob("wheel")
    S.move(w, lambda g: Matrix.Translation(Vector(at_) + hub) @ Matrix.Rotation(math.radians(25), 4, "Z") @ Matrix.Rotation(g / 30 * 0.05, 4, "X"))
    k = Kit()
    for x in (-2.0, 2.0):
        for y in (-7, 7):
            k.tube([(x * 0.7, 0, r + 4), (x * 1.6, y, 0)], 0.32, st, n=10)
    k.ob("wheel_legs").matrix_world = Matrix.Translation(at_) @ Matrix.Rotation(math.radians(25), 4, "Z")


def swings(S, at_, h=17):
    """Đu quay ghế văng: cột cao, tán nón, ghế bay xoè ra."""
    c = [col("tent_teal", (0.04, 0.32, 0.34)), col("tent_cream", (0.76, 0.70, 0.58)), col("tent_gold", (0.78, 0.44, 0.06)), col("chain", (0.4, 0.4, 0.42), rough=0.4, metal=0.8)]
    Kit().lathe([(1.4, 0), (1.0, 2), (0.8, h - 1), (1.4, h)], c[1], n=24).ob("swing_mast").location = at_
    k = Kit()
    for j in range(24):
        a, b = math.tau * j / 24, math.tau * (j + 1) / 24
        p = lambda t, rr, z: (rr * math.cos(t), rr * math.sin(t), z)  # noqa: E731
        k.add([p(a, 6.5, h), p(b, 6.5, h), p(b, 1.2, h + 3), p(a, 1.2, h + 3)], [(0, 1, 2, 3)], c[j % 2], False).add([p(a, 6.5, h), p(b, 6.5, h), p(b, 6.5, h - 1), p(a, 6.5, h - 1)], [(0, 1, 2, 3)], c[2], False)
        e = p(a, 11.0, h - 7.5)
        k.tube([p(a, 6.2, h - 0.8), e], 0.03, c[3], n=4).ball((e[0], e[1], e[2]), 0.45, c[(j % 3)], 8, (0.7, 0.7, 1.1))
    S.move(k.ob("swing_top"), lambda g: Matrix.Translation(at_) @ Matrix.Rotation(g / 30 * 0.7, 4, "Z"))


def carousel(S, at_):
    c = [col("tent_red", (0.62, 0.075, 0.05)), col("tent_cream", (0.76, 0.70, 0.58)), col("tent_gold", (0.78, 0.44, 0.06))]
    k, n = Kit(), 20
    for j in range(n):
        a, b = math.tau * j / n, math.tau * (j + 1) / n
        p = lambda t, rr, z: (rr * math.cos(t), rr * math.sin(t), z)  # noqa: E731
        k.add([p(a, 6, 4.0), p(b, 6, 4.0), p(b, 1.0, 6.4), p(a, 1.0, 6.4)], [(0, 1, 2, 3)], c[j % 2], False).add([p(a, 6, 4.0), p(b, 6, 4.0), p(b, 6, 3.3), p(a, 6, 3.3)], [(0, 1, 2, 3)], c[2 - 2 * (j % 2)], False)
        if j % 2:
            k.tube([p(a, 4.8, 0.4), p(a, 4.8, 4.2)], 0.05, c[2], n=6).ball(p(a, 4.8, 1.5 + 0.3 * math.sin(j)), 0.5, c[1], 10, (0.6, 1.2, 0.8))
    k.lathe([(0, 0), (6, 0), (6, 0.4), (0, 0.4)], c[1], n=40).lathe([(1.2, 0.4), (1.2, 4.2)], c[2], n=20)
    S.move(k.ob("carousel"), lambda g: Matrix.Translation(at_) @ Matrix.Rotation(g / 30 * 0.4, 4, "Z"))


_ = (W, BK)
