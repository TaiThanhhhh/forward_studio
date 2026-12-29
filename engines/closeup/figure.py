"""D-052 (mẫu) — một NGƯỜI thật trong Blender: da + xương + dây thần kinh BodyParts3D gắn khung xương, mặc áo thun và quần short.

Toạ độ như anatomy.py (mét, −y = phía trước, bên phải cơ thể x âm). Phần thân dưới lớp vải bị xoá hẳn, không bao giờ có da ở đó.
Mọi lưới giữ ở tư thế đứng và mang thuộc tính `s` (0 = gan bàn chân … 1 = đỉnh đầu) để hiệu ứng nhìn xuyên và xung thần kinh
chạy dọc cơ thể, dù người đang ngồi hay đứng."""
import contextlib
import hashlib
import math
import os
import time

import anatomy as A
import bmesh
import bpy
import inner
import numpy as np
import rig as R
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

FRONT = Vector((0, -1, 0))
J = {"hipR": (-0.085, -0.075, 0.815), "kneeR": (-0.078, -0.075, 0.385), "ankleR": (-0.072, -0.062, 0.000), "ballR": (-0.112, -0.185, -0.055),
     "shR": (-0.158, -0.070, 1.310), "elR": (-0.222, -0.062, 1.045), "wrR": (-0.245, -0.128, 0.800), "haR": (-0.285, -0.165, 0.68),
     "pelvis": (0, -0.045, 0.82), "waist": (0, -0.040, 0.95), "chest": (0, -0.035, 1.10), "neck": (0, -0.045, 1.38), "head": (0, -0.075, 1.47), "top": (0, -0.08, 1.63)}
J = {k: Vector(v) for k, v in J.items()}
J |= {k[:-1] + "L": Vector((-v.x, v.y, v.z)) for k, v in J.items() if k.endswith("R")}
BONES = [("pelvis", "pelvis", "waist", None), ("spine", "waist", "chest", "pelvis"), ("chest", "chest", "neck", "spine"), ("neck", "neck", "head", "chest"), ("head", "head", "top", "neck")]
for q in "RL":
    BONES += [(f"thigh{q}", f"hip{q}", f"knee{q}", "pelvis"), (f"shin{q}", f"knee{q}", f"ankle{q}", f"thigh{q}"), (f"foot{q}", f"ankle{q}", f"ball{q}", f"shin{q}"),
              (f"arm{q}", f"sh{q}", f"el{q}", "chest"), (f"fore{q}", f"el{q}", f"wr{q}", f"arm{q}"), (f"hand{q}", f"wr{q}", f"ha{q}", f"fore{q}")]
LO, HI = -0.078, 1.641
CARPAL = ("scaphoid", "lunate", "triquetral", "pisiform", "trapezium", "trapezoid", "capitate", "hamate")
FINGERS, TOES = ("thumb", "index finger", "middle finger", "ring finger", "little finger"), ("big toe", "second toe", "third toe", "fourth toe", "little toe")
EYE, MOUTH = Vector((0.0305, -0.1535, 1.518)), 1.4583


def tag(ob):
    """Ghi vị trí dọc cơ thể (tư thế đứng) vào thuộc tính `s`."""
    at = ob.data.attributes.get("rest") or ob.data.attributes.new("rest", "FLOAT_VECTOR", "POINT")     # vị trí lúc đứng yên: vân da bám người, không trôi
    at.data.foreach_set("vector", [x for v in ob.data.vertices for x in v.co])
    at = ob.data.attributes.new("s", "FLOAT", "POINT")
    at.data.foreach_set("value", [(v.co.z - LO) / (HI - LO) for v in ob.data.vertices])
    return ob


def digits(q):
    """Khớp từng ngón tay, ngón chân đo từ chính các đốt xương: {tên ngón: [gốc, …, đầu ngón]}."""
    side, out = "right" if q == "R" else "left", {}
    for names, base in ((FINGERS, J[f"wr{q}"]), (TOES, J[f"ankle{q}"])):
        for n in names:
            pts, last = [], base
            for part in ("proximal", "middle", "distal"):
                if f"{part} phalanx of {side} {n}" not in A._table():
                    continue
                ob = A.load(f"{part} phalanx of {side} {n}")
                c = inner.co_of(ob)
                bpy.data.objects.remove(ob)
                mid = c.mean(0)
                along = (c - mid) @ np.linalg.eigh(np.cov((c - mid).T))[1][:, -1]
                ends = [Vector(c[along <= np.percentile(along, 6)].mean(0)), Vector(c[along >= np.percentile(along, 94)].mean(0))]
                ends.sort(key=lambda e, last=last: (e - last).length)
                pts.append(ends[0])
                last = ends[1]
            out[n] = [*pts, last]
    return out


def armature(dig):
    ad = bpy.data.armatures.new("rig")
    ob = bpy.data.objects.new("rig", ad)
    bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    for n, a, b, par in BONES:
        eb = ad.edit_bones.new(n)
        eb.head, eb.tail = J[a], J[b]
        if par:
            eb.parent = ad.edit_bones[par]
    for q, s in (("R", -1), ("L", 1)):                                             # mí mắt xoay quanh tâm nhãn cầu
        eb = ad.edit_bones.new(f"lid{q}")
        eb.head = Vector((s * EYE.x, EYE.y, EYE.z))
        eb.tail, eb.parent = eb.head + Vector((0, 0, 0.012)), ad.edit_bones["head"]
    for q in "RL":
        for k, n in enumerate((*FINGERS, *TOES)):
            pts, par = dig[q][n], f"hand{q}" if k < 5 else f"foot{q}"
            for i, (a, b) in enumerate(zip(pts, pts[1:], strict=False)):
                eb = ad.edit_bones.new(f"{'f' if k < 5 else 't'}{k % 5}{i}{q}")
                eb.head, eb.tail, eb.parent = a, b, ad.edit_bones[par]
                par = eb.name
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


def digit(co, q, dig, hand=True):
    """Điểm của bàn tay / bàn chân thuộc đốt nào: chọn ngón gần nhất rồi chuyển mềm qua từng khớp."""
    root, whole, best = J[f"wr{q}"] if hand else J[f"ankle{q}"], f"hand{q}" if hand else f"foot{q}", None
    for k, n in enumerate(FINGERS if hand else TOES):
        pts = [root, *dig[q][n]]
        d = min((co - (a + (b - a) * min(1, max(0, (co - a).dot(b - a) / (b - a).length_squared)))).length for a, b in zip(pts, pts[1:], strict=False))
        if best is None or d < best[0]:
            best = (d, k, pts[1:])
    _d, k, pts = best
    out, left, soft = {}, 1.0, 0.007 if hand else 0.010
    name = whole
    for i, (a, b) in enumerate(zip(pts, pts[1:], strict=False)):
        on = _st(((co - a).dot((b - a).normalized()) + soft) / (2 * soft))
        out[name] = left * (1 - on)
        left *= on
        name = f"{'f' if hand else 't'}{k}{i}{q}"
    out[name] = left
    return out


def heat(ob, arm):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    m = next(m for m in ob.modifiers if m.type == "ARMATURE")
    m.use_deform_preserve_volume = False
    return ob


def bind(ob, arm, weights):
    """Gắn cứng: weights(co) → {tên xương: độ nặng}."""
    gr = {}
    for v in ob.data.vertices:
        for n, w in weights(v.co).items():
            if w > 0:
                (gr.get(n) or gr.setdefault(n, ob.vertex_groups.new(name=n))).add([v.index], w, "REPLACE")
    m = ob.modifiers.new("arm", "ARMATURE")
    m.object = arm
    ob.parent = arm
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_basis = Matrix.Identity(4)
    return ob


def _st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def trunk(z):
    """Thân uốn mềm: hông → thắt lưng → ngực → cổ → đầu theo độ cao."""
    cuts, names, out, left = ((0.93, 0.05), (1.10, 0.08), (1.375, 0.04), (1.455, 0.03)), ("pelvis", "spine", "chest", "neck", "head"), {}, 1.0
    for n, (at, w) in zip(names, cuts, strict=False):
        on = _st((z - at + w) / (2 * w))
        out[n] = left * (1 - on)
        left *= on
    out["head"] = left
    return out


def limb(co, q):
    """Chuỗi thân–đùi–cẳng–bàn chân theo độ cao, nối mềm ±3 cm ở khớp (dây thần kinh, mạch)."""
    hip, knee, ank = _st((co.z - 0.77) / 0.09), _st((co.z - 0.355) / 0.06), _st((co.z + 0.015) / 0.03)
    return {**{n: hip * w for n, w in trunk(co.z).items()}, f"thigh{q}": (1 - hip) * knee, f"shin{q}": (1 - knee) * ank, f"foot{q}": 1 - ank}


def label_arms(ob):
    """Thuộc tính `arm` = 1 ở hai cánh tay: dưới nách tay là khối rời khỏi thân nên tách theo mảng liền, trên nách theo bề ngang vai."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.verts.layers.float.new("arm")
    left = {v for v in bm.verts if v.co.z < 1.12}
    while left:
        island, stack = set(), [next(iter(left))]
        while stack:
            v = stack.pop()
            if v in island:
                continue
            island.add(v)
            stack += [w for e in v.link_edges if (w := e.other_vert(v)) in left and w not in island]
        left -= island
        if abs(sum(v.co.x for v in island) / len(island)) > 0.17:
            for v in island:
                v[lay] = 1.0
    for v in bm.verts:
        if v.co.z >= 1.12:
            v[lay] = _st((abs(v.co.x) - 0.148) / 0.010) * (1 if v.co.z < 1.36 else 0)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def cut(bm, keep_test, planes):
    """Cắt mép thẳng bằng mặt phẳng (planes = [(điểm, pháp tuyến, chỉ áp cho mặt thoả test)]) rồi bỏ phần ngoài — mép vải không răng cưa."""
    lay = bm.verts.layers.float["arm"]

    def arm_w(v):
        return v[lay]
    for at, no, only in planes:
        fs = [f for f in bm.faces if all(only(v.co, arm_w(v)) for v in f.verts)]
        geom = list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=no, dist=1e-6)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep_test(f.calc_center_median(), sum(arm_w(v) for v in f.verts) / len(f.verts))], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def garment(kind, grow=0.0):
    """Vùng áo / quần: (test giữ mặt, các mặt phẳng cắt). grow > 0 = thu vùng lại (phần da bị xoá nằm lọt trong mép vải)."""
    g = grow
    if kind == "shirt":
        neck_p, neck_n = Vector((0, -0.045, 1.402 - g)), Vector((0, -0.52, 1)).normalized()
        out = []
        for q in "RL":
            d = (J[f"el{q}"] - J[f"sh{q}"]).normalized()
            out.append((J[f"sh{q}"] + d * (0.205 - g), d, lambda c, w, s=-1 if q == "R" else 1: w > 0.5 and c.x * s > 0.1))
        planes = [(neck_p, neck_n, lambda c, w: c.z > 1.25), (Vector((0, 0, 0.85 + g)), Vector((0, 0, 1)), lambda c, w: w < 0.5), *out]

        def keep(c, w):
            if (c - neck_p).dot(neck_n) > 0 and (not g or abs(c.x) < 0.095):
                return False
            if w > 0.5:
                at, d, _o = out[0] if c.x < 0 else out[1]
                return (c - at).dot(d) < 0
            return c.z > 0.85 + g
        return keep, planes
    planes = [(Vector((0, 0, 0.50 + g)), Vector((0, 0, 1)), lambda c, w: w < 0.5), (Vector((0, 0, 0.91 - g)), Vector((0, 0, 1)), lambda c, w: w < 0.5)]
    return (lambda c, w: w < 0.5 and 0.50 + g < c.z < 0.91 - g), planes


def _cloth(skin, name, region, out, mat, *, loose=True):
    """Quần áo = vùng da nới rộng, giảm lưới rồi làm mượt mạnh nên thành dáng vải rộng, không in hình cơ thể; da bên dưới bị xoá."""
    ob = skin.copy()
    ob.data = skin.data.copy()
    ob.name = name
    bpy.context.collection.objects.link(ob)
    for m in [m for m in ob.modifiers if m.type != "ARMATURE"]:
        ob.modifiers.remove(m)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    cut(bm, *region)
    bm.to_mesh(ob.data)
    bm.free()
    if loose:
        d = ob.modifiers.new("dec", "DECIMATE")
        d.ratio = 0.10
        ob.modifiers.move(len(ob.modifiers) - 1, 0)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="dec")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    rim = [v for v in bm.verts if v.is_boundary]
    inner = [v for v in bm.verts if not v.is_boundary]
    if loose:
        for v in inner:                                                            # đũng quần: ép phẳng, vải chùng từ bụng xuống đùi
            if abs(v.co.x) < 0.085 and 0.66 < v.co.z < 0.93 and v.co.y < -0.06:
                v.co.y = max(v.co.y, -0.118)
    for _k in range(34 if name == "shirt" else 26 if loose else 3):
        bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        if loose:                                                        # mép vải: làm mượt dọc theo chính nó, giữ cao độ
            new = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / max(1, sum(e.is_boundary for e in v.link_edges)) for v in rim}
            for v, c in new.items():
                v.co = v.co.lerp(c, 0.5)
    bm.normal_update()
    if loose:                                                                      # vải luôn nằm ngoài da ít nhất `out`, dù làm mượt mạnh tới đâu
        body = BVHTree.FromPolygons([v.co for v in skin.data.vertices], [p.vertices for p in skin.data.polygons])
        for _k in range(5):
            for v in bm.verts:
                at, no, _i, _d = body.find_nearest(v.co)
                short = out(v.co) - (v.co - at).dot(no)
                if short > 0:
                    v.co += no * min(short, 0.03)
            bmesh.ops.smooth_vert(bm, verts=inner, factor=0.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        near = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in rim}
        for k in range(60):                                                        # viền cổ, tay, gấu: đường cong trơn như may, không co lại
            new = {v: v.co.lerp(sum((o.co for o in ns), Vector()) / len(ns), 0.5 if k % 2 == 0 else -0.52) for v, ns in near.items() if ns}
            for v, c in new.items():
                v.co = c
        _hem(name, near)
    else:
        for v in bm.verts:
            v.co += v.normal * out(v.co)
    bm.verts.index_update()
    edge = {v.index for v in bm.verts if v.is_boundary}
    bm.to_mesh(ob.data)
    bm.free()
    if "s" in ob.data.attributes:
        ob.data.attributes.remove(ob.data.attributes["s"])
    tag(ob)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    if loose:
        ease = ob.modifiers.new("ease", "SMOOTH")                                  # sau khi gập người: nếp gãy ở bụng, háng duỗi ra như vải thật
        ease.factor, ease.iterations = 0.5, 12
        soft = ob.vertex_groups.new(name="soft")                                   # mép vải đứng yên cho viền may bám đúng
        soft.add([v.index for v in ob.data.vertices if v.index not in edge], 1.0, "REPLACE")
        ease.vertex_group = "soft"
        R.subdivide(ob, 1)                                                         # mép đã có viền may nên không cần độ dày; mỗi lớp thêm vào đây tính lại ở mọi khung
        sew(ob)
    return ob


HEM = {}


def _hem(name, near):
    """Ghi lại các vòng mép vải để may viền cổ, tay áo, gấu quần sau khi áo đã gắn vào khung xương."""
    left, loops = set(near), []
    while left:
        v = next(iter(left))
        loop = []
        while v in left:
            left.remove(v)
            loop.append(v)
            v = next((o for o in near[v] if o in left), v)
        if len(loop) > 12:
            loops.append([tuple(v.co) for v in loop])
    HEM[name] = loops


def sew(cloth, r=0.0052):
    """Viền tròn quanh cổ áo, cửa tay, gấu quần: mép vải dày dặn như đồ may thật, che đường cắt lưới."""
    names, tree = {g.index: g.name for g in cloth.vertex_groups}, KDTree(len(cloth.data.vertices))
    for v in cloth.data.vertices:
        tree.insert(v.co, v.index)
    tree.balance()
    vs, faces, m = [], [], 10
    for loop in HEM[cloth.name]:
        if cloth.name == "shorts" and sum(q[2] for q in loop) / len(loop) > 0.8:     # cạp quần nằm dưới áo
            continue
        p = np.array(loop)
        gap = np.linalg.norm(np.roll(p, -1, 0) - p, axis=1)
        s, n = np.concatenate([[0], np.cumsum(gap)]), 160
        q = np.stack([np.interp(np.linspace(0, s[-1], n, endpoint=False), s, np.append(p[:, i], p[0, i])) for i in range(3)], 1)
        for _k in range(6):
            q = (np.roll(q, 1, 0) + 2 * q + np.roll(q, -1, 0)) / 4
        t = np.roll(q, -1, 0) - np.roll(q, 1, 0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        out = q - q.mean(0)
        out -= t * (out * t).sum(1)[:, None]
        out /= np.linalg.norm(out, axis=1)[:, None]
        up, base = np.cross(t, out), len(vs)
        for i in range(n):
            vs += [tuple(q[i] + out[i] * (math.cos(a) * r * 0.75 + 0.001) + up[i] * math.sin(a) * r * 1.5) for a in np.linspace(0, math.tau, m, endpoint=False)]
        faces += [(base + i * m + j, base + i * m + (j + 1) % m, base + (i + 1) % n * m + (j + 1) % m, base + (i + 1) % n * m + j) for i in range(n) for j in range(m)]
    ob = R.mesh_from(f"hem_{cloth.name}", vs, faces, cloth.data.materials[0])

    def like(co):
        w = {names[g.group]: g.weight for g in cloth.data.vertices[tree.find(co)[1]].groups if g.weight > 0.01 and names[g.group] != "soft"}
        total = sum(w.values()) or 1.0
        return {k: x / total for k, x in w.items()}
    bind(tag(ob), next(q.object for q in cloth.modifiers if q.type == "ARMATURE"), like)
    ob.modifiers.new("ease", "SMOOTH").iterations = 1


def leg_split(co, q, dig):
    """Trọng số chân của da và của cơ dưới da (cùng một công thức nên không lớp nào thò qua lớp nào)."""
    z, back = co.z, _st((co.y + 0.085) / 0.05)                                     # phía sau gối gập sâu hơn phía trước
    hip, knee, ank = _st((z - 0.73) / 0.15), _st((z - 0.325 - 0.012 * back) / 0.12), _st((z + 0.025) / 0.055)
    toe = digit(co, q, dig, hand=False) if ank < 1 and co.y < -0.13 else {f"foot{q}": 1.0}
    return {"pelvis": hip, f"thigh{q}": (1 - hip) * knee, f"shin{q}": (1 - knee) * ank, **{n: (1 - ank) * w for n, w in toe.items()}}


def put_weights(ob, table):
    """Ghi đè trọng số: table = {đỉnh: {xương: độ nặng}}; gom theo mức nên nhanh."""
    level = {}
    for i, w in table.items():
        for n, x in w.items():
            if x > 0.002:
                level.setdefault((n, round(x * 200)), []).append(i)
    for g in ob.vertex_groups:
        g.remove(list(table))
    for (n, x), ids in level.items():
        (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add(ids, x / 200, "REPLACE")


def limb_weights(ob, dig):
    """Chân và bàn tay dùng trọng số mềm theo trục xương (tự động của Blender làm gối gập 90° gãy nếp và ngón tay dính chùm)."""
    lay, table = ob.data.attributes["arm"].data, {}
    for v in ob.data.vertices:
        q = "R" if v.co.x < 0 else "L"
        if lay[v.index].value > 0.5:
            wr = J[f"wr{q}"]
            s = (v.co - wr).dot((J[f"ha{q}"] - wr).normalized())
            if s > -0.02:
                on = _st((s + 0.02) / 0.035)
                table[v.index] = {f"fore{q}": 1 - on, **{n: on * w for n, w in digit(v.co, q, dig).items()}}
        elif v.co.z <= 0.92:
            table[v.index] = leg_split(v.co, q, dig)
    put_weights(ob, table)


def face_weights(ob):
    """Cả khuôn mặt, cằm, gáy trên đi theo xương đầu đúng như môi, mắt, răng: cúi hay quay đầu môi không lệch khỏi da. Chỉ cổ mới uốn."""
    lay, names, table = ob.data.attributes["arm"].data, {g.index: g.name for g in ob.vertex_groups}, {}
    for v in ob.data.vertices:
        if v.co.z > 1.375 and lay[v.index].value < 0.5:
            f = _st((v.co.z - float(np.interp(v.co.y, [-0.15, -0.06, 0.02], [1.386, 1.432, 1.470]))) / 0.028)
            if f > 0:
                w = {names[g.group]: g.weight * (1 - f) for g in v.groups}
                w["head"] = w.get("head", 0) + f
                table[v.index] = w
    put_weights(ob, table)


def hair_on(cap, mat, count=34000, length=0.024, seed=3):
    """Tóc ngắn từng sợi (Curves của Blender): mọc từ khối tóc nền, rẽ từ xoáy tóc trên đỉnh, đổ ra trước và hai bên."""
    me = cap.data
    rnd = R.rng(seed)
    tris = [(me.vertices[p.vertices[0]], me.vertices[p.vertices[i]], me.vertices[p.vertices[i + 1]]) for p in me.polygons for i in range(1, len(p.vertices) - 1)]
    areas = [(b.co - a.co).cross(c.co - a.co).length for a, b, c in tris]
    pts, n, crown = [], 6, Vector((0.012, -0.030, 1.645))
    for a, b, c in rnd.choices(tris, weights=areas, k=count):
        u, w = rnd.random(), rnd.random()
        if u + w > 1:
            u, w = 1 - u, 1 - w
        p = a.co + (b.co - a.co) * u + (c.co - a.co) * w
        nor = (a.normal * (1 - u - w) + b.normal * u + c.normal * w).normalized()
        flow = (p - crown) + Vector((0, -0.03, -0.02))
        flow = (flow - nor * flow.dot(nor)).normalized()
        side = nor.cross(flow)
        d = (flow + nor * 0.30 + side * rnd.uniform(-0.35, 0.35)).normalized()
        ln = length * rnd.uniform(0.65, 1.15) * (0.45 + 0.55 * _st((p.z - 1.50) / 0.09))     # hai bên và gáy ngắn hơn trên đỉnh
        q, step = p - nor * 0.002, ln / (n - 1)
        for _ in range(n):
            pts.extend(q)
            q = q + d * step
            d = (d - nor * 0.20 + Vector((0, 0, -0.05))).normalized()
    cu = bpy.data.hair_curves.new("hair")
    cu.add_curves([n] * count)
    cu.points.foreach_set("position", pts)
    cu.points.foreach_set("radius", [0.00007 * (1 - 0.75 * (i % n) / (n - 1)) for i in range(count * n)])
    cu.materials.append(mat)
    ob = bpy.data.objects.new("hair", cu)
    bpy.context.collection.objects.link(ob)
    return ob


def cloth_mat(name, color, scale=900, folds=False):
    m = R.solid(name, color, rough=0.85)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Sheen Weight"].default_value = 0.35
    weave = R._noise(nt, R._coords(nt), scale, 3, 0.6)
    fold = nt.nodes.new("ShaderNodeMath")                                          # sợi vải mịn chồng lên nếp vải lớn
    fold.operation, fold.inputs[1].default_value = "MULTIPLY_ADD", 9.0 if folds else 0.0
    big = R._noise(nt, R._coords(nt, (1.0, 1.0, 0.42)), 11, 2, 0.4)
    if folds:                                                                      # nếp nhăn có sống nhọn như áo thun thật: gập hai nửa của vân nhiễu lại
        far, half, ridge = (nt.nodes.new("ShaderNodeMath") for _ in range(3))
        crease = R._noise(nt, R._coords(nt, (1.0, 1.0, 0.50)), 8.5, 2, 0.45)
        far.operation, far.inputs[1].default_value = "SUBTRACT", 0.5
        half.operation, ridge.operation, ridge.inputs[1].default_value = "ABSOLUTE", "MULTIPLY_ADD", -5.0
        nt.links.new(crease, far.inputs[0])
        nt.links.new(far.outputs[0], half.inputs[0])
        nt.links.new(half.outputs[0], ridge.inputs[0])
        nt.links.new(big, ridge.inputs[2])
        big = ridge.outputs[0]
    nt.links.new(big, fold.inputs[0])
    nt.links.new(weave, fold.inputs[2])
    R._bump(nt, p, fold.outputs[0], 0.25 if not folds else 0.42, 0.0008 if not folds else 0.0030)
    return m


def dye(name, color):
    """Đổi màu áo, quần hay chân tóc của người đã dựng (phần nặng dùng chung một bản lưu)."""
    bpy.data.materials[name].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)


def hair_mat(color=(0.030, 0.015, 0.008)):
    m = bpy.data.materials.new("hair")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, h = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "COLOR"
    h.inputs["Color"].default_value, h.inputs["Roughness"].default_value = (*color, 1), 0.38
    nt.links.new(h.outputs[0], o.inputs[0])
    return m


def eyes(arm):
    """Mắt: cầu trắng ướt, mống nâu, đồng tử; mống mắt trượt trên cầu mắt theo hướng nhìn."""
    white, iris, pupil = R.solid("sclera", (0.60, 0.53, 0.49), rough=0.12, coat=1), R.solid("iris", (0.070, 0.030, 0.012), rough=0.2, coat=1), R.solid("pupil", (0.002, 0.002, 0.002), rough=0.1, coat=1)
    pink = R.solid("socket", (0.42, 0.17, 0.13), rough=0.3, coat=0.8)
    for s in (-1, 1):
        at = EYE.copy()
        at.x *= s
        back = R.ball((0, 0, 0), 1.0, pink, seg=24)                               # khoé mắt ướt màu hồng thay cho kẽ hở đen
        back.data.transform(Matrix.Translation(at + Vector((s * 0.0004, 0.0040, 0))) @ Matrix.Diagonal((0.0158, 0.0118, 0.0112, 1)))
        nub = R.ball((0, 0, 0), 1.0, pink, seg=12)                                # cục lệ ở khoé trong
        nub.data.transform(Matrix.Translation((s * 0.0172, -0.1585, 1.5158)) @ Matrix.Diagonal((0.0034, 0.0032, 0.0025, 1)))
        back = inner.join([back, nub], f"socket{'R' if s < 0 else 'L'}")
        bind(tag(back), arm, lambda _c: {"head": 1.0})
        for r, dy, sc, m in ((0.0119, 0, 1.0, white), (0.0060, -0.0099, 0.42, iris), (0.0028, -0.0114, 0.42, pupil)):
            ob = R.ball((0, 0, 0), r, m, seg=32)
            ob.name = f"{m.name}{'R' if s < 0 else 'L'}"
            ob.data.transform(Matrix.Translation(at + Vector((0, dy, 0))) @ Matrix.Diagonal((1, sc, 1, 1)))
            bind(tag(ob), arm, lambda _c: {"head": 1.0})
            if m is not white:
                c, one = inner.co_of(ob), np.ones(len(ob.data.vertices))
                _shape(ob, c, {"gx": np.c_[0.0070 * one, 0.0016 * one, 0 * one], "gy": np.c_[0 * one, 0.0012 * one, -0.0060 * one]})


def head_parts(arm):
    """Tóc nặn từng lọn, tai, môi, mí mắt, răng, lợi, lưỡi: mảnh thật của BodyParts3D nên mặt đọc được cảm xúc ở cự ly gần."""
    def stick(ob):
        return bind(tag(ob), arm, lambda _c: {"head": 1.0})
    hair = stick(A.load("hair of head", strand_mat(), name="hairdo"))
    R.subdivide(hair, 1)
    fuzz = hair_on(hair, hair_mat())
    fuzz.name = "hair"
    R.subdivide(stick(A.weld(A.load("external ear", None, name="ear"))), 1)
    lip = A.weld(A.load("lip", R.flesh("lip", (0.33, 0.115, 0.080), (0.50, 0.200, 0.145), scale=260, bump=0.25, dist=0.0004, sss_scale=0.004, wet=0.03, rough=0.56, coords="rest"), name="lip"))
    slit(lip, roll=True)
    R.subdivide(stick(lip), 1)
    lids, skin = [], bpy.data.objects["skin"]
    for w in ("upper", "lower"):
        ob = A.weld(A.load([f"right {w} eyelid", f"left {w} eyelid"], None, name=f"{w}lid"))
        lids.append(stick(ob))
    blinkers(arm)
    brow = stick(brows(skin))
    tooth = stick(inner.light(A.load("tooth", R.solid("tooth", (0.56, 0.50, 0.41), rough=0.42, coat=0.12), name="tooth"), 14000))
    gum = stick(A.load("gingiva", R.solid("gum", (0.26, 0.07, 0.06), rough=0.45, coat=0.15), name="gum"))
    tongue = stick(A.load("tongue", R.solid("tongue", (0.27, 0.08, 0.07), rough=0.5, coat=0.12), name="tongue"))
    hole = R.ball((0, 0, 0), 1.0, R.solid("cavity", (0.030, 0.006, 0.005), rough=0.9), seg=24)
    hole.data.transform(Matrix.Translation((0, -0.118, 1.454)) @ Matrix.Diagonal((0.026, 0.034, 0.026, 1)))
    hole.name = "cavity"
    stick(hole)
    bm = bmesh.new()
    bm.from_mesh(tooth.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in np.nonzero(_rows(tooth, inner.co_of(tooth), small=True))[0]], context="VERTS")
    bm.to_mesh(tooth.data)
    bm.free()
    for ob in (tooth, gum, tongue):                                                # hàm răng lùi vào trong, răng trên nhấc lên: ngậm miệng thì khuất hẳn, hé miệng chỉ thấy mép răng trong bóng tối
        c = inner.co_of(ob)
        up = _rows(ob, c) < 0.5
        c = c * (0.93, 1, 1) + np.c_[0 * up, np.full(len(c), 0.0055 if ob is not tongue else 0.0100), np.where(up, 0.0012 if ob is not tongue else 0, -0.0042)]
        ob.data.vertices.foreach_set("co", c.ravel())
    for ob in (lip, *lids, brow, tooth, gum, tongue):
        expression(ob)


def blinkers(arm, r=0.01312, rim=18):
    """Mí động: múi cầu ôm nhãn cầu, mép ló ra ngay dưới mí trên; nhắm = xoay xuống tới mí dưới. Mép có đường viền sẫm và hàng mi cong."""
    ink = R.solid("lashes", (0.012, 0.008, 0.006), rough=0.5)
    for q, s in (("R", -1), ("L", 1)):
        nb, na, vs = 25, 18, []
        for i in range(na):
            a = math.radians(rim + 100 * (i / (na - 1)) ** 1.6)
            for j in range(nb):
                b = math.radians(-84 + 168 * j / (nb - 1))
                k = r + 0.0004 * (i == 0)
                vs.append((s * EYE.x + k * math.sin(b), EYE.y - k * math.cos(b) * math.cos(a), EYE.z + k * math.cos(b) * math.sin(a)))
        ob = R.mesh_from(f"blink{q}", vs, [(i * nb + j, i * nb + j + 1, (i + 1) * nb + j + 1, (i + 1) * nb + j) for i in range(na - 1) for j in range(nb - 1)], None)
        bind(tag(ob), arm, lambda _c, q=q: {f"lid{q}": 1.0})
        cy, sy, vs, fs = math.cos(math.radians(rim)), math.sin(math.radians(rim)), [], []
        on = lambda b, k, s=s, cy=cy, sy=sy: Vector((s * EYE.x + k * math.sin(b), EYE.y - k * math.cos(b) * cy, EYE.z + k * math.cos(b) * sy))  # noqa: E731
        rows = [([on(math.radians(b), r + 0.0002) for b in np.linspace(-66, 66, 30)], 0.00034, 0.4)]
        for b in np.linspace(-58, 62, 36):                                         # mi cong: ra trước rồi vểnh lên, đuôi mắt dài hơn
            b = math.radians(b)
            long, out = 0.0034 + 0.0022 * _st((s * b + 1.0) / 2.0), (on(b, 1.0) - on(b, 0.0)).normalized()
            rows.append(([on(b, r) + out * long * u + Vector((s * 0.0010 * u * u, 0, long * (0.75 * u * u - 0.25 * u))) for u in np.linspace(0, 1, 6)], 0.00011, 0.9))
        for line, w, thin in rows:
            base, n = len(vs), len(line)
            for k, c in enumerate(line):
                d = (line[min(k + 1, n - 1)] - line[max(k - 1, 0)]).normalized()
                a, e = d.orthogonal().normalized(), None
                e, w2 = d.cross(a), w * (1 - thin * (abs(2 * k / (n - 1) - 1) if thin < 0.5 else k / (n - 1)))
                vs += [c + (a * math.cos(h) + e * math.sin(h)) * w2 for h in (0, 1.57, 3.14, 4.71)]
            fs += [(base + k * 4 + j, base + k * 4 + (j + 1) % 4, base + (k + 1) * 4 + (j + 1) % 4, base + (k + 1) * 4 + j) for k in range(n - 1) for j in range(4)]
        bind(tag(R.mesh_from(f"lash{q}", vs, fs, ink)), arm, lambda _c, q=q: {f"lid{q}": 1.0})


def brows(skin, count=430):
    """Lông mày: từng sợi nằm rạp trên da, đầu mày chếch lên, đuôi mày xuôi ra thái dương."""
    base = A.load("eyebrow", None, name="brow0")
    body = BVHTree.FromPolygons([v.co for v in skin.data.vertices], [p.vertices for p in skin.data.polygons])
    rnd, faces, vs, fs = R.rng(9), [p for p in base.data.polygons if p.normal.y < 0.3], [], []
    area = np.cumsum([p.area for p in faces])
    for _ in range(count * 2):
        p = faces[int(np.searchsorted(area, rnd.random() * area[-1]))]
        q = [base.data.vertices[i].co for i in p.vertices]
        a, b = sorted((rnd.random(), rnd.random()))
        at = q[0] * a + q[1] * (b - a) + q[2] * (1 - b)
        s, t = (1 if at.x > 0 else -1), min(1.0, max(0.0, (abs(at.x) - 0.012) / 0.040))
        d = Vector((s * (0.55 + 0.45 * t), 0, 0.75 - 1.15 * t + rnd.uniform(-0.18, 0.18))).normalized()
        long, line = rnd.uniform(0.0045, 0.0080) * (1 - 0.35 * t), []
        for k in range(5):
            u = k / 4
            on, no, _i, _d = body.find_nearest(at + d * long * u + Vector((0, 0, -0.0006 * u * u)))
            line.append((on + no * (0.0001 + 0.0009 * math.sin(math.pi * min(1, u * 0.75))), no))
        base_i, side = len(vs), d.cross(line[0][1]).normalized()
        for k, (c, no) in enumerate(line):
            w = 0.00016 * (1 - 0.85 * k / 4)
            vs += [c + side * w, c - side * w * 0.5 + no * w, c - side * w]
        fs += [(base_i + k * 3 + j, base_i + k * 3 + (j + 1) % 3, base_i + (k + 1) * 3 + (j + 1) % 3, base_i + (k + 1) * 3 + j) for k in range(4) for j in range(3)]
    bpy.data.objects.remove(base)
    return R.mesh_from("brow", vs, fs, R.solid("brow", (0.026, 0.015, 0.010), rough=0.6))


def strand_mat():
    m = R.solid("hairdo", (0.030, 0.017, 0.011), rough=0.42)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Anisotropic"].default_value = 0.6
    R._bump(nt, p, R._noise(nt, R._coords(nt, (1.0, 0.35, 0.16), "rest"), 900, 4, 0.65), 0.7, 0.0016)
    return m


def skin_mat(tone=(0.68, 0.390, 0.270)):
    """Da người: vân mịn bám theo cơ thể, ửng đỏ ở má, mũi, gối, ngón; bóng râu cạo ở cằm."""
    m = R.flesh("skin", tuple(c * 0.78 for c in tone), tone, scale=360, bump=0.20, dist=0.0006, sss_scale=0.005, wet=0.03, rough=0.60, radius=(1, 0.36, 0.2), coords="rest")
    tint(m, "flush", (tone[0] * 0.98, tone[1] * 0.62, tone[2] * 0.55), 0.62)
    tint(m, "beard", (tone[0] * 0.52, tone[1] * 0.56, tone[2] * 0.62), 0.42)
    return m


def lid_mat(tone=(0.68, 0.390, 0.270)):
    """Mí mắt: màu da hơi sậm, đường mi là lưới riêng (tán xạ dưới da làm nhoè nét vẽ mảnh)."""
    dark = tuple(c * k for c, k in zip(tone, (0.80, 0.70, 0.66), strict=True))
    m = R.flesh("lid", tuple(c * 0.85 for c in dark), dark, scale=360, bump=0.16, dist=0.0004, sss_scale=0.004, wet=0.1, rough=0.5, coords="rest")
    return m


def tint(m, name, color, amount):
    """Trộn thêm một màu theo thuộc tính của lưới."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    at, k, mix = nt.nodes.new("ShaderNodeAttribute"), nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMix")
    at.attribute_name, mix.data_type, k.operation, k.inputs[1].default_value = name, "RGBA", "MULTIPLY", amount
    nt.links.new(at.outputs["Fac"], k.inputs[0])
    nt.links.new(k.outputs[0], mix.inputs[0])
    nt.links.new(p.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = (*color, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])


def slit(ob, roll=False):
    """Rạch khe miệng dọc đường môi để môi trên, môi dưới rời nhau. Thuộc tính `low` = 1 ở phía hàm dưới. roll: mép môi cuộn vào trong, há miệng thấy môi có bề dày."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    near = [f for f in bm.faces if all(abs(v.co.x) < 0.030 and v.co.y < -0.160 and abs(v.co.z - MOUTH) < 0.012 for v in f.verts)]
    for at, no in (((0, 0, MOUTH), (0, 0, 1)), ((-0.0232, 0, 0), (1, 0, 0)), ((0.0232, 0, 0), (1, 0, 0))):     # hai nhát dọc: khe dừng gọn ở khoé miệng
        near = [f for f in near if f.is_valid] if at[2] else [f for f in bm.faces if all(abs(v.co.x) < 0.032 and v.co.y < -0.160 and abs(v.co.z - MOUTH) < 0.012 for v in f.verts)]
        geom = list({v for f in near for v in f.verts}) + list({e for f in near for e in f.edges}) + near
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=no, dist=1e-6)
    seam = [e for e in bm.edges if all(abs(v.co.z - MOUTH) < 2e-5 and abs(v.co.x) < 0.0235 and v.co.y < -0.165 for v in e.verts)]
    bmesh.ops.split_edges(bm, edges=seam)
    lay = bm.verts.layers.float.new("low")
    for v in bm.verts:
        z = sum(f.calc_center_median().z for f in v.link_faces) / len(v.link_faces) if v.link_faces and abs(v.co.z - MOUTH) < 2e-5 else v.co.z
        v[lay] = 1.0 if z < MOUTH else 0.0
    if roll:
        edge = [e for e in seam if e.is_valid] + [e for e in bm.edges if e.is_boundary and all(abs(v.co.z - MOUTH) < 2e-5 and abs(v.co.x) < 0.0235 and v.co.y < -0.165 for v in e.verts)]
        edge = [e for e in dict.fromkeys(edge) if e.is_boundary]
        for dy, dz in ((0.0026, 0.0004), (0.0030, 0.0022)):
            got = bmesh.ops.extrude_edge_only(bm, edges=edge)["geom"]
            edge = [g for g in got if isinstance(g, bmesh.types.BMEdge)]
            for v in [g for g in got if isinstance(g, bmesh.types.BMVert)]:
                was = next((e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in got), None)
                v[lay] = was[lay] if was else v[lay]
                k = _st((0.0235 - abs(v.co.x)) / 0.006)
                v.co += Vector((-v.co.x * 0.03, dy, k * (-dz if v[lay] > 0.5 else dz)))
            edge = [e for e in edge if all(v in got for v in e.verts)]
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def blush(ob):
    """Da thật không đều màu: `flush` = ửng ở má, mũi, tai, gối, ngón, gót; `beard` = bóng râu cạo."""
    c = inner.co_of(ob)
    x, y, z = np.abs(c[:, 0]), c[:, 1], c[:, 2]
    red = 0.75 * _hill((x - 0.042) ** 2 + (z - 1.478) ** 2, 0.016) * (y < -0.12) + 0.8 * _hill(x ** 2 + (z - 1.488) ** 2 + (y + 0.200) ** 2, 0.012)
    for q in "RL":
        kn, wr, ba = J[f"knee{q}"], J[f"ha{q}"], J[f"ball{q}"]
        red += 0.55 * _hill((c[:, 0] - kn.x) ** 2 + (z - kn.z - 0.01) ** 2, 0.032) * (y < -0.09)
        red += 0.7 * _st_(((wr.z + 0.03) - z) / 0.05) * (np.abs(c[:, 0] - wr.x) < 0.09) * (z < 0.80) * (x > 0.2)
        red += 0.65 * _st_((ba.y + 0.02 - y) / 0.05) * (z < 0.0) + 0.5 * _hill((y - 0.0) ** 2 + (z + 0.05) ** 2, 0.022) * (z < 0.02)
    inner.write(ob, "flush", np.clip(red, 0, 1))
    beard = _st_((1.482 - z) / 0.02) * _st_((z - 1.385) / 0.03) * _st_((-0.075 - y) / 0.03) * (1 - _hill(x ** 2 / 1.6 + (z - MOUTH) ** 2 * 4, 0.013))
    inner.write(ob, "beard", np.clip(beard, 0, 1))


def _st_(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Nerve:
    """Dây thần kinh toạ từ ngón chân lên não. Mỗi khung tính lại đường tâm từ tư thế rồi làm mượt, nên gập gối bao nhiêu dây vẫn tròn và liền."""

    MAIN = [(-0.098, -0.155, -0.050), (-0.076, -0.11, -0.040), (-0.052, -0.062, 0.0), (-0.058, -0.045, 0.06), (-0.070, -0.040, 0.18), (-0.078, -0.034, 0.30),
            (-0.080, -0.030, 0.385), (-0.086, -0.026, 0.48), (-0.090, -0.014, 0.60), (-0.082, 0.002, 0.72), (-0.062, 0.000, 0.81), (-0.030, -0.008, 0.87),
            (-0.004, -0.020, 0.93), (0, -0.030, 1.02), (0, -0.015, 1.15), (0, -0.010, 1.28), (0, -0.040, 1.40), (0, -0.065, 1.47), (0, -0.075, 1.53)]

    def __init__(self, arm, mat, radius=0.0046, ring=10, side="R"):
        flip = -1 if side == "L" else 1
        self.arm, self.ring, self.side, self.lines = arm, ring, side, [(self.MAIN, radius, 12)]
        for k in range(5):
            x = -0.100 - 0.0135 * k
            self.lines.append(([self.MAIN[1], (x * 0.55 - 0.040, -0.155, -0.050), (x, -0.222 + 0.006 * k, -0.062)], radius * 0.5, 8))
        self.lines = [([(x * flip, y, z) for x, y, z in cps], r, n) for cps, r, n in self.lines]
        vs, ss, faces = self._verts({b: Matrix() for b, *_ in BONES}), [], []
        base = 0
        for cps, _r, n in self.lines:
            rows = (len(cps) - 1) * n + 1
            for i in range(rows):
                k = min(i // n, len(cps) - 2)
                z = cps[k][2] + (cps[k + 1][2] - cps[k][2]) * (i / n - k)
                ss += [(z - LO) / (HI - LO)] * ring
            faces += [(base + i * ring + j, base + i * ring + (j + 1) % ring, base + (i + 1) * ring + (j + 1) % ring, base + (i + 1) * ring + j)
                      for i in range(rows - 1) for j in range(ring)]
            base += rows * ring
        self.ob = R.mesh_from("nerve", vs, faces, mat)
        self.ob.data.attributes.new("s", "FLOAT", "POINT").data.foreach_set("value", ss)
        bpy.app.handlers.frame_change_post.append(self.follow)

    def _verts(self, mats):
        out = []
        for cps, r, n in self.lines:
            posed = []
            for c in cps:
                c = Vector(c)
                w = {b: x for b, x in limb(c, self.side).items() if x > 0}
                posed.append(sum((mats[b] @ c * x for b, x in w.items()), Vector()))
            p = [posed[0] * 2 - posed[1], *posed, posed[-1] * 2 - posed[-2]]
            line = []
            for i in range(1, len(p) - 2):                                        # B-spline đều: đường tâm cong mượt tới bậc hai
                for k in range(n + (i == len(p) - 3)):
                    u = k / n
                    a, b, c, d = (1 - u) ** 3 / 6, (3 * u ** 3 - 6 * u * u + 4) / 6, (-3 * u ** 3 + 3 * u * u + 3 * u + 1) / 6, u ** 3 / 6
                    line.append(p[i - 1] * a + p[i] * b + p[i + 1] * c + p[i + 2] * d)
            nor = None
            for i, q in enumerate(line):
                d = (line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]).normalized()
                nor = (nor - d * nor.dot(d)).normalized() if nor else d.orthogonal().normalized()
                side = d.cross(nor)
                out += [q + (nor * math.cos(t) + side * math.sin(t)) * r for t in (math.tau * j / self.ring for j in range(self.ring))]
        return out

    def follow(self, _sc=None, dg=None):
        pb = (self.arm.evaluated_get(dg) if dg else self.arm).pose.bones
        vs = self._verts({b: pb[b].matrix @ self.arm.data.bones[b].matrix_local.inverted() for b, *_ in BONES})
        self.ob.data.vertices.foreach_set("co", [x for v in vs for x in v])
        self.ob.data.update()


INNER = ("bone_", "flesh_", "organ_", "brain")


def _source(f):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), "rb") as fh:
        return fh.read()


SOURCE = {f: _source(f) for f in ("figure.py", "anatomy.py", "inner.py")}          # chốt lúc nạp: file bị sửa khi đang chạy thì bản lưu của mã cũ không mang tên mã mới


def lib(tag_, make, *files):
    """Bản lưu trong assets/lib/closeups/_figure theo mã băm của code: thiếu thì gọi make() dựng, ghi lại rồi dọn khỏi cảnh. Trả về đường dẫn."""
    code = b"".join(SOURCE.get(f) or _source(f) for f in files)
    path = os.path.abspath(os.path.join(A.BASE, "..", "..", "closeups", "_figure", f"{tag_[:2]}{hashlib.sha1(code + tag_.encode()).hexdigest()[:12]}.blend"))
    if os.path.exists(path):
        with contextlib.suppress(OSError):                                         # còn dùng thì không bị dọn
            os.utime(path)
        return path
    cols = (bpy.data.meshes, bpy.data.hair_curves, bpy.data.armatures, bpy.data.materials)
    had, was = set(bpy.data.objects), [set(c) for c in cols]
    made = make()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    mine = f"{path[:-6]}-{os.getpid()}.blend"                                      # hai tiến trình có thể cùng dựng: ghi riêng rồi đổi tên
    bpy.data.libraries.write(mine, set(made), fake_user=True)
    try:
        os.replace(mine, path)
    except OSError:                                                                # bên kia xong trước và đang mở bản của nó
        os.remove(mine)
    for old in os.scandir(os.path.dirname(path)):                                  # bản lưu của code cũ, hơn hai ngày không ai nạp
        with contextlib.suppress(OSError):
            if old.name.endswith((".blend", ".blend1")) and time.time() - old.stat().st_mtime > 2 * 86400:
                os.remove(old.path)
    for ob in [ob for ob in bpy.data.objects if ob not in had]:                    # dọn cả lưới, vật liệu để lần nạp sau giữ đúng tên
        bpy.data.objects.remove(ob)
    for col, old in zip(cols, was, strict=True):
        for q in [q for q in col if q not in old]:
            col.remove(q)
    return path


def take(path, want=lambda _n: True):
    """Nạp những vật thoả want(tên) từ một bản lưu → {tên trong bản lưu: vật}. Chỉ đụng vào vật vừa nạp, người khác trong cảnh giữ nguyên."""
    with bpy.data.libraries.load(path) as (src, dst):
        names = [n for n in src.objects if want(n)]
        dst.objects = list(names)
    for ob in dst.objects:
        bpy.context.collection.objects.link(ob)
    return dict(zip(names, dst.objects, strict=True))


def body():
    """Bản lưu của phần nặng: khung xương, da, đầu, tóc, phần bên trong."""
    return lib("fg", _make, "figure.py", "anatomy.py", "inner.py")


def wear(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)


def build(tone, bone_mat, nerve_mat, brain_mat, side="R"):
    """Nhân vật hoàn chỉnh (áo thun, quần short). Phần nặng lưu ở assets/lib/closeups/_figure nên lần sau chỉ nạp. Chỉ sờ tới vật vừa nạp: người trong cảnh từ trước giữ nguyên."""
    got = take(body(), lambda n: n != "skin_w")
    arm, skin, lid = got["rig"], skin_mat(tone), lid_mat(tone)
    for n, ob in got.items():
        new = lid if n in ("upperlid", "lowerlid", "blinkR", "blinkL") else skin if n in ("skin", "ear") else brain_mat if n == "brain" else bone_mat if n.startswith("bone_") and n not in ("bone_ribs", "bone_front") else None
        if new:
            wear(ob, new)
    if nerve_mat:
        Nerve(arm, nerve_mat, side=side).ob.parent = arm
    hang(got, arm)
    return arm


def hang(got, arm):
    """Tóc và mắt không có xương riêng: đi theo đầu. Phần cứng (tóc, tai, răng, xương) chỉ dời theo xương, lưới không phải tính lại."""
    for n, ob in got.items():
        if ob.type == "CURVES" and n.startswith("hair") and ob.parent is None:
            stick(ob, arm, "head")
        elif ob.type == "MESH" and len(ob.vertex_groups) == 1 and not ob.data.shape_keys and any(m.type == "ARMATURE" for m in ob.modifiers):
            for m in [m for m in ob.modifiers if m.type == "ARMATURE"]:
                ob.modifiers.remove(m)
            stick(ob, arm, ob.vertex_groups[0].name)
        elif ob.type == "MESH" and any(m.type == "ARMATURE" for m in ob.modifiers):
            ob.parent = arm
            for m in ob.modifiers:
                if m.type == "ARMATURE":
                    m.object = arm


def stick(ob, arm, bone):
    b = arm.data.bones[bone]
    ob.parent, ob.parent_type, ob.parent_bone = arm, "BONE", bone
    ob.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()


def _make(shirt=(0.030, 0.150, 0.210), shorts=(0.040, 0.042, 0.050)):
    had = set(bpy.data.objects)
    dig = {q: digits(q) for q in "RL"}
    arm = armature(dig)
    skin = A.load("skin", None, name="skin")
    A.weld(skin)
    A.outer(skin)
    A.largest(skin)
    slit(skin)
    lips = BVHTree.FromPolygons(*(lambda o: ([v.co.copy() for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]))(A.load("lip", None, name="lip0")))
    bpy.data.objects.remove(bpy.data.objects["lip0"])
    for v in skin.data.vertices:                                                   # da nằm dưới môi lùi vào trong, không trồi qua môi
        if abs(v.co.x) < 0.030 and v.co.y < -0.16 and 1.442 < v.co.z < 1.472:
            d = lips.find_nearest(v.co)[3]
            v.co.y += 0.0018 * _st((0.0024 - d) / 0.0018)
    tag(skin)
    label_arms(skin)
    for b in arm.data.bones:                                                      # ngón tay, ngón chân tính riêng
        b.use_deform = not b.name.startswith("lid") and (b.name[0] not in "ft" or not b.name[1].isdigit())
    heat(skin, arm)
    for b in arm.data.bones:
        b.use_deform = True
    limb_weights(skin, dig)
    face_weights(skin)
    fix = skin.modifiers.new("fold", "CORRECTIVE_SMOOTH")                         # nếp gập gối, khuỷu mềm
    fix.iterations, fix.factor = 8, 0.5
    _cloth(skin, "shirt", garment("shirt"), lambda c: 0.0045 + 0.0085 * _st((1.37 - c.z) / 0.09) + 0.014 * _st((1.22 - c.z) / 0.25) + 0.012 * _st((0.98 - c.z) / 0.11), cloth_mat("shirt", shirt, folds=True))
    _cloth(skin, "shorts", garment("shorts"), lambda c: 0.003 + 0.010 * _st((0.88 - c.z) / 0.09) + 0.006 * _st((0.72 - c.z) / 0.22), cloth_mat("shorts", shorts))
    leg_ = lambda c, q: leg_split(c, q, dig)  # noqa: E731
    inner.build(skin, bind, tag, leg_, lambda c: trunk(c.z), Nerve.MAIN)
    wide = skin.copy()                                                             # da cho wardrobe.py: thêm bắp tay trên và gối; thân, hông vẫn bị bỏ hẳn
    wide.data, wide.name = skin.data.copy(), "skin_w"
    bpy.context.collection.objects.link(wide)
    bm = bmesh.new()
    bm.from_mesh(wide.data)
    lay = bm.verts.layers.float["arm"]
    keep_neck = garment("shirt", 0.034)[0]
    up = {q: (J[f"sh{q}"], (J[f"el{q}"] - J[f"sh{q}"]).normalized()) for q in "RL"}

    def visible(f):
        c = f.calc_center_median()
        if min(v[lay] for v in f.verts) > 0.5:
            at, d = up["R" if c.x < 0 else "L"]
            return (c - at).dot(d) > 0.055
        return c.z < 0.56 or (c.z > 1.33 and not keep_neck(c, 0.0))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not visible(f)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.to_mesh(wide.data)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(skin.data)
    for kind in ("shirt", "shorts"):
        keep, planes = garment(kind, 0.022)
        cut(bm, lambda c, w, k=keep: not k(c, w), planes)
    cut(bm, lambda c, w: w > 0.5 or c.z > 1.30 or c.z < 0.56, [])          # dưới vải tuyệt đối không còn da
    bm.to_mesh(skin.data)
    bm.free()
    for ob in (skin, wide):
        blush(ob)
        expression(ob)
    eyes(arm)
    head_parts(arm)
    parts = {"trunk": (["vertebral column", "sacrum", "right hip bone", "left hip bone"], lambda c: trunk(c.z))}
    for q, side in (("R", "right"), ("L", "left")):
        rigid = {"thigh": [f"{side} femur", f"{side} patella"], "shin": [f"{side} tibia", f"{side} fibula"], "arm": [f"{side} humerus"], "fore": [f"{side} radius", f"{side} ulna"]}
        parts |= {f"{b}{q}": (names, lambda _c, b=f"{b}{q}": {b: 1.0}) for b, names in rigid.items()}
        parts[f"foot{q}"] = ([f"{side} foot"], lambda c, q=q: digit(c, q, dig, hand=False) if c.y < -0.13 else {f"foot{q}": 1.0})
        parts[f"hand{q}"] = ([f"skeleton of {side} hand proper", *(f"{side} {n}" for n in CARPAL)], lambda c, q=q: digit(c, q, dig))
    for name, (names, w) in parts.items():
        bind(tag(inner.light(A.load(names, None, name=f"bone_{name}"), 60000)), arm, w)
    bind(tag(inner.light(A.load("rib cage", R.ghost("ribs", (0.85, 0.74, 0.58), 0.20, 1.8), name="bone_ribs"), 50000)), arm, lambda _c: {"chest": 1.0})
    bind(tag(inner.light(A.load("brain", None, name="brain"), 90000)), arm, lambda _c: {"head": 1.0})
    for ob in bpy.data.objects:
        if ob.name[:-1] in ("bone_arm", "bone_fore", "bone_hand", "flesh_arm"):
            inner.write(ob, "arm", np.ones(len(ob.data.vertices)))
    return [ob for ob in bpy.data.objects if ob not in had and ob.type in ("ARMATURE", "MESH", "CURVES")]


# ---------------------------------------------------------------- tư thế
def _frame(d, f):
    d = d.normalized()
    f = (f - d * f.dot(d)).normalized()
    return Matrix((d, f, d.cross(f))).transposed()


# ---------------------------------------------------------------- nhận dáng từ khung xương three.js (D-055)
FIT = 0.79 / 0.815                                                                 # chân người three.js (hông → cổ chân) so với mô hình này
HIP = (J["hipR"] + J["hipL"]) / 2
JOINT = {"pelvis": "root", "spine": None, "chest": "torso", "neck": "head", "head": "head"} | {f"{b}{q}": f"{j}{q}" for q in "RL" for b, j in
                                                         (("thigh", "hip"), ("shin", "knee"), ("foot", "foot"), ("arm", "sh"), ("fore", "el"), ("hand", "el"))}
PARENT = {n: p for n, _a, _b, p in BONES}


def rest_hands(q):
    """Tay chống nhẹ xuống mặt ghế hai bên hông, lòng bàn tay úp: hướng xoay của cánh tay, cẳng tay, bàn tay trong hệ của hông."""
    x = 1 if q == "L" else -1
    fore = Vector((x * 0.12, -0.42, -0.90))
    return {f"{n}{q}": (_frame(Vector(d), f) @ _frame(J[b] - J[a], FRONT).transposed()).to_quaternion() for n, a, b, d, f in
            (("arm", f"sh{q}", f"el{q}", (x * 0.30, 0.16, -0.94), FRONT), ("fore", f"el{q}", f"wr{q}", fore, Vector((-x, 0, 0))),
             ("hand", f"wr{q}", f"ha{q}", (fore.x, -0.92, -0.30), Vector((0, 0, -1))))}


# ---------------------------------------------------------------- nét mặt
def _hill(d2, sigma):
    return np.exp(-d2 / (2 * sigma * sigma))


def islands(e, n):
    """Nhãn mảnh liền cho từng điểm, e = các cạnh (m, 2)."""
    lab = np.arange(n)
    while True:
        was = lab.copy()
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        np.minimum.at(lab, e[:, 0], m)
        np.minimum.at(lab, e[:, 1], m)
        lab = lab[lab]
        if (lab == was).all():
            return lab


def _rows(ob, c, small=False):
    """1 = hàm dưới, 0 = hàm trên, tính theo từng chiếc răng rời (không cắt ngang thân răng). small: đánh dấu mảnh vụn."""
    if ob.name == "tongue":
        return np.ones(len(c))
    lab = islands(np.array([tuple(q.vertices) for q in ob.data.edges]), len(c))
    n = np.maximum(np.bincount(lab, minlength=len(c)), 1)
    return n[lab] < 60 if small else (np.bincount(lab, c[:, 2], len(c)) / n)[lab] < 1.4600


def expression(ob):
    """Khoá hình cho mặt, cùng một công thức cho da, môi, mí, mày, răng nên các lớp luôn đi cùng nhau.

    brow nhướn · tilt lo (đầu mày nhấc) · knit cau · skew lệch · shut nhắm · squint nheo · smile cười · sad mếu · grin nhăn lộ răng · jaw há · lift nhăn mũi"""
    c = inner.co_of(ob)
    x, y, z, s, nil = np.abs(c[:, 0]), c[:, 1], c[:, 2], np.sign(c[:, 0]), np.zeros(len(c))
    low = np.empty(len(c), np.float32)
    if "low" in ob.data.attributes:
        ob.data.attributes["low"].data.foreach_get("value", low)
    elif ob.name in ("tooth", "gum", "tongue"):
        low = _rows(ob, c).astype(float)
    else:
        low = (z < MOUTH).astype(float)
    front = np.clip((-0.110 - y) / 0.03, 0, 1)
    brow = front * np.clip((x - 0.004) / 0.008, 0, 1) * np.clip((0.068 - x) / 0.016, 0, 1) * _hill((z - 1.541) ** 2, 0.0095)
    if ob.name == "brow":
        brow = np.ones(len(c)) * np.clip((0.068 - x) / 0.016, 0, 1)
    mid = _st_((0.0232 - x) / 0.012)                                                # khe miệng khép dần về khoé
    corner, cheek = front * _hill((x - 0.026) ** 2 + (z - MOUTH) ** 2, 0.0120), front * _hill((x - 0.041) ** 2 + (z - 1.480) ** 2, 0.014)
    nose, chin = front * _hill((x - 0.014) ** 2 + (z - 1.488) ** 2, 0.008), front * _hill(x ** 2 + (z - 1.436) ** 2, 0.010)
    upper, under = front * mid * (1 - low) * np.exp(-np.clip(z - MOUTH, 0, 1) / 0.009), front * mid * low * np.exp(-np.clip(MOUTH - z, 0, 1) / 0.009)
    if ob.name in ("tooth", "gum", "tongue"):
        brow = corner = cheek = nose = chin = upper = under = nil
    eye = c - np.c_[s * EYE.x, nil + EYE.y, nil + EYE.z]
    def roll(deg, w):
        a = math.radians(deg)
        return w[:, None] * np.c_[nil, eye[:, 1] * (math.cos(a) - 1) - eye[:, 2] * math.sin(a), eye[:, 1] * math.sin(a) + eye[:, 2] * (math.cos(a) - 1)]
    lid = _st_((1.5345 - z) / 0.012) if ob.name == "upperlid" else nil
    lowlid = _st_((z - 1.5065) / 0.006) if ob.name == "lowerlid" else nil
    socket = front * _hill((x - EYE.x) ** 2 + (z - 1.5325) ** 2, 0.009) if ob.name.startswith("skin") else nil
    bag = front * _hill((x - EYE.x) ** 2 + (z - 1.503) ** 2, 0.009) if ob.name.startswith("skin") else nil
    t = _st_((x - 0.010) / 0.0135)
    down = ((1 - t) * low + t * _st_((1.472 - z) / 0.036)) * _st_((z - 1.375) / 0.045) * _st_((-0.040 - y) / 0.055)
    if ob.name in ("tooth", "gum", "tongue"):
        down = low
    elif ob.name in ("brow", "upperlid", "lowerlid"):
        down = nil
    a, py, pz = math.radians(9), y + 0.055, z - 1.490
    jaw = down[:, None] * np.c_[nil, py * (math.cos(a) - 1) - pz * math.sin(a), py * math.sin(a) + pz * (math.cos(a) - 1)]
    moves = {
        "brow": np.c_[nil, nil, 0.0085 * brow + 0.0015 * socket],
        "tilt": np.c_[-s * 0.0014 * brow, nil, 0.0090 * brow * np.clip(1 - x / 0.034, -0.7, 1)],
        "knit": np.c_[-s * 0.0036 * brow * np.clip(1 - x / 0.05, 0, 1), -0.0012 * brow, -0.0050 * brow - 0.0015 * socket],
        "skew": np.c_[nil, nil, 0.0060 * brow * s],
        "shut": roll(7, lid) + np.c_[nil, nil, 0.0014 * lowlid - 0.0010 * socket],
        "squint": roll(6, lid) + np.c_[nil, -0.0004 * lowlid - 0.0012 * bag, 0.0034 * lowlid + 0.0022 * bag + 0.0022 * cheek - 0.0010 * socket],
        "smile": np.c_[s * 0.0050 * corner, 0.0022 * corner - 0.0026 * cheek, 0.0062 * corner + 0.0044 * cheek + 0.0012 * upper],
        "sad": np.c_[s * 0.0010 * corner, nil, -0.0064 * corner + 0.0026 * chin + 0.0012 * under],
        "grin": np.c_[s * 0.0068 * corner, 0.0022 * corner - 0.0024 * cheek + 0.0012 * (upper + under), 0.0052 * upper - 0.0056 * under + 0.0032 * cheek - 0.0008 * corner],
        "lift": np.c_[nil, nil, 0.0028 * nose + 0.0022 * upper + 0.0020 * cheek],
        "jaw": jaw,
    }
    _shape(ob, c, {k: d for k, d in moves.items() if np.abs(d).max() > 2e-5})


def _shape(ob, c, moves):
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    for k, d in moves.items():
        kb = ob.shape_key_add(name=k)
        kb.slider_min, kb.slider_max = -1.0, 1.8
        kb.data.foreach_set("co", (c + d).ravel())


def feel(track, frames, arm=None):
    """track = {tên khoá mặt: [giá trị từng khung]}."""
    arm = arm or bpy.data.objects.get("rig")
    for ob in bpy.data.objects:                                                    # chỉ mặt của người vừa dựng: "tên:" = người khác trong cảnh
        if ":" in ob.name or ob.type != "MESH" or not ob.data.shape_keys or (arm and ob.parent != arm):
            continue
        for kb in ob.data.shape_keys.key_blocks:
            for f, v in zip(frames, track.get(kb.name) or (), strict=False):
                kb.value = float(v)
                kb.keyframe_insert("value", frame=f)
    if arm and "shut" in track:
        for q in "RL":
            rest, ms = arm.data.bones[f"lid{q}"].matrix_local, []
            for a, b in zip(track["shut"], track.get("squint", np.zeros(len(track["shut"]))), strict=True):
                s = min(1.0, max(0.0, float(a)) + 0.38 * max(0.0, float(b)))
                turn = Matrix.Rotation(math.radians(45 * s), 4, "X")
                ms.append(rest.inverted() @ Matrix.Translation(rest.translation) @ turn @ Matrix.Translation(-rest.translation) @ rest)
            arm.pose.bones[f"lid{q}"].rotation_mode = "QUATERNION"
            R.bake(arm, f'pose.bones["lid{q}"].', ms, frames, scale=False)


def from_mood(rows):
    """Bộ số mặt của three.js [mày, xếch, lệch, độ mở mắt, cười, há miệng, nhìn ngang, nhìn dọc] → khoá mặt."""
    r = np.array(rows, float)
    return {"brow": r[:, 0], "tilt": np.clip(r[:, 1], 0, 1), "knit": np.clip(-r[:, 1], 0, 1), "skew": r[:, 2], "shut": np.clip(1 - r[:, 3], -0.3, 1), "smile": np.clip(r[:, 4], 0, 1),
            "sad": np.clip(-r[:, 4], 0, 1), "jaw": 0.6 * r[:, 5], "gx": r[:, 6], "gy": r[:, 7]}


def follow(arm, rows, frames, hands=None):
    """rows[k] = {khớp: ma trận 4×4 thế giới, trục đã đổi sang Blender}; ghi khoá cho cả khung xương. Tính thẳng bằng ma trận nên không phải cập nhật cảnh từng khung."""
    ends, down, flat = {n: (J[a], J[b]) for n, a, b, _p in BONES}, Vector((0, 0, -1)), {n: arm.data.bones[n].matrix_local for n in JOINT}
    chans, still = {n: [] for n in JOINT}, {**rest_hands("R"), **rest_hands("L")} if hands == "seat" else {}
    world = []
    for row in rows:
        root = row["root"]
        inv = root.inverted()
        world.append(root @ Matrix.Translation((0, 0, -0.04)) @ Matrix.Scale(FIT, 4) @ Matrix.Translation(-HIP))
        D = {}
        for n, joint in JOINT.items():
            a, b = ends[n]
            q = (inv @ row["torso"]).to_quaternion().slerp(Quaternion(), 0.5) if joint is None else (inv @ row[joint]).to_quaternion()
            if n == "neck":
                q = q.slerp((inv @ row["torso"]).to_quaternion(), 0.5)
            if n in still:
                q = still[n]
            elif n[:-1] in ("arm", "fore", "hand"):                                # tay mô hình dang chếch, tay three.js buông thẳng
                q = q @ (b - a).rotation_difference(down)
            head = D[PARENT[n]] @ a if PARENT[n] else a
            D[n] = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-a)
            chans[n].append(flat[n].inverted() @ (D[PARENT[n]].inverted() if PARENT[n] else Matrix()) @ D[n] @ flat[n])
    for n, ms in chans.items():
        arm.pose.bones[n].rotation_mode = "QUATERNION"
        R.bake(arm, f'pose.bones["{n}"].', ms, frames, scale=False)
    arm.rotation_mode = "QUATERNION"
    R.bake(arm, "", world, frames)
