"""Nước của phim `belly`: mặt nước nhìn từ trên và từ dưới, vệt nắng đáy bể, sương nước, tấm nước bắn, giọt, bọt khí, khoang khí sau người lao xuống.

Mọi lưới đổi hình theo khung nằm trong dãy khoá hình (chạy lại khung nào cũng ra đúng hình đó, nhoè chuyển động đúng thật)."""
import math

import bpy
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Vector

TAU, G = math.tau, 9.81


def s1(x, a=0.0, b=1.0):
    x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def slow(rows):
    """Đồng hồ quay chậm: rows = [(khung phim, giây thật)] → hàm(khung) → giây thật, đi thẳng giữa các mốc."""
    xs, ys = zip(*rows, strict=True)
    k0, k1 = (ys[1] - ys[0]) / (xs[1] - xs[0]), (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return lambda g: ys[0] + (g - xs[0]) * k0 if g < xs[0] else ys[-1] + (g - xs[-1]) * k1 if g > xs[-1] else float(np.interp(g, xs, ys))


# ================================================================ lưới đổi hình
def grid_faces(nu, nv, wrap=False):
    """Ô vuông của lưới nu × nv; wrap = vòng kín theo v."""
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing="ij"))
    k = (j + 1) % nv
    return np.stack([i * nv + j, i * nv + k, (i + 1) * nv + k, (i + 1) * nv + j], 1)


def morph(S, name, fn, faces, mat, attrs=None, shadow=False):
    """Lưới có toạ độ fn(khung phim) → mảng (n, 3)."""
    first = np.asarray(fn(S.film[0]), np.float32)
    ob = P.put(name, P.quads(name, first, faces, mat))
    for k, v in (attrs or {}).items():
        ob.data.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32).ravel())
    ob.visible_shadow = shadow
    ob.shape_key_add(name="base")
    for g, f in zip(S.film, S.frames, strict=True):
        key = ob.shape_key_add(name=f"f{f}", from_mix=False)
        key.data.foreach_set("co", np.asarray(fn(g), np.float32).ravel())
        hold = f in R.CUTS
        for at, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            key.value = v
            key.keyframe_insert("value", frame=at)
        if hold:
            key.value = 1.0
            key.keyframe_insert("value", frame=f + 1)
    R.linear(ob.data.shape_keys)
    return ob


BALL = None


def _ico(sub):
    import bmesh  # noqa: PLC0415
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    v, f = np.array([q.co for q in bm.verts]), np.array([[e.index for e in q.verts] for q in bm.faces])
    bm.free()
    return v, f


def beads(S, name, fn, mat, sub=2, shadow=False):
    """Đám giọt, bọt: fn(khung) → (vị trí (n, 3), cỡ (n,)[, kéo dài (n, 3)]). Cỡ 0 = không thấy."""
    v, f = _ico(sub)

    def cube(g):
        p, r, *st = fn(g)
        out = p[:, None] + v[None] * np.asarray(r)[:, None, None]
        if st:                                                                     # giọt đang bay kéo dài theo hướng bay
            d = st[0]
            ln = np.linalg.norm(d, axis=1, keepdims=True)
            u = d / np.maximum(ln, 1e-9)
            along = np.einsum("nk,vk->nv", u, v)
            out += (along * np.asarray(r)[:, None] * np.minimum(1.4, ln))[:, :, None] * u[:, None]
        return out.reshape(-1, 3)
    n = len(fn(S.film[0])[1])
    faces = (f[None] + np.arange(n)[:, None, None] * len(v)).reshape(-1, 3)
    return morph(S, name, cube, faces, mat, shadow=shadow)


# ================================================================ vật liệu
def _new(name):
    m = bpy.data.materials.new(Q.tagged(name))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    return m, nt, out


def _clock(S, nt, fn):
    v = nt.nodes.new("ShaderNodeValue")
    S.value(v.outputs[0], "default_value", fn)
    return v.outputs[0]


def _pos(nt, scale=(1, 1, 1)):
    g, mp = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(g.outputs["Position"], mp.inputs[0])
    return mp.outputs[0], g


def _noise4(nt, vec, w, scale, detail=3, rough=0.5):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions = "4D"
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
    nt.links.new(vec, n.inputs["Vector"])
    nt.links.new(w, n.inputs["W"])
    return n.outputs[0]


def surface(S, name="water", tint=(0.86, 0.97, 0.98), *, rough=0.0, ripple=0.35, scale=3.2, rate=0.35, clock=None, foam=0.0):
    """Mặt nước thật: khúc xạ và phản chiếu theo góc (nhìn từ dưới lên có cửa sổ trời Snell). foam > 0: thuộc tính `foam` của lưới thành bọt trắng."""
    m, nt, out = _new(name)
    gl = nt.nodes.new("ShaderNodeBsdfGlass")
    gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, gl.inputs["IOR"].default_value = (*tint, 1), rough, 1.333
    vec, _g = _pos(nt)
    w = _clock(S, nt, clock or (lambda g: g / 30 * rate))
    h = P._m(nt, "ADD", _noise4(nt, vec, w, scale, 2, 0.5), P._m(nt, "MULTIPLY", _noise4(nt, vec, w, scale * 4.1, 2, 0.5), 0.22))
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = ripple, 0.045
    nt.links.new(h, b.inputs["Height"])
    nt.links.new(b.outputs[0], gl.inputs["Normal"])
    last = gl.outputs[0]
    if foam:
        at, df, mx = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeBsdfDiffuse"), nt.nodes.new("ShaderNodeMixShader")
        at.attribute_name = "foam"
        df.inputs[0].default_value = (0.93, 0.96, 0.97, 1)
        lace = _noise4(nt, vec, w, 26, 5, 0.65)
        k = P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", P._m(nt, "ADD", lace, P._m(nt, "MULTIPLY", at.outputs["Fac"], 0.62)), 0.72), 6.0, clamp=True)
        nt.links.new(P._m(nt, "MULTIPLY", k, _clock(S, nt, foam) if callable(foam) else foam, clamp=True), mx.inputs[0])
        nt.links.new(last, mx.inputs[1])
        nt.links.new(df.outputs[0], mx.inputs[2])
        last = mx.outputs[0]
    nt.links.new(last, out.inputs[0])
    m["own"] = True
    return m


def calm_water(ob):
    """Mặt nước không chặn nắng và ánh trời xuống đáy."""
    ob.visible_shadow = ob.visible_diffuse = False
    return ob


def spray_mat(name="spray", white=0.55, clear=0.55, holes=1.0):
    """Tấm nước mỏng đang bay: gần gốc trong veo và bóng, ra tới mép thì trắng, rách thành sợi (thuộc tính `age` 0 = mép, 1 = gốc)."""
    m, nt, out = _new(name)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "age"
    st = nt.nodes.new("ShaderNodeAttribute")
    st.attribute_name = "fing"
    tr, gl, df, tl, a, b, c, fr = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeBsdfDiffuse", "ShaderNodeBsdfTranslucent", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    tr.inputs[0].default_value, gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value = (0.90, 0.97, 0.98, 1), (1, 1, 1, 1), 0.06
    df.inputs[0].default_value = tl.inputs[0].default_value = (0.93, 0.97, 0.98, 1)
    fr.inputs[0].default_value = 0.42
    half = nt.nodes.new("ShaderNodeMixShader")
    half.inputs[0].default_value = 0.5
    nt.links.new(df.outputs[0], half.inputs[1])
    nt.links.new(tl.outputs[0], half.inputs[2])
    vec, _g = _pos(nt)
    n = R._noise(nt, vec, 34, 4, 0.6)
    tip = P._m(nt, "SUBTRACT", 1.0, at.outputs["Fac"])
    nt.links.new(fr.outputs["Facing"], a.inputs[0])                                # trong veo ↔ bóng ở góc nghiêng
    nt.links.new(tr.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    milky = P._m(nt, "ADD", P._m(nt, "MULTIPLY", P._m(nt, "POWER", tip, 1.2), white), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", n, 0.42), 0.9), clamp=True)
    nt.links.new(milky, b.inputs[0])
    nt.links.new(a.outputs[0], b.inputs[1])
    nt.links.new(half.outputs[0], b.inputs[2])
    keep = P._m(nt, "SUBTRACT", P._m(nt, "ADD", P._m(nt, "MULTIPLY", n, 0.9), P._m(nt, "MULTIPLY", st.outputs["Fac"], 0.55)), P._m(nt, "MULTIPLY", P._m(nt, "POWER", tip, 1.6), 0.95 * holes))
    nt.links.new(P._m(nt, "MULTIPLY_ADD", keep, 9.0, 0.5 - clear, clamp=True), c.inputs[0])
    clear_ = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(clear_.outputs[0], c.inputs[1])
    nt.links.new(b.outputs[0], c.inputs[2])
    nt.links.new(c.outputs[0], out.inputs[0])
    return m


def drop_mat(name="drops"):
    """Giọt nước ngoài nắng: lõi trong, viền sáng trắng."""
    m, nt, out = _new(name)
    tr, gl, df, a, b, fr = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeBsdfDiffuse", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeLayerWeight"))
    tr.inputs[0].default_value, gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, df.inputs[0].default_value = (0.86, 0.95, 0.97, 1), (1, 1, 1, 1), 0.05, (0.94, 0.97, 0.98, 1)
    fr.inputs[0].default_value, b.inputs[0].default_value = 0.42, 0.09       # trong là chính: trộn nhiều trắng thì thành bi nhựa
    nt.links.new(fr.outputs["Facing"], a.inputs[0])
    nt.links.new(tr.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    nt.links.new(a.outputs[0], b.inputs[1])
    nt.links.new(df.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs[0])
    return m


def bubble_mat(name="bubbles"):
    """Bọt khí trong nước: rìa sáng như gương (phản xạ toàn phần), lòng trong."""
    m, nt, out = _new(name)
    tr, gl, em, a, b, fr, pw = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeMixShader", "ShaderNodeLayerWeight", "ShaderNodeMath"))
    gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value = (0.92, 1, 1, 1), 0.04
    tr.inputs[0].default_value, em.inputs[0].default_value, em.inputs[1].default_value = (0.93, 0.99, 1, 1), (0.72, 0.94, 1.0, 1), 0.55
    fr.inputs[0].default_value, pw.operation, pw.inputs[1].default_value, b.inputs[0].default_value = 0.5, "POWER", 1.6, 0.18
    nt.links.new(fr.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], a.inputs[0])
    nt.links.new(tr.outputs[0], a.inputs[1])
    nt.links.new(gl.outputs[0], a.inputs[2])
    nt.links.new(a.outputs[0], b.inputs[1])
    nt.links.new(em.outputs[0], b.inputs[2])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    return m


def air_wall(name="cavity"):
    """Vách khoang khí trong nước, nhìn từ phía nước (pháp tuyến hướng ra nước)."""
    m, nt, out = _new(name)
    gl = nt.nodes.new("ShaderNodeBsdfGlass")
    gl.inputs["Color"].default_value, gl.inputs["IOR"].default_value, gl.inputs["Roughness"].default_value = (0.97, 1, 1, 1), 0.75, 0.0
    vec, _g = _pos(nt)
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.28, 0.02
    nt.links.new(R._noise(nt, vec, 13, 3, 0.55), b.inputs["Height"])
    nt.links.new(b.outputs[0], gl.inputs["Normal"])
    nt.links.new(gl.outputs[0], out.inputs[0])
    return m


def caustic(S, m, power=1.1, scale=2.6, rate=0.55, clock=None, up=True):
    """Lưới vệt nắng lượn trên đáy, thành bể hoặc da người dưới nước: cộng vào màu sẵn có của vật liệu `m`."""
    nt = m.node_tree
    p = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if p is None or m.get("caustic"):
        return m
    vec, geo = _pos(nt, (1, 1, 0.22))
    w = _clock(S, nt, clock or (lambda g: g / 30 * rate))
    warp = nt.nodes.new("ShaderNodeVectorMath")
    warp.operation = "MULTIPLY_ADD"
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.noise_dimensions, n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = "4D", scale * 0.7, 1
    nt.links.new(vec, n.inputs["Vector"])
    nt.links.new(w, n.inputs["W"])
    nt.links.new(n.outputs["Color"], warp.inputs[0])
    warp.inputs[1].default_value = (0.55, 0.55, 0.55)
    nt.links.new(vec, warp.inputs[2])
    tot = None
    for k, off in ((1.0, 0.0), (1.55, 4.7)):
        v = nt.nodes.new("ShaderNodeTexVoronoi")
        v.voronoi_dimensions, v.feature = "4D", "SMOOTH_F1"
        v.inputs["Scale"].default_value, v.inputs["Smoothness"].default_value = scale * k, 0.35
        nt.links.new(warp.outputs[0], v.inputs["Vector"])
        nt.links.new(P._m(nt, "ADD", w, off), v.inputs["W"])
        q = P._m(nt, "POWER", P._m(nt, "MULTIPLY", v.outputs["Distance"], 1.25), 3.4)
        tot = q if tot is None else P._m(nt, "MULTIPLY", P._m(nt, "ADD", tot, q), 0.6)
    if up:                                                                         # chỉ mặt nào ngửa lên trời mới có nắng
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(geo.outputs["Normal"], sep.inputs[0])
        tot = P._m(nt, "MULTIPLY", tot, P._m(nt, "ADD", P._m(nt, "MULTIPLY", sep.outputs["Z"], 0.8), 0.25, clamp=True))
    base = p.inputs["Base Color"]
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    if base.links:
        nt.links.new(base.links[0].from_socket, mul.inputs[6])
    else:
        mul.inputs[6].default_value = tuple(base.default_value)
    mul.inputs[7].default_value = (0.95, 1.0, 0.90, 1)
    nt.links.new(mul.outputs[2], p.inputs["Emission Color"])
    nt.links.new(P._m(nt, "MULTIPLY", tot, power), p.inputs["Emission Strength"])
    m.cycles.emission_sampling = "NONE"
    m["caustic"] = m["own"] = True
    return m


def murk(S, near=(0.10, 0.46, 0.55), deep=(0.012, 0.13, 0.22), *, depth=6.0, start=0.3, top=0.94, skip=()):
    """Nước đục dần theo khoảng cách tới máy, phía trên sáng, phía dưới tối. Gọi sau cùng, khi mọi vật đã có."""
    g = bpy.data.node_groups.new(f"murk|{S.name}", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    i, o, cd, geo, lp, em, mx, sep = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "ShaderNodeCameraData", "ShaderNodeNewGeometry", "ShaderNodeLightPath", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeSeparateXYZ"))
    g.links.new(geo.outputs["Incoming"], sep.inputs[0])
    up = P._m(g, "MULTIPLY_ADD", sep.outputs["Z"], -0.62, 0.45, clamp=True)
    g.links.new(P._mix(g, up, deep, near), em.inputs[0])
    far = P._m(g, "DIVIDE", P._m(g, "MAXIMUM", P._m(g, "SUBTRACT", cd.outputs["View Distance"], start), 0.0), -depth)
    f = P._m(g, "MULTIPLY", P._m(g, "SUBTRACT", 1.0, P._m(g, "EXPONENT", far)), top)
    g.links.new(P._m(g, "MULTIPLY", f, lp.outputs["Is Camera Ray"]), mx.inputs[0])
    g.links.new(i.outputs[0], mx.inputs[1])
    g.links.new(em.outputs[0], mx.inputs[2])
    g.links.new(mx.outputs[0], o.inputs[0])
    done, twin = {c["stage"] for c in S.spec["cams"]}, {}
    for ob in bpy.data.objects:                                                    # vật liệu dùng chung với sân khấu khác: lấy bản sao rồi mới nhuộm màu nước
        if any(c.name in done or c.get("keep") for c in ob.users_collection):
            continue
        for q in ob.material_slots:
            if q.material and q.material.get("seen"):
                if q.material.name not in twin:
                    twin[q.material.name] = q.material.copy()
                    twin[q.material.name]["seen"] = False
                q.material = twin[q.material.name]
    for m in bpy.data.materials:
        if m.get("seen") or m.get("haze") or m.get("murk") or not m.use_nodes or any(s in m.name for s in skip) or "/" in m.name:
            continue
        nt = m.node_tree
        out = next((n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if out is None or not out.inputs[0].links:
            continue
        h = nt.nodes.new("ShaderNodeGroup")
        h.node_tree = g
        nt.links.new(out.inputs[0].links[0].from_socket, h.inputs[0])
        nt.links.new(h.outputs[0], out.inputs[0])
        m["murk"], m["own"], m.cycles.emission_sampling = True, True, "NONE"


def rays(S, n=9, spread=3.4, deep=5.0, seed=4, tilt=(0.30, 0.12), color=(0.62, 0.95, 0.95), strength=0.055, y=(0.5, 5.0)):
    """Cột nắng xiên trong nước, lay nhẹ."""
    rnd, m = R.rng(seed), P._shaft_mat("ray", color, strength)
    for i in range(n):
        x, yy, w = rnd.uniform(-spread, spread), rnd.uniform(*y), rnd.uniform(0.10, 0.42)
        ob = Q.Kit().grid([[(-w / 2, 0, 0), (w / 2, 0, 0)], [(-w * 1.1 + tilt[0] * deep, tilt[1] * deep, -deep), (w * 1.1 + tilt[0] * deep, tilt[1] * deep, -deep)]], m).ob(f"ray{i}")
        ob.visible_shadow = False
        ph = rnd.uniform(0, 6)
        S.move(ob, lambda g, x=x, yy=yy, ph=ph: Vector((x + 0.10 * math.sin(g / 30 * 0.8 + ph), yy, 0.02)))


# ================================================================ chuyển động của nước
def crown(S, name, rim, out, t_of, mat, *, speed=5.0, rise=0.55, life=0.16, ages=22, ragged=0.35, seed=3, reach=1.0, z0=0.0, thin=2.2, wrap=True):
    """Tấm nước bị ép bắn ra quanh vật vừa chạm: mỗi hạt nước rời mép lúc τ rồi bay theo đường ném xiên thật.

    rim = (m, 3) điểm quanh mép, out = (m, 3) hướng ra ngoài, speed m/s lúc đầu, giảm dần trong `life` giây. t_of(khung) = giây thật từ lúc chạm."""
    rnd, m_ = np.random.RandomState(seed), len(rim)
    a = np.arange(m_) / m_ * TAU
    fing = sum(rnd.uniform(0.4, 1.0) * np.sin(k * a + rnd.uniform(0, 6)) for k in (5, 9, 14, 23, 37, 61))
    fing = fing / np.abs(fing).max()
    vx = 1 + ragged * fing
    up = rise * (1 + 0.5 * ragged * np.roll(fing, 7))
    q = np.linspace(0, 1, ages)[:, None]                                           # 0 = giọt đầu tiên (mép ngoài), 1 = vừa rời mặt nước

    def at(tau, t, vx=vx, up=up, rim=rim, out=out):
        k = np.exp(-tau / life * thin)
        v = speed * reach * (vx * k)[..., None] * out
        v = v + np.stack([0 * vx * k, 0 * vx * k, speed * up * k], -1)
        d = np.maximum(t - tau, 0)[..., None]
        p = rim + v * d
        p[..., 2] -= G / 2 * d[..., 0] ** 2
        return p, v

    def fn(g):
        t = t_of(g)
        if t <= 0:
            return np.broadcast_to(rim - (0, 0, 0.05), (ages, m_, 3)).reshape(-1, 3)
        p, _v = at(q * min(t, life) * np.ones((1, m_)), t)
        p[..., 2] = np.maximum(p[..., 2], z0 - 0.03)
        return p.reshape(-1, 3)
    age = np.broadcast_to(q, (ages, m_))
    ob = morph(S, name, fn, grid_faces(ages, m_, wrap), mat, {"age": age, "fing": np.broadcast_to(fing * 0.5 + 0.5, (ages, m_))})
    return ob, at, fing


def shower(S, name, at, rim, out, t_of, mat, n=1200, *, life=0.16, r=(0.003, 0.011), seed=5, z0=0.0, sub=2, spread=0.22, slowest=0.35, last=9.0):
    """Giọt vỡ ra từ tấm nước: cùng luật bay với `crown`, mỗi giọt nhanh chậm khác nhau. z0 = mặt nước nơi giọt rơi lại (hàm(x, y) hoặc số)."""
    rnd, m_ = np.random.RandomState(seed), len(rim)
    i, tau = rnd.randint(0, m_, n), life * rnd.uniform(0, 1, n) ** 1.7
    gain, lift = rnd.uniform(slowest, 1.12, n), 0.55 + 0.45 * rnd.uniform(0, 1, n)
    d = out[i] + rnd.normal(0, spread, (n, 3)) * (1, 1, 0.35)
    size = rnd.uniform(0, 1, n) ** 2.2 * (r[1] - r[0]) + r[0]
    floor = z0 if callable(z0) else (lambda x, y: np.full_like(x, z0))

    def fn(g):
        t = t_of(g)
        p, v = at(tau, t, vx=gain, up=lift * 0.8, rim=rim[i], out=d)
        v = v - np.array([0, 0, G]) * np.maximum(t - tau, 0)[:, None]
        on = (t > tau) & (p[:, 2] > floor(p[:, 0], p[:, 1]) - 0.01) & (t < last)
        return p, size * on, v * 0.16
    return beads(S, name, fn, mat, sub)


def oval(cx, cy, hx, hy, z, n=160, power=2.4):
    """Mép bầu dục (m, 3) và hướng ra ngoài."""
    a = np.arange(n) / n * TAU
    c, s = np.cos(a), np.sin(a)
    x, y = np.sign(c) * np.abs(c) ** (2 / power) * hx, np.sign(s) * np.abs(s) ** (2 / power) * hy
    nx, ny = np.sign(c) * np.abs(c) ** (2 - 2 / power) / hx, np.sign(s) * np.abs(s) ** (2 - 2 / power) / hy
    ln = np.hypot(nx, ny)
    return np.stack([cx + x, cy + y, np.full(n, float(z))], 1), np.stack([nx / ln, ny / ln, 0 * nx], 1)


def pond(S, name, xs, ys, h, mat, keep=None, attrs=None):
    """Mặt nước gợn: h(X, Y, khung) → cao độ."""
    X, Y = np.meshgrid(xs, ys)
    nx, ny = len(xs), len(ys)
    i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).reshape(-1)
    f = np.stack([i, i + 1, i + nx + 1, i + nx], 1)
    if keep is not None:
        c = np.stack([X.ravel(), Y.ravel()], 1)[f].mean(1)
        f = f[keep(c[:, 0], c[:, 1])]
    fn = lambda g: np.stack([X.ravel(), Y.ravel(), np.asarray(h(X, Y, g), float).ravel()], 1)  # noqa: E731
    return calm_water(morph(S, name, fn, f, mat, {k: v(X, Y) for k, v in (attrs or {}).items()}))


def ring(r, t, *, speed=1.1, size=0.02, wave=0.16, front=0.10, fade=0.9):
    """Gợn tròn lan từ một điểm chạm: cao độ theo khoảng cách r, giây t từ lúc chạm."""
    if t <= 0:
        return 0 * r
    edge = speed * t
    k = s1(edge - r, -front, front * 1.6)
    return size * np.exp(-t / fade) * np.cos(TAU * (r - edge) / wave) * k * np.exp(-r * 0.55) * (1 - np.exp(-t * 9))


def fizz(S, name, seeds, t_of, mat, *, n=500, r=(0.003, 0.014), rise=0.32, seed=6, spread=0.10, swirl=0.05, sub=2, life=2.6):
    """Bọt khí cuốn theo người rồi nổi lên: seeds(u) → (điểm sinh, giây sinh) với u ∈ 0..1."""
    rnd = np.random.RandomState(seed)
    born = [seeds(u) for u in np.sort(rnd.uniform(0, 1, n))]
    p0, t0 = np.array([tuple(b[0]) for b in born]), np.array([b[1] for b in born])
    d = rnd.normal(0, 1, (n, 3))
    size, ph = rnd.uniform(0, 1, n) ** 2.6 * (r[1] - r[0]) + r[0], rnd.uniform(0, TAU, (n, 3))

    def fn(g):
        t = np.maximum(t_of(g) - t0, 0)
        up = rise * (0.6 + 26 * size) * t
        p = p0 + d * (spread * (1 - np.exp(-t * 2.4)))[:, None] + swirl * np.sin(ph + t[:, None] * (3.1, 2.7, 1.3)) * s1(t, 0, 0.8)[:, None]
        p[:, 2] += up
        on = (t_of(g) > t0) * s1(t, 0, 0.05) * (p[:, 2] < -0.012) * (1 - s1(t, life * 0.8, life))
        return p, size * on
    return beads(S, name, fn, mat, sub)
