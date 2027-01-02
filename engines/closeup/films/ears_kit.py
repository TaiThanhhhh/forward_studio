"""Giải phẫu tai phải của phim `ears`, 1 đơn vị = 1 cm: ống tai, màng nhĩ, ba xương nhỏ, và cửa nối đầu người thật với bên trong.

Hệ tai: x = ra trước mặt, y = vào trong đầu (máy nhìn về +y khi chui vào), z = lên. Gốc ở tâm màng nhĩ. b = độ cong của màng nhĩ: 1 = bị ấn lõm vào, 0 = phẳng lành,
−1 = phồng ra ngoài. Xương búa dính vào màng nhĩ nên đi theo b. `M(khung)` đưa hệ tai về đúng chỗ trong đầu của một người (mét)."""
import math

import beats
import belly_water as W
import bmesh
import body_kit as BK
import bpy
import dive
import inner
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from mathutils.noise import fractal

RIM = 0.47                                                                         # bán kính màng nhĩ
MOUTH = -2.6                                                                       # cửa ống tai
JOIN = -2.35                                                                       # máy đứng ở đây lúc đổi từ người thật sang bên trong
TILT = Matrix.Rotation(math.radians(14), 4, "X")                                   # mép trên màng nhĩ nghiêng về phía ống tai
DOOR = Vector((-0.0625, -0.0866, 1.4906))                                          # đáy vành tai phải ở dáng đứng gốc (figure.J)
HOLE = 7784                                                                        # đỉnh đó trên lưới đầu ICT


# ================================================================ vật liệu
def tissue(name, dark, light, *, vein=(0.34, 0.016, 0.022), amount=0.7, scale=5.0, k=1.0, wet=0.9, rough=0.26, bump=0.35, sss=0.06, fine=3.2):
    """Niêm mạc ướt: màu loang, mạch máu li ti ngoằn ngoèo ở hai cỡ, chỗ dày chỗ thưa. k = cỡ thật của một đơn vị (0.01 khi vật nằm trong sân khấu mét)."""
    m = R.flesh(Q.tagged(name), dark, light, scale=scale, bump=bump, dist=0.02 * k, wet=wet, rough=rough, sss=0.6, sss_scale=sss * k, radius=(1.0, 0.30, 0.20))
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src, v = p.inputs["Base Color"].links[0].from_socket, R._coords(nt)
    lines = None
    for s, thin, w in ((fine, 26.0, 1.0), (fine * 2.7, 15.0, 0.6)):                # đường đồng mức của nhiễu = mạch mảnh lượn
        n = R._noise(nt, v, s, 3, 0.55)
        line = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "MULTIPLY", BK.math_(nt, "ABSOLUTE", BK.math_(nt, "SUBTRACT", n, 0.5)), thin), clamp=True), w)
        lines = line if lines is None else BK.math_(nt, "MAXIMUM", lines, line)
    where = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", R._noise(nt, v, fine * 0.55, 2, 0.5), 0.40), 5.0, clamp=True)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", lines, where), amount), mix.inputs[0])
    nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (*vein, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m


def drum_mat(k=1.0):
    """Màng nhĩ: mỏng, xám ngà ánh ngọc, ánh sáng phía sau lọt qua, hơi thấy bóng xương búa."""
    m = R.flesh(Q.tagged("drum_pearl"), (0.50, 0.33, 0.27), (0.82, 0.66, 0.56), scale=7, bump=0.10, dist=0.006 * k, wet=1.0, rough=0.20, sss=0.35, sss_scale=0.03 * k, radius=(1.0, 0.5, 0.35))
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    old = out.inputs["Surface"].links[0].from_socket
    tl, tr, a, b = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTranslucent", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    tl.inputs[0].default_value, tr.inputs[0].default_value = (1.0, 0.60, 0.42, 1), (1.0, 0.86, 0.78, 1)
    a.inputs[0].default_value, b.inputs[0].default_value = 0.38, 0.16
    nt.links.new(old, a.inputs[1])
    nt.links.new(tl.outputs[0], a.inputs[2])
    nt.links.new(a.outputs[0], b.inputs[1])
    nt.links.new(tr.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs["Surface"])
    return m


# ================================================================ màng nhĩ
PIVOT = Vector((0.0, 0.18, 0.63))                                                  # trục xoay ngang ở đầu xương búa
SHAFT = np.array([(0.0, 0.135, 0.0), (0.035, 0.105, 0.13), (0.075, 0.075, 0.27), (0.095, 0.065, 0.37)])


def dip(b):
    """Rốn màng nhĩ đi vào (+) hay ra (−) bao nhiêu cm theo độ cong b; cán búa dính vào nó nên đi đúng bằng vậy."""
    return 0.33 * b if b > 0 else 0.17 * b


def lean(b):
    """Góc xoay của búa và đe (rad)."""
    return math.asin(dip(b) / PIVOT.z)


def swing(b):
    return Matrix.Translation(PIVOT) @ Matrix.Rotation(lean(b), 4, "X") @ Matrix.Translation(-PIVOT)


def skin_y(x, z, b):
    """Mặt màng nhĩ: y theo (x, z) và độ cong b, khi chưa nghiêng. Màng phủ sát mặt trước cán búa như vải phủ lên cây que, kể cả lúc cán đã xoay."""
    r = np.minimum(np.hypot(x, z) / RIM, 1.0)
    c, s = math.cos(lean(b)), math.sin(lean(b))
    sx, sy, sz = SHAFT[:, 0], PIVOT.y + (SHAFT[:, 1] - PIVOT.y) * c - (SHAFT[:, 2] - PIVOT.z) * s, PIVOT.z + (SHAFT[:, 1] - PIVOT.y) * s + (SHAFT[:, 2] - PIVOT.z) * c
    d = np.array((sx[-1] - sx[0], sz[-1] - sz[0]))
    t = np.clip(((x - sx[0]) * d[0] + (z - sz[0]) * d[1]) / (d @ d), 0, 1)
    far = np.hypot(x - sx[0] - t * d[0], z - sz[0] - t * d[1])
    y = 0.095 * (1 - r ** 1.3)                                                     # rốn màng nhĩ vốn đã hơi lõm
    if b >= 0:                                                                     # bị ấn vào: lõm sâu như lòng chén, mép căng gợn nhẹ
        y = y + 0.38 * b * (1 - r ** 2.1) + 0.030 * b * np.sin(5 * np.arctan2(z, x) + 0.6) * r ** 2 * (1 - r) * 2
    else:                                                                          # phồng ra: hai múi hai bên cán búa
        y = y + 0.44 * b * (1 - r ** 2) ** 0.75
    bone = np.interp(t, np.linspace(0, 1, len(sy)), sy) - 0.043                    # mặt trước cán búa
    hug = np.exp(-(np.maximum(far - 0.032, 0) / 0.055) ** 2) * np.clip((1 - r) / 0.07, 0, 1)
    knob = 0.028 * np.exp(-((x - 0.095) ** 2 + (z - 0.345) ** 2) / 0.030 ** 2)       # mấu ngắn của xương búa đội màng lên
    return y * (1 - hug) + np.minimum(bone, y) * hug * (b < 0) + bone * hug * (b >= 0) - knob


def drum(S, b, *, name="eardrum", push=None):
    """Lưới màng nhĩ động. b = hàm(khung). push(khung) → (x, z, sâu, rộng): ống kính đẩy màng trước khi chui qua."""
    nr, na = 46, 150
    r, a = np.meshgrid(np.linspace(0, 1, nr) ** 0.85 * RIM, np.linspace(0, math.tau, na, endpoint=False), indexing="ij")
    x, z, tilt = r * np.cos(a), r * np.sin(a), np.array(TILT)[:3, :3]

    def y_of(px, pz, g):
        y = skin_y(px, pz, b(g))
        if push:
            cx, cz, deep, wide = push(g)
            y = y + deep * np.exp(-((px - cx) ** 2 + (pz - cz) ** 2) / wide ** 2)
        return y

    def fn(g):
        return np.stack([x, y_of(x, z, g), z], -1).reshape(-1, 3) @ tilt.T
    ob = W.morph(S, Q.tagged(name), fn, np.array(BK.grid_faces(nr, na)), drum_mat(), shadow=True)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    _veins(S, y_of, tilt, name)
    ring = R.flesh(Q.tagged("annulus"), (0.62, 0.40, 0.31), (0.92, 0.76, 0.64), scale=10, bump=0.25, dist=0.008, wet=0.9, rough=0.25, sss_scale=0.03)      # vòng sợi trắng viền màng nhĩ
    k = Q.Kit().tube([tuple(TILT @ Vector((RIM * math.cos(q), 0.0, RIM * math.sin(q)))) for q in np.linspace(0, math.tau, 91)], 0.026, ring, n=12, radii=[1 + 0.16 * math.sin(7 * q) + 0.1 * math.sin(13 * q) for q in np.linspace(0, math.tau, 91)])
    k.ob(Q.tagged(f"{name}_ring"))
    return ob


def _veins(S, y_of, tilt, name):
    """Mạch máu nhỏ trên màng: hai sợi chạy dọc cán búa, các nhánh toả ra và các nhánh từ vành đi vào."""
    rnd, rows = np.random.RandomState(5), []

    def grow(p, way, n, w, depth, wild=0.30):
        pts = [p.copy()]
        for i in range(n):
            way += rnd.normal(0, wild)
            p = p + 0.017 * np.array((math.cos(way), math.sin(way)))
            if np.hypot(*p) > RIM * 0.985:
                break
            pts.append(p.copy())
            if depth < 3 and i > 2 and rnd.rand() < 0.16:
                grow(p.copy(), way + rnd.choice((-1, 1)) * rnd.uniform(0.45, 0.9), int(n * 0.6), w * 0.66, depth + 1)
        if len(pts) > 3:
            rows.append((np.array(pts), w))
    for sd in (-1, 1):
        grow(np.array((0.10 + 0.034 * sd, 0.38)), math.atan2(-0.37, -0.10), 24, 0.0055, 2, 0.07)
    for i in range(15):
        q = i * math.tau / 15 + rnd.uniform(-0.15, 0.15)
        grow(RIM * 0.97 * np.array((math.cos(q), math.sin(q))), q + math.pi + rnd.normal(0, 0.3), rnd.randint(7, 15), 0.0048, 1)
    c, th, seg = [], [], 18
    for pts, w in rows:
        u = np.linspace(0, len(pts) - 1, seg)
        c.append(np.stack([np.interp(u, np.arange(len(pts)), pts[:, j]) for j in (0, 1)], 1))
        th.append(w * np.linspace(1, 0.35, seg))
    c, th, ang = np.stack(c), np.stack(th), np.linspace(0, math.tau, 5, endpoint=False)
    d = np.gradient(c, axis=1)
    d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9)
    px = c[:, :, None, 0] - d[:, :, None, 1] * np.cos(ang) * th[:, :, None]
    pz = c[:, :, None, 1] + d[:, :, None, 0] * np.cos(ang) * th[:, :, None]

    def fn(g):
        y = y_of(c[:, :, 0], c[:, :, 1], g)[:, :, None] - 0.0015 + np.sin(ang) * th[:, :, None] * 0.6
        return np.stack([px, y, pz], -1).reshape(-1, 3) @ tilt.T
    f = [((i * seg + j) * 5 + q, (i * seg + j) * 5 + (q + 1) % 5, (i * seg + j + 1) * 5 + (q + 1) % 5, (i * seg + j + 1) * 5 + q) for i in range(len(c)) for j in range(seg - 1) for q in range(5)]
    W.morph(S, Q.tagged(f"{name}_veins"), fn, np.array(f), R.flesh(Q.tagged("drum_vein"), (0.42, 0.020, 0.022), (0.66, 0.07, 0.05), scale=20, bump=0.1, dist=0.002, wet=0.9, rough=0.25, sss_scale=0.01))


# ================================================================ ba xương nhỏ
def bones(S, b):
    """Búa, đe, bàn đạp treo nối nhau. Búa và đe xoay quanh trục ngang ở đầu búa; bàn đạp thò thụt như pít-tông."""
    ivory = tissue("ossicle", (0.56, 0.37, 0.26), (0.90, 0.75, 0.58), vein=(0.55, 0.10, 0.07), amount=0.45, scale=8, wet=0.8, rough=0.32, bump=0.30, sss=0.03, fine=5.0)
    k = Q.Kit()                                                                    # búa: cán dẹt dính màng nhĩ, cổ, đầu tròn
    k.tube([(0.0, 0.135, 0.0), (0.035, 0.105, 0.13), (0.075, 0.075, 0.27), (0.095, 0.065, 0.37), (0.085, 0.10, 0.47), (0.055, 0.155, 0.56)], 0.034, None, n=18, res=8, radii=[1.05, 0.90, 0.95, 1.1, 1.2, 1.7])
    k.ball((0.045, 0.175, 0.64), 0.120, None, 26, (0.95, 0.92, 1.12))
    hammer = BK.blend("malleus", k, ivory, voxel=0.011, soft=5)
    k = Q.Kit()                                                                    # đe: thân, ngành ngắn ra sau, ngành dài thòng xuống
    k.ball((-0.085, 0.215, 0.625), 0.118, None, 26, (0.95, 0.80, 1.05))
    k.tube([(-0.12, 0.22, 0.63), (-0.26, 0.235, 0.63), (-0.42, 0.25, 0.60)], 0.060, None, n=16, res=6, radii=[1.5, 1.0, 0.45])
    k.tube([(-0.10, 0.23, 0.58), (-0.135, 0.29, 0.43), (-0.150, 0.37, 0.24), (-0.150, 0.44, 0.10), (-0.148, 0.485, 0.055), (-0.145, 0.525, 0.05)], 0.046, None, n=16, res=8, radii=[1.9, 1.1, 0.85, 0.75, 0.72, 0.85])
    anvil = BK.blend("incus", k, ivory, voxel=0.011, soft=5)
    k = Q.Kit()                                                                    # bàn đạp: chỏm, hai trụ cong, đế bầu dục
    k.ball((-0.145, 0.555, 0.05), 0.046, None, 16)
    for sd in (-1, 1):
        k.tube([(-0.145, 0.57, 0.05), (-0.145 + 0.060 * sd, 0.63, 0.05), (-0.145 + 0.098 * sd, 0.72, 0.048), (-0.145 + 0.100 * sd, 0.815, 0.046)], 0.021, None, n=12, res=8)
    k.ball((-0.145, 0.825, 0.046), 0.062, None, 24, (2.1, 0.32, 1.0))
    stirrup = BK.blend("stapes", k, ivory, voxel=0.009, soft=3)
    for ob in (hammer, anvil):
        S.move(ob, lambda g: TILT @ swing(b(g)))
    S.move(stirrup, lambda g: TILT @ Matrix.Translation((0, 0.55 * dip(b(g)), 0)))
    return hammer, anvil, stirrup


def strand(S, name, a, b, r, mat, *, sag=0.03, n=18, seg=14):
    """Gân, màng mảnh nối hai điểm đang chuyển động (a, b là điểm hoặc hàm(khung)); hai đầu loe ra ăn vào chỗ bám."""
    u, q = np.linspace(0, 1, n), np.linspace(0, math.tau, seg, endpoint=False)
    w = r * (1 + 1.6 * np.exp(-u / 0.07) + 1.6 * np.exp(-(1 - u) / 0.07) + 0.12 * np.sin(u * 17 + 2))

    def fn(g):
        p0, p1 = (np.array(v(g) if callable(v) else v, float) for v in (a, b))
        d = (p1 - p0) / np.linalg.norm(p1 - p0)
        e = np.cross(d, (0.31, 0.2, 0.93))
        e /= np.linalg.norm(e)
        f = np.cross(d, e)
        c = p0 + (p1 - p0) * u[:, None] - np.array((0, 0, sag)) * np.sin(math.pi * u)[:, None]
        return (c[:, None] + (e * np.cos(q)[:, None] + f * np.sin(q)[:, None])[None] * w[:, None, None]).reshape(-1, 3)
    return W.morph(S, Q.tagged(name), fn, np.array(BK.grid_faces(n, seg)), mat)


# ================================================================ ống tai
def line(y):
    u = math.pi * (np.asarray(y, float) - MOUTH) / -MOUTH
    return np.stack([0.06 * np.sin(u), np.asarray(y, float), 0.05 * np.sin(2 * u) * 0.6], -1)


def canal(k=1.0, tone="#c98f68", *, hairs=70, lip=0.0):
    """Ống tai từ cửa tới màng nhĩ: nửa ngoài là da có lông tơ và ráy tai, nửa trong da mỏng hồng sát xương. k = cỡ một đơn vị (0.01 trong sân khấu mét).
    lip = loe thêm ở cửa để ăn vào da vành tai. Trả về danh sách vật, toạ độ vẫn là hệ tai."""
    rnd = np.random.RandomState(11)
    ys = np.concatenate([np.linspace(MOUTH - 0.02, MOUTH + 0.3, 16), np.linspace(MOUTH + 0.32, 0.06, 130)])
    a = np.linspace(0, math.tau, 110, endpoint=False)
    c = line(ys)
    rad = np.interp(ys, (-2.62, -2.45, -2.0, -1.3, -0.75, -0.30, -0.06, 0.06), (0.40, 0.385, 0.40, 0.37, 0.345, 0.43, RIM + 0.012, RIM + 0.012))
    rad = rad + lip * np.exp(-((ys - MOUTH) / 0.05) ** 2)
    co = np.empty((len(ys), len(a), 3))
    for i in range(len(ys)):
        calm = BK.s1(-ys[i], 0.05, 0.35)                                           # sát màng nhĩ thì tròn đều để ăn khớp vành
        for j, q in enumerate(a):
            n = fractal(Vector((math.cos(q) * 1.5, ys[i] * 1.6, math.sin(q) * 1.5)), 0.8, 2.1, 4)
            r = rad[i] * (1 + calm * (0.10 * n + 0.05 * math.cos(2 * q + 0.7 * ys[i])))
            co[i, j] = c[i] + (r * math.cos(q), 0, r * math.sin(q))
    slant = np.clip((ys + 0.5) / 0.5, 0, 1)[:, None]                               # đáy ống nghiêng theo màng nhĩ
    flat = co @ np.array(TILT)[:3, :3].T
    co = co * (1 - slant[..., None]) + flat * slant[..., None]
    lin = np.array(R.hexlin(tone))
    pink = lin * 0.45 + np.array((0.78, 0.47, 0.38)) * 0.55                         # da ống tai mỏng, hồng hơn da mặt
    mat = tissue(f"canal{k}", tuple(pink * (0.66, 0.50, 0.46)), tuple(pink), vein=(0.42, 0.05, 0.045), amount=0.55, scale=6, k=k, wet=0.45, rough=0.40, bump=0.5, sss=0.07, fine=2.6)
    wall = BK.mesh(Q.tagged("ear_canal"), co, BK.grid_faces(len(ys), len(a)), mat)
    obs = [wall]
    kit, hair = Q.Kit(), R.solid(Q.tagged("canal_hair"), (0.10, 0.055, 0.030), rough=0.45)
    for _ in range(hairs):                                                         # lông tơ mọc từ thành, ngả ra phía cửa
        y, q, ln = rnd.uniform(-2.55, -1.55), rnd.uniform(0, math.tau), rnd.uniform(0.10, 0.26)
        i, j = int(np.argmin(abs(ys - y))), int(q / math.tau * 110) % 110
        p, n = co[i, j], c[i] - co[i, j]
        n = n / np.linalg.norm(n)
        side = np.cross(n, (0, 1, 0)) * rnd.normal(0, 0.5)
        kit.tube([tuple(p + n * ln * t * (1 - 0.35 * t) + np.array((0, -ln * 0.75 * t ** 1.6, 0)) + side * ln * t * t) for t in np.linspace(0, 1, 7)], 0.0042, hair, n=5, radii=np.linspace(1, 0.2, 7))
    obs.append(kit.ob(Q.tagged("canal_hairs")))
    wax, kit = R.flesh(Q.tagged(f"earwax{k}"), (0.30, 0.115, 0.018), (0.66, 0.34, 0.075), scale=14, bump=0.7, dist=0.012 * k, wet=0.9, rough=0.22, sss_scale=0.05 * k, radius=(1.0, 0.5, 0.15)), Q.Kit()
    for y, q, s in ((-2.05, 4.3, 0.060), (-1.96, 4.55, 0.042), (-1.72, 5.2, 0.050), (-1.60, 1.2, 0.034), (-2.25, 0.4, 0.036), (-1.45, 3.9, 0.030)):
        i, j = int(np.argmin(abs(ys - y))), int(q / math.tau * 110) % 110
        for _ in range(5):
            e = rnd.normal(0, 0.55, 3) * s
            kit.ball(tuple(co[i, j] + (c[i] - co[i, j]) * 0.03 + e), s * rnd.uniform(0.45, 0.8), None, 14, (1.0, 1.35, 0.8))
    obs.append(BK.blend("earwax", kit, wax, voxel=0.010, soft=3))
    return obs


# ================================================================ nối với đầu người thật
def frame(door=DOOR):
    """Ma trận đưa hệ tai (cm) về đầu ở dáng đứng gốc (mét). Ống tai đi vào trong và hơi ra trước, nên máy tới từ phía sau bình tai."""
    ey = Vector((0.955, -0.285, 0.03)).normalized()
    ex = (Vector((0, -1, 0)) - ey * ey.dot(Vector((0, -1, 0)))).normalized()
    ez = ex.cross(ey)
    m = Matrix((ex, ey, ez)).transposed().to_4x4()
    return Matrix.Translation(door) @ m @ Matrix.Scale(0.01, 4) @ Matrix.Translation((0, -MOUTH - 0.06, 0))


def spot(S, who, p):
    """Hàm(khung): điểm của hệ tai trong đầu người `who`."""
    base = frame() @ Vector(p)
    return lambda g: S.bone(who, "head", g) @ base


def plunge(S, who, start, f0, f1, *, out=False, name="dive"):
    """Nửa ngoài: máy từ `start` chui vào tới JOIN đúng khung f1 (out: từ JOIN lùi ra tới `start`, khung f0 là khung đầu). Đặt track `name` và `name`_to (chỗ nhìn)."""
    point = spot(S, who, line(JOIN + 0.65))
    axis = (frame() @ Vector(line(JOIN)) - frame() @ Vector(line(JOIN + 0.65))).normalized()
    nor = lambda g: S.bone(who, "head", g).to_3x3().normalized() @ axis  # noqa: E731
    path = dive.into(point, nor, start, 0, f1 - f0, near=(frame() @ Vector(line(JOIN)) - frame() @ Vector(line(JOIN + 0.65))).length)
    into = lambda g, u: path_at(path, point, nor, start, g, u, f1 - f0)  # noqa: E731
    S.track(name, lambda g: into(g, (f1 - g) if out else (g - f0)) if f0 <= g <= f1 else Vector(start) if (g < f0) != out else into(g, f1 - f0))
    S.track(f"{name}_to", spot(S, who, line(-0.9)))


def path_at(_path, point, nor, start, g, u, span):
    """Như dive.into nhưng chỗ của tai lấy ở khung g thật, còn quãng đường đi lấy ở u (chạy xuôi hoặc ngược)."""
    return dive.into(lambda _u: point(g), lambda _u: nor(g), start, 0, span, near=0.0065)(u)


def speed(start_far, span, near=0.65):
    """Tốc độ máy (cm/khung) lúc đổi sang nửa trong, để hai nửa không khựng."""
    return near * math.log(start_far * 100 / near) * 1.4 / span


def glide(y0, y1, f0, v):
    """Nửa trong: từ y0 đi tiếp với tốc độ v rồi hãm dần tới y1."""
    far = y1 - y0
    p = 2.4
    span = p * abs(far) / v
    return lambda g: y0 + far * (1 - (1 - min(1.0, max(0.0, (g - f0) / span))) ** p)


def portal(S, who, tone, *, track="dive"):
    """Mở lỗ ống tai thật trên da người `who` rồi đặt ống tai cỡ thật vào sau lỗ, kèm đèn nội soi đi theo máy."""
    skin = next(o for o in bpy.data.objects if o.name.startswith(f"{who}:skin"))
    c, mx = inner.co_of(skin), frame()
    inv = np.array(mx.inverted())
    q = c @ inv[:3, :3].T + inv[:3, 3]
    gone = (np.hypot(q[:, 0], q[:, 2]) < 0.40) & (np.abs(q[:, 1] - MOUTH) < 0.55)
    bm = bmesh.new()
    bm.from_mesh(skin.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.where(gone)[0]], context="VERTS")
    bm.to_mesh(skin.data)
    bm.free()
    for ob in canal(0.01, tone, lip=0.10):
        S.move(ob, lambda g: S.bone(who, "head", g) @ mx, scale=True)
    for off, power, color, size in (((-0.10, 0.09, 0.02), 1.5, (1.0, 0.87, 0.76), 0.10), ((0.13, -0.05, 0.0), 0.35, (0.60, 0.74, 1.0), 0.14)):        # đúng hai đèn của tunnel.headlight, thu về cỡ thật
        ob = R.area((0, 0, 0), (0, 0, -1), power * 1e-4, color, size * 0.01)
        ob.visible_camera = False

        def put(g, off=off):
            at, to = Vector(S.tracks[track](g)), Vector(S.tracks[f"{track}_to"](g))
            return Matrix.Translation(at) @ (to - at).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Matrix.Translation(Vector(off) * 0.01)
        S.move(ob, put)
    return mx


def breathe(g, seed=0.0):
    """Nhịp sống rất nhẹ để mô không đứng chết."""
    return math.sin(g * 0.115 + seed) + 0.5 * math.sin(g * 0.071 + 2 * seed)


__all__ = ["beats", "P"]
