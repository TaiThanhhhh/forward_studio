"""Đồ dùng chung của phim `quicksand`: bãi triều lúc nắng xiên, mặt cát lỏng rung như thạch quanh người, người mắc kẹt. Đơn vị mét, mặt cát z = 0."""
import math
from types import SimpleNamespace as NS

import belly_water as BW
import bpy
import events
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import real
import rig as R
from mathutils import Matrix, Vector

SUN = (-34, 11)
MAN = {"build": "man", "skin": "#c99470", "hair": "#2a1a10", "hairdo": "short", "beard": "stubble", "top": "jacket:#c4581c", "bottom": "jeans:#3c5f80", "shoes": "boots:#6b4a2c", "backpack": "#24424a"}
ANA = {"build": "woman", "skin": "#8a5a3c", "hair": "#17110d", "hairdo": "ponytail", "top": "halfzip:#2c6a86", "bottom": "leggings:#23262c", "shoes": "boots:#33302c"}
BEN = {"build": "man", "skin": "#d8a583", "hair": "#5a3a1e", "hairdo": "curly", "top": "longsleeve:#5b7a4a", "bottom": "trousers:#4a4234", "shoes": "boots:#2e2620", "hat": "beanie:#8a3b2c"}
LOWER = ("trouser", "jean", "legging", "boot", "shoe", "bottom")
WAIST = 0.97                                                                       # lún tới đây thì nổi (mét từ gót)


def wet_sand(n):
    """Cát triều ướt: đỉnh gợn sáng và ráp, rãnh gợn tối bóng như gương; quanh người (gốc toạ độ) nhão, sẫm và bóng hẳn."""
    m, nt, p = R._nodes(n)
    v = R._coords(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(v, sep.inputs[0])
    k = lambda op, *a, **kw: P._m(nt, op, *a, **kw)  # noqa: E731
    low = k("MULTIPLY_ADD", k("ADD", sep.outputs["Z"], k("MULTIPLY_ADD", R._noise(nt, v, 2.2, 5, 0.6), 0.030, -0.015)), -46.0, 0.50, clamp=True)
    r = k("SQRT", k("ADD", k("MULTIPLY", sep.outputs["X"], sep.outputs["X"]), k("MULTIPLY", sep.outputs["Y"], sep.outputs["Y"])))
    mush = k("MULTIPLY_ADD", k("ADD", r, k("MULTIPLY", R._noise(nt, v, 3.0, 5, 0.65), 0.55)), -2.6, 2.75, clamp=True)
    wet = k("MAXIMUM", low, mush)
    dry = R._ramp(nt, R._noise(nt, v, 7, 8, 0.7), [(0.28, (0.215, 0.160, 0.105)), (0.72, (0.365, 0.285, 0.195))])
    nt.links.new(P._mix(nt, wet, dry, (0.088, 0.066, 0.045)), p.inputs["Base Color"])
    nt.links.new(k("MULTIPLY_ADD", wet, -0.50, 0.66), p.inputs["Roughness"])
    R._bump(nt, p, R._noise(nt, v, 260, 4, 0.7), 0.30, 0.0016)
    return m


def ground(x, y):
    """Mặt bãi triều: gợn cát do sóng để lại, chỗ cao chỗ trũng rất thoải."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    bend = 1.1 * P.fbm(x * 0.35, y * 0.35, 4, 3) + 0.16 * P.fbm(x * 1.5, y * 1.1, 15, 4)
    w = np.sin((y + bend + 0.06 * np.sin(x * 1.7)) * math.tau / 0.118)
    size = 0.0125 * np.clip(2.3 * P.fbm(x * 0.75 + 3, y * 0.9, 8, 4) - 0.62, 0.05, 1)  # có chỗ gợn đứt, có chỗ phẳng lì
    return size * (w + 0.28 * np.sin(2 * w)) + (P.fbm(x * 0.20, y * 0.20, 6, 4) - 0.5) * 0.11 * np.clip((np.hypot(x, y) - 1.0) / 3, 0, 1)


# Trời đổi dần theo phim: vàng lúc đầu, đỏ khi kéo dây, tím khi thoát ra, xanh khi triều về ("don't take all day")
HOURS = {"gold": ((1.0, 0.74, 0.48), 3.6, 0.14, {"air": (0.74, 0.66, 0.60), "sunny": (2.4, 1.45, 0.80), "lit": (1.55, 1.12, 0.86), "shade": (0.46, 0.47, 0.56)}),
         "red": ((1.0, 0.44, 0.20), 3.6, 0.20, {"air": (0.80, 0.50, 0.42), "sunny": (2.8, 1.05, 0.45), "lit": (1.70, 0.76, 0.52), "shade": (0.42, 0.34, 0.50)}),
         "violet": ((1.0, 0.52, 0.50), 2.4, 0.30, {"air": (0.62, 0.49, 0.66), "sunny": (1.9, 0.88, 0.78), "lit": (1.35, 0.72, 0.80), "shade": (0.34, 0.33, 0.56)}),
         "blue": ((0.60, 0.72, 1.0), 1.7, 0.45, {"air": (0.34, 0.46, 0.70), "sunny": (1.0, 0.72, 0.62), "lit": (0.70, 0.66, 0.84), "shade": (0.20, 0.28, 0.48)})}


def side(at, world=0.8):
    """Đèn chính một bên mặt, bên kia tối hơn (D-068). Gọi sau khi đã đặt mọi đèn."""
    real.mood(bpy.context.scene, Vector(at), world=world)


def _join_mat(name, a, b, *, scale=32, glow=0.55, rough=0.80, expo=0.0):
    """Vật liệu cho vật quét sát ống kính: vân rõ (tránh đếm khung trống) và phát sáng đúng màu đã bù phơi sáng để hai cảnh ánh sáng khác nhau nối êm (D-071)."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        ramp = R._ramp(nt, R._noise(nt, v, scale, 5, 0.72), [(0.25, a), (0.75, b)])
        p.inputs["Base Color"].default_value = (0.04, 0.04, 0.04, 1.0)
        p.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in p.inputs:
            p.inputs["Specular IOR Level"].default_value = 0.0
        nt.links.new(ramp, p.inputs["Emission Color"])
        p.inputs["Emission Strength"].default_value = glow * (2.0 ** (-float(expo or 0.0)))
        R._bump(nt, p, R._noise(nt, v, scale * 2.5, 4, 0.75), 0.7, 0.0014)
        return m
    return Q.mat(name, make)


def lens_sand(name, seed=1, wet=True, expo=0.0):
    """Mảng cát ướt sát ống kính, dùng cho chỗ nối máy chui qua mặt cát."""
    a, b = ((0.060, 0.045, 0.030), (0.165, 0.125, 0.082)) if wet else ((0.16, 0.16, 0.16), (0.34, 0.34, 0.34))
    return joins.sheet(name, _join_mat(f"{name}_mat", a, b, scale=36, glow=0.55, expo=expo), rough=0.012, seed=seed)


def dive(S, shot, edge, seed=1, span=4):
    """Máy hạ qua mặt cát: cát dâng từ dưới lên, che kín đúng chỗ cắt."""
    joins.sweep(S, lens_sand(f"join_{shot}{edge}", seed, expo=S.exposure), shot, edge, path=(0.118, 0.0), spin=0.0, way=(0, 1), span=span)


def flats(S, near=1.9, wave=None, hole=True, cut=False, hour="gold"):
    """Bãi triều rộng tới chân trời, biển lùi xa phía +y. wave(X, Y, khung) = cát lỏng quanh gốc (mét), None = cát đứng yên. cut = chỉ giữ nửa bãi phía sau mặt cắt y = 0,03."""
    hole = hole and not cut
    glow, power, expo, air = HOURS[hour]
    P.begin(S, far=3200.0, exposure=expo)
    P.dome(S, sun=SUN, nishita=0.085, clouds=0.50, **air)
    sand = Q.mat("tidal_sand", wet_sand)
    xs, ys = P.spread(near + 1.2, 0.035, 70, 1.09), P.spread(near + 1.2, 0.035, 90, 1.09)
    X, Y = np.meshgrid(xs, ys)
    P.field("tideflat", xs, ys, ground(X, Y) - 0.002, sand, keep=(lambda x, y: (np.abs(x) > near) | (np.abs(y) > near)) if hole else (lambda x, y: (y > 0.03) & ((np.abs(x) > 0.34) | (y > 0.30))) if cut else None)
    if cut:                                                                        # quanh thân là vữa lỏng, người chìm trong đó; cát đặc bên ngoài vẫn được touch.py kiểm
        px, py = np.linspace(-0.40, 0.40, 47), np.linspace(0.03, 0.36, 20)
        P.field("quick_water_sand", px, py, ground(*np.meshgrid(px, py)) - 0.004, sand)
    if hole:
        a = P.spread(0.85, 0.017, near + 0.06, 1.05)
        a = np.clip(a, -near - 0.05, near + 0.05)
        base = None

        def h(X, Y, g):
            nonlocal base
            if base is None:
                rr = np.hypot(X, Y)
                base = ground(X, Y) * np.clip((rr - 0.55) / 0.55, 0.0, 1) ** 1.5
            return base + (wave(X, Y, g) if wave else 0.0)
        BW.pond(S, "quick_water_sand", a, a, h, sand)
    film = Q.col("tide_water_film", (0.060, 0.052, 0.045), rough=0.035, coat=0.6)        # nước còn đọng trong rãnh gợn: soi trời
    fx, fy = P.spread(1.6, 0.05, 70, 1.2), P.spread(1.6, 0.05, 90, 1.2)
    P.field("tide_water_film", fx, fy, np.full((len(fy), len(fx)), -0.0045), film, keep=(lambda x, y: np.hypot(x, y) > 1.12) if hole else (lambda x, y: y > 0.06) if cut else None)
    sea = Q.grain("far_sea", (0.055, 0.085, 0.100), (0.16, 0.18, 0.18), scale=0.6, axis=(0.25, 2.5, 1), bump=0.5, dist=0.08, rough=0.14)
    P.plane("far_sea_water", -1600, 1600, 86, 2400, sea, 0.02)
    P.hills("headland", Q.grain("headland", (0.055, 0.070, 0.060), (0.13, 0.13, 0.095), scale=0.05, bump=0.6, dist=1.0, rough=0.95), y=520, height=34, width=760, seed=12, scale=0.008, depth=160, base=-3, x=-330)
    P.haze(S, 26, 1100)
    P.sunlight(SUN, power, glow, 0.7)


def drops(*rows):
    """Độ lún theo khung: rows = [(khung, mét lún tới, số khung)]; mỗi lần là một cú tụt nhanh rồi hãm lại."""
    def at(g):
        z = rows[0][1]
        for f, d, n in rows[1:]:
            u = min(1.0, max(0.0, (g - f) / n))
            z += (d - z) * (1 - (1 - u) ** 3)                                       # quẫy một cái là tụt nhanh rồi chậm dần, không lún đều
        return z
    return at


def jelly(kicks, body=0.23, bob=None):
    """Mặt cát lỏng: mỗi cú tụt phát một vòng gợn đặc, chậm, tắt nhanh; sát người cát dâng nhẹ rồi trũng. kicks = [(khung, mạnh)]."""
    def w(X, Y, g):
        r = np.hypot(X, Y * 1.08)
        z = 0.016 * np.exp(-((r - body - 0.13) / 0.10) ** 2) - 0.018 * np.exp(-((r - body) / 0.055) ** 2)
        for f, k in kicks:
            z = z + k * BW.ring(np.maximum(r - body, 0), (g - f) / 30, speed=0.62, size=0.030, wave=0.24, front=0.12, fade=0.55)
        if bob:
            z = z + 0.30 * bob(g) * np.exp(-((r - body - 0.05) / 0.16) ** 2)
        return z * np.clip((1.75 - r) / 0.5, 0, 1)
    return w


def stuck(depth, *, at=(0, 0, 0), yaw=0.0, seed=3, look=(0, -4, 1.4), reach=0.60, high=1.16, lively=1.0, tilt=None):
    """Người đứng trong cát, lún `depth(khung)` mét: thân chao, hai tay dang ra giữ thăng bằng, tay này lên thì tay kia xuống."""
    put = moves.place(at, yaw)
    m = moves.stand("relaxed", seed=seed, look=look, arms=False)
    roll = lambda g: lively * (4.2 * math.sin(g * 0.115 + seed) + 2.0 * math.sin(g * 0.23 + 1.7 * seed))  # noqa: E731
    lean = tilt or (lambda g: lively * 3.0 * math.sin(g * 0.083 + 2.0 * seed))
    m = m.plus({"+pelr": lambda g: (1.0, (lean(g), 0, 0.5 * roll(g))), "+ch": lambda g: (1.0, (0.6 * lean(g), 0.8 * roll(g), -0.9 * roll(g)))})
    root = m["root"] = lambda g: put @ Matrix.Translation((0, 0, -depth(g)))
    for k, x in (("R", -1), ("L", 1)):                                            # nhịp tay: dang ra giữ thăng bằng liên tục, hai tay lệch pha, không có cú chạm
        pt = lambda g, x=x: root(g) @ Vector((x * (reach + 0.05 * math.sin(g * 0.17 + x)), -0.20 + 0.07 * math.sin(g * 0.13 + 2 * x), high - x * 0.017 * roll(g) + 0.03 * math.sin(g * 0.29 + x)))  # noqa: E731
        m = m.but(k, **moves.hand_on(pt, k, had=(x * 0.86, -0.36, 0.10), hap=(0, -0.25, -1), root=root, body=m.pose, curl=0.16, hold=False, out=0.5))
    return m


def soaked(S, depth, extra=0.04, who="man"):
    """Ống quần và giày dính bùn: chỗ nào từng chìm thì sẫm và bóng, mép loang. Gọi sau S.person."""
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and f"/{who}:" in o.name and o.data.attributes.get("rest") and any(w in o.name.lower() for w in LOWER)]:
        events.soak(S, ob, NS(done=set()), lambda g: depth(g) + extra, dark=0.42, shine=0.20, edge=0.05)


def face_light(at, power=46, sd=1.0):
    """Nắng hắt từ mặt cát ướt lên mặt: đèn lớn, ấm, lệch một bên."""
    return P.soft((sd * 1.9, -2.3, 1.7), at, power, (1.0, 0.84, 0.66), 1.5)


__all__ = ["ANA", "BEN", "MAN", "SUN", "WAIST", "Vector", "drops", "face_light", "flats", "ground", "jelly", "soaked", "stuck"]


def froth(expo=0.0):
    return _join_mat("join_froth", (0.42, 0.44, 0.44), (0.76, 0.78, 0.78), scale=30, glow=0.70, expo=expo)


def plank(name, expo=0.0):
    return joins.sheet(name, _join_mat(f"{name}_wood", (0.14, 0.082, 0.038), (0.36, 0.23, 0.12), scale=26, glow=0.60, expo=expo), rough=0.010, wide=0.085, seed=9, edge=0.002)


def tongue(name, expo=0.0):
    return joins.sheet(name, _join_mat(f"{name}_water", (0.08, 0.14, 0.20), (0.30, 0.40, 0.48), scale=24, glow=0.65, expo=expo), rough=0.012, seed=11, edge=0.018)


def amber_orange(name, expo=0.0):
    return _join_mat(f"{name}_ao", (0.28, 0.11, 0.018), (0.64, 0.28, 0.048), scale=34, glow=0.58, expo=expo)


def ember(name, expo=0.0):
    return _join_mat(f"{name}_emb", (0.36, 0.045, 0.015), (0.68, 0.16, 0.035), scale=34, glow=0.58, expo=expo)


def salt(name, color):
    return Q.mat(name, lambda n: R.solid(n, color, rough=0.6))
