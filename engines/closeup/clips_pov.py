"""Look "POV": người xem LÀ con vật hay tế bào — ống kính rộng sát mặt đất, tay chân mình ở mép dưới khung, sương thể tích thật, vật liệu dày sợi.

Chạy thử: blender -b -P engines/closeup/render.py -- --clip pov_skin --out <thư mục> --n 90 --frames 0,45 --scale 50 --samples 64
pov_wood (mét): chuột rừng trên thảm rêu mùa thu. pov_skin (1 đơn vị = 1 mm): muỗi đậu trên cánh tay người, lông tay cao như rừng cây."""
import math

import bpy
import hair_shoes as H
import numpy as np
import places_kit as P
import rig as R
from mathutils import Quaternion, Vector

Z = np.array([0.0, 0.0, 1.0])


# ---------------------------------------------------------------- đồ nghề chung của look
def air(size, at, density, color=(1.0, 0.95, 0.86), forward=0.55):
    """Không khí có sương: khối tán xạ thật, nắng xuyên qua tán lá tự thành vệt."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    ob = bpy.context.object
    ob.name, ob.scale = "air", size
    m = bpy.data.materials.new("air")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, vol = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumeScatter")
    vol.inputs["Color"].default_value = (*color, 1)
    vol.inputs["Density"].default_value, vol.inputs["Anisotropy"].default_value = density, forward
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    m.cycles.homogeneous_volume = True
    ob.data.materials.append(m)
    bpy.context.scene.cycles.volume_bounces = 1
    return ob


def sun(direction, power, color=(1.0, 0.86, 0.66), size=0.8):
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = power, color, math.radians(size)
    ob = bpy.data.objects.new("sun", li)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (-Vector(direction)).to_track_quat("-Z", "Y")
    bpy.context.collection.objects.link(ob)
    return ob


def sky(stops, strength=1.0):
    """Trời theo độ cao: stops = [(sin góc cao 0..1, màu)]."""
    w = bpy.context.scene.world
    nt = w.node_tree
    tc, sep = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    bg = nt.nodes["Background"]
    nt.links.new(R._ramp(nt, sep.outputs["Z"], stops), bg.inputs[0])
    bg.inputs[1].default_value = strength


def hair_mat(name, color, rough=0.32, bright=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, h = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.name, h.parametrization = "Principled Hair BSDF", "COLOR"
    h.inputs["Roughness"].default_value, h.inputs["Radial Roughness"].default_value = rough, 0.45
    nt.links.new(h.outputs[0], out.inputs[0])
    H.shades(m, tuple(min(1.0, c * bright) for c in color))
    return m


def fur(ob, n, length, width, mat, *, along=(0, 1, 0), lift=0.45, droop=0.25, groups=0, pull=0.5, seed=1, want=None, steps=7, messy=0.16):
    """Lông mọc từ mặt lưới: ngả theo `along`, dài ngắn khác nhau, gom lọn. want(điểm, pháp tuyến) → nơi được mọc."""
    rnd = np.random.RandomState(seed)
    p, q = H.roots(ob, n, rnd, want)
    flow = np.asarray(along, float) - (q @ np.asarray(along, float))[:, None] * q
    d = H.unit(q * lift + H.unit(flow) * (1 - lift) + rnd.normal(0, messy, (n, 3)))
    ln = length * np.clip(rnd.normal(1.0, 0.22, n), 0.4, 1.6)[:, None, None]
    t = np.linspace(0, 1, steps)[None, :, None]
    pts = p[:, None] + d[:, None] * ln * t - Z[None, None] * ln * droop * t ** 2
    if groups:
        pts = H.clump(pts, rnd, min(groups, n), pull)
    return H.strands(pts, width, mat, name=f"{ob.name}_fur")


def limb(name, pts, radii, mat, seg=28, rings=10):
    """Khối tròn thuôn theo đường cong mượt (cẳng tay, ngón, chân côn trùng), kín hai đầu."""
    pts, radii = np.asarray(pts, float), np.asarray(radii, float)
    k = np.linspace(0, len(pts) - 1, rings * (len(pts) - 1) + 1)
    base = np.arange(len(pts))
    if len(pts) > 2:
        c = np.polyfit(base, pts, min(3, len(pts) - 1))
        line = np.stack([np.polyval(c[:, i], k) for i in range(3)], 1)
    else:
        line = np.stack([np.interp(k, base, pts[:, i]) for i in range(3)], 1)
    rad = np.interp(k, base, radii)
    cap = np.sin(np.linspace(0.15, math.pi / 2, 5))
    rad[:5], rad[-5:] = np.minimum(rad[:5], rad[:5] * cap), np.minimum(rad[-5:], rad[-5:] * cap[::-1])
    tan = H.unit(np.gradient(line, axis=0))
    side = H.unit(np.cross(tan, Z) + 1e-6)
    up = np.cross(side, tan)
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False)
    co = (line[:, None] + (side[:, None] * np.cos(a)[None, :, None] + up[:, None] * np.sin(a)[None, :, None]) * rad[:, None, None]).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(len(k) - 1), np.arange(seg), indexing="ij")
    i, j = i.ravel(), j.ravel()
    f = np.stack([i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j], 1)
    a_, b_, c_ = (co[f[:, q]] for q in range(3))                                   # mặt phải quay ra ngoài, nếu không lông mọc vào trong
    if (np.cross(b_ - a_, c_ - a_) * (a_ - line[i])).sum() < 0:
        f = f[:, ::-1]
    return P.put(name, P.quads(name, co, np.ascontiguousarray(f), mat))


def lids(cam, keys):
    """Mí mắt: khung đen mềm khép từ trên và dưới. keys = [(khung, độ mở 0..1)] — dùng để giấu chỗ nối cảnh."""
    m = bpy.data.materials.new("lids")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, tr, em, tc, sep = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ"))
    em.inputs[1].default_value = 0.0
    nt.links.new(tc.outputs["Window"], sep.inputs[0])
    y = P._m(nt, "ABSOLUTE", P._m(nt, "SUBTRACT", sep.outputs["Y"], 0.5))
    x = P._m(nt, "POWER", P._m(nt, "ABSOLUTE", P._m(nt, "SUBTRACT", sep.outputs["X"], 0.5)), 2.0)
    gap = nt.nodes.new("ShaderNodeValue")
    for f, v in keys:
        gap.outputs[0].default_value = v * 0.86 - 0.10
        gap.outputs[0].keyframe_insert("default_value", frame=f)
    edge = P._m(nt, "SUBTRACT", P._m(nt, "ADD", y, P._m(nt, "MULTIPLY", x, 0.45)), gap.outputs[0])
    nt.links.new(P._m(nt, "MULTIPLY", edge, 9.0, clamp=True), mix.inputs[0])
    for a, b in ((tr.outputs[0], mix.inputs[1]), (em.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    d = cam.data.clip_start * 3
    bpy.ops.mesh.primitive_plane_add(size=d * 6)
    ob = bpy.context.object
    ob.name, ob.parent, ob.location = "lids", cam, (0, 0, -d)
    ob.data.materials.append(m)
    for k in ("visible_diffuse", "visible_glossy", "visible_transmission", "visible_volume_scatter", "visible_shadow"):
        setattr(ob, k, False)
    return ob


def eyes(path, look, *, lens, fstop, frames, bob=0.0, step=9, near=0.002, focus=None):
    """Máy = mắt: đi qua các điểm (đường cong mượt), đầu nhấp nhô theo bước chân, nghiêng nhẹ khi rẽ. path/look = [(khung, điểm)]."""
    cd = bpy.data.cameras.new("eyes")
    cam = bpy.data.objects.new("eyes", cd)
    bpy.context.collection.objects.link(cam)
    sc = bpy.context.scene
    sc.camera = cam
    cd.lens, cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = lens, "VERTICAL", 36, near, 5000
    cd.dof.use_dof, cd.dof.aperture_fstop = True, fstop
    cam.rotation_mode = "QUATERNION"

    def at(keys, f):
        ts, v = [k[0] for k in keys], np.array([k[1] for k in keys], float)
        i = int(np.clip(np.searchsorted(ts, f, "right") - 1, 0, len(ts) - 2)) if len(ts) > 1 else 0
        if len(ts) == 1:
            return v[0]
        u = np.clip((f - ts[i]) / (ts[i + 1] - ts[i]), 0, 1)
        m0 = (v[i + 1] - v[max(0, i - 1)]) / 2
        m1 = (v[min(len(v) - 1, i + 2)] - v[i]) / 2
        return (2 * u ** 3 - 3 * u ** 2 + 1) * v[i] + (u ** 3 - 2 * u ** 2 + u) * m0 + (3 * u ** 2 - 2 * u ** 3) * v[i + 1] + (u ** 3 - u ** 2) * m1
    for f in range(-1, frames + 2):
        w = 2 * math.pi * f / step
        p = Vector(at(path, f)) + Vector((math.sin(w / 2) * bob * 0.6, 0, abs(math.sin(w / 2)) * bob))
        q = Vector(at(look, f))
        rot = (q - p).to_track_quat("-Z", "Y")
        roll = math.sin(w / 2) * (0.03 if bob else 0.008)
        cam.location, cam.rotation_quaternion = p, rot @ Quaternion((0, 0, 1), roll)
        cd.dof.focus_distance = ((Vector(at(focus, f)) if focus else q) - p).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
    sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.6
    return cam


# ---------------------------------------------------------------- rừng mùa thu
def _leaf(name, seed, lobes, colors):
    """Một chiếc lá thật: mép lượn thuỳ, gân giữa gập, rìa cong khô; mỗi bản sao một màu."""
    rnd = np.random.RandomState(seed)
    nu, nv = 27, 9
    u, v = np.linspace(0, 1, nu), np.linspace(-1, 1, nv)
    half = 0.30 * np.sin(math.pi * u ** 0.8) ** 0.75 * (1 + 0.32 * np.cos(lobes * 2 * math.pi * u)) + 0.006
    U, V = np.meshgrid(u, v, indexing="ij")
    x, y = V * half[:, None], U - 0.5
    z = np.abs(V) * half[:, None] * 0.45 + 0.16 * (U - 0.5) ** 2 * rnd.uniform(0.5, 2.2) + 0.05 * np.sin(6 * U + seed) * V + 0.02 * np.cos(lobes * 2 * math.pi * U) * V ** 2
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing="ij"))
    f = np.stack([i * nv + j, i * nv + j + 1, (i + 1) * nv + j + 1, (i + 1) * nv + j], 1)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    info, tc, sep = (nt.nodes.new(k) for k in ("ShaderNodeObjectInfo", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ"))
    base = R._ramp(nt, info.outputs["Random"], [(k / (len(colors) - 1), c) for k, c in enumerate(colors)])
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ax = P._m(nt, "ABSOLUTE", sep.outputs["X"])
    ribs = P._m(nt, "ABSOLUTE", P._m(nt, "SINE", P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", sep.outputs["Y"], P._m(nt, "MULTIPLY", ax, 0.9)), 36.0)))
    vein = P._m(nt, "MAXIMUM", P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", ax, 70.0), clamp=True), P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", ribs, 7.0), clamp=True))
    spots = R._noise(nt, R._coords(nt), 9, 8, 0.65)
    dirt = nt.nodes.new("ShaderNodeMix")
    dirt.data_type, dirt.blend_type = "RGBA", "MULTIPLY"
    dirt.inputs[0].default_value = 0.75
    nt.links.new(base, dirt.inputs[6])
    nt.links.new(R._ramp(nt, spots, [(0.36, (0.25, 0.16, 0.10)), (0.62, (1, 1, 1))]), dirt.inputs[7])
    light = nt.nodes.new("ShaderNodeMix")
    light.data_type = "RGBA"
    light.inputs[7].default_value = (0.75, 0.45, 0.16, 1)
    nt.links.new(P._m(nt, "MULTIPLY", vein, 0.45), light.inputs[0])
    nt.links.new(dirt.outputs[2], light.inputs[6])
    nt.links.new(light.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.42
    tr, mix = nt.nodes.new("ShaderNodeBsdfTranslucent"), nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(light.outputs[2], tr.inputs[0])
    mix.inputs[0].default_value = 0.35
    nt.links.new(p.outputs[0], mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Material Output"].inputs[0])
    R._bump(nt, p, vein, 0.5, 0.01)
    return P.put(name, P.quads(name, np.stack([x, y, z], -1).reshape(-1, 3), f, m))


def _trunk(name, at, r, h, seed, near):
    """Thân cây có vỏ nứt dọc nổi khối thật (lưới dày ở cây gần)."""
    na, nz = (420, 640) if near else (72, 90)
    a, z = np.linspace(0, 2 * math.pi, na, endpoint=False), np.linspace(-0.1, h, nz)
    A, H_ = np.meshgrid(a, z)
    wob = P.fbm(A * 1.6 + seed, H_ * 2.2, seed, 3) * 1.4
    ridge = np.abs(np.sin((A * 11 + wob * 5 + seed) * 1.0)) ** 0.55 * (0.45 + 0.55 * P.fbm(A * 7, H_ * 7, seed + 3, 4))
    flare = 1 + 0.9 * np.exp(-H_ / 0.22) * (0.75 + 0.25 * np.cos(A * 5 + seed))
    rad = r * flare * (1 - 0.018 * H_) + ridge * r * 0.16
    co = np.stack([at[0] + rad * np.cos(A) + 0.05 * np.sin(H_ * 0.6 + seed), at[1] + rad * np.sin(A), H_], -1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nz - 1), np.arange(na), indexing="ij"))
    f = np.stack([i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j], 1)
    m = bpy.data.materials.get("bark")
    if not m:
        m, nt, p = R._nodes("bark")
        n = R._noise(nt, R._coords(nt, (1, 1, 0.25)), 26, 10, 0.68)
        nt.links.new(R._ramp(nt, n, [(0.30, (0.030, 0.020, 0.013)), (0.52, (0.16, 0.115, 0.075)), (0.75, (0.34, 0.27, 0.19))]), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = 0.88
        R._bump(nt, p, n, 0.8, 0.012)
    return P.put(name, P.quads(name, co, f, m))


def _ground(x, y):
    mound = 0.055 * np.exp(-(x ** 2 / 0.030 + (y - 0.27) ** 2 / 0.035))
    return mound + 0.05 * (P.fbm(x * 1.6 + 3, y * 1.6, 5, 4) - 0.5) * np.clip((np.abs(y - 0.3) + np.abs(x)) * 1.5, 0, 1)


def _paw(side, root, wrist, hand, coat, skin, claw, seed):
    """Một chân trước của mình: cẳng tay lông dày, bàn tay hồng bốn ngón có móng."""
    s = side
    hide = R.solid("hide", (0.13, 0.055, 0.022), rough=0.9)
    arm = limb(f"arm{s}", [root, tuple((np.array(root) + wrist) / 2 + np.array([0.004 * s, 0, 0.004])), wrist], [0.0105, 0.0082, 0.0050], hide)
    axis = np.array(wrist) - root
    fur(arm, 42000, 0.0078, 0.000085, coat, along=axis, lift=0.24, droop=0.10, groups=1700, pull=0.60, seed=seed)
    limb(f"palm{s}", [wrist, tuple((np.array(wrist) + hand) / 2 + np.array([0, 0, 0.0015])), hand], [0.0052, 0.0050, 0.0036], skin)
    d = np.array(hand) - wrist
    d /= np.linalg.norm(d)
    for k, spread in enumerate((-0.85, -0.30, 0.26, 0.80)):
        o = np.array([math.cos(math.atan2(d[1], d[0]) - spread), math.sin(math.atan2(d[1], d[0]) - spread), 0])
        b = np.array(hand) + o * 0.0022
        ln = 0.0165 if k in (1, 2) else 0.0135
        tip = b + o * ln + np.array([0, 0, -0.0042])
        limb(f"finger{s}{k}", [b, b + o * ln * 0.5 + np.array([0, 0, 0.0022]), tip], [0.0019, 0.0015, 0.0013], skin, seg=16)
        limb(f"claw{s}{k}", [tip - o * 0.0006, tip + o * 0.0022 + np.array([0, 0, 0.0002]), tip + o * 0.0042 + np.array([0, 0, -0.0016])], [0.0010, 0.0007, 0.0001], claw, seg=10)
    back = limb(f"wristfur{s}", [np.array(wrist) - d * 0.004, wrist, np.array(wrist) + d * 0.005], [0.0060, 0.0061, 0.0056], skin)
    fur(back, 6000, 0.0040, 0.000070, coat, along=d, lift=0.16, droop=0.05, groups=400, seed=seed + 5, want=lambda c, n: n[:, 2] > 0.0)


def _strawberry(at, r):
    """Quả dâu dại: thịt quả ướt trong, hạt vàng nổi, đài lá xanh."""
    a, b = np.meshgrid(np.linspace(0, math.pi, 60), np.linspace(0, 2 * math.pi, 90, endpoint=False), indexing="ij")
    rad = np.sin(a) ** 0.8 * (1 - 0.28 * np.cos(a)) * 0.86
    co = np.stack([rad * np.cos(b), rad * np.sin(b), -np.cos(a) * 1.12], -1)
    k = np.arange(150)
    t, w = np.arccos(1 - 2 * (k + 0.5) / 150), k * 2.39996
    sr = np.sin(t) ** 0.8 * (1 - 0.28 * np.cos(t)) * 0.86
    seeds = np.stack([sr * np.cos(w), sr * np.sin(w), -np.cos(t) * 1.12], -1)
    near = np.min(np.linalg.norm(co.reshape(-1, 1, 3) - seeds[None], axis=2), axis=1).reshape(a.shape)
    co = co * (1 - 0.075 * np.exp(-(near / 0.075) ** 2))[..., None]
    n = co.shape[1]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(59), np.arange(n), indexing="ij"))
    f = np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], 1)
    red = R.flesh("berry", (0.42, 0.006, 0.004), (0.72, 0.020, 0.010), wet=0.9, rough=0.22, sss=0.5, radius=(1, 0.12, 0.06), sss_scale=0.006, scale=60, bump=0.15, dist=0.0004)
    turn = np.array([[1, 0, 0], [0, 0.5, -0.866], [0, 0.866, 0.5]])
    put = lambda q: (q @ turn.T) * r + at
    P.put("berry", P.quads("berry", put(co.reshape(-1, 3)), f, red))
    gold = R.solid("seed", (0.80, 0.52, 0.12), rough=0.35, coat=0.4)
    R.dots("seeds", [(tuple(q), r * 0.045) for q in put(seeds * 0.965)], gold, seg=1)
    green = R.solid("calyx", (0.10, 0.24, 0.035), rough=0.5, noise=0.4, scale=300)
    for k in range(7):
        w = k * 0.9
        p = np.array([[0, 0, 1.06], [0.45 * math.cos(w), 0.45 * math.sin(w), 1.16], [0.9 * math.cos(w), 0.9 * math.sin(w), 0.98]])
        limb(f"calyx{k}", put(p), [r * 0.13, r * 0.12, r * 0.012], green, seg=10)
    limb("stalk", put(np.array([[0, 0, 1.0], [0.1, 0, 1.6], [0.5, 0.1, 2.0]])), [r * 0.07, r * 0.055, r * 0.05], green, seg=10)


def pov_wood(n):
    sc = bpy.context.scene
    sc.view_settings.exposure = 0.0
    sc.view_settings.look = "AgX - High Contrast"
    sky([(0.0, (0.90, 0.80, 0.60)), (0.12, (0.86, 0.86, 0.80)), (0.45, (0.42, 0.62, 0.90)), (1.0, (0.14, 0.34, 0.78))], 1.15)
    sun((-0.30, 1.0, 0.72), 24.0, (1.0, 0.82, 0.54))
    air((60, 60, 14), (0, 28, 6.0), 0.034)
    rnd = np.random.RandomState(4)
    soil = R.solid("soil", (0.050, 0.030, 0.018), rough=0.95, noise=0.8, scale=60)
    xs, ys = P.spread(0.5, 0.006, 22), P.spread(0.6, 0.006, 30) + 0.35
    P.field("ground", xs, ys, _ground(*np.meshgrid(xs, ys)), soil)
    # rêu: thảm sợi ngắn, chen dày, gom chùm trên gò đất trước mặt
    gx, gy = np.linspace(-0.36, 0.36, 150), np.linspace(-0.12, 0.72, 170)
    X, Y = np.meshgrid(gx, gy)
    base = R.solid("mossbed", (0.030, 0.055, 0.010), rough=0.95)
    bed = P.field("moss", gx, gy, _ground(X, Y) + 0.004 + 0.009 * P.fbm(X * 45, Y * 45, 9, 3), base)
    edge = lambda c, q: ((c[:, 0] / 0.175) ** 2 + ((c[:, 1] - 0.22) / 0.21) ** 2 + 0.5 * (P.fbm(c[:, 0] * 14, c[:, 1] * 14, 3, 3) - 0.5)) < 1
    fur(bed, 230000, 0.0070, 0.00020, hair_mat("moss", (0.17, 0.34, 0.022), 0.50, 1.0), along=(0, 0.2, 1), lift=0.75, droop=-0.12, groups=9000, pull=0.45, messy=0.42, steps=4, want=edge)
    # thảm lá: ba dáng lá × nhiều màu, gần thì dày và to
    tones = [(0.42, 0.055, 0.012), (0.62, 0.16, 0.018), (0.72, 0.34, 0.040), (0.34, 0.15, 0.055), (0.55, 0.075, 0.016), (0.80, 0.48, 0.070)]
    for k, lobes in enumerate((3, 5, 0)):
        leaf = _leaf(f"leaf{k}", 11 + k, lobes, tones[k:] + tones[:k])
        spots = []
        for count, reach, size in ((900, 1.3, 0.075), (2600, 5, 0.095), (9000, 20, 0.14)):
            x, y = rnd.uniform(-reach, reach, count), rnd.uniform(-0.15, reach * 1.3, count)
            clear = (x / 0.165) ** 2 + ((y - 0.21) / 0.20) ** 2 < 1
            z = _ground(x, y) + rnd.uniform(0.002, 0.030, count)
            for q in np.nonzero(~clear)[0]:
                spots.append((x[q], y[q], z[q], rnd.uniform(0, 6.28), size * rnd.uniform(0.7, 1.25), rnd.normal(0, 0.42), rnd.normal(0, 0.42)))
        P.scatter(f"litter{k}", leaf, spots)
        P.scatter(f"falling{k}", leaf, [(rnd.uniform(-1.3, 1.3), rnd.uniform(0.9, 4.0), rnd.uniform(0.15, 1.9), rnd.uniform(0, 6), 0.05, rnd.uniform(-2, 2), rnd.uniform(-2, 2)) for _ in range(9)])
    # cây: vài thân gần có vỏ nổi khối, rừng xa mờ dần trong sương, tán lá vàng
    for k, (x, y, r) in enumerate(((-1.05, 2.5, 0.13), (1.15, 3.6, 0.16), (0.42, 6.6, 0.15))):
        _trunk(f"trunk{k}", (x, y), r, 9, k + 2, k < 2)
    for k in range(64):
        y = rnd.uniform(8, 34)
        _trunk(f"far{k}", (rnd.uniform(-0.62, 0.62) * y, y), rnd.uniform(0.07, 0.17), 13, k + 20, False)
    crown = P.tree("oak", "autumn", 3, 15000)
    crowns = [(rnd.uniform(-0.7, 0.7) * y, y, 0, rnd.uniform(0, 6), rnd.uniform(0.75, 1.15)) for y in rnd.uniform(9, 28, 9)]
    saplings = [(x, y, -0.05, k, s) for k, (x, y, s) in enumerate(((-1.6, 3.8, 0.20), (1.7, 4.8, 0.24), (0.35, 7.0, 0.22)))]
    for part, me in zip("wl", crown, strict=True):
        P.scatter(f"crowns_{part}", P.put(f"crown_{part}", me), crowns + saplings)
    # dương xỉ sau gò rêu
    fern = P._leafmat("fernleaf", (0.10, 0.22, 0.03), (0.22, 0.38, 0.05))
    for k in range(9):
        w = math.pi * (0.06 + 0.11 * k)
        tip = np.array([math.cos(w) * 0.26, 0.86 + 0.05 * math.sin(k), 0.13 + 0.10 * math.sin(w)])
        mid = np.array([tip[0] * 0.5, 0.84, 0.20 + 0.08 * math.sin(w)])
        root = np.array([0, 0.84, 0.02])
        t = np.linspace(0, 1, 26)[:, None]
        spine = (1 - t) ** 2 * root + 2 * t * (1 - t) * mid + t ** 2 * tip
        limb(f"frond{k}", [root, mid, tip], [0.0022, 0.0016, 0.0006], fern, seg=8)
        side = H.unit(np.cross(np.gradient(spine, axis=0), [0, -1, 0.3]))
        ln = 0.055 * np.sin(np.linspace(0.25, math.pi, 26)) + 0.004
        v, f = [], []
        for i in range(2, 26):
            along = (spine[i] - spine[i - 1]) / np.linalg.norm(spine[i] - spine[i - 1])
            for s in (-1, 1):
                b, e = len(v), spine[i] + side[i] * s * ln[i] + along * ln[i] * 0.45
                v += [tuple(spine[i] - along * 0.005), tuple((spine[i] + e) / 2 + along * 0.006), tuple(e), tuple((spine[i] + e) / 2 - along * 0.006)]
                f.append((b, b + 1, b + 2, b + 3))
        R.mesh_from(f"leaflets{k}", v, f, fern, smooth=False)
    # mình: hai chân trước đặt trên rêu, quả dâu ở ngay trước mặt
    coat = hair_mat("coat", (0.20, 0.060, 0.014), 0.30, 1.0)
    pink = R.flesh("pink", (0.56, 0.22, 0.17), (0.80, 0.42, 0.34), wet=0.15, rough=0.42, sss=0.6, sss_scale=0.003, scale=500, bump=0.4, dist=0.0002)
    claw = R.solid("claw", (0.75, 0.60, 0.48), rough=0.25, coat=0.5)
    top = lambda x, y: float(_ground(np.array(x), np.array(y))) + 0.012
    for s in (-1, 1):
        w, h = (0.026 * s, 0.196), (0.0235 * s, 0.210)
        _paw(s, (0.046 * s, 0.112, top(0.046, 0.112) + 0.010), (*w, top(*w) + 0.0055), (*h, top(*h) + 0.0030), coat, pink, claw, 30 + s)
    by = 0.262
    _strawberry(np.array([0.0, by, top(0, by) + 0.0125]), 0.0145)
    z0 = top(0, 0.1)
    cam = eyes([(0, (0.004, 0.066, z0 + 0.084)), (n - 1, (-0.002, 0.098, z0 + 0.074))], [(0, (0.0, 0.50, z0 + 0.058)), (n - 1, (0.0, 0.40, z0 + 0.042))],
               lens=21, fstop=10.0, frames=n, focus=[(0, (0, by, z0 + 0.03)), (n - 1, (0, by, z0 + 0.03))])
    lids(cam, [(0, 0.0), (4, 0.12), (13, 1.0), (int(n * 0.62), 1.0), (int(n * 0.62) + 3, 0.05), (int(n * 0.62) + 8, 1.0)])
    R.bloom(sc)


# ---------------------------------------------------------------- cánh tay người, nhìn từ một con muỗi
def _skin(seed=2, tone=((0.34, 0.125, 0.065), (0.60, 0.29, 0.175))):
    m, nt, p = R._nodes("skin")
    v = R._coords(nt)
    broad, fine = R._noise(nt, v, 0.22, 6, 0.6), R._noise(nt, v, 5.0, 8, 0.65)
    cells = nt.nodes.new("ShaderNodeTexVoronoi")
    cells.feature = "DISTANCE_TO_EDGE"
    cells.inputs["Scale"].default_value = 1.35
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "MULTIPLY_ADD"
    wn = nt.nodes.new("ShaderNodeTexNoise")
    wn.inputs["Scale"].default_value = 0.8
    nt.links.new(v, wn.inputs["Vector"])
    nt.links.new(wn.outputs["Color"], warp.inputs[0])
    warp.inputs[1].default_value = (0.7, 0.7, 0.0)
    nt.links.new(v, warp.inputs[2])
    nt.links.new(warp.outputs[0], cells.inputs["Vector"])
    plate = P._m(nt, "POWER", P._m(nt, "MULTIPLY", cells.outputs["Distance"], 5.0, clamp=True), 0.45)
    nt.links.new(R._ramp(nt, P._m(nt, "ADD", P._m(nt, "MULTIPLY", broad, 0.7), P._m(nt, "MULTIPLY", plate, 0.28)), [(0.34, tone[0]), (0.72, tone[1])]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Subsurface Weight"].default_value = 0.40, 0.75
    p.inputs["Subsurface Radius"].default_value, p.inputs["Subsurface Scale"].default_value = (1.0, 0.28, 0.13), 1.1
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.22, 0.28
    R._bump(nt, p, P._m(nt, "ADD", plate, P._m(nt, "MULTIPLY", fine, 0.35)), 0.85, 0.16)
    return m


def pov_skin(n):
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.75
    sc.view_settings.look = "AgX - High Contrast"
    sky([(0.0, (0.10, 0.17, 0.05)), (0.10, (0.42, 0.46, 0.16)), (0.32, (0.95, 0.72, 0.36)), (1.0, (0.52, 0.66, 0.86))], 0.85)
    sun((-0.75, 1.0, 0.50), 6.0, (1.0, 0.76, 0.48), 1.2)
    rnd = np.random.RandomState(8)
    # lỗ chân lông: gốc của từng sợi, da gồ quanh gốc
    m = 900
    hx, hy = rnd.uniform(-34, 34, m), rnd.uniform(-4, 120, m)
    lane = np.abs(hx - 3.2 * np.sin(hy / 15)) > 1.5                               # lối bay của muỗi
    hx, hy = hx[lane], hy[lane]
    base = lambda x, y: -x ** 2 / 78 + 1.1 * (P.fbm(x / 13 + 5, y / 13, 2, 3) - 0.5)
    xs, ys = P.spread(13, 0.11, 40, 1.05), np.concatenate([np.arange(-6, 34, 0.12), 34 + np.cumsum(0.12 * 1.02 ** np.arange(150))])
    X, Y = np.meshgrid(xs, ys)
    Zm = base(X, Y) + 0.10 * (P.fbm(X * 1.1, Y * 1.1, 6, 4) - 0.5)
    for x, y in zip(hx, hy, strict=True):
        i, j = np.searchsorted(xs, (x - 1.6, x + 1.6)), np.searchsorted(ys, (y - 1.6, y + 1.6))
        s = np.s_[j[0]:j[1], i[0]:i[1]]
        d2 = (X[s] - x) ** 2 + (Y[s] - y) ** 2
        Zm[s] += 0.22 * np.exp(-d2 / 0.40) - 0.10 * np.exp(-d2 / 0.030)
    P.field("skin", xs, ys, Zm, _skin())
    # lông tay: thân to dần về gốc, ngả một chiều, vài sợi rẽ ngang
    k, ln = 14, rnd.uniform(6.0, 13.0, len(hx))
    t = np.linspace(0, 1, k)[None, :, None]
    lean = H.unit(np.stack([rnd.normal(0.42, 0.28, len(hx)), rnd.normal(0.30, 0.25, len(hx)), np.full(len(hx), 0.95)], 1))
    root = np.stack([hx, hy, base(hx, hy) + 0.05], 1)
    bend = np.stack([rnd.normal(0.55, 0.3, len(hx)), rnd.normal(0.35, 0.3, len(hx)), np.full(len(hx), -0.42)], 1)
    pts = root[:, None] + lean[:, None] * ln[:, None, None] * t + bend[:, None] * ln[:, None, None] * 0.55 * t ** 2
    H.strands(pts, 0.085, hair_mat("armhair", (0.040, 0.016, 0.008), 0.20), name="armhair", taper=0.80)
    fuzz = 5200
    fx, fy = rnd.uniform(-20, 20, fuzz), rnd.uniform(-5, 60, fuzz)
    r2 = np.stack([fx, fy, base(fx, fy)], 1)
    d2 = H.unit(np.stack([rnd.normal(0.6, 0.3, fuzz), rnd.normal(0.3, 0.3, fuzz), np.full(fuzz, 0.55)], 1))
    t2 = np.linspace(0, 1, 6)[None, :, None]
    H.strands(r2[:, None] + d2[:, None] * rnd.uniform(0.5, 1.7, fuzz)[:, None, None] * t2 - Z[None, None] * 0.25 * t2 ** 2, 0.011, hair_mat("fuzz", (0.75, 0.52, 0.32), 0.3), name="fuzz")
    # mồ hôi: giọt căng tròn trên da
    water = R.solid("sweat", (1, 1, 1), rough=0.02, trans=1.0, ior=1.33)
    for q in range(150):
        x, y, r = rnd.uniform(-11, 11), rnd.uniform(2, 46), rnd.uniform(0.14, 0.36) * (1.7 if q % 9 == 0 else 1)
        bead = R.ball((x, y, float(base(np.array(x), np.array(y))) + r * 0.30), r, water, 40)
        bead.scale = (bead.scale[0], bead.scale[1], bead.scale[2] * 0.72)
        bead.visible_shadow = False                                                # không thì giọt nước tối như nốt ruồi
    # vườn chiều sau lưng cánh tay: đốm sáng ngoài nét
    for q in range(70):
        y = rnd.uniform(260, 700)
        c = ((1.0, 0.70, 0.30), (0.55, 0.75, 0.22), (1.0, 0.86, 0.60))[q % 3]
        R.ball((rnd.uniform(-0.5, 0.5) * y, y, rnd.uniform(-0.05, 0.62) * y), rnd.uniform(5, 15), R.solid(f"bokeh{q}", c, glow=rnd.uniform(0.8, 3.2)), 12)
    # mình: hai chân trước có khoang trắng và vòi, đi theo mắt
    dark = R.solid("leg", (0.030, 0.020, 0.016), rough=0.32, coat=0.5, noise=0.5, scale=14)
    pale = R.solid("band", (0.78, 0.74, 0.66), rough=0.55, noise=0.4, scale=20)
    body = bpy.data.objects.new("me", None)
    bpy.context.collection.objects.link(body)
    before = set(bpy.data.objects)
    for s in (-1, 1):
        a, b, c, d = np.array([1.05 * s, 0.5, -1.7]), np.array([1.75 * s, 2.7, 0.10]), np.array([1.15 * s, 5.0, -1.55]), np.array([0.95 * s, 6.9, -1.92])
        for name, p0, p1, r0, r1 in (("femur", a, b, 0.20, 0.15), ("tibia", b, c, 0.145, 0.095), ("tarsus", c, d, 0.090, 0.050)):
            seg = limb(f"{name}{s}", [p0, p1], [r0, r1], dark, seg=18, rings=24)
            fur(seg, 1300, 0.085, 0.0060, hair_mat(f"{name}hair{s}", (0.10, 0.07, 0.05), 0.35), along=p1 - p0, lift=0.42, droop=0.0, seed=7 + s, steps=4)
            for u in (0.22, 0.62, 0.93):
                e = p0 + (p1 - p0) * u
                w = (p1 - p0) / np.linalg.norm(p1 - p0) * 0.17
                rr = (r0 + (r1 - r0) * u) * 1.16
                limb(f"band{name}{s}{u}", [e - w, e + w], [rr, rr], pale, seg=18)
        R.ball(tuple(b), 0.175, dark, 24)
        R.ball(tuple(c), 0.112, dark, 24)
    limb("proboscis", [(0, 0.7, -1.05), (0, 2.4, -1.35), (0, 4.1, -1.85)], [0.15, 0.105, 0.055], dark, seg=18)
    for ob in set(bpy.data.objects) - before:
        ob.parent = body
    lane_x = lambda y: 3.2 * math.sin(y / 15)
    path, look = [], []
    for i in range(9):
        f, y = (n - 1) * i / 8, 1.0 + 25.0 * i / 8
        z = float(base(np.array(lane_x(y)), np.array(y))) + 2.35 + 0.5 * math.sin(i * 0.9)
        path.append((f, (lane_x(y), y, z)))
        look.append((f, (lane_x(y + 11), y + 11, z - 0.55)))
    cam = eyes(path, look, lens=19, fstop=0.13, frames=n, near=0.05, step=7, focus=[(f, (p[0], p[1] + 5.6, p[2] - 1.2)) for f, p in path])
    body.rotation_mode = "QUATERNION"
    for f in range(-1, n + 2):                                                     # thân trễ hơn mắt một chút cho có sức nặng
        sc.frame_set(f)
        q = cam.matrix_world.to_quaternion()
        fwd = q @ Vector((0, 0, -1))
        body.location = cam.location + Vector((0, 0, 0.05 * math.sin(f * 0.8)))
        body.rotation_quaternion = Vector((fwd.x, fwd.y, fwd.z * 0.5)).to_track_quat("Y", "Z")
        body.keyframe_insert("location", frame=f)
        body.keyframe_insert("rotation_quaternion", frame=f)
    R.bloom(sc)


CLIPS = {"pov_wood": pov_wood, "pov_skin": pov_skin}
