"""Phim `mosquito` — đồ nghề chung của loạt "Hành tinh Bạn": 1 đơn vị = 1 mm, da người là mặt đất cong như một hành tinh, lông là rừng."""
import math

import bpy
import clips_pov as V
import hair_shoes as H
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector

BITE = (0.0, 16.0)                                                                 # chỗ đốt, dùng chung cho mọi cảnh trên mặt da
RAD = 72.0                                                                         # bán kính cong của "hành tinh"
Z = np.array([0.0, 0.0, 1.0])


def st(x, a=0.0, b=1.0):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def scene(S, stops, strength, exposure=0.0, *, unit=40.0, near=0.05, far=4000.0):
    """Khởi động một sân khấu đo bằng mm: trời theo độ cao, máy quay cỡ côn trùng."""
    P.begin(S, far=far, exposure=exposure)
    S.unit, S.near = unit, near
    world, sc = S.sky(), bpy.context.scene
    old, sc.world = sc.world, world
    V.sky(stops, strength)
    sc.world = old


DAWN = [(0.0, (1.0, 0.46, 0.16)), (0.07, (0.86, 0.36, 0.20)), (0.20, (0.30, 0.20, 0.30)), (0.45, (0.050, 0.075, 0.19)), (1.0, (0.008, 0.016, 0.060))]


def base(x, y):
    """Mặt đất: cong đều mọi phía nên có chân trời như hành tinh, gợn đồi rất thấp."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    return -(x ** 2 + (y - BITE[1]) ** 2) / (2 * RAD) + 1.1 * (P.fbm(x / 13 + 5, y / 13, 2, 3) - 0.5)


def ground(x, y):
    return float(base(np.array(x), np.array(y)))


def swell(x, y, high=4.2, wide=6.2):
    """Vết sưng: đỉnh bè, chân thoải."""
    r = np.hypot(np.asarray(x) - BITE[0], np.asarray(y) - BITE[1]) / wide
    return high * np.exp(-r ** 2.6)


def tubes(name, pts, width, mat, lift=None, seg=7):
    """Sợi thành lưới thật (để có thể phồng, nghiêng theo mặt đất). lift = độ dời từng điểm → shape key "swell"."""
    n, k = pts.shape[:2]
    tan = H.unit(np.gradient(pts, axis=1))
    side = H.unit(np.cross(tan, np.array([0.13, 0.97, 0.21])))
    up = np.cross(side, tan)
    rad = width * (1 - 0.82 * np.linspace(0, 1, k) ** 1.6)[None, :, None, None]
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)[None, None, :, None]
    co = pts[:, :, None] + (side[:, :, None] * np.cos(a) + up[:, :, None] * np.sin(a)) * rad
    q, i, j = (g.ravel() for g in np.meshgrid(np.arange(n), np.arange(k - 1), np.arange(seg), indexing="ij"))
    at = lambda i_, j_: (q * k + i_) * seg + j_ % seg
    ob = P.put(name, P.quads(name, co.reshape(-1, 3), np.stack([at(i, j), at(i, j + 1), at(i + 1, j + 1), at(i + 1, j)], 1), mat))
    if lift is not None:
        shape(ob, "swell", (co + lift[:, :, None]).reshape(-1, 3))
    return ob


def shape(ob, name, co):
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    key = ob.shape_key_add(name=name)
    key.data.foreach_set("co", np.asarray(co, np.float32).ravel())
    key.value = 0.0
    return key


def skin(name, inflamed=None):
    """Da người cỡ macro. inflamed = Value node để vết sưng ửng đỏ dần (đọc thuộc tính `hot`)."""
    m = V._skin()
    m.name = Q.tagged(name)
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "hot"
    gain = nt.nodes.new("ShaderNodeValue")
    gain.outputs[0].default_value = 0.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (0.74, 0.115, 0.075, 1)
    nt.links.new(P._m(nt, "MULTIPLY", at.outputs["Fac"], gain.outputs[0], clamp=True), mix.inputs[0])
    nt.links.new(src, mix.inputs[6])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m, gain


def planet(S, *, seed=8, lane=None, hill=None, hole=False, sweat=60, sun=(-0.42, 1.0, 0.24), power=5.2, exposure=-0.35, hairs=1500, motes=True, stops=DAWN, strength=0.75):
    """Mặt da làm hành tinh lúc bình minh. lane = hàm(x, y) → True ở nơi không có lông (đường bay). hill = hàm(khung) → 0..1 độ sưng."""
    scene(S, stops, strength, exposure)
    V.sun(sun, power, (1.0, 0.66, 0.38), 1.6)
    V.sun((0.8, -0.5, 0.75), 0.75, (0.42, 0.58, 1.0), 12)                          # ánh trời lạnh đỡ phía khuất nắng
    rnd = np.random.RandomState(seed)
    r, w = 66 * np.sqrt(rnd.uniform(0, 1, hairs)), rnd.uniform(0, 2 * math.pi, hairs)
    hx, hy = r * np.cos(w), BITE[1] + r * np.sin(w)
    keep = np.hypot(hx - BITE[0], hy - BITE[1]) > (1.7 if hill is None else 1.2)
    if lane:
        keep &= ~lane(hx, hy)
    hx, hy = hx[keep], hy[keep]
    fine = np.arange(-17, 17, 0.12)
    far = 17 + np.cumsum(0.12 * 1.035 ** np.arange(82))
    xs = np.concatenate([-far[::-1], fine, far])
    ys = xs + BITE[1]
    X, Y = np.meshgrid(xs, ys)
    Zm = base(X, Y) + 0.10 * (P.fbm(X * 1.1, Y * 1.1, 6, 4) - 0.5)
    for x, y in zip(hx, hy, strict=True):                                          # gò nhỏ và lỗ quanh từng gốc lông
        i, j = np.searchsorted(xs, (x - 1.6, x + 1.6)), np.searchsorted(ys, (y - 1.6, y + 1.6))
        s = np.s_[j[0]:j[1], i[0]:i[1]]
        d2 = (X[s] - x) ** 2 + (Y[s] - y) ** 2
        Zm[s] += 0.22 * np.exp(-d2 / 0.40) - 0.10 * np.exp(-d2 / 0.030)
    if hole:
        d2 = (X - BITE[0]) ** 2 + (Y - BITE[1]) ** 2
        Zm += 0.10 * np.exp(-d2 / 0.35) - 0.42 * np.exp(-d2 / 0.022)
    mat, gain = skin("skin")
    land = P.field("skin", xs, ys, Zm, mat)
    hot = np.exp(-(np.hypot(X, Y - BITE[1]) / 7.4) ** 3) * (0.72 + 0.28 * P.fbm(X * 0.5, Y * 0.5, 4, 4))
    if hole:
        hot = np.maximum(hot, 1.6 * np.exp(-((X - BITE[0]) ** 2 + (Y - BITE[1]) ** 2) / 0.05))
    land.data.attributes.new("hot", "FLOAT", "POINT").data.foreach_set("value", hot.astype(np.float32).ravel())
    if hole and hill is None:
        gain.outputs[0].default_value = 0.30
    n, k = len(hx), 14
    t = np.linspace(0, 1, k)[None, :, None]
    ln = rnd.uniform(6.0, 13.0, n)
    lean = H.unit(np.stack([rnd.normal(0.42, 0.28, n), rnd.normal(0.30, 0.25, n), np.full(n, 0.95)], 1))
    root = np.stack([hx, hy, base(hx, hy) + 0.05], 1)
    bend = np.stack([rnd.normal(0.55, 0.3, n), rnd.normal(0.35, 0.3, n), np.full(n, -0.42)], 1)
    pts = root[:, None] + lean[:, None] * ln[:, None, None] * t + bend[:, None] * ln[:, None, None] * 0.55 * t ** 2
    fibre = V.hair_mat(Q.tagged("armhair"), (0.040, 0.016, 0.008), 0.20)
    if hill:
        up = swell(X, Y)
        S.value(shape(land, "swell", np.stack([X, Y, Zm + up], -1).reshape(-1, 3)), "value", hill)
        S.value(gain.outputs[0], "default_value", lambda g: 0.95 * hill(g))
        near = np.hypot(hx - BITE[0], hy - BITE[1]) < 13
        e = 0.05
        gx = (swell(hx + e, hy) - swell(hx - e, hy)) / (2 * e)
        gy = (swell(hx, hy + e) - swell(hx, hy - e)) / (2 * e)
        rise = (pts - root[:, None])[:, :, 2]
        lift = np.stack([-gx[:, None] * rise * 0.75, -gy[:, None] * rise * 0.75, np.repeat(swell(hx, hy)[:, None], k, 1)], -1)   # lông đổ theo sườn dốc
        stem = tubes("hillhair", pts[near], 0.085, R.solid(Q.tagged("stem"), (0.030, 0.013, 0.007), rough=0.28, coat=0.5), lift[near])
        S.value(stem.data.shape_keys.key_blocks["swell"], "value", hill)
        pts = pts[~near]
    H.strands(pts, 0.085, fibre, name=Q.tagged("armhair"), taper=0.80)
    if not hill:
        m = 4200
        fx, fy = rnd.uniform(-20, 20, m), rnd.uniform(-4, 36, m)
        dx, dy = fx - BITE[0], fy - BITE[1]                                        # chừa trống chỗ đốt và phía máy quay, lông tơ không che vòi
        fx, fy = (q[~((np.hypot(dx, dy) < 1.0) | ((np.abs(dx + 0.3) < 1.7) & (dy > -2.8) & (dy < 0.4)))] for q in (fx, fy))
        m = len(fx)
        r2 = np.stack([fx, fy, base(fx, fy)], 1)
        d2 = H.unit(np.stack([rnd.normal(0.6, 0.3, m), rnd.normal(0.3, 0.3, m), np.full(m, 0.55)], 1))
        t2 = np.linspace(0, 1, 6)[None, :, None]
        H.strands(r2[:, None] + d2[:, None] * rnd.uniform(0.5, 1.7, m)[:, None, None] * t2 - Z[None, None] * 0.25 * t2 ** 2, 0.011, V.hair_mat(Q.tagged("fuzz"), (0.75, 0.52, 0.32), 0.3), name=Q.tagged("fuzz"))
    water = R.solid(Q.tagged("sweat"), (1, 1, 1), rough=0.02, trans=1.0, ior=1.33)
    for q in range(sweat):
        x, y, rr = rnd.uniform(-13, 13), rnd.uniform(3, 34), rnd.uniform(0.14, 0.34) * (1.7 if q % 9 == 0 else 1)
        if math.hypot(x - BITE[0], y - BITE[1]) < 2.2:
            continue
        bead = R.ball((x, y, ground(x, y) + rr * 0.30), rr, water, 32)
        bead.scale = (bead.scale[0], bead.scale[1], bead.scale[2] * 0.72)
        bead.visible_shadow = False
    if motes:                                                                      # bụi bắt nắng ngoài nét, trông như sao
        for c, gl in (((1.0, 0.80, 0.55), 5.0), ((0.60, 0.78, 1.0), 4.0)):
            R.dots(Q.tagged(f"motes{gl}"), [((rnd.uniform(-1, 1) * (y := rnd.uniform(60, 240)), y, rnd.uniform(0.12, 1.1) * y), rnd.uniform(0.10, 0.34)) for _ in range(80)], R.solid(Q.tagged(f"mote{gl}"), c, glow=gl))
    return land


# ---------------------------------------------------------------- thân của chính mình
def leg(name, pts, radii, dark, pale, parent, bands=(0.22, 0.62, 0.93), hair=700, seed=7):
    """Một chân côn trùng: ba đốt, khoang trắng, lông tơ. pts = 4 điểm khớp."""
    obs = []
    for q, (a, b) in enumerate(zip(pts, pts[1:], strict=False)):
        a, b, r0, r1 = np.asarray(a, float), np.asarray(b, float), radii[q], radii[q + 1]
        seg = V.limb(f"{name}{q}", [a, b], [r0, r1], dark, seg=16, rings=20)
        obs.append(seg)
        if hair:
            obs.append(V.fur(seg, hair, r0 * 0.5, 0.0055, Q.mats_get("leghair") or dark, along=b - a, lift=0.42, droop=0.0, seed=seed + q, steps=4))
        d = (b - a) / np.linalg.norm(b - a)
        for u in bands:
            e, w = a + (b - a) * u, d * np.linalg.norm(b - a) * 0.055
            rr = (r0 + (r1 - r0) * u) * 1.15
            obs.append(V.limb(f"{name}b{q}{u}", [e - w, e + w], [rr, rr], pale, seg=16))
        obs.append(R.ball(tuple(b), r1 * 1.18, dark, 20))
    for ob in obs:
        ob.parent = parent
    return obs


def chitin():
    return (R.solid(Q.tagged("leg"), (0.030, 0.020, 0.016), rough=0.32, coat=0.5, noise=0.5, scale=14), R.solid(Q.tagged("band"), (0.78, 0.74, 0.66), rough=0.55, noise=0.4, scale=20))


def empty(name, parent=None, at=(0, 0, 0)):
    ob = bpy.data.objects.new(Q.tagged(name), None)
    bpy.context.collection.objects.link(ob)
    ob.parent, ob.location = parent, at
    return ob


def me(S, reach=None, scale=1.0, hair=900):
    """Mình là con muỗi: hai chân trước, vòi, hai râu lông ở rìa khung. reach = hàm(khung) → 0 (co chân lúc bay) … 1 (duỗi ra bám đất)."""
    dark, pale = chitin()
    body = empty("me")
    S.me, S.me_scale = body, scale
    for s in (-1, 1):
        hip = empty(f"hip{s}", body, (1.05 * s, 0.5, -1.7))
        leg(f"fore{s}", [(0, 0, 0), (0.70 * s, 2.2, 1.80), (0.10 * s, 4.5, 0.15), (-0.10 * s, 6.4, -0.22)], (0.20, 0.145, 0.090, 0.050), dark, pale, hip, hair=hair, seed=7 + s)
        if reach:
            S.move(hip, lambda g, s=s: Matrix.Translation((1.05 * s, 0.5, -1.7)) @ Matrix.Rotation(lerp(0.10, -0.26, reach(g)) + 0.035 * math.sin(g * 0.55 + s), 4, "X") @ Matrix.Rotation(0.05 * s * math.sin(g * 0.31), 4, "Z"))
        pts = np.array([(0.42 * s, 0.4, 0.30), (1.05 * s, 2.0, 1.30), (2.05 * s, 4.2, 1.95)])
        horn = V.limb(f"horn{s}", pts, [0.050, 0.034, 0.012], dark, seg=10)
        horn.parent = body
        t = np.repeat(np.linspace(0.12, 0.97, 11), 12)
        a = np.tile(np.linspace(0, 2 * math.pi, 12, endpoint=False), 11)
        on = (1 - t)[:, None] ** 2 * pts[0] + 2 * (t * (1 - t))[:, None] * (2 * pts[1] - (pts[0] + pts[2]) / 2) + t[:, None] ** 2 * pts[2]
        out = np.stack([np.cos(a), 0.45 + 0 * a, np.sin(a)], 1) * (0.62 * (1 - 0.55 * t))[:, None]
        H.strands(on[:, None] + out[:, None] * np.linspace(0, 1, 5)[None, :, None], 0.008, dark, name=Q.tagged(f"whorl{s}")).parent = body
    beak = V.limb("proboscis", [(0, 0.7, -1.05), (0, 2.4, -1.35), (0, 4.1, -1.85)], [0.15, 0.105, 0.055], dark, seg=18)
    beak.parent = body
    return body


# ---------------------------------------------------------------- con muỗi nhìn từ ngoài
def bug(S, *, full, flap, root, tuck=None):
    """Cả con muỗi cái (dài ~6 mm). full(khung) 0..1 = bụng đầy máu; flap(khung) 0..1 = đang vỗ cánh; root(khung) → Matrix; tuck(khung) 0..1 = chân buông khi bay."""
    dark, pale = chitin()
    hull = empty("bug")
    S.move(hull, root)
    had = set(bpy.data.objects)
    shell = R.solid(Q.tagged("thorax"), (0.085, 0.052, 0.034), rough=0.42, coat=0.35, noise=0.7, scale=9)
    eye = R.solid(Q.tagged("eye"), (0.018, 0.045, 0.040), rough=0.16, coat=1.0, metal=0.55, noise=0.9, scale=26)
    th = V.limb("chest", [(0, -0.75, 1.62), (0, 0.0, 2.02), (0, 0.72, 1.72)], [0.36, 0.66, 0.30], shell, seg=40, rings=22)
    V.fur(th, 2600, 0.20, 0.0085, V.hair_mat(Q.tagged("scales"), (0.62, 0.50, 0.32), 0.4), along=(0, -1, 0.2), lift=0.35, droop=0.0, steps=4)
    R.ball((0, 1.02, 1.62), 0.25, shell, 32)
    for s in (-1, 1):
        R.ball((0.165 * s, 1.10, 1.64), 0.215, eye, 48)
        pts = np.array([(0.09 * s, 1.24, 1.74), (0.36 * s, 1.95, 2.02), (0.72 * s, 2.55, 2.00)])
        V.limb(f"ant{s}", pts, [0.026, 0.018, 0.007], dark, seg=8)
        t, a = np.repeat(np.linspace(0.15, 0.95, 9), 10), np.tile(np.linspace(0, 2 * math.pi, 10, endpoint=False), 9)
        on = (1 - t)[:, None] ** 2 * pts[0] + 2 * (t * (1 - t))[:, None] * (2 * pts[1] - (pts[0] + pts[2]) / 2) + t[:, None] ** 2 * pts[2]
        out = np.stack([np.cos(a), 0.35 + 0 * a, np.sin(a)], 1) * 0.20
        H.strands(on[:, None] + out[:, None] * np.linspace(0, 1, 4)[None, :, None], 0.0045, dark, name=Q.tagged(f"wh{s}"))
        V.limb(f"palp{s}", [(0.06 * s, 1.22, 1.52), (0.09 * s, 1.58, 1.36)], [0.032, 0.020], dark, seg=8)
        for q, (hy, kx, ky, kz, fx, fy) in enumerate(((0.34, 1.25, 1.30, 2.55, 1.95, 2.60), (0.02, 1.75, 0.10, 2.80, 3.10, 0.30), (-0.30, 1.55, -1.10, 3.05, 2.55, -3.30))):
            hip = empty(f"hip{s}{q}", hull, (0.30 * s, hy, 1.48))
            j = [(0, 0, 0), ((kx - 0.3) * s, ky - hy, kz - 1.48), ((fx - 0.45) * s, (ky + 2 * fy) / 3 - hy, 0.55 - 1.48), (fx * s, fy - hy, 0.03 - 1.48)]
            leg(f"l{s}{q}", j, (0.070, 0.048, 0.034, 0.018), dark, pale, hip, hair=260, seed=3 * q + s + 2)
            if tuck:
                S.move(hip, lambda g, s=s, q=q, hy=hy: Matrix.Translation((0.30 * s, hy, 1.48)) @ Matrix.Rotation(tuck(g) * s * (0.42 + 0.05 * math.sin(g * 0.4 + q)), 4, "Y") @ Matrix.Rotation(tuck(g) * (0.10, 0.0, 0.30)[q], 4, "X"))
    V.limb("beak", [(0, 1.20, 1.50), (0, 1.52, 0.86), (0, 1.70, 0.05)], [0.055, 0.045, 0.030], dark, seg=14)
    # bụng: bảy đốt, màng giữa các đốt giãn ra khi đầy máu
    nu, nv = 110, 48
    u, a = np.linspace(0, 1, nu), np.linspace(0, 2 * math.pi, nv, endpoint=False)
    ring = 1 + 0.055 * np.abs(np.sin(u * math.pi * 7)) ** 0.6
    ends = np.clip(np.sin(np.clip(u * 1.02, 0, 1) * math.pi) ** 0.42, 0.02, 1)

    def belly(fat, ln, drop):
        rad = lerp(0.235, 0.62, fat) * ends * ring * (1 - 0.30 * u * (1 - 0.5 * fat))
        y, z = -0.62 - ln * u, 1.70 - drop * u ** 1.3
        return np.stack([rad[:, None] * np.cos(a)[None], np.repeat(y[:, None], nv, 1), z[:, None] + rad[:, None] * np.sin(a)[None] * lerp(0.9, 1.0, fat)], -1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nu - 1), np.arange(nv), indexing="ij"))
    f = np.stack([i * nv + j, (i + 1) * nv + j, (i + 1) * nv + (j + 1) % nv, i * nv + (j + 1) % nv], 1)
    m, nt, p = R._nodes(Q.tagged("belly"))
    at, along = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name, along.attribute_name = "plate", "along"
    level = nt.nodes.new("ShaderNodeValue")
    red = P._m(nt, "MULTIPLY", P._m(nt, "ADD", P._m(nt, "SUBTRACT", level.outputs[0], along.outputs["Fac"]), 0.04), 9.0, clamp=True)
    mix, over = (nt.nodes.new("ShaderNodeMix") for _ in range(2))
    mix.data_type = over.data_type = "RGBA"
    mix.inputs[6].default_value, mix.inputs[7].default_value = (0.30, 0.20, 0.12, 1), (0.50, 0.006, 0.006, 1)
    over.inputs[7].default_value = (0.035, 0.022, 0.018, 1)
    for s_, d in ((red, mix.inputs[0]), (mix.outputs[2], over.inputs[6]), (at.outputs["Fac"], over.inputs[0]), (over.outputs[2], p.inputs["Base Color"]), (over.outputs[2], p.inputs["Emission Color"])):
        nt.links.new(s_, d)
    p.inputs["Emission Strength"].default_value = 0.35
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value = 0.22, 0.8
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.6, 0.25
    ab = P.put("belly", P.quads("belly", belly(0, 2.15, 0.55), f, m))
    stripe = (np.abs(np.sin(u * math.pi * 7)) > 0.50).astype(float)[:, None] * (np.sin(a)[None] > 0.15)
    ab.data.attributes.new("plate", "FLOAT", "POINT").data.foreach_set("value", (0.92 * stripe).astype(np.float32).ravel())
    ab.data.attributes.new("along", "FLOAT", "POINT").data.foreach_set("value", np.repeat(u, nv).astype(np.float32))
    S.value(shape(ab, "swell", belly(1, 2.75, 0.95)), "value", full)
    S.value(level.outputs[0], "default_value", lambda g: 1.15 * min(1.0, full(g) * 1.35))
    # cánh: màng trong có gân
    vein, film_ = R.solid(Q.tagged("wingvein"), (0.10, 0.065, 0.04), rough=0.5), R.solid(Q.tagged("wing"), (0.85, 0.80, 0.70), rough=0.12, alpha=0.20, coat=1.0)
    for s in (-1, 1):
        hinge = empty(f"hinge{s}", hull, (0.24 * s, 0.05, 2.36))
        t = np.linspace(0, 1, 40)
        half = 0.40 * np.sin(math.pi * np.clip(t, 0, 1) ** 0.85) ** 0.6 + 0.02
        co = np.concatenate([np.stack([half * v_, -3.2 * t, 0.05 * np.sin(5 * t)], 1) for v_ in np.linspace(-1, 1, 9)])
        ii, jj = (q.ravel() for q in np.meshgrid(np.arange(8), np.arange(39), indexing="ij"))
        sheet = P.put(f"wing{s}", P.quads(f"wing{s}", co, np.stack([ii * 40 + jj, ii * 40 + jj + 1, (ii + 1) * 40 + jj + 1, (ii + 1) * 40 + jj], 1), film_))
        lines = [R.tube(f"rib{s}{v_}", [(half[q] * v_, -3.2 * t[q], 0.05 * math.sin(5 * t[q])) for q in range(0, 40, 3)], 0.013, vein, res=2, bevel=3) for v_ in (-1.0, -0.62, -0.25, 0.15, 0.55, 1.0)]
        for ob in (sheet, *lines):
            ob.parent = hinge

        def wing(g, s=s):
            k = flap(g)
            beat = math.sin(g * 2.399 * 2.0 + 0.4)                                 # 600 nhịp/giây ngoài đời: mỗi khung một pha khác, nhoè thành quạt
            rest = Matrix.Rotation(-0.10 * s, 4, "Z") @ Matrix.Rotation(-0.10, 4, "X")
            fly = Matrix.Rotation(-s * 0.72 * beat, 4, "Y") @ Matrix.Rotation(s * 1.32, 4, "Z")
            return Matrix.Translation((0.24 * s, 0.05, 2.36)) @ (fly if k > 0.5 else rest)
        S.move(hinge, wing)
    for ob in set(bpy.data.objects) - had:
        if ob.parent is None:
            ob.parent = hull
    return hull


def cord(S, name, path, radius, mat, taper=0.35, n=26):
    """Ống mềm đổi dáng theo khung: path(khung) → (n, 3) điểm. Dùng cho mũi kim uốn cong, dòng nước bọt."""
    cu = bpy.data.curves.new(Q.tagged(name), "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, 6, True
    sp = cu.splines.new("NURBS")
    sp.points.add(n - 1)
    sp.use_endpoint_u, sp.order_u, sp.resolution_u = True, 4, 5
    for q in range(n):
        sp.points[q].radius = 1.0 if q < n - 5 else lerp(1.0, taper, (q - n + 5) / 4)
    for g, f in zip(S.film, S.frames, strict=True):
        co = np.asarray(path(g), float)
        for q in range(n):
            sp.points[q].co = (*co[q], 1.0)
            sp.points[q].keyframe_insert("co", frame=f)
    cu.materials.append(mat)
    ob = bpy.data.objects.new(Q.tagged(name), cu)
    bpy.context.collection.objects.link(ob)
    return ob


def aimed(p, d, scale=1.0, roll=0.0):
    """Matrix đặt vật tại p, trục Z của vật hướng theo d."""
    return Matrix.Translation(p) @ Vector(d).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z") @ Matrix.Scale(scale, 4)
