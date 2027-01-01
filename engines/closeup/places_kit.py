"""Dụng cụ dựng nơi chốn (D-057): trời, nắng, sương, địa hình, mưa tuyết, cây cỏ, nền đất, phố, khán đài. Dùng qua `places`."""
import math
import os
import re
from types import SimpleNamespace as NS

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector
from props import col, fabric, grain, Kit, put

LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "lib", "3d", "polyhaven")
GOLD, NOON, MOON = (1.0, 0.66, 0.36), (1.0, 0.93, 0.82), (0.55, 0.68, 1.0)


# ================================================================ bầu trời, nắng, sương
def toward(sun):
    a, e = math.radians(sun[0]), math.radians(sun[1])
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def _m(nt, op, *vals, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, v in enumerate(vals):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _mix(nt, fac, a, b):
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = "RGBA"
    for i, v in ((0, fac), (6, a), (7, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        elif isinstance(v, tuple):
            n.inputs[i].default_value = (*v[:3], 1)
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[2]


def _dot(nt, a, v):
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation, n.inputs[1].default_value = "DOT_PRODUCT", tuple(v)
    nt.links.new(a, n.inputs[0])
    return n.outputs["Value"]


def _scale(nt, a, k):
    n = nt.nodes.new("ShaderNodeVectorMath")
    n.operation, n.inputs["Scale"].default_value = "SCALE", k
    nt.links.new(a, n.inputs[0])
    return n.outputs[0]


def _air(S, haze_, sunny, sun):
    """Nhóm nút: hướng nhìn → màu không khí ở chân trời. Trời và sương dùng chung nên vật xa tan đúng vào nền trời."""
    g = bpy.data.node_groups.new(f"air|{S.name}", "ShaderNodeTree")
    g.interface.new_socket("Dir", in_out="INPUT", socket_type="NodeSocketVector")
    g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    i, o = g.nodes.new("NodeGroupInput"), g.nodes.new("NodeGroupOutput")
    near = _m(g, "POWER", _m(g, "MAXIMUM", _dot(g, i.outputs[0], toward(sun)), 0.0), 5.0)
    g.links.new(_mix(g, near, haze_, sunny), o.inputs[0])
    return g


def dome(S, *, sun=(-40, 14), nishita=0.11, stops=None, air=(0.62, 0.68, 0.78), sunny=None, band=0.16, clouds=0.0, lit=(1.0, 0.95, 0.88), shade=(0.52, 0.58, 0.68), cloud_scale=0.9, stars=0.0, dusty=1.4, speed=1.0, power=1.0, dip=0.0):
    """Bầu trời: nishita = độ sáng trời vật lý (bỏ qua khi có stops [(cao độ 0–1, màu)]). clouds 0–1 = lượng mây trôi. air, sunny = màu không khí xa, gần mặt trời."""
    w = bpy.data.worlds.new(f"{S.name}_sky")
    w.use_nodes = True
    nt, bg = w.node_tree, w.node_tree.nodes["Background"]
    w.cycles.sampling_method, w.cycles.sample_map_resolution = "MANUAL", 256
    d = nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(d, sep.inputs[0])
    up = _m(nt, "MAXIMUM", _m(nt, "ADD", sep.outputs["Z"], math.sin(math.radians(dip))), 0.0)   # dip = chân trời hạ thấp bao nhiêu độ (nhìn từ rất cao)
    if stops:
        c = R._ramp(nt, up, stops)
    else:
        sk = nt.nodes.new("ShaderNodeTexSky")
        sk.sky_type, sk.sun_disc, sk.sun_elevation, sk.sun_rotation = "NISHITA", False, math.radians(max(1.0, sun[1])), math.radians(sun[0])
        sk.dust_density, sk.ozone_density = dusty, 1.6
        c = _scale(nt, sk.outputs[0], nishita)
    if stars:
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 110
        nt.links.new(d, vo.inputs["Vector"])
        dot = _m(nt, "MULTIPLY", _m(nt, "LESS_THAN", vo.outputs["Distance"], 0.045), _m(nt, "MULTIPLY", vo.outputs["Color"], stars))
        ad = nt.nodes.new("ShaderNodeVectorMath")
        ad.operation = "ADD"
        nt.links.new(c, ad.inputs[0])
        nt.links.new(dot, ad.inputs[1])
        c = ad.outputs[0]
    s = toward(sun)
    if clouds:
        inv = _m(nt, "DIVIDE", 1.0, _m(nt, "ADD", up, 0.10))
        cv = nt.nodes.new("ShaderNodeCombineXYZ")
        t = nt.nodes.new("ShaderNodeValue")
        for q, axis in enumerate("XY"):
            nt.links.new(_m(nt, "MULTIPLY", sep.outputs[axis], inv), cv.inputs[q])
        nt.links.new(t.outputs[0], cv.inputs[2])
        for g, f in ((S.film[0], S.frames[0]), (S.film[-1], S.frames[-1])):        # mây trôi và đổi hình rất chậm
            t.outputs[0].default_value = g / 30 * 0.010 * speed
            t.outputs[0].keyframe_insert("default_value", frame=f)
        R.linear(nt)

        def puff(off):
            mp = nt.nodes.new("ShaderNodeMapping")
            mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (3.1 + off * s.x, 1.7 + off * s.y, 0), (0.62, 1.0, 1.0)
            nt.links.new(cv.outputs[0], mp.inputs[0])
            return R._noise(nt, mp.outputs[0], cloud_scale, 8, 0.56)
        a, b = puff(0.0), puff(0.10)
        edge = 0.66 - 0.30 * clouds
        cover = R._ramp(nt, a, [(edge, (0, 0, 0)), (edge + 0.13, (1, 1, 1))])
        light = _m(nt, "MULTIPLY_ADD", _m(nt, "SUBTRACT", a, b), 5.0, 0.62, clamp=True)
        near = _m(nt, "POWER", _m(nt, "MAXIMUM", _dot(nt, d, s), 0.0), 12.0)
        c = _mix(nt, _m(nt, "MULTIPLY", cover, 0.93), c, _mix(nt, near, _mix(nt, light, shade, lit), tuple(min(4.0, q * 1.7) for q in lit)))
    ag = nt.nodes.new("ShaderNodeGroup")
    ag.node_tree = _air(S, air, sunny or tuple(min(6.0, q * 1.5) for q in air), sun)
    nt.links.new(d, ag.inputs[0])
    low = _m(nt, "POWER", _m(nt, "SUBTRACT", 1.0, _m(nt, "DIVIDE", up, band), clamp=True), 1.8)
    nt.links.new(_mix(nt, low, c, ag.outputs[0]), bg.inputs[0])
    bg.inputs[1].default_value = power
    S.world = w
    return w


def haze(S, start=12.0, depth=260.0, top=0.96, height=None):
    """Sương theo khoảng cách cho mọi vật liệu của nơi chốn này chưa có sương. depth = mét để mất 63 % tương phản; height = sương chỉ dày sát đất."""
    name, air = f"haze|{S.name}", bpy.data.node_groups.get(f"air|{S.name}")
    g = bpy.data.node_groups.get(name)
    if not g:
        if not air:                                                                # trong nhà, không có vòm trời: sương lấy màu nền của phòng
            bg = tuple(S.world.node_tree.nodes["Background"].inputs[0].default_value)[:3] if S.world else (0.1, 0.1, 0.1)
            air = _air(S, bg, bg, (0, 10))
        g = bpy.data.node_groups.new(name, "ShaderNodeTree")
        g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
        g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
        i, o, cd, geo, lp, em, mx, ag = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "ShaderNodeCameraData", "ShaderNodeNewGeometry", "ShaderNodeLightPath", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeGroup"))
        ag.node_tree = air
        g.links.new(_scale(g, geo.outputs["Incoming"], -1.0), ag.inputs[0])
        g.links.new(ag.outputs[0], em.inputs[0])
        far = _m(g, "DIVIDE", _m(g, "MAXIMUM", _m(g, "SUBTRACT", cd.outputs["View Distance"], start), 0.0), -depth)
        f = _m(g, "MULTIPLY", _m(g, "SUBTRACT", 1.0, _m(g, "EXPONENT", far)), top)
        if height:
            sep = g.nodes.new("ShaderNodeSeparateXYZ")
            g.links.new(geo.outputs["Position"], sep.inputs[0])
            f = _m(g, "MULTIPLY", f, _m(g, "EXPONENT", _m(g, "DIVIDE", _m(g, "MAXIMUM", sep.outputs["Z"], 0.0), -height)))
        g.links.new(_m(g, "MULTIPLY", f, lp.outputs["Is Camera Ray"]), mx.inputs[0])
        g.links.new(i.outputs[0], mx.inputs[1])
        g.links.new(em.outputs[0], mx.inputs[2])
        g.links.new(mx.outputs[0], o.inputs[0])
    for m in bpy.data.materials:
        if m.name.startswith(f"{S.name}|") and not m.get("haze"):
            nt = m.node_tree
            out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
            h = nt.nodes.new("ShaderNodeGroup")
            h.node_tree = g
            nt.links.new(out.inputs[0].links[0].from_socket, h.inputs[0])
            nt.links.new(h.outputs[0], out.inputs[0])
            m["haze"], m.cycles.emission_sampling = True, "NONE"


def sunlight(sun, power=4.0, color=GOLD, size=0.6):
    li = bpy.data.lights.new("sun", "SUN")
    li.energy, li.color, li.angle = power, color, math.radians(size)
    ob = put("sun", li, None, toward(sun) * 50)
    R.aim(ob, (0, 0, 0))
    return ob


def begin(S, far=600.0, exposure=0.0):
    Q.tag(S.name)
    S.far, S.exposure = far, exposure


def soft(at, look, power, color=(1.0, 0.92, 0.84), size=2.5, size_y=None):
    """Đèn mềm phụ cho người ở giữa cảnh; không hiện trong gương, mặt bóng."""
    ob = R.area(at, look, power, color, size, size_y=size_y)
    ob.visible_glossy = False
    return ob


# ================================================================ dụng cụ: nhiễu, địa hình, rải vật
def fbm(x, y, seed=0, octaves=5, gain=0.5):
    x, y = np.asarray(x, float), np.asarray(y, float)
    out, amp, tot = np.zeros(np.broadcast(x, y).shape), 1.0, 0.0
    for o in range(octaves):
        q, r = x * 2 ** o + 17.3 * o, y * 2 ** o + 9.1 * o
        i, j = np.floor(q), np.floor(r)
        u, v = q - i, r - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)

        def h(a, b, k=seed + o * 13):
            s = np.sin(a * 127.1 + b * 311.7 + k * 74.7) * 43758.5453
            return s - np.floor(s)
        out += amp * ((h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v)
        tot += amp
        amp *= gain
    return out / tot


def spread(inner, step, outer, grow=1.12):
    """Toạ độ lưới: dày ở giữa, thưa dần ra xa."""
    a = list(np.arange(0, inner + step / 2, step))
    while a[-1] < outer:
        step *= grow
        a.append(a[-1] + step)
    a = np.array(a)
    return np.concatenate([-a[:0:-1], a])


def quads(name, co, f, m, smooth=True):
    me = bpy.data.meshes.new(Q.tagged(name))
    n, k = len(f), f.shape[1]
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", np.asarray(co, np.float32).reshape(-1))
    me.loops.add(n * k)
    me.loops.foreach_set("vertex_index", f.reshape(-1).astype(np.int32))
    me.polygons.add(n)
    me.polygons.foreach_set("loop_start", np.arange(0, n * k, k, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.full(n, smooth))
    me.update(calc_edges=True)
    if m:
        me.materials.append(m)
    return me


def field(name, xs, ys, z, m, keep=None):
    """Mặt địa hình từ mảng cao độ z[j][i] (nhanh, chịu được vài trăm nghìn ô)."""
    nx, ny = len(xs), len(ys)
    co = np.stack([np.tile(xs, ny), np.repeat(ys, nx), np.asarray(z, float).reshape(-1)], 1)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).reshape(-1)
    f = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    if keep is not None:
        c = co[f].mean(1)
        f = f[keep(c[:, 0], c[:, 1])]
    return put(name, quads(name, co, f, m))


def scatter(name, child, spots, parent=None, still=False):
    """Rải bản sao của vật `child` (không tốn bộ nhớ): spots = [(x, y, z, xoay z rad, cỡ[, nghiêng x, nghiêng y])]. Child tự lay động thì mọi bản lay theo.

    Cả đám rải còn được S.move (mây trôi, xe chạy) thì đặt still=True, nếu không độ dời bị nhân với cỡ từng bản."""
    if not len(spots):
        return None
    a = np.array([(*q, 0.0, 0.0)[:7] for q in spots], np.float32)
    me = bpy.data.meshes.new(Q.tagged(name))
    me.vertices.add(len(a))
    me.vertices.foreach_set("co", a[:, :3].reshape(-1))
    me.attributes.new("rot", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", a[:, [5, 6, 3]].reshape(-1))
    me.attributes.new("size", "FLOAT", "POINT").data.foreach_set("value", a[:, 4])
    ob = put(name, me, parent)
    g = bpy.data.node_groups.new(f"scatter|{name}", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    i, o, inst, info, rot, size, eu = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeInstanceOnPoints", "GeometryNodeObjectInfo", "GeometryNodeInputNamedAttribute", "GeometryNodeInputNamedAttribute", "FunctionNodeEulerToRotation"))
    info.transform_space, info.inputs["Object"].default_value, info.inputs["As Instance"].default_value = "ORIGINAL" if still else "RELATIVE", child, True
    rot.data_type, rot.inputs[0].default_value, size.data_type, size.inputs[0].default_value = "FLOAT_VECTOR", "rot", "FLOAT", "size"
    out = lambda n: next(q for q in n.outputs if q.enabled and q.name == "Attribute")
    for a_, b_ in ((i.outputs[0], inst.inputs["Points"]), (info.outputs["Geometry"], inst.inputs["Instance"]), (out(rot), eu.inputs[0]), (eu.outputs[0], inst.inputs["Rotation"]), (out(size), inst.inputs["Scale"]), (inst.outputs[0], o.inputs[0])):
        g.links.new(a_, b_)
    ob.modifiers.new("scatter", "NODES").node_group = g
    child.hide_render = True
    return ob


def sway(S, ob, deg=1.6, seed=0.0, rate=1.0):
    """Gió nhẹ: vật mẫu nghiêng qua lại, mọi bản sao rải từ nó lay theo."""
    k = math.radians(deg)
    return S.move(ob, lambda g: Euler((k * (math.sin(g / 30 * 1.7 * rate + seed) + 0.4 * math.sin(g / 30 * 4.3 * rate + seed * 2)), k * 0.8 * math.sin(g / 30 * 1.25 * rate + seed * 1.7 + 1), 0)).to_matrix().to_4x4())


def stream(S, name, m, box, n, vel, shape="flake", r=0.005, wobble=0.0, seed=1, center=(0, 0, 0)):
    """Hạt trôi không ngừng qua một khoảng không: mưa (streak), tuyết, bụi (flake). vel = m/s.

    Khối hạt lặp lại dọc hướng trôi nên khung nào cũng đúng chỗ, không giật lúc nối vòng."""
    rnd, v = R.rng(seed), Vector(vel)
    ax = max(range(3), key=lambda i: abs(v[i]))
    H, sp = box[ax], abs(v[ax])
    base = math.floor(sp * S.film[0] / 30 / H) * H
    blocks = int(math.ceil((sp * S.film[-1] / 30 - base) / H)) + 1
    k, d = Kit(), v.normalized()
    pts = [(Vector([rnd.uniform(-0.5, 0.5) * b for b in box]), r * rnd.uniform(0.55, 1.3)) for _ in range(n)]
    side = d.orthogonal().normalized()
    other = d.cross(side)
    for b in range(blocks):
        off = v * (-H * b / sp)
        for p, q in pts:
            p = p + off
            if shape == "streak":
                ln = d * q * 26
                k.add([p - ln, p + side * q * 0.5, p + other * q * 0.5, p - (side + other) * q * 0.36, p + ln * 0.35], [(0, 1, 2), (0, 2, 3), (0, 3, 1), (4, 2, 1), (4, 3, 2), (4, 1, 3)], m)
            else:
                k.add([p + Vector(e) * q for e in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))], [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)], m)
    ob = k.ob(name)
    ob.visible_shadow = False
    if shape == "flake" and not name.startswith("snow"):                                      # tuyết nhoè trước ống kính là đẹp; bụi, tàn lửa thì không (lens.py)
        ob["grain"] = 1
    c = Vector(center)
    return S.move(ob, lambda g: c + v * ((sp * g / 30 - base) / sp) + Vector((math.sin(g / 30 * 0.9 + seed), math.sin(g / 30 * 0.7 + seed * 2), 0)) * wobble)


def rain(S, box=(9, 9, 7), n=900, speed=8.5, center=(0, 1.5, 3), wind=0.5, r=0.0028, layers=2):
    m = col("rain", (0.75, 0.82, 0.92), rough=0.05, glow=0.35, alpha=0.55)
    return [stream(S, f"rain{i}", m, tuple(b * (1 + i * 1.4) if q < 2 else b for q, b in enumerate(box)), n, (wind, 0.2, -speed * (1 - 0.1 * i)), "streak", r * (1 + 0.8 * i), seed=3 + i, center=(center[0], center[1] + 6 * i, center[2])) for i in range(layers)]


def snow(S, box=(9, 9, 7), n=700, speed=1.0, center=(0, 1.5, 3), r=0.0065, layers=3):
    m = col("snowflake", (0.9, 0.94, 1.0), rough=0.8, glow=0.12)
    return [stream(S, f"snow{i}", m, tuple(b * (1 + i * 0.9) if q < 2 else b for q, b in enumerate(box)), n, (0.25 - 0.2 * i, 0.1, -speed * (1 + 0.25 * i)), "flake", r * (1 + 0.45 * i), 0.18, seed=5 + i, center=(center[0], center[1] + 4 * i, center[2])) for i in range(layers)]


def dust(S, box=(4, 4, 3), n=160, vel=(0.03, 0.02, 0.05), center=(0, 0, 1.4), r=0.0022, color=(1.0, 0.85, 0.65), glow=1.2):
    return stream(S, "dust", col("dust", color, glow=glow, rough=0.9), box, n, vel, "flake", r, 0.05, seed=11, center=center)


# ================================================================ cây cỏ
def _leafmat(name, dark, light):
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, mix, df, tl, geo = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeNewGeometry"))
        c = R._ramp(nt, geo.outputs["Random Per Island"], [(0.0, dark), (1.0, light)])
        mix.inputs[0].default_value = 0.42
        nt.links.new(c, df.inputs[0])
        nt.links.new(_mix(nt, 0.55, c, tuple(min(1.0, q * 1.9 + 0.01) for q in light)), tl.inputs[0])
        nt.links.new(df.outputs[0], mix.inputs[1])
        nt.links.new(tl.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        return m
    return Q.mat(name, make)


def leafy(tag="oak_summer"):
    """Lá của cây ở gần vốn chỉ là hình thoi phẳng: đổi thành phiến lá bầu, gập nhẹ theo gân giữa, có mũi nhọn. Gọi sau khi đã đặt cây; tag = "<loại>_<mùa>", vd "oak_autumn"."""
    for me in [q for q in bpy.data.meshes if f"tree_{tag}" in q.name and q.name.split(".")[0].endswith("l")]:
        n = len(me.vertices) // 4
        co = np.empty(n * 12, np.float32)
        me.vertices.foreach_get("co", co)
        c = co.reshape(n, 4, 3).astype(float)
        a, b, t, d = c[:, 0], c[:, 1], c[:, 2], c[:, 3]                                # cuống, mép phải, mũi, mép trái
        mid, half_b, half_d = (a + t) / 2, b - (a + t) / 2, d - (a + t) / 2
        rows = [(-0.72, 0.52), (-0.36, 0.90), (0.0, 1.0), (0.36, 0.80), (0.70, 0.42)]
        ax = (t - a) / 2
        rnd = np.random.default_rng(3)
        droop = -np.linalg.norm(ax, axis=1) * rnd.uniform(0.10, 0.45, n)
        bend = lambda u, s=droop: np.stack([0 * s, 0 * s, s * (u + 1) ** 2 / 4], 1)  # noqa: E731
        pts = [a, *(mid + ax * u + bend(u) for u, _w in rows), t + bend(1.0), *(mid + ax * u + half_b * w * 1.15 + bend(u) for u, w in rows), *(mid + ax * u + half_d * w * 1.15 + bend(u) for u, w in rows)]
        v = np.stack(pts, 1)                                                       # 17 điểm: 0 cuống, 1–5 gân, 6 mũi, 7–11 phải, 12–16 trái
        fs = [(0, 7, 1, 1), (0, 1, 12, 12)] + [(i, 6 + i, 7 + i, i + 1) for i in range(1, 5)] + [(i, i + 1, 12 + i, 11 + i) for i in range(1, 5)] + [(5, 11, 6, 6), (5, 6, 16, 16)]
        tri = np.array([f for f in fs if f[2] == f[3]])[:, :3]
        quad = np.array([f for f in fs if f[2] != f[3]])
        base = np.arange(n)[:, None, None] * 17
        loops = np.concatenate([(tri[None] + base).reshape(-1), (quad[None] + base).reshape(-1)])
        nt, nq = n * len(tri), n * len(quad)
        mats = list(me.materials)
        me.clear_geometry()
        me.vertices.add(n * 17)
        me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set("vertex_index", loops)
        me.polygons.add(nt + nq)
        me.polygons.foreach_set("loop_start", np.concatenate([np.arange(nt) * 3, nt * 3 + np.arange(nq) * 4]))
        me.polygons.foreach_set("use_smooth", np.ones(nt + nq, bool))
        me.update(calc_edges=True)
        for m in mats if not me.materials else ():
            me.materials.append(m)


LEAF = {"summer": ((0.022, 0.060, 0.010), (0.085, 0.17, 0.028)), "autumn": ((0.24, 0.045, 0.008), (0.62, 0.27, 0.025)), "spring": ((0.045, 0.10, 0.015), (0.15, 0.26, 0.04)), "pine": ((0.008, 0.026, 0.014), (0.030, 0.070, 0.026)),
        "dry": ((0.12, 0.085, 0.030), (0.30, 0.22, 0.08)), "snowy": ((0.30, 0.34, 0.36), (0.75, 0.78, 0.82))}


def tree(kind="oak", season="summer", seed=1, leaves=17000):
    """Cây thật: thân, cành lưới + vài chục nghìn lá. kind = oak | birch | pine | bush. season = summer | autumn | spring | snowy | bare. Trả về (lưới thân, lưới lá | None), dùng chung cho mọi bản."""
    key = f"tree_{kind}_{season}_{seed}"
    old = [bpy.data.meshes.get(Q.tagged(f"{key}{x}")) for x in ("w", "l")]
    if old[0]:
        return old
    rnd, rn, k, tips = R.rng(seed * 7 + len(kind)), np.random.default_rng(seed), Kit(), []
    bark = grain("bark_birch", (0.10, 0.09, 0.08), (0.55, 0.52, 0.47), scale=7, axis=(1, 1, 5), bump=0.5, dist=0.02, rough=0.9) if kind == "birch" else grain("bark", (0.030, 0.021, 0.014), (0.115, 0.080, 0.052), scale=9, axis=(4, 4, 0.7), bump=1.0, dist=0.03, rough=0.95)
    if kind == "pine":
        h = 9.5
        k.tube([(0, 0, -0.2), (0.03, 0, h * 0.5), (0, 0, h)], 0.16, bark, n=8, radii=[1.3, 0.8, 0.08], res=4)
        z = 1.3
        while z < h - 0.2:
            u = z / h
            ln = 2.5 * (1 - u) ** 0.85 + 0.15
            for i in range(9):
                a, e = i * math.tau / 9 + z * 2.1 + rnd.uniform(-0.2, 0.2), ln * rnd.uniform(0.75, 1.1)
                d = Vector((math.cos(a), math.sin(a), 0))
                pts = [Vector((0, 0, z)) + d * e * q + Vector((0, 0, 0.10 * e * q - 0.36 * e * q * q)) for q in (0, 0.35, 0.7, 1.0)]
                k.tube(pts, 0.018, bark, n=5, radii=[1.2, 0.8, 0.5, 0.2])
                for q in np.linspace(0.18, 1.0, 7):
                    i0 = 0 if q < 0.35 else 1 if q < 0.7 else 2
                    lo, hi = (0, 0.35, 0.7, 1.0)[i0:i0 + 2]
                    tips.append((pts[i0].lerp(pts[i0 + 1], (q - lo) / (hi - lo)), d, 0.12 + 0.13 * e))
            z += 0.36 * (1 - 0.45 * u)
    elif kind == "bush":
        for i in range(26):
            a, e = i * 2.4, rnd.uniform(0.35, 0.95)
            d = Vector((math.cos(a) * e, math.sin(a) * e, rnd.uniform(0.35, 1.0)))
            k.tube([(0, 0, 0), d * 0.5 + Vector((0, 0, 0.1)), d], 0.010, bark, n=4, radii=[1, 0.7, 0.3])
            tips += [(d * q, d.normalized(), 0.20) for q in (0.55, 0.8, 1.0)]
    else:
        slim = kind == "birch"

        def grow(p, d, ln, r, depth):
            pts, q = [p], p
            for _ in range(4):
                d = (d + Vector([rnd.gauss(0, 0.13) for _ in range(3)]) + Vector((0, 0, 0.05 if not slim else 0.12))).normalized()
                q = q + d * ln / 4
                pts.append(q)
            k.tube(pts, r, bark, n=9 if depth > 3 else 6 if depth > 1 else 4, radii=[1.0, 0.90, 0.80, 0.70, 0.60])
            if depth <= 2:
                tips.extend((s, d, 0.30 if not slim else 0.24) for s in (pts[-1], pts[2]))
            if depth == 0:
                return
            for i in range(3 if depth > 1 else 2):
                a, tilt = i * math.tau / 3 + rnd.uniform(-0.6, 0.6), rnd.uniform(0.45, 0.85) * (0.7 if slim else 1.0)
                side = d.orthogonal().normalized()
                nd = d * math.cos(tilt) + (side * math.cos(a) + d.cross(side) * math.sin(a)) * math.sin(tilt)
                grow(pts[-1], nd, ln * rnd.uniform(0.66, 0.84), r * 0.62, depth - 1)
        h = 2.6 if slim else 2.2
        k.tube([(0, 0, -0.3), (0, 0, 0.15), (0.03, 0.02, h * 0.55), (0.02, 0, h)], 0.13 if slim else 0.21, bark, n=12, radii=[2.0, 1.25, 1.0, 0.92], res=4)
        for i in range(3 if slim else 4):
            a = i * math.tau / 4 + 0.4
            t = 0.25 if slim else 0.62
            grow(Vector((0.02, 0, h - 0.1 * i)), Vector((math.cos(a) * t, math.sin(a) * t, 1)).normalized(), 1.75, 0.085 if slim else 0.13, 4)
    wood = k.mesh(Q.tagged(f"{key}w"))
    if season == "bare":
        return [wood, None]
    n = leaves // 4 if kind == "bush" else int(leaves * 1.5) if kind == "pine" else leaves
    ix = rn.integers(0, len(tips), n)
    c, r = np.array([tuple(t[0]) for t in tips])[ix], np.array([t[2] for t in tips])[ix]
    p = c + rn.normal(0, 1, (n, 3)) * r[:, None] * (1.0, 1.0, 0.72 if kind != "pine" else 0.35)
    size = (0.066 if kind != "bush" else 0.045) * rn.uniform(0.7, 1.35, n)
    a, b = rn.normal(0, 1, (n, 3)), rn.normal(0, 1, (n, 3))
    a[:, 2] = a[:, 2] * 0.55 - 0.25
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b -= a * (a * b).sum(1, keepdims=True)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    up = np.cross(a, b)
    w, ln = (0.50, 1.0) if kind != "pine" else (0.26, 2.4)
    s = size[:, None]
    co = np.stack([p - a * s * ln, p + b * s * w + up * s * 0.16, p + a * s * ln, p - b * s * w + up * s * 0.16], 1).reshape(-1, 3)
    pal = "pine" if kind == "pine" and season != "snowy" else season
    return [wood, quads(f"{key}l", co, np.arange(n * 4).reshape(-1, 4), _leafmat(f"leaf_{pal}", *LEAF[pal]), smooth=False)]


def trees(S, name, spots, kind="oak", season="summer", variants=2, wind=0.35, leaves=17000):
    """Trồng cây: spots = [(x, y, z, cỡ)]. Lá lay nhẹ theo gió."""
    rnd = R.rng(len(spots) + len(name))
    for v in range(variants):
        row = [(*q[:3], rnd.uniform(0, 6.28), q[3] * rnd.uniform(0.88, 1.12)) for q in spots[v::variants]]
        for part, me in zip("wl", tree(kind, season, v + 1, leaves)):
            if me and row:
                c = put(f"{name}_{part}{v}", me)
                if part == "l" and wind:
                    sway(S, c, wind, v * 2.1)
                scatter(f"{name}_{part}{v}s", c, row)


def grass(S, name="grass", area=(-7, 7, -5, 9), density=60, height=0.075, keep=None, colors=((0.030, 0.075, 0.012), (0.115, 0.19, 0.035)), falloff=6.0, center=(0, 0), z=None, seed=4, wind=5.0):
    """Cỏ thật quanh ống kính: cụm lá rải dày gần tâm, thưa dần ra xa. keep(x, y) → chỗ được mọc; z(x, y) → cao độ đất."""
    rn, m, (x0, x1, y0, y1) = np.random.default_rng(seed), _leafmat(f"{name}_blade", *colors), area
    n = int((x1 - x0) * (y1 - y0) * density)
    x, y = rn.uniform(x0, x1, n), rn.uniform(y0, y1, n)
    d = np.hypot(x - center[0], y - center[1])
    ok = rn.random(n) < np.exp(-np.maximum(0, d - falloff * 0.5) / falloff)
    if keep is not None:
        ok &= np.asarray(keep(x, y), bool)
    x, y, d = x[ok], y[ok], d[ok]
    h = np.asarray(z(x, y), float) if z else np.zeros(len(x))
    size, yaw, pick = rn.uniform(0.6, 1.35, len(x)) * (1 + 0.05 * d), rn.uniform(0, 6.28, len(x)), rn.integers(0, 3, len(x))
    for v in range(3):
        b = 26
        a, r = rn.uniform(0, 6.28, b), np.sqrt(rn.random(b)) * 0.085
        base = np.stack([r * np.cos(a), r * np.sin(a), np.zeros(b)], 1)
        lean, q = rn.uniform(0, 6.28, b), rn.uniform(0.15, 0.75, b)[:, None]
        out, ht = np.stack([np.cos(lean), np.sin(lean), np.zeros(b)], 1) * q, (height * rn.uniform(0.55, 1.25, b))[:, None]
        sd, up = np.stack([-np.sin(lean), np.cos(lean), np.zeros(b)], 1) * 0.0034 * (height / 0.075) ** 0.5, np.array([0, 0, 1.0])
        lv = [base - sd, base + sd, base + out * ht * 0.30 + up * ht * 0.60 + sd * 0.75, base + out * ht * 0.30 + up * ht * 0.60 - sd * 0.75, base + out * ht * 0.95 + up * ht]
        co, i = np.stack(lv, 1).reshape(-1, 3), np.arange(b)[:, None] * 5
        f = np.concatenate([i + np.array([[0, 1, 2]]), i + np.array([[0, 2, 3]]), i + np.array([[3, 2, 4]])])
        c = put(f"{name}{v}", quads(f"{name}{v}", co, f, m, smooth=False))
        sway(S, c, wind, v * 1.9, 1.3)
        s = pick == v
        scatter(f"{name}{v}s", c, np.stack([x[s], y[s], h[s], yaw[s], size[s]], 1))


# ================================================================ nền đất, vật liệu lớn
def lawn_mat(name="lawn", dark=(0.022, 0.050, 0.010), light=(0.075, 0.125, 0.026), scale=5):
    return grain(name, dark, light, scale=scale, bump=1.0, dist=0.05, rough=1.0)


def asphalt_mat(name="asphalt", wet=0.0, dark=(0.020, 0.020, 0.021), light=(0.070, 0.068, 0.066)):
    """Nhựa đường: hạt đá, vá loang; wet = phần mặt đường là vũng nước."""
    m = Q.mats_get(name)
    if m:
        return m
    m = grain(name, dark, light, scale=70, bump=0.8, dist=0.006, rough=0.82)
    if wet:
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        pool = R._ramp(nt, R._noise(nt, R._coords(nt), 0.55, 5, 0.6), [(0.60 - 0.28 * wet, (0.34, 0.34, 0.34)), (0.70 - 0.24 * wet, (0.025, 0.025, 0.025))])
        nt.links.new(pool, p.inputs["Roughness"])
        for n in nt.nodes:
            if n.type == "BUMP":
                n.inputs["Strength"].default_value = 0.25
        p.inputs["Specular IOR Level"].default_value = 0.75
    return m


def planks(name="oak_floor", dark=(0.30, 0.19, 0.10), light=(0.50, 0.35, 0.20), width=0.16, length=1.7, rough=0.42, coat=0.15, axis="Y"):
    """Sàn, mặt gỗ ghép thanh: mỗi thanh một sắc, có khe và thớ. axis = chiều dài thanh."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt, (1, 1, 1))
        if axis == "Y":
            nt.nodes["Mapping"].inputs["Rotation"].default_value = (0, 0, math.pi / 2)
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset, br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = 0.37, 1.0, 0.0016, length, width
        br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*dark, 1), (*light, 1), (0.012, 0.008, 0.005, 1)
        br.inputs["Mortar Smooth"].default_value = 0.2
        nt.links.new(v, br.inputs["Vector"])
        gr = R._noise(nt, R._coords(nt, (26, 1.4, 8) if axis == "Y" else (1.4, 26, 8)), 2.2, 7, 0.62)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type, mx.blend_type, mx.inputs[0].default_value = "RGBA", "MULTIPLY", 0.8
        nt.links.new(br.outputs["Color"], mx.inputs[6])
        nt.links.new(R._ramp(nt, gr, [(0.32, (0.55, 0.50, 0.46)), (0.62, (1.08, 1.06, 1.04))]), mx.inputs[7])
        nt.links.new(mx.outputs[2], p.inputs["Base Color"])
        worn = R._noise(nt, R._coords(nt), 1.3, 4, 0.6)                             # chỗ hay đi qua bóng hơn
        nt.links.new(_m(nt, "MULTIPLY_ADD", worn, 0.30, rough - 0.15), p.inputs["Roughness"])
        p.inputs["Coat Weight"].default_value = coat
        R._bump(nt, p, _m(nt, "SUBTRACT", _m(nt, "MULTIPLY", gr, 0.12), br.outputs["Fac"]), 0.35, 0.0016)
        return m
    return Q.mat(name, make)


def tiles(name="tiles", color=(0.62, 0.61, 0.58), grout=(0.30, 0.29, 0.27), size=(0.20, 0.07), rough=0.16, offset=0.5, kind="Object", turn=(0, 0, 0)):
    """Gạch ốp men bóng có mạch vữa. turn = xoay toạ độ để ốp tường đứng: (90°, 0, 0) cho tường xz."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt, (1, 1, 1), kind)
        nt.nodes["Mapping"].inputs["Rotation"].default_value = turn
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset, br.inputs["Scale"].default_value, br.inputs["Mortar Size"].default_value, br.inputs["Brick Width"].default_value, br.inputs["Row Height"].default_value = offset, 1.0, 0.0022, size[0], size[1]
        br.inputs["Color1"].default_value, br.inputs["Color2"].default_value, br.inputs["Mortar"].default_value = (*(c * 0.93 for c in color), 1), (*color, 1), (*grout, 1)
        nt.links.new(v, br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
        nt.links.new(_m(nt, "MULTIPLY_ADD", br.outputs["Fac"], 0.6, rough), p.inputs["Roughness"])
        wave = R._noise(nt, R._coords(nt), 6, 2, 0.4)
        R._bump(nt, p, _m(nt, "SUBTRACT", _m(nt, "MULTIPLY", wave, 0.35), br.outputs["Fac"]), 0.4, 0.002)
        return m
    return Q.mat(name, make)


def plaster(name="wall", color=(0.55, 0.52, 0.47)):
    """Tường sơn mờ: hơi loang, vết lăn rất nhẹ."""
    return grain(name, tuple(c * 0.90 for c in color), color, scale=22, bump=0.10, dist=0.002, rough=0.88)


def plane(name, x0, x1, y0, y1, m, z=0.0):
    return Kit().grid([[(x, y, z) for x in (x0, x1)] for y in (y0, y1)], m).ob(name)


def hills(name, m, y=260, height=38, width=900, seed=3, scale=0.012, depth=120, base=-2.0, ridge=False, x=0.0):
    """Dãy đồi, núi xa: một dải địa hình chạy ngang sau cảnh."""
    xs, ys = np.linspace(x - width / 2, x + width / 2, 220), np.linspace(y, y + depth, 26)
    X, Y = np.meshgrid(xs, ys)
    n = fbm(X * scale, Y * scale * 1.3, seed, 6, 0.52)
    if ridge:
        n = (1 - abs(2 * n - 1)) ** 1.6
    return field(name, xs, ys, base + height * np.sin(math.pi * np.clip((Y - y) / depth, 0, 1) * 0.62) * (0.25 + 1.1 * n), m)


def imported(name, size=None, at=(0, 0, 0), yaw=0.0, parent=None, part=None, lay=None):
    """Mẫu quét thật của Poly Haven (có sẵn trong máy): chỉ dùng đồ không lỗi thời (quả, cây, chậu, tô, đá). size = cạnh lớn nhất (m). Gốc: đáy, giữa vật.
    Bộ rời nhiều mảnh: part = biểu thức tên mảnh cần lấy (thiếu là bày cả khay mẫu). lay = (độ X, độ Y): đặt nằm, dựa. Xem hình từng món: scratch/review/do.jpg."""
    full = Q.tagged(f"ph_{name}{part or ''}{lay or ''}"[:50])
    me = bpy.data.meshes.get(full)
    if not me:
        had, mats = set(bpy.data.objects), set(bpy.data.materials)
        path = os.path.join(LIB, f"{name}.gltf")
        bpy.ops.import_scene.gltf(filepath=path if os.path.exists(path) else os.path.join(f"{LIB}_more", name, f"{name}.gltf"))
        kids = [o for o in bpy.data.objects if o not in had and o.type == "MESH"]
        if part:
            kids = [o for o in kids if re.search(part, o.name)]
            assert kids, f"{name}: không có mảnh nào khớp {part!r}"
        bpy.context.view_layer.update()
        if lay:
            tip = Matrix.Rotation(math.radians(lay[0]), 4, "X") @ Matrix.Rotation(math.radians(lay[1]), 4, "Y")
            for o in kids:
                o.parent, o.matrix_world = None, tip @ o.matrix_world
            bpy.context.view_layer.update()
        lo, hi = R.bounds(kids)
        c = Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
        for o in kids:
            o.data.transform(c @ o.matrix_world)
            o.parent, o.matrix_world = None, Matrix.Identity(4)
        if len(kids) > 1:
            with bpy.context.temp_override(active_object=kids[0], object=kids[0], selected_objects=kids, selected_editable_objects=kids):
                bpy.ops.object.join()
        me = kids[0].data
        me.name = full
        for m in set(bpy.data.materials) - mats:
            m.name = Q.tagged(m.name)
        for o in [q for q in bpy.data.objects if q not in had]:
            bpy.data.objects.remove(o)
    ob = put(name, me, parent, at, (0, 0, yaw))
    if size:
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        ob.scale = (size / float(np.ptp(co.reshape(-1, 3), 0).max()),) * 3
    return ob


# ================================================================ phố xá
def lamppost(h=4.2, on=True, style="park"):
    """Lưới cột đèn LED (park = đĩa sáng tròn trên cột mảnh, road = cần vươn về +x)."""
    def make(n):
        k, iron, lit = Kit(), col("post_iron", (0.020, 0.022, 0.024), rough=0.4, metal=0.5), col(f"post_lit{int(on)}", (1.0, 0.76, 0.48) if on else (0.6, 0.6, 0.56), glow=14.0 if on else 0.0, rough=0.4)
        if style == "park":
            k.lathe([(0, 0), (0.12, 0), (0.12, 0.015), (0.055, 0.02), (0.055, 0.9), (0.042, 0.93), (0.036, h - 0.25), (0.036, h)], iron, n=18)
            k.lathe([(0.036, h - 0.05), (0.27, h + 0.02), (0.285, h + 0.04), (0.27, h + 0.065), (0, h + 0.075)], iron, n=28).lathe([(0.255, h + 0.010), (0.05, h - 0.035)], lit, n=28)
            k.box((0.09, 0.004, 0.20), (0, -0.056, 0.55), col("post_door", (0.05, 0.052, 0.056), rough=0.5), 0.002)
        else:
            st = col("post_steel", (0.30, 0.31, 0.32), rough=0.45, metal=0.8)
            k.tube([(0, 0, 0), (0, 0, h * 0.6), (0, 0, h * 0.92), (h * 0.10, 0, h), (h * 0.24, 0, h * 1.01)], 0.085, st, n=10, radii=[1.3, 0.9, 0.7, 0.6, 0.5], res=5)
            k.box((0.72, 0.24, 0.05), (h * 0.27, 0, h * 1.01), st, 0.02).box((0.50, 0.17, 0.012), (h * 0.27, 0, h * 1.01 - 0.028), lit).box((0.35, 0.35, 0.06), (0, 0, 0.03), st, 0.01)
        return k.mesh(n)
    return Q.shared(f"post_{style}{h}{on}", make)


def tower(seed=1, bays=6, floors=9, depth=9.0, lit=0.35, wall=(0.34, 0.31, 0.28), style="flat", bay=3.0, floor=3.1, shop=False):
    """Toà nhà hiện đại, cửa sổ thụt thật: flat = chung cư có ban công lan can kính, glass = văn phòng vách kính, brick = nhà phố gạch. `lit` = phần ô sáng đèn.
    Mặt trước hướng −y, gốc giữa chân mặt trước. Lưới dùng chung."""
    def make(n):
        rnd, k = R.rng(seed), Kit()
        w = tiles(f"brick{wall}", wall, tuple(c * 0.6 for c in wall), (0.24, 0.075), 0.8, turn=(math.pi / 2, 0, 0)) if style == "brick" else grain(f"wall{wall}", tuple(c * 0.80 for c in wall), wall, scale=3, bump=0.2, dist=0.01, rough=0.85)
        trim, dark, rail = col(f"trim{style}", (0.028, 0.030, 0.033) if style != "brick" else (0.45, 0.43, 0.39), rough=0.5), col("pane", (0.014, 0.020, 0.027), rough=0.04, coat=1.0), Q.glass("rail_glass", (0.62, 0.70, 0.70))
        warm = [col(f"win{i}", c, glow=g) for i, (c, g) in enumerate((((1.0, 0.64, 0.32), 2.4), ((1.0, 0.80, 0.56), 1.7), ((0.78, 0.88, 1.0), 1.4), ((1.0, 0.52, 0.24), 1.0)))]
        W, H, d = bays * bay, floors * floor + 0.9, 0.10 if style == "glass" else 0.24
        for face, wide in ((0, W), (1, depth), (2, depth)):
            nb = bays if face == 0 else max(2, int(depth / bay))
            bw = wide / nb
            mx = {0: Matrix.Identity(4), 1: Matrix.Translation((W / 2, depth / 2, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 2: Matrix.Translation((-W / 2, depth / 2, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")}[face]
            for i in range(nb):
                for j in range(floors):
                    x0, z0 = -wide / 2 + i * bw, j * floor + 0.3
                    f0, f1, g0, g1 = (0.03, 0.97, 0.06, 0.95) if style == "glass" else (0.14, 0.86, 0.10, 0.84) if style == "flat" else (0.28, 0.72, 0.28, 0.84)
                    if shop and j == 0:
                        f0, f1, g0, g1 = 0.04, 0.96, 0.04, 0.86
                    a, b, lo, hi = x0 + bw * f0, x0 + bw * f1, z0 + floor * g0, z0 + floor * g1
                    v = [(x0, 0, z0), (x0 + bw, 0, z0), (x0 + bw, 0, z0 + floor), (x0, 0, z0 + floor), (a, 0, lo), (b, 0, lo), (b, 0, hi), (a, 0, hi), (a, d, lo), (b, d, lo), (b, d, hi), (a, d, hi)]
                    on = rnd.random() < lit * (1.7 if shop and j == 0 else 1.0)
                    k.add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 9, 8), (5, 6, 10, 9), (6, 7, 11, 10), (7, 4, 8, 11), (8, 9, 10, 11)], [trim if style == "glass" else w] * 4 + [trim] * 4 + [rnd.choice(warm) if on else dark], False, mx)
                    for q in (0.33, 0.66) if style != "brick" else (0.5,):
                        k.box((0.05, 0.05, hi - lo), (a + (b - a) * q, d - 0.03, (lo + hi) / 2), trim, mx=mx)
                    if on and style != "glass" and rnd.random() < 0.6:                 # rèm kéo nửa, bóng đồ đạc sau kính
                        k.box(((b - a) * rnd.uniform(0.15, 0.4), 0.02, hi - lo), (a + (b - a) * rnd.choice((0.12, 0.85)), d - 0.02, (lo + hi) / 2), col("curtain", (0.40, 0.36, 0.30), rough=0.9), mx=mx)
                    if style == "flat" and face == 0 and j and (i + seed) % 2 == 0:
                        k.box((bw * 0.92, 1.1, 0.14), ((a + b) / 2, -0.55, z0 + 0.12), w, mx=mx).box((bw * 0.90, 0.02, 0.95), ((a + b) / 2, -1.06, z0 + 0.70), rail, mx=mx).box((bw * 0.92, 0.05, 0.04), ((a + b) / 2, -1.06, z0 + 1.19), trim, mx=mx)
                        if rnd.random() < 0.6:
                            k.ball((a + 0.4, -0.75, z0 + 0.75), 0.30, col("balcony_green", (0.03, 0.08, 0.02), rough=0.9), 8, (1, 0.8, 1.1), mx=mx)
            k.box((wide, 0.02, 0.3), (0, 0.01, 0.15), trim, mx=mx).box((wide + 0.1, 0.3, 0.5), (0, 0.12, H - 0.35), trim if style == "glass" else w, mx=mx)
        k.box((W, depth, 0.1), (0, depth / 2, H - 0.45), dark).box((2.4, 2.0, 1.6), (W * 0.2, depth * 0.5, H + 0.3), trim)
        return k.mesh(n)
    return Q.shared(f"tower{seed}_{bays}_{floors}_{lit}_{wall}_{style}{shop}", make)


TOWN = (("brick", (0.33, 0.175, 0.115)), ("flat", (0.42, 0.385, 0.33)), ("brick", (0.40, 0.275, 0.20)), ("flat", (0.27, 0.255, 0.24)))


def skyline(name="sky_line", y=220, n=26, width=420, lit=0.3, seed=2, tall=(8, 26), x=0.0, deep=70, sort=None):
    """Thành phố xa sau cảnh: chung cư, văn phòng kính cao thấp. sort=TOWN: phố gạch, vữa (không có tháp kính phản chiếu trời)."""
    rnd = R.rng(seed)
    sort = sort or (("flat", (0.36, 0.33, 0.30)), ("glass", (0.10, 0.11, 0.12)), ("flat", (0.22, 0.20, 0.19)), ("glass", (0.13, 0.14, 0.15)))
    kinds = [put(f"{name}{i}", tower(seed + i, 5 + i, tall[0] + (tall[1] - tall[0]) * i // 3, 14, lit, wall, style)) for i, (style, wall) in enumerate(sort)]
    rows = [[] for _ in kinds]
    for k in range(n):
        rows[rnd.choice((0, 0, 1, 1, 2, 3))].append((x - width / 2 + width * (k + rnd.uniform(0.1, 0.9)) / n, y + rnd.uniform(0, deep), 0, rnd.uniform(-0.2, 0.2), rnd.uniform(0.85, 1.2)))
    for i, r in enumerate(rows):
        scatter(f"{name}s{i}", kinds[i], r)
        kinds[i].hide_render = True


def crowd(name, spots, seed=2, tone=1.0, cheer=0.35, S=None):
    """Khán giả ngồi: spots = [(x, y, z, hướng rad)] (0 = mặt về −y). Sáu kiểu áo, nhấp nhổm nhẹ."""
    rnd, rows = R.rng(seed), [[] for _ in range(6)]
    for q in spots:
        rows[rnd.randrange(6)].append((*q[:3], q[3] + rnd.uniform(-0.25, 0.25), rnd.uniform(0.92, 1.08)))
    cs = ((0.42, 0.05, 0.03), (0.05, 0.12, 0.34), (0.55, 0.53, 0.48), (0.05, 0.05, 0.06), (0.60, 0.34, 0.04), (0.07, 0.25, 0.16))
    for i, r in enumerate(rows):
        def make(n, i=i):
            k, a = Kit(), fabric(f"fan{i}", tuple(c * tone for c in cs[i]))
            sk, h, p = col(f"fan_face{i % 3}", tuple(c * tone for c in ((0.48, 0.27, 0.18), (0.24, 0.12, 0.07), (0.56, 0.35, 0.25))[i % 3]), rough=0.6), col("fan_hair", (0.03, 0.018, 0.01)), fabric("fan_legs", (0.03, 0.035, 0.05))
            k.ball((0, -0.02, 0.78), 0.10, sk, 8, (0.8, 0.95, 1.15)).ball((0, 0.015, 0.81), 0.105, h, 8, (0.86, 0.92, 1.0)).tube([(0, 0.03, 0.02), (0, 0.01, 0.35), (0, 0, 0.60)], 0.155, a, n=7, radii=[1.0, 1.05, 0.55])
            for s in (-1, 1):
                k.tube([(s * 0.09, 0, 0.05), (s * 0.10, -0.38, 0.08), (s * 0.10, -0.40, -0.36)], 0.07, p, n=5)
                up = i in (1, 4) and s > 0
                k.tube([(s * 0.18, 0, 0.55), (s * 0.27, -0.10, 0.80 if up else 0.30), (s * 0.22, -0.16, 1.08) if up else (s * 0.12, -0.28, 0.24)], 0.045, a, n=5, radii=[1.1, 0.9, 0.7])
            return k.mesh(n)
        c = put(f"{name}{i}", Q.shared(f"fan{i}_{tone}", make))
        if S:
            S.move(c, lambda g, i=i: Vector((0.02 * math.sin(g / 30 * 1.9 + i * 2), 0, 0.045 * cheer * max(0, math.sin(g / 30 * (4.1 + i * 0.3) + i * 1.3)))))
        c.hide_render = True
        scatter(f"{name}s{i}", c, r)


def stands(name, curve, rows=16, rise=0.42, run=0.80, m=None, seat=(0.06, 0.12, 0.30), fill=0.82, seed=4, people=True, S=None, tone=1.0, base=1.2, pitch=0.62):
    """Khán đài bậc: curve(u 0..1) → (điểm chân (x, y), pháp tuyến ra ngoài (x, y)). Mỗi bậc có hàng ghế và người."""
    con, st = m or grain("stand_conc", (0.10, 0.10, 0.10), (0.20, 0.195, 0.19), scale=6, bump=0.2, rough=0.9), col(f"seat{seat}", seat, rough=0.5)
    us = np.linspace(0, 1, 90)
    pts = [curve(u) for u in us]
    k, prof = Kit(), [(0, 0), (0, base)] + [q for i in range(rows) for q in ((i * run + 0.02, base + i * rise), ((i + 1) * run, base + i * rise), ((i + 1) * run, base + (i + 1) * rise))]
    k.grid([[(p[0] + n[0] * a, p[1] + n[1] * a, z) for a, z in prof] for p, n in pts], con, smooth=False)
    k.ob(f"{name}_steps")
    ln = np.concatenate([[0], np.cumsum([math.dist(a[0], b[0]) for a, b in zip(pts, pts[1:])])])
    rnd, spots, chairs = R.rng(seed), [], []
    for i in range(rows):
        cnt = int(ln[-1] / pitch)
        for j in range(cnt):
            if j % 24 in (0, 1):                                                   # lối đi
                continue
            p, n = curve(float(np.interp((j + 0.5) / cnt * ln[-1], ln, us)))
            a = i * run + 0.48
            q, yaw = (p[0] + n[0] * a, p[1] + n[1] * a, base + i * rise), math.atan2(n[0], -n[1]) + math.pi
            chairs.append((*q, yaw, 1.0))
            if people and rnd.random() < fill:
                spots.append((q[0], q[1], q[2] + 0.42, yaw))
    c = put(f"{name}_chair", Q.shared(f"chair{seat}", lambda n: Kit().box((0.46, 0.42, 0.05), (0, 0, 0.40), st, 0.02).box((0.46, 0.05, 0.42), (0, 0.22, 0.62), st, 0.02).box((0.06, 0.3, 0.38), (0, 0.08, 0.2), st).mesh(n)))
    scatter(f"{name}_chairs", c, chairs)
    if people:
        crowd(f"{name}_fans", spots, seed, tone, S=S)
    return NS(spots=spots, chairs=chairs)


def _shaft_mat(name, color, strength):
    """Vệt nắng: phát sáng nhẹ, mờ dần ở mép và hai đầu (toạ độ UV của lưới 2 × 2 không có, nên dùng Generated)."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, add, tr, em, geo = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeAddShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeNewGeometry"))
        em.inputs[0].default_value = (*color, 1)
        par = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Parametric"], par.inputs[0])
        u = par.outputs["X"]
        soft_ = _m(nt, "POWER", _m(nt, "MULTIPLY", _m(nt, "MULTIPLY", u, _m(nt, "SUBTRACT", 1.0, u)), 4.0), 1.6)
        nt.links.new(_m(nt, "MULTIPLY", soft_, strength), em.inputs[1])
        nt.links.new(tr.outputs[0], add.inputs[0])
        nt.links.new(em.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs[0])
        m.cycles.emission_sampling, m["haze"] = "NONE", True
        return m
    return Q.mat(name, make)
