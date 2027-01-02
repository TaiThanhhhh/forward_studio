"""Hồ băng của phim `icefall`: lớp băng dày có vết nứt và bọt khí, hố vỡ thành mảng, nước tối, tuyết phủ có dấu chân, bờ thông.

Mặt băng z = 0, mặt nước z = WATER. Hố ở quanh gốc toạ độ; người đi từ bờ (+y) ra giữa hồ (−y). Đơn vị mét."""
import math

import belly_water as W
import bpy
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector

WATER, THICK, MID = -0.055, 0.15, np.array((0.0, 0.36))
SHORE, STEP = 11.0, 0.70
# góc (độ) và bán kính từng đỉnh của hố: cạnh thẳng, góc nhọn như băng vỡ thật
_CORNERS = [(-172, 0.72), (-141, 0.80), (-118, 0.80), (-97, 0.79), (-70, 0.82), (-44, 0.94), (-20, 0.80), (8, 0.74), (31, 0.95), (58, 0.92), (82, 0.86), (104, 0.86), (127, 0.98), (152, 0.86)]
HOURS = {                                                                          # nắng (hướng, cao), màu nắng, lực, phơi sáng, trời, nước sâu
    "dawn": ((-28, 7), (1.0, 0.60, 0.36), 3.4, 0.12, {"nishita": 0.085, "clouds": 0.42, "air": (0.88, 0.62, 0.56), "sunny": (2.6, 1.30, 0.66), "lit": (1.60, 0.98, 0.78), "shade": (0.42, 0.44, 0.60)}, (0.004, 0.022, 0.030)),
    "day": ((-48, 24), (1.0, 0.91, 0.78), 3.4, 0.0, {"nishita": 0.095, "clouds": 0.34, "air": (0.62, 0.74, 0.88), "sunny": (1.35, 1.25, 1.10), "lit": (1.15, 1.12, 1.06), "shade": (0.46, 0.55, 0.68)}, (0.004, 0.028, 0.034)),
    "dusk": ((38, 3), (0.86, 0.56, 0.72), 0.9, 0.55, {"nishita": 0.045, "clouds": 0.70, "air": (0.34, 0.33, 0.55), "sunny": (0.85, 0.46, 0.52), "lit": (0.62, 0.44, 0.62), "shade": (0.16, 0.18, 0.34)}, (0.003, 0.010, 0.022)),
    "night": ((38, 20), (0.46, 0.60, 1.0), 0.42, 0.75, {"stops": [(0.0, (0.030, 0.052, 0.105)), (0.35, (0.010, 0.020, 0.052)), (1.0, (0.004, 0.008, 0.026))], "stars": 1.0, "air": (0.030, 0.052, 0.105), "sunny": (0.045, 0.070, 0.125)}, (0.001, 0.004, 0.009)),
}


# ================================================================ hình hố
BACK = 84                                                                          # góc (độ) của chỗ mép sau bị vỡ thêm khi người chống tay leo thẳng


def _round(a, r, n, seed, bite):
    a, r = np.radians(a), np.array(r, float)
    c = MID + r[:, None] * np.stack([np.cos(a), np.sin(a)], 1)
    d = np.roll(c, -1, 0) - c
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))])
    u = np.linspace(0, s[-1], n, endpoint=False)
    i = np.searchsorted(s, u, "right") - 1
    p = c[i] + d[i] * ((u - s[i]) / (s[i + 1] - s[i]))[:, None]
    out = p - MID
    out /= np.linalg.norm(out, axis=1, keepdims=True)
    far = np.degrees(np.arctan2(out[:, 1], out[:, 0])) - BACK
    jag = np.interp(far, (-27, -21, -9, 4, 15, 24, 27), (0, 0.72, 0.92, 1.0, 0.84, 0.66, 0)) * bite
    return p + out * (jag + 0.012 * (P.fbm(u * 9, u * 0 + seed, seed, 4) - 0.5))[:, None], out


def rim(n=420, seed=3, bite=None):
    """Mép hố: n điểm (x, y) đi ngược chiều kim đồng hồ, và hướng ra ngoài. bite = mét băng vỡ thêm ở mép sau."""
    return _round([c[0] for c in _CORNERS], [c[1] for c in _CORNERS], n, seed, _HOLE["bite"] if bite is None else bite)


_HOLE = {"bite": 0.0}


def _measure(bite):
    _HOLE["bite"] = bite
    q = rim(720)[0] - MID
    a = np.arctan2(q[:, 1], q[:, 0])
    k = np.argsort(a)
    _HOLE["a"], _HOLE["r"] = a[k], np.linalg.norm(q, axis=1)[k]


_measure(0.0)


def beyond(x, y):
    """Cách mép hố bao xa theo đường từ tâm (âm = trong hố)."""
    x, y = np.asarray(x, float) - MID[0], np.asarray(y, float) - MID[1]
    return np.hypot(x, y) - np.interp(np.arctan2(y, x), _HOLE["a"], _HOLE["r"], period=math.tau)


def prism(name, p, thick, top, cut, seed=1, bevel=0.985):
    """Khối băng đáy phẳng từ một đa giác (n, 2) ngược chiều kim đồng hồ; mặt trên ở z = 0."""
    rnd = np.random.default_rng(seed)
    p = np.asarray(p, float)
    c, n = p.mean(0), len(p)
    ring = lambda k, z: np.concatenate([c + (p - c) * k, np.full((n, 1), float(z))], 1)  # noqa: E731
    k = Q.Kit()
    rows = [ring(1e-3, 0), ring(0.5, 0), ring(0.93, 0), ring(bevel, -0.003)]
    k.add(np.concatenate(rows).tolist(), W.grid_faces(len(rows), n, True)[:, ::-1].tolist(), top)
    wob = np.column_stack([rnd.normal(0, 0.0022, (n, 2)), np.zeros(n)])
    rows = [ring(bevel, -0.003)] + [ring(1.0, z) + wob * s for z, s in ((-0.010, 0.3), (-0.035, 1.5), (-0.065, -1.2), (-thick, 1.0))] + [ring(0.5, -thick), ring(1e-3, -thick)]
    k.add(np.concatenate(rows).tolist(), W.grid_faces(len(rows), n, True)[:, ::-1].tolist(), cut, smooth=False)
    return k.ob(name)


def chunk(bite, name="chunk"):
    """Mảng mép băng sẽ gãy rời (nằm khít giữa mép cũ và mép mới). Trả về (vật, tâm)."""
    old, new = rim(720, bite=0.0)[0], rim(720, bite=bite)[0]
    far = np.nonzero(np.linalg.norm(new - old, axis=1) > 0.012)[0]
    p = np.concatenate([new[far][::3], old[far][::-1][::3]])
    c = p.mean(0)
    return prism(name, p, 0.12, ice_mat(), cut_mat(), bevel=0.998), Vector((*c, 0.0))      # dựng ngay tại chỗ để vân băng nối liền tấm băng


# ================================================================ vật liệu
def ice_mat(name="lake_ice", frost=0.5, deep=(0.010, 0.040, 0.052), pale=(0.050, 0.130, 0.150)):
    """Mặt băng hồ: nền tối trong, vết rạn trắng đi sâu vào trong, chùm bọt khí tròn, chỗ mờ sương."""
    def make(n):
        m, nt, p = R._nodes(n)
        v, k = R._coords(nt), (lambda op, *a, **kw: P._m(nt, op, *a, **kw))
        warp = nt.nodes.new("ShaderNodeVectorMath")
        warp.operation = "MULTIPLY_ADD"
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = 1.7, 5
        nt.links.new(v, nz.inputs["Vector"])
        nt.links.new(nz.outputs["Color"], warp.inputs[0])
        warp.inputs[1].default_value = (0.9, 0.9, 0.0)
        nt.links.new(v, warp.inputs[2])
        line = None
        for sc, wide, amp in ((0.55, 0.0055, 1.0), (1.9, 0.0060, 0.55)):
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.feature, vo.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", sc
            nt.links.new(warp.outputs[0], vo.inputs["Vector"])
            a = k("MULTIPLY", k("SUBTRACT", 1.0, k("DIVIDE", vo.outputs["Distance"], wide * sc), clamp=True), amp)
            halo = k("MULTIPLY", k("SUBTRACT", 1.0, k("DIVIDE", vo.outputs["Distance"], 0.055 * sc), clamp=True), 0.16 * amp)      # vệt nứt ăn xiên xuống dưới: quầng mờ cạnh đường trắng
            a = k("MAXIMUM", a, halo)
            line = a if line is None else k("MAXIMUM", line, a)
        bub = nt.nodes.new("ShaderNodeTexVoronoi")
        bub.inputs["Scale"].default_value = 26
        nt.links.new(v, bub.inputs["Vector"])
        cluster = k("MULTIPLY", k("SUBTRACT", R._noise(nt, v, 1.3, 3, 0.5), 0.50), 9.0, clamp=True)
        size = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(bub.outputs["Color"], size.inputs[0])
        air = k("MULTIPLY", k("LESS_THAN", bub.outputs["Distance"], k("MULTIPLY_ADD", k("POWER", size.outputs["X"], 2.0), 0.34, 0.04)), k("MULTIPLY", cluster, 0.62))
        mist = k("MULTIPLY", k("SUBTRACT", k("ADD", R._noise(nt, v, 2.3, 7, 0.62), k("MULTIPLY", R._noise(nt, v, 21, 5, 0.6), 0.20)), 0.64 - 0.12 * frost), 4.5, clamp=True)
        base = P._mix(nt, R._noise(nt, v, 0.9, 5, 0.6), deep, pale)
        base = P._mix(nt, mist, base, (0.34, 0.45, 0.50))
        white = k("MAXIMUM", line, air)
        nt.links.new(P._mix(nt, white, base, (0.74, 0.84, 0.88)), p.inputs["Base Color"])
        nt.links.new(k("MULTIPLY_ADD", mist, 0.34, 0.07), p.inputs["Roughness"])
        p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value, p.inputs["IOR"].default_value = 0.5, 0.06, 1.31
        R._bump(nt, p, k("ADD", R._noise(nt, v, 3.2, 4, 0.5), k("MULTIPLY", line, 0.30)), 0.10, 0.010)
        return m
    return Q.mat(name, make)


def cut_mat(name="ice_cut"):
    """Mặt gãy của băng dày: xanh lục nhạt, ăn sáng, có lớp bọt trắng nằm ngang phía trên."""
    def make(n):
        m, nt, p = R._nodes(n)
        v, k = R._coords(nt), (lambda op, *a, **kw: P._m(nt, op, *a, **kw))
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(v, sep.inputs[0])
        top = k("MULTIPLY_ADD", sep.outputs["Z"], 16.0, 1.15, clamp=True)
        veil = k("MULTIPLY", k("SUBTRACT", R._noise(nt, R._coords(nt, (1, 1, 5)), 16, 6, 0.65), 0.42), 2.6, clamp=True)
        c = P._mix(nt, top, (0.060, 0.230, 0.250), (0.300, 0.560, 0.580))
        nt.links.new(P._mix(nt, k("MULTIPLY", veil, k("MULTIPLY_ADD", top, 0.55, 0.20)), c, (0.78, 0.88, 0.90)), p.inputs["Base Color"])
        p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.55, 0.05, (0.25, 0.75, 0.85)
        p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.16, 0.8, 0.05
        R._bump(nt, p, R._noise(nt, v, 34, 5, 0.6), 0.35, 0.004)
        return m
    return Q.mat(name, make)


def snow_mat(name="lake_snow"):
    return Q.grain(name, (0.66, 0.72, 0.82), (0.90, 0.92, 0.96), scale=9, bump=0.55, dist=0.010, rough=0.92)


def water_mat(S, name="lake_water", clock=None, ripple=0.22):
    """Nước hồ nhìn từ trên: trong, soi trời ở góc nghiêng; độ sâu tối do `sunk` lo. Không khúc xạ nên ít mẫu vẫn sạch."""
    m, nt, out = W._new(name)
    tr, gl, mx, fr, b = (nt.nodes.new(q) for q in ("ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeMixShader", "ShaderNodeFresnel", "ShaderNodeBump"))
    tr.inputs[0].default_value, gl.inputs["Color"].default_value, gl.inputs["Roughness"].default_value, fr.inputs["IOR"].default_value = (0.66, 0.84, 0.86, 1), (0.34, 0.42, 0.46, 1), 0.04, 1.33
    vec, _g = W._pos(nt)
    w = W._clock(S, nt, clock or (lambda g: g / 30 * 0.45))
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = ripple, 0.020
    nt.links.new(P._m(nt, "ADD", W._noise4(nt, vec, w, 6.5, 3, 0.5), P._m(nt, "MULTIPLY", W._noise4(nt, vec, w, 17, 2, 0.5), 0.12)), b.inputs["Height"])
    nt.links.new(b.outputs[0], gl.inputs["Normal"])
    nt.links.new(b.outputs[0], fr.inputs["Normal"])
    nt.links.new(fr.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    m["own"] = True
    return m


def sunk(S, hour, *, level=WATER, depth=0.11):
    """Thứ chìm dưới mặt nước tối dần theo độ sâu thật. Gọi sau khi mọi vật đã có, trước `P.haze`."""
    g = bpy.data.node_groups.new(f"sunk|{S.name}", "ShaderNodeTree")
    g.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    g.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    i, o, geo, sep, em, mx = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeEmission", "ShaderNodeMixShader"))
    em.inputs[0].default_value = (*HOURS[hour][5], 1)
    g.links.new(geo.outputs["Position"], sep.inputs[0])
    far = P._m(g, "DIVIDE", P._m(g, "MINIMUM", P._m(g, "SUBTRACT", sep.outputs["Z"], level), 0.0), depth)
    g.links.new(P._m(g, "SUBTRACT", 1.0, P._m(g, "EXPONENT", far)), mx.inputs[0])
    g.links.new(i.outputs[0], mx.inputs[1])
    g.links.new(em.outputs[0], mx.inputs[2])
    g.links.new(mx.outputs[0], o.inputs[0])
    for m in bpy.data.materials:
        if m.get("seen") or m.get("sunk") or not m.use_nodes or "/" in m.name or "lake_water" in m.name or "join" in m.name:
            continue
        out = next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
        if out is None or not out.inputs[0].links:
            continue
        h = m.node_tree.nodes.new("ShaderNodeGroup")
        h.node_tree = g
        m.node_tree.links.new(out.inputs[0].links[0].from_socket, h.inputs[0])
        m.node_tree.links.new(h.outputs[0], out.inputs[0])
        m["sunk"] = True
        m.cycles.emission_sampling = "NONE"


# ================================================================ băng, tuyết, dấu chân
def sheet(name="ice_sheet", hole=True, mat=None):
    """Tấm băng: mặt trên phẳng, mép hố sứt, mặt gãy dày 15 cm, mặt dưới gợn."""
    top, cut = mat or ice_mat(), cut_mat()
    if not hole:
        a = P.spread(6, 0.25, 160, 1.3)
        P.field(name, a, a, np.zeros((len(a), len(a))), top)
        return
    n = 420
    p, o = rim(n)
    ring = lambda d, z: np.concatenate([p + o * np.asarray(d).reshape(-1, 1), np.broadcast_to(np.asarray(z, float).reshape(-1, 1), (n, 1))], 1)  # noqa: E731
    u = np.arange(n) / n
    chip = 0.010 * P.fbm(u * 60, u * 0, 5, 3)
    rows = [ring(0.002 + chip, -0.010), ring(0.008 + chip * 1.4, -0.003)] + [ring(d, 0.0) for d in (0.03, 0.06, 0.12, 0.25, 0.5, 0.9, 1.6, 3, 6, 12, 25, 60, 170)]
    P.put(name, P.quads(name, np.concatenate(rows), W.grid_faces(len(rows), n, True)[:, ::-1], top))
    wall = []
    for j, z in enumerate(np.linspace(-0.010, -THICK, 9)):
        d = 0.002 + chip + 0.034 * (P.fbm(u * 46, u * 0 + z * 14, 8, 3) - 0.5) * min(1, j / 2) - 0.10 * (z / THICK) ** 2 * (0.2 + 0.8 * P.fbm(u * 14, u * 0, 11, 2))
        wall.append(ring(d, z + 0.008 * (P.fbm(u * 50, u * 0 + j, 9, 2) - 0.5) * min(1, j)))
    P.put(f"{name}_cut", P.quads(f"{name}_cut", np.concatenate(wall), W.grid_faces(len(wall), n, True), cut, smooth=False))


def way(y):
    """Đường người đi ra giữa hồ: từ chỗ con chó trên bờ chếch dần vào miệng hố."""
    u = np.clip((np.asarray(y, float) - 1.3) / 8.5, 0, 1)
    return -0.95 * u * u * (3 - 2 * u)


def steps(y0=SHORE - 0.2, y1=1.62, first="L"):
    """Dấu chân từ bờ ra hố: [(x, y, bên)], bước 70 cm, mũi chân hướng −y."""
    n = int((y0 - y1) / STEP) + 1
    return [(float(way(y0 - STEP * i)) + (0.11 if (i % 2 == 0) == (first == "L") else -0.11) + 0.02 * math.sin(i * 2.1), y0 - STEP * i, "L" if (i % 2 == 0) == (first == "L") else "R") for i in range(n)]


def sole(x, y, at, side):
    """Hình đế ủng quanh (0, 0): > 0 là bên trong dấu (mềm ở mép)."""
    s = 1 if side == "L" else -1
    u, v = (x - at[0]) * s, -(y - at[1])                                            # v = về phía mũi
    a = math.radians(7)
    u, v = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
    half = np.interp(v, (-0.155, -0.135, -0.06, 0.0, 0.08, 0.135, 0.165), (0.0, 0.036, 0.040, 0.034, 0.053, 0.045, 0.0))
    return np.clip((half - np.abs(u - 0.006 * np.sin(v * 12))) / 0.010, 0, 1)


def drift(x, y):
    """Độ dày tuyết trên băng (mét, ≤ 0 = băng trần), rồi dốc bờ."""
    t = 0.085 * (P.fbm(x * 0.42 + 3, y * 0.30, 21, 5) - 0.485) + 0.012 * (P.fbm(x * 3, y * 3, 4, 4) - 0.5)
    path = np.exp(-((x - way(y)) / 0.62) ** 2) * np.clip((y - 1.0) / 0.5, 0, 1)
    t = t + 0.045 * np.clip((np.hypot(x, y) - 2.6) / 2.6, 0, 1)                      # xa ống kính thì tuyết kín, khỏi lộ mép lưới thưa
    t = np.maximum(t, 0.050 * path + 0.010 * (P.fbm(x * 4, y * 4, 9, 3) - 0.6) * path) - 0.05 * (1 - path) * np.clip(1.25 - np.hypot(x, y - 0.3) / 1.9, 0, 1)
    t = t - 0.16 * np.exp(-(((x - 0.58) / 0.80) ** 2 + ((y - 2.05) / 0.62) ** 2) ** 2)      # gió quét trơ băng đúng chỗ người sẽ nhổm gối (C14)
    bank = np.clip((y - SHORE + 0.7 * (P.fbm(x * 0.25, 0 * x, 6, 3) - 0.5)) / 3.2, 0, 1)
    return np.where(bank > 0, np.maximum(t, 0.03), t) + 0.55 * bank * bank * (3 - 2 * bank) + 0.6 * np.clip((y - SHORE - 3) / 14, 0, 4) + 0.25 * bank * (P.fbm(x * 0.5, y * 0.5, 14, 4) - 0.5)


def snow(prints=None, *, hole=True, extra=None, clear=0.34, name="lake_snow", patch=None):
    """Lớp tuyết mỏng, chỗ có chỗ không, lõm đúng chỗ đế ủng đã dẫm. extra(X, Y) → mét lõm thêm (vệt lăn, vệt trườn)."""
    xs = np.unique(np.round(np.concatenate([P.spread(1.5, 0.021, 150, 1.16)]), 4))
    lo, hi = -np.array(P.spread(0.9, 0.05, 150, 1.16))[::-1], np.arange(0.9, SHORE + 0.3, 0.021)
    ys = np.concatenate([lo[lo < 0.88], hi, hi[-1] + np.array([q for q in P.spread(0.1, 0.05, 120, 1.14) if q > 0])])
    X, Y = np.meshgrid(xs, ys)
    Z = height(xs, ys, prints, hole=hole, extra=extra, clear=clear)
    return P.field(name, xs, ys, Z, snow_mat(), keep=lambda x, y: (beyond(x, y) > 0.24 if hole else np.full(np.shape(x), True)) & ~(_inside(x, y, patch) if patch else np.full(np.shape(x), False)))


def height(xs, ys, prints=None, *, hole=True, extra=None, clear=0.34):
    """Độ cao mặt tuyết trên lưới xs × ys (mét so với mặt băng; âm = trơ băng)."""
    X, Y = np.meshgrid(xs, ys)
    Z = drift(X, Y)
    for x, y, s in steps() if prints is None else prints:
        j, i = np.abs(ys - y) < 0.24, np.abs(xs - x) < 0.16
        box = np.ix_(j, i)
        d = sole(X[box], Y[box], (x, y), s)
        ring = np.clip(1 - np.abs(sole(X[box], Y[box], (x, y), s) - 0.02) / 0.02, 0, 1)
        Z[box] = Z[box] * (1 - 0.92 * d) + 0.007 * ring * (1 - d) + 0.0022 * d * (np.sin(Y[box] * 330) > 0.2)
    if extra:
        Z = Z - extra(X, Y)
    Z = Z - 0.004
    if hole:
        b = beyond(X, Y)
        Z = np.where(b < clear + 0.5, np.minimum(Z, -0.030 + 0.12 * (b - clear + 0.30 * (P.fbm(X * 3, Y * 3, 31, 4) - 0.5))), Z)
    return Z


def _inside(x, y, box):
    return (x > box[0] + 0.05) & (x < box[1] - 0.05) & (y > box[2] + 0.05) & (y < box[3] - 0.05)   # mảng sống chờm lên 5 cm: không hở khe


def cracks(S, name, at, when, *, n=7, far=1.6, grow=14, wide=0.0036, seed=3, z=0.0016, arc=(0, math.tau), down=False, mat=None):
    """Vết nứt chạy toả từ `at`: mỗi nhánh gãy khúc, tách nhánh, chạy dài dần từ khung `when` trong `grow` khung."""
    rnd, rows = np.random.default_rng(seed), []

    def run(p, a, left, s0, w):
        pts, s = [(p.copy(), s0)], s0
        while left > 0:
            d = rnd.uniform(0.045, 0.13)
            a += rnd.normal(0, 0.30)
            p = p + d * np.array((math.cos(a), math.sin(a)))
            s, left = s + d, left - d
            pts.append((p.copy(), s))
            if left > 0.18 and rnd.random() < 0.34:
                run(p.copy(), a + rnd.choice((-1, 1)) * rnd.uniform(0.5, 1.0), left * rnd.uniform(0.25, 0.55), s, w * 0.55)
        rows.append((pts, w, s))
    for i in range(n):
        run(np.array(at[:2], float), arc[0] + (arc[1] - arc[0]) * (i + rnd.uniform(0.2, 0.8)) / n, far * rnd.uniform(0.55, 1.0), 0.0, wide * rnd.uniform(0.7, 1.2))
    co, sd, ss, ww, end, faces = [], [], [], [], [], []
    for pts, w, s1 in rows:
        q = np.array([p[0] for p in pts])
        t = np.gradient(q, axis=0)
        t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
        b = len(co)
        for (p, s), d in zip(pts, t, strict=True):
            for k in (-1, 1):
                co.append(p), sd.append(np.array((-d[1], d[0])) * k), ss.append(s), ww.append(w * (0.55 + 0.9 * abs(math.sin(s * 23.0 + w * 900)))), end.append(s1)
        faces += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(len(pts) - 1)]
    co, sd, ss, ww, end = (np.array(q) for q in (co, sd, ss, ww, end))
    faces = np.array(faces)[:, ::-1 if down else 1]

    def fn(g):
        f = far * 1.05 * np.clip((g - when) / grow, 0, 1) ** 0.6
        k = np.clip((np.minimum(f, end) - ss) / 0.45, 0, 1) ** 0.7 * (g > when)           # thon dần tới đầu nhánh
        return np.concatenate([co + sd * (ww * k)[:, None], np.full((len(co), 1), z) - 0.03 * (1 - (k > 0))[:, None] * (-1 if down else 1)], 1)
    ob = W.morph(S, name, fn, faces, mat or Q.col("crack_white", (0.66, 0.77, 0.81), rough=0.35))
    return ob


def slab(name, size=(0.5, 0.34), seed=1, thick=0.105):
    """Mảng băng vỡ: đa giác góc nhọn, mặt trên đục nhẹ, cạnh gãy xanh. Gốc ở tâm mặt trên."""
    rnd = np.random.default_rng(seed)
    a = np.sort(np.linspace(0, math.tau, 7, endpoint=False) + rnd.uniform(-0.36, 0.36, 7))
    c = np.stack([np.cos(a) * size[0] / 2, np.sin(a) * size[1] / 2], 1) * rnd.uniform(0.78, 1.12, (7, 1))
    m, pts = 12, []
    for i in range(7):
        pts += [c[i] + (c[(i + 1) % 7] - c[i]) * t / m for t in range(m)]
    return prism(name, np.array(pts) + rnd.normal(0, 0.0016, (7 * m, 2)), thick, ice_mat("slab_ice", 0.9, (0.05, 0.14, 0.16), (0.16, 0.30, 0.33)), cut_mat(), seed)


def beanie(name="wool_hat", color=(0.50, 0.050, 0.035)):
    """Mũ len đỏ ướt, nằm nghiêng trên mặt nước."""
    k, wool = Q.Kit(), Q.grain(f"{name}_knit", tuple(c * 0.45 for c in color), color, scale=70, axis=(1, 1, 0.22), bump=1.0, dist=0.0035, rough=0.85)
    k_ = lambda z, r, f=0.0: [((r + 0.0024 * math.sin(a * 36)) * math.cos(a), (r + 0.0024 * math.sin(a * 36)) * 1.14 * math.sin(a) + f, z * (1 + 0.16 * math.sin(a + 1))) for a in np.linspace(0, math.tau, 216, endpoint=False)]  # noqa: E731
    cuff = Q.grain(f"{name}_cuff", tuple(c * 0.35 for c in color), tuple(c * 0.8 for c in color), scale=70, axis=(1, 1, 0.22), bump=1.0, dist=0.0045, rough=0.85)
    k.grid([k_(0.0, 0.094), k_(-0.003, 0.101), k_(0.004, 0.110), k_(0.040, 0.111), k_(0.050, 0.106), k_(0.050, 0.098)], cuff, wrap=True)
    k.grid([k_(0.046, 0.099), k_(0.075, 0.100, 0.004), k_(0.098, 0.090, 0.012), k_(0.112, 0.066, 0.024), k_(0.117, 0.034, 0.034), k_(0.116, 0.003, 0.038)], wool, wrap=True)
    k.grid([k_(0.0, 0.094), k_(0.05, 0.090), k_(0.090, 0.080), k_(0.104, 0.050, 0.02), k_(0.106, 0.002, 0.03)], Q.col("hat_inside", (0.06, 0.008, 0.008), rough=0.95), wrap=True)
    for i in range(260):                                                           # quả bông
        d = Vector(np.random.default_rng(i).normal(0, 1, 3)).normalized()
        k.tube([tuple(Vector((0, 0.038, 0.135)) + d * 0.004), tuple(Vector((0, 0.038, 0.135)) + d * 0.030)], 0.0022, Q.fabric("pompom", (0.80, 0.76, 0.68), 400), n=5, radii=[1, 0.7])
    return k.ob(name)


# ================================================================ cả cái hồ
def pool(S, waves=(), *, calm=0.0035, hour="day", clock=None, mat=None):
    """Mặt nước trong hố: nhấp nhô nhẹ, cộng các gợn trong `waves` (hàm (X, Y, khung) → mét)."""
    P.plane("lake_water_deep", -3, 3, -3, 3.9, Q.mat("lake_water_deep", lambda n: R.solid(n, (0, 0, 0), rough=1.0, glow=0.0)), -1.9)
    deep = bpy.data.materials[Q.tagged("lake_water_deep")].node_tree.nodes["Principled BSDF"]
    deep.inputs["Emission Color"].default_value, deep.inputs["Emission Strength"].default_value, deep.inputs["Specular IOR Level"].default_value = (*HOURS[hour][5], 1), 1.0, 0.0
    ang = np.linspace(0, math.tau, 48, endpoint=False)                              # vách tối dưới băng: không thì nhìn xiên qua nước thấy lọt ra trời
    rows = [np.column_stack([1.5 * np.cos(ang), MID[1] + 1.5 * np.sin(ang), np.full(48, z)]) for z in (-THICK + 0.05, -2.0)]
    P.put("lake_water_skirt", P.quads("lake_water_skirt", np.concatenate(rows), W.grid_faces(2, 48, True), bpy.data.materials[Q.tagged("lake_water_deep")]))
    a, b = np.arange(-1.06, 1.07, 0.022), np.arange(-0.62, 1.66, 0.022)

    def h(X, Y, g):
        z = WATER + calm * (np.sin(X * 9 + g * 0.16) * np.sin(Y * 8 - g * 0.13) + 0.6 * np.sin(X * 15 - Y * 11 + g * 0.21))
        for w in waves:
            z = z + w(X, Y, g)
        return np.minimum(z, 0.16)
    return W.pond(S, "lake_water", a, b, h, mat or water_mat(S, clock=clock), keep=lambda x, y: beyond(x, y) < 0.035)


def lake(S, hour="day", *, hole=True, prints=None, extra=None, waves=(), calm=0.0035, trees=True, clear=0.34, water=True, far=True, frost=0.5, bite=0.0, patch=None):
    """Dựng cả hồ. Gọi trước khi đặt đèn; `done(S, hour)` sau cùng."""
    sun, glow, power, expo, air, _deep = HOURS[hour]
    _measure(bite)
    P.begin(S, far=900.0, exposure=expo)
    P.dome(S, sun=sun, **air)
    sheet(hole=hole, mat=ice_mat(frost=frost))
    snow(prints, hole=hole, extra=extra, clear=clear, patch=patch)
    if hole and water:
        pool(S, waves, calm=calm, hour=hour)
    if far:
        wood = Q.grain("far_wood", (0.012, 0.022, 0.024), (0.060, 0.080, 0.085), scale=0.16, axis=(1, 1, 0.25), bump=0.9, dist=0.8, rough=0.95)
        P.hills("far_hills", wood, y=150, height=36, width=620, seed=12, scale=0.012, depth=110, base=-1)
        P.hills("far_hills2", wood, y=-420, height=46, width=900, seed=5, scale=0.009, depth=130, base=-1)
    if trees:
        rnd = R.rng(8)
        row = [(x + rnd.uniform(-1, 1), SHORE + 5.5 + rnd.uniform(0, 9), rnd.uniform(0.75, 1.25)) for x in np.arange(-26, 27, 2.9) if abs(x + 2.2) > 2.6]
        row += [(x + rnd.uniform(-1.5, 1.5), SHORE + 20 + rnd.uniform(0, 14), rnd.uniform(1.0, 1.6)) for x in np.arange(-44, 45, 3.6)]
        import icefall_air as A  # noqa: PLC0415
        A.firs([(x, y, float(drift(np.array([x]), np.array([y]))[0]) - 0.1, k) for x, y, k in row])
    P.sunlight(sun, power, glow, 0.9)


def done(S, hour="day", haze=(20, 210), wet=True):
    if wet:
        sunk(S, hour)
    P.haze(S, *haze)


__all__ = ["HOURS", "Matrix", "Vector", "beanie", "beyond", "cracks", "cut_mat", "done", "chunk", "ice_mat", "lake", "pool", "rim", "sheet", "slab", "snow", "steps"]
