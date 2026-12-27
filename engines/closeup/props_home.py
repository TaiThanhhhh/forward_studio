"""Ô, điện thoại, cốc, sách, búa, ghế… và người đi đường ở hậu cảnh (D-057). Dùng qua `props`."""
import math
from types import SimpleNamespace as NS

import bpy
import numpy as np
import rig as R
from mathutils import Matrix, Vector
from props_kit import col, empty, fabric, fuse, glow, grain, Kit, mat, put, shared, _sq
from props_ride import roll


# ---------------------------------------------------------------- vật cầm tay
def umbrella(color=(0.36, 0.020, 0.016), r=0.52, name="umbrella"):
    """Ô mở. Gốc: tay cầm; trục ô theo +z, vòm cách tay cầm 0.62 m."""
    cloth = mat(f"silk{color}", lambda n: R.solid(n, color, rough=0.45, coat=0.3, noise=0.1, scale=500))
    ch, wood = col("tip", (0.6, 0.6, 0.6), rough=0.2, metal=1.0), grain("wood_handle", (0.10, 0.035, 0.014), (0.26, 0.11, 0.045), scale=30, axis=(4, 4, 0.6), bump=0.05, rough=0.35, coat=0.4)
    dome = lambda q, a: (r * q * (1 - 0.05 * q * (0.5 - 0.5 * math.cos(8 * a))) * math.cos(a), r * q * (1 - 0.05 * q * (0.5 - 0.5 * math.cos(8 * a))) * math.sin(a),
                         0.66 + r * (0.12 - 0.62 * q ** 2.1 + 0.14 * (0.5 - 0.5 * math.cos(8 * a)) * q ** 3))
    k = Kit().grid([[dome(q, a) for a in np.linspace(0, math.tau, 96, endpoint=False)] for q in np.linspace(0.001, 1, 18)], cloth, wrap=True)
    k.tube([(0, 0, -0.05), (0, 0, 0.78)], 0.0055, ch).tube([(0, 0, 0.09), (0, 0, -0.10), (0, 0.018, -0.145), (0, 0.055, -0.145), (0, 0.07, -0.11)], 0.0125, wood, n=12, res=5)
    for j in range(8):
        a = j * math.pi / 4
        k.tube([Vector(dome(q, a)) - Vector((0, 0, 0.006)) for q in np.linspace(0.03, 1.0, 10)], 0.0022, ch, n=5)
        k.tube([(0, 0, 0.42), Vector(dome(0.52, a)) - Vector((0, 0, 0.008))], 0.0020, ch, n=5).ball(dome(1.0, a), 0.007, ch, 8)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def phone(on=True, name="phone"):
    """Điện thoại 7.2 × 15 cm. Gốc: tâm máy; màn hình hướng −y. .lit = các vật liệu sáng: S.value(glow(m), "default_value", fn) để tắt, bật."""
    k, al, face = Kit(), col("ph_frame", (0.20, 0.21, 0.23), rough=0.25, metal=1.0), col("ph_glass", (0.004, 0.004, 0.005), rough=0.05, coat=1.0)
    e = 1.0 if on else 0.0
    wall, white, warm = (mat(f"{n}_{name}", lambda q, c=c, g=g: R.solid(q, (0.004, 0.004, 0.005), glow=g, rough=0.1)) for n, c, g in (("ph_wall", (0.05, 0.16, 0.34), 1.6), ("ph_white", (0.85, 0.92, 1.0), 3.0), ("ph_warm", (1.0, 0.42, 0.10), 2.4)))
    for m, c in ((wall, (0.04, 0.15, 0.34)), (white, (0.85, 0.92, 1.0)), (warm, (1.0, 0.42, 0.10))):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*c, 1)
        glow(m).default_value *= e
        m.cycles.emission_sampling = "NONE"
    k.box((0.0720, 0.0080, 0.1500), (0, 0, 0), al, 0.0035).box((0.0690, 0.0010, 0.1470), (0, -0.0040, 0), face, 0.0004).box((0.0655, 0.0004, 0.1420), (0, -0.0047, 0), wall)
    k.box((0.030, 0.0003, 0.011), (0, -0.0051, 0.048), white)
    for i in range(3):
        k.box((0.056, 0.0003, 0.015), (0, -0.0051, 0.018 - 0.020 * i), white if i else warm)
    k.box((0.020, 0.0020, 0.024), (0.022, 0.0045, 0.058), al, 0.0008)
    for z in (0.051, 0.065):
        k.lathe([(0.0045, 0), (0.0045, 0.0015), (0, 0.0015)], face, (0.022, 0.0052, z), "Y", 14)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), lit=(wall, white, warm), screen=wall)


def steam(S, at=(0, 0, 0), h=0.30, r=0.05, parent=None, strength=0.5, name="steam"):
    """Hơi nóng bốc lên: ba tấm mỏng vân khói trong suốt, trôi theo khung phim."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, tr, df = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission"))
        df.inputs[0].default_value, df.inputs[1].default_value = (0.9, 0.93, 1.0, 1), 0.55
        v = R._coords(nt, (1 / r * 0.55, 1 / r * 0.55, 1 / h * 1.1))
        nt.nodes["Mapping"].name = "drift"
        smoke = R._noise(nt, v, 1.6, 4, 0.55)
        uv = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv.outputs["Generated"], sep.inputs[0])

        def op(kind, a, b):
            q = nt.nodes.new("ShaderNodeMath")
            q.operation = kind
            for i, w in enumerate((a, b)):
                if isinstance(w, (int, float)):
                    q.inputs[i].default_value = w
                else:
                    nt.links.new(w, q.inputs[i])
            return q.outputs[0]
        edge = op("MULTIPLY", op("MULTIPLY", sep.outputs["X"], op("SUBTRACT", 1.0, sep.outputs["X"])), 4.0)
        fade = op("MULTIPLY", op("POWER", op("SUBTRACT", 1.0, sep.outputs["Z"]), 1.3), op("MINIMUM", op("MULTIPLY", sep.outputs["Z"], 8.0), 1.0))
        dens = op("MULTIPLY", op("MAXIMUM", op("SUBTRACT", smoke, 0.44), 0.0), 5.0)
        nt.links.new(op("MINIMUM", op("MULTIPLY", op("MULTIPLY", dens, op("POWER", edge, 1.5)), op("MULTIPLY", fade, strength)), 0.85), mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(df.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    m = mat(name, make)
    k = Kit()
    for i in range(2):
        a = i * math.pi / 2 + 0.6
        k.grid([[(u * r * (1 + 0.8 * w) * math.cos(a), u * r * (1 + 0.8 * w) * math.sin(a), w * h) for u in (-1, 1)] for w in np.linspace(0, 1, 5)], m)
    ob = k.ob(name, parent, at)
    ob.visible_shadow = ob.visible_diffuse = False
    S.value(m.node_tree.nodes["drift"].inputs["Location"], "default_value", lambda g: -g / 30 * 0.42, 2)
    return ob


def cup(S=None, color=(0.62, 0.24, 0.10), hot=True, name="cup"):
    """Cốc cà phê sứ cao 9 cm. Gốc: đáy cốc; quai hướng −x (tay phải cầm). hot + S: có hơi nóng."""
    por, cof = mat(f"mug{color}", lambda n: R.solid(n, color, rough=0.28, coat=0.7)), col("coffee", (0.045, 0.016, 0.006), rough=0.08, coat=1.0)
    k = Kit().lathe([(0, 0.0), (0.030, 0.0), (0.034, 0.004), (0.039, 0.045), (0.041, 0.088), (0.040, 0.091), (0.0375, 0.089), (0.036, 0.045), (0.031, 0.008), (0, 0.007)], por, n=40).lathe([(0.0372, 0.076), (0, 0.076)], cof, n=32)
    k.tube([(-0.038, 0, 0.072), (-0.062, 0, 0.074), (-0.069, 0, 0.048), (-0.058, 0, 0.024), (-0.036, 0, 0.022)], 0.0052, por, n=10, res=5)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root), steam=steam(S, (0, 0, 0.080), parent=root, name=f"steam_{name}") if S and hot else None)


def book(color=(0.20, 0.035, 0.022), name="book"):
    """Sách bìa cứng 15 × 22 × 3 cm. Gốc: tâm, nằm ngửa (bìa trước hướng +z), gáy ở −x."""
    m, pg = mat(f"cover{color}", lambda n: R.solid(n, color, rough=0.55, noise=0.3, scale=600)), grain("pages", (0.42, 0.36, 0.27), (0.78, 0.72, 0.60), scale=40, axis=(0.2, 0.2, 60), bump=0.2, dist=0.0008, rough=0.9)
    k = Kit().box((0.142, 0.210, 0.024), (0.002, 0, 0), pg, 0.001)
    for s in (-1, 1):
        k.box((0.150, 0.220, 0.0026), (0, 0, s * 0.0135), m, 0.0008)
    k.tube([(-0.075, y, z) for y, z in ((-0.110, 0), (0.110, 0))], 0.0148, m, n=16)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


def paper(name="paper", curl=0.012):
    """Tờ giấy A5 hơi cong mép. Gốc: tâm, nằm ngang."""
    n = 24
    g = [[((i / n - 0.5) * 0.148, (j / n - 0.5) * 0.210, curl * ((i / n - 0.5) * 2) ** 2 * (0.4 + 0.6 * j / n) + curl * 0.6 * (max(0, j / n - 0.7) / 0.3) ** 2) for i in range(n + 1)] for j in range(n + 1)]
    ob = Kit().grid(g, col("sheet", (0.86, 0.84, 0.78), rough=0.8)).ob(f"{name}_body")
    ob.parent = root = empty(name)
    return NS(root=root, body=ob)



def feather(name="feather", length=0.24):
    """Lông vũ trắng. Gốc: giữa lông, dọc theo x (gốc lông ở −x), mặt phẳng nằm ngang."""
    import clips_things  # noqa: PLC0415
    me = shared("feather", lambda _n: fuse(clips_things._feather(130), "feather", Matrix.Scale(length / 2.3, 4) @ Matrix.Translation((0, 0, -0.10))))
    root = empty(name)
    return NS(root=root, body=put(f"{name}_body", me, root))


# ---------------------------------------------------------------- đồ đặt trên sàn
def office_chair(color=(0.05, 0.07, 0.085), name="chair"):
    """Ghế văn phòng. Gốc: sàn. .seat = phần xoay quanh z (mặt ngồi cao 0.47 m, người ngồi mặt về −y)."""
    cloth, dark, al = fabric(f"mesh{color}", color, 900), col("ch_plastic", (0.014, 0.014, 0.015), rough=0.45), col("ch_alloy", (0.5, 0.5, 0.51), rough=0.25, metal=1.0)
    root, k = empty(name), Kit()
    for i in range(5):
        a = i * math.tau / 5 + 0.3
        c, s = math.cos(a), math.sin(a)
        k.tube([(0.03 * c, 0.03 * s, 0.115), (0.16 * c, 0.16 * s, 0.105), (0.30 * c, 0.30 * s, 0.075)], 0.021, al, n=8, radii=[1.3, 1.0, 0.7])
        for q in (-1, 1):
            k.lathe([(0, -0.010), (0.026, -0.010), (0.029, 0), (0.026, 0.010), (0, 0.010)], dark, (0.30 * c - q * 0.016 * s, 0.30 * s + q * 0.016 * c, 0.029), "Y", 16, None)
    k.tube([(0, 0, 0.10), (0, 0, 0.26)], 0.028, dark, n=14).tube([(0, 0, 0.25), (0, 0, 0.41)], 0.015, al, n=12)
    k.ob(f"{name}_base", root)
    seat, k = empty(f"{name}_seat", parent=root), Kit()
    pad = [[(0.25 * a * (1 - 0.18 * b ** 4), 0.235 * b, 0.470 - 0.055 * max(0, abs(a) ** 6, abs(b) ** 6) - 0.012 * (1 - a * a) - 0.03 * max(0, -b - 0.6)) for a in np.linspace(-1, 1, 17)] for b in np.linspace(-1, 1, 17)]
    k.grid(pad, cloth).box((0.47, 0.45, 0.03), (0, 0, 0.405), dark, 0.014).box((0.22, 0.24, 0.04), (0, 0.02, 0.385), dark, 0.01)
    back = [[(0.225 * a * (1 - 0.20 * b ** 4), 0.245 + 0.075 * b * 0.6 + 0.050 * (1 - (1 - a * a)) * -1 + 0.03 * math.cos(b * 2.0), 0.80 + 0.30 * b) for a in np.linspace(-1, 1, 15)] for b in np.linspace(-1, 1, 17)]
    k.grid(back, cloth).tube([(p[0], p[1] + 0.006, p[2]) for p in [*back[0], *[r[-1] for r in back[1:]], *back[-1][::-1][1:], *[r[0] for r in back[::-1][1:]]]], 0.013, dark, n=8)
    k.tube([(0, 0.05, 0.385), (0, 0.27, 0.40), (0, 0.325, 0.55), (0, 0.300, 0.80)], 0.022, dark, n=10, res=5)
    for s in (-1, 1):
        k.tube([(s * 0.20, 0.03, 0.40), (s * 0.29, 0.03, 0.43), (s * 0.295, 0.05, 0.64)], 0.015, dark, n=8, res=5).box((0.075, 0.26, 0.030), (s * 0.292, 0.0, 0.660), dark, 0.013)
    body = k.ob(f"{name}_top", seat)
    return NS(root=root, seat=seat, body=body)


def bench_mesh(color=(0.16, 0.07, 0.03)):
    def make(n):
        wood, iron = grain("bench_wood", tuple(c * 0.45 for c in color), color, scale=16, axis=(0.6, 9, 9), bump=0.15, rough=0.5, coat=0.15), col("bench_iron", (0.016, 0.018, 0.018), rough=0.45, metal=0.6)
        k = Kit()
        for i in range(5):
            k.box((1.6, 0.075, 0.034), (0, -0.20 + 0.092 * i, 0.445 - 0.004 * i), wood, 0.007)
        for i in range(4):
            k.box((1.6, 0.030, 0.080), (0, 0.232 + 0.030 * i, 0.545 + 0.100 * i), wood, 0.007, (-0.28, 0, 0))
        for s in (-1, 1):
            x = s * 0.68
            k.tube([(x, -0.24, 0.0), (x, -0.22, 0.22), (x, -0.22, 0.42), (x, 0.17, 0.41), (x, 0.24, 0.52), (x, 0.355, 0.90)], 0.018, iron, n=8, res=4).tube([(x, 0.17, 0.41), (x, 0.20, 0.20), (x, 0.28, 0.0)], 0.018, iron, n=8, res=3)
            k.tube([(x, 0.26, 0.60), (x, 0.0, 0.66), (x, -0.21, 0.64), (x, -0.23, 0.55), (x, -0.22, 0.42)], 0.014, iron, n=8, res=4)
        return k.mesh(n)
    return shared("bench", make)


def bench(name="bench"):
    """Ghế công viên dài 1.6 m. Gốc: sàn, giữa ghế; người ngồi mặt về −y, mặt ngồi cao 0.46 m."""
    root = empty(name)
    return NS(root=root, body=put(f"{name}_body", bench_mesh(), root), seat=0.46)


def handrail(length=1.2, name="handrail"):
    """Tay vịn thang máy bằng thép. Gốc: giữa thanh; thanh theo x, chân gắn vào tường ở phía +y (cách 6 cm)."""
    st, k = col("rail_steel", (0.55, 0.55, 0.55), rough=0.22, metal=1.0), Kit()
    k.tube([(-length / 2, 0, 0), (length / 2, 0, 0)], 0.019, st, n=16)
    for s in (-1, 1):
        x = s * (length / 2 - 0.10)
        k.tube([(x, 0, -0.012), (x, 0.03, -0.035), (x, 0.06, -0.035)], 0.009, st, n=8, res=4).lathe([(0.026, 0.054), (0.026, 0.060), (0, 0.060)], st, (x, 0, -0.035), "Y", 18)
        k.ball((s * length / 2, 0, 0), 0.019, st, 14)
    root = empty(name)
    return NS(root=root, body=k.ob(f"{name}_body", root))


# ---------------------------------------------------------------- người ở xa
def bystander(S, path, gait="walk", shirt=(0.30, 0.10, 0.06), pants=(0.04, 0.05, 0.08), skin=(0.42, 0.23, 0.15), hair=(0.03, 0.018, 0.010), seed=0, size=1.0, name="passer"):
    """Người đi (walk), chạy (run) hoặc đứng (stand) ở hậu cảnh. path(g) → (x, y, hướng độ, quãng đường m). Chỉ dùng xa ống kính ≥ 8 m."""
    a, b, c, h, sh = fabric(f"ps{shirt}", shirt), fabric(f"pp{pants}", pants), col(f"pk{skin}", skin, rough=0.5), col(f"ph{hair}", hair, rough=0.7), col("pshoe", (0.55, 0.53, 0.50), rough=0.7)
    root = empty(name)
    k = Kit().ball((0, -0.01, 1.60), 0.105, c, 14, (0.78, 0.92, 1.18)).ball((0, 0.018, 1.635), 0.108, h, 14, (0.84, 0.92, 1.05)).tube([(0, 0.01, 1.40), (0, 0, 1.52)], 0.050, c)
    k.grid([[(w * _sq(math.cos(q), 2.6), d * _sq(math.sin(q), 2.4) + y, z) for q in np.linspace(0, math.tau, 18, endpoint=False)]
            for w, d, y, z in ((0.02, 0.02, 0, 0.84), (0.155, 0.10, 0.005, 0.86), (0.160, 0.110, 0.005, 0.95), (0.140, 0.100, 0, 1.08), (0.165, 0.115, 0, 1.25), (0.185, 0.105, 0.005, 1.37), (0.12, 0.075, 0.01, 1.445), (0.045, 0.045, 0.01, 1.47))],
           lambda q, _i, _j: b if q[2] < 0.93 else a, wrap=True)
    k.ob(f"{name}_torso", root)
    limb = []
    for s in (-1, 1):
        th, kn = empty(f"{name}_hip", (s * 0.085, 0, 0.90), root), empty(f"{name}_knee", (0, 0, -0.43))
        kn.parent = th
        Kit().tube([(0, 0, 0.04), (0, -0.005, -0.20), (0, 0, -0.43)], 0.075, b, n=10, radii=[1.1, 0.95, 0.72], res=3).ob(f"{name}_thigh", th)
        Kit().tube([(0, 0, 0.02), (0, 0.012, -0.14), (0, 0, -0.40)], 0.055, b, n=10, radii=[1.0, 1.0, 0.72], res=3).ball((0, -0.055, -0.435), 0.050, sh, 10, (0.85, 2.4, 0.75)).ob(f"{name}_shin", kn)
        ar, el = empty(f"{name}_arm", (s * 0.205, 0.005, 1.385), root), empty(f"{name}_elbow", (s * 0.02, 0, -0.27))
        el.parent = ar
        Kit().tube([(0, 0, 0.02), (s * 0.01, 0, -0.13), (s * 0.02, 0, -0.27)], 0.047, a, n=8, radii=[1.1, 0.95, 0.8]).ob(f"{name}_upper", ar)
        Kit().tube([(0, 0, 0.01), (0, 0, -0.22)], 0.036, c, n=8, radii=[1, 0.75]).ball((0, -0.005, -0.27), 0.040, c, 8, (0.6, 0.9, 1.3)).ob(f"{name}_fore", el)
        limb.append((s, th, kn, ar, el))
    run, off = gait == "run", (seed * 0.37) % 1.0
    stride = 2.3 if run else 1.35
    amp = {"walk": (0.42, 0.55, 0.35, 0.35), "run": (0.75, 1.45, 0.75, 1.5), "stand": (0.0, 0.03, 0.05, 0.25)}[gait]
    rows = {g: path(g) for g in S.film}
    ph = lambda g: math.tau * (rows[g][3] / stride + off)
    S.move(root, lambda g: Matrix.Translation((rows[g][0], rows[g][1], (0.045 if run else 0.018) * abs(math.sin(ph(g))) - (0.03 if run else 0.0))) @ Matrix.Rotation(math.radians(rows[g][2]), 4, "Z")
           @ Matrix.Rotation(0.12 if run else 0.0, 4, "X") @ Matrix.Scale(size, 4), scale=True)
    for s, th, kn, ar, el in limb:
        w = lambda g, s=s: ph(g) + (0 if s > 0 else math.pi)
        sway = lambda g, s=s: 0.05 * math.sin(g / 30 * 0.9 + s + seed) if gait == "stand" else 0.0
        roll(S, th, lambda g, w=w: -amp[0] * math.sin(w(g)) - (0.12 if run else 0.0), th.location.copy())
        roll(S, kn, lambda g, w=w: amp[1] * max(0.0, math.cos(w(g) - 0.35)) ** 1.3 + 0.06, kn.location.copy())
        roll(S, ar, lambda g, w=w, sway=sway: amp[2] * math.sin(w(g)) + sway(g), ar.location.copy())
        roll(S, el, lambda _g: -amp[3], el.location.copy())
    return NS(root=root)
