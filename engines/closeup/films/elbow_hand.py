"""Bàn tay cận cảnh của phim `elbow`: móng tay, nếp gấp ở khớp ngón, đốt ngón ửng hồng. Gắn thêm lên người đã dựng, đi theo xương ngón."""
import math

import bmesh
import bpy
import figure as F
import inner
import numpy as np
import props as Q
import rig as R
from body_kit import attr, math_
from mathutils import Vector
from mathutils.bvhtree import BVHTree

#        rộng, dài (mét), lùi từ đầu ngón
NAILS = {0: (0.0122, 0.0125, 0.0042), 1: (0.0092, 0.0102, 0.0036), 2: (0.0097, 0.0108, 0.0036), 3: (0.0092, 0.0104, 0.0036), 4: (0.0074, 0.0085, 0.0031)}
SCALE = 0.98


def _skin(who):
    return [o for o in bpy.data.objects if o.type == "MESH" and o.name.split("/")[-1] in (f"{who}:skin", f"{who}:skin_w")]


def _dorsal(q, k, d=None):
    """Phía mu của ngón trong dáng đứng gốc (lòng bàn tay quay ra trước); ngón cái ngược chiều gập của chính nó (d = hướng đốt)."""
    x = -1 if q == "R" else 1
    return -Vector((0.25, 0, x * -0.9)).cross(d).normalized() if k == 0 else Vector((x * 0.06, 1.0, 0.0))


def nail_mat(name="nail_plate"):
    def make(n):
        m = R.flesh(n, (0.56, 0.29, 0.215), (0.68, 0.385, 0.295), scale=600, bump=0.03, dist=0.00008, rough=0.24, wet=0.35, sss=0.8, sss_scale=0.0016, radius=(1, 0.4, 0.25), coords="rest")
        nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
        for at, color in (("moon", (0.76, 0.52, 0.43)), ("free", (0.80, 0.66, 0.54))):   # vành trăng trắng ở gốc, mép móng trắng ngà
            x = nt.nodes.new("ShaderNodeMix")
            x.data_type = "RGBA"
            nt.links.new(attr(nt, at), x.inputs[0])
            nt.links.new(p.inputs["Base Color"].links[0].from_socket, x.inputs[6])
            x.inputs[7].default_value = (*color, 1)
            nt.links.new(x.outputs[2], p.inputs["Base Color"])
        return m
    return Q.mat(name, make)


def _nail(bvh, a, b, up, w, ln, back, middle=False):
    """Tấm móng áp lên da đốt cuối: a, b = hai đầu xương đốt; up = phía mu. Trả về (lưới điểm, viền da, moon, free)."""
    d = (b - a).normalized()
    up = (up - d * up.dot(d)).normalized()
    side = d.cross(up)
    end = b
    hit = bvh.ray_cast(b + d * 0.03, -d)                                            # đầu ngón thật nằm quá đầu xương
    if hit[0]:
        end = hit[0]
    if middle:                                                                      # xương ngón cái lệch khỏi giữa đốt: dời móng về đúng tâm mặt cắt da
        o, ring = end - d * (back + ln * 0.5), []
        for i in range(32):
            r = side * math.cos(i * math.tau / 32) + up * math.sin(i * math.tau / 32)
            h = bvh.ray_cast(o, r, 0.02)
            if h[0]:
                ring.append(h[0] - o)
        xs, ys = [q.dot(side) for q in ring], [q.dot(up) for q in ring]
        end = end + side * (max(xs) + min(xs)) / 2 + up * (max(ys) + min(ys)) / 2
    n, m = 17, 21
    rows, moon, free = [], [], []
    for j in range(m):
        t = j / (m - 1)                                                             # 0 = gốc móng, 1 = mép
        row = []
        for i in range(n):
            s = 2 * i / (n - 1) - 1
            e = abs(2 * t - 1) ** 1.5 * (0.30 if t > 0.5 else -0.20)                # hai đầu móng cong hình bầu dục
            at = end - d * (back + ln * (1 - t) + e * ln * s * s)
            o = at + side * (s * w / 2 * (1 - 0.10 * max(0.0, t - 0.55) / 0.45 - 0.08 * max(0.0, 0.25 - t) / 0.25))
            h = bvh.ray_cast(o + up * (0.013 if middle else 0.02), -up)
            p = h[0] if h[0] else o + up * 0.006
            p = p + up * (0.00042 * (1 - 0.75 * abs(s) ** 4) + 0.00025 * max(0.0, t - 0.85) / 0.15)
            row.append(p)
            moon.append(max(0.0, 1 - ((t / 0.24) ** 2 + (s / 0.62) ** 2)) ** 0.6)
            free.append(F._st((t - 0.925) / 0.03))
        rows.append(row)
    mid = lambda r: [sum((r[max(0, min(len(r) - 1, i + e))] for e in (-1, 0, 1)), Vector()) / 3 for i in range(len(r))]  # noqa: E731  bỏ gợn do lưới da thô
    rows = [mid(r) for r in rows]
    rim = [rows[j][0] - side * 0.0002 for j in range(int(m * 0.86), -1, -1)] + [rows[0][i] - d * 0.0001 for i in range(1, n - 1)] + [rows[j][-1] + side * 0.0002 for j in range(0, int(m * 0.86) + 1)]
    return rows, [p + up * 0.00002 for p in rim], moon, free


def creases(who, amount=1.0):
    """Nếp nhăn ngang ở khớp ngón: mu ngón nhiều vòng nhăn, phía lòng vài lằn gập sâu; đốt ngón sậm và hồng hơn."""
    for ob in _skin(who):
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.split("/")[-1].startswith(f"{who}:"))
        co = inner.co_of(ob)
        nrm = np.empty(len(co) * 3)
        ob.data.vertices.foreach_get("normal", nrm)
        nrm = nrm.reshape(-1, 3)
        d1, d2, dor, on, rosy = np.full(len(co), 9.0), np.full(len(co), 9.0), np.zeros(len(co)), np.zeros(len(co)), np.zeros(len(co))
        for q in "RL":
            near = np.abs(co[:, 0]) > 0.19
            near &= (co[:, 0] < 0) if q == "R" else (co[:, 0] > 0)
            near &= co[:, 2] < 0.80
            best = np.full(len(co), 9.0)
            for k in range(5):
                bones = [arm.data.bones[f"f{k}{i}{q}"] for i in range(3) if f"f{k}{i}{q}" in arm.data.bones]
                pts = [np.array(b.head_local) for b in bones] + [np.array(bones[-1].tail_local)]
                dist = np.full(len(co), 9.0)
                for a, b in zip(pts, pts[1:], strict=False):
                    v = b - a
                    u = np.clip((co - a) @ v / (v @ v), 0, 1)
                    dist = np.minimum(dist, np.linalg.norm(co - a - u[:, None] * v, axis=1))
                mine = near & (dist < best) & (dist < 0.016)
                best = np.where(mine, dist, best)
                ax = lambda i, pts=pts: (pts[i + 1] - pts[i - 1]) / np.linalg.norm(pts[i + 1] - pts[i - 1])  # noqa: E731
                j1, j2 = 1, len(pts) - 2
                d1[mine] = (co[mine] - pts[j1]) @ ax(j1) * 1000
                d2[mine] = (co[mine] - pts[j2]) @ ax(j2) * 1000 if j2 != j1 else 9.0
                up = np.array(_dorsal(q, k, Vector(pts[-1] - pts[-2]).normalized()))
                dor[mine] = nrm[mine] @ (up / np.linalg.norm(up))
                far = (co[mine] - pts[0]) @ ((pts[1] - pts[0]) / np.linalg.norm(pts[1] - pts[0])) * 1000
                on[mine] = np.clip((far - 4) / 10, 0, 1)
                tip = np.linalg.norm(co[mine] - pts[-1], axis=1) * 1000
                rosy[mine] = 0.75 * np.exp(-(tip / 9) ** 2) + 0.55 * np.clip(dor[mine], 0, 1) * (np.exp(-(d1[mine] / 6) ** 2) + 0.7 * np.exp(-(d2[mine] / 5) ** 2))
        for n, v in (("fj1", d1), ("fj2", d2), ("fdor", dor), ("fon", on), ("frosy", rosy)):
            inner.write(ob, n, v)
        for sl in ob.material_slots:
            if sl.material and "crease" not in sl.material and "skin" in sl.material.name:
                sl.material["crease"] = 1
                _crease_nodes(sl.material, amount)


def _crease_nodes(m, amount):
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    v = R._coords(nt, kind="rest")
    wob = math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", R._noise(nt, v, 230, 3, 0.55), 0.5), 2.6)
    fine = R._noise(nt, v, 700, 3, 0.6)
    on, dor = attr(nt, "fon"), attr(nt, "fdor")
    back, palm = math_(nt, "SMOOTH_MIN", math_(nt, "MAXIMUM", dor, 0.0), 1.0, 0.1), math_(nt, "MAXIMUM", math_(nt, "MULTIPLY", dor, -1.0), 0.0)
    cuts = []
    for name, wide, pitch, deep in (("fj1", 4.4, 1.55, 1.0), ("fj2", 2.6, 1.25, 0.75)):
        d = math_(nt, "ADD", attr(nt, name), wob)
        env = math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "ABSOLUTE", math_(nt, "DIVIDE", d, wide)), 2.0), -1.0))
        wave = math_(nt, "ABSOLUTE", math_(nt, "SINE", math_(nt, "MULTIPLY", d, math.pi / pitch)))
        line = math_(nt, "POWER", math_(nt, "SUBTRACT", 1.0, wave), 3.0)             # rãnh mảnh giữa các gờ tròn
        cuts.append(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", line, env), back), deep))
        for off, k in ((0.0, 1.0), (1.7, 0.55)):                                    # lằn gập phía lòng ngón
            g = math_(nt, "EXPONENT", math_(nt, "MULTIPLY", math_(nt, "POWER", math_(nt, "ABSOLUTE", math_(nt, "DIVIDE", math_(nt, "SUBTRACT", d, off), 0.42)), 2.0), -1.0))
            cuts.append(math_(nt, "MULTIPLY", math_(nt, "MULTIPLY", g, palm), k * deep))
    tot = cuts[0]
    for c in cuts[1:]:
        tot = math_(nt, "ADD", tot, c)
    tot = math_(nt, "MULTIPLY", tot, on)
    ridge = math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", fine, 0.5), math_(nt, "MULTIPLY", on, 0.18))
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Distance"].default_value, b.inputs["Strength"].default_value, b.invert = 0.00055, 0.85 * amount, True
    nt.links.new(math_(nt, "ADD", tot, ridge), b.inputs["Height"])
    nt.links.new(p.inputs["Normal"].links[0].from_socket, b.inputs["Normal"])
    nt.links.new(b.outputs[0], p.inputs["Normal"])
    base = p.inputs["Base Color"].links[0].from_socket
    for fac, tone in ((math_(nt, "MULTIPLY", attr(nt, "frosy"), 0.55), (0.93, 0.66, 0.60)), (math_(nt, "MULTIPLY", tot, 0.55, clamp=True), (0.58, 0.42, 0.38))):
        x = nt.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type = "RGBA", "MULTIPLY"
        nt.links.new(fac, x.inputs[0])
        nt.links.new(base, x.inputs[6])
        x.inputs[7].default_value = (*tone, 1)
        base = x.outputs[2]
    nt.links.new(base, p.inputs["Base Color"])


def fine_hands(S, who, sides="RL", amount=0.8):
    """Móng và nếp gấp cho hai bàn tay của `who` (gọi ngay sau S.person)."""
    if S.ghost:
        return
    arm = S.people[who].arm
    skin = next(o for o in _skin(who) if o.data.vertices)
    skin_m = skin.material_slots[0].material
    bvh = BVHTree.FromPolygons([v.co.copy() for v in skin.data.vertices], [tuple(p.vertices) for p in skin.data.polygons])
    plate = nail_mat()
    for q in sides:
        for k, (w, ln, back) in NAILS.items():
            last = f"f{k}{1 if k == 0 and f'f{k}2{q}' not in arm.data.bones else 2}{q}"
            b = arm.data.bones[last]
            rows, rim, moon, free = _nail(bvh, b.head_local.copy(), b.tail_local.copy(), _dorsal(q, k, (b.tail_local - b.head_local).normalized()), w * SCALE, ln * SCALE, back, k == 0)
            ob = Q.Kit().grid([[tuple(p) for p in r] for r in rows], plate).ob(Q.tagged(f"nail{k}{q}"))
            if len(ob.data.vertices) == len(moon):
                inner.write(ob, "moon", np.array(moon))
                inner.write(ob, "free", np.array(free))
            up = _dorsal(q, k, (b.tail_local - b.head_local).normalized())
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.normal_update()
            if sum((f.normal for f in bm.faces), Vector()).dot(up) < 0:
                bmesh.ops.reverse_faces(bm, faces=bm.faces)
            bm.to_mesh(ob.data)
            bm.free()
            t = np.linspace(0, 1, len(rim))
            fold = Q.Kit().tube([tuple(p) for p in rim], 0.00058, skin_m, n=8, radii=[0.35 + 0.65 * math.sin(math.pi * min(1, max(0, u))) ** 0.4 for u in t]).ob(Q.tagged(f"fold{k}{q}"))
            for o in (ob, fold):
                F.tag(o)
                F.bind(o, arm, lambda _c, last=last: {last: 1.0})
    creases(who, amount)
