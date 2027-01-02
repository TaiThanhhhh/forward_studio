"""Chim cánh cụt Adélie của phim `penguin`: thân theo mặt cắt thật, lông sát từng sợi, chân hồng có màng, dáng lạch bạch.

Con chim mặt hướng −y, chân ở z = 0, cao 67 cm. Bên phải = −x. Đơn vị mét."""
import math

import bpy
import hair_shoes as H
import mouse_kit as M
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector

TAU = math.tau
SIDES = {"R": -1, "L": 1}
# mặt cắt thân: cao, mép trước, mép sau, nửa bề ngang
CUTS = np.array([
    (0.052, 0.004, 0.050, 0.004), (0.060, -0.034, 0.082, 0.050), (0.080, -0.062, 0.100, 0.076), (0.115, -0.090, 0.108, 0.095), (0.180, -0.114, 0.100, 0.108),
    (0.265, -0.120, 0.090, 0.110), (0.350, -0.106, 0.080, 0.101), (0.425, -0.080, 0.070, 0.086), (0.475, -0.058, 0.061, 0.068), (0.515, -0.045, 0.050, 0.0530),
    (0.550, -0.052, 0.055, 0.0530), (0.588, -0.066, 0.066, 0.0555), (0.620, -0.064, 0.068, 0.0530), (0.644, -0.048, 0.060, 0.0430), (0.659, -0.024, 0.044, 0.0280), (0.667, 0.010, 0.022, 0.0030)])
HIP, NECK, SKULL, RUMP = Vector((0, 0.010, 0.110)), Vector((0, 0.008, 0.470)), Vector((0, 0.008, 0.560)), Vector((0, 0.080, 0.105))
WING = {q: Vector((s * 0.070, 0.004, 0.462)) for q, s in SIDES.items()}
FOOT = {q: Vector((s * 0.050, -0.022, 0.0)) for q, s in SIDES.items()}              # giữa bàn chân lúc đứng
EYE = Vector((0.0470, -0.0350, 0.6130))
DROP = 0.022                                                                       # thân hạ xuống: lông đùi che gần hết ống chân như chim thật
NAMES = ("body", "neck", "head", "wingR", "wingL", "shankR", "shankL", "footR", "footL", "tail")
BLACK, WHITE = np.array((0.014, 0.016, 0.022)), np.array((0.80, 0.79, 0.765))


def _cut(z):
    return [Q.pchip(CUTS[:, 0], CUTS[:, i])(z) for i in (1, 2, 3)]


def _skin(nz=190, na=132):
    """Mặt thân: điểm (nz, na, 3); góc 0 = chính giữa ngực (−y), tăng về bên trái (+x)."""
    u = np.linspace(0, 1, nz)
    z = CUTS[0, 0] + (CUTS[-1, 0] - CUTS[0, 0]) * (0.5 - 0.5 * np.cos(np.pi * (0.03 + 0.94 * u)) - 0.00222) / 0.99556
    z = np.clip(z, CUTS[0, 0], CUTS[-1, 0])
    f, b, rx = (np.asarray(q, float) for q in _cut(z))
    a = np.arange(na) * TAU / na
    c, s = np.cos(a), np.sin(a)
    mid, half = (f + b) / 2, (b - f) / 2
    flat = np.sign(s) * np.abs(s) ** 0.92
    co = np.stack([rx[:, None] * flat[None], mid[:, None] - half[:, None] * c[None], np.repeat(z[:, None], na, 1)], 2)
    return co


def _white(co):
    """Phần trắng của bộ lông: ngực, bụng, đùi; cổ họng và lưng đen, ranh giới sắc như chim thật."""
    x, y, z = co.T
    f, b, rx = (np.asarray(q, float) for q in _cut(np.clip(z, 0.053, 0.666)))
    th = np.degrees(np.arctan2(np.abs(x) / np.maximum(rx, 1e-4), -(y - (f + b) / 2) / np.maximum((b - f) / 2, 1e-4)))
    edge = np.interp(z, (0.05, 0.09, 0.16, 0.30, 0.42, 0.465, 0.495, 0.512), (118, 122, 112, 101, 92, 74, 40, 0))
    edge = edge + 0.9 * np.sin(z * 90) + 0.5 * np.sin(z * 260 + 1)
    return M.s1(edge - th, -1.5, 1.5) * (z < 0.513)


def _weights(co):
    x, _y, z = co.T
    w = {"head": M.s1(z, 0.535, 0.580)}
    w["neck"] = M.s1(z, 0.420, 0.525) * (1 - w["head"])
    for q, s in SIDES.items():
        w[f"shank{q}"] = 0.72 * (1 - M.s1(z, 0.062, 0.150)) * M.s1(x * s, 0.004, 0.045)
    w["body"] = np.clip(1 - sum(w.values()), 0, 1)
    return w


def _plumage(name, co, no, tri, w, n, length, flow, tint, width=(0.00022, 0.00042), lift=0.13, seed=4, bare=None):
    """Lông ngắn cứng xếp lớp như vảy: thật gần thì thấy sợi, xa thì thành nhung."""
    rnd = np.random.RandomState(seed)
    t, b, p, q = M._roots(co, no, tri if bare is None else tri[bare[tri].mean(1) < 0.5], n, rnd)
    fl = H.unit(flow(p) - (q * flow(p)).sum(1)[:, None] * q)
    ln = length(p) * np.clip(rnd.normal(1, 0.16, n), 0.5, 1.5)
    d = H.unit(q * lift + fl * (1 - lift) + rnd.normal(0, 0.055, (n, 3)))
    u = np.linspace(0, 1, 4)[None, :, None]
    pts = p[:, None] - q[:, None] * 0.0004 + d[:, None] * ln[:, None, None] * u + q[:, None] * (ln[:, None, None] * 0.05 * np.sin(np.pi * u))
    co2, f = M._ribbons(pts, q, rnd.uniform(*width, n), rnd)
    me = P.quads(name, co2, f, M._fur_mat(name, 0.50))
    c = tint(p) * np.clip(rnd.normal(1.0, 0.13, n), 0.6, 1.5)[:, None]
    dark = c.mean(1) < 0.15
    c = c[:, None] * np.array([0.72, 0.92, 1.05, 1.15])[None, :, None]
    c[dark, 3] = c[dark, 3] * 1.5 + np.array((0.004, 0.009, 0.020))                 # lông lưng chót ánh xanh
    full = np.ones((len(co2), 4), np.float32)
    full[:, :3] = np.repeat(c.reshape(-1, 3), 2, 0)
    me.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", full.ravel())
    ob = P.put(name, me)
    M._groups(ob, {k: np.einsum("nk,nk->n", b, a[t]) for k, a in w.items()}, np.arange(len(co2)).reshape(n, -1))
    return ob


def _sheet(name, co, close=True):
    """Lưới (hàng, cột, 3) → đối tượng, toạ độ, pháp tuyến, tam giác."""
    nz, na = co.shape[:2]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nz - 1), np.arange(na if close else na - 1), indexing="ij"))
    k = (j + 1) % na
    f = np.stack([i * na + j, i * na + k, (i + 1) * na + k, (i + 1) * na + j], 1)
    flat = co.reshape(-1, 3)
    me = P.quads(name, flat, f, M._fur_mat(f"{name}_skin", 0.62))
    me.update()
    no = np.empty(len(flat) * 3, np.float32)
    me.vertices.foreach_get("normal", no)
    return P.put(name, me), flat, no.reshape(-1, 3).astype(float), np.vstack([f[:, :3], f[:, [0, 2, 3]]])


def _tinted(ob, c):
    full = np.ones((len(c), 4), np.float32)
    full[:, :3] = c
    ob.data.attributes.new("tint", "FLOAT_COLOR", "POINT").data.foreach_set("color", full.ravel())


def _wing(name, q, hairs):
    """Cánh bơi: bản dẹt cứng, mép trước cong, mặt ngoài đen viền trắng mép sau, mặt trong trắng."""
    s = SIDES[q]
    u = np.linspace(0, 1, 44)
    axis = np.array((s * 0.27, 0.08, -0.95))
    axis /= np.linalg.norm(axis)
    root = np.array(WING[q])
    wide = Q.pchip(np.array((0, 0.12, 0.35, 0.65, 0.88, 1.0)), np.array((0.010, 0.022, 0.0290, 0.0250, 0.0160, 0.0015)))(u)
    thick = Q.pchip(np.array((0, 0.15, 0.6, 1.0)), np.array((0.0120, 0.0105, 0.0058, 0.0009)))(u)
    sweep = 0.016 * np.sin(np.pi * u ** 0.9) * -1 + 0.020 * u ** 2
    a = np.arange(40) * TAU / 40
    out = np.cross(axis, (0, 1, 0)) * -s
    out = out / np.linalg.norm(out) * (1 if out[0] * s > 0 else -1)
    fwd = np.cross(axis, out)
    fwd *= np.sign(fwd[1])                                                         # chỉ về sau (+y)
    c = root + axis * (0.235 * u)[:, None] + fwd * sweep[:, None]
    co = c[:, None] + fwd[None, None] * (wide[:, None] * np.cos(a)[None])[:, :, None] + out[None, None] * (thick[:, None] * np.sin(a)[None])[:, :, None]
    if s < 0:
        co = co[:, ::-1]
    ob, flat, no, tri = _sheet(f"{name}_wing{q}", co)
    inward = (flat - np.repeat(c, 40, 0)) @ out < -0.0002
    rear = np.repeat(np.cos(a)[None], 44, 0)
    rear = (rear[:, ::-1] if s < 0 else rear).ravel() > 0.90
    col = np.where((inward | rear)[:, None], WHITE, BLACK)
    _tinted(ob, col * 0.8)
    w = {f"wing{q}": np.ones(len(flat))}
    M._groups(ob, w)
    fe = _plumage(f"{name}_wingcoat{q}", flat, no, tri, w, hairs, lambda p: np.full(len(p), 0.0052), lambda p: np.tile(axis * 0.8 + fwd * 0.45, (len(p), 1)),
                  lambda p: col[np.argmin(((p[:, None, ::1] - flat[None, ::3]) ** 2).sum(2), 1) * 3] if len(p) < 9000 else col[0], lift=0.08, seed=8)
    return [ob, fe]


def _feet(name):
    """Hai bàn chân hồng: ba ngón dày, màng da mỏng, vuốt đen; ống chân ngắn có vảy."""
    out = []
    pink = R._nodes(Q.tagged(f"{name}_foot"))
    m, nt, p = pink
    p.inputs["Base Color"].default_value = (0.60, 0.235, 0.165, 1)
    p.inputs["Roughness"].default_value = 0.48
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value, p.inputs["Subsurface Radius"].default_value = 0.35, 0.004, (1.0, 0.35, 0.22)
    cell, bump = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeBump")
    cell.feature, cell.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 330
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.45, 0.0008
    nt.links.new(cell.outputs["Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    for q, s in SIDES.items():
        k, claw = Q.Kit(), Q.Kit()
        heel = Vector((s * 0.050, 0.010, 0.0115))
        tips = []
        for a, ln in ((-26, 0.074), (0, 0.086), (26, 0.074)):
            a = math.radians(a + s * 6)
            d = Vector((math.sin(a), -math.cos(a), 0))
            pts = [heel, heel + d * ln * 0.30 + Vector((0, 0, 0.001)), heel + d * ln * 0.66 - Vector((0, 0, 0.0025)), heel + d * ln - Vector((0, 0, 0.0055))]
            k.tube(pts, 0.0088, m, n=14, res=6, radii=[1.15, 1.0, 0.92, 0.66])
            for u in (0.42, 0.68, 0.90):                                           # gờ khớp ngón
                k.ball(heel + d * ln * u - Vector((0, 0, 0.0012 + 0.003 * u)), 0.0076 * (1.10 - 0.22 * u), m, 14, (1.05, 1.05, 0.95))
            tip = heel + d * (ln + 0.002) - Vector((0, 0, 0.0055))
            tips.append((heel + d * ln * 0.90, d))
            claw.tube([tip, tip + d * 0.008 - Vector((0, 0, 0.0005)), tip + d * 0.0145 - Vector((0, 0, 0.0045))], 0.0033, Q.col("claw", (0.022, 0.018, 0.016), rough=0.28, coat=0.5), n=10, res=5, radii=[1.0, 0.72, 0.12])
        for (a, _d), (b, _e) in zip(tips, tips[1:], strict=False):                 # màng giữa ngón, lõm ở mép
            rows = []
            for i in range(12):
                t = i / 11
                e = a.lerp(b, t)
                e = heel.lerp(e, 1 - 0.16 * math.sin(math.pi * t))
                rows.append([tuple(heel.lerp(e, 0.15 + 0.85 * j / 9) - Vector((0, 0, 0.0035 + 0.002 * j / 9))) for j in range(10)])
            k.grid(rows, m)
            k.grid([[(x, y, z - 0.0030) for x, y, z in reversed(r)] for r in rows], m)
        ob = k.ob(f"{name}_foot{q}")
        ob.vertex_groups.new(name=f"foot{q}").add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
        co = claw.ob(f"{name}_claw{q}")
        co.vertex_groups.new(name=f"foot{q}").add(list(range(len(co.data.vertices))), 1.0, "REPLACE")
        leg = Q.Kit().tube([heel + Vector((0, 0.002, 0.0)), (s * 0.050, 0.016, 0.040), (s * 0.048, 0.014, 0.085), (s * 0.044, 0.010, 0.125)], 0.0118, m, n=18, res=6, radii=[1.05, 0.95, 1.05, 1.5]).ob(f"{name}_shank{q}")
        z = np.array([v.co.z for v in leg.data.vertices])
        up = M.s1(z, 0.012, 0.075)
        M._groups(leg, {f"foot{q}": 1 - up, f"shank{q}": up})
        out += [ob, co, leg]
    return out


def _face(name):
    """Mỏ ngắn đỏ gạch đầu đen, mắt nâu có vòng trắng đặc trưng của chim Adélie."""
    k = Q.Kit()
    horn, tip = Q.col("bill_base", (0.150, 0.040, 0.026), rough=0.32, coat=0.35), Q.col("bill_tip", (0.022, 0.014, 0.013), rough=0.25, coat=0.5)
    up = [(0, -0.052, 0.5930), (0, -0.073, 0.5920), (0, -0.089, 0.5880), (0, -0.0990, 0.5800)]
    lo = [(0, -0.052, 0.5825), (0, -0.071, 0.5805), (0, -0.085, 0.5795), (0, -0.0930, 0.5792)]
    k.tube(up, 0.0120, horn, n=20, res=8, radii=[1.0, 0.78, 0.52, 0.10]).tube(lo, 0.0092, horn, n=18, res=8, radii=[1.0, 0.72, 0.45, 0.10])
    k.tube([(0, -0.087, 0.5888), (0, -0.0945, 0.5850), (0, -0.1000, 0.5780)], 0.0058, tip, n=16, res=6, radii=[0.86, 0.75, 0.12])
    white = Q.col("eye_ring", (0.82, 0.81, 0.79), rough=0.6)
    for s in (-1, 1):
        e = Vector((s * EYE.x, EYE.y, EYE.z))
        nrm = Vector((s * 0.93, -0.36, 0.06)).normalized()
        a, b = nrm.orthogonal().normalized(), None
        b = nrm.cross(a)
        ring = [e + nrm * 0.0016 + (a * math.cos(t) + b * math.sin(t)) * 0.0074 for t in np.linspace(0, TAU, 25)[:-1]]
        k.tube(ring, 0.0016, white, n=10, close=True)
        k.ball(e - nrm * 0.0008, 0.0070, Q.col("iris_brown", (0.055, 0.022, 0.010), rough=0.06, coat=1.0), 24)
        k.ball(e + nrm * 0.0024, 0.0050, Q.col("pupil_black", (0.002, 0.002, 0.002), rough=0.04, coat=1.0), 20)
    ob = k.ob(f"{name}_face")
    ob.vertex_groups.new(name="head").add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    return ob


def _tail(name):
    """Đuôi dài, cứng: bó lông đen hình bàn chải chống gần chạm đất."""
    k, rnd = Q.Kit(), np.random.RandomState(3)
    m = Q.col("tail_quill", tuple(BLACK * 1.2), rough=0.55)
    for i in range(18):
        t = (i - 8.5) / 8.5
        a, b = Vector((0.030 * t, 0.074, 0.108 - 0.012 * abs(t))), Vector((0.026 * t, 0.172 + 0.016 * (1 - abs(t)) + 0.006 * rnd.rand(), 0.022 + 0.012 * abs(t)))
        d, side = (b - a), Vector((1, 0, 0))
        rows = []
        for j in range(9):
            u = j / 8
            w = 0.0062 * (1 - u) ** 0.35 * (0.6 + 0.4 * math.sin(math.pi * min(1, u * 1.4)))
            p = a + d * u + Vector((0, 0, 0.010 * math.sin(math.pi * u) + 0.0006 * (i % 3)))
            rows.append([tuple(p - side * w), tuple(p + Vector((0, 0, 0.0014))), tuple(p + side * w)])
        k.grid(rows, m)
    ob = k.ob(f"{name}_tail")
    ob.vertex_groups.new(name="tail").add(list(range(len(ob.data.vertices))), 1.0, "REPLACE")
    return ob


# ================================================================ khung xương
def _bones(pose):
    """Tư thế → ma trận từng xương trong hệ con chim. wing = (dang ra, đưa trước); foot = ("W" | "L", giữa bàn chân, xoay)."""
    inv = pose["root"].inverted()
    body = Matrix.Translation(Vector(pose.get("shift", (0, 0, 0))) - Vector((0, 0, DROP))) @ M.about(HIP, *pose.get("body", (0, 0, 0)))
    neck = body @ M.about(NECK, *pose.get("neck", (0, 0, 0)))
    out = {"body": body, "neck": neck, "head": neck @ M.about(SKULL, *pose.get("head", (0, 0, 0))), "tail": body @ M.about(RUMP, *pose.get("tail", (0, 0, 0)))}
    for q, s in SIDES.items():
        ab, fw = pose.get("wing", {}).get(q, (0.0, 0.0))
        out[f"wing{q}"] = body @ M.about(WING[q], fw, 0, -s * ab)
        sp, at, turn = pose.get("foot", {}).get(q) or ("L", FOOT[q], (0, 0, 0))
        spin = Euler(turn, "XYZ").to_matrix().to_4x4()
        f = (inv @ (Matrix.Translation(at) @ spin @ Matrix.Scale(pose["root"].to_scale().x, 4)) if sp == "W" else Matrix.Translation(at) @ spin) @ Matrix.Translation(-FOOT[q])
        out[f"foot{q}"] = f
        hip, ank = Vector((s * 0.044, 0.010, 0.135)), Vector((s * 0.050, 0.014, 0.022))
        h1, a1 = body @ hip, f @ ank
        turn_ = (ank - hip).rotation_difference(a1 - h1).to_matrix().to_4x4()
        out[f"shank{q}"] = Matrix.Translation(h1.lerp(a1, 0.5)) @ turn_ @ Matrix.Translation(-hip.lerp(ank, 0.5))
    return out


def bird(S, name, pose, *, hairs=90000, seed=4):
    """Con chim hoàn chỉnh. pose(khung) → {"root", "shift", "body", "neck", "head", "wing", "foot", "tail"}. hairs = 0: chim nền, không lông sợi."""
    co = _skin() if hairs else _skin(70, 48)
    body, flat, no, tri = _sheet(f"{name}_body", co)
    w = _weights(flat)
    white = _white(flat)
    col = BLACK + (WHITE - BLACK) * white[:, None]
    _tinted(body, col * 0.85)
    M._groups(body, w)
    obs = [body, _face(name), _tail(name), *_feet(name)]
    if hairs:
        ring = np.min([np.linalg.norm(flat - (s * EYE.x, EYE.y, EYE.z), axis=1) for s in (-1, 1)], 0) < 0.0085
        bill = np.linalg.norm(flat - (0, -0.063, 0.5880), axis=1) < 0.0090
        ln = lambda p: np.interp(p[:, 2], (0.05, 0.12, 0.30, 0.47, 0.56, 0.66), (0.017, 0.013, 0.0095, 0.0080, 0.0058, 0.0048))  # noqa: E731
        down = lambda p: np.stack([0 * p[:, 0], np.interp(p[:, 2], (0.50, 0.58, 0.66), (0.0, 0.55, 1.3)), np.full(len(p), -1.0)], 1)  # noqa: E731
        obs.append(_plumage(f"{name}_coat", flat, no, tri, w, hairs, ln, down, lambda p: BLACK + (WHITE - BLACK) * _white(p)[:, None], seed=seed, bare=(ring | bill) * 1.0))
    for q in SIDES:
        obs += _wing(name, q, 7000 if hairs else 300)
    arm = bpy.data.objects.new(f"{name}_rig", bpy.data.armatures.new(Q.tagged(f"{name}_rig")))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for q in NAMES:
        eb = arm.data.edit_bones.new(q)
        eb.head, eb.tail = (0, 0, 0), (0, 0.01, 0)
    bpy.ops.object.mode_set(mode="OBJECT")
    poses = [pose(g) for g in S.film]
    solved = [_bones(q) for q in poses]
    for q in NAMES:
        arm.pose.bones[q].rotation_mode = "QUATERNION"
        R.bake(arm, f'pose.bones["{q}"].', [m[q] for m in solved], S.frames, scale=False)
    arm.rotation_mode = "QUATERNION"
    R.bake(arm, "", [q["root"] for q in poses], S.frames)
    for ob in obs:
        ob.parent = arm
        ob.modifiers.new("rig", "ARMATURE").object = arm
    return arm


def spot(pose, bone, p):
    """Điểm p của dáng gốc đang ở đâu trong thế giới: máy quay, tiêu điểm bám."""
    return lambda g: (lambda q: q["root"] @ (_bones(q)[bone] @ Vector(p)))(pose(g))


# ================================================================ tư thế
def root(at, yaw=0.0, size=1.0):
    return Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(size, 4)


def waddle(line, dist, *, ground=None, size=1.0, step=0.115, duty=0.64, start=0.0, sway=1.0):
    """Lạch bạch: bước ngắn, bàn chân đặt phẳng ngay dưới bụng, cả thân ngả hẳn sang chân trụ, đầu giữ thăng bằng.

    line(s) → (x, y); dist(khung) = quãng đã đi (m). Chân trụ đứng yên trên đất."""
    gz = ground or (lambda _x, _y: 0.0)
    L = 2 * step * size

    def frame(s):
        d = Vector((*line(s + 0.02), 0)) - Vector((*line(s - 0.02), 0))
        return Vector((*line(s), 0)), math.atan2(d.x, -d.y)

    def pad(q, s):
        at, yaw = frame(s)
        p = at + (Matrix.Rotation(yaw, 4, "Z") @ Vector((SIDES[q] * 0.043, -0.012, 0))) * size
        return Vector((p.x, p.y, gz(p.x, p.y))), yaw + SIDES[q] * 0.14

    def pose(g):
        s = dist(g)
        go = min(1.0, max(0.0, dist(g + 1) - dist(g - 1)) / (0.03 * size))           # đứng lại thì hết lắc
        foot = {}
        for q in SIDES:
            u = s / L + (0.0 if q == "R" else 0.5) + start
            i, fr = math.floor(u), u - math.floor(u)
            here = (i - (0.0 if q == "R" else 0.5) - start + duty / 2) * L
            a, ya = pad(q, here)
            turn = (0.0, 0.0, ya)
            if fr >= duty:
                b, yb = pad(q, here + L)
                x = (fr - duty) / (1 - duty)
                e = M.st(x)
                a = a.lerp(b, e) + Vector((0, 0, 0.022 * size * math.sin(math.pi * x) ** 1.2 * max(go, 0.15)))
                turn = (0.30 * math.sin(math.pi * x) * go, 0.0, M.lerp(ya, yb, e))
            foot[q] = ("W", a, turn)
        ph = (s / L + start - duty / 2) * TAU                                       # 0 = giữa lúc chân phải trụ
        lean = math.cos(ph) * go * sway
        at, yaw = frame(s)
        z = gz(at.x, at.y)
        return {"root": root((at.x, at.y, z), yaw, size), "shift": (-0.017 * lean, 0, 0.0035 * math.cos(2 * ph) * go), "body": (0.035 * go, 0.13 * math.sin(ph) * go * sway, -0.155 * lean),
                "neck": (-0.02, -0.07 * math.sin(ph) * go, 0.085 * lean), "head": (0.0, -0.05 * math.sin(ph) * go, 0.065 * lean),
                "wing": {"R": (0.30 * go + 0.10 * lean + 0.05, 0.16 * math.sin(ph) * go - 0.15 * go), "L": (0.30 * go - 0.10 * lean + 0.05, -0.16 * math.sin(ph) * go - 0.15 * go)},
                "foot": foot, "tail": (0.0, 0.22 * math.sin(ph + 0.6) * go, 0.0)}
    return pose


def looking(p, pitch=0.0, yaw=0.0, roll=0.0):
    """Cộng thêm hướng nhìn: cổ nhận bốn phần, đầu nhận sáu phần."""
    n, h = p.get("neck", (0, 0, 0)), p.get("head", (0, 0, 0))
    return {**p, "neck": (n[0] + 0.4 * pitch, n[1] + 0.4 * yaw, n[2] + 0.3 * roll), "head": (h[0] + 0.6 * pitch, h[1] + 0.6 * yaw, h[2] + 0.7 * roll)}


def _join_emit(name, dark, light, *, scale=8, axis=(1, 1, 1), strength=0.92):
    """Vật liệu chuyển cảnh tự phát sáng kèm vân mềm tần số thấp: không lệ thuộc đèn từng cảnh và giữ độ tương phản qua bokeh."""
    m = Q.grain(name, dark, light, scale=scale, axis=axis, bump=0.0, rough=1.0)
    nt = m.node_tree
    base = nt.nodes["Principled BSDF"].inputs["Base Color"]
    src = base.links[0].from_socket if base.links else None
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    if src is not None:
        nt.links.new(src, em.inputs["Color"])
    else:
        em.inputs["Color"].default_value = base.default_value
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


# ================================================================ vật quét qua ống kính ở chỗ nối hai câu (joins.py)
def lens_belly(name):
    """Bụng chim sát ống kính: khối lông trắng kem có sọc lông mềm và lưng đen viền một bên."""
    white = _join_emit("join_plume_w", (0.30, 0.34, 0.40), (0.94, 0.92, 0.88), scale=6, axis=(3.0, 1.0, 0.5), strength=0.92)
    dark = _join_emit("join_plume_b", (0.015, 0.018, 0.025), (0.10, 0.11, 0.14), scale=8, axis=(3.0, 1.0, 0.5), strength=0.80)
    return Q.Kit().ball((0, 0, 0), 0.050, white, 40, (1.0, 0.62, 1.5)).ball((0.020, 0, -0.018), 0.046, dark, 36, (0.9, 0.7, 1.6)).ob(name)


def lens_glove(name, glow=0.42):
    """Bàn tay đeo găng len khép ngón, lướt sát ống kính. Vân len tự sáng để hai bên chỗ nối (phố/phòng đo) cùng độ sáng."""
    wool = _join_emit(f"join_wool{glow}", (0.025, 0.020, 0.018), (0.28, 0.24, 0.20), scale=16, axis=(1.5, 4.0, 1.0), strength=0.95)
    k = Q.Kit().ball((0, 0, 0), 0.046, wool, 32, (1.0, 1.25, 0.42))
    for i in range(4):
        x = -0.030 + 0.020 * i
        k.tube([(x, 0.035, 0), (x * 1.08, 0.075, -0.004), (x * 1.12, 0.104 - 0.006 * abs(i - 1.4), -0.012)], 0.0112, wool, n=14, res=6)
    return k.tube([(-0.040, -0.020, 0), (-0.068, 0.012, -0.006), (-0.076, 0.040, -0.012)], 0.0125, wool, n=14, res=6).ob(name)


def lens_snow():
    return _join_emit("join_snow", (0.09, 0.13, 0.22), (0.90, 0.93, 0.98), scale=32, axis=(1.0, 2.5, 1.0), strength=0.78)
