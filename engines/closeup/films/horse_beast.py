"""Hình con ngựa của phim `horse`: thân đan từ các tiết diện đo theo giải phẫu (sống lưng, bụng, cổ, đầu, chân có gối, cổ chân, móng), cơ khắc lên mặt, lông ngắn, bờm, đuôi.

Mét, mặt hướng −y, móng ở z = 0, vai cao 1,60 m. Xương, bước chạy ở horse_gait.py; yên cương ở horse_tack.py."""
import math

import body_kit as BK
import bpy
import clips_pov as V
import hair_shoes as H
import inner
import mouse_kit as M
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Vector
from props import Kit

sm = BK.sm
POLL, NOD = (-1.08, 2.02), 0.93                                                    # gáy (y, z); đầu thu nhỏ quanh gáy cho đúng tỉ lệ 1 : 2,5 với vai
# y, lưng, bụng, nửa bề ngang, phần thu lại ở trên
TORSO = [(0.815, 1.30, 1.14, 0.05, 0), (0.785, 1.39, 1.03, 0.13, 0), (0.70, 1.475, 0.95, 0.215, 0.1), (0.56, 1.54, 0.915, 0.268, 0.15), (0.38, 1.565, 0.935, 0.283, 0.22), (0.20, 1.535, 0.930, 0.272, 0.18), (0.03, 1.500, 0.885, 0.285, 0.12),
         (-0.13, 1.492, 0.850, 0.284, 0.15), (-0.27, 1.53, 0.832, 0.262, 0.30), (-0.39, 1.583, 0.835, 0.236, 0.50), (-0.50, 1.600, 0.865, 0.222, 0.55), (-0.60, 1.58, 0.925, 0.214, 0.50), (-0.70, 1.50, 1.01, 0.185, 0.35), (-0.775, 1.39, 1.11, 0.125, 0.2), (-0.805, 1.30, 1.19, 0.05, 0)]
# bờm (y, z), họng (y, z), nửa bề ngang
NECK = [((-0.34, 1.52), (-0.56, 1.02), 0.185), ((-0.47, 1.615), (-0.70, 1.14), 0.165), ((-0.61, 1.72), (-0.79, 1.31), 0.130), ((-0.755, 1.845), (-0.868, 1.475), 0.102), ((-0.89, 1.955), (-0.940, 1.615), 0.084), ((-1.00, 2.015), (-1.005, 1.720), 0.074), ((-1.085, 2.02), (-1.065, 1.775), 0.070)]
# sống mũi (y, z), hàm (y, z), nửa bề ngang, độ vuông, độ xoè phía trên
HEAD = [((-1.050, 2.015), (-1.040, 1.790), 0.060, 2.0, 0.0), ((-1.115, 2.030), (-1.070, 1.740), 0.082, 2.3, 0.05), ((-1.195, 1.985), (-1.120, 1.690), 0.099, 2.6, 0.14), ((-1.262, 1.895), (-1.185, 1.650), 0.090, 2.7, 0.12), ((-1.318, 1.805), (-1.258, 1.638), 0.066, 2.6, 0.05),
        ((-1.372, 1.715), (-1.312, 1.580), 0.052, 2.5, 0.0), ((-1.425, 1.625), (-1.366, 1.512), 0.049, 2.4, 0.0), ((-1.470, 1.550), (-1.410, 1.455), 0.054, 2.3, 0.0), ((-1.493, 1.495), (-1.445, 1.428), 0.050, 2.2, 0.0), ((-1.492, 1.462), (-1.466, 1.430), 0.030, 2.0, 0.0)]
# y, z, nửa trước–sau, nửa ngang, x
FORE = [(-0.50, 1.28, 0.170, 0.085, 0.150), (-0.455, 1.06, 0.150, 0.088, 0.160), (-0.438, 0.92, 0.112, 0.078, 0.160), (-0.442, 0.79, 0.080, 0.060, 0.153), (-0.450, 0.66, 0.056, 0.048, 0.147), (-0.456, 0.565, 0.047, 0.045, 0.144), (-0.460, 0.505, 0.050, 0.049, 0.143), (-0.452, 0.450, 0.043, 0.040, 0.142),
        (-0.444, 0.385, 0.036, 0.029, 0.141), (-0.441, 0.300, 0.036, 0.029, 0.140), (-0.437, 0.238, 0.044, 0.039, 0.140), (-0.462, 0.165, 0.033, 0.033, 0.140), (-0.486, 0.100, 0.045, 0.046, 0.140), (-0.492, 0.078, 0.046, 0.047, 0.140)]
HIND = [(0.45, 1.30, 0.240, 0.110, 0.135), (0.47, 1.10, 0.232, 0.118, 0.148), (0.46, 0.97, 0.180, 0.100, 0.160), (0.525, 0.85, 0.122, 0.074, 0.157), (0.610, 0.745, 0.083, 0.056, 0.150), (0.684, 0.655, 0.058, 0.045, 0.146), (0.722, 0.580, 0.064, 0.047, 0.144), (0.722, 0.505, 0.050, 0.038, 0.143),
        (0.717, 0.400, 0.038, 0.031, 0.142), (0.712, 0.305, 0.038, 0.031, 0.141), (0.705, 0.240, 0.045, 0.039, 0.141), (0.676, 0.165, 0.034, 0.034, 0.141), (0.652, 0.100, 0.046, 0.046, 0.141), (0.646, 0.078, 0.047, 0.047, 0.141)]


def _h(y, z):
    """Điểm của đầu sau khi thu nhỏ quanh gáy."""
    return POLL[0] + (y - POLL[0]) * NOD, POLL[1] + (z - POLL[1]) * NOD


def _ring(top, bot, hw, n=2.0, up=0.0, k=36, pinch=0.0):
    """Vòng tiết diện đứng trong mặt phẳng đi qua top, bot (y, z): siêu elip, có thể xoè hoặc nhọn ở trên."""
    a = np.linspace(0, math.tau, k, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    x, v = np.sign(c) * np.abs(c) ** (2 / n), np.sign(s) * np.abs(s) ** (2 / n)
    x = x * (1 + up * v) * (1 - pinch * np.clip(v, 0, 1) ** 2)
    t, b = np.array(top), np.array(bot)
    mid, half = (t + b) / 2, (t - b) / 2
    return np.stack([hw * x, mid[0] + half[0] * v, mid[1] + half[1] * v], 1)


def _loft(k, rings):
    """Da bọc các vòng, làm mềm dọc thân, bịt hai đầu."""
    r = np.array(rings)
    t = np.arange(len(r))
    u = np.linspace(0, len(r) - 1, (len(r) - 1) * 6 + 1)
    e = np.concatenate([[2 * r[0] - r[1]], r, [2 * r[-1] - r[-2]]])
    i = np.minimum(u.astype(int), len(r) - 2)
    w = (u - t[i])[:, None, None]
    a, b, c, d = e[i], e[i + 1], e[i + 2], e[i + 3]
    g = 0.5 * (2 * b + (c - a) * w + (2 * a - 5 * b + 4 * c - d) * w ** 2 + (3 * b - a - 3 * c + d) * w ** 3)
    for m, q in ((g[0].mean(0), 0), (g[-1].mean(0), -1)):
        cap = np.repeat(m[None, None], g.shape[1], 1)
        g = np.concatenate([cap, g] if q == 0 else [g, cap])
    a, b = np.roll(g, -1, 1) - g, np.roll(g, -1, 0) - g                            # mặt phải quay ra ngoài, không thì phép hàn khối xoá mất cả khúc
    out = g - g.mean(1, keepdims=True)
    if (np.cross(a, b)[1:-2] * out[1:-2]).sum() < 0:
        g = g[:, ::-1]
    k.grid(g, Q.col("horse_flesh", (0.2, 0.08, 0.03)), wrap=True)                    # Kit.grid bỏ ô không có vật liệu


def _sculpt(co, no):
    """Khắc cơ, gân, xương lên thân: rãnh (số âm) và gờ (số dương) dọc các đường vẽ trên mặt bên (y, z)."""
    yz, side = co[:, 1:], sm(np.abs(no[:, 0]), 0.15, 0.55)
    out = np.zeros(len(co))

    def line(pts, r, d, lo=0.0, hi=9.0, m=None):
        p, best = np.array(pts, float), np.full(len(co), 9.0)
        for a, b in zip(p, p[1:], strict=False):
            u = np.clip(((yz - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            best = np.minimum(best, np.linalg.norm(yz - a - u[:, None] * (b - a), axis=1))
        on = (np.abs(co[:, 0]) >= lo) & (np.abs(co[:, 0]) <= hi)
        out[:] += d * np.exp(-(best / r) ** 2) * on * (side if m is None else m)
    h = lambda *ps: [_h(*p) for p in ps]  # noqa: E731
    line([(-0.585, 1.56), (-0.70, 1.34), (-0.775, 1.19)], 0.030, -0.014)                 # mép trước bả vai
    line([(-0.44, 1.52), (-0.60, 1.30), (-0.70, 1.17)], 0.050, 0.010)                    # gờ bả vai, mỏm vai
    line([(-0.29, 1.47), (-0.255, 1.25), (-0.30, 1.03), (-0.36, 0.93)], 0.032, -0.013)   # rãnh sau bắp tay
    line([(-0.36, 1.20), (-0.40, 1.00)], 0.060, 0.012)                                   # bắp tay sau
    line([(-0.50, 1.10), (-0.49, 0.95)], 0.022, -0.008)
    line([(-0.475, 0.90), (-0.462, 0.66)], 0.018, -0.005)                                # rãnh cơ cẳng chân trước
    line([(-0.66, 1.16), (-0.80, 1.36), (-0.93, 1.60), (-1.00, 1.72)], 0.020, -0.011)    # rãnh tĩnh mạch cổ
    line([(-0.52, 1.48), (-0.74, 1.66), (-0.94, 1.84)], 0.045, 0.006)                    # bắp cổ
    line([(0.28, 1.34), (0.33, 1.20)], 0.055, -0.018)                                    # hõm hông
    line([(0.36, 1.50), (0.34, 1.44)], 0.040, 0.016, 0.15)                               # mỏm hông
    line([(0.66, 1.44), (0.615, 1.20), (0.60, 0.98)], 0.028, -0.011)                     # rãnh giữa hai bắp đùi sau
    line([(0.38, 1.02), (0.36, 0.96)], 0.045, 0.014)                                     # khớp gối sau
    line([(0.50, 0.98), (0.59, 0.80)], 0.022, -0.008)
    line([(0.30, 1.10), (0.22, 0.97)], 0.045, -0.010)                                    # nếp da bụng – đùi
    for i in range(7):                                                                  # xương sườn rất nhẹ
        y = -0.20 + 0.068 * i
        line([(y, 1.36), (y + 0.045, 1.16), (y + 0.02, 1.00)], 0.018, -0.0012)
    for y, z0, z1 in ((-0.428, 0.43, 0.27), (0.730, 0.48, 0.27)):                        # khe giữa xương ống và gân
        line([(y, z0), (y + 0.003, z1)], 0.0085, -0.0075)
    line([(-0.428, 0.255), (-0.422, 0.235)], 0.014, 0.005)
    line([(0.772, 0.640), (0.760, 0.600)], 0.020, 0.012, m=1.0)                          # mỏm cổ chân sau
    line([(-0.507, 0.515), (-0.505, 0.490)], 0.030, 0.006, m=1.0)                        # mặt trước gối
    line(h((-1.245, 1.815), (-1.335, 1.700)), 0.011, 0.0065)                             # gờ xương gò má
    line(h((-1.235, 1.800), (-1.325, 1.690)), 0.013, -0.0035)
    line(h((-1.140, 1.840), (-1.175, 1.720), (-1.150, 1.690)), 0.045, 0.009)             # cơ nhai tròn
    line(h((-1.222, 1.930), (-1.245, 1.893)), 0.019, 0.012)                              # gờ trên mắt
    line(h((-1.175, 1.950), (-1.190, 1.925)), 0.016, -0.011)                             # hõm thái dương
    line(h((-1.222, 1.872), (-1.245, 1.850)), 0.014, -0.006)                             # dưới mắt
    line(h((-1.458, 1.550), (-1.472, 1.512)), 0.0150, -0.030)                            # lỗ mũi
    line(h((-1.440, 1.560), (-1.448, 1.515), (-1.470, 1.498)), 0.010, 0.0080)            # vành mũi
    line(h((-1.492, 1.462), (-1.452, 1.462), (-1.405, 1.490)), 0.0052, -0.0070, m=1.0)   # khe miệng
    line(h((-1.425, 1.440), (-1.440, 1.432)), 0.018, 0.007, m=1.0)                       # cằm
    chest = np.exp(-(co[:, 0] / 0.020) ** 2) * sm(-co[:, 1], 0.66, 0.74) * sm(co[:, 2], 0.95, 1.05) * (1 - sm(co[:, 2], 1.26, 1.38))
    spine = np.exp(-(co[:, 0] / 0.022) ** 2) * sm(co[:, 1], 0.28, 0.42) * sm(no[:, 2], 0.5, 0.8)      # rãnh giữa ức, giữa mông
    return out - 0.018 * chest - 0.010 * spine


def body(name, voxel=0.0068):
    """Lưới thân liền khối đã khắc cơ → (vật, toạ độ, pháp tuyến)."""
    k = Kit()
    _loft(k, [_ring((y, t), (y, b), w, 2.25, 0.0, pinch=p) for y, t, b, w, p in TORSO])
    _loft(k, [_ring(t, b, w, 2.2) for t, b, w in NECK])
    _loft(k, [_ring(_h(*t), _h(*b), w * NOD, n, u) for t, b, w, n, u in HEAD])
    a = np.linspace(0, math.tau, 28, endpoint=False)
    for s in (-1, 1):
        for leg in (FORE, HIND):
            _loft(k, [np.stack([s * x + w * np.cos(a), y + d * np.sin(a), np.full(28, z)], 1) for y, z, d, w, x in leg])
        k.tube([(s * 0.148, 0.625, 0.86), (s * 0.145, 0.712, 0.740), (s * 0.144, 0.765, 0.640), (s * 0.143, 0.752, 0.560)], 0.019, None, n=14, res=5, radii=[1.3, 0.9, 1.15, 0.9])   # gân gót
        k.ball((s * 0.062, -0.665, 1.13), 0.105, None, 24, (0.90, 0.80, 1.25))            # cơ ức
        k.ball((s * 0.140, -0.635, 1.20), 0.085, None, 24, (0.75, 0.95, 1.25))            # mỏm vai
    ob = BK.blend(name, k, None, voxel, 7)
    co = inner.co_of(ob)
    no = np.empty(len(co) * 3)
    for _ in range(2):
        ob.data.vertices.foreach_get("normal", no)
        co = co + no.reshape(-1, 3) * _sculpt(co, no.reshape(-1, 3))[:, None] * 0.55
        ob.data.vertices.foreach_set("co", co.ravel())
        ob.data.update()
    ob.data.vertices.foreach_get("normal", no)
    return ob, co, no.reshape(-1, 3)


COATS = {                                                                           # lông thân, sống lưng, chân và mõm, bờm
    "bay": ((0.150, 0.054, 0.021), (0.070, 0.025, 0.011), (0.012, 0.009, 0.008), (0.014, 0.010, 0.008)),
    "chestnut": ((0.270, 0.088, 0.026), (0.170, 0.050, 0.016), (0.200, 0.064, 0.020), (0.33, 0.135, 0.045)),
    "grey": ((0.46, 0.45, 0.43), (0.30, 0.295, 0.29), (0.085, 0.083, 0.083), (0.40, 0.39, 0.37)),
    "black": ((0.020, 0.016, 0.014), (0.012, 0.010, 0.009), (0.008, 0.007, 0.007), (0.010, 0.008, 0.008)),
    "dun": ((0.40, 0.235, 0.105), (0.20, 0.110, 0.046), (0.030, 0.021, 0.017), (0.040, 0.026, 0.018)),
}


def paint(co, no, kind, blaze=0.018, socks=("HL",)):
    """Màu lông theo chỗ: lưng sẫm, bụng nhạt, chân và mõm đen, vệt trắng dọc mặt, tất trắng."""
    main, top, dark, _hair = (np.array(c) for c in COATS[kind])
    x, y, z = co.T
    n = P.fbm(y * 7 + 3, z * 7 + x * 4, 11, 4) - 0.5
    c = main[None] * (1 + 0.45 * n)[:, None]
    mix = lambda c, to, w: c * (1 - w[:, None]) + to[None] * w[:, None]  # noqa: E731
    c = mix(c, top, np.clip(sm(no[:, 2], 0.25, 0.95) * 0.85 + 0.5 * n, 0, 1) * sm(z, 1.2, 1.4))
    c = mix(c, main * 1.5, sm(-no[:, 2], 0.2, 0.9) * sm(z, 0.75, 0.9) * 0.6)
    low = 1 - sm(z + 0.10 * n + np.where(y > 0, -0.06, 0.0), 0.50, 0.72)
    c = mix(c, dark, low * (1.0 if kind != "chestnut" else 0.3))
    hy, hz = (y - POLL[0]) / NOD + POLL[0], (z - POLL[1]) / NOD + POLL[1]
    down = (-(hy + 1.08) * 0.56 - (hz - 2.02) * 0.83)                                # dọc sống mũi: 0 ở gáy, ~0,68 ở môi
    head = (hy < -1.02) & (hz > 1.38)
    c = mix(c, dark * 1.3 + 0.006, head * sm(down + 0.10 * n, 0.50, 0.66))
    eye = np.hypot(hy + 1.232, hz - 1.897)
    c = mix(c, dark, head * (1 - sm(eye, 0.016, 0.050)) * 0.8)
    hole = np.hypot(hy + 1.466, (hz - 1.531) * 0.75)
    c = mix(c, np.array((0.010, 0.006, 0.005)), head * (1 - sm(hole, 0.011, 0.020)) * (np.abs(x) > 0.012))
    white = np.array((0.60, 0.57, 0.53))
    if blaze:
        wide = blaze * (0.75 + 0.9 * np.exp(-((down - 0.22) / 0.055) ** 2) - 0.35 * sm(down, 0.35, 0.5)) * (1 + 0.5 * n)
        c = mix(c, white, head * (1 - sm(np.abs(x), wide * 0.8, wide * 1.15)) * sm(down, 0.13, 0.16) * (1 - sm(down, 0.50, 0.56)) * sm(-no[:, 1] + no[:, 2], 0.3, 0.7))
    for q in socks:
        on = ((x > 0) == (q[1] == "L")) & ((y > 0) == (q[0] == "H"))
        c = mix(c, white, on * (1 - sm(z + 0.05 * n, 0.25, 0.29)))
    return np.clip(c, 0, 1)


def hide_mat(S, name, wet=None):
    """Lông ngắn bóng nằm xuôi: màu theo thuộc tính `paint`, sợi mịn theo chiều lông. wet(khung) 0..1 nhân với thuộc tính `damp`: lông ướt sẫm và bóng."""
    m, nt, p = R._nodes(Q.tagged(name))
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "paint"
    hair = R._noise(nt, R._coords(nt, (1.0, 0.16, 0.30), "rest"), 420, 3, 0.65)
    lock = R._noise(nt, R._coords(nt, (1.0, 0.35, 0.55), "rest"), 60, 4, 0.6)
    tone = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY_ADD", hair, 0.90, 0.40), BK.math_(nt, "MULTIPLY", lock, 0.30))
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    nt.links.new(at.outputs["Color"], sc.inputs[0])
    rough = 0.58
    if wet is not None:
        w = BK.math_(nt, "MULTIPLY", BK.attr(nt, "damp"), BK.value(S, nt, wet), clamp=True)
        w = BK.math_(nt, "MULTIPLY", w, BK.math_(nt, "MULTIPLY_ADD", lock, 1.6, 0.15, clamp=True), clamp=True)
        tone = BK.math_(nt, "MULTIPLY", tone, BK.math_(nt, "MULTIPLY_ADD", w, -0.55, 1.0))
        nt.links.new(BK.math_(nt, "MULTIPLY_ADD", w, -0.30, rough), p.inputs["Roughness"])
        nt.links.new(BK.math_(nt, "MULTIPLY_ADD", w, 0.55, 0.06), p.inputs["Coat Weight"])
    else:
        p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = rough, 0.06
    nt.links.new(tone, sc.inputs["Scale"])
    nt.links.new(sc.outputs[0], p.inputs["Base Color"])
    p.inputs["Coat Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.22, 0.42
    p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = 0.22, 0.45
    R._bump(nt, p, BK.math_(nt, "MULTIPLY_ADD", lock, 0.6, BK.math_(nt, "MULTIPLY", hair, 0.6)), 0.55, 0.0030)
    return m


def fur(name, ob, co, no, n=150000, seed=3):
    """Lông thật dài 7–14 mm nằm xuôi chiều, chỉ dựng cho cảnh gần. Trả về (vật, đỉnh lưới của từng chân lông, phần)."""
    rnd = np.random.RandomState(seed)
    ob.data.calc_loop_triangles()
    tri = np.empty(len(ob.data.loop_triangles) * 3, np.int32)
    ob.data.loop_triangles.foreach_get("vertices", tri)
    t, b, p, q = M._roots(co, no, tri.reshape(-1, 3), n, rnd)
    head = sm(-p[:, 1], 1.06, 1.14)[:, None]
    neck = (sm(-p[:, 1], 0.50, 0.80)[:, None]) * (1 - head)
    leg = (1 - sm(p[:, 2], 0.75, 0.95))[:, None]
    flow = np.array((0, 0.80, -0.60)) * (1 - head) * (1 - neck) + np.array((0, 0.45, -0.89)) * neck + np.array((0, -0.56, -0.83)) * head
    flow = flow * (1 - leg) + np.array((0, 0.10, -1.0)) * leg
    flow = flow - (q * flow).sum(1)[:, None] * q
    flow /= np.linalg.norm(flow, axis=1)[:, None] + 1e-9
    d = q * 0.16 + flow * 0.84 + rnd.normal(0, 0.075, (n, 3))
    ln = np.interp(p[:, 2], (0.10, 0.20, 0.6, 1.0), (0.022, 0.012, 0.009, 0.013)) * rnd.uniform(0.7, 1.3, n) * (1 - 0.45 * head[:, 0])
    pts = p[:, None] - q[:, None] * 0.0008 + d[:, None] * ln[:, None, None] * np.linspace(0, 1, 3)[None, :, None]
    c2, fc = M._ribbons(pts, q, rnd.uniform(0.00035, 0.00065, n), rnd)
    hair = P.put(name, P.quads(name, c2, fc, M._fur_mat(name, 0.50)))
    src = np.empty(len(co) * 4, np.float32)
    ob.data.attributes["paint"].data.foreach_get("color", src)
    c = np.einsum("nk,nkc->nc", b, src.reshape(-1, 4)[t][:, :, :3]) * rnd.uniform(0.60, 1.55, n)[:, None]
    tint = np.ones((len(c2), 4), np.float32)
    tint[:, :3] = np.repeat((c[:, None] * np.array((0.75, 1.0, 1.35))[None, :, None]).reshape(-1, 3), 2, 0)
    hair.data.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", tint.ravel())
    return hair, t, b


def crest_of(co, t):
    """Điểm trên sống cổ thật của lưới; t 0 = vai, 1 = gáy → (điểm, hướng lên của cổ)."""
    top = np.array([q[0] for q in NECK[1:]])
    s = np.asarray(t) * (len(top) - 1)
    a = np.stack([np.interp(s, range(len(top)), top[:, i]) for i in range(2)], 1)
    d = np.stack([np.interp(np.clip(s + e, 0, len(top) - 1), range(len(top)), top[:, i]) for e in (-0.5, 0.5) for i in range(2)], 1)
    tan = d[:, 2:] - d[:, :2]
    tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    up = np.stack([-tan[:, 1], tan[:, 0]], 1)
    up *= np.sign(up[:, 1:2])
    near = co[(np.abs(co[:, 0]) < 0.014) & (co[:, 2] > 1.45)][:, 1:]
    out = np.empty_like(a)
    for i in range(len(a)):
        q = near[np.abs((near - a[i]) @ tan[i]) < 0.016] - a[i]
        h = (q @ up[i]) if len(q) else np.zeros(1)
        out[i] = a[i] + up[i] * (h[np.abs(h) < 0.10].max() if (np.abs(h) < 0.10).any() else 0.0)
    return np.stack([np.zeros(len(a)), *out.T], 1), np.stack([np.zeros(len(a)), *up.T], 1)


def mane(name, co, kind, n=5600, seed=5, side=1):
    """Bờm vắt sang một bên cổ, tóc trán → (điểm từng sợi (n, 10, 3), vị trí trên cổ 0..1)."""
    rnd = np.random.RandomState(seed)
    t = rnd.uniform(0.10, 1.0, n)
    root, up = crest_of(co, t)
    root = root - up * 0.006
    ln = np.interp(t, (0, 0.5, 1.0), (0.20, 0.27, 0.22)) * rnd.uniform(0.65, 1.15, n)
    over = np.where(rnd.random(n) < 0.90, side, -side)
    v = np.linspace(0, 1, 10)
    wide = np.interp(t, (0, 0.5, 1.0), (0.150, 0.100, 0.078)) * rnd.uniform(1.05, 1.30, n)   # nửa bề ngang cổ: bờm trườn quanh sống cổ rồi buông thẳng
    s = ln[:, None] * v[None] * 1.2
    th = np.minimum(s / (wide[:, None] * 0.75), 1.5)
    rest = np.maximum(0, s - 1.5 * 0.75 * wide[:, None])
    lat, sink = wide[:, None] * np.sin(th), wide[:, None] * 0.75 * (1 - np.cos(th)) + rest
    arch = 0.016 * np.sin(np.pi * np.minimum(v * 2.2, 1))[None]
    back = rnd.uniform(0.0, 0.22, n)[:, None] * s
    pts = root[:, None] + np.stack([rnd.normal(0, 0.005, n)[:, None] + over[:, None] * lat, back, arch - sink], -1)
    return H.clump(pts, rnd, 240, 0.60), t


def forelock(n=700, seed=8):
    rnd = np.random.RandomState(seed)
    y, z = _h(-1.095, 2.030)
    root = np.stack([rnd.normal(0, 0.016, n), y + rnd.uniform(-0.01, 0.045, n), np.full(n, z - 0.004)], 1)
    a, b = np.array(_h(-1.205, 1.985)), np.array(_h(-1.300, 1.840))
    v, fan, ln = np.linspace(0, 1, 10)[None, :], rnd.normal(0, 0.030, n)[:, None], rnd.uniform(0.55, 1.1, n)[:, None]
    s = v * ln
    path = lambda i: np.interp(s, (0, 0.45, 1.1), (0, 1, 2.1))  # noqa: E731
    k = path(0)
    yy = np.where(k < 1, root[:, 1:2] * (1 - k) + (a[0] - 0.012) * k, (a[0] - 0.012) + (b[0] - a[0]) * (k - 1))
    zz = np.where(k < 1, root[:, 2:3] * (1 - k) + (a[1] + 0.012) * k + 0.018 * np.sin(np.pi * np.clip(k, 0, 1)), (a[1] + 0.012) + (b[1] - a[1]) * (k - 1))
    return H.clump(np.stack([root[:, :1] + fan * k, yy, zz], -1), rnd, 60, 0.6)


def tail(n=5200, seed=6):
    """Đuôi: gốc ở (0, 0.80, 1.44), buông xuống tới khoeo. Điểm tính từ gốc đuôi."""
    rnd = np.random.RandomState(seed)
    a, r = rnd.uniform(0, math.tau, n), 0.026 * np.sqrt(rnd.random(n))
    start, ln = rnd.uniform(0, 0.42, n) ** 1.2, rnd.uniform(0.50, 0.86, n)
    dock = lambda u: np.stack([0 * u, 0.07 * np.sin(np.minimum(u / 0.16, 1.57)), -np.maximum(0, u - 0.03) * 0.97], -1)  # noqa: E731   xương đuôi dài 0,42 m
    v = np.linspace(0, 1, 11)[None, :]
    base = dock(start) + np.stack([r * np.cos(a), r * np.sin(a) * 0.8, 0 * a], 1) * (1 - start)[:, None]
    fall = np.stack([np.cos(a)[:, None] * 0.055 * np.sin(np.pi * np.minimum(v * 0.85, 1)), (0.030 + 0.035 * np.sin(a))[:, None] * np.sin(np.pi * np.minimum(v * 0.9, 1)), -ln[:, None] * v], -1)
    return H.clump(base[:, None] + fall, rnd, 150, 0.55)


def strands(name, pts, mat, width=0.0011, seed=3, nr=(0, 0, 1.0)):
    c2, fc = M._ribbons(pts, np.tile(nr, (len(pts), 1)), np.full(len(pts), width), np.random.RandomState(seed))
    return P.put(name, P.quads(name, c2, fc, mat))


def hair_of(name, kind):
    m = V.hair_mat(Q.tagged(f"{name}_hair"), tuple(min(1.0, c * 1.6) for c in COATS[kind][3]), 0.55)
    for nd in m.node_tree.nodes:                                                   # dải lông phẳng hắt nắng thành vệt trắng nếu để bóng như tóc người
        if nd.type == "BSDF_PRINCIPLED":
            nd.inputs["Specular IOR Level"].default_value, nd.inputs["Coat Weight"].default_value = 0.16, 0.0
    return m


__all__ = ["bpy", "Vector"]
