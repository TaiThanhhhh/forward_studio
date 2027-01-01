"""D-057 — phim downhill, trong cơ đùi: thớ cơ như dây chão dựng đứng bị kéo dài trong lúc đang ghì (C11), chuỗi mắt xích trượt vào nhau và một mắt bị kéo tuột (C12), tín hiệu rỉ ra chạm đầu dây thần kinh (C13), mắt xích mới (C14), chuỗi dài hơn chia nhau sức kéo (C15).

Trục z = dọc cơ (cơ đùi chạy dọc chân), đơn vị phóng đại: một mắt xích dài U = 0,30 m. Sợi nhỏ KHÔNG giãn: chỉ trượt so với nhau."""
import math

import body_kit as BK
import bpy
import inner
import neuro_kit as NK
import numpy as np
import props as Q
import rig as R
from downhill_kit import FPS, HOT, TAU, Kit, along, bump, ramp, st
from inside import Nodes
from mathutils import Matrix, Vector
from places_kit import fbm

U = 0.30


# ================================================================ không gian trong cơ
def deep(S, glow_=1.0, far=60.0):
    """Không khí ấm trong cơ: ánh sáng lọt qua da từ phía trên, xa dần tan vào màu nâu đỏ, không có khoảng đen trống."""
    Q.tag(S.name)                                                                  # vật liệu của sân khấu này mang tên riêng: sương không lây sang cảnh khác
    S.inside, S.far, S.hand = True, far, 0.45
    S.sky((0.030, 0.0085, 0.0045), 1.0 * glow_)


def fog(name, dist0, depth, color=(0.085, 0.020, 0.010)):
    """Nhúng một vật liệu vào sương ấm theo khoảng cách tới máy."""
    m = bpy.data.materials.get(name) if isinstance(name, str) else name
    nt = m.node_tree
    if "airfog" in nt.nodes:
        return m
    n = Nodes(nt)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
    old = out.inputs["Surface"].links[0].from_socket
    cam, em, mix = nt.nodes.new("ShaderNodeCameraData"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
    mix.name = "airfog"
    em.inputs[0].default_value = (*color, 1)
    k = n.op("SUBTRACT", 1.0, n.op("POWER", 2.718, n.op("MULTIPLY", n.op("MAXIMUM", n.op("SUBTRACT", cam.outputs["View Distance"], dist0), 0.0), -1.0 / depth)))
    nt.links.new(n.op("MULTIPLY", k, 0.97), mix.inputs[0])
    nt.links.new(old, mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


def specks(S, n, box, at=(0, 0, 0), r=(0.0006, 0.0020), seed=4, drift=0.010, color=(0.95, 0.66, 0.46)):
    rnd = R.rng(seed)
    m = Q.mat("specks", lambda k: R.solid(k, color, rough=0.3, glow=0.35))
    ob = R.dots("specks", [(Vector(at) + Vector([rnd.uniform(-b, b) for b in box]), rnd.uniform(*r)) for _ in range(n)], m)
    S.move(ob, lambda g: Vector((drift * math.sin(g / 47), 0.6 * drift * math.sin(g / 31 + 1), drift * 0.02 * (g % 900))))
    return ob


# ================================================================ C11: thớ cơ như dây chão
def rope_mat(S, name, level, dark=(0.17, 0.014, 0.012), light=(0.52, 0.085, 0.055), pitch=0.017, flow=0.0, power=1.0):
    """Thớ cơ có vân ngang; level(g) = mức đang ghì: vân sáng cam từ trong ra. flow = vân sáng dồn từ hai đầu vào giữa (cơ vẫn đang kéo)."""
    m, nt, p = R._nodes(Q.tagged(name))
    n = Nodes(nt)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "fib"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(at.outputs["Vector"], sep.inputs[0])
    z = sep.outputs[0]
    fine, big = R._noise(nt, at.outputs["Vector"], 95, 4, 0.6), R._noise(nt, at.outputs["Vector"], 9, 3, 0.55)
    ph = n.op("ADD", n.op("DIVIDE", z, pitch), n.op("MULTIPLY", big, 0.34))
    band = n.op("ADD", 0.5, n.op("MULTIPLY", n.op("SINE", n.op("MULTIPLY", ph, TAU)), 0.5))
    tone = n.op("ADD", n.op("MULTIPLY", band, 0.24), n.op("ADD", n.op("MULTIPLY", fine, 0.40), n.op("MULTIPLY", big, 0.40)))
    nt.links.new(R._ramp(nt, tone, [(0.24, dark), (0.52, tuple((a + b) / 2 for a, b in zip(dark, light, strict=True))), (0.82, light)]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.42, 0.55, 0.18
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.30, 0.012, (1.0, 0.28, 0.14)
    R._bump(nt, p, n.op("ADD", band, n.op("MULTIPLY", fine, 0.7)), 0.55, 0.0018)
    lv, ck = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
    S.value(lv.outputs[0], "default_value", level)
    S.value(ck.outputs[0], "default_value", lambda g: g / FPS)
    e = n.op("MULTIPLY", n.op("POWER", band, 1.6), n.op("ADD", 0.35, n.op("MULTIPLY", big, 1.1)))
    if flow:
        w = n.op("SINE", n.op("MULTIPLY", n.op("ADD", n.op("DIVIDE", n.op("ABSOLUTE", z), 0.30), n.op("MULTIPLY", ck.outputs[0], flow)), TAU))
        e = n.op("MULTIPLY", e, n.op("ADD", 0.45, n.op("MULTIPLY", n.op("POWER", n.op("ADD", 0.5, n.op("MULTIPLY", w, 0.5)), 3.0), 1.5)))
    p.inputs["Emission Color"].default_value = (*HOT, 1)
    nt.links.new(n.op("MULTIPLY", n.op("MULTIPLY", e, lv.outputs[0]), power), p.inputs["Emission Strength"])
    return m


def rope(name, at, r, half, mat, seed, *, ends=0.0, ring=84, rows=220, wind=0.8):
    """Một thớ dựng đứng, mặt cắt nổi từng sợi con như dây chão, hơi xoắn và cong. ends > 0 = hai đầu thon thành gân. Gốc ở giữa thớ nên S.move co giãn được theo z."""
    rnd = R.rng(seed)
    a0, n = rnd.uniform(0, 6), rnd.randint(11, 14)
    z, a = np.linspace(-half, half, rows)[:, None], np.linspace(0, TAU, ring, endpoint=False)[None]
    lobe = 0.90 + 0.125 * np.abs(np.sin(n / 2 * (a + wind * z) + a0)) ** 0.75 + 0.03 * np.sin(3 * a + 4 * z + a0)
    thin = np.ones_like(z)
    if ends:
        thin = 0.30 + 0.70 * np.clip((half - np.abs(z)) / ends, 0, 1) ** 0.6
    rad = r * lobe * thin
    cx, cy = 0.10 * r * np.sin(2.3 * z + a0), 0.10 * r * np.cos(1.7 * z + 2 * a0)
    v = np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a), np.broadcast_to(z, rad.shape)], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(ring), indexing="ij")
    f = np.stack([i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j], -1).reshape(-1, 4)
    ob = R.mesh_from(name, v, f.tolist(), mat)
    fib = np.stack([np.broadcast_to(z, rad.shape), rad * np.cos(a) * 3 + seed, rad * np.sin(a) * 3], -1).reshape(-1, 3)
    ob.data.attributes.new("fib", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", fib.astype(np.float32).ravel())
    ob.location = at
    return ob


def lattice(step, rings, skip=()):
    """Tâm các thớ xếp tổ ong quanh gốc."""
    out = []
    for i in range(-rings, rings + 1):
        for j in range(-rings, rings + 1):
            p = (step * (i + j / 2), step * j * 0.866)
            if (i, j) not in skip and math.hypot(*p) <= step * (rings + 0.1):
                out.append(p)
    return out


def sheath(seed=3, n=70, r=(0.10, 0.45), z=(-1.6, 1.6), vessels=3, arc=(0, 6.28)):
    """Mô liên kết: sợi trắng mảnh giăng giữa các thớ, mao mạch đỏ uốn quanh."""
    rnd = R.rng(seed)
    web, cap = R.flesh(Q.tagged("webbing"), (0.55, 0.36, 0.26), (0.92, 0.74, 0.58), scale=60, bump=0.2, dist=0.001, sss_scale=0.006, wet=0.6), R.flesh(Q.tagged("capil"), (0.38, 0.012, 0.012), (0.70, 0.05, 0.035), scale=40, bump=0.2, dist=0.002, sss_scale=0.01, wet=0.9)
    k = Kit()
    for _ in range(n):
        a, d, zz, b = rnd.uniform(*arc), rnd.uniform(*r), rnd.uniform(*z), rnd.uniform(0.5, 1.4) * (0.4 if arc[0] else 1)
        p = [Vector((d * math.cos(a + b * u), d * math.sin(a + b * u), zz + 0.22 * u * rnd.choice((-1, 1)) + 0.02 * math.sin(5 * u))) for u in np.linspace(0, 1, 7)]
        k.tube(p, rnd.uniform(0.0006, 0.0014), web, n=5, res=3)
    for i in range(vessels):
        a0 = 2.1 * i + 0.6
        k.tube([(0.150 * math.cos(a0 + 0.5 * math.sin(2 * q)), 0.150 * math.sin(a0 + 0.5 * math.sin(2 * q)), q) for q in np.linspace(z[0], z[1], 34)], 0.0068, cap, n=12, res=3)
    return k.ob("sheath")


def ghim(S):
    """Lịch sức kéo của C11: "step" giật, "pull" ghì sáng, "being stretched" bị kéo dài."""
    step, pull, being, end = S.f("C11", "step"), S.f("C11", "pull"), S.f("C11", "they're"), S.f("C11", 1.0)
    level = lambda g: 0.10 * ramp(g, step, step + 5) + 0.90 * ramp(g, pull, pull + 9)
    stretch = lambda g: 1.0 + 0.30 * ramp(g, being, end - 4)
    jolt = lambda g: math.exp(-max(0.0, g - step) / 11) * math.sin((g - step) * 1.15) if g > step else 0.0
    hum = lambda g: ramp(g, being, being + 14) * math.sin(g * 2.6)
    return level, stretch, jolt, hum


def _bundle(S, name, level, stretch, jolt, hum, *, half=1.9, r=0.185):
    """Bó sợi cơ có vân đứng dọc đùi. stretch(g) 0..1: đầu dưới bị gối gập kéo xuống, sợi dài ra 30% và thon lại, vân thưa ra."""
    hero, mate = NK.fibre_mat(S, f"{name}_hero", pitch=0.042, pull=lambda g: 0.9 * level(g)), NK.fibre_mat(S, f"{name}_mate", pitch=0.042, pull=lambda g: 0.45 * level(g), dark=(0.16, 0.014, 0.012), light=(0.45, 0.110, 0.075))
    spots = [(0.0, 0.0), (-0.375, 0.09), (0.380, 0.07), (-0.19, 0.34), (0.20, 0.36), (-0.57, 0.40), (0.59, 0.42), (0.0, 0.68), (-0.40, 0.72), (0.41, 0.74), (-0.80, 0.70), (0.82, 0.74)]
    for i, (x, y) in enumerate(spots):
        root = Q.empty(Q.tagged(f"{name}_r{i}"))
        for ob in NK.fibre(S, f"{name}{i}", (x, y, 0), r, hero if i == 0 else mate, half=half, squeeze=stretch, short=-0.30, seed=60 + i, nuclei=9 if i < 5 else 3, ring=56 if i < 5 else 36):
            ob.parent = root
        a, ph = i * 2.4, (i * 0.37) % 1.6
        S.move(root, lambda g, a=a, ph=ph, i=i: Vector((0.010 * math.cos(a) * jolt(g - ph) + 0.003 * hum(g + i), 0.010 * math.sin(a) * jolt(g - ph), -0.035 * jolt(g - ph) - half * 0.30 * stretch(g))))
    rnd = np.random.RandomState(5)
    red = R.flesh(Q.tagged("capil"), (0.46, 0.014, 0.012), (0.76, 0.055, 0.035), scale=40, bump=0.1, sss_scale=0.01, wet=0.85)
    web = R.flesh(Q.tagged("webbing"), (0.55, 0.36, 0.26), (0.92, 0.74, 0.58), scale=60, bump=0.2, dist=0.001, sss_scale=0.006, wet=0.6)
    k = Kit()
    for x0, y0 in ((-0.185, -0.075), (0.195, -0.085)):                             # mao mạch bò trong khe giữa hai sợi
        k.tube([(x0 + 0.030 * math.sin(3.1 * z + 9 * x0), y0 + 0.020 * math.cos(2.3 * z), z) for z in np.linspace(-2.4, 2.2, 60)], 0.0155, red, n=14, res=3)
    for _ in range(46):                                                            # sợi mô liên kết giăng qua khe
        x, z, d = rnd.choice((-0.187, 0.190)) + rnd.normal(0, 0.03), rnd.uniform(-1.8, 1.8), rnd.uniform(0.06, 0.13)
        k.tube([(x - d, -0.10 + rnd.uniform(-0.03, 0.05), z), (x, -0.055 + rnd.uniform(-0.03, 0.03), z + rnd.uniform(-0.05, 0.05)), (x + d, -0.10 + rnd.uniform(-0.03, 0.05), z + rnd.uniform(-0.14, 0.14))], rnd.uniform(0.0012, 0.0028), web, n=6, res=6)
    k.ob("between")
    specks(S, 200, (0.6, 0.4, 1.4), (0, -0.25, 0))
    BK.lamp((-0.95, -1.35, 0.95), (0, 0, 0.1), 52, (1.0, 0.84, 0.68), 0.8)
    BK.lamp((1.15, 0.25, 0.75), (0, 0, 0), 46, (0.50, 0.68, 1.0), 0.8)
    BK.lamp((0.55, -1.2, -1.2), (0, 0, -0.4), 14, (1.0, 0.52, 0.36), 0.8)


def c11a(S):
    """Bó sợi cơ: chân chạm đất ở ngoài thì cả bó giật một cái, rồi "pull" các vân siết, ánh ấm hắt lên."""
    level, _s, jolt, hum = ghim(S)
    S.track("core", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    BK.dark(S, (0.013, 0.0050, 0.0045), exposure=0.1)
    _bundle(S, "pulling", level, lambda _g: 0.0, jolt, hum)


def c11b(S):
    """Vẫn đang ghì mà bị kéo dài: đầu dưới trôi xuống, vân thưa ra, sợi thon lại và rung."""
    level, stretch, _j, hum = ghim(S)
    if S.ghost:
        return
    BK.dark(S, (0.013, 0.0050, 0.0045), exposure=0.1)
    _bundle(S, "stretched", level, lambda g: (stretch(g) - 1.0) / 0.30, lambda _g: 0.0, hum)


# ================================================================ mắt xích: hai lược sợi mảnh trượt vào bó sợi dày
R_, THIN, THICK = 0.056, 0.42 * U, 0.34 * U
HEX = [(0.0, 0.0)] + [(0.0305, TAU * i / 6) for i in range(6)] + [(0.0505, TAU * i / 12 + 0.26) for i in range(12)]


def comb_mesh(n):
    """Đĩa Z: lưới protein đan chéo dày đặc (không phải tấm đặc), từ đó sợi actin xoắn kép mọc về cả hai phía."""
    k, rnd = Kit(), np.random.RandomState(8)
    disc = R.flesh(Q.tagged("zdisc"), (0.20, 0.13, 0.26), (0.56, 0.42, 0.60), scale=260, bump=0.6, dist=0.0012, rough=0.42, wet=0.6, sss=0.4, sss_scale=0.006)
    thin = R.flesh(Q.tagged("thinrod"), (0.56, 0.38, 0.20), (0.96, 0.80, 0.52), scale=420, bump=0.7, dist=0.0008, rough=0.40, wet=0.5, sss=0.5, sss_scale=0.004)
    roots = [(0.0165, TAU * i / 6 + 0.52) for i in range(6)] + [(0.0410, TAU * i / 12) for i in range(12)]
    pts = [(r * math.cos(a), r * math.sin(a)) for r, a in roots]
    for i, p in enumerate(pts):                                                    # thanh nối chéo hình chữ Z giữa các gốc sợi
        near = sorted(range(len(pts)), key=lambda j, p=p: math.dist(p, pts[j]))[1:6]
        for j in near:
            q, m = pts[j], rnd.uniform(-0.003, 0.003)
            k.tube([(p[0], p[1], -0.0062), ((p[0] + q[0]) / 2 + m, (p[1] + q[1]) / 2 - m, rnd.uniform(-0.002, 0.002)), (q[0], q[1], 0.0062)], 0.0021, disc, n=8, res=4)
        k.ball((*p, 0), 0.0052, disc, 14, (1, 1, 1.5))
        del i
    for r0 in (0.0290, 0.0525):
        k.tube([((r0 + rnd.uniform(-0.0015, 0.0015)) * math.cos(a), (r0 + rnd.uniform(-0.0015, 0.0015)) * math.sin(a), rnd.uniform(-0.003, 0.003)) for a in np.linspace(0, TAU, 31)[:-1]], 0.0026, disc, n=8, close=True)
    for x, y in pts:
        for s in (-1, 1):
            for h in (0, math.pi):                                                 # hai chuỗi xoắn vào nhau
                zz = np.linspace(0.003, THIN, 40)
                k.tube([(x + 0.0016 * math.cos(z * 210 + h), y + 0.0016 * math.sin(z * 210 + h), s * z) for z in zz], 0.0021, thin, n=8, res=2)
    return k.mesh(n)


def thick_mesh(n):
    """Sợi myosin: thân bện thon hai đầu, các cặp đầu hình giọt chìa ra theo đường xoắn ốc; đoạn giữa trơn có vòng giữ M."""
    k = Kit()
    rod = R.flesh(Q.tagged("thickrod"), (0.24, 0.018, 0.020), (0.58, 0.075, 0.060), scale=260, bump=0.6, dist=0.0010, rough=0.38, wet=0.6, sss=0.4, sss_scale=0.006)
    headm = R.flesh(Q.tagged("thickhead"), (0.48, 0.060, 0.040), (0.86, 0.26, 0.15), scale=320, bump=0.6, dist=0.0010, rough=0.40, wet=0.6, sss=0.5, sss_scale=0.005)
    for r, a in HEX:
        x, y = r * math.cos(a), r * math.sin(a)
        zz = np.linspace(-THICK, THICK, 34)
        for h in range(3):
            k.tube([(x + 0.0024 * math.cos(z * 95 + h * TAU / 3), y + 0.0024 * math.sin(z * 95 + h * TAU / 3), z) for z in zz], 0.0034, rod, n=9, res=2, radii=[0.35 + 0.65 * min(1, (THICK - abs(z)) / 0.018) for z in zz])
        for j in range(15):
            z = THICK * (0.20 + 0.76 * j / 14)
            for s in (-1, 1):
                b = a + 1.05 * j + s
                for w in (-0.28, 0.28):
                    o, t = Vector((x + 0.0045 * math.cos(b), y + 0.0045 * math.sin(b), s * z)), Vector((x + 0.0108 * math.cos(b + w), y + 0.0108 * math.sin(b + w), s * (z + 0.0052)))
                    k.tube([o, o.lerp(t, 0.55), t], 0.0021, headm, n=7, res=3, radii=[0.45, 0.8, 1.35]).ball(t, 0.0029, headm, 10, (1, 1, 1.15))
    for r in (0.0305, 0.0505):
        k.tube([(r * math.cos(a), r * math.sin(a), 0.0015 * math.sin(6 * a)) for a in np.linspace(0, TAU, 37)[:-1]], 0.0021, rod, n=8, close=True)
    return k.mesh(n)


def hot_mats(S, level, name):
    """Bản vật liệu riêng của một chuỗi, sáng cam theo level(g) khi đang kéo."""
    out = {}
    for n, k in (("thickrod", 0.05), ("thickhead", 0.24)):
        m = bpy.data.materials[Q.tagged(n)].copy()
        m.name = Q.tagged(f"{name}_{n}")
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Emission Color"].default_value = (*HOT, 1)
        S.value(p.inputs["Emission Strength"], "default_value", lambda g, k=k: k * level(g))
        out[Q.tagged(n)] = m
    return out


def chain(S, name, n, zs, *, at=(0, 0), bend=None, own=None, twist=0.0, still=False, scale=None):
    """Chuỗi n mắt xích dọc z. zs(g) → n + 1 độ cao của các đĩa. bend(i, g) → (dx, dy, nghiêng quanh y, nghiêng quanh x) của đĩa thứ i. own = vật liệu riêng (hot_mats). scale(i, g) = cỡ của mắt thứ i (0 = chưa có)."""
    comb, thick = Q.shared("comb", comb_mesh), Q.shared("thick", thick_mesh)
    b = bend or (lambda _i, _g: (0, 0, 0, 0))

    def frame(i, g):
        x, y, a, c = b(i, g)
        return Vector((at[0] + x, at[1] + y, zs(g)[i])), Matrix.Rotation(a, 4, "Y") @ Matrix.Rotation(c, 4, "X")

    def wrap(ob):
        for q in ob.material_slots:
            q.link = "OBJECT"
        for q, m in zip(ob.material_slots, ob.data.materials, strict=True):
            q.material = (own or {}).get(m.name, m)
    got = []
    for i in range(n + 1):
        ob = Q.put(f"{name}_z{i}", comb)
        wrap(ob)
        S.move(ob, lambda g, i=i: Matrix.Translation(frame(i, g)[0]) @ frame(i, g)[1] @ Matrix.Rotation(twist + i * 0.5, 4, "Z") @ Matrix.Scale(max(1e-3, scale(i, g)) if scale else 1.0, 4), scale=True)
        got.append(ob)
        if i == n:
            break
        ob = Q.put(f"{name}_t{i}", thick)
        wrap(ob)

        def mid(g, i=i):
            p, q = frame(i, g)[0], frame(i + 1, g)[0]
            d = Vector((0, 0, 1)).rotation_difference((q - p).normalized()).to_matrix().to_4x4()
            return Matrix.Translation((p + q) / 2) @ d @ Matrix.Rotation(twist + i * 0.5 + 0.2, 4, "Z") @ Matrix.Scale(max(1e-3, scale(i + 0.5, g)) if scale else 1.0, 4)
        S.move(ob, mid, scale=True)
        got.append(ob)
    del still
    return got


def even(n, L, z0=0.0, top=None):
    """n mắt dài bằng nhau L(g) mét; top = độ cao đĩa trên cùng đứng yên (đầu dưới bị kéo xuống)."""
    def fn(g):
        ln = L(g)
        hi = top if top is not None else z0 + n * ln / 2
        return [hi - (n - i) * ln for i in range(n + 1)]
    return fn


def crowd_of(S, L, top, n=11, seed=6, rows=(1, 2, 3), bend=None, gap=0.165):
    """Các chuỗi khác của sợi cơ quanh chuỗi chính: cùng nhịp kéo, lệch pha nhau, mờ dần ra sau."""
    rnd, spots = R.rng(seed), []
    for j in rows:
        for i in range(-3, 4):
            spots.append((gap * (i + 0.5 * (j % 2)) + rnd.uniform(-0.012, 0.012), gap * 0.9 * j + rnd.uniform(-0.01, 0.01)))
    for i, (x, y) in enumerate(spots):
        chain(S, f"row{i}", n, even(n, L, top=top + rnd.uniform(-0.12, 0.12)), at=(x, y), twist=rnd.uniform(0, 6), bend=(lambda k, g, i=i: bend(i, k, g)) if bend else None)


def wall(S, y=0.95, seed=2):
    """Lớp màng sợi cơ phía sau: thớ dọc mờ, ánh ấm xuyên qua."""
    xs, zs = np.linspace(-2.2, 2.2, 160), np.linspace(-3.0, 3.0, 60)
    X, Z = np.meshgrid(xs, zs)
    Y = y + 0.05 * np.sin(X * 13 + 0.6 * np.sin(Z * 1.3)) + 0.05 * (fbm(X * 2, Z * 0.7, seed, 4) - 0.5)
    k = Kit()
    m = R.flesh(Q.tagged("membrane"), (0.20, 0.030, 0.018), (0.56, 0.14, 0.075), fiber=(9, 9, 0.6), scale=7, bump=0.4, dist=0.01, sss_scale=0.03, wet=0.5)
    k.grid(np.stack([X, Y, Z], 2), m)
    ob = k.ob("membrane")
    for lx, lz, p in ((-0.7, 0.9, 5.0), (0.6, -0.3, 3.5), (0.0, 2.0, 4.0)):
        R.area((lx, y - 0.35, lz), (lx * 0.6, y + 0.2, lz), p, (1.0, 0.42, 0.18), 0.5)
    return ob


def studio(S):
    R.area((-0.75, -0.75, 0.55), (0, 0, 0), 5.0, (1.0, 0.76, 0.56), 0.40)
    R.area((0.75, 0.30, 0.25), (0, 0, 0), 4.2, (0.46, 0.72, 1.0), 0.35)
    R.area((0.35, -0.8, -0.8), (0, 0, -0.1), 1.2, (1.0, 0.50, 0.28), 0.35)


def haze_all(d0=0.85, depth=0.75):
    for m in list(bpy.data.materials):
        if m.name.startswith(Q.tagged("")) and m.use_nodes and any(x.type == "OUTPUT_MATERIAL" and x.inputs["Surface"].is_linked for x in m.node_tree.nodes):
            fog(m, d0, depth)


# ---------------------------------------------------------------- C12: một mắt yếu bị kéo quá, tuột khỏi nhau
WEAK, N = 5, 10
TOP = 1.62


def torn(S):
    """Kịch bản của mắt yếu: L(g) mắt khoẻ, W(g) mắt yếu, broke(g) 0..1 đã hỏng."""
    tug, far, dam, end = S.f("C12", "tiny"), S.f("C12", "pulled"), S.f("C12", "leaves"), S.f("C12", 1.0)
    a = S.f("C12", 0.0)
    pull = lambda g: 0.10 * bump((g - a) / 30, 0.35, 2) + ramp(g, tug, far) * 0.18 + ramp(g, far, far + 16) * 0.05
    back = lambda g: ramp(g, dam - 8, dam + 8)
    L = lambda g: U * (0.96 + pull(g) - 0.20 * back(g))
    W = lambda g: U * (0.96 + pull(g) + 0.78 * ramp(g, far + 1, S.f("C12", "far") + 4) ** 1.25 - 0.10 * back(g))
    return L, W, back, end


def weak_zs(L, W, top=TOP, n=N, weak=WEAK):
    def fn(g):
        ls = [W(g) if i == weak else L(g) for i in range(n)]                       # mắt 0 ở dưới cùng
        z, out = top - sum(ls), []
        for ln in ls:
            out.append(z)
            z += ln
        return [*out, z]
    return fn


def crooked(back):
    """Chỗ hỏng võng sang bên, mắt kế bên nghiêng ngả."""
    def fn(i, g):
        k = back(g)
        d = i - WEAK - 0.5
        w = math.exp(-(d / 1.5) ** 2)
        s = 0.0035 * k * math.sin(g * 1.9 + i)
        return (0.062 * k * w + s, -0.020 * k * w, 0.42 * k * math.copysign(1, d) * math.exp(-(d / 1.0) ** 2) + 0.05 * k * math.sin(i * 2.2), 0.22 * k * math.exp(-(d / 1.2) ** 2) * (1 if i % 2 else -1))
    return fn


def c12(S):
    """Một chuỗi mắt xích trong sợi cơ. Cú kéo tới: mắt nào cũng dãn đều nhờ sợi trượt; một mắt yếu tuột hẳn, sợi mảnh rời khỏi bó dày; chuỗi võng, cả sợi rùng mình."""
    L, W, back, _e = torn(S)
    zs = weak_zs(L, W)
    S.track("weak", lambda g: Vector((0, 0, (zs(g)[WEAK] + zs(g)[WEAK + 1]) / 2)))
    if S.ghost:
        return
    deep(S, 1.2)
    Q.shared("comb", comb_mesh)
    Q.shared("thick", thick_mesh)
    warmth = lambda g: 0.28 + 0.9 * (L(g) / U - 0.96) / 0.24
    chain(S, "main", N, zs, bend=crooked(back), own=hot_mats(S, warmth, "main"))
    shiver = lambda i, k, g: (0.006 * back(g) * math.sin(g * 1.6 + k * 0.9 + i), 0, 0.03 * back(g) * math.sin(g * 1.3 + k + i), 0)
    crowd_of(S, L, TOP + 0.3, n=12, bend=shiver)
    wall(S)
    studio(S)
    specks(S, 320, (0.5, 0.35, 1.2), (0, -0.05, 0))
    haze_all()


# ---------------------------------------------------------------- C13: tín hiệu rỉ ra, chạm đầu dây thần kinh
NERVE = [Vector(p) for p in ((0.62, 0.42, 1.30), (0.48, 0.26, 0.92), (0.33, 0.12, 0.62), (0.235, 0.03, 0.40), (0.175, -0.02, 0.255))]
TIP = NERVE[-1]


def drops(S, start, arrive, n=110, seed=8):
    """Giọt tín hiệu trong mờ rỉ ra từ mặt thớ cơ chỗ tổn thương, trôi lững lờ qua khe rồi bám vào các đầu mút dây thần kinh."""
    rnd = R.rng(seed)
    m = R.solid(Q.tagged("signal"), (0.98, 0.62, 0.20), rough=0.12, coat=1.0, glow=0.30, trans=0.35, ior=1.35)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.55, 0.08, 1)
    lead = None
    for i in range(n):
        f0 = start + rnd.uniform(0, 26) if i else start
        f1 = arrive + rnd.uniform(-7, 12) if i else arrive - 2
        a = rnd.uniform(-0.9, 0.9)
        p0 = Vector((-0.30 + 0.182 * math.cos(a), 0.10 + 0.182 * math.sin(a) * -1, rnd.uniform(-0.16, 0.12)))
        p1 = Vector(ENDS[i % len(ENDS)]) + Vector([rnd.uniform(-0.008, 0.008) for _ in range(3)])
        mid = (p0 + p1) / 2 + Vector((rnd.uniform(-0.05, 0.05), rnd.uniform(-0.11, 0.02), rnd.uniform(-0.06, 0.07)))
        r = rnd.uniform(0.0026, 0.0056) if i else 0.0060

        def at(g, f0=f0, f1=f1, p0=p0, p1=p1, mid=mid, i=i):
            u = min(1.0, max(0.0, (g - f0) / (f1 - f0)))
            e = 0.35 * u + 0.65 * st(u)
            w = Vector((math.sin(g * 0.13 + i), math.sin(g * 0.11 + 2 * i), math.sin(g * 0.12 + 3 * i))) * 0.010 * math.sin(math.pi * u)
            return p0 * (1 - e) ** 2 + mid * 2 * e * (1 - e) + p1 * e ** 2 + w
        ob = Q.put(f"drop{i}", Q.shared("dropmesh", lambda k: Kit().ball((0, 0, 0), 1.0, m, 20).mesh(k)))
        S.move(ob, lambda g, at=at, f0=f0, f1=f1, r=r, i=i: Matrix.Translation(at(g)) @ Matrix.Scale(r * (0.02 + 0.98 * ramp(g, f0 - 8, f0 + 5)) * (1 + 0.06 * math.sin(g * 0.35 + i)) * (1 - 0.55 * ramp(g, f1, f1 + 7)), 4), scale=True)
        lead = lead or at
    return lead


def _twigs():
    """Chùm nhánh của đầu dây đau trần toả về phía sợi cơ bị thương, nhánh lớn chẻ thêm nhánh con."""
    rnd, out = np.random.RandomState(12), []
    for i in range(9):
        d = np.array([-0.75 + rnd.normal(0, 0.28), -0.10 + rnd.normal(0, 0.42), -0.62 + 1.25 * i / 8 + rnd.normal(0, 0.10)])
        d /= np.linalg.norm(d)
        p, pts = np.array(TIP) + np.array([0.010, 0.004, 0.030]), []
        for _ in range(12):
            pts.append(p.copy())
            d = d + rnd.normal(0, 0.20, 3)
            d /= np.linalg.norm(d)
            p = p + d * 0.0165
        out.append(NK.smooth_path(pts, 70, 4))
    for i in range(12):
        base = out[i % 9]
        j = rnd.randint(22, 52)
        d = base[j] - base[j - 3] + rnd.normal(0, 0.006, 3)
        d /= np.linalg.norm(d)
        pts, p = [], base[j].copy()
        for _ in range(7):
            pts.append(p.copy())
            d = d + rnd.normal(0, 0.24, 3)
            d /= np.linalg.norm(d)
            p = p + d * 0.0140
        out.append(NK.smooth_path(pts, 44, 3))
    return out


TWIGS = _twigs()
ENDS = [tuple(t[-1]) for t in TWIGS]


def c13i(S):
    """Vài giờ sau: chỗ mắt xích hỏng sưng nhẹ, giọt tín hiệu rỉ ra khỏi thớ cơ, trôi qua khe tới đầu dây thần kinh mảnh; dây đổi đỏ và dễ kích thích."""
    ooze, sig, red, end = S.f("C13", "the"), S.f("C13", "signals"), S.f("C13", "nerves"), S.f("C13", "touchy")
    start, arrive = ooze + 8, red - 2
    rnd = R.rng(8)
    del rnd
    lead = {}
    S.track("lead", lambda g: Vector((-0.12, -0.02, -0.03)).lerp(TIP + Vector((-0.01, -0.02, -0.02)), st((g - start - 6) / (arrive - start - 6))))
    if S.ghost:
        return
    deep(S, 0.8)
    level = lambda g: 0.10 + 0.05 * math.sin(g * 0.2)
    mats = [rope_mat(S, f"night{i}", level, dark=(0.13, 0.012, 0.014), light=(0.42, 0.070, 0.055)) for i in range(2)]
    hurt = rope_mat(S, "hurt", lambda g: 0.30 + 0.30 * ramp(g, ooze, sig), dark=(0.17, 0.014, 0.012), light=(0.55, 0.095, 0.055), power=0.8)
    big = rope("hurtrope", (-0.30, 0.10, 0), 0.180, 2.2, hurt, 4, ring=140, rows=420)
    co = inner.co_of(big)
    new, w = co.copy(), np.exp(-(co[:, 2] / 0.17) ** 2)
    new[:, :2] *= (1 + 0.16 * w)[:, None]
    big.shape_key_add(name="Basis")
    key = big.shape_key_add(name="swell")
    key.data.foreach_set("co", new.ravel().astype(np.float32))
    S.value(key, "value", lambda g: 0.25 + 0.75 * ramp(g, ooze - 6, sig) + 0.05 * math.sin(g * 0.21))
    for i, (x, y, r) in enumerate(((-0.62, 0.42, 0.17), (0.46, 0.34, 0.17), (0.02, 0.52, 0.18), (-0.72, 0.05, 0.16), (0.62, 0.0, 0.16), (-0.30, 0.85, 0.18), (0.38, 0.85, 0.18), (-0.40, -0.45, 0.16))):
        rope(f"nightrope{i}", (x, y, 0), r, 2.2, mats[i % 2], 70 + i, ring=90, rows=200)
    pale = rope_mat_nerve(S, lambda g: ramp(g, red - 6, red + 5), end)
    parts = [NK.T.pipe("ntrunk", NK.smooth_path(NERVE, 90, 14), lambda u, t: 0.0150 * (1 - 0.45 * u) * (0.95 + 0.07 * np.abs(np.sin(2.5 * t + 6 * u))), pale, ring=26)]
    for i, line in enumerate(TWIGS):                                               # đầu dây trần: thon dần, nổi hạt đều đều như chuỗi cườm
        parts.append(NK.T.pipe(f"ntwig{i}", line, lambda u, t, i=i: (0.0062 if i < 9 else 0.0040) * (1 - 0.55 * u) * (1 + 0.55 * np.sin(u * (9 + i % 4) * math.pi) ** 8 + 0.9 * np.exp(-((u - 0.985) / 0.03) ** 2)), pale, ring=12))
    nv = inner.join(parts, Q.tagged("nerve"))
    co = inner.co_of(nv)
    far = np.linalg.norm(co - np.array(TIP)[None], axis=1)
    inner.write(nv, "reach", far)
    drops(S, start, arrive)
    sheath(4, 34, (0.16, 0.5), (-0.7, 0.9), 0, (0.5, 2.0))
    specks(S, 260, (0.4, 0.3, 0.7), (0, -0.05, 0.1))
    R.area((-0.35, -0.75, 0.55), (-0.05, 0, 0.05), 3.0, (1.0, 0.70, 0.46), 0.35)
    R.area((0.75, -0.25, 0.75), (0.1, 0, 0.2), 3.0, (0.42, 0.58, 1.0), 0.35)
    R.area((0.1, 0.75, 0.6), (0, 0, 0.1), 3.5, (1.0, 0.34, 0.14), 0.5)
    glowp = R.area((TIP.x - 0.05, TIP.y - 0.10, TIP.z), TIP, 0.01, (1.0, 0.10, 0.03), 0.06)
    glowp.visible_camera = False
    S.value(glowp.data, "energy", lambda g: 0.9 * ramp(g, red - 6, red + 5) * (0.75 + 0.25 * math.sin(g * 1.1)))
    del lead
    haze_all(0.9, 0.9)


def rope_mat_nerve(S, level, end):
    """Dây thần kinh nhạt; level(g) = độ nhạy: đỏ dần từ đầu mút, xung chạy ngược lên dây."""
    m = R.flesh(Q.tagged("nervepale"), (0.66, 0.58, 0.44), (0.96, 0.90, 0.74), scale=70, bump=0.25, dist=0.001, sss_scale=0.008, wet=0.8)
    nt = m.node_tree
    n, p = Nodes(nt), nt.nodes["Principled BSDF"]
    at, lv, ck = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
    at.attribute_name = "reach"
    S.value(lv.outputs[0], "default_value", level)
    S.value(ck.outputs[0], "default_value", lambda g: g / FPS)
    near = n.op("SUBTRACT", 1.0, n.step(at.outputs["Fac"], 0.06, 0.30))
    wave = n.op("POWER", n.op("ADD", 0.5, n.op("MULTIPLY", n.op("SINE", n.op("MULTIPLY", n.op("SUBTRACT", n.op("DIVIDE", at.outputs["Fac"], 0.34), n.op("MULTIPLY", ck.outputs[0], 3.4)), TAU)), 0.5)), 6.0)
    p.inputs["Emission Color"].default_value = (1.0, 0.045, 0.02, 1)
    nt.links.new(n.op("MULTIPLY", lv.outputs[0], n.op("ADD", n.op("MULTIPLY", near, 2.4), n.op("MULTIPLY", wave, 9.0))), p.inputs["Emission Strength"])
    del end
    return m


# ---------------------------------------------------------------- C14: dọn chỗ hỏng, lắp mắt mới · hai chuỗi so nhau
def c14a(S):
    """Mắt hỏng tan thành mảnh trôi đi; hai mắt mới bay vào, xoay khớp rồi khoá lại; chuỗi thẳng trở lại."""
    clear, build, end = S.f("C14", 0.0) + 2, S.f("C14", "rebuilds"), S.f("C14", "rats")
    a = S.f("C14", 0.0)
    L = lambda _g: U * 0.99
    gapw = 1.68
    down, up = WEAK, N - WEAK - 1
    zlow, zhigh = -gapw * U / 2, gapw * U / 2
    fix = lambda g: ramp(g, build + 4, end - 4)
    dz = lambda g: (2.0 * 0.99 - gapw) * U / 2 * ramp(g, build + 2, build + 12)     # hai bên nhích ra cho đủ chỗ hai mắt mới
    S.track("weak", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    deep(S, 1.2)
    Q.shared("comb", comb_mesh)
    Q.shared("thick", thick_mesh)
    sway = lambda d, g: (0.05 * (1 - fix(g)) * math.exp(-(d / 1.6) ** 2), 0, 0.34 * (1 - fix(g)) * math.exp(-(d / 1.1) ** 2), 0)
    chain(S, "low", down, lambda g: [zlow - dz(g) - (down - i) * L(g) for i in range(down + 1)], bend=lambda i, g: sway(down - i + 0.4, g), own=hot_mats(S, lambda _g: 0.22, "low"))
    chain(S, "high", up, lambda g: [zhigh + dz(g) + i * L(g) for i in range(up + 1)], bend=lambda i, g: tuple(q if j < 2 else -q for j, q in enumerate(sway(i + 0.4, g))), own=hot_mats(S, lambda _g: 0.22, "high"))
    rnd, bits = R.rng(3), Q.col("thinrod", (0.86, 0.74, 0.54), rough=0.4)
    for i in range(26):                                                            # mảnh vụn của mắt hỏng trôi đi và tan
        p = Vector((0.03 + rnd.uniform(-0.05, 0.05), rnd.uniform(-0.05, 0.05), rnd.uniform(-0.16, 0.16)))
        v, ln = Vector((rnd.uniform(-1, 1), rnd.uniform(-1.2, 0.2), rnd.uniform(-0.4, 0.4))) * 0.22, rnd.uniform(0.02, 0.06)
        ob = Kit().tube([(0, 0, -ln / 2), (0.004, 0, 0), (0, 0, ln / 2)], rnd.uniform(0.003, 0.006), Q.col("thickrod", (0.62, 0.05, 0.045)) if i % 2 else bits, n=8, res=3).ob(f"bit{i}")
        S.move(ob, lambda g, p=p, v=v, i=i: Matrix.Translation(p + v * max(0.0, g - clear) / FPS) @ Matrix.Rotation(0.6 * math.sin(i) + (g - clear) * 0.04, 4, Vector((math.sin(i), math.cos(i), 0.3))) @ Matrix.Scale(max(1e-3, 1 - ramp(g, clear + 6 + i % 7, clear + 24)), 4), scale=True)
    glow_ = lambda f1: hot_mats(S, lambda g: 0.22 + 1.6 * bump((g - f1) / 16, 0.12, 2), f"new{int(f1)}")
    for j, f1 in enumerate((build + 8, build + 19)):                               # mắt mới: hai bó dày, một đĩa giữa
        own, z = glow_(f1), (-0.5 + j) * 0.99 * U
        parts_ = [("thick", z)] + ([("comb", 0.0)] if j == 0 else [])
        for what, zz in parts_:
            ob = Q.put(f"new{j}{what}", Q.shared(what, comb_mesh if what == "comb" else thick_mesh))
            for q in ob.material_slots:
                q.link = "OBJECT"
            for q, m in zip(ob.material_slots, ob.data.materials, strict=True):
                q.material = own.get(m.name, m)
            side = -1 if j else 1

            def at(g, zz=zz, f1=f1, side=side):
                u = min(1.0, max(0.0, (g - f1 + 17) / 17))
                e = 1 - (1 - u) ** 2.4
                snap = 0.010 * math.exp(-(g - f1) / 3) * math.cos((g - f1) * 1.4) if g > f1 else 0.0
                return Matrix.Translation(Vector((-0.40 * (1 - e), -0.10 * (1 - e), zz + 0.16 * side * (1 - e) + snap))) @ Matrix.Rotation(side * 1.5 * (1 - e), 4, "Y") @ Matrix.Rotation(1.1 * (1 - e), 4, "Z")
            S.move(ob, at)
    crowd_of(S, L, 1.62, n=12)
    wall(S)
    studio(S)
    specks(S, 320, (0.5, 0.35, 1.2), (0, -0.05, 0))
    del a
    haze_all()


def c14c(S):
    """Hai chuỗi treo cạnh nhau từ cùng một chỗ: chuỗi cũ sáu mắt, chuỗi mới được lắp thêm từng mắt ở đầu dưới (chín mắt) nên dài hơn hẳn."""
    a, b, end = S.f("C14", "grew"), S.f("C14", "of"), S.f("C14", 1.0)
    ln, top, n, had = U * 0.98, 1.15, 9, 5
    click = [a + 2 + (b - 2 - a) * i / 3 for i in range(n - had)]                 # bốn cú "tách"
    foot = lambda g: top - ln * (had + sum(ramp(g, c - 7, c) for c in click))
    S.track("grow", lambda g: Vector((0.0, 0, foot(g))))
    S.track("both", lambda _g: Vector((0.0, 0, top - ln * 6.6)))
    if S.ghost:
        return
    deep(S, 1.2)
    Q.shared("comb", comb_mesh)
    Q.shared("thick", thick_mesh)
    hang = lambda i, g: (0.004 * math.sin(g * 0.11 + i * 0.4), 0, 0.012 * math.sin(g * 0.11 + i * 0.4 + 1), 0)
    chain(S, "old", 6, lambda _g: [top - ln * (6 - i) for i in range(7)], at=(-0.115, 0.0), bend=hang, own=hot_mats(S, lambda _g: 0.10, "old"))
    size = lambda i, g: 1.0 if i >= n - had else ramp(g, click[n - had - 1 - int(i)] - 5, click[n - had - 1 - int(i)])
    pulse = lambda g: 0.45 + 0.9 * sum(bump((g - c) / 11, 0.15, 2) for c in click)
    chain(S, "new", n, lambda g: [top - ln * (n - i) - 0.13 * (1 - size(i, g)) for i in range(n + 1)], at=(0.115, 0.0), bend=lambda i, g: hang(i + 5, g), own=hot_mats(S, pulse, "new"), scale=size)
    crowd_of(S, lambda _g: U * 1.0, 1.9, n=13, rows=(5, 6))
    wall(S, 1.35)
    studio(S)
    specks(S, 320, (0.5, 0.35, 1.2), (0, -0.05, -0.6))
    del end
    haze_all(2.0, 0.45)


def c15a(S):
    """Cú kéo cũ trở lại trên chuỗi dài hơn: mắt nào cũng nhường một ít, không mắt nào tuột."""
    a, end = S.f("C15", 0.0), S.f("C15", "next")
    L = lambda g: U * (0.94 + 0.20 * ramp(g, a + 8, end - 2) + 0.012 * math.sin(g * 0.9) * ramp(g, a + 8, end))
    n = 13
    S.track("mid", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    deep(S, 1.2)
    Q.shared("comb", comb_mesh)
    Q.shared("thick", thick_mesh)
    chain(S, "main", n, even(n, L), own=hot_mats(S, lambda g: 0.15 + 0.75 * ramp(g, a + 8, end), "main"))
    crowd_of(S, L, 2.0, n=14)
    wall(S)
    studio(S)
    specks(S, 320, (0.5, 0.35, 1.2), (0, -0.05, 0))
    haze_all()


STAGES = {"c11a": c11a, "c11b": c11b, "c12": c12, "c13i": c13i, "c14a": c14a, "c14c": c14c, "c15a": c15a}
del along
