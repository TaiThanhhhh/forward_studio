"""Người và đồ cầm tay của phim `ears`: cô gái, ông già, mẹ và em bé, khách nền; áp tay lên tai, chai nước, hộp sữa chua, kẹo cao su, bình sữa; bản đồ tai hiện qua da."""
import math

import beats
import bpy
import ears_kit as E
import ears_plane as C
import ears_tube as T
import moves
import numpy as np
import props as Q
import real
import rig as R
from ears_join import HER_SKIN, MAN_SKIN
from mathutils import Matrix, Vector

HER = {"build": "woman", "skin": HER_SKIN, "hair": "#2a1a12", "hairdo": "bun", "top": "sweater:#c8932f", "bottom": "jeans:#34465e", "shoes": "sneakers"}
MAN = {"build": "man", "age": "old", "skin": MAN_SKIN, "hair": "#b9b4ab", "hairdo": "short", "glasses": True, "top": "shirt:#5f7f93", "bottom": "trousers:#4a4238", "shoes": "sneakers"}
MUM = {"build": "woman", "skin": "#9a6443", "hair": "#17100c", "hairdo": "ponytail", "top": "longsleeve:#3f6f62", "bottom": "jeans:#2c3340", "shoes": "sneakers"}
BABY = {"build": "kid", "skin": "#a8714e", "hair": "#1c120d", "hairdo": "buzz", "top": "longsleeve:#e6ddc8", "bottom": "joggers:#e6ddc8", "shoes": "socks", "head": (1.42, 1.34, 1.40)}
NEXT = {"build": "man", "skin": "#7a4c33", "hair": "#120c09", "hairdo": "buzz", "beard": "stubble", "top": "hoodie:#7d3f38", "bottom": "jeans:#2e3a4d", "shoes": "sneakers"}
CROWD = ({"build": "man", "skin": "#c08a66", "hair": "#2b1c13", "hairdo": "short", "top": "sweater:#4b5a46", "bottom": "jeans"}, {"build": "woman", "skin": "#d9ab8c", "hair": "#6a4023", "hairdo": "bob", "top": "jacket:#8a4a3e", "bottom": "jeans"},
         {"build": "man", "skin": "#6b4430", "hair": "#100b08", "hairdo": "buzz", "top": "shirt:#c9c3b4", "bottom": "trousers"}, {"build": "woman", "skin": "#c99673", "hair": "#1b1310", "hairdo": "long", "top": "longsleeve:#51608a", "bottom": "jeans"},
         {"build": "man", "skin": "#d6a383", "hair": "#8c8478", "hairdo": "short", "top": "polo:#2f4b5e", "bottom": "trousers"}, {"build": "woman", "skin": "#8c5b3f", "hair": "#18100c", "hairdo": "curly", "top": "tee:#a8642f", "bottom": "jeans"})


# ================================================================ dáng
def seated(x=0.0, y=0.0, *, seed=1, look=(0, -3, 1.2), lean=-10.0, hands="thighs", **kw):
    """Ngồi tựa lưng ghế máy bay, thở và nhúc nhích nhẹ."""
    m = moves.Move(moves.seat_pose(C.SEAT, lean=lean, look=look, hands=hands), {}, lambda _g: Matrix.Translation((x, y, 0)))
    return m.plus(moves.idle("seated", seed, **kw))


def to_ear(q, _c, d, _u, t):
    """Lòng bàn tay khum úp lên tai, day nhẹ."""
    x, h3 = (-1 if q == "R" else 1), d.to_3x3()
    rub = math.sin(t * 7.5)
    return d @ Vector((x * 0.093, -0.072 + 0.006 * rub, 1.500 + 0.004 * math.cos(t * 7.5))), h3 @ Vector((-x * 0.22, 0.34, 0.91)), h3 @ Vector((-x * 0.97, 0.10, -0.20)), 0.20, 0.55


def cover(m, f0, dur=9000, side="L", up=13):
    """Đưa tay lên bịt tai."""
    return moves.gesture(m, to_ear, f0, dur, side, up=up)


def crowd(S, rows, *, seed=40, act=None):
    """Khách nền ngồi ở rows = [(x, hàng)]. act = {số thứ tự: hàm(move) → move}."""
    for i, (x, r) in enumerate(rows):
        m = seated(x, C.PITCH * r, seed=seed + i, look=(0.3 * math.sin(i * 2.1), -2.5, 1.0 + 0.2 * math.cos(i * 1.7)))
        m = (act or {}).get(i, lambda q: q)(m)
        S.person(f"guest{i}", look=CROWD[i % len(CROWD)], seed=seed + i, extra=True, **m)


# ================================================================ bản đồ tai hiện qua da
def ear_map(S, who, keys):
    """Ống tai, màng nhĩ, khoang nhỏ và ống xuống họng, cỡ và chỗ thật, nhìn qua da đã trong. keys = [(khung phim, 0..1)] như xray."""
    fl = lambda n, c, g: R.solid(Q.tagged(n), c, rough=0.35, coat=0.6, glow=g)  # noqa: E731
    k, skin, pearl, room, duct = Q.Kit(), fl("map_canal", (0.80, 0.44, 0.33), 0.22), fl("map_drum", (0.95, 0.90, 0.80), 0.75), fl("map_room", (0.84, 0.32, 0.26), 0.25), fl("map_tube", (0.72, 0.17, 0.15), 0.35)
    k.tube([tuple(E.line(y)) for y in np.linspace(E.MOUTH, -0.08, 24)], 0.36, skin, n=28)
    k.lathe([(0, 0.06), (E.RIM * 0.6, 0.02), (E.RIM * 1.12, -0.03), (E.RIM * 1.12, 0.05), (0, 0.10)], pearl, axis="Y", n=40)
    k.ball((0.0, 0.50, 0.14), 0.44, room, 30, (1.45, 0.80, 1.60))
    k.tube([(0.45, 0.60, 0.0), *[tuple(T.centre(s)) for s in np.linspace(0, 1, 22)]], 0.15, duct, n=22, res=2, radii=[2.0, *np.interp(np.linspace(0, 1, 22), (0, 0.25, 1), (1.3, 0.85, 1.9))])
    ob = k.ob("ear_map")
    S.move(ob, lambda g: S.bone(who, "head", g) @ E.frame(), scale=True)
    fs, vs = zip(*keys, strict=True)
    was = None
    for g, f in zip(S.film, S.frames, strict=True):
        off = bool(np.interp(g, fs, vs) < 0.02)
        if off != was:
            ob.hide_render = off
            ob.keyframe_insert("hide_render", frame=f)
            was = off
    return ob


# ================================================================ đồ cầm tay
def bottle(S, squeeze, *, name="bottle", r=0.031, h=0.205):
    """Chai nước nhựa mỏng nửa đầy. squeeze(khung): −1 = phồng căng, 0 = bình thường, 1 = móp nhăn. Gốc ở đáy chai."""
    import belly_water as W  # noqa: PLC0415
    na, zs = 96, np.concatenate([np.linspace(0, h * 0.70, 70), np.linspace(h * 0.71, h, 26)])
    a = np.linspace(0, math.tau, na, endpoint=False)
    prof = np.interp(zs, (0, 0.006, h * 0.66, h * 0.72, h * 0.86, h * 0.90, h), (r * 0.80, r, r, r * 0.99, r * 0.50, r * 0.36, r * 0.36))
    rib = 0.0011 * np.sin(zs * math.tau / 0.0155) * (zs > 0.014) * (zs < h * 0.64)
    body = np.clip(np.minimum(zs / 0.02, (h * 0.80 - zs) / 0.03), 0, 1)
    A, Z = np.meshgrid(a, zs)
    dents = np.zeros_like(A)
    for i, (ac, zc, wa, wz, d) in enumerate(((0.3, 0.45, 0.62, 0.20, 1.0), (2.3, 0.35, 0.70, 0.17, 0.95), (4.35, 0.50, 0.62, 0.22, 1.0), (3.3, 0.16, 0.5, 0.10, 0.5), (5.4, 0.22, 0.5, 0.10, 0.6))):
        da = (A - ac - 0.25 * np.sin(Z * 60 + i) + math.pi) % math.tau - math.pi
        q = np.sqrt((da / wa) ** 2 + ((Z / h - zc) / wz) ** 2)
        dents += d * np.clip(1 - q, 0, 1) ** 0.8 + 0.10 * d * np.exp(-((q - 1.05) / 0.16) ** 2) * -1      # đáy móp sắc nét, mép móp gờ lên

    def fn(g):
        q = squeeze(g)
        rr = prof[:, None] + rib[:, None] * (1 - 0.6 * max(0, -q)) + body[:, None] * (0.0038 * max(0, -q) - 0.0155 * max(0, q) * dents - 0.0012 * max(0, q))
        sway = 0.006 * max(0, q) * (Z / h) ** 2
        return np.stack([rr * np.cos(A) + sway, rr * np.sin(A), Z * (1 - 0.035 * max(0, q))], -1).reshape(-1, 3)
    skin = W.morph(S, Q.tagged(f"{name}_glass"), fn, np.array([tuple(reversed(f)) for f in _tube_faces(len(zs), na)]), Q.clear_glass("pet_glass", (0.90, 0.95, 0.97)), shadow=False)
    k = Q.Kit()
    blue = Q.col("bottle_cap", (0.05, 0.22, 0.48), rough=0.35, coat=0.3)
    k.lathe([(0, h - 0.004), (r * 0.44, h - 0.004), (r * 0.44, h + 0.013), (r * 0.40, h + 0.016), (0, h + 0.016)], blue, n=40)
    for i in range(40):
        q = i * math.tau / 40
        k.box((0.0012, 0.0012, 0.014), (r * 0.445 * math.cos(q), r * 0.445 * math.sin(q), h + 0.004), blue, 0.0004, (0, 0, q))
    cap = k.ob(f"{name}_cap")
    return skin, cap


def _tube_faces(n, m):
    return [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]


def yogurt(S, dome, *, name="yogurt", r=0.042):
    """Hộp sữa chua nắp giấy bạc: dome 1 = nắp phồng như vòm, −1 = nắp lõm. Gốc ở đáy hộp; nắp là mặt tròn cùng cỡ khung với màng nhĩ."""
    import belly_water as W  # noqa: PLC0415
    k, white = Q.Kit(), Q.col("yogurt_cup", (0.82, 0.80, 0.75), rough=0.35, coat=0.3)
    k.lathe([(0, 0), (r * 0.74, 0), (r * 0.76, 0.003), (r * 0.95, 0.058), (r * 1.10, 0.0595), (r * 1.10, 0.0615), (r * 0.94, 0.0615)], white, n=64)
    k.lathe([(r * 0.785, 0.010), (r * 0.935, 0.050)], Q.col("yogurt_band", (0.62, 0.16, 0.20), rough=0.4), n=64)
    cup = k.ob(name)
    nr, na = 34, 110
    q, a = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, math.tau, na, endpoint=False), indexing="ij")
    crease = 0.0005 * np.sin(23 * a + 3 * np.sin(4 * a)) * q ** 2

    def fn(g):
        d = dome(g)
        z = 0.0622 + 0.0135 * d * (1 - q ** 2) ** 0.85 + crease * (1.4 - abs(d)) + 0.0009 * (1 - abs(d)) * np.sin(5 * a) * q * (1 - q) * 4
        return np.stack([1.10 * r * q * np.cos(a), 1.10 * r * q * np.sin(a), z], -1).reshape(-1, 3)
    foil = Q.grain("foil_lid", (0.66, 0.60, 0.58), (0.84, 0.79, 0.76), scale=60, bump=0.25, dist=0.0002, rough=0.24, metal=0.85)
    lid = W.morph(S, Q.tagged(f"{name}_foil"), fn, np.array([tuple(f) for f in _tube_faces(nr, na)]), foil, shadow=True)
    return cup, lid


def gum(name="gum"):
    """Thanh kẹo cao su bọc giấy bạc, vỏ xanh bạc hà. Gốc ở giữa."""
    k = Q.Kit()
    k.box((0.019, 0.0022, 0.050), (0, 0, 0), Q.col("gum_wrap", (0.12, 0.50, 0.38), rough=0.35, coat=0.4), 0.0009)
    k.box((0.0185, 0.0026, 0.026), (0, 0, 0.033), Q.grain("gum_foil", (0.70, 0.71, 0.72), (0.88, 0.88, 0.88), scale=300, bump=0.5, dist=0.0003, rough=0.25, metal=0.9), 0.0008)
    return k.ob(name)


def feeder(level, name="feeder"):
    """Bình sữa em bé: bình trong, sữa trắng, vòng vặn, núm vú mềm. Gốc ở đầu núm, thân nằm dọc theo −z."""
    k = Q.Kit()
    soft = R.solid(Q.tagged("teat"), (0.82, 0.62, 0.42), rough=0.35, trans=0.25, coat=0.3)
    k.lathe([(0, 0.0), (0.0035, -0.001), (0.0048, -0.006), (0.0050, -0.016), (0.0085, -0.024), (0.017, -0.034), (0.019, -0.038)], soft, n=32)
    k.lathe([(0.015, -0.036), (0.0225, -0.037), (0.0235, -0.041), (0.0235, -0.056), (0.021, -0.058)], Q.col("feeder_ring", (0.16, 0.42, 0.46), rough=0.35), n=48)
    ob = k.ob(name)
    Q.Kit().lathe([(0.0195, -0.057), (0.0265, -0.066), (0.0265, -0.168), (0.024, -0.172), (0, -0.172)], Q.clear_glass("feeder_glass", (0.94, 0.95, 0.94)), n=56).ob(f"{name}_glass", ob)
    m = R.solid(Q.tagged("milk"), (0.90, 0.87, 0.80), rough=0.18, coat=0.9, noise=0.05, scale=20)
    top = -0.168 + 0.100 * level
    Q.Kit().lathe([(0, top), (0.0245, top + 0.001), (0.0252, top - 0.002), (0.0252, -0.166), (0.022, -0.1695), (0, -0.1695)] if level < 1 else [(0, -0.040), (0.014, -0.045), (0.0185, -0.058), (0.0252, -0.068), (0.0252, -0.166), (0.022, -0.1695), (0, -0.1695)], m, n=48).ob(f"{name}_milk", ob)
    return ob


def blanket(name="blanket", size=0.40):
    """Chăn quấn quanh em bé (dáng đứng gốc × cỡ): từ nách tới chân, mép gấp chéo trước ngực."""
    rows, m = [], Q.fabric("baby_wrap", (0.70, 0.76, 0.74), 520)
    for z in np.linspace(-0.10, 1.30, 46):
        w, d = np.interp(z, (-0.10, 0.0, 0.4, 0.8, 1.1, 1.30), (0.10, 0.17, 0.225, 0.265, 0.27, 0.235)), np.interp(z, (-0.10, 0.0, 0.4, 0.8, 1.1, 1.30), (0.10, 0.16, 0.17, 0.185, 0.19, 0.155))
        row = []
        for a in np.linspace(0, math.tau, 72, endpoint=False):
            f = 1 + 0.018 * math.sin(9 * a + 5 * z) + 0.022 * math.sin(4 * a - 7 * z) + 0.05 * math.exp(-((a - 4.4 - 0.9 * (z - 0.6)) / 0.07) ** 2)
            row.append(tuple(size * q for q in (w * f * math.cos(a), -0.055 + d * f * math.sin(a), z)))
        rows.append(row)
    k = Q.Kit().grid(rows, m, wrap=True)
    k.grid([rows[0], [tuple(size * q for q in (0.01 * math.cos(a), -0.055 + 0.01 * math.sin(a), -0.13)) for a in np.linspace(0, math.tau, 72, endpoint=False)]], m, wrap=True)
    return k.ob(name)


def takes(g, hit, up=12):
    """0 → 1 khi bàn tay vươn tới đúng khung `hit`."""
    return beats.ease((g - hit + up) / up)


def mood(at, **kw):
    """Đèn mặt một bên theo D-068."""
    return real.mood(bpy.context.scene, Vector(at), **kw)
