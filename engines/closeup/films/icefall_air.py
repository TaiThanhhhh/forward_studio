"""Nước bắn, hơi thở, rừng thông và các tấm nối cảnh của phim `icefall`."""
import math

import belly_water as W
import bpy
import events
import joins
import numpy as np
import places_kit as P
import props as Q
import rig as R
import tongue_kit as T
from icefall_kit import WATER, beyond
from mathutils import Matrix, Vector

# loại tấm nối: (tối, sáng, trắng, cỡ vân, độ trắng, kéo dọc)
VEILS = {
    "water": ((0.010, 0.050, 0.062), (0.070, 0.210, 0.225), (0.62, 0.80, 0.84), 34, 0.30, 1.0),
    "snow": ((0.46, 0.53, 0.64), (0.78, 0.83, 0.90), (0.95, 0.97, 1.0), 60, 0.35, 1.0),
    "dusk": ((0.15, 0.17, 0.30), (0.34, 0.36, 0.54), (0.55, 0.56, 0.74), 60, 0.30, 1.0),
    "frost": ((0.10, 0.15, 0.24), (0.34, 0.44, 0.58), (0.72, 0.82, 0.94), 42, 0.55, 0.35),
    "ember": ((0.24, 0.085, 0.020), (0.62, 0.27, 0.075), (0.98, 0.62, 0.26), 9, 0.20, 1.0),
    "mist": ((0.50, 0.40, 0.38), (0.72, 0.60, 0.56), (0.88, 0.78, 0.72), 7, 0.15, 1.0),
    "breath": ((0.34, 0.40, 0.46), (0.58, 0.65, 0.71), (0.82, 0.87, 0.91), 6, 0.10, 1.0),
    "ice": ((0.035, 0.115, 0.130), (0.120, 0.270, 0.290), (0.74, 0.86, 0.90), 20, 0.40, 1.0),
}


def veil(S, shot, edge, kind, way=(0, 1)):
    """Nửa chỗ nối: mảng nước, băng, tuyết… trườn qua ống kính, kín khung đúng khung cắt. Hai cảnh gọi cùng `kind`, cùng `way`."""
    if S.ghost:
        return None
    dark, light, white, scale, k, stretch = VEILS[kind]
    m, nt, out = W._new(f"join_{kind}")
    v = R._coords(nt, (1, stretch, 1))
    e = nt.nodes.new("ShaderNodeEmission")
    lay = nt.nodes.new("ShaderNodeLayerWeight")
    a, b = R._noise(nt, v, scale, 6, 0.62), R._noise(nt, v, scale * 3.1, 6, 0.68)
    ridge = P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", P._m(nt, "ABSOLUTE", P._m(nt, "SUBTRACT", b, 0.5)), 9.0), clamp=True)
    c = P._mix(nt, P._m(nt, "MULTIPLY_ADD", a, 2.4, -0.7, clamp=True), dark, light)
    c = P._mix(nt, P._m(nt, "MULTIPLY", ridge, P._m(nt, "MULTIPLY", a, 1.5 * k, clamp=True)), c, white)
    nt.links.new(c, e.inputs[0])
    nt.links.new(P._m(nt, "MULTIPLY_ADD", lay.outputs["Facing"], -0.35, 1.05), e.inputs[1])
    nt.links.new(e.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    ob = joins.sheet(f"join_water_{kind}_{shot}{edge}", m, wide=0.085, high=0.085, rough=0.010, seed=len(kind))
    return joins.sweep(S, ob, shot, edge, path=(0.135, 0.0), spin=0.0, way=way)


def splash(S, ev, r=(0.24, 0.20), *, speed=2.6, n=900, tag="", rise=0.9, rate=1 / 30):
    """Vành nước và giọt bắn lên quanh chỗ thân người đập xuống nước. Trả về hàm gợn để đưa vào `lake(waves=…)`."""
    c = ev.point()
    rim, out = W.oval(c.x, c.y, r[0], r[1], WATER, 140)
    t = lambda g: (g - ev.f) * rate  # noqa: E731
    _o, at, _f = W.crown(S, f"spray_sheet{tag}", rim, out, t, W.spray_mat(f"spray{tag}"), speed=speed, rise=rise, life=0.10, ages=22, ragged=0.55, z0=WATER - 0.02)
    W.shower(S, f"spray_drops{tag}", at, rim, out, t, W.drop_mat(f"drops{tag}"), n, life=0.10, r=(0.0016, 0.0085), spread=0.34, z0=lambda x, y: np.where(beyond(x, y) > 0, 0.003, WATER))
    ev.done.add("matter")
    return events.ripples(ev, speed=0.75, size=0.026, wave=0.16)


def mouth(S, who="man"):
    return lambda g: S.bone(who, "head", g) @ Vector((0, -0.135, 1.420))


def breath(S, starts, *, who="man", to=(0.04, -0.42, 0.10), dur=34, strength=0.5, size=(0.022, 0.13), n=4):
    """Hơi thở khói: thở ra ở các khung `starts`."""
    f = mouth(S, who)
    for i, g in enumerate(starts):                                                 # người có thể đang xoay: mỗi hơi bay theo hướng mặt lúc đó
        T.breath(S, f, S.bone(who, "head", min(max(g, S.film[0]), S.film[-1])).to_3x3() @ Vector(to), [g], dur=dur, strength=strength, size=size, n=n, name=f"steam_{who}{i}_")


def panting(f0, f1, a, b):
    """Khung bắt đầu các lần thở ra: khoảng cách đi từ a tới b khung (gấp → chậm)."""
    out, g = [], f0
    while g < f1:
        out.append(round(g))
        g += a + (b - a) * (g - f0) / max(1, f1 - f0)
    return out


# ================================================================ thông phủ tuyết
def _fir(seed, tall=7.0):
    """Một cây vân sam: tầng cành rủ xếp nón, lá kim hai bên, tuyết đọng trên lưng cành."""
    rnd = np.random.default_rng(seed)
    co, fc, mi = [], [], []

    def add(p, f, m):
        b = len(co)
        co.extend(p)
        fc.extend([tuple(b + i for i in q) for q in f])
        mi.extend([m] * len(f))
    z, i = 0.55, 0
    while z < tall - 0.12:
        u = (z - 0.55) / (tall - 0.55)
        reach = 1.62 * (1 - u) ** 0.86 * rnd.uniform(0.86, 1.08) + 0.06
        for b in range(max(4, int(11 * (1 - u) ** 0.5))):
            a = b * math.tau / max(4, int(11 * (1 - u) ** 0.5)) + i * 0.9 + rnd.uniform(-0.25, 0.25)
            ln = reach * rnd.uniform(0.72, 1.12)
            d, s = np.array((math.cos(a), math.sin(a), 0)), np.array((-math.sin(a), math.cos(a), 0))
            k = 9
            t = np.linspace(0, 1, k)
            sag = -0.34 * ln * t ** 1.5 + 0.10 * ln * t ** 4 + rnd.uniform(-0.05, 0.05) * t
            spine = np.array([d * ln * q + np.array((0, 0, z + w)) for q, w in zip(t, sag, strict=True)])
            wide = 0.30 * ln * np.sin(np.clip(t * 1.05 + 0.12, 0, 1) * math.pi) ** 0.8 * (1 - 0.35 * t) + 0.01
            for j in range(k - 1):                                                 # lá kim: dải răng cưa rủ hai bên
                for q in (-1, 1):
                    for h in range(3):
                        v = (h + rnd.uniform(0, 0.6)) / 3
                        p0 = spine[j] * (1 - v) + spine[j + 1] * v
                        w = wide[j] * rnd.uniform(0.7, 1.15)
                        tip = p0 + s * q * w + d * w * 0.55 + np.array((0, 0, -w * rnd.uniform(0.25, 0.6)))
                        add([p0 - d * 0.030, p0 + d * 0.045, tip], [(0, 1, 2)], 0)
            load = rnd.uniform(0.35, 0.75)
            rows = []
            for j in range(1, k):
                w = wide[j] * load
                rows += [spine[j] - s * w + np.array((0, 0, -0.10 * w)), spine[j] + np.array((0, 0, 0.022 + 0.06 * w)), spine[j] + s * w + np.array((0, 0, -0.10 * w))]
            add(rows, [(3 * j + c, 3 * j + c + 1, 3 * j + c + 4, 3 * j + c + 3) for j in range(k - 2) for c in (0, 1)], 1)
        z += 0.165 + 0.10 * (1 - u)
        i += 1
    ring = [(0.085 * (1 - 0.95 * h) * math.cos(a), 0.085 * (1 - 0.95 * h) * math.sin(a), h * tall) for h in (0, 0.5, 1) for a in np.linspace(0, math.tau, 8, endpoint=False)]
    add(ring, [(8 * r + c, 8 * r + (c + 1) % 8, 8 * r + 8 + (c + 1) % 8, 8 * r + 8 + c) for r in range(2) for c in range(8)], 2)
    me = bpy.data.meshes.new(Q.tagged(f"fir{seed}"))
    me.from_pydata([tuple(p) for p in co], [], fc)
    me.materials.append(Q.col("fir_needle", (0.016, 0.036, 0.026), rough=0.8))
    me.materials.append(Q.col("fir_snow", (0.80, 0.85, 0.92), rough=0.9))
    me.materials.append(Q.col("fir_bark", (0.045, 0.030, 0.022), rough=0.95))
    me.polygons.foreach_set("material_index", mi)
    return me


def firs(spots):
    """Rừng thông: spots = [(x, y, z, cỡ)]."""
    rnd = np.random.default_rng(5)
    for v in range(3):
        row = [(*q[:3], rnd.uniform(0, 6.28), q[3]) for q in spots[v::3]]
        P.scatter(f"firs{v}", P.put(f"fir{v}", _fir(v + 2, 6.4 + v)), row)


__all__ = ["Matrix", "breath", "firs", "mouth", "panting", "splash", "veil"]
