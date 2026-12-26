"""D-052 (mẫu) — một NGƯỜI thật trong Blender: da + xương + dây thần kinh BodyParts3D gắn khung xương, mặc áo thun và quần short.

Toạ độ như anatomy.py (mét, −y = phía trước, bên phải cơ thể x âm). Phần thân dưới lớp vải bị xoá hẳn, không bao giờ có da ở đó.
Mọi lưới giữ ở tư thế đứng và mang thuộc tính `s` (0 = gan bàn chân … 1 = đỉnh đầu) để hiệu ứng nhìn xuyên và xung thần kinh
chạy dọc cơ thể, dù người đang ngồi hay đứng."""
import hashlib
import math
import os

import anatomy as A
import bmesh
import bpy
import rig as R
from mathutils import Matrix, Vector

FRONT = Vector((0, -1, 0))
J = {"hipR": (-0.085, -0.075, 0.815), "kneeR": (-0.078, -0.075, 0.385), "ankleR": (-0.072, -0.062, 0.000), "toeR": (-0.105, -0.20, -0.055),
     "shR": (-0.158, -0.070, 1.310), "elR": (-0.222, -0.062, 1.045), "wrR": (-0.245, -0.128, 0.800), "haR": (-0.285, -0.165, 0.68),
     "pelvis": (0, -0.045, 0.83), "chest": (0, -0.035, 1.10), "neck": (0, -0.045, 1.38), "head": (0, -0.075, 1.47), "top": (0, -0.08, 1.63)}
J = {k: Vector(v) for k, v in J.items()}
J |= {k[:-1] + "L": Vector((-v.x, v.y, v.z)) for k, v in J.items() if k.endswith("R")}
BONES = [("spine", "pelvis", "chest", None), ("chest", "chest", "neck", "spine"), ("head", "head", "top", "chest")]
for q in "RL":
    BONES += [(f"thigh{q}", f"hip{q}", f"knee{q}", "spine"), (f"shin{q}", f"knee{q}", f"ankle{q}", f"thigh{q}"), (f"foot{q}", f"ankle{q}", f"toe{q}", f"shin{q}"),
              (f"arm{q}", f"sh{q}", f"el{q}", "chest"), (f"fore{q}", f"el{q}", f"wr{q}", f"arm{q}"), (f"hand{q}", f"wr{q}", f"ha{q}", f"fore{q}")]
LO, HI = -0.078, 1.641


def tag(ob):
    """Ghi vị trí dọc cơ thể (tư thế đứng) vào thuộc tính `s`."""
    at = ob.data.attributes.new("s", "FLOAT", "POINT")
    at.data.foreach_set("value", [(v.co.z - LO) / (HI - LO) for v in ob.data.vertices])
    return ob


def armature():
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
    bpy.ops.object.mode_set(mode="OBJECT")
    return ob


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
    return ob


def _st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def limb(co, q):
    """Chuỗi hông–đùi–cẳng–bàn chân theo độ cao, nối mềm ±3 cm ở khớp (dây thần kinh, mạch)."""
    hip, knee, ank = _st((co.z - 0.77) / 0.09), _st((co.z - 0.355) / 0.06), _st((co.z + 0.015) / 0.03)
    return {"spine": hip, f"thigh{q}": (1 - hip) * knee, f"shin{q}": (1 - knee) * ank, f"foot{q}": 1 - ank}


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
        neck_p, neck_n = Vector((0, -0.045, 1.386 - g)), Vector((0, -0.42, 1)).normalized()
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
    for _k in range(26 if loose else 3):
        bmesh.ops.smooth_vert(bm, verts=inner, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        if loose:                                                        # mép vải: làm mượt dọc theo chính nó, giữ cao độ
            new = {v: sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary), Vector()) / max(1, sum(e.is_boundary for e in v.link_edges)) for v in rim}
            for v, c in new.items():
                v.co = v.co.lerp(c, 0.5)
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * out(v.co)
    bm.to_mesh(ob.data)
    bm.free()
    if "s" in ob.data.attributes:
        ob.data.attributes.remove(ob.data.attributes["s"])
    tag(ob)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    if loose:
        R.subdivide(ob, 2)
        th = ob.modifiers.new("thick", "SOLIDIFY")
        th.thickness, th.offset = 0.004, 1
    return ob


def leg_weights(ob):
    """Chân dùng trọng số mềm theo trục xương (tự động của Blender làm gối gập 90° bị gãy nếp)."""
    lay = ob.data.attributes["arm"].data
    level, legs = {}, []
    for v in ob.data.vertices:
        if v.co.z > 0.92 or lay[v.index].value > 0.5:
            continue
        legs.append(v.index)
        q = "R" if v.co.x < 0 else "L"
        z, back = v.co.z, _st((v.co.y + 0.085) / 0.05)                             # phía sau gối gập sâu hơn phía trước
        hip, knee, ank = _st((z - 0.73) / 0.15), _st((z - 0.325 - 0.012 * back) / 0.12), _st((z + 0.025) / 0.055)
        for n, x in (("spine", hip), (f"thigh{q}", (1 - hip) * knee), (f"shin{q}", (1 - knee) * ank), (f"foot{q}", 1 - ank)):
            if x > 0.002:
                level.setdefault((n, round(x * 200)), []).append(v.index)
    for g in ob.vertex_groups:
        g.remove(legs)
    for (n, x), ids in level.items():
        ob.vertex_groups[n].add(ids, x / 200, "REPLACE")


def hair_on(cap, mat, count=26000, length=0.031, seed=3):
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
        flow = (p - crown) + Vector((0, -0.05, 0))
        flow = (flow - nor * flow.dot(nor)).normalized()
        side = nor.cross(flow)
        d = (flow * 0.85 + nor * 0.62 + side * rnd.uniform(-0.28, 0.28)).normalized()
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


def cloth_mat(name, color, scale=900):
    m = R.solid(name, color, rough=0.85)
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Sheen Weight"].default_value = 0.35
    R._bump(nt, p, R._noise(nt, R._coords(nt), scale, 3, 0.6), 0.25, 0.0008)
    return m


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
    """Mắt: cầu trắng ướt, mống nâu, đồng tử."""
    white, iris, pupil = R.solid("sclera", (0.62, 0.56, 0.52), rough=0.12, coat=1), R.solid("iris", (0.055, 0.022, 0.008), rough=0.2, coat=1), R.solid("pupil", (0.002, 0.002, 0.002), rough=0.1, coat=1)
    for s in (-1, 1):
        at = EYE.copy()
        at.x *= s
        for r, dy, sc, m in ((0.0124, 0, 1.0, white), (0.0060, -0.0107, 0.42, iris), (0.0028, -0.0122, 0.42, pupil)):
            ob = R.ball((0, 0, 0), r, m, seg=32)
            ob.data.transform(Matrix.Translation(at + Vector((0, dy, 0))) @ Matrix.Diagonal((1, sc, 1, 1)))
            bind(tag(ob), arm, lambda _c: {"head": 1.0})
    bind(tag(A.load("eyebrow", R.solid("brow", (0.020, 0.012, 0.007), rough=0.7), name="brow")), arm, lambda _c: {"head": 1.0})


EYE = Vector((0.0305, -0.1535, 1.518))


class Nerve:
    """Dây thần kinh toạ từ ngón chân lên não. Mỗi khung tính lại đường tâm từ tư thế rồi làm mượt, nên gập gối bao nhiêu dây vẫn tròn và liền."""

    MAIN = [(-0.098, -0.155, -0.050), (-0.076, -0.11, -0.040), (-0.052, -0.062, 0.0), (-0.058, -0.045, 0.06), (-0.070, -0.040, 0.18), (-0.078, -0.034, 0.30),
            (-0.080, -0.030, 0.385), (-0.086, -0.026, 0.48), (-0.090, -0.014, 0.60), (-0.082, 0.002, 0.72), (-0.062, 0.000, 0.81), (-0.030, -0.008, 0.87),
            (-0.004, -0.020, 0.93), (0, -0.030, 1.02), (0, -0.015, 1.15), (0, -0.010, 1.28), (0, -0.040, 1.40), (0, -0.065, 1.47), (0, -0.075, 1.53)]

    def __init__(self, arm, mat, radius=0.0046, ring=10):
        self.arm, self.ring, self.lines = arm, ring, [(self.MAIN, radius, 12)]
        for k in range(5):
            x = -0.100 - 0.0135 * k
            self.lines.append(([self.MAIN[1], (x * 0.55 - 0.040, -0.155, -0.050), (x, -0.222 + 0.006 * k, -0.062)], radius * 0.5, 8))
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
                w = {b: x for b, x in limb(c, "R").items() if x > 0}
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


def build(skin_mat, bone_mat, nerve_mat, brain_mat):
    """Nhân vật hoàn chỉnh. Phần nặng (lưới, trọng số, áo quần, tóc) lưu ở assets/lib/closeups/_figure theo mã băm của code nên lần sau chỉ nạp."""
    key = hashlib.sha1(b"".join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), "rb").read() for f in ("figure.py", "anatomy.py"))).hexdigest()[:12]
    path = os.path.join(A.BASE, "..", "..", "closeups", "_figure", f"{key}.blend")
    if not os.path.exists(path):
        made = _make()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        bpy.data.libraries.write(path, set(made), fake_user=True)
    else:
        with bpy.data.libraries.load(path) as (src, dst):
            dst.objects = list(src.objects)
        for ob in dst.objects:
            bpy.context.collection.objects.link(ob)
    arm = bpy.data.objects["rig"]
    for ob in bpy.data.objects:
        new = skin_mat if ob.name == "skin" else brain_mat if ob.name == "brain" else bone_mat if ob.name.startswith("bone_") and ob.name != "bone_ribs" else None
        if new:
            ob.data.materials.clear()
            ob.data.materials.append(new)
    Nerve(arm, nerve_mat)
    return arm


def _make(shirt=(0.030, 0.150, 0.210), shorts=(0.040, 0.042, 0.050)):
    skin_mat = bone_mat = brain_mat = None
    arm = armature()
    skin = A.load("skin", skin_mat, name="skin")
    A.weld(skin)
    A.outer(skin)
    A.largest(skin)
    tag(skin)
    label_arms(skin)
    heat(skin, arm)
    leg_weights(skin)
    fix = skin.modifiers.new("fold", "CORRECTIVE_SMOOTH")                         # nếp gập gối, khuỷu mềm
    fix.iterations, fix.factor = 8, 0.5
    _cloth(skin, "shirt", garment("shirt"), lambda c: 0.013 + 0.012 * _st((1.22 - c.z) / 0.25) + 0.012 * _st((0.96 - c.z) / 0.10), cloth_mat("shirt", shirt))
    _cloth(skin, "shorts", garment("shorts"), lambda c: 0.014 + 0.014 * _st((0.72 - c.z) / 0.22), cloth_mat("shorts", shorts))
    line = lambda c: 1.556 + 0.30 * max(0, -0.150 - c.y) - 0.80 * max(0, c.y + 0.100) + 0.0025 * math.sin(c.x * 420) * math.sin(c.y * 310)  # noqa: E731 — chân tóc: cao trước trán, thấp sau gáy
    cap = _cloth(skin, "haircap", (lambda c, w: c.z > line(c) and not (abs(c.x) > 0.066 and c.z < 1.565), []), lambda c: 0.0012, R.solid("haircap", (0.030, 0.017, 0.011), rough=0.7), loose=False)
    hair_on(cap, hair_mat())
    bm = bmesh.new()
    bm.from_mesh(skin.data)
    for kind in ("shirt", "shorts"):
        keep, planes = garment(kind, 0.022)
        cut(bm, lambda c, w, k=keep: not k(c, w), planes)
    cut(bm, lambda c, w: w > 0.5 or c.z > 1.30 or c.z < 0.56, [])          # dưới vải tuyệt đối không còn da
    bm.to_mesh(skin.data)
    bm.free()
    eyes(arm)
    parts = {"spine": ["vertebral column", "sacrum", "right hip bone", "left hip bone"]}
    for q, side in (("R", "right"), ("L", "left")):
        parts |= {f"thigh{q}": [f"{side} femur", f"{side} patella"], f"shin{q}": [f"{side} tibia", f"{side} fibula"], f"foot{q}": [f"{side} foot"],
                  f"arm{q}": [f"{side} humerus"], f"fore{q}": [f"{side} radius", f"{side} ulna"]}
    for bone, names in parts.items():
        bind(tag(A.load(names, bone_mat, name=f"bone_{bone}")), arm, lambda _c, b=bone: {b: 1.0})
    bind(tag(A.load("rib cage", R.ghost("ribs", (0.85, 0.74, 0.58), 0.20, 1.8), name="bone_ribs")), arm, lambda _c: {"chest": 1.0})
    bind(tag(A.load("brain", brain_mat, name="brain")), arm, lambda _c: {"head": 1.0})
    return [ob for ob in bpy.data.objects if ob.type in ("ARMATURE", "MESH", "CURVES")]


# ---------------------------------------------------------------- tư thế
def _frame(d, f):
    d = d.normalized()
    f = (f - d * f.dot(d)).normalized()
    return Matrix((d, f, d.cross(f))).transposed()


def turn(arm, bone, head, d, f, frame=None):
    """Đặt xương hướng theo `d`, mặt trước quay về `f`, gốc tại `head`."""
    a, b = next((J[x], J[y]) for n, x, y, _p in BONES if n == bone)
    m = _frame(Vector(d), Vector(f)) @ _frame(b - a, FRONT if abs((b - a).normalized().dot(FRONT)) < 0.9 else Vector((0, 0, 1))).transposed()
    pb = arm.pose.bones[bone]
    pb.matrix = Matrix.Translation(head) @ m.to_4x4() @ Matrix.Translation(-a) @ arm.data.bones[bone].matrix_local
    bpy.context.view_layer.update()
    if frame is not None:
        pb.rotation_mode = "QUATERNION"
        pb.keyframe_insert("rotation_quaternion", frame=frame)
        pb.keyframe_insert("location", frame=frame)
    return Vector(head) + m @ (b - a)


def leg(arm, q, thigh, shin, foot, frame=None):
    """Chân gập theo hướng đùi và cẳng cho trước; mặt trước gối tự suy ra từ mặt phẳng gập nên không bao giờ vặn ngược."""
    d, s = Vector(thigh).normalized(), Vector(shin).normalized()
    knee = turn(arm, f"thigh{q}", J[f"hip{q}"], d, -(s - d * s.dot(d)), frame)
    ank = turn(arm, f"shin{q}", knee, s, d - s * d.dot(s), frame)
    toe = turn(arm, f"foot{q}", ank, foot, -s, frame)
    return {"knee": knee, "ankle": ank, "toe": toe}


def reach(arm, q, upper, fore, frame=None):
    el = turn(arm, f"arm{q}", J[f"sh{q}"], upper, FRONT, frame)
    inward = Vector((1 if q == "R" else -1, 0, 0))
    wr = turn(arm, f"fore{q}", el, fore, inward, frame)
    turn(arm, f"hand{q}", wr, Vector((fore[0], -0.92, -0.30)), Vector((0, 0, -1)), frame)
    return {"elbow": el, "wrist": wr}


SEAT = J["hipR"].z - (J["kneeR"].z - LO)                                        # cao độ sàn khi ngồi: cẳng chân trụ đứng thẳng


def _mix(keys, k):
    """Nội suy hướng qua các tư thế mốc (0 … n−1), đi vòng qua tư thế giữa thay vì xuyên qua chân kia."""
    k = min(max(k, 0.0), len(keys) - 1.0)
    i = min(int(k), len(keys) - 2)
    p = [Vector(keys[max(0, min(len(keys) - 1, i + j))]) for j in (-1, 0, 1, 2)]
    u = k - i
    return (p[1] * 2 + (p[2] - p[0]) * u + (p[0] * 2 - p[1] * 5 + p[2] * 4 - p[3]) * u * u + (p[1] * 3 - p[0] - p[2] * 3 + p[3]) * u ** 3) * 0.5


def sit(arm, cross=0.0, sway=0.0, frame=None):
    """Người ngồi trên sofa, hai tay chống nhẹ xuống đệm. cross: 0 = hai chân chạm sàn, 1 = chân phải đang nhấc, 2 = đã vắt qua gối trái."""
    left = leg(arm, "L", _mix([(0.04, -1, 0.0), (-0.06, -1, 0.0), (-0.18, -0.98, 0.0)], cross), (0.03, 0.02, -1), (0.12, -0.92, -0.38), frame)
    sh = _mix([(-0.02, 0.03, -1), (0.10, -0.50, -0.86), (0.17, -0.22, -0.96)], cross)
    c, s = math.cos(sway), math.sin(sway)
    right = leg(arm, "R", _mix([(-0.04, -1, 0.0), (0.16, -0.85, 0.52), (0.43, -0.83, 0.36)], cross), (sh.x, sh.y * c + sh.z * s, sh.z * c - sh.y * s),
                _mix([(-0.12, -0.92, -0.38), (0.10, -0.86, -0.42), (0.20, -0.72, -0.66)], cross) + Vector((0, s, 0)), frame)
    for q, x in (("R", -1), ("L", 1)):
        reach(arm, q, (x * 0.30, 0.16, -0.94), (x * 0.12, -0.42, -0.90), frame)
    return {"L": left, "R": right}
