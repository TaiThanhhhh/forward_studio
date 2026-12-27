"""Tạ, máy chạy bộ, dây, gậy golf, dù, đồng hồ bấm giờ, bình nước, ba lô (D-057). Dùng qua `props`."""
import math
from types import SimpleNamespace as NS

import numpy as np
import rig as R
from mathutils import Euler, Matrix, Vector
from props_kit import col, empty, fabric, glass, grain, Kit, mat, put, shared, _sq
from props_ride import roll


# ---------------------------------------------------------------- phòng tập
def _plate(k, x, r, w, m, trim=None, mx=None):
    k.lathe([(0.026, -w / 2), (r * 0.30, -w / 2), (r * 0.34, -w * 0.28), (r * 0.80, -w * 0.28), (r * 0.86, -w / 2), (r * 0.985, -w / 2), (r, -w * 0.35), (r, w * 0.35), (r * 0.985, w / 2), (r * 0.86, w / 2), (r * 0.80, w * 0.28), (r * 0.34, w * 0.28),
             (r * 0.30, w / 2), (0.026, w / 2)], m, (x, 0, 0), "X", 48, mx)
    if trim:
        k.lathe([(0.055, -w / 2 - 0.001), (0.028, -w / 2 - 0.001)], trim, (x, 0, 0), "X", 24, mx).lathe([(0.055, w / 2 + 0.001), (0.028, w / 2 + 0.001)], trim, (x, 0, 0), "X", 24, mx)


RUBBERS = {25: (0.34, 0.012, 0.010), 20: (0.012, 0.045, 0.24), 15: (0.55, 0.30, 0.01), 10: (0.02, 0.018, 0.018), 5: (0.02, 0.018, 0.018)}


def barbell_mesh(plates=(20, 10), name=None):
    def make(n):
        k, st = Kit(), col("bar_steel", (0.50, 0.50, 0.50), rough=0.26, metal=1.0)
        k.lathe([(0, -1.10), (0.025, -1.10), (0.025, -0.665), (0.034, -0.664), (0.034, -0.645), (0.014, -0.644), (0.014, 0.644), (0.034, 0.645), (0.034, 0.664), (0.025, 0.665), (0.025, 1.10), (0, 1.10)], st, axis="X", n=20)
        k.lathe([(0.0146, -0.44), (0.0146, -0.18)], col("knurl", (0.20, 0.20, 0.20), rough=0.55, metal=1.0), axis="X", n=16).lathe([(0.0146, 0.18), (0.0146, 0.44)], col("knurl", (0.2,) * 3), axis="X", n=16)
        for s in (-1, 1):
            x = 0.668
            for p in plates:
                r, w = {25: (0.225, 0.062), 20: (0.225, 0.052), 15: (0.205, 0.046), 10: (0.165, 0.038), 5: (0.125, 0.030)}[p]
                _plate(k, s * (x + w / 2), r, w, col(f"plate{p}", RUBBERS[p], rough=0.55), st)
                x += w + 0.002
            k.lathe([(0.026, -0.02), (0.044, -0.02), (0.044, 0.02), (0.026, 0.02)], st, (s * (x + 0.022), 0, 0), "X", 20)
        return k.mesh(n)
    return shared(name or f"barbell{plates}", make)


def barbell(plates=(20, 10), name="barbell"):
    """Đòn tạ 20 kg dài 2.2 m với các bánh tạ mỗi bên (25, 20, 15, 10, 5). Gốc: giữa đòn, đòn nằm theo x."""
    root = empty(name)
    return NS(root=root, body=put(f"{name}_body", barbell_mesh(tuple(plates)), root))


def _dumbbell_mesh(kg):
    def make(n):
        k, st, rub = Kit(), col("bar_steel", (0.50, 0.50, 0.50), rough=0.26, metal=1.0), col("db_rubber", (0.018, 0.018, 0.019), rough=0.6)
        r = 0.045 + 0.0165 * kg ** 0.5
        k.lathe([(0.012, -0.072), (0.0155, -0.05), (0.0175, 0), (0.0155, 0.05), (0.012, 0.072)], st, axis="X", n=16)
        for s in (-1, 1):
            q = [(0, 0.070), (r * 0.80, 0.070), (r, 0.070 + r * 0.2), (r, 0.070 + r * 1.0), (r * 0.80, 0.070 + r * 1.2), (r * 0.5, 0.071 + r * 1.2), (0, 0.071 + r * 1.2)]
            k.lathe([(a, s * b) for a, b in q], rub, axis="X", n=6, smooth=False)
            k.lathe([(r * 0.46, s * (0.074 + r * 1.2)), (0, s * (0.074 + r * 1.2))], st, axis="X", n=24)
        return k.mesh(n)
    return shared(f"dumbbell{kg}", make)


def dumbbell(kg=8, name="dumbbell"):
    """Tạ tay lục giác. Gốc: giữa tay cầm, tay cầm nằm theo x."""
    root = empty(name)
    return NS(root=root, body=put(f"{name}_body", _dumbbell_mesh(kg), root))


def treadmill(name="treadmill", at=(0, 0, 0), yaw=0.0):
    """Máy chạy bộ, người chạy mặt về −y. Gốc: sàn, giữa băng. .top = cao độ mặt băng; .run(S, quãng đường(g)) cuốn băng về phía sau (+y)."""
    root = empty(name, at)
    root.rotation_quaternion = Euler((0, 0, math.radians(yaw))).to_quaternion()
    fr, dark, al = col("tm_frame", (0.040, 0.042, 0.046), rough=0.35, metal=0.5), col("tm_dark", (0.012, 0.012, 0.013), rough=0.55), col("tm_alloy", (0.42, 0.43, 0.44), rough=0.3, metal=1.0)
    k, top = Kit(), 0.185

    def belt(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        nt.nodes["Mapping"].name = "belt"
        sep, mod, lt = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
        mod.operation, mod.inputs[1].default_value, lt.operation, lt.inputs[1].default_value = "FLOORED_MODULO", 1.45, "LESS_THAN", 0.045
        nt.links.new(v, sep.inputs[0])
        nt.links.new(sep.outputs["Y"], mod.inputs[0])
        nt.links.new(mod.outputs[0], lt.inputs[0])
        noise = R._noise(nt, v, 240, 3, 0.7)
        nt.links.new(R._ramp(nt, lt.outputs[0], [(0.0, (0.016, 0.016, 0.018)), (1.0, (0.38, 0.37, 0.35))]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.62
        R._bump(nt, p, noise, 0.6, 0.0015)
        return m
    strip = mat(f"belt_{name}", belt)
    k.box((0.52, 1.56, 0.006), (0, 0, top - 0.003), strip)
    k.box((0.50, 1.50, 0.05), (0, 0, top - 0.035), dark, 0.01)
    for s in (-1, 1):
        k.box((0.105, 1.66, 0.05), (s * 0.318, 0, top - 0.008), al, 0.012).box((0.070, 1.50, 0.004), (s * 0.318, 0.02, top + 0.019), dark, 0.001)
        k.box((0.08, 1.70, 0.09), (s * 0.33, 0, top - 0.10), fr, 0.02).box((0.10, 0.12, 0.06), (s * 0.33, 0.76, 0.03), dark, 0.01)
        k.tube([(s * 0.345, -0.70, top - 0.05), (s * 0.360, -0.80, 0.75), (s * 0.350, -0.84, 1.18)], 0.032, fr, n=12, res=5)
        k.tube([(s * 0.350, -0.82, 1.06), (s * 0.355, -0.62, 1.04), (s * 0.355, -0.34, 1.00)], 0.020, dark, n=10, res=4)
    k.lathe([(0.045, -0.27), (0.045, 0.27)], dark, (0, 0.79, top - 0.045), "X", 20)
    k.box((0.76, 0.42, 0.13), (0, -0.92, top - 0.045), fr, 0.05).box((0.68, 0.34, 0.02), (0, -0.92, top + 0.022), dark, 0.008)
    k.box((0.80, 0.10, 0.10), (0, -0.85, 1.135), fr, 0.03, (-0.38, 0, 0)).box((0.72, 0.20, 0.05), (0, -0.80, 1.08), dark, 0.02)
    turn = Matrix.Translation((0, -0.842, 1.345)) @ Matrix.Rotation(-0.20, 4, "X")      # màn 22 inch: đường chạy ven biển, thanh số liệu trơn
    k.box((0.56, 0.030, 0.345), (0, 0, 0), fr, 0.012, mx=turn).box((0.548, 0.003, 0.333), (0, 0.0155, 0), col("tm_glass", (0.004, 0.005, 0.006), rough=0.05, coat=1.0), 0.001, mx=turn).box((0.10, 0.05, 0.16), (0, -0.03, -0.14), fr, 0.02, mx=turn)
    sky, hills_, road = col("tm_sky", (0.16, 0.42, 0.62), glow=1.5), col("tm_hill", (0.03, 0.17, 0.11), glow=1.2), col("tm_road", (0.34, 0.30, 0.25), glow=1.2)
    k.box((0.52, 0.0006, 0.305), (0, 0.0172, 0), sky, mx=turn).grid([[(0.26 - 0.52 * u, 0.0178, z) for z in (-0.1525, -0.03 + 0.045 * math.sin(u * 7) + 0.02 * math.sin(u * 17))] for u in np.linspace(0, 1, 40)], hills_, mx=turn)
    k.add([(-0.17, 0.0183, -0.1525), (0.17, 0.0183, -0.1525), (0.012, 0.0183, -0.028), (-0.012, 0.0183, -0.028)], [(0, 1, 2, 3)], road, False, turn)
    for i in range(4):
        k.box((0.085, 0.0006, 0.034), (0.185 - 0.123 * i, 0.0188, 0.122), col("tm_card", (0.02, 0.035, 0.045), glow=0.4), mx=turn).box((0.045, 0.0006, 0.010), (0.185 - 0.123 * i, 0.0193, 0.122), col("tm_screen", (0.75, 0.95, 0.90), glow=2.0), mx=turn)
    k.box((0.30, 0.05, 0.012), (0, -0.755, 1.112), dark, 0.004)
    k.box((0.05, 0.03, 0.03), (0, -0.80, 1.115), col("tm_stop", (0.6, 0.02, 0.01), rough=0.35, glow=0.6), 0.008)
    body = k.ob(f"{name}_body", root)
    move = strip.node_tree.nodes["belt"].inputs["Location"]

    def run(S, dist):
        S.value(move, "default_value", lambda g: -(dist(g) % 145.0), 1)
    return NS(root=root, body=body, top=top, run=run, belt=strip)


def rope(S, fn, r=0.016, color=(0.42, 0.29, 0.15), name="rope", strands=True):
    """Dây: fn(g) → danh sách điểm (số điểm không đổi). Mỗi điểm được khoá theo khung."""
    m = mat(f"rope{color}", lambda n: _twine(n, color) if strands else R.solid(n, color, rough=0.8))
    first = fn(S.film[0])
    ob = R.tube(name, [tuple(p) for p in first], r, m, res=4, bevel=3)
    ob.data.use_fill_caps = True
    sp = ob.data.splines[0]
    for g, f in zip(S.film, S.frames):
        for i, p in enumerate(fn(g)):
            sp.points[i].co = (*p, 1)
            sp.points[i].keyframe_insert("co", frame=f)
    return ob


def _twine(n, color):
    m, nt, p = R._nodes(n)
    tc, mp, wv = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping"), nt.nodes.new("ShaderNodeTexWave")
    nt.links.new(tc.outputs["UV"], mp.inputs[0])
    mp.inputs["Scale"].default_value, mp.inputs["Rotation"].default_value = (60, 1.0, 1), (0, 0, 0.0)
    wv.bands_direction, wv.inputs["Scale"].default_value = "DIAGONAL", 1.0
    nt.links.new(mp.outputs[0], wv.inputs["Vector"])
    nt.links.new(R._ramp(nt, wv.outputs["Fac"], [(0.0, tuple(c * 0.35 for c in color)), (0.6, color)]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.9
    R._bump(nt, p, wv.outputs["Fac"], 0.9, 0.004)
    return m


def shot(name="shot"):
    """Quả tạ đẩy 7.26 kg, bán kính 6 cm. Gốc: tâm."""
    iron = grain("cast_iron", (0.022, 0.021, 0.021), (0.12, 0.115, 0.11), scale=60, bump=0.5, dist=0.0015, rough=0.5, metal=0.75)
    root = empty(name)
    return NS(root=root, body=Kit().ball((0, 0, 0), 0.0605, iron, 48).ob(f"{name}_body", root), r=0.0605)


def golf_ball(name="golf_ball", scuffed=False):
    """Bóng gôn lõm thật, bán kính 21.35 mm. Gốc: tâm."""
    import clips_sport  # noqa: PLC0415
    root = empty(name)
    ob = clips_sport._golf(0.02135, scuffed)
    ob.parent = root
    return NS(root=root, body=ob, r=0.02135)


def tee(name="tee"):
    """Chốt gôn gỗ, đỉnh cao 3 cm: tâm bóng đặt ở z = 0.0505."""
    root = empty(name)
    Kit().lathe([(0, -0.02), (0.0024, -0.018), (0.0026, 0.018), (0.0062, 0.030), (0.0056, 0.030), (0.0, 0.0265)], col("tee_wood", (0.62, 0.42, 0.22), rough=0.5), n=20).ob(f"{name}_body", root)
    return NS(root=root, top=0.0505)


def club(kind="driver", name="club"):
    """Gậy gôn dài 1.12 m. Gốc: giữa tay cầm; thân gậy theo −z, mặt gậy đánh về −y, mũi gậy hướng −x."""
    grip, st = col("grip", (0.014, 0.014, 0.015), rough=0.8), col("shaft", (0.45, 0.45, 0.46), rough=0.2, metal=1.0)
    head = col("club_head", (0.010, 0.011, 0.013), rough=0.18, coat=1.0) if kind == "driver" else col("club_iron", (0.52, 0.52, 0.53), rough=0.3, metal=1.0)
    k = Kit().lathe([(0, 0.135), (0.0145, 0.134), (0.0135, 0.10), (0.0105, -0.135), (0, -0.135)], grip, n=16).tube([(0, 0, -0.13), (0, 0, -0.97)], 0.0066, st, n=10, radii=[1, 0.66])
    if kind == "driver":
        pts = [[(-0.052 + a * math.cos(u) * 0.060, 0.030 + a * math.sin(u) * 0.052 - 0.012 * (math.sin(u) < 0) * a, -0.985 + z) for u in np.linspace(0, math.tau, 32, endpoint=False)]
               for a, z in ((0.02, 0.031), (0.5, 0.027), (0.85, 0.016), (1.0, 0.0), (1.0, -0.014), (0.88, -0.024), (0.02, -0.027))]
        k.grid(pts, head, wrap=True).box((0.082, 0.004, 0.040), (-0.052, -0.030, -0.986), st, 0.0015, (0.16, 0, 0))
    else:
        k.box((0.078, 0.010, 0.052), (-0.040, -0.006, -0.985), head, 0.003, (0.5, 0.10, 0))
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), head=Vector((-0.052, -0.032, -0.985)))


def parachute(color=(0.62, 0.10, 0.02), color2=(0.80, 0.78, 0.72), name="chute"):
    """Dù lượn chữ nhật 7 × 3 m căng gió, dây treo chụm về vai. Gốc: giữa hai vai người (vòm cách 4.6 m phía trên)."""
    a, b, line = fabric(f"chute{color}", color, 90), fabric(f"chute{color2}", color2, 90), col("chute_line", (0.65, 0.63, 0.58), rough=0.8)
    for m in (a, b):                                                               # nylon mỏng: nắng xuyên qua làm vải rực lên
        m.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.0
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*(color if m is a else color2), 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.18
        m.cycles.emission_sampling = "NONE"
    n, k = 9, Kit()

    def wing(u, v, up):
        th = u * 0.62
        c = Vector((5.4 * math.sin(th), 0, 4.75 - 5.4 * (1 - math.cos(th))))
        t = 0.34 * math.sin(math.pi * min(1, v ** 0.62)) * up + 0.03
        puff = 0.10 * abs(math.sin(math.pi * u * n / 1.0 * 0.5 + (0 if n % 2 else math.pi / 2))) * up
        return c + Vector((math.sin(th), 0, math.cos(th))) * (t + puff) + Vector((0, (v - 0.35) * 2.7 * (1 - 0.10 * u * u), 0))
    us, vs = np.linspace(-1, 1, n * 6 + 1), np.linspace(0, 1, 15)
    skin = lambda c, _i, j: a if (j // 6) % 2 == 0 else b
    for up in (1, 0):
        k.grid([[wing(u, v, up) for u in us] for v in vs], skin)
    k.grid([[wing(u, 0.0, 0) for u in us], [wing(u, 0.03, 1) for u in us]], col("chute_mouth", (0.03, 0.02, 0.02), rough=0.9))
    for u in np.linspace(-1, 1, n + 1):
        for v in (0.06, 0.38, 0.72):
            s = 1 if u > 0.01 else -1
            knot = Vector((s * 0.22, -0.05 + 0.25 * (v - 0.4), 0.75))
            k.tube([wing(u, v, 0), knot], 0.0045, line, n=4)
    for s in (-1, 1):
        for d in (-0.05, 0.06):
            k.tube([(s * 0.22, d, 0.76), (s * 0.17, d * 0.6, 0.0)], 0.012, col("webbing", (0.02, 0.02, 0.025), rough=0.8), n=6)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def stopwatch(S=None, seconds=None, name="stopwatch"):
    """Đồng hồ bấm giây kim, đường kính 6 cm. Gốc: tâm; mặt hướng −y, núm ở +z. seconds(g) → kim chỉ mấy giây."""
    ch, face, ink, red = col("sw_chrome", (0.62, 0.61, 0.58), rough=0.2, metal=1.0), col("sw_face", (0.80, 0.77, 0.69), rough=0.6), col("sw_ink", (0.02, 0.02, 0.02), rough=0.7), col("sw_red", (0.6, 0.02, 0.01), rough=0.4)
    k = Kit().lathe([(0, 0.008), (0.026, 0.008), (0.031, 0.003), (0.031, -0.004), (0.0285, -0.008), (0.0265, -0.008), (0.0262, -0.004)], ch, axis="Y", n=56).lathe([(0.0265, -0.004), (0, -0.004)], face, axis="Y", n=48)
    k.tube([(0, 0, 0.031), (0, 0, 0.039)], 0.0032, ch).lathe([(0, 0.0385), (0.0062, 0.0385), (0.0062, 0.046), (0, 0.047)], ch, n=18)
    k.tube([(0.0095 * math.cos(a), 0, 0.044 + 0.0115 * math.sin(a)) for a in np.linspace(-0.5, math.pi + 0.5, 15)], 0.0013, ch, n=6)
    for i in range(60):
        a = i * math.tau / 60
        big = i % 5 == 0
        k.box((0.0010 if big else 0.0005, 0.0003, 0.0040 if big else 0.0022), (0, 0, 0.0228), ink, 0, mx=Matrix.Rotation(a, 4, "Y") @ Matrix.Translation((0, -0.0042, 0)))
    root = empty(name)
    body = k.ob(f"{name}_body", root)
    hand = Kit().box((0.0009, 0.0004, 0.027), (0, 0, 0.0085), red).ball((0, 0, 0), 0.0016, red, 10).ob(f"{name}_hand", root, (0, -0.0050, 0))
    put(f"{name}_lens", Kit().lathe([(0.0265, -0.0078), (0.018, -0.0092), (0, -0.0098)], glass("sw_glass", (0.96, 0.97, 0.97)), axis="Y", n=40).mesh(f"{name}_lens"), root)
    if S and seconds:
        roll(S, hand, lambda g: seconds(g) * math.tau / 60, (0, -0.0050, 0), "Y")
    return NS(root=root, body=body, hand=hand)



def backpack(color=(0.42, 0.16, 0.03), name="backpack"):
    """Ba lô vải. Gốc: giữa hai quai ở lưng trên, sát lưng; thân túi nằm về +y, xuống dưới 0.38 m."""
    c, dark = fabric(f"pack{color}", color, 700), fabric("pack_dark", (0.020, 0.021, 0.024), 700)
    f = lambda w, d, h, at, m, e=4.0: [[(at[0] + w / 2 * _sq(math.cos(a), e) * r, at[1] + d / 2 * _sq(math.sin(a), e) * r, at[2] + z * h) for a in np.linspace(0, math.tau, 36, endpoint=False)]
                                       for r, z in ((0.02, -0.5), (0.86, -0.5), (0.97, -0.46), (1.0, -0.3), (1.0, 0.1), (0.95, 0.32), (0.80, 0.45), (0.5, 0.5), (0.02, 0.51))]
    k = Kit().grid(f(0.30, 0.17, 0.46, (0, 0.095, -0.16), c), c, wrap=True).grid(f(0.23, 0.08, 0.20, (0, 0.200, -0.26), dark), dark, wrap=True)
    k.tube([(x, 0.245, -0.165) for x in (-0.10, 0, 0.10)], 0.004, dark, n=6).tube([(-0.04, 0.03, 0.06), (0, 0.02, 0.105), (0.04, 0.03, 0.06)], 0.008, dark, res=5)
    for s in (-1, 1):                                                              # quai ôm qua vai xuống nách
        k.tube([(s * 0.085, 0.02, 0.045), (s * 0.095, -0.06, 0.075), (s * 0.105, -0.17, 0.0), (s * 0.115, -0.19, -0.12), (s * 0.135, -0.10, -0.26), (s * 0.12, 0.02, -0.34)], 0.017, dark, n=8, res=6)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))
