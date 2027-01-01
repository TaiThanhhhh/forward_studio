"""Chuột (và sóc) của phim `mouse`: bản quét `street_rat` nắn lại thành chuột nhắt, khung xương riêng, lông từng sợi bám theo thân, dáng rơi, đi, rũ lông.

Con vật mặt hướng −y, chân ở z = 0, thân dài 8 cm, đuôi thêm 7 cm: đúng cỡ chuột nhà. Chân phải = −x. Đơn vị mét."""
import math

import bpy
import hair_shoes as H
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector

TAU = math.tau
LEGS = {q: (s, f) for q, s, f in (("FR", -1, True), ("FL", 1, True), ("HR", -1, False), ("HL", 1, False))}
CHAIN = {True: ((0.0090, -0.0010, 0.0120), (0.0085, -0.0060, 0.0065), (0.0068, -0.0100, 0.0032)), False: ((0.0098, 0.0270, 0.0140), (0.0095, 0.0245, 0.0075), (0.0087, 0.0215, 0.0030))}
PAD = {True: Vector((0.0062, -0.0160, 0.0)), False: Vector((0.0088, 0.0150, 0.0))}         # tâm bàn chân lúc đứng
NECK, HINGE = Vector((0, -0.010, 0.0200)), Vector((0, 0.0160, 0.0200))
TAIL = [0.040, 0.049, 0.058, 0.067, 0.076, 0.085, 0.094]                              # mốc y của các đốt đuôi


def st(x, a=0.0, b=1.0):
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def s1(x, a=0.0, b=1.0):
    u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def path(rows):
    """[(khung, số | Vector)] → hàm mượt, đứng yên ngoài hai đầu."""
    def fn(g):
        if g <= rows[0][0]:
            return rows[0][1]
        for (a, p), (b, q) in zip(rows, rows[1:], strict=False):
            if g <= b:
                return p + (q - p) * st(g, a, b)
        return rows[-1][1]
    return fn


def about(pivot, pitch=0.0, yaw=0.0, roll=0.0):
    """Xoay quanh một điểm (radian): pitch quanh x, roll quanh y, yaw quanh z."""
    p = Matrix.Translation(Vector(pivot))
    return p @ Euler((pitch, roll, yaw), "YXZ").to_matrix().to_4x4() @ p.inverted()


# ================================================================ da: nắn chuột cống thành chuột nhắt
KINDS = {
    "mouse": {"snout": 0.78, "ear": 0.95, "eye": 0.00255, "back": (0.215, 0.135, 0.078), "side": (0.265, 0.170, 0.100), "belly": (0.42, 0.33, 0.25), "bare": (0.56, 0.30, 0.235), "fur": 0.0052},
    "squirrel": {"snout": 0.62, "ear": 0.70, "eye": 0.00255, "back": (0.26, 0.105, 0.034), "side": (0.36, 0.150, 0.050), "belly": (0.72, 0.62, 0.50), "bare": (0.20, 0.10, 0.065), "fur": 0.0062},
}


def _shape(co, kind):
    k, c = KINDS[kind], co.copy()
    for s in (-1, 1):                                                              # tai to tròn: phóng từ gốc tai
        base, e = np.array((s * 0.0066, -0.0182, 0.0245)), np.array((s * 0.42, 0.10, 0.90))
        e /= np.linalg.norm(e)
        d = c - base
        h = d @ e
        side = np.linalg.norm(d - h[:, None] * e, axis=1)
        m = s1(h, 0.0004, 0.0030) * (1 - s1(side, 0.0050, 0.0068)) * (c[:, 0] * s > 0.0035)
        c += d * (k["ear"] * m)[:, None]
    f = np.minimum(c[:, 1] + 0.0185, 0.0)
    ear = s1(c[:, 2], 0.0270, 0.0290)
    c[:, 1] += (1 - ear) * (np.where(f < 0, -0.0185 + f * k["snout"], c[:, 1]) - c[:, 1])
    return c


def _weights(co0):
    """Trọng số xương từ hình gốc: {tên: mảng}."""
    n, w = len(co0), {}
    x, y, z = co0.T
    head = 1 - s1(y, -0.0145, -0.0035)
    pel = s1(y, 0.004, 0.026)
    w["head"], w["pel"] = head, pel * (1 - head)
    ear = {}
    for s, q in ((-1, "earR"), (1, "earL")):
        ear[q] = s1(z, 0.0262, 0.0286) * (x * s > 0.0040) * (y < -0.0125) * (y > -0.0225)
        w[q] = ear[q]
        w["head"] = w["head"] * (1 - ear[q])
    tail = np.interp(y, TAIL, np.arange(len(TAIL)))
    on = s1(y, 0.0375, 0.0425)
    for i in range(len(TAIL)):
        w[f"tail{i}"] = np.clip(1 - np.abs(tail - i), 0, 1) * on
    w["pel"] = w["pel"] * (1 - on)
    for q, (s, front) in LEGS.items():
        pts = np.array([(a * s, b, c) for a, b, c in CHAIN[front]])
        toe = np.array((PAD[front].x * s, PAD[front].y - 0.006, 0.0012))
        pts = np.vstack([pts, toe])
        best, t = np.full(n, 1e9), np.zeros(n)
        for i in range(3):
            d = pts[i + 1] - pts[i]
            u = np.clip(((co0 - pts[i]) @ d) / (d @ d), 0, 1)
            far = np.linalg.norm(co0 - pts[i] - u[:, None] * d, axis=1)
            hit = far < best
            best[hit], t[hit] = far[hit], (i + u)[hit]
        gate = (1 - s1(best, 0.0036, 0.0078)) * (1 - s1(z, 0.0085, 0.0150)) * (x * s > 0.0015)
        gate = np.maximum(gate, (z < 0.0030) * (np.abs(y - PAD[front].y) < 0.0135) * (x * s > 0.0025))
        knee, paw = gate * np.clip(np.minimum(t, 2 - t), 0, 1), gate * np.clip(t - 1, 0, 1)
        left = 1 - knee - paw
        for key in w:
            w[key] = w[key] * left
        w[f"knee{q}"], w[f"paw{q}"] = knee, paw
    w["body"] = np.clip(1 - sum(w.values()), 0, 1)
    return w


def _paint(name, me, img, bare_color):
    """Da dưới lông: ảnh quét tối lại, tai chân đuôi mũi hồng."""
    m, nt, p = R._nodes(Q.tagged(name))
    tx, at, a, b, bw, pow_ = (nt.nodes.new(k) for k in ("ShaderNodeTexImage", "ShaderNodeAttribute", "ShaderNodeMix", "ShaderNodeMix", "ShaderNodeRGBToBW", "ShaderNodeMath"))
    tx.image, at.attribute_name = img, "bare"
    a.data_type = b.data_type = "RGBA"
    a.blend_type, a.inputs[0].default_value = "MULTIPLY", 1.0
    pow_.operation, pow_.inputs[1].default_value, pow_.inputs[2].default_value = "MULTIPLY_ADD", 3.2, 0.42
    nt.links.new(tx.outputs[0], bw.inputs[0])
    nt.links.new(bw.outputs[0], pow_.inputs[0])
    nt.links.new(pow_.outputs[0], a.inputs[6])
    a.inputs[7].default_value = (*bare_color, 1)
    nt.links.new(at.outputs["Fac"], b.inputs[0])
    nt.links.new(tx.outputs[0], b.inputs[6])
    nt.links.new(a.outputs[2], b.inputs[7])
    nt.links.new(b.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.52
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.25, 0.0012, (1.0, 0.35, 0.22)
    return m


def _fur_mat(name, rough, coat=0.0):
    m, nt, p = R._nodes(Q.tagged(name))
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "tint"
    nt.links.new(at.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = rough, coat, 0.12
    p.inputs["Sheen Weight"].default_value, p.inputs["Specular IOR Level"].default_value = 0.0 if coat else 0.25, 0.35
    return m


def _ribbons(pts, normal, width, rnd):
    """(sợi, điểm, 3) → toạ độ đỉnh và ô vuông của từng dải lông mảnh, thon ở ngọn."""
    n, k = pts.shape[:2]
    d = H.unit(pts[:, -1] - pts[:, 0])
    a = H.unit(np.cross(d, normal) + 1e-9)
    b = np.cross(a, d)
    th = rnd.uniform(-1.0, 1.0, n)[:, None]
    side = a * np.cos(th) + b * np.sin(th)
    r = (np.asarray(width).reshape(-1, 1) * (1 - 0.86 * np.linspace(0, 1, k) ** 1.7)[None])[:, :, None] * side[:, None]
    co = np.stack([pts - r, pts + r], 2).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n), np.arange(k - 1), indexing="ij"))
    o = (i * k + j) * 2
    return co, np.stack([o, o + 1, o + 3, o + 2], 1)


def _roots(co, no, tri, n, rnd):
    area = np.linalg.norm(np.cross(co[tri[:, 1]] - co[tri[:, 0]], co[tri[:, 2]] - co[tri[:, 0]]), axis=1)
    t = tri[rnd.choice(len(tri), n, p=area / area.sum())]
    u, v = rnd.random((n, 1)), rnd.random((n, 1))
    u, v = np.where(u + v > 1, 1 - u, u), np.where(u + v > 1, 1 - v, v)
    b = np.concatenate([1 - u - v, u, v], 1)
    return t, b, np.einsum("nk,nkc->nc", b, co[t]), H.unit(np.einsum("nk,nkc->nc", b, no[t]))


def _groups(ob, w, idx=None):
    """Ghi trọng số; idx = (n, m) đỉnh cùng một sợi lông dùng chung trọng số."""
    for key, a in w.items():
        g, hit = ob.vertex_groups.new(name=key), np.nonzero(a > 0.004)[0]
        lv = np.round(a[hit] * 50) / 50
        for v in np.unique(lv):
            if v > 0:
                rows = hit[lv == v]
                g.add((rows if idx is None else idx[rows].ravel()).tolist(), float(v), "REPLACE")


def _coat(name, kind, style, co, no, tri, w, bare, hairs, seed=4):
    """Bộ lông: dày, ngả từ mũi ra đuôi; style "calm" | "fall" (gió thổi ngược từ dưới lên) | "wet" (bết từng lọn, sẫm, bóng)."""
    k, rnd = KINDS[kind], np.random.RandomState(seed)
    keep = tri[bare[tri].mean(1) < 0.55]
    t, b, p, q = _roots(co, no, keep, hairs, rnd)
    head = 1 - s1(p[:, 1], -0.026, -0.006)
    leg = sum(np.einsum("nk,nk->n", b, w[f"{a}{c}"][t]) for a in ("knee", "paw") for c in LEGS)
    ln = k["fur"] * lerp(1.0, 0.42, head) * lerp(1.0, 0.42, np.clip(leg, 0, 1)) * (1 - 0.62 * s1(-p[:, 1], 0.026, 0.034)) * np.clip(rnd.normal(1.0, 0.20, hairs), 0.45, 1.5)
    flow = np.stack([0.12 * np.sign(p[:, 0]), np.ones(hairs), np.full(hairs, -0.30)], 1)
    lift = np.full(hairs, 0.24)
    if style == "fall":
        flow = np.stack([0.25 * np.sign(p[:, 0]), np.full(hairs, 0.42), np.ones(hairs)], 1)
        lift = 0.14 + 0.30 * np.clip(q[:, 2], 0, 1)
    if style == "wet":
        lift, ln = np.full(hairs, 0.16), ln * 1.12
        flow[:, 2] = -0.75
    flow = H.unit(flow - (q * flow).sum(1)[:, None] * q)
    d = H.unit(q * lift[:, None] + flow * (1 - lift[:, None]) + rnd.normal(0, 0.10 if style != "fall" else 0.17, (hairs, 3)))
    u = np.linspace(0, 1, 4)[None, :, None]
    curve = q[:, None] * (ln[:, None, None] * 0.10 * np.sin(np.pi * u))
    pts = p[:, None] - q[:, None] * 0.0002 + d[:, None] * ln[:, None, None] * u + curve
    if style == "wet":
        pts = H.clump(pts, rnd, max(200, hairs // 42), 0.86)
    co2, f = _ribbons(pts, q, rnd.uniform(0.000034, 0.000060, hairs), rnd)
    c = lerp(np.array(k["back"])[None], np.array(k["side"])[None], s1(1 - q[:, 2], 0.35, 1.0)[:, None])
    c = lerp(c, np.array(k["belly"])[None], s1(-q[:, 2], 0.25 if kind == "squirrel" else 0.40, 0.80)[:, None])
    c = c * np.clip(rnd.normal(1.0, 0.26, hairs), 0.35, 1.8)[:, None]
    c[rnd.random(hairs) < 0.10] *= 0.30                                            # vài sợi lông dài màu đen
    c = c[:, None] * np.array([0.34, 0.70, 1.05, 1.42])[None, :, None] * (0.40 if style == "wet" else 1.0)
    # ria mép
    wp, wn = [], []
    for s in (-1, 1):
        for _i in range(10):
            a, e = rnd.uniform(0.15, 1.15), rnd.uniform(-0.55, 0.65)
            o = np.array((s * rnd.uniform(0.0022, 0.0032), -0.0330 + rnd.uniform(-0.0012, 0.0014), 0.0118 + 0.0022 * e))
            dr = H.unit(np.array([[s * math.cos(a * 0.6), -math.sin(a) * 0.35 + 0.18, 0.42 * e]]))[0]
            v, lw = np.linspace(0, 1, 7)[:, None], rnd.uniform(0.013, 0.023)
            wind = {"fall": np.array((0, 0.10, 0.75)), "wet": np.array((0, 0.15, -0.55)), "calm": np.array((0, 0.30, -0.10))}[style]
            wp.append(o + dr * lw * v + wind * lw * v ** 2 * 0.8)
            wn.append((0, 0, 1.0))
    wco, wf = _ribbons(np.array(wp), np.array(wn), np.full(len(wp), 0.000030), rnd)
    me = P.quads(name, np.vstack([co2, wco]), np.vstack([f, wf + len(co2)]), _fur_mat(f"{name}_{style}", 0.30 if style == "wet" else 0.62, 0.9 if style == "wet" else 0.0))
    tint = np.ones((len(co2) + len(wco), 4), np.float32)
    tint[:len(co2), :3] = np.repeat(c.reshape(-1, 3), 2, 0)
    tint[len(co2):, :3] = (0.40, 0.36, 0.31)
    me.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", tint.ravel())
    ob = P.put(name, me)
    per = {key: np.einsum("nk,nk->n", b, a[t]) for key, a in w.items()}
    _groups(ob, per, np.arange(len(co2)).reshape(hairs, -1))
    ob.vertex_groups["head"].add(list(range(len(co2), len(co2) + len(wco))), 1.0, "REPLACE")
    tip = np.concatenate([np.tile(np.repeat(np.linspace(0, 1, 4), 2), hairs) * np.repeat(ln, 8) / k["fur"], np.tile(np.repeat(np.linspace(0, 1, 7), 2), len(wp)) * 1.6]) ** 1.3
    return ob, tip


def bushy(name, kind, w_of, hairs=26000, length=0.030, seed=9):
    """Đuôi sóc xù: lông dài toả quanh trục đuôi."""
    k, rnd = KINDS[kind], np.random.RandomState(seed)
    y = rnd.uniform(0.041, 0.098, hairs)
    a = rnd.uniform(0, TAU, hairs)
    zc = np.interp(y, (0.04, 0.056, 0.10), (0.0090, 0.0050, 0.0030))
    q = np.stack([np.cos(a), np.full(hairs, 0.55), np.sin(a)], 1)
    ln = length * np.interp(y, (0.041, 0.052, 0.085, 0.098), (0.25, 0.75, 1.0, 0.8)) * np.clip(rnd.normal(0.55, 0.14, hairs), 0.2, 1.0)
    d = H.unit(q + np.array((0, 0.75, 0)) + rnd.normal(0, 0.12, (hairs, 3)))
    p = np.stack([0 * y, y, zc], 1)
    u = np.linspace(0, 1, 4)[None, :, None]
    pts = p[:, None] + d[:, None] * ln[:, None, None] * u + np.array((0, 1.0, 0))[None, None] * ln[:, None, None] * 0.35 * u ** 2
    co, f = _ribbons(pts, q, rnd.uniform(0.00005, 0.00008, hairs), rnd)
    ob = P.put(name, P.quads(name, co, f, _fur_mat(name, 0.6)))
    c = np.array(k["back"])[None] * np.clip(rnd.normal(1.15, 0.3, hairs), 0.4, 2.0)[:, None]
    c = c[:, None] * np.array([0.5, 0.8, 1.2, 1.9])[None, :, None]
    tint = np.ones((len(co), 4), np.float32)
    tint[:, :3] = np.repeat(c.reshape(-1, 3), 2, 0)
    ob.data.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", tint.ravel())
    _groups(ob, w_of(p), np.arange(len(co)).reshape(hairs, -1))
    return ob


# ================================================================ khung xương
def _bones(pose, front=LEGS):
    """Tư thế → ma trận từng xương trong hệ con vật."""
    root = pose["root"]
    inv = root.inverted()
    chest = pose.get("chest", Matrix())
    pel = chest @ about(HINGE, *pose.get("pel", (0, 0, 0)))
    head = chest @ about(NECK, *pose.get("hd", (0, 0, 0)))
    out = {"body": chest, "pel": pel, "head": head}
    fold = pose.get("ear", 0.0)
    for s, q in ((-1, "earR"), (1, "earL")):
        out[q] = head @ about((s * 0.0066, -0.0175, 0.0250), -fold, 0, 0)
    last = pel
    for i, y in enumerate(TAIL):
        pt, yw = pose["tail"](i) if "tail" in pose else (0.0, 0.0)
        z = float(np.interp(y, (0.04, 0.056, 0.10), (0.0090, 0.0050, 0.0030)))
        last = last @ about((0, y - 0.004, z), pt, yw, 0)
        out[f"tail{i}"] = last
    for q, (s, fr) in front.items():
        base = chest if fr else pel
        hip, knee, ank = (Vector((a * s, b, c)) for a, b, c in CHAIN[fr])
        pad = Vector((PAD[fr].x * s, PAD[fr].y, 0))
        space, at, turn = pose.get("paw", {}).get(q) or ("L", pad, (0, 0, 0))
        spin = Euler(turn, "XYZ").to_matrix().to_4x4()
        paw = (inv @ (Matrix.Translation(at) @ spin @ Matrix.Scale(root.to_scale().x, 4)) if space == "W" else Matrix.Translation(at) @ spin) @ Matrix.Translation(-pad)
        h1, a1 = base @ hip, paw @ ank
        d0, d1 = (ank - hip).normalized(), (a1 - h1)
        long = d1.length / (ank - hip).length
        turn_ = d0.rotation_difference(d1.normalized()).to_matrix().to_4x4() if d1.length > 1e-6 else Matrix()
        mid = h1.lerp(a1, 0.52) + Vector((s * 0.0010, 0.0006 if fr else -0.0010, 0.0008)) * min(1.6, long)
        out[f"knee{q}"] = Matrix.Translation(mid) @ turn_ @ Matrix.Translation(-knee)
        out[f"paw{q}"] = paw
    return out


def beast(S, name, pose, *, kind="mouse", style="calm", hairs=64000, wave=0.0, seed=4):
    """Con vật hoàn chỉnh. pose(khung) → {"root": Matrix (cả cỡ), "chest", "pel", "hd", "ear", "tail": hàm(đốt), "paw": {"FR": ("W" | "L", điểm, xoay)}}.

    wave > 0: lông rung theo gió (mét ở ngọn). Trả về khung xương."""
    src = P.imported("street_rat")
    me = src.data.copy()
    bpy.data.objects.remove(src)
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co0 = co.reshape(-1, 3).astype(float) + (0, 0.0332198, 0)                       # về gốc của bản quét: vai ở y ≈ 0
    w = _weights(co0)
    c1 = _shape(co0, kind)
    me.vertices.foreach_set("co", c1.astype(np.float32).ravel())
    me.update()
    img = next(nd.image for nd in me.materials[0].node_tree.nodes if nd.type == "TEX_IMAGE" and "diff" in nd.image.name)
    ears = np.maximum(s1(co0[:, 2], 0.0268, 0.0282) * (np.abs(co0[:, 0]) > 0.0045) * (co0[:, 1] < -0.0125) * (co0[:, 1] > -0.0225), 0)
    bare = np.clip(ears + s1(co0[:, 1], 0.0400, 0.0450) + (1 - s1(co0[:, 2], 0.0030, 0.0050)) * (np.abs(co0[:, 0]) > 0.0025) * (co0[:, 1] < 0.036) + (1 - s1(co0[:, 1], -0.0402, -0.0388)), 0, 1)
    if kind == "squirrel":
        bare = np.clip(bare - ears, 0, 1)
    me.attributes.new("bare", "FLOAT", "POINT").data.foreach_set("value", bare.astype(np.float32))
    me.materials[0] = _paint(f"{name}_skin", me, img, KINDS[kind]["bare"])
    body = P.put(f"{name}_body", me)
    no = np.empty(n * 3, np.float32)
    me.vertices.foreach_get("normal", no)
    no = no.reshape(-1, 3).astype(float)
    me.calc_loop_triangles()
    tri = np.empty(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    _groups(body, w)
    # mắt đen bóng, mũi ướt
    r, eye, nose = KINDS[kind]["eye"], Q.col("bead_eye", (0.006, 0.005, 0.005), rough=0.05, coat=1.0), Q.col("wet_nose", (0.42, 0.17, 0.145), rough=0.32, coat=0.4)
    ey = -0.0185 + (-0.0300 + 0.0185) * KINDS[kind]["snout"]
    kit = Q.Kit()
    for s in (-1, 1):
        kit.ball((s * 0.0050, ey, 0.0186), r, eye, 28, (0.80, 1.0, 1.0))
    kit.ball((0, -0.0185 + (-0.0400 + 0.0185) * KINDS[kind]["snout"], 0.0122), 0.0011, nose, 18, (1.05, 0.7, 0.8))
    bits = kit.ob(f"{name}_eyes")
    bits.vertex_groups.new(name="head").add(list(range(len(bits.data.vertices))), 1.0, "REPLACE")
    ring = np.min([np.linalg.norm(c1 - (s * 0.0050, ey, 0.0186), axis=1) for s in (-1, 1)], 0)
    fur, tip = _coat(f"{name}_fur", kind, style, c1, no, tri, w, np.maximum(bare, (ring < r * 1.10) * 1.0), hairs, seed)
    obs = [body, bits, fur]
    if kind == "squirrel":
        obs.append(bushy(f"{name}_brush", kind, _weights))
    if wave:                                                                       # sóng gió chạy dọc lông: cos(kx − wt) = hai khoá hình
        fur.shape_key_add(name="base")
        base = np.empty(len(fur.data.vertices) * 3, np.float32)
        fur.data.vertices.foreach_get("co", base)
        base = base.reshape(-1, 3)
        ph = base @ np.array((420.0, 300.0, 520.0))
        amp = (wave * tip)[:, None] * np.array((0.55, 0.35, 0.75))
        for q, fn in (("a", np.cos), ("b", np.sin)):
            key = fur.shape_key_add(name=q, from_mix=False)
            key.slider_min, key.slider_max = -1.0, 1.0
            key.data.foreach_set("co", (base + amp * fn(ph)[:, None]).astype(np.float32).ravel())
            S.value(key, "value", lambda g, f=math.cos if q == "a" else math.sin: f(g * 2.05))
    arm = bpy.data.objects.new(f"{name}_rig", bpy.data.armatures.new(Q.tagged(f"{name}_rig")))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    names = list(_bones({"root": Matrix()}))
    bpy.ops.object.mode_set(mode="EDIT")
    for q in names:
        eb = arm.data.edit_bones.new(q)
        eb.head, eb.tail = (0, 0, 0), (0, 0.01, 0)
    bpy.ops.object.mode_set(mode="OBJECT")
    poses = [pose(g) for g in S.film]
    solved = [_bones(q) for q in poses]
    for q in names:
        arm.pose.bones[q].rotation_mode = "QUATERNION"
        R.bake(arm, f'pose.bones["{q}"].', [m[q] for m in solved], S.frames, scale=False)
    arm.rotation_mode = "QUATERNION"
    R.bake(arm, "", [q["root"] for q in poses], S.frames)
    for ob in obs:
        ob.parent = arm
        ob.modifiers.new("rig", "ARMATURE").object = arm
    return arm


def spot(pose, bone, p):
    """Điểm p của dáng gốc (đã nắn) đang ở đâu trong thế giới: dùng cho máy quay bám."""
    return lambda g: (lambda q: q["root"] @ (_bones(q)[bone] @ Vector(p)))(pose(g))


# ================================================================ tư thế
def sway_tail(g, up=0.02, curl=0.05, amp=0.05, rate=0.12, seed=0.0):
    return lambda i: (up if i else up * 2, curl * math.sin(seed + i * 0.5) + amp * math.sin(g * rate - i * 0.7 + seed))


def standing(at, yaw=0.0, ground=None, size=1.0):
    """Đứng yên bốn chân trên mặt đất: trả về hàm chỗ đặt chân thế giới."""
    gz = ground or (lambda _x, _y: 0.0)
    rot = Matrix.Rotation(yaw, 4, "Z")

    def pads():
        out = {}
        for q, (s, fr) in LEGS.items():
            p = Vector(at) + (rot @ Vector((PAD[fr].x * s, PAD[fr].y, 0))) * size
            out[q] = ("W", Vector((p.x, p.y, gz(p.x, p.y))), (0, 0, yaw))
        return out
    return pads()


def root(at, yaw=0.0, size=1.0, pitch=0.0, roll=0.0, pivot=(0, 0.012, 0.014)):
    return Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(size, 4) @ about(pivot, pitch, 0, roll)


def splayed(g, k=1.0, seed=0.0):
    """Xoè người giữa không khí: bốn chân dang, đuôi bị gió hất lên. k = độ xoè 0..1."""
    paw = {}
    for q, (s, fr) in LEGS.items():
        i = "FR FL HR HL".split().index(q)
        w = 0.0011 * math.sin(g * 0.42 + i * 1.9 + seed)
        rest = Vector((PAD[fr].x * s, PAD[fr].y, 0.0))
        out = Vector((s * (0.0255 if fr else 0.0275), -0.0285 if fr else 0.0400, 0.0125)) + Vector((w * 0.5, w, w * 1.4))
        paw[q] = ("L", rest.lerp(out, k), (0.22 * k + 24 * w, s * -0.30 * k, s * (0.75 if fr else 2.05) * k))
    return {"paw": paw, "tail": lambda i: ((0.24 if i < 3 else 0.10) * k, 0.10 * math.sin(g * 0.30 - i * 0.8 + seed) * k), "pel": (0.10 * k, 0.03 * math.sin(g * 0.17), 0), "hd": (-0.22 * k, 0.05 * math.sin(g * 0.13 + seed), 0.0), "ear": 0.55 * k}


def walker(line, dist, *, ground=None, size=1.0, stride=0.052, duty=0.62, hop=0.0, start=0.0):
    """Đi bốn chân theo đường: line(s) → (x, y) với s = quãng đường (m); dist(khung) = đã đi bao xa. Chân trụ đứng yên trên đất, không trượt.

    Trả về pose(khung) (thiếu gì thì ghép thêm bằng {**…})."""
    gz = ground or (lambda _x, _y: 0.0)
    L = stride * size

    def frame(s):
        p, q = Vector((*line(s - 0.004), 0)), Vector((*line(s + 0.004), 0))
        d = q - p
        return Vector((*line(s), 0)), math.atan2(d.x, -d.y)                        # yaw = 0 khi đi về −y

    def pad(q, s):
        sd, fr = LEGS[q]
        at, yaw = frame(s)
        p = at + (Matrix.Rotation(yaw, 4, "Z") @ Vector((PAD[fr].x * sd, PAD[fr].y, 0))) * size
        return Vector((p.x, p.y, gz(p.x, p.y))), yaw

    def pose(g):
        s = dist(g)
        v = max(0.0, (dist(g + 0.5) - dist(g - 0.5))) / L
        paw = {}
        for q in LEGS:
            ph = (0.0 if q in ("FR", "HL") else 0.5) + (0.06 if q[0] == "H" else 0.0) + start
            u = s / L + ph
            i, fr = math.floor(u), u - math.floor(u)
            here = (i - ph + duty / 2) * L
            a, ya = pad(q, here)
            if fr >= duty:
                b, yb = pad(q, here + L)
                x = (fr - duty) / (1 - duty)
                e = st(x)
                a = a.lerp(b, e) + Vector((0, 0, 0.0055 * size * math.sin(math.pi * x) * min(1.0, v * 14)))
                ya = lerp(ya, yb, e)
                paw[q] = ("W", a, (0.55 * math.sin(math.pi * x) * min(1.0, v * 14), 0, ya))
            else:
                paw[q] = ("W", a, (0, 0, ya))
        at, yaw = frame(s)
        _p, y2 = frame(s + 0.03 * size)
        ph = s / L * TAU
        z = gz(at.x, at.y) + size * (0.0004 * math.sin(2 * ph) + hop * abs(math.sin(ph)))
        slope = math.atan2(gz(*(at + Matrix.Rotation(yaw, 3, "Z") @ Vector((0, -0.02, 0)) * size).xy) - gz(*(at + Matrix.Rotation(yaw, 3, "Z") @ Vector((0, 0.03, 0)) * size).xy), 0.05 * size)
        return {"root": root((at.x, at.y, z), yaw, size, pitch=-slope + 0.03 * math.sin(2 * ph) * min(1, v * 10)), "paw": paw, "hd": (0.10 + 0.05 * math.sin(2 * ph + 1), 0.9 * (y2 - yaw), 0), "pel": (0.05 * math.sin(2 * ph), -0.5 * (y2 - yaw) + 0.05 * math.sin(ph), 0),
                "tail": lambda i: (0.05 if i == 0 else 0.012, 0.05 * math.sin(ph - i * 0.7) - 0.25 * (y2 - yaw)), "ear": 0.12 * min(1, v * 6)}
    return pose


def shaken(p, g, f0, dur=30, k=1.0):
    """Rũ lông: thân lắc qua lại quanh trục dọc, đầu đi trước, đuôi theo sau; bàn chân đứng yên."""
    u = (g - f0) / dur
    if not 0 < u < 1:
        return p
    e, w = math.sin(math.pi * u) ** 0.7 * k, (g - f0) * TAU / 5.2
    out = dict(p)
    out["chest"] = about((0, 0.0, 0.013), 0, 0, 0.42 * e * math.sin(w))
    h, q = p.get("hd", (0, 0, 0)), p.get("pel", (0, 0, 0))
    out["hd"] = (h[0] + 0.12 * e, h[1], h[2] + 0.34 * e * math.sin(w + 1.0))
    out["pel"] = (q[0], q[1], q[2] - 0.55 * e * math.sin(w - 0.4))
    out["ear"] = p.get("ear", 0.0) + 0.5 * e
    t = p.get("tail", lambda _i: (0.0, 0.0))
    out["tail"] = lambda i: (t(i)[0], t(i)[1] + 0.16 * e * math.sin(w - 1.2 - i * 0.8))
    return out


def sniff(p, g, k=1.0, seed=0.0):
    """Hít ngửi: đầu nhấp nhô nhanh và nhẹ."""
    h = p.get("hd", (0, 0, 0))
    return {**p, "hd": (h[0] + k * (0.030 * math.sin(g * 1.35 + seed) + 0.07 * math.sin(g * 0.19 + seed)), h[1] + 0.12 * k * math.sin(g * 0.11 + seed * 2), h[2]), "ear": p.get("ear", 0.0) + 0.08 * math.sin(g * 0.23 + seed)}


def blend(p, q, u):
    """Trộn hai tư thế (cùng kiểu chân "W" hoặc "L")."""
    if u <= 0:
        return p
    if u >= 1:
        return q
    out = {"root": p["root"].lerp(q["root"], u)}
    for key in ("pel", "hd"):
        a, b = p.get(key, (0, 0, 0)), q.get(key, (0, 0, 0))
        out[key] = tuple(lerp(x, y, u) for x, y in zip(a, b, strict=True))
    out["ear"] = lerp(p.get("ear", 0.0), q.get("ear", 0.0), u)
    zero = lambda _i: (0.0, 0.0)  # noqa: E731
    ta, tb = p.get("tail", zero), q.get("tail", zero)
    out["tail"] = lambda i: tuple(lerp(x, y, u) for x, y in zip(ta(i), tb(i), strict=True))
    paw = {}
    for f, (s, fr) in LEGS.items():
        pad = Vector((PAD[fr].x * s, PAD[fr].y, 0))

        def world(d, f=f, pad=pad):
            sp, at, turn = d.get("paw", {}).get(f) or ("L", pad, (0, 0, 0))
            m = Matrix.Translation(at) @ Euler(turn, "XYZ").to_matrix().to_4x4()
            if sp == "L":
                m = d["root"] @ m
            return m.to_translation(), m.to_quaternion()
        (a, qa), (b, qb) = world(p), world(q)
        e = qa.slerp(qb, u).to_euler("XYZ")
        paw[f] = ("W", a.lerp(b, u), tuple(e))
    out["paw"] = paw
    return out
