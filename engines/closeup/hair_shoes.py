"""D-057 — giày, tóc, mũ, tai nghe cho tủ đồ (wardrobe.py)."""
import math

import bmesh
import bpy
import figure as F
import inner
import numpy as np
import rig as R
from garments import (
    BONE,
    IX,
    LACE,
    METAL,
    SOLE_THICK,
    TRUNK,
    Sheet,
    button,
    cord,
    emit,
    fabric,
    firm,
    fuse,
    half,
    hem,
    hoop,
    interp,
    loft,
    noise,
    ride,
    smooth_path,
    solid,
    st,
    strap,
    trim,
)
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

# ================================================================ giày: dựng quanh bàn chân phải ở dáng đứng, bên trái soi gương
#        y      giữa     nửa ngang  mu bàn chân (z)
FOOT = [(0.012, -0.060, 0.010, -0.020), (0.004, -0.0615, 0.025, 0.000), (-0.010, -0.064, 0.034, 0.010), (-0.03, -0.0685, 0.0400, 0.020), (-0.05, -0.0755, 0.0440, 0.026), (-0.07, -0.0835, 0.0470, 0.030),
        (-0.09, -0.092, 0.0490, 0.031), (-0.11, -0.1005, 0.0510, 0.028), (-0.13, -0.1095, 0.0525, 0.013), (-0.15, -0.1160, 0.0540, -0.002), (-0.17, -0.1215, 0.0545, -0.016), (-0.19, -0.1250, 0.0540, -0.029),
        (-0.21, -0.1275, 0.0505, -0.039), (-0.23, -0.1275, 0.0430, -0.046), (-0.248, -0.1250, 0.0310, -0.053), (-0.262, -0.1225, 0.0130, -0.062)]
LIFT = {"bare": 0.0, "socks": 0.002, "kneesocks": 0.002, "climbing": 0.006, "skates": 0.078}
SHOE = {"runners": dict(top=0.014, power=2.5, cloth="mesh"), "sneakers": dict(top=0.012, power=2.7, cloth="twill"), "boots": dict(top=0.120, power=2.6, cloth="twill"), "skates": dict(top=0.110, power=2.5, cloth="stretch"),
        "climbing": dict(top=0.004, power=2.4, cloth="stretch"), "moon": dict(top=0.10, power=2.6, cloth="suit")}


def foot(y):
    """(giữa, nửa ngang, mu) của bàn chân tại y."""
    return [float(np.interp(-y, [-f[0] for f in FOOT], [f[c] for f in FOOT])) for c in (1, 2, 3)]


def shoe(kind, vox=0.0052, trim_=True):
    """Một chiếc giày phải: thân, đế (bọt + cao su), dây. Mũi gập theo đốt ngón chân."""
    k, lo = SHOE[kind], F.LO
    grow, rings, shaft = {"climbing": -0.002, "boots": 0.003, "moon": 0.010}.get(kind, 0.0), [], []
    for y in np.linspace(0.010, -0.260, 34):
        cx, w, tp = foot(y)
        w, tp = max(0.006, w + grow), min(tp, 0.0) + grow * 0.7 + (0.004 if kind == "boots" and y < -0.18 else 0)
        z0 = lo - 0.002
        rings.append(hoop(Vector((cx, y, (z0 + tp) / 2)), (0, -1, 0), w, (tp - z0) / 2, 28, k["power"]))
    zs = (-0.045, -0.015, 0.01, 0.035, 0.07, 0.12, 0.17)
    for z in np.linspace(-0.045, k["top"] + 0.05, 14):
        cy, ry, rx, cx = (float(np.interp(z, zs, v)) for v in ((-0.056, -0.055, -0.056, -0.058, -0.060, -0.058, -0.057), (0.060, 0.064, 0.060, 0.053, 0.050, 0.055, 0.062),
                                                               (0.040, 0.043, 0.043, 0.042, 0.043, 0.050, 0.056), (-0.071, -0.072, -0.073, -0.0735, -0.0745, -0.077, -0.079)))
        shaft.append(hoop(Vector((cx, cy, z)), (0, 0, 1), rx + grow, ry + grow, 28, 2.2))
    s = fuse([loft(rings), loft(shaft)], vox, 9)
    low = kind in ("runners", "sneakers", "climbing")
    trim(s, [((-0.073, -0.052, k["top"]), Vector((0, 0.10 if low else 0.0, 1)), 0.12)], vox, fold=0.014, thick=0.0050 if kind == "runners" else 0.0042)
    x = s.x
    if low:                                                                        # cổ giày lượn: thấp ở mắt cá, cao ở gót và lưỡi gà
        x[:, 2] -= 0.013 * np.exp(-((x[:, 1] + 0.048) / 0.026) ** 2) * st((x[:, 2] - lo - 0.03) / 0.05)
        x[:, 2] += (0.012 if kind == "runners" else 0.003) * st((x[:, 1] + 0.012) / 0.014) * st((x[:, 2] + 0.02) / 0.03)          # quai gót nhô lên
    crest = -0.074 + (x[:, 1] + 0.062) * 0.33                                       # sống mu bàn chân
    y, z, off = x[:, 1], x[:, 2], np.abs(x[:, 0] - crest)
    lace = (y < -0.100) & (y > -0.176) & (z > -0.035)
    tongue = st((0.017 - off) / 0.004) * st((-0.095 - y) / 0.01) * st((y + 0.178) / 0.008) * (z > -0.035)
    if kind in ("runners", "sneakers", "boots", "skates"):
        x += s.normals() * (-0.0030 * tongue)[:, None]
    s.at["sa"] = np.where(lace, off - 0.018, 1.0)
    heel_, toe = half(y + 0.026 + 0.5 * (z - lo - 0.05)), half(-0.218 - y - 0.25 * (z - lo))
    eye = np.minimum.reduce([half(0.031 - off), half(-0.098 - y), half(y + 0.184), half(off - 0.014) + half(-0.174 - y)])
    side = np.minimum.reduce([half(0.0070 - np.abs((z - lo - 0.036) - 0.50 * (y + 0.095)) * 0.9), half(y + 0.152), half(-0.048 - y), half(off - 0.026)])
    s.at["mark"] = {"runners": np.maximum.reduce([heel_, toe, eye, side]), "sneakers": np.minimum(toe, half(lo + 0.030 - z)), "boots": np.maximum(half(lo + 0.028 - z), half(z - 0.098))}.get(kind, 0 * y)
    s.at["sb"] = np.where(y > -0.2, y + 0.026 + 0.5 * (z - lo - 0.05), 1.0) if kind != "climbing" else np.where(z < 0, z - lo - 0.020, 1.0)
    s.x = x + s.normals() * (noise(x * 55) * 0.0007)[:, None]
    foot_weights(s)
    hem(s)
    white, dark = (0.80, 0.80, 0.78), (0.030, 0.030, 0.032)
    mats = [fabric(f"shoe_{kind}", (0.12, 0.13, 0.15) if kind != "moon" else (0.50, 0.50, 0.48), k["cloth"], accent=(0.75, 0.75, 0.73) if kind != "boots" else (0.045, 0.028, 0.018)), rubber("foam", white if kind in ("runners", "sneakers") else dark if kind != "moon" else (0.22, 0.22, 0.23)), rubber("outsole", dark if kind != "moon" else (0.22, 0.22, 0.23)), solid(LACE if kind != "boots" else ("lacing", (0.10, 0.06, 0.035), {"rough": 0.8})), solid(METAL)]
    parts = sole(kind)
    if trim_ and kind in ("runners", "sneakers", "boots", "skates"):
        parts += laces(s, kind)
    if trim_ and kind == "runners":                                                # quai kéo gót
        loop = [Vector((-0.0625, 0.010 + a, b)) for a, b in ((0.0, 0.004), (0.004, 0.020), (0.001, 0.031), (-0.006, 0.030), (-0.008, 0.016))]
        parts.append(Sheet(*strap(smooth_path(loop, 16), [(0, 1, 0.3), *[(0, 0.8, 0.8)] * 14, (0, -1, 0)][:len(smooth_path(loop, 16))] + [(0, -1, 0)] * 20, 0.011, 0.0016), 3))
    if kind == "skates":
        parts += blade()
    for o in parts:
        if o.W is None:
            foot_weights(o)
        s.join(o)
    return s, mats


def foot_weights(s):
    """Bàn chân cứng, mũi gập ở khớp ngón, ống cao đi theo cẳng chân."""
    x, z = s.x, s.x[:, 2]
    toe = st((-(x[:, 1] + 0.176) - 0.30 * (x[:, 0] + 0.112) + 0.016) / 0.036) * (z < 0.0)
    shin = st((z - 0.012) / 0.060)
    s.W = np.zeros((len(x), len(BONE)))
    s.W[:, IX["shinR"]], s.W[:, IX["t20R"]] = shin, (1 - shin) * toe
    s.W[:, IX["footR"]] = (1 - shin) * (1 - toe)
    return s


def sole(kind):
    """Đế: lớp bọt dày phía trên (giày chạy phình ở gót), lớp cao su có gai phía dưới; mũi vểnh, gót vát."""
    lo = F.LO
    thick, out = {"climbing": 0.006, "skates": 0.014}.get(kind, SOLE_THICK), []
    for a, b, slot, flare in ((0.20, 1.0, 1, 0.0045), (0.0, 0.26, 2, 0.0025)):
        rings = []
        for y in np.linspace(0.0165, -0.2660, 46):
            cx, w, _t = foot(y)
            e = max(0.0, (abs(y + 0.125) - 0.095) / 0.0465)
            end = math.sqrt(max(0.02, 1 - e ** 2.6))
            w = max(0.005, max(w + flare, 0.030 * end)) * (1 if e < 0.75 else end / math.sqrt(1 - 0.75 ** 2.6)) + {"boots": 0.002, "moon": 0.010, "climbing": -0.003}.get(kind, 0)
            spring = 0.010 * float(st((-y - 0.200) / 0.065)) + 0.006 * float(st((y + 0.008) / 0.024))
            rise = {"runners": 0.012 + 0.016 * float(st((y + 0.12) / 0.10)), "sneakers": 0.013, "boots": 0.009, "climbing": 0.016 * float(st((-y - 0.17) / 0.05)) + 0.004, "moon": 0.012}.get(kind, 0.004) + 0.005 * float(st((-y - 0.22) / 0.03))
            bot, tp = lo - thick + spring, lo + rise
            if kind == "boots" and slot == 2:                                      # gót khối
                bot += 0.007 * float(st((-y - 0.072) / 0.006) * st((y + 0.115) / 0.006))
            z0, z1 = bot + (tp - bot) * a, bot + (tp - bot) * b
            bulge = 0.0045 * float(st((y + 0.12) / 0.09)) + 0.0005 * math.sin(y * 260) if kind == "runners" and slot == 1 else 0.0
            rings.append(hoop(Vector((cx, y, (z0 + z1) / 2)), (0, -1, 0), w + bulge, max(0.001, (z1 - z0) / 2), 24, 5.0 if slot == 2 else 4.2))
        o = Sheet(*loft(rings), slot)
        o.at = {"edge": np.ones(len(o.x))}
        out.append(o)
    return out


def laces(s, kind):
    """Dây giày đan chéo và một chiếc nơ."""
    tree, out = s.tree(), []
    crest = lambda y: -0.074 + (y + 0.062) * 0.33  # noqa: E731
    rows = [(-0.166 + 0.0125 * i, None) for i in range(6)]
    if kind in ("boots", "skates"):
        rows += [(None, 0.036 + 0.020 * i) for i in range(4 if kind == "boots" else 3)]

    def on(row, side, off=0.0030):
        y, z = row
        p, d = (Vector((crest(y) + side * 0.0195, y, 0.05)), Vector((0, 0, -1))) if z is None else (Vector((-0.074 + side * 0.0165, -0.30, z)), Vector((0, 1, 0)))
        hit = tree.ray_cast(p, d)
        if hit[0] is None:
            hit = tree.find_nearest(p)
        return hit[0] + hit[1] * off

    def cross(p, q, off):
        h = tree.find_nearest((p + q) / 2)
        out.append(Sheet(*strap(smooth_path([p, h[0] + h[1] * off, q], 10), [h[1]] * 40, 0.0052, 0.0018), 3))
    for i, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
        for side in (-1, 1):
            cross(on(a, side), on(b, -side), 0.0042 if (i + side) % 2 else 0.0026)
    cross(on(rows[0], -1), on(rows[0], 1), 0.0026)
    k = on(rows[-1], 0, 0.0055)                                                    # nơ
    fw, up = Vector((0, -1, -0.45)).normalized(), Vector((0, -0.45, 1)).normalized()
    if kind in ("boots", "skates"):
        fw, up = Vector((0, -0.2, -1)).normalized(), Vector((0, -1, 0.1)).normalized()
    out.append(Sheet(*cord([k + Vector((x, 0, 0)) for x in (-0.005, 0, 0.005)], [0.003, 0.0042, 0.003], 8), 3))
    for sd in (-1, 1):
        x = Vector((sd, 0, 0))
        lp = [k, k + x * 0.014 + up * 0.005 + fw * 0.002, k + x * 0.029 + fw * 0.010 - up * 0.003, k + x * 0.027 + fw * 0.017 - up * 0.006, k + x * 0.013 + fw * 0.009 + up * 0.001, k]
        out.append(Sheet(*cord(smooth_path(lp, 26), 0.0017, 6), 3))
        out.append(Sheet(*cord(smooth_path([k, k + x * 0.010 + fw * 0.012 + up * 0.002, k + x * 0.018 + fw * 0.030 - up * 0.008], 12), 0.0017, 6), 3))
    return [foot_weights(o) if kind in ("runners", "sneakers") else ride(o, s) for o in out]


def blade():
    """Lưỡi trượt: thép mỏng hai đầu cong, hai trụ đỡ."""
    lo, lift, out, rings = F.LO, LIFT["skates"], [], []
    mid = lambda y: -0.075 - (0.02 - y) * 0.185  # noqa: E731
    for y in np.linspace(0.012, -0.252, 40):
        up = 0.016 * float(st((-y - 0.215) / 0.040)) + 0.004 * float(st((y + 0.005) / 0.017))
        rings.append(hoop(Vector((mid(y), y, lo - lift + (up + 0.026) / 2)), (0, -1, 0), 0.0021, max(0.002, (0.026 - up) / 2), 8, 6))
    out.append(Sheet(*loft(rings), 4))
    for y, long in ((-0.030, 0.030), (-0.180, 0.038)):
        cx = mid(y)
        out.append(Sheet(*loft([hoop(Vector((cx + (foot(y)[0] - cx) * t, y, lo - lift + 0.022 + t * (lift - 0.034))), (0, 0, 1), 0.003 + 0.022 * t ** 3, long * (0.62 + 0.38 * t ** 2), 16, 3) for t in np.linspace(0, 1, 9)]), 4))
    out.append(Sheet(*loft([hoop(Vector((foot(-0.03)[0], -0.030, lo - 0.036 + h)), (0, 0, 1), 0.030 + w, 0.036 + w, 20, 2.6) for h, w in ((0, 0), (0.012, 0.001), (0.024, 0.004))]), 2))
    return out


def rubber(name, color):
    m = R.solid(name, color, rough=0.62 if name == "foam" else 0.75)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    if name == "foam":
        R._bump(nt, p, R._noise(nt, R._coords(nt, (1, 1, 9), "rest"), 45, 3, 0.5), 0.30, 0.0008)
    else:
        w = nt.nodes.new("ShaderNodeTexWave")
        w.inputs["Scale"].default_value, w.bands_direction, w.inputs["Distortion"].default_value, w.inputs["Detail"].default_value = 42, "Y", 1.5, 0
        nt.links.new(R._coords(nt, kind="rest"), w.inputs["Vector"])
        R._bump(nt, p, w.outputs["Fac"], 0.6, 0.0022)
    return m


def mirror(s):
    """Chiếc bên trái."""
    o = Sheet(s.x * (-1, 1, 1), [tuple(reversed(f)) for f in s.faces])
    o.slot, o.at = list(s.slot), dict(s.at)
    o.W = s.W[:, [IX[n[:-1] + "L"] if n.endswith("R") else IX[n[:-1] + "R"] if n.endswith("L") else i for i, n in enumerate(BONE)]]
    return o


# ================================================================ tóc
#        z     nửa ngang  trước   sau (da đầu)
SKULL = [(1.38, 0.075, -0.115, 0.004), (1.40, 0.066, -0.115, -0.007), (1.42, 0.060, -0.115, -0.015), (1.44, 0.060, -0.120, -0.016), (1.46, 0.064, -0.135, -0.013), (1.48, 0.067, -0.170, -0.003), (1.50, 0.071, -0.178, 0.009),
         (1.52, 0.077, -0.180, 0.019), (1.54, 0.079, -0.183, 0.024), (1.56, 0.080, -0.184, 0.024), (1.58, 0.079, -0.179, 0.020), (1.60, 0.074, -0.171, 0.013), (1.62, 0.061, -0.156, -0.002), (1.636, 0.038, -0.130, -0.030), (1.647, 0.008, -0.085, -0.070)]
CROWN = Vector((0, -0.080, 1.545))


def clear_head(p, gap):
    """Đẩy điểm tóc ra khỏi đầu, giữ khoảng `gap`."""
    a, yf, yb = interp(SKULL, p[:, 2]).T
    mid, a, b = (yf + yb) / 2, a + gap, (yb - yf) / 2 + gap
    r = np.sqrt((p[:, 0] / a) ** 2 + ((p[:, 1] - mid) / b) ** 2)
    k = np.where((r < 1) & (p[:, 2] < 1.647), 1 / np.maximum(r, 0.05), 1.0)
    out = p.copy()
    out[:, 0] *= k
    out[:, 1] = mid + (p[:, 1] - mid) * k
    return out


def roots(ob, n, rnd, want=None):
    """n điểm rải đều trên mặt lưới → (điểm, pháp tuyến)."""
    me = ob.data
    me.calc_loop_triangles()
    co, no = inner.co_of(ob), np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get("normal", no)
    no = no.reshape(-1, 3)
    tri = np.array([t.vertices for t in me.loop_triangles])
    if want is not None:
        tri = tri[want(co[tri].mean(1), no[tri].mean(1))]
    area = np.linalg.norm(np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]]), axis=1)
    t = tri[rnd.choice(len(tri), n, p=area / area.sum())]
    u, v = rnd.random((n, 1)), rnd.random((n, 1))
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    p, q = (c[t[:, 0]] * (1 - u - v) + c[t[:, 1]] * u + c[t[:, 2]] * v for c in (co, no))
    return p, q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=1), 1e-9)[:, None]


def strands(P, width, mat, name="hair", taper=0.75):
    """P (sợi, điểm, 3) → tóc thật từng sợi."""
    n, k = P.shape[:2]
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([k] * n)
    cu.points.foreach_set("position", P.astype(np.float32).ravel())
    cu.points.foreach_set("radius", np.tile(width * (1 - taper * (np.arange(k) / (k - 1)) ** 2), n).astype(np.float32))
    cu.materials.append(mat)
    root, rnd = P[:, 0], np.random.RandomState(3)
    tone = cu.attributes.new("tone", "FLOAT", "CURVE")                             # từng lọn đậm nhạt khác nhau
    tone.data.foreach_set("value", (noise(root * 95) * 0.30 + noise(root * 30 + 7) * 0.16 + rnd.normal(0, 0.10, n)).astype(np.float32))
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    return ob


def shades(m, color):
    """Màu tóc thật: chân tóc sẫm, ngọn nhạt, mỗi lọn một sắc (thuộc tính `tone`)."""
    nt = m.node_tree
    h, info, at, k1, k2, hsv = nt.nodes["Principled Hair BSDF"], *(nt.nodes.new(n) for n in ("ShaderNodeHairInfo", "ShaderNodeAttribute", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeHueSaturation"))
    at.attribute_name, k1.operation, k2.operation = "tone", "MULTIPLY_ADD", "ADD"
    k1.inputs[1].default_value, k1.inputs[2].default_value, hsv.inputs["Saturation"].default_value = 0.30, 0.52, 0.90
    hsv.inputs["Color"].default_value = (*color, 1)
    h.inputs["Color"].default_value = (*color, 1)
    h.inputs["Random Roughness"].default_value = 0.25
    for a, b in ((info.outputs["Intercept"], k1.inputs[0]), (k1.outputs[0], k2.inputs[0]), (at.outputs["Fac"], k2.inputs[1]), (k2.outputs[0], hsv.inputs["Value"]), (hsv.outputs[0], h.inputs["Color"])):
        nt.links.new(a, b)


def clump(P, rnd, groups, pull):
    """Gom thành lọn: mỗi sợi bị kéo dần về sợi dẫn gần nhất, càng về ngọn càng chụm."""
    g = rnd.choice(len(P), groups, replace=False)
    t = KDTree(groups)
    for i, j in enumerate(g):
        t.insert(P[j, 0], i)
    t.balance()
    lead = P[g[[t.find(p)[1] for p in P[:, 0]]]]
    k = pull * np.linspace(0, 1, P.shape[1])[None, :, None] ** 1.4
    return P + (lead - P) * k


def flow(p, n, rnd, length, gap=(0.004, 0.017), steps=20):
    """Tóc dài rẽ ngôi: rời chân tóc sang hai bên, đổ xuống theo trọng lực, trượt trên đầu và vai, chừa mặt."""
    m = len(p)
    side = np.where(p[:, 0] > 0.014, 1.0, -1.0)
    d = unit(n * 0.7 + np.c_[side * 0.75, np.full(m, 0.40), np.full(m, 0.05)] + rnd.normal(0, 0.10, (m, 3)))
    ln = length * rnd.uniform(0.86, 1.08, m) * (0.80 + 0.35 * st((p[:, 2] - 1.50) / 0.12))
    g = rnd.uniform(*gap, m)
    front = (p[:, 1] < -0.105) & (rnd.random(m) < 0.55)                            # vài lọn trước buông trước vai, còn lại ra sau lưng
    P, q = [p - n * 0.002], p + n * 0.001
    wave = rnd.uniform(0, math.tau, m)
    for i in range(1, steps):
        d = unit(d * 0.62 + np.array((0, 0.05, -1.0)) * 0.42 + np.c_[np.sin(wave + i * 0.8), np.cos(wave * 1.7 + i * 0.7), np.zeros(m)] * 0.07)
        q = clear_head(q + d * (ln / (steps - 1))[:, None], g)
        a = interp(SKULL, q[:, 2])[:, 0]
        face = st((1.605 - q[:, 2]) / 0.045) * st((q[:, 2] - 1.36) / 0.03)
        limit = np.where(front, -0.128, -0.098)
        q[:, 1] = np.where(q[:, 1] < limit, q[:, 1] + (limit - q[:, 1]) * face, q[:, 1])
        out = side * np.maximum(np.abs(q[:, 0]), a + g * 0.8 + 0.004)
        q[:, 0] += (out - q[:, 0]) * face * st((-0.060 - q[:, 1]) / 0.03) * 0.85
        low = st((1.445 - q[:, 2]) / 0.045)                                        # tới vai: nằm hẳn trước ngực hoặc sau lưng
        _a, yf, yb = interp(TRUNK, q[:, 2]).T
        rest_y = np.where(front, yf - 0.020 - g * 0.6, yb + 0.020 + g * 0.6)
        bad = np.where(front, q[:, 1] > rest_y, q[:, 1] < rest_y)
        q[:, 1] = np.where(bad, q[:, 1] + (rest_y - q[:, 1]) * low * 0.75, q[:, 1])
        P.append(q.copy())
    return np.stack(P, 1)


def gather(p, n, rnd, tie, deep, steps=13):
    """Tóc chải ngược về chỗ buộc: sát da ở chân tóc, phồng dần lên đỉnh, có rãnh lược và lọn chồng nhau. deep = khoảng cách tới đường chân tóc."""
    T, m = np.array(tie), len(p)
    turn = np.arctan2(p[:, 0], p[:, 2] - 1.50) + 0.10 * noise(p * 40)              # hướng chải quanh chỗ buộc
    comb = noise(np.c_[turn * 9.0, 0 * turn + 0.3, 0 * turn]) * 0.65 + noise(np.c_[turn * 24.0, 0 * turn + 5.1, 0 * turn]) * 0.35
    body = 0.0030 + 0.0105 * st(deep / 0.050) + 0.0045 * comb * st(deep / 0.018) + rnd.normal(0, 0.0009, m) + 0.0035 * rnd.random(m) ** 4
    spot = T + unit(rnd.normal(0, 1, (m, 3)) * (1, 0.4, 1)) * (0.010 * np.sqrt(rnd.random(m)))[:, None]
    P = [p - n * 0.0015]
    for t in np.linspace(0, 1, steps)[1:]:
        q = p * (1 - t) + spot * t + np.c_[0 * p[:, 0], 0 * p[:, 0], -0.010 * math.sin(math.pi * t) * np.ones(m)]
        g = 0.0012 + (np.maximum(body, 0.0022) - 0.0012) * min(1.0, t * 3.2) * (1 - 0.45 * t ** 3)
        if t < 0.96:
            r = np.array((0.080, 0.104, 0.102)) + g[:, None]                       # vòng qua đỉnh đầu theo mặt cầu, không trồi ra trước trán
            k = np.linalg.norm((q - np.array(CROWN)) / r, axis=1)
            q = np.array(CROWN) + (q - np.array(CROWN)) * np.where((k < 1) & (q[:, 2] > 1.49), 1 / np.maximum(k, 0.05), 1.0)[:, None]
            q = np.where((q[:, 2] < 1.605)[:, None], clear_head(q, g * 0.8), q)
        P.append(q)
    return np.stack(P, 1), spot


def hairline(skin, cap, n, rnd):
    """Chân tóc trên da đầu, thưa và mảnh dần ở viền trán, thái dương, gáy → (điểm, pháp tuyến, khoảng cách tới viền, cây viền)."""
    under = _scalp(skin, cap)

    def want(c, no):                                                               # khối tóc nền hụt quanh tai: bù phần trên và sau tai
        x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
        return (under(c, no) | (z > 1.590 - 0.10 * np.clip(x - 0.030, 0, 1)) | ((x > 0.045) & (((z > 1.541) & (y > -0.112)) | ((y > -0.048) & (z > 1.462)))) | ((y > -0.040) & (z > 1.445))) & (z > 1.44)
    q, no = roots(skin, 26000, rnd, lambda c, _n: (c[:, 2] > 1.40) & (np.abs(c[:, 0]) < 0.11))
    bare = ~want(q, no)
    t = KDTree(int(bare.sum()))
    for i, c in enumerate(q[bare]):
        t.insert(c, i)
    t.balance()
    p, nn = roots(skin, int(n * 1.15), rnd, want)
    wave = 0.0030 * noise(p * 70) + 0.0022 * noise(p * 190)                        # viền không thẳng tắp
    deep = np.array([t.find(c)[2] for c in p]) + wave
    keep = rnd.random(len(p)) < 0.10 + 0.90 * st((deep - 0.0005) / 0.011)
    return p[keep], nn[keep], np.maximum(deep[keep], 0), t


def prune(ob, gone):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(gone)[0]], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def crop(skin, cap, rnd, steps=9):
    """Tóc nam ngắn: từng sợi mọc từ da đầu, hai bên và gáy cắt sát, đỉnh dài hơn rồi vuốt chéo ra trước → (sợi, cây viền chân tóc)."""
    p, n, deep, edge = hairline(skin, cap, 64000, rnd)
    m, top, front = len(p), st((p[:, 2] - 1.572) / 0.040), st((-0.115 - p[:, 1]) / 0.045)
    ln = (0.0080 + 0.0300 * top) * rnd.uniform(0.72, 1.10, m) * (0.50 + 0.50 * st(deep / 0.014))
    lock = noise(p * 60)[:, None]                                                  # từng mảng tóc ngả một hướng hơi khác nhau
    over_ = np.c_[0.62 + 0.25 * lock[:, 0], -0.62 + 0.30 * lock[:, 0], 0.10 * np.ones(m)]
    down = np.c_[np.zeros(m), 0.30 + 0.20 * lock[:, 0] - 0.45 * st((-0.095 - p[:, 1]) / 0.03), -np.ones(m)]
    way = unit(over_ * top[:, None] + down * (1 - top)[:, None] + rnd.normal(0, 0.16, (m, 3)))
    d, gap = unit(n * (0.35 + 0.55 * (top * front)[:, None]) + way * 0.70), 0.0012 + (0.0012 + 0.0055 * top + 0.0035 * top * front) * rnd.uniform(0.25, 1.0, m) * (0.4 + 0.6 * st(deep / 0.018))
    P, q = [p - n * 0.0012], p.copy()
    for i in range(1, steps):
        t = i / (steps - 1)
        d = unit(d * 0.66 + way * 0.40 - np.array((0, 0, 0.10)) * t)
        q = clear_head(q + d * (ln / (steps - 1))[:, None], 0.0006 + gap * math.sin(math.pi * min(0.62, t * 0.62)))
        P.append(q.copy())
    return clump(np.stack(P, 1), rnd, 1500, 0.34), edge


def wisps(rnd, sides=((-1, 13), (1, 18))):
    """Vài sợi tơ rơi trước tai, ôm theo má."""
    out = []
    for sg, k in sides:
        a = np.array([(0.0640, -0.118, 1.585), (0.0745, -0.122, 1.560), (0.0815, -0.121, 1.515), (0.0800, -0.120, 1.485), (0.0745, -0.124, 1.455), (0.0700, -0.130, 1.432)]) * (sg, 1, 1)
        line = np.array(smooth_path([Vector(v) for v in a], 14))
        line = np.stack([np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, len(line)), line[:, c]) for c in range(3)], 1)
        off, amp = rnd.normal(0, 0.0036, (k, 3)), rnd.uniform(0.0010, 0.0042, (k, 1))
        t = np.linspace(0, 1, 14)
        wave = np.sin(t * rnd.uniform(4, 8, (k, 1)) + rnd.uniform(0, 6, (k, 1))) * amp
        stop = rnd.uniform(0.45, 0.95, (k, 1))
        P = np.stack([np.stack([np.interp(t * stop[i, 0], t, line[:, c]) for c in range(3)], 1) for i in range(k)]) + off[:, None] * (0.35 + 0.9 * t)[None, :, None]
        P[:, :, 1] += wave
        out.append(P)
    return np.concatenate(out)


def make_hair(kind, hat=None):
    """Tóc theo kiểu, đã chừa chỗ cho mũ. Trả về các vật (sợi + nền)."""
    rnd, got = np.random.RandomState(5), F.take(F.body(), lambda n: n in ("skin_w", "hairdo", "hair"))
    cap, skin = got["hairdo"], got["skin_w"]
    line = {None: 9.0, "cap": 1.570, "cap_back": 1.570, "flatcap": 1.575, "tophat": 1.578, "hardhat": 1.575, "beanie": 1.548, "bike": 1.572, "sky": 1.500, "hood": 1.5}[hat]
    over = lambda c: c[:, 2] > line + (-c[:, 1] - 0.08) * 0.20  # noqa: E731 — phần nằm trong mũ
    hm, out = F.hair_mat(), []
    if kind == "bald":
        return []
    if kind in ("short", "buzz"):
        scalp = _scalp(skin, cap)
        if kind == "short":
            P, edge = crop(skin, cap, rnd)
            if hat:
                P = P[~over(P[:, 0])]
            on = BVHTree.FromPolygons([v.co for v in skin.data.vertices], [q.vertices for q in skin.data.polygons])
            c = inner.co_of(cap)                                                   # nền sẫm sát da đầu, chỉ lộ thành khe tối giữa các sợi
            far = np.array([edge.find(v)[2] for v in c])
            hit = [on.find_nearest(Vector(v)) for v in c]
            cap.data.vertices.foreach_set("co", np.array([h[0] + h[1] * 0.0012 for h in hit]).ravel())
            prune(cap, far < 0.013)
            out = [strands(P, 0.00013, hm, taper=0.6), cap]
        else:
            p, n = roots(skin, 30000, rnd, scalp)
            keep = ~over(p) if hat else slice(None)
            p, n = p[keep], n[keep]
            d = unit(n + np.array((0, -0.25, -0.35)) + rnd.normal(0, 0.15, p.shape))
            P = np.stack([p - n * 0.0006 + d * t * 0.0058 * rnd.uniform(0.7, 1.1, (len(p), 1)) for t in (0, 0.5, 1)], 1)
            out = [strands(P, 0.00011, hm, taper=0.4)]
    else:
        p, n = roots(cap, {"long": 22000, "bob": 20000, "ponytail": 12000, "bun": 12000, "curly": 16000}[kind], rnd)
        p = p - n * (0.002 if kind in ("long", "bob") else 0.006)
        root = hairline(skin, cap, 15000, rnd) if kind in ("ponytail", "bun") else None
        c = inner.co_of(cap)                                                       # nền tóc hạ sát da đầu nhưng vẫn ngoài da, sợi phủ kín bên trên
        cap.data.vertices.foreach_set("co", (c + unit(np.array(CROWN) - c) * (0.0018 if kind in ("long", "bob", "curly") else 0.0085)).ravel())
        if kind in ("long", "bob"):
            P = clump(flow(p, n, rnd, 0.285 if kind == "long" else 0.170, gap=(0.0010, 0.0035) if hat else (0.0012, 0.0045)), rnd, 900, 0.45)
        elif kind == "curly":
            turn, d = rnd.uniform(0, math.tau, len(p)), unit(n + np.array((0, 0.05, -0.25)))
            a = unit(np.cross(d, rnd.normal(0, 1, p.shape)))
            b, ln, pts = np.cross(d, a), rnd.uniform(0.030, 0.052, len(p)) * (0.75 + 0.35 * st((p[:, 2] - 1.5) / 0.1)), []
            for t in np.linspace(0, 1, 24):
                r = 0.0046 * min(1, t * 4)
                pts.append(p + d * (ln * t)[:, None] + a * (np.cos(turn + t * 24) * r)[:, None] + b * (np.sin(turn + t * 24) * r)[:, None] - np.array((0, 0, 0.012)) * t * t)
            P = clump(np.stack(pts, 1), rnd, 1100, 0.80)
            if hat:
                P = P[~over(p)]
        else:
            tie = (0, 0.034, 1.572) if kind == "ponytail" else (0, 0.030, 1.590)
            if hat:                                                                # đội mũ: buộc thấp sau gáy
                tie = (0, 0.006, 1.462)
            p, n, deep, edge = root
            P, spot = gather(p, n, rnd, tie, deep)
            c = inner.co_of(cap)                                                   # nền chỉ nằm sâu trong chân tóc, sẫm như khe giữa các sợi
            far = np.array([edge.find(v)[2] for v in c])
            cap.data.vertices.foreach_set("co", (c + unit(np.array(CROWN) - c) * 0.0035).ravel())
            m = len(p)
            th, r = rnd.uniform(0, math.tau, m), np.sqrt(rnd.random(m))
            if kind == "ponytail":
                line_ = smooth_path([tie, (0, 0.066, 1.576), (0, 0.092, 1.535), (0, 0.092, 1.46), (0, 0.082, 1.375), (0, 0.078, 1.315)], 14)
                if hat:
                    line_ = smooth_path([tie, (0, 0.034, 1.452), *[(0, max(0.046, float(interp(TRUNK, z)[2]) + 0.034), z) for z in (1.41, 1.36, 1.30, 1.24)]], 14)
                line_ = line_[np.linspace(1, len(line_) - 1, 12).astype(int)]
                tail = []
                for i, c in enumerate(line_):
                    s_ = i / 11
                    w = (0.009 + 0.024 * math.sin(math.pi * min(1, s_ ** 0.6 * 0.92 + 0.05))) * r * (1 - 0.30 * s_)
                    tail.append(c + np.c_[np.cos(th) * w * 1.15, np.sin(th) * w * 0.8, np.sin(th) * w * 0.5] + np.c_[0 * w, 0 * w, -rnd.uniform(0, 0.03, m) * s_ ** 3])
                P = np.concatenate([P, np.stack(tail, 1)], 1)
            else:
                C, ax = np.array(tie) + (0, 0.020, 0.006), unit(np.c_[rnd.normal(0, 0.35, m), np.ones(m), rnd.normal(0, 0.35, m)])
                u = unit(np.cross(ax, rnd.normal(0, 1, (m, 3))))
                v, rr, high = np.cross(ax, u), 0.024 + 0.008 * r, rnd.uniform(-0.7, 0.9, m)
                wrap = [C + (u * np.cos(a) + v * np.sin(a)) * (rr * np.sqrt(1 - high ** 2 * 0.8))[:, None] + ax * (high * rr * 0.75)[:, None] for a in np.linspace(0.3, 4.6, 12)]
                P = np.concatenate([P, np.stack(wrap, 1)], 1)
            P = clump(P, rnd, 520, 0.42)
            band = Sheet(*cord([Vector(tie) + Vector((math.cos(a) * 0.0105, 0.006, math.sin(a) * 0.0105)) for a in np.linspace(0, math.tau, 20, endpoint=False)], 0.0032, 8, closed=True))
            if not (hat and kind == "bun"):
                out.append(emit("hairtie", firm(band, "head"), [solid(("hairtie", (0.02, 0.02, 0.025), {"rough": 0.7}))], pose=None, sub=0))
        out += [strands(P, 0.00024 if kind in ("long", "bob") else (0.00020 if kind == "curly" else 0.00016), hm, taper=0.60 if kind in ("long", "bob") else (0.2 if kind == "curly" else 0.75)), cap]
        if kind in ("ponytail", "bun"):
            prune(cap, far < 0.011)
            baby = (deep < 0.010) & (rnd.random(len(p)) < 0.30)                    # tóc con ở viền
            b, bn = p[baby], n[baby]
            back = unit(unit(np.array(tie) - b) + bn * 0.45 + rnd.normal(0, 0.30, b.shape))
            ln = rnd.uniform(0.008, 0.020, (len(b), 1))
            B = np.stack([b + back * ln * t - bn * ln * 0.30 * t * t for t in np.linspace(0, 1, 5)], 1)
            out.append(strands(B, 0.00008, hm, name="hair_baby", taper=0.8))
            if not hat:
                out.append(strands(wisps(rnd), 0.00012, hm, name="hair_wisp", taper=0.6))
    if cap in out:
        cap.name = "hairdo"
        if hat:
            A = F.A
            A.keep(cap, lambda c: not c.z > line + (-c.y - 0.08) * 0.20 + 0.004)
    return out


def _scalp(skin, cap):
    """Chọn phần da đầu nằm dưới khối tóc."""
    t = BVHTree.FromPolygons([v.co for v in cap.data.vertices], [p.vertices for p in cap.data.polygons])

    def want(c, n):
        ok = np.zeros(len(c), bool)
        for i in np.nonzero(c[:, 2] > 1.455)[0]:
            hit = t.ray_cast(Vector(c[i]) - Vector(n[i]) * 0.004, Vector(n[i]), 0.028)
            ok[i] = hit[0] is not None
        return ok
    return want


# ================================================================ mũ, kính, khăn, ba lô…
def dome(off, low, n=56, m=18, bump=None):
    """Vỏ ôm đầu: off(az, el) mét ngoài da đầu; low(az) = độ cao mép (rad) theo hướng nhìn. az = 0 phía trước."""
    vs = []
    for i in range(m):
        for j in range(n):
            az = math.tau * j / n
            lo = low(az)
            el = lo + (math.pi / 2 - lo) * i / (m - 1)
            d = np.array((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
            r = np.array((0.080, 0.104, 0.102))
            k = 1 / np.linalg.norm(d / r) + off(az, el)
            vs.append(np.array(CROWN) + (0, 0, 0) + d * k)
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    return np.array(vs), fs


def round_holes(v, f, rim, off, times=40):
    """Vuốt tròn mép các lỗ khoét trên vỏ `dome(off, …)` (trừ vành ngoài: `rim` điểm đầu), dàn đều lưới quanh lỗ rồi đặt lại đúng mặt vỏ."""
    use, near = {}, {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1], strict=True):
            use[(min(a, b), max(a, b))] = use.get((min(a, b), max(a, b)), 0) + 1
    for (a, b), n in use.items():
        if n == 1 and a >= rim and b >= rim:
            near.setdefault(a, []).append(b)
            near.setdefault(b, []).append(a)
    ids = [i for i, q in near.items() if len(q) == 2]
    one, two = (np.array([near[i][k] for i in ids]) for k in (0, 1))
    v = np.array(v, float)
    for _ in range(times):
        v[ids] = (v[one] + 2 * v[ids] + v[two]) / 4
    s = Sheet(v, f)
    x, held = v.copy(), np.r_[np.array(ids), np.arange(rim)]
    for _ in range(40):
        x = s.lap(x, 1, 0.5)
        x[held] = v[held]
    d = unit(x - np.array(CROWN))
    k = 1 / np.linalg.norm(d / (0.080, 0.104, 0.102), axis=1) + np.array([off(math.atan2(a, -b), math.asin(c)) for a, b, c in d])
    return np.where((np.arange(len(x)) < rim)[:, None], v, np.array(CROWN) + d * k[:, None])


def shell(v, f, thick, radial=False):
    """Vỏ hở → vỏ có độ dày (mép tròn sẵn). radial: thành lỗ khoét hướng thẳng về tâm đầu, nhẵn."""
    s = Sheet(v, f)
    no, n = unit(s.x - np.array(CROWN)) if radial else s.normals(), len(v)
    use = {}
    for q in f:
        for a, b in zip(q, q[1:] + q[:1], strict=True):
            k = (min(a, b), max(a, b))
            use[k] = None if k in use else (a, b)
    fs = [tuple(reversed(q)) for q in f]
    fs = [*f, *[tuple(i + n for i in q) for q in fs], *[(b, a, a + n, b + n) for a, b in (e for e in use.values() if e)]]
    return Sheet(np.concatenate([s.x, s.x - no * thick]), fs)


def rim_path(low, off, n=56):
    v, _f = dome(off, low, n, 2)
    return v[:n]


def glassy(name="bubble"):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, mix, tr, gl, lw, k = (nt.nodes.new(n) for n in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeLayerWeight", "ShaderNodeMath"))
    gl.inputs["Roughness"].default_value, lw.inputs[0].default_value, k.operation, k.inputs[1].default_value, k.inputs[2].default_value = 0.02, 0.28, "MULTIPLY_ADD", 0.75, 0.02
    for a, b in ((lw.outputs["Fresnel"], k.inputs[0]), (k.outputs[0], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (gl.outputs[0], mix.inputs[2]), (mix.outputs[0], o.inputs[0])):
        nt.links.new(a, b)
    return m


def make_hat(kind):
    out, tiny = [], lambda n, s, m, sub=1: out.append(emit(n, firm(s, "head"), m, pose=None, sub=sub))  # noqa: E731
    if kind in ("cap", "cap_back"):
        low = lambda a: 0.30 + 0.06 * math.cos(a)  # noqa: E731
        v, f = dome(lambda _a, e: 0.0125 + 0.006 * math.sin(e * 2), low)
        s = shell(v, f, 0.002)
        az = np.arctan2(s.x[:, 0], -(s.x[:, 1] + 0.08))
        s.at["sa"] = (((az / math.tau * 6 + 0.5) % 1) - 0.5) * 0.085 * np.clip((1.66 - s.x[:, 2]) / 0.09, 0, 1) + 0.0
        s.at["edge"] = s.x[:, 2] - (1.545 + 0.03)
        b = []
        for i in range(9):                                                         # lưỡi trai cong
            t = i / 8
            row = []
            for j in range(21):
                a = math.radians(-62 + 124 * j / 20)
                base = np.array(rim_path(low, lambda _a, _e: 0.0125, 360)[int(round(math.degrees(a))) % 360])
                out_ = 0.072 * math.cos(a * 0.92) ** 0.7
                row.append(base * (0.985, 0.985, 1) + np.array((math.sin(a) * 0.012 * t, -out_ * t - 0.001, 0.007 - 0.010 * t - 0.013 * t * math.sin(a) ** 2 - 0.008 * t * t)))
            b += row
        s2 = shell(np.array(b), [(i * 21 + j, (i + 1) * 21 + j, (i + 1) * 21 + j + 1, i * 21 + j + 1) for i in range(8) for j in range(20)], 0.0028)
        s2.at = {"edge": np.ones(len(s2.x))}
        s.W = s2.W = np.zeros((1, 1))
        firm(s, "head")
        s.join(firm(s2, "head"))
        s.join(firm(button(np.array(CROWN) + (0, 0, 0.1185), (0, 0, 1), 0.007, 0), "head"))
        if kind == "cap_back":
            c = np.array(CROWN)
            s.x = np.c_[2 * c[0] - s.x[:, 0], 2 * (c[1] + 0.0) - s.x[:, 1], s.x[:, 2]]
        tiny(kind, s, [fabric(kind, (0.04, 0.05, 0.08), "twill")])
    if kind in ("flatcap", "hardhat"):
        hard = kind == "hardhat"
        low = (lambda a: 0.26) if hard else (lambda a: 0.34 + 0.05 * math.cos(a))
        off = (lambda _a, e: 0.024 + 0.010 * math.sin(max(e, 0))) if hard else (lambda a, e: 0.007 + 0.034 * max(0, math.cos(a)) ** 1.5 * math.cos(e) ** 3 + 0.016 * math.cos(e) ** 2 * math.sin(e) - 0.004 * math.sin(max(0, e)) ** 4)
        v, f = dome(off, low)
        s = shell(v, f, 0.003)
        s.at["edge"] = np.ones(len(s.x))
        firm(s, "head")
        rim, wide = v[:56], (lambda a: 0.018 + 0.030 * max(0, math.cos(a)) ** 2) if hard else (lambda a: 0.020 * max(0, math.cos(a)) ** 2)
        rows = [[p + np.array((math.sin(a), -math.cos(a), -0.22 if hard else -0.40)) * wide(a) * t for p, a in zip(rim, np.arange(56) / 56 * math.tau, strict=True)] for t in (0, 0.35, 0.7, 1.0)]
        b = shell(np.concatenate(rows), [((i + 1) * 56 + j, (i + 1) * 56 + (j + 1) % 56, i * 56 + (j + 1) % 56, i * 56 + j) for i in range(3) for j in range(56) if hard or wide((j + 0.5) / 56 * math.tau) > 0.002], 0.003)
        b.at = {"edge": np.ones(len(b.x))}
        s.join(firm(b, "head"))
        if hard:
            s.join(firm(Sheet(*cord([np.array(CROWN) + np.array((0, math.sin(t) * 0.136, 0.004 + math.cos(t) * 0.136 * 1.0)) for t in np.linspace(-1.0, 1.0, 16)], 0.006, 8)), "head"))
        tiny(kind, s, [fabric(kind, (0.13, 0.12, 0.10), "twill") if not hard else R.solid(kind, (0.80, 0.55, 0.05), rough=0.32, coat=0.4)])
    if kind == "beanie":
        low = lambda a: 0.20 + 0.14 * math.cos(a)  # noqa: E731
        v, f = dome(lambda _a, e: 0.0135 + 0.010 * math.sin(max(0, e)) ** 3, low, 64, 24)
        s = Sheet(v, f)
        s.x += s.normals() * (noise(s.x * 26) * 0.003)[:, None]
        cuff = np.array([[p + np.array((0, 0, z)) + unit((p - np.array(CROWN))[None] * (1, 1, 0))[0] * o for o, z in ((0.000, -0.004), (0.005, -0.003), (0.0065, 0.010), (0.006, 0.040), (0.003, 0.045), (0.0, 0.040))] for p in s.x[:64]])
        c = Sheet(cuff.reshape(-1, 3), [(i * 6 + j, i * 6 + j + 1, (i + 1) % 64 * 6 + j + 1, (i + 1) % 64 * 6 + j) for i in range(64) for j in range(5)], 1)
        c.at["turn"] = np.repeat(np.arange(64) * 1.5, 6)
        s.join(firm(c, "head")) if s.W is not None else firm(s, "head").join(firm(c, "head"))
        tiny("beanie", s, [fabric("beanie", (0.30, 0.10, 0.04), "wool"), fabric("beanie_rib", (0.30, 0.10, 0.04), "rib")])
    if kind in ("bike", "sky"):
        sky = kind == "sky"
        low = (lambda a: 0.33 - 1.02 * float(st((abs((a + math.pi) % math.tau - math.pi) - 0.85) / 0.45))) if sky else (lambda a: 0.24 + 0.10 * math.cos(a) - 0.10 * math.sin(a) ** 2)
        off = (lambda _a, e: 0.024 + 0.004 * math.sin(max(e, 0))) if sky else (lambda a, e: 0.0175 + 0.003 * math.sin(max(e, 0)) + 0.015 * max(0, -math.cos(a)) ** 2 * math.cos(e) ** 2 + 0.006 * max(0, math.cos(a)) * math.cos(e))
        v, f = dome(off, low, 72 if sky else 120, 26 if sky else 40)
        if not sky:                                                                # mũ xe đạp: khe gió dọc
            def hole(i):
                k, j = divmod(i, 120)
                a, e = (j / 120 * math.tau + math.pi) % math.tau - math.pi, k / 39 * 1.45 + 0.12
                x, y = math.sin(a) * math.cos(e), math.cos(a) * math.cos(e)        # nhìn từ trên xuống: các khe dài chạy từ trán ra gáy
                lane, part_ = abs((x * 3.6 + 0.5) % 1 - 0.5), (y * 1.75 + 0.35 * abs(x) + 10.3) % 1
                return k > 6 and abs(x) < 0.80 and lane < 0.27 * min(1.0, 5.5 * min(part_, 1 - part_)) and 0.10 < part_ < 0.90
            cut = {(q[0] // 120, q[0] % 120) for q in f if all(hole(i) for i in q)}
            left, gone = set(cut), set()
            while left:                                                            # bỏ lỗ vụn: chỉ giữ khe đủ lớn
                grow, one = [left.pop()], []
                while grow:
                    one.append(c := grow.pop())
                    for d in ((c[0] + 1, c[1]), (c[0] - 1, c[1]), (c[0], (c[1] + 1) % 120), (c[0], (c[1] - 1) % 120)):
                        if d in left:
                            left.remove(d)
                            grow.append(d)
                gone |= set(one) if len(one) >= 14 else set()
            f = [q for q in f if (q[0] // 120, q[0] % 120) not in gone]
            v = round_holes(v, f, 120, off)
        s = shell(v, f, 0.012, radial=not sky)
        s.at["mark"] = half(s.x[:, 2] - 1.60) if not sky else half(0.012 - np.abs(s.x[:, 0]), 0.010)
        m = [R.solid("helmet", (0.75, 0.76, 0.78) if not sky else (0.05, 0.09, 0.16), rough=0.28, coat=0.6), solid(("webbing", (0.02, 0.02, 0.022), {"rough": 0.8})), R.solid("goggle", (0.02, 0.025, 0.03), rough=0.05, coat=1, alpha=0.62)]
        firm(s, "head")
        if not sky:                                                                # xốp lót sẫm bên trong: nhìn qua khe không thấy da đầu
            s.join(firm(Sheet(*dome(lambda _a, _e: 0.0045, lambda a: 0.34 + 0.08 * math.cos(a), 48, 14), 1), "head"))
        for q in (-1, 1):                                                          # quai cằm
            pts = smooth_path([(q * 0.093, -0.115, 1.560), (q * 0.090, -0.105, 1.500), (q * 0.066, -0.110, 1.440), (0, -0.138, 1.417)], 20)
            s.join(firm(Sheet(*strap(pts, [(q, 0.1, -0.4)] * 21, 0.013, 0.0022), 1), "head"))
        if sky:
            frame = smooth_path([(-0.074, -0.142, 1.520), (-0.060, -0.176, 1.545), (0, -0.196, 1.550), (0.060, -0.176, 1.545), (0.074, -0.142, 1.520), (0.058, -0.176, 1.494), (0.018, -0.204, 1.503), (0, -0.212, 1.512), (-0.018, -0.204, 1.503), (-0.058, -0.176, 1.494)], 60, closed=True)
            s.join(firm(Sheet(*cord(frame, 0.0052, 8, closed=True), 1), "head"))
            mid = np.mean(frame, 0) + (0, -0.014, 0)
            lens = np.concatenate([frame + (0, -0.003, 0), frame * 0.5 + mid * 0.5 + (0, -0.010, 0), mid[None]])
            k = len(frame)
            s.join(firm(Sheet(lens, [(j, (j + 1) % k, k + (j + 1) % k, k + j) for j in range(k)] + [(k + j, k + (j + 1) % k, 2 * k) for j in range(k)], 2), "head"))
            band = [rim_path(lambda _a: -0.22, lambda _a, _e: 0.0400, 72)[i % 72] for i in range(12, 61)]
            s.join(firm(Sheet(*strap(band, [np.array(p) - np.array(CROWN) for p in band], 0.026, 0.003), 1), "head"))
        tiny("helmet", s, m)
    if kind == "tophat":
        rings = [hoop(Vector((0, -0.078, z)), (0, 0, 1), a, b, 48) for z, a, b in ((1.582, 0.126, 0.142), (1.586, 0.129, 0.146), (1.588, 0.120, 0.136), (1.587, 0.092, 0.112), (1.600, 0.0865, 0.1070), (1.660, 0.0835, 0.1035), (1.725, 0.0865, 0.1065), (1.735, 0.0840, 0.1035), (1.7365, 0.040, 0.050), (1.7365, 0.001, 0.001))]
        s = firm(Sheet(*loft([hoop(Vector((0, -0.078, 1.600)), (0, 0, 1), 0.084, 0.104, 48), hoop(Vector((0, -0.078, 1.583)), (0, 0, 1), 0.088, 0.108, 48), *rings])), "head")
        band = [hoop(Vector((0, -0.078, z)), (0, 0, 1), a, b, 48) for z, a, b in ((1.592, 0.0885, 0.1090), (1.594, 0.0895, 0.1100), (1.616, 0.0875, 0.1080), (1.618, 0.0860, 0.1065))]
        s.join(firm(Sheet(*loft(band, cap=False), 1), "head"))
        tiny("tophat", s, [R.solid("tophat", (0.02, 0.02, 0.022), rough=0.45), R.solid("hatband", (0.05, 0.045, 0.04), rough=0.35)])
    if kind == "glasses":                                                          # gọng mảnh, tròng trong có phản chiếu
        s = None
        for q in (-1, 1):
            c = Vector((q * 0.0330, -0.1880, 1.5165))
            rim = [c + Vector((math.cos(a) * 0.0235, abs(math.cos(a)) * 0.002 + q * math.cos(a) * 0.0035, math.sin(a) * 0.0195 - 0.0015 * math.cos(2 * a))) for a in np.linspace(0, math.tau, 40, endpoint=False)]
            a = firm(Sheet(*cord(rim, 0.0012, 8, closed=True)), "head")
            a.join(firm(Sheet(np.array([*rim, c + Vector((0, -0.0015, 0))]), [(i, (i + 1) % 40, 40) for i in range(40)], 1), "head"))
            a.join(firm(Sheet(*cord(smooth_path([(q * 0.0563, -0.1830, 1.522), (q * 0.0700, -0.1540, 1.523), (q * 0.0790, -0.1000, 1.523), (q * 0.0815, -0.0720, 1.520), (q * 0.0800, -0.0580, 1.505)], 24), 0.0013, 8)), "head"))
            s = a if s is None else s.join(a)
        s.join(firm(Sheet(*cord([(-0.0098, -0.1910, 1.519), (-0.0050, -0.1935, 1.5215), (0.0050, -0.1935, 1.5215), (0.0098, -0.1910, 1.519)], 0.0013, 8)), "head"))
        tiny("glasses", s, [R.solid("glasses", (0.03, 0.03, 0.032), rough=0.25, coat=0.5), glassy("glasses_lens")], 0)
    if kind == "headphones":
        v = [np.array((math.sin(a) * 0.098, -0.075, 1.535 + math.cos(a) * 0.128)) for a in np.linspace(-1.62, 1.62, 40)]
        s = firm(Sheet(*strap(v, [p - np.array((0, -0.075, 1.53)) for p in v], [0.018 + 0.012 * math.cos(a) for a in np.linspace(-1.4, 1.4, 40)], 0.009)), "head")
        for q in (-1, 1):
            at = Vector((q * 0.086, -0.074, 1.507))
            s.join(firm(Sheet(*loft([hoop(at + Vector((q * h, 0, 0)), (q, 0, 0), a, a * 1.18, 28, 2.3) for h, a in ((0.0, 0.026), (0.001, 0.033), (0.012, 0.034), (0.016, 0.029))]), 1), "head"))
            s.join(firm(Sheet(*loft([hoop(at + Vector((q * (0.014 + h), 0, 0)), (q, 0, 0), a, a * 1.18, 28, 2.3) for h, a in ((0.0, 0.030), (0.004, 0.032), (0.014, 0.030), (0.018, 0.022), (0.0185, 0.001))]), 0), "head"))
        tiny("headphones", s, [R.solid("headphones", (0.62, 0.61, 0.58), rough=0.35, coat=0.3), solid(("earpad", (0.03, 0.03, 0.032), {"rough": 0.6}))], 0)
    if kind == "earbuds":
        s = None
        for q in (-1, 1):
            at = Vector((q * 0.0815, -0.0905, 1.5015))
            a = firm(Sheet(*loft([hoop(at + Vector((q * h, -0.0005 * i, 0)), (q, -0.35, 0), w, w * 1.1, 14, 2) for i, (h, w) in enumerate(((-0.006, 0.0035), (0.0, 0.0066), (0.004, 0.0072), (0.0075, 0.0058), (0.0088, 0.001)))])), "head")
            a.join(firm(Sheet(*cord([at + Vector((q * 0.0045, -0.003, 0)), at + Vector((q * 0.0040, -0.008, -0.014)), at + Vector((q * 0.0030, -0.012, -0.027))], [0.0036, 0.0031, 0.0027], 10)), "head"))
            s = a if s is None else s.join(a)
        tiny("earbuds", s, [R.solid("earbuds", (0.86, 0.86, 0.85), rough=0.15, coat=0.8)])
    return out
