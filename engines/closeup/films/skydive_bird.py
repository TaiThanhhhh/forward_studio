"""Sân khấu C11 (chim cắt Frightful, người nuôi chim) và C12 (tay đua áo bóng) của phim nhảy dù (D-057)."""
import math

import bpy
import moves
import moves_core
import numpy as np
import places
import props as Q
import rig as R
import skydive_kit as K
from mathutils import Matrix, Vector
from moves import mood
from props import Kit, col
from skydive_kit import AVA, LEO, SIZE, ease, lerp, path
from skydive_sky import LEO_AT, V, docked, heaven

SLATE, PALE, DARK, CREAM = np.array((0.060, 0.085, 0.120)), np.array((0.20, 0.25, 0.31)), np.array((0.012, 0.014, 0.018)), np.array((0.74, 0.66, 0.53))


# ================================================================ chim cắt: thân giọt nước, lông xếp lớp, cánh thu dần
def _paint(name="plumage", rough=0.62):
    """Màu lấy từ từng đỉnh (thuộc tính "hue"), sợi lông mảnh chạy dọc thân."""
    def make(n):
        m, nt, p = R._nodes(n)
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "hue"
        fine = R._noise(nt, R._coords(nt, (260, 14, 260)), 1.0, 3, 0.6)
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs[0].default_value = 0.55
        nt.links.new(a.outputs["Color"], mul.inputs[6])
        nt.links.new(R._ramp(nt, fine, [(0.30, (0.55, 0.55, 0.55)), (0.62, (1.15, 1.15, 1.15))]), mul.inputs[7])
        nt.links.new(mul.outputs[2], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Sheen Weight"].default_value = rough, 0.25
        R._bump(nt, p, fine, 0.35, 0.0012)
        return m
    return Q.mat(name, make)


class Plume:
    """Gom đỉnh, màu và hai hình (cánh hé, cánh khép) vào một lưới có khoá hình."""

    def __init__(self):
        self.a, self.b, self.hue, self.f = [], [], [], []

    def sheet(self, a, b, hue):
        r, c = a.shape[:2]
        n = len(self.a)
        self.a += list(a.reshape(-1, 3))
        self.b += list(b.reshape(-1, 3))
        self.hue += list(hue.reshape(-1, 3))
        self.f += [(n + i * c + j, n + i * c + j + 1, n + (i + 1) * c + j + 1, n + (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]

    def blade(self, open_, shut, wide, hue, cup=0.10, rows=9):
        """Một chiếc lông: open_, shut = (gốc, ngọn, pháp tuyến) ở hai hình."""
        us, vs, out = np.linspace(0, 1, rows), np.linspace(-1, 1, 5), []
        for root, tip, no in (open_, shut):
            root, tip, no = (np.array(tuple(q), float) for q in (root, tip, no))
            d = tip - root
            ln = np.linalg.norm(d)
            side = np.cross(d / ln, no)
            side /= max(np.linalg.norm(side), 1e-6)
            g = np.zeros((rows, 5, 3))
            for i, u in enumerate(us):
                w = wide * min(1.0, (u + 0.10) * 4) * math.sqrt(max(0.0, 1 - max(0.0, (u - 0.62) / 0.38) ** 2.2)) + 0.0004
                for j, v in enumerate(vs):
                    g[i, j] = root + d * u + side * v * w - no * (cup * w * v * v) + no * ln * 0.025 * math.sin(math.pi * u)
            out.append(g)
        c = np.stack([[np.clip(hue(u, v), 0, 1) for v in vs] for u in us])
        self.sheet(out[0], out[1], c)

    def ob(self, name, m):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.a], [], self.f)
        me.materials.append(m)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        rgba = np.ones((len(self.hue), 4), np.float32)
        rgba[:, :3] = np.array(self.hue)
        me.attributes.new("hue", "FLOAT_COLOR", "POINT").data.foreach_set("color", rgba.ravel())
        ob = Q.put(name, me)
        ob.shape_key_add(name="open")
        ob.shape_key_add(name="tuck").data.foreach_set("co", np.array(self.b, np.float32).ravel())
        return ob


BODY = [(-0.232, 0.004, 0.004, 0.004), (-0.222, 0.0125, 0.013, 0.004), (-0.205, 0.0205, 0.0215, 0.005), (-0.182, 0.0262, 0.0275, 0.006), (-0.158, 0.0278, 0.0290, 0.004), (-0.132, 0.0310, 0.0330, 0.000), (-0.095, 0.0440, 0.0450, -0.006),
        (-0.045, 0.0540, 0.0540, -0.010), (0.010, 0.0535, 0.0530, -0.009), (0.065, 0.0440, 0.0430, -0.004), (0.115, 0.0310, 0.0290, 0.002), (0.160, 0.0200, 0.0170, 0.004), (0.200, 0.0130, 0.0090, 0.004)]   # (y, nửa ngang, nửa cao, tâm z); mỏ ở −y


def falcon(S, tuck, put):
    """Chim cắt cái, thân 46 cm. tuck = hàm(khung) 0 cánh hé .. 1 khép như giọt nước; put = hàm(khung) → Matrix (mỏ chỉ về −y, lưng +z)."""
    ys, ws, hs, zs = (np.array(q) for q in zip(*BODY, strict=True))
    w_, h_, z_ = Q.pchip(ys, ws), Q.pchip(ys, hs), Q.pchip(ys, zs)
    pl, yy, aa = Plume(), np.linspace(-0.232, 0.200, 120), np.linspace(-math.pi, math.pi, 73)
    shape = lambda y, a, k=1.0: Vector((k * float(w_(y)) * math.sin(a), y, float(z_(y)) + k * float(h_(y)) * math.cos(a)))  # noqa: E731

    def body_hue(y, a):
        t = abs(a) / math.pi                                                       # 0 = lưng, 1 = bụng
        c = lerp(SLATE * 0.95, CREAM, K.st((t - 0.47) / 0.10))
        head = K.st((-0.112 - y + 0.022 * math.sin(a * 2.2) ** 2) / 0.030)          # mũ sẫm lẫn dần vào lưng, không cắt ngang
        if t > 0.5:
            row = math.sin(y * 640 + 1.8 * math.sin(a * 9)) * 0.5 + 0.5            # vằn mảnh ở ngực, bụng
            c = lerp(c, DARK * 2.2, K.st((row - 0.74) / 0.12) * K.st((y + 0.095) / 0.05) * 0.85)
        else:
            row = math.sin(y * 420 + 2.4 * math.sin(a * 11)) * 0.5 + 0.5
            c = lerp(c, PALE, K.st((row - 0.62) / 0.2) * 0.55)
        if head > 0:                                                               # đầu: mũ sẫm, vệt ria, má kem
            h = lerp(DARK * 1.8, CREAM * 1.02, K.st((t - 0.50) / 0.12))
            h = lerp(h, DARK * 1.5, K.st((0.0150 - abs(y + 0.1885 - 0.030 * (t - 0.5))) / 0.009) * K.st((t - 0.40) / 0.08) * (1 - K.st((t - 0.70) / 0.12)))
            c = lerp(c, h, head)
        return c
    g0 = np.array([[shape(y, a) for a in aa] for y in yy], float)
    g1 = g0 * (0.90, 1.0, 0.90)
    pl.sheet(g0, g1, np.array([[body_hue(y, a) for a in aa] for y in yy]))
    up = Vector((0, 0, 1))
    vary = R.rng(3)
    for s in (-1, 1):
        sh0, el0, wr0 = Vector((s * 0.040, -0.098, 0.020)), Vector((s * 0.120, -0.030, 0.034)), Vector((s * 0.185, -0.105, 0.030))
        sh1, el1, wr1 = Vector((s * 0.037, -0.100, 0.018)), Vector((s * 0.047, 0.015, 0.024)), Vector((s * 0.047, -0.088, 0.010))
        arm0 = lambda u, e=el0, a=sh0, w=wr0: a.lerp(e, u * 2) if u < 0.5 else e.lerp(w, u * 2 - 1)  # noqa: E731
        arm1 = lambda u, e=el1, a=sh1, w=wr1: a.lerp(e, u * 2) if u < 0.5 else e.lerp(w, u * 2 - 1)  # noqa: E731
        out = Vector((s, 0, 0))

        def flight(u, v, k):
            c = lerp(SLATE * 0.75, DARK * 1.6, K.st((u - 0.35) / 0.6))
            c = lerp(c, PALE * 1.15, K.st((0.10 - abs(((u * 9 + k) % 1.0) - 0.5)) / 0.08) * 0.45 * (1 - u))
            return lerp(c, PALE * 1.7, K.st((abs(v) - 0.86) / 0.12) * 0.55)
        for i in range(9):                                                         # lông cánh thứ cấp
            u = i / 8
            a0, a1 = arm0(0.18 + 0.72 * u), arm1(0.18 + 0.72 * u)
            pl.blade((a0, a0 + Vector((s * (0.004 + 0.045 * u), 0.135 + 0.01 * u, -0.004)), up), (a1 + up * 0.0010 * i, Vector((s * (0.012 + 0.020 * u), 0.150 + 0.012 * u, 0.020 + 0.0012 * i)), (up + out * 0.8).normalized()), 0.0185, lambda q, v, i=i: flight(q, v, i * 0.17))
        for i in range(10):                                                        # lông cánh sơ cấp: dài, nhọn
            u = i / 9
            ln = 0.205 + 0.085 * math.sin(math.pi * (0.25 + 0.62 * u))
            dr = Vector((s * lerp(0.28, 0.78, u), lerp(0.96, 0.62, u), 0)).normalized()
            b0, b1 = wr0 + Vector((s * 0.004 * i, 0.002 * i, 0.0006 * i)), wr1 + Vector((s * 0.0010 * i, 0.001 * i, 0.0011 * i))
            tip1 = Vector((s * lerp(0.020, 0.008, u), 0.185 + 0.075 * u, lerp(0.010, 0.020, u)))
            pl.blade((b0, b0 + dr * ln, up), (b1, tip1, (up * 0.7 + out).normalized()), 0.0155, lambda q, v, i=i: flight(q, v, i * 0.23))
        for row, (n, ln, wd, lift) in enumerate(((13, 0.092, 0.0165, 0.0045), (15, 0.066, 0.0145, 0.0075), (17, 0.048, 0.0125, 0.0100))):   # ba hàng lông phủ
            for i in range(n):
                u = (i + 0.5 * (row % 2)) / (n - 0.5)
                a0, a1 = arm0(0.04 + 0.96 * u) + up * lift, arm1(0.04 + 0.96 * u) + (up * 0.55 + out * 0.8) * lift
                d0 = Vector((s * lerp(0.05, 0.45, u), 1.0, -0.06)).normalized()
                d1 = Vector((-s * 0.10, 1.0, -0.02)).normalized()
                tone = lerp(0.75, 1.25, vary.random())
                pl.blade((a0 - d0 * ln * 0.35, a0 + d0 * ln * 0.65, up), (a1 - d1 * ln * 0.35, a1 + d1 * ln * 0.65, (up * 0.6 + out).normalized()), wd,
                         lambda q, v, tone=tone: lerp(SLATE * tone, PALE * 1.5, max(K.st((q - 0.86) / 0.10), K.st((abs(v) - 0.80) / 0.15)) * 0.6), cup=0.25, rows=7)
        for i in range(7):                                                         # đuôi: vằn ngang, viền ngọn sáng
            u = (i + 0.5) / 7
            hue = lambda q, v: lerp(lerp(SLATE, DARK * 1.4, K.st((math.sin(q * 44) - 0.1) / 0.3)), CREAM, K.st((q - 0.955) / 0.03))  # noqa: E731
            pl.blade((Vector((s * 0.004, 0.170, 0.005 + 0.0007 * i)), Vector((s * (0.006 + 0.046 * u), 0.335 - 0.012 * u, 0.004)), up), (Vector((s * 0.004, 0.170, 0.005 + 0.0007 * i)), Vector((s * (0.003 + 0.013 * u), 0.338 - 0.008 * u, 0.004)), up), 0.0115, hue)
    root = Q.empty("falcon")
    S.move(root, put)
    ob = pl.ob("falcon_plumes", _paint())
    ob.parent = root
    S.value(ob.data.shape_keys.key_blocks["tuck"], "value", tuck)
    K._group(ob, "loose", lambda x: np.clip((x[:, 1] - 0.03) / 0.22, 0, 1) * 0.9 + 0.1)
    K._ripple(S, ob, "ruffle", "loose", 0.022, 0.0045, 0.6, (0, 1, 0))
    k = Kit()
    beak, cere, eye, ring = col("beak", (0.075, 0.095, 0.115), rough=0.28, coat=0.5), col("cere", (0.80, 0.52, 0.05), rough=0.42), col("falcon_eye", (0.010, 0.006, 0.004), rough=0.03, coat=1.0), col("eye_ring", (0.78, 0.55, 0.07), rough=0.5)
    k.grid([[Vector((wd * math.sin(a), y, zc + hg * math.cos(a))) for a in np.linspace(-math.pi, math.pi, 25)] for y, wd, hg, zc in ((-0.218, 0.0118, 0.0110, 0.0030), (-0.226, 0.0104, 0.0098, 0.0020), (-0.233, 0.0082, 0.0082, 0.0000), (-0.239, 0.0055, 0.0066, -0.0030), (-0.2425, 0.0030, 0.0046, -0.0070), (-0.2430, 0.0012, 0.0025, -0.0110), (-0.2420, 0.0002, 0.0004, -0.0140))],
           lambda c, i, j: cere if c[1] > -0.2275 else beak)
    k.grid([[Vector((wd * math.sin(a), y, zc + hg * math.cos(a))) for a in np.linspace(-math.pi, math.pi, 17)] for y, wd, hg, zc in ((-0.216, 0.0085, 0.0040, -0.0085), (-0.227, 0.0068, 0.0032, -0.0082), (-0.235, 0.0038, 0.0020, -0.0085), (-0.2375, 0.0005, 0.0005, -0.0085))], beak)
    for s in (-1, 1):
        k.ball((s * 0.0070, -0.2275, 0.0070), 0.0017, col("nostril", (0.05, 0.03, 0.01), rough=0.6), 10)
        p = shape(-0.196, s * 1.17, 0.94)
        no = Vector((s * 0.93, -0.33, 0.12)).normalized()
        mx = Matrix.Translation(p) @ Vector((0, 0, 1)).rotation_difference(no).to_matrix().to_4x4()
        k.lathe([(0.0112, -0.0022), (0.0108, 0.0002), (0.0096, 0.0014), (0.0082, 0.0016), (0.0072, 0.0008)], ring, n=28, mx=mx).ball((0, 0, -0.0008), 0.0080, eye, 32, (1, 1, 0.60), mx=mx)
        k.tube([p + Vector((0, 0.010, 0.0085)), p + Vector((s * 0.0030, 0.0, 0.0108)), p + Vector((s * 0.0012, -0.012, 0.0070))], 0.0022, col("brow_dark", (0.018, 0.020, 0.025), rough=0.8), n=8, radii=[0.4, 1, 0.4], res=5)   # gờ mày: vẻ dữ
        for j in range(4):                                                         # chân vàng thu sát bụng
            a = -0.5 + 0.33 * j
            q = Vector((s * 0.013, 0.105, -0.026))
            e = q + Vector((s * 0.011 * math.sin(a), 0.028, -0.004 - 0.008 * math.cos(a)))
            k.tube([q, q.lerp(e, 0.5) + Vector((0, 0, -0.004)), e], 0.0040, cere, n=8, res=4).tube([e, e + Vector((0, 0.007, 0.002)), e + Vector((0, 0.010, 0.007))], 0.0020, beak, n=6, radii=[1, 0.7, 0.15], res=4)
        k.tube([(s * 0.012, 0.060, -0.022), (s * 0.013, 0.105, -0.028)], 0.0052, cere, n=8)
    k.ob("falcon_face", root)
    return root


def c11(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    a, b = f(0.0), f(1.0)
    tuck = path([(a - 3, 0.05), (a + 10, 0.05), (f("named"), 0.55), (f("Frightful"), 0.80), (f("forty-two"), 0.86), (f("long"), 0.92), (f("thin") + 4, 1.0), (b + 3, 1.0)])
    z = path([(a - 3, 1.0), (a + 9, 0.10), (a + 20, 0.0), (f("by"), 0.0), (f("long"), -0.05), (f("and"), -0.35), (b, -3.4), (b + 3, -4.0)])
    tilt = path([(a - 3, 28), (a + 12, 34), (f("Frightful"), 66), (f("two"), 74), (b + 3, 78)])
    pos = lambda g: Vector((0.004 * moves.wob(g / 5, 2), 0.004 * moves.wob(g / 6, 3), z(g)))  # noqa: E731
    slim = path([(f("stretching") - 2, 1.0), (f("thin"), 1.10), (b + 3, 1.12)])

    def put(g):
        k = slim(g)
        return Matrix.Translation(pos(g)) @ K.turn(x=tilt(g), z=2.0 * moves.wob(g / 9, 4)) @ K.turn(y=5 * moves.wob(g / 11, 6)) @ Matrix.Diagonal((1.35 / math.sqrt(k), 1.35 * k, 1.35 / math.sqrt(k), 1))
    S.track("bird", pos)
    S.track("eye", lambda g: put(g) @ Vector((0.022, -0.196, 0.010)))
    if S.ghost:
        return
    K.air(S, K.fell([(a - 5, 70.0), (f("two"), 104.0), (b + 5, 108.0)], 0))
    S.near = 0.02
    falcon(S, tuck, put)
    fast = lambda g: ease(g, f("Frightful"), f("two"))  # noqa: E731
    run = K.fell([(a - 60, 5.0), (f("two"), 9.0), (b + 5, 9.0)])
    lines = K.sheath([(-1.6, 0), (-0.42, 0.0), (-0.34, 0.05), (-0.22, 0.075), (0.0, 0.085), (0.25, 0.05), (0.45, 0.02), (0.6, 0), (1.6, 0)], (0.02, 0.08, 0.20, 0.36), spokes=8, lo=-1.5, hi=1.7)
    rb = K.ribbons(S, "slip", lines, run, on=lambda g: 0.25 + 0.65 * fast(g), w=0.0016, gap=1.1)
    S.move(rb, lambda g: Matrix.Translation(pos(g)) @ K.turn(x=tilt(g) - 90))
    far = [[Vector((r * math.cos(t), r * math.sin(t), q)) for q in np.linspace(-9, 9, 6)] for t, r in ((0.4 + 0.63 * i, 1.6 + 0.5 * (i % 4)) for i in range(26))]
    K.ribbons(S, "rush", far, K.fell([(a - 60, 40.0), (b + 5, 60.0)]), on=lambda g: 0.40 * fast(g), w=0.0035, gap=5.0, seed=9)
    K.face_light((0.9, -0.9, 0.1), (0, -0.2, 0), 2.6, 0.4)


def c11man(S):
    f = lambda w, n=1: S.f("C11", w, n)  # noqa: E731
    a = f("Frightful")
    fly = path([(a - 4, (5.5, 60, 62)), (a + 8, (4.6, 52, 50)), (f("two") + 4, (2.4, 33, 13))])
    pose = {**moves.STAND_RELAXED, "haL": (0.34, -0.42, 1.55), "hadL": (0.22, -0.55, 0.80), "hapL": (-0.75, 0.2, 0.55), "curlL": 0.62, "elbL": 35, "onL": 0.0}
    m = moves.stand(kind="waiting", seed=4, at=(-0.1, 0, 0), yaw=180)           # quay lưng về máy: không bao giờ thấy mặt
    m = m.but("L", base={k: v for k, v in pose.items() if k[-1] == "L" and k[:2] in ("ha", "cu", "el", "on")})
    S.person("keeper", look={"build": "man", "skin": "#b98260", "hair": "#5a5148", "hairdo": "short", "hat": "flatcap:#4a4335", "top": "jacket:#4c5236", "bottom": "trousers:#3a3228", "shoes": "boots:#3b2718"},
             keys=[(a, {"haL": (0.30, -0.38, 1.50)}, 0), (f("hit"), {"haL": (0.34, -0.42, 1.60)}, 10)], **K.gaze(m, fly))
    S.track("bird", fly)
    if S.ghost:
        return
    places.meadow(S, "day", family=False)
    S.exposure += 0.1
    lea, dark = Q.grain("gauntlet", (0.20, 0.10, 0.045), (0.36, 0.20, 0.09), scale=30, bump=0.3, dist=0.002, rough=0.6), col("jess", (0.10, 0.05, 0.02), rough=0.7)
    J = moves.J
    ax = (J["wrL"] - J["elL"]).normalized()
    k = Kit().grid([[J["wrL"] + ax * t + (Vector((1, 0, 0)) * math.cos(q) + ax.cross(Vector((1, 0, 0))).normalized() * math.sin(q)) * r for q in np.linspace(0, math.tau, 28)] for t, r in ((-0.20, 0.076), (-0.195, 0.082), (-0.12, 0.064), (-0.04, 0.050), (0.01, 0.047), (0.05, 0.054))], lea)
    k.tube([J["wrL"] + ax * -0.19 + Vector((0.07, 0, 0)), J["wrL"] + ax * -0.10 + Vector((0.13, 0, 0)), J["wrL"] + ax * 0.06 + Vector((0.14, 0.01, 0))], 0.004, dark, n=6, res=4)
    S.move(k.ob("gauntlet"), lambda g: S.bone("keeper", "foreL", g))
    d = lambda g: (fly(g + 1) - fly(g - 1)).normalized()  # noqa: E731
    dot = Kit().tube([(0, 0, -0.30), (0, 0, -0.17), (0, 0, 0.0), (0, 0, 0.20)], 0.085, col("far_bird", (0.03, 0.035, 0.045), rough=0.8), n=10, radii=[0.1, 0.9, 1.0, 0.12], res=4).ob("far_bird")
    S.move(dot, lambda g: Matrix.Translation(fly(g)) @ Vector((0, 0, -1)).rotation_difference(d(g)).to_matrix().to_4x4() @ Matrix.Scale(3.6, 4), scale=True)


# ================================================================ C12: áo bóng, mũ giọt nước · vệt lao qua hai người bạn
def racer(S, name, root, k=1.0):
    """Tay đua tốc độ: áo bó trơn bóng, mũ nhọn liền gáy, kính kín."""
    base = {**moves.STAND, **moves_core._dive(moves_core.SHOE)}
    base |= {"look": (0, -3, 1.5), "splayR": 1, "splayL": 1, "ftR": (-0.055, 0.03, 0.03), "ftL": (0.055, 0.03, 0.03), "ftrR": (50, 4, 0), "ftrL": (50, -4, 0), "curlR": 0.25, "curlL": 0.25, "toeR": 0.5, "toeL": 0.5}
    for q, x in (("R", -1), ("L", 1)):
        base |= {f"ha{q}": (x * 0.215, 0.05, 0.80), f"had{q}": (x * 0.03, 0.02, -1), f"hap{q}": (-x, 0, 0), f"elb{q}": 10, f"on{q}": 0}
    S.person(name, look={"build": "man", "skin": "#c9946c", "hair": "#17100b", "hairdo": "bald", "suit": "flight", "suit_color": "suit:#14233f:#d63a1a", "gloves": "#101216", "shoes": "runners:#101216:#d63a1a"}, base=base, root=root)


def slick(S, name):
    """Là phẳng mọi nếp vải, phủ bóng như thân xe; mũ khí động."""
    for ob in K.parts(name, ":suit"):
        m = ob.modifiers.new("iron", "SMOOTH")
        m.factor, m.iterations = 0.55, 46
        for q in ob.material_slots:
            p = q.material and q.material.node_tree and q.material.node_tree.nodes.get("Principled BSDF")
            if p:
                for k_, v in (("Roughness", 0.24), ("Coat Weight", 1.0), ("Coat Roughness", 0.06), ("Sheen Weight", 0.0)):
                    for ln in list(p.inputs[k_].links):
                        q.material.node_tree.links.remove(ln)
                    p.inputs[k_].default_value = v
    for ob in K.parts(name, "hair", "brow", "lash"):
        ob.hide_render = True
    shell, dark, line = col("aero_shell", (0.70, 0.71, 0.73), rough=0.12, coat=1.0), col("aero_visor", (0.012, 0.014, 0.020), rough=0.04, coat=1.0, metal=0.4), col("aero_line", (0.62, 0.07, 0.02), rough=0.2, coat=1.0)
    c = Vector((0, -0.072, 1.52))
    prof = Q.pchip([-0.175, -0.13, -0.06, 0.0, 0.06, 0.12, 0.17, 0.215], [0.108, 0.120, 0.131, 0.134, 0.124, 0.094, 0.050, 0.004])

    def pt(z, a):
        r = float(prof(z))
        back = max(0.0, -math.cos(a)) * 0.035 * K.st((0.10 - z) / 0.2)
        return c + Vector((r * 0.86 * math.sin(a), -(r * 1.02 + back) * math.cos(a) - 0.0, z))
    zs, an = np.linspace(-0.175, 0.215, 300), np.linspace(-math.pi, math.pi, 481)
    vis = lambda z, a: abs(a) < 1.28 - 0.5 * K.st((z - 0.02) / 0.06) and -0.075 - 0.02 * math.cos(a) < z < 0.055  # noqa: E731
    k = Kit().grid([[pt(z, a) for a in an] for z in zs], lambda q, i, j: dark if vis(zs[i], an[j]) else line if abs(abs(an[j]) - 2.05) < 0.10 and zs[i] < 0.17 else shell)
    S.move(k.ob(f"{name}_aero"), lambda g: S.bone(name, "head", g), scale=True)


def c12suit(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    root = K.laid(lambda g: Vector((0.004 * moves.wob(g / 5, 1), 0.004 * moves.wob(g / 6, 2), 0)), lambda g: 177 + 0.6 * moves.wob(g / 8, 3), lambda g: 148 + 1.5 * moves.wob(g / 12, 5))
    racer(S, "racer", root)
    S.track("nose", lambda g: S.bone("racer", "head", g) @ Vector((0, -0.072, 1.70)))
    S.track("arm", lambda g: S.bone("racer", "armL", g) @ moves.J["elL"])
    S.track("shoulder", lambda g: S.bone("racer", "chest", g) @ moves.J["shL"])
    if S.ghost:
        return
    K.air(S, K.fell([(f(0.0) - 5, 148.0), (f("three"), 148.0)], 0))
    slick(S, "racer")
    run = K.fell([(f(0.0) - 60, 12.0), (f("three"), 12.0)])
    K.ribbons(S, "slip", K.sheath([(-1.6, 0), (-1.02, 0), (-0.80, 0.10), (-0.60, 0.13), (-0.42, 0.23), (-0.2, 0.25), (0.1, 0.21), (0.5, 0.15), (1.0, 0.08), (1.3, 0), (2.2, 0)], (0.03, 0.10, 0.20), spokes=9, lo=-1.8, hi=2.2), run, on=lambda _g: 0.6, w=0.0017, gap=0.55)
    band = R.area((1.6, -1.2, -0.2), (0, 0, -0.5), 26, (1.0, 0.93, 0.85), 0.35, "RECTANGLE", 2.2)      # dải sáng chạy dọc áo như trên thân xe
    band.visible_camera = False
    S.move(band, lambda g: (lambda p: Matrix.Translation(p) @ (Vector((0, 0, -0.5)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4())(Vector((1.6, -1.2, lerp(-1.6, 0.9, ease(g, f(0.0) - 6, f("three")))))))


def c12(S):
    f = lambda w, n=1: S.f("C12", w, n)  # noqa: E731
    a, b, hit = f("pass"), f(1.0), f("pass") + 9
    z = lambda g: -(148.0 - V) / 30 * (g - hit)  # noqa: E731
    lane = Vector((4.2, -0.6, 0.0))
    ava, leo = docked(S, moves.freefall("belly", size=SIZE, seed=2, calm=0.7), moves.freefall("belly", at=LEO_AT, yaw=180, seed=9, calm=0.7), lambda _g: 1.0)
    late = path([(a, 0.0), (hit + 5, 0.0), (hit + 13, 1.0), (b + 3, 1.0)])
    far = lambda g: Vector((3.2, -0.8, -4.0))  # noqa: E731
    S.person("ava", look=AVA, size=SIZE, keys=[(a, mood("joy", 1.0), 0), (hit + 6, mood("surprise", 1.0), 5), (f("hundred") + 6, mood("joy", 1.0), 9)], **K.gaze(ava, lambda g: Vector((0, -1.15, 0)).lerp(far(g), late(g))))
    S.person("leo", look=LEO, keys=[(a, mood("joy", 1.0), 0), (hit + 8, mood("surprise", 1.0), 5), (f("hundred") + 8, mood("joy", 0.9), 9)], **K.gaze(leo, lambda g: Vector((0, -0.6, 0)).lerp(far(g), late(g - 3))))
    racer(S, "racer", K.laid(lambda g: lane + Vector((0, 0, z(g))), 177, 60))
    S.track("mid", lambda _g: Vector((0, -0.87, 0)))
    S.track("racer", lambda g: lane + Vector((0, 0, max(-90.0, z(g)))))
    if S.ghost:
        return
    heaven(S, "C12", 330)
    K.dress(S, "ava", tail=True)
    K.dress(S, "leo")
    slick(S, "racer")
    pts = [lane + Vector((0.05 * math.sin(q * 1.7), 0.05 * math.cos(q * 1.3), q)) for q in np.linspace(-0.9, 150, 60)]   # vệt sương rách treo phía sau tay đua
    for i, w in enumerate((0.05, 0.11)):
        m, val = K._veil(f"trail{i}", (0.92, 0.96, 1.0), 1.0, edge=0.6, core=0.12)
        ob = Kit().tube([p - lane for p in pts], w, m, n=10, radii=[0.25 + 0.9 * min(1, q / 12) + 0.45 * math.sin(q * 1.9 + i) * math.sin(q * 0.7) for q in range(60)]).ob(f"trail{i}")
        ob.visible_shadow = False
        S.value(val, "default_value", lambda g, i=i: (0.45 if i == 0 else 0.20) * (1 - ease(g, hit + 14, hit + 40)))
        S.move(ob, lambda g: lane + Vector((0, 0, max(z(g), -(148.0 - V) / 30 * 60) + 0.9)))
    K.face_light((1.8, -1.0, -0.8), (0, -0.9, 0), 14, 0.9)


STAGES = {"c11": c11, "c11man": c11man, "c12suit": c12suit, "c12": c12}
