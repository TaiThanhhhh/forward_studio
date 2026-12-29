"""D-057 — phim "thói quen": hàm dùng chung và hai con vật (chó Biscuit, chuột). Dùng qua habit.py.

Con vật dựng từ khối bo hàn liền, có xương, chân tự giải khớp, lông là dải lưới bám theo xương (lớp Beast)."""
import math
from functools import lru_cache

import act
import bpy
import moves
import numpy as np
import props as Q
import rig as R
import wardrobe
from mathutils import Matrix, Quaternion, Vector
from props import col, Kit

F, J, FPS, TAU = wardrobe.F, wardrobe.J, 30, math.tau
SOCK = {"build": "woman", "hairdo": "bun", "hair": "#3b2316", "skin": "#d9a585"}
MIA = {**SOCK, "top": "hoodie:#a8492a", "bottom": "joggers:#343a47", "shoes": "socks:#d8cfba"}
MAY = {**SOCK, "top": "tee:#e9e2d0", "bottom": "joggers:#4f6a86", "shoes": "socks:#c96f4a"}
SIZE = 0.95


# ================================================================ dùng chung
def T(S, shot, when=0.0, nth=1):
    """Khung phim của một từ; câu chưa tới (máy dựng chỉ đưa mốc của các câu trước) thì coi như rất xa."""
    return S.f(shot, when, nth) if shot in S.spec["marks"] else 1e6


def st(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


S_curve = st


def ramp(g, a, b):
    return st((g - a) / (b - a))


def feel(name, k=1.0, **more):
    """Nét mặt; há miệng bớt đi một nửa cho tự nhiên ở cỡ cận."""
    m = moves.mood(name, k)
    return {**m, "grin": 0.6 * m["grin"], "jaw": 0.5 * m["jaw"], **more}


def turn(x=0.0, y=0.0, z=0.0):
    return Matrix.Rotation(z, 4, "Z") @ Matrix.Rotation(y, 4, "Y") @ Matrix.Rotation(x, 4, "X")


def basis(at, x, y, z):
    return Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4()


def fist(S, who, q, g):
    """Khung của nắm tay: gốc = tâm vật đang cầm, x = phía ngón cái, z = mu bàn tay, y = dọc bàn tay về cổ tay."""
    b = S.bone(who, f"hand{q}", g)
    m = b.to_3x3()
    d, p = (m @ (J[f"ha{q}"] - J[f"wr{q}"])).normalized(), (m @ F.FRONT).normalized()
    p = (p - d * p.dot(d)).normalized()
    t = d.cross(p) * (1 if q == "R" else -1)
    return basis(b @ J[f"wr{q}"] + d * 0.092 + p * 0.034, t, (-p).cross(t), -p)


def fingers(S, who, q, fn):
    """Đổi độ gập riêng từng ngón sau khi người đã dựng: fn(khung phim) → {0 cái, 1 trỏ, … 4 út: độ gập}."""
    arm, bend = S.people[who].arm, (62, 72, 44)
    for k in range(5):
        if k not in fn(S.film[0]):
            continue
        for i in range(3):
            b = arm.data.bones.get(f"f{k}{i}{q}")
            if not b:
                break
            axis = Vector((0.25, 0, (-1 if q == "R" else 1) * -0.9)) if k == 0 else (b.tail_local - b.head_local).normalized().cross(F.FRONT).normalized()
            pb, ax = arm.pose.bones[b.name], b.matrix_local.to_3x3().inverted() @ axis
            for g, f in zip(S.film, S.frames, strict=True):
                c = fn(g)[k]
                pb.rotation_quaternion = Quaternion(ax, math.radians(c * ((16, 26, 26)[i] if k == 0 else bend[i])))
                pb.keyframe_insert("rotation_quaternion", frame=f)


def cling(S, ob, who, bone, local=None):
    """Gắn vật vào một xương của người: vật dựng ở toạ độ dáng đứng gốc."""
    m = local or Matrix()
    return S.move(ob, lambda g: S.bone(who, bone, g) @ m, scale=True)


def upright(p):
    return Matrix.Translation(p)


def collar(S, who="mia"):
    """Cổ áo thun kem mặc trong hoodie: che khe hở giữa cổ và mũ trùm (gắn vào xương ngực)."""
    m = Q.fabric("undertee", (0.66, 0.60, 0.49), 700)
    top, rows = [(1.402, 0.092), (1.392, 0.100), (1.376, 0.112), (1.362, 0.128), (1.346, 0.150), (1.328, 0.166)], []
    for i, (z, r) in enumerate(top):
        rows.append([])
        for j in range(41):
            a = math.radians(-80 + 4 * j)
            k = 1 - math.cos(a)                                                    # ra hai bên: cổ hẹp hơn, vải dâng cao lên vai
            q = r - (0.030 if i < 3 else 0.012) * k + 0.0012 * math.sin(9 * a + i)
            rows[-1].append((q * math.sin(a), -q * math.cos(a) - 0.004 * k, z + 0.020 * k))
    b = Kit().grid(rows, m).tube(rows[0], 0.0030, m, n=8)
    cling(S, b.ob("undertee"), who, "chest")
    for q in "RL":                                                                 # cổ tay áo thun: che chỗ da bị cắt dưới tay áo hoodie
        a, d = J[f"wr{q}"], (J[f"el{q}"] - J[f"wr{q}"]).normalized()
        way = [(-0.006, 0.0285), (0.000, 0.0315), (0.012, 0.0325), (0.030, 0.0360), (0.055, 0.0430), (0.075, 0.0440)]
        cuff = Kit().tube([a + d * t for t, _r in way], 1.0, m, n=28, res=1, radii=[r for _t, r in way])
        cling(S, cuff.ob(f"undercuff{q}"), who, f"fore{q}")


def lit(name, color, power=3.0):
    """Vật liệu phát sáng có độ sáng đổi theo khung."""
    return col(name, color, glow=power, rough=0.6)


def glowing(S, m, fn):
    S.value(Q.glow(m), "default_value", fn)


def breeze(g, seed=0.0, k=1.0):
    t = g / FPS
    return k * (math.sin(t * 1.9 + seed) + 0.5 * math.sin(t * 3.7 + seed * 2.1) + 0.25 * math.sin(t * 7.1 + seed))


# ================================================================ con vật: khối bo hàn liền, xương, lông
def seg_dist(x, a, b):
    a, b = np.array(a, float), np.array(b, float)
    t = np.clip((x - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)
    return np.linalg.norm(x - a - t[:, None] * (b - a), axis=1)


def furry(name, rough=0.62, glass=False):
    """Màu lấy từ thuộc tính "fur". glass = nhìn xuyên được: phần có thuộc tính "glass" tan thành kính theo nút "fade" (0..1)."""
    def make(n):
        m, nt, p = R._nodes(n)
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "fur"
        nt.links.new(at.outputs["Color"], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = rough
        p.inputs["Specular IOR Level"].default_value = 0.28
        p.inputs["Sheen Weight"].default_value, p.inputs["Sheen Roughness"].default_value = 0.25, 0.4
        if glass:
            see_through(m)
        return m
    return Q.mat(name, make)


def see_through(m, rim=0.55):
    """Thêm đường nhìn xuyên vào vật liệu: thuộc tính "glass" × nút "fade"."""
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    old = out.inputs["Surface"].links[0].from_socket
    at, val, mul, tr, em, lw, pw, shell, mix = (nt.nodes.new(k) for k in ("ShaderNodeAttribute", "ShaderNodeValue", "ShaderNodeMath", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeLayerWeight", "ShaderNodeMath", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    at.attribute_name, val.name, mul.operation, pw.operation, pw.inputs[1].default_value, lw.inputs[0].default_value = "glass", "fade", "MULTIPLY", "POWER", 2.2, 0.35
    val.outputs[0].default_value, em.inputs[0].default_value, em.inputs[1].default_value = 0.0, (0.72, 0.80, 1.0, 1), rim
    for a, b in ((at.outputs["Fac"], mul.inputs[0]), (val.outputs[0], mul.inputs[1]), (lw.outputs["Facing"], pw.inputs[0]), (pw.outputs[0], shell.inputs[0]), (tr.outputs[0], shell.inputs[1]), (em.outputs[0], shell.inputs[2]), (mul.outputs[0], mix.inputs[0]), (old, mix.inputs[1]), (shell.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs["Surface"])):
        nt.links.new(a, b)
    return m


class Beast:
    """Con vật bốn chân. kind = bảng khớp, khối, lông (DOG, RAT). pose(khung phim) → dict chỗ của hông, ngực, đầu, bốn bàn chân (xem REST). root(khung) → Matrix."""

    def __init__(self, S, name, kind, pose, root):
        self.S, self.name, self.k, self.pose, self.root = S, name, kind, lru_cache(None)(pose), root
        self.J = {k: Vector(v) for k, v in kind["joints"].items()}
        for k in [k for k in self.J if k[0] in "fh" and len(k) == 2]:
            v = self.J.pop(k)
            self.J[k + "R"], self.J[k + "L"] = Vector((-v.x, v.y, v.z)), v
        j = self.J
        self.B = {"pelvis": ("H", "L"), "loin": ("L", "C"), "chest": ("C", "N"), "neck": ("N", "A"), "head": ("A", "M"), "t0": ("T0", "T1"), "t1": ("T1", "T2"), "t2": ("T2", "T3")}
        for q in "RL":
            self.B |= {f"fu{q}": (f"fS{q}", f"fE{q}"), f"fl{q}": (f"fE{q}", f"fW{q}"), f"fp{q}": (f"fW{q}", f"fP{q}"),
                       f"hu{q}": (f"hS{q}", f"hK{q}"), f"hl{q}": (f"hK{q}", f"hH{q}"), f"hm{q}": (f"hH{q}", f"hF{q}"), f"hp{q}": (f"hF{q}", f"hP{q}")}
        self.L = {b: (j[c] - j[a]).length for b, (a, c) in self.B.items()}
        self.solve = lru_cache(None)(self._solve)

    # ---------------------------------------------------------------- tư thế
    def _solve(self, g):
        p, j, D = self.pose(int(round(g))), self.J, {}
        eul = lambda v: turn(*(math.radians(a) for a in v)).to_3x3()

        def rigid(at, m, joint):
            return Matrix.Translation(Vector(at)) @ m.to_4x4() @ Matrix.Translation(-j[joint])

        def stick(bone, a, d, front, rest_front):
            r0, r1 = (j[k] for k in self.B[bone])
            D[bone] = Matrix.Translation(a) @ (F._frame(d, front) @ F._frame(r1 - r0, Vector(rest_front)).transposed()).to_4x4() @ Matrix.Translation(-r0)
        D["pelvis"], D["chest"] = rigid(p["H"], eul(p["hr"]), "H"), rigid(p["C"], eul(p["cr"]), "C")
        q = D["pelvis"].to_quaternion().slerp(D["chest"].to_quaternion(), 0.5)
        D["loin"] = Matrix.Translation((D["pelvis"] @ ((j["L"] + j["C"]) / 2) + D["chest"] @ ((j["L"] + j["C"]) / 2)) / 2) @ q.to_matrix().to_4x4() @ Matrix.Translation(-(j["L"] + j["C"]) / 2)
        n = D["chest"] @ j["N"]
        A = n + (Vector(p["A"]) - n).normalized() * self.L["neck"]
        up = D["chest"].to_3x3() @ Vector((0, 0, 1))
        stick("neck", n, A - n, up, (0, 0, 1))
        hd = Vector(p["hd"])
        roll = Matrix.Rotation(math.radians(float(np.ravel(p.get("roll", 0))[0])), 3, hd.normalized())
        stick("head", A, hd, roll @ Vector((0, 0.001, 1)), (0, 0, 1))
        base, prev = D["pelvis"], D["pelvis"].to_3x3()
        at = base @ j["T0"]
        for i, up_ in enumerate(p["tail"]):
            prev = prev @ eul((up_, 0, p["wag"][0]))
            r0 = j[self.B[f"t{i}"][0]]
            D[f"t{i}"] = Matrix.Translation(at) @ prev.to_4x4() @ Matrix.Translation(-r0)
            at = D[f"t{i}"] @ j[self.B[f"t{i}"][1]]
        for q in "RL":
            x = -1 if q == "R" else 1
            s, w = D["chest"] @ j[f"fS{q}"], Vector(p[f"W{q}"])
            pole = Vector(p.get(f"eb{q}", p.get("eb", (0.25, 1.0, -0.2))))
            pole.x *= x
            e = act.two_bone(s, w, self.L[f"fu{q}"], self.L[f"fl{q}"], pole)
            w = e + (w - e).normalized() * self.L[f"fl{q}"]
            stick(f"fu{q}", s, e - s, Vector((0, -1, 0.001)), (0, -1, 0))
            stick(f"fl{q}", e, w - e, Vector((0, -1, 0.001)) if abs((w - e).normalized().y) < 0.9 else Vector((0, 0, 1)), (0, -1, 0))
            stick(f"fp{q}", w, Vector(p.get(f"P{q}", (0, -1, -0.75))), Vector((0, 0, 1)), (0, 0, 1))
            hp, ft, v = D["pelvis"] @ j[f"hS{q}"], Vector(p[f"F{q}"]), Vector(p.get(f"hm{q}", p.get("hm", j[f"hH{q}"] - j[f"hF{q}"]))).normalized()
            hk = ft + v * self.L[f"hm{q}"]
            pole = Vector(p.get("kn", (0.15, -1.0, 0.25)))
            pole.x *= x
            kn = act.two_bone(hp, hk, self.L[f"hu{q}"], self.L[f"hl{q}"], pole)
            stick(f"hu{q}", hp, kn - hp, Vector((x * 0.1, -1, 0.3)), (0, -1, 0))
            stick(f"hl{q}", kn, hk - kn, Vector((0, -1, 0.3)), (0, -1, 0))
            stick(f"hm{q}", hk, ft - hk, Vector((0, -1, 0.02)), (0, -1, 0))
            stick(f"hp{q}", ft, Vector(p.get(f"Q{q}", (0, -1, -0.10))), Vector((0, 0, 1)), (0, 0, 1))
        return D

    def at(self, bone, g):
        return self.root(g) @ self.solve(int(round(g)))[bone]

    def spot(self, joint, g, bone=None):
        bone = bone or next(b for b, (a, c) in self.B.items() if joint in (a, c))
        return self.at(bone, g) @ self.J[joint]

    # ---------------------------------------------------------------- lưới, xương, lông
    def weights(self, x):
        names, d = list(self.B), []
        for b in names:
            a, c = self.B[b]
            r = self.k["girth"].get(b[:2] if b[:2] in self.k["girth"] else b, 0.1)
            q = np.maximum(seg_dist(x, self.J[a], self.J[c]) / r, 0.05)
            if b[-1] in "RL":
                q = q + np.clip(-(x[:, 0] if b[-1] == "L" else -x[:, 0]) / r + 0.10, 0, None) * 6
            d.append(q)
        w = 1.0 / np.array(d).T ** 6
        keep = np.sort(w, 1)[:, -4][:, None]
        w = np.where(w >= keep, w, 0)
        return names, w / w.sum(1, keepdims=True)

    def group(self, ob, names, w):
        for i, b in enumerate(names):
            vg, q = ob.vertex_groups.new(name=b), np.round(w[:, i] * 24).astype(int)
            for s in range(1, 25):
                hit = np.nonzero(q == s)[0]
                if len(hit):
                    vg.add(hit.tolist(), s / 24, "REPLACE")
        m = ob.modifiers.new("arm", "ARMATURE")
        m.object, ob.parent = self.arm, self.arm
        return ob

    def build(self):
        S, k = self.S, self.k
        data = bpy.data.armatures.new(f"{self.name}_rig")
        self.arm = Q.put(f"{self.name}_rig", data)
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        for b, (a, c) in self.B.items():
            e = data.edit_bones.new(b)
            e.head, e.tail = self.J[a], self.J[c]
        bpy.ops.object.mode_set(mode="OBJECT")
        kit, skin = Kit(), furry(f"{self.name}_skin", 0.75, bool(k.get("glass")))
        for s in k["solids"]:
            for x in (1, -1) if s[-1] == "both" else (1,):
                if s[0] == "e":
                    _t, c, r, rot = s[:4]
                    kit.ball((0, 0, 0), 1.0, skin, 20, mx=Matrix.Translation((c[0] * x, c[1], c[2])) @ turn(rot[0], rot[1] * x, rot[2] * x) @ Matrix.Diagonal((*r, 1)))
                else:
                    pts = [(p[0] * x, p[1], p[2]) for p in s[1]]
                    kit.tube(pts, 1.0, skin, n=14, radii=s[2], res=4)
                    for p, r in ((pts[0], s[2][0]), (pts[-1], s[2][-1])):
                        kit.ball(p, r, skin, 14)
        raw = kit.ob(f"{self.name}_raw")
        m = raw.modifiers.new("v", "REMESH")
        m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", k["voxel"], True
        m = raw.modifiers.new("s", "SMOOTH")
        m.factor, m.iterations = 0.5, k.get("smooth", 9)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(raw.evaluated_get(dg))
        bpy.data.objects.remove(raw)
        n = len(me.vertices)
        co, no = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
        me.vertices.foreach_get("co", co)
        me.vertices.foreach_get("normal", no)
        co, no = co.reshape(-1, 3).astype(float), no.reshape(-1, 3).astype(float)
        me.materials.clear()
        me.materials.append(skin)
        me.attributes.new("fur", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[k["color"](co) * k.get("under", 0.7), np.ones(n)].astype(np.float32).ravel())
        if k.get("glass"):
            me.attributes.new("glass", "FLOAT", "POINT").data.foreach_set("value", k["glass"](co).astype(np.float32))
        self.skin = self.group(Q.put(f"{self.name}_body", me), *self.weights(co))
        me.calc_loop_triangles()
        tri = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", tri)
        self._fur(co, no, tri.reshape(-1, 3))
        for b in self.B:
            pb, bone = self.arm.pose.bones[b], data.bones[b]
            pb.rotation_mode = "QUATERNION"
            R.bake(self.arm, f'pose.bones["{b}"].', [bone.matrix_local.inverted() @ self.solve(int(round(g)))[b] @ bone.matrix_local for g in S.film], S.frames, scale=False)
        S.move(self.arm, self.root, scale=True)
        return self

    def _fur(self, co, no, tri):
        k, rnd = self.k, np.random.default_rng(5)
        a, b, c = (co[tri[:, i]] for i in range(3))
        area = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        pick = rnd.choice(len(tri), int(k["hairs"] * 1.0), p=area / area.sum())
        u, v = rnd.random(len(pick)), rnd.random(len(pick))
        flip = u + v > 1
        u, v = np.where(flip, 1 - u, u), np.where(flip, 1 - v, v)
        x = a[pick] + (b - a)[pick] * u[:, None] + (c - a)[pick] * v[:, None]
        nr = no[tri[pick, 0]] * (1 - u - v)[:, None] + no[tri[pick, 1]] * u[:, None] + no[tri[pick, 2]] * v[:, None]
        nr /= np.linalg.norm(nr, axis=1, keepdims=True)
        ln = k["length"](x) * rnd.uniform(0.65, 1.25, len(x))
        keep = ln > 1e-4
        x, nr, ln = x[keep], nr[keep], ln[keep]
        m = len(x)
        fl = k["flow"](x)
        fl = fl - nr * (fl * nr).sum(1, keepdims=True)
        fl /= np.maximum(np.linalg.norm(fl, axis=1, keepdims=True), 1e-6)
        side = np.cross(nr, fl)
        d = fl + nr * k["lift"] + side * rnd.normal(0, 0.22, m)[:, None]
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        w = side * np.cos(q := rnd.uniform(-0.9, 0.9, m))[:, None] + np.cross(d, side) * np.sin(q)[:, None]
        w = w * np.where((np.cross(w, d) * nr).sum(1) < 0, -1.0, 1.0)[:, None]        # mọi sợi ngửa mặt ra ngoài: không sợi nào đen
        w = w * (k["width"] * rnd.uniform(0.7, 1.2, m))[:, None]
        mid = x + d * (ln * 0.5)[:, None]
        d2 = d - nr * (0.55 * k["lift"]) + np.array([0, 0, -0.10])
        d2 /= np.linalg.norm(d2, axis=1, keepdims=True)
        tip = mid + d2 * (ln * 0.5)[:, None]
        x0 = x - nr * k["width"]
        co_ = np.stack([x0 - w, x0 + w, mid + w * 0.8, mid - w * 0.8, tip], 1).reshape(-1, 3)
        i = np.arange(m) * 5
        loops = np.stack([i, i + 1, i + 2, i + 3, i + 3, i + 2, i + 4], 1).ravel()
        me = bpy.data.meshes.new(f"{self.name}_fur")
        me.vertices.add(m * 5)
        me.vertices.foreach_set("co", co_.astype(np.float32).ravel())
        me.loops.add(m * 7)
        me.loops.foreach_set("vertex_index", loops)
        me.polygons.add(m * 2)
        me.polygons.foreach_set("loop_start", np.stack([i // 5 * 7, i // 5 * 7 + 4], 1).ravel())
        me.polygons.foreach_set("use_smooth", np.ones(m * 2, bool))
        me.update(calc_edges=True)
        c = k["color"](x) * rnd.uniform(0.72, 1.28, m)[:, None]
        c5 = np.repeat(c[:, None], 5, 1) * np.array([0.55, 0.55, 0.95, 0.95, 1.25])[None, :, None]
        me.attributes.new("fur", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[c5.reshape(-1, 3), np.ones(m * 5)].astype(np.float32).ravel())
        me.normals_split_custom_set_from_vertices(np.repeat(nr * 0.85 + d * 0.15, 5, 0).tolist())
        if k.get("glass"):
            me.attributes.new("glass", "FLOAT", "POINT").data.foreach_set("value", np.repeat(np.minimum(1.0, k["glass"](x) * 1.0), 5).astype(np.float32))
        me.materials.append(furry(f"{self.name}_fur", 0.62, bool(k.get("glass"))))
        names, w_ = self.weights(x)
        self.fur = self.group(Q.put(f"{self.name}_fur", me), names, np.repeat(w_, 5, 0))

    def fade(self, fn):
        """Đầu tan thành kính theo fn(khung) 0..1."""
        for ob in (self.skin, self.fur):
            self.S.value(ob.data.materials[0].node_tree.nodes["fade"].outputs[0], "default_value", fn)

    def wear(self, ob, bone="head", local=None):
        """Gắn một vật cứng (mắt, mũi) theo xương; vật dựng trong toạ độ dáng đứng. local(g) → Matrix thêm vào."""
        return self.S.move(ob, lambda g: self.at(bone, g) @ (local(g) if local else Matrix.Identity(4)), scale=True)


def _mix(x, a, b):
    return np.array(a)[None] * (1 - x[:, None]) + np.array(b)[None] * x[:, None]


def _stp(v, a, b):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- chó già Biscuit, vai cao 52 cm
def dog_color(p):
    x, y, z = p.T
    c = _mix(_stp(z, 0.40, 0.56) * _stp(y, -0.36, -0.20), (0.50, 0.290, 0.125), (0.27, 0.130, 0.048))
    pale = np.maximum(_stp(-z, -0.40, -0.31) * (y > -0.36), _stp(-y, 0.18, 0.28) * _stp(-z, -0.60, -0.48) * (z > 0.30))
    c = c * (1 - pale[:, None]) + np.array((0.64, 0.47, 0.29)) * pale[:, None]
    grey = np.clip(_stp(-y, 0.435, 0.485) * _stp(-z, -0.715, -0.672) + 0.75 * _stp(-y, 0.505, 0.53) + 0.55 * np.exp(-(((np.abs(x) - 0.03) / 0.018) ** 2 + ((z - 0.728) / 0.012) ** 2)) * (y < -0.42), 0, 1)
    c = c * (1 - grey[:, None]) + np.array((0.62, 0.575, 0.51)) * grey[:, None]
    ear = _stp(np.abs(x), 0.056, 0.066) * (y < -0.33) * (z > 0.60)
    return c * (1 - 0.62 * ear[:, None])


def dog_len(p):
    x, y, z = p.T
    n = np.interp(-y, [-0.5, -0.3, 0.0, 0.20, 0.30, 0.36, 0.40, 0.46, 0.50, 0.56], [0.055, 0.036, 0.036, 0.044, 0.046, 0.034, 0.014, 0.008, 0.005, 0.0035])
    n = np.where((z < 0.36) & (y > -0.36), np.interp(z, [0.0, 0.05, 0.20, 0.36], [0.006, 0.008, 0.012, 0.026]), n)
    eye = np.minimum(1, np.hypot((np.abs(x) - 0.031) / 0.012, (z - 0.704) / 0.010)) * (y < -0.45) + (y >= -0.45)
    nose = 1 - (y < -0.548) * (z > 0.652)
    return n * np.where(eye < 0.95, 0.15, 1) * nose


def dog_flow(p):
    x, y, z = p.T
    f = np.c_[x * 0.6, np.ones(len(p)), -0.35 * np.ones(len(p))]
    f[(z < 0.38) & (y > -0.36)] = (0, 0.25, -1)
    h = y < -0.36
    f[h] = np.c_[x[h] * 5, np.ones(h.sum()), (z[h] - 0.67) * 4 - 0.10]
    e = h & (np.abs(x) > 0.058)
    f[e] = (0, 0.15, -1)
    return f


DOG = {
    "joints": {"H": (0, 0.24, 0.475), "L": (0, 0.09, 0.485), "C": (0, -0.08, 0.455), "N": (0, -0.225, 0.50), "A": (0, -0.365, 0.672), "M": (0, -0.55, 0.660), "T0": (0, 0.325, 0.495), "T1": (0, 0.42, 0.435), "T2": (0, 0.49, 0.36), "T3": (0, 0.54, 0.285),
               "fS": (0.075, -0.205, 0.40), "fE": (0.088, -0.150, 0.265), "fW": (0.082, -0.178, 0.078), "fP": (0.082, -0.245, 0.024), "hS": (0.066, 0.245, 0.43), "hK": (0.092, 0.150, 0.285), "hH": (0.084, 0.315, 0.150), "hF": (0.084, 0.275, 0.034), "hP": (0.084, 0.205, 0.022)},
    "girth": {"pelvis": 0.11, "loin": 0.10, "chest": 0.13, "neck": 0.075, "head": 0.072, "t0": 0.03, "t1": 0.03, "t2": 0.03, "fu": 0.048, "fl": 0.032, "fp": 0.032, "hu": 0.065, "hl": 0.036, "hm": 0.028, "hp": 0.032},
    "solids": [
        ("t", [(0, -0.170, 0.480), (0, 0.0, 0.492), (0, 0.15, 0.488), (0, 0.285, 0.478)], [0.088, 0.086, 0.084, 0.086]), ("t", [(0, -0.16, 0.41), (0, 0.02, 0.425), (0, 0.20, 0.445)], [0.098, 0.096, 0.088]),
        ("e", (0, -0.115, 0.440), (0.124, 0.185, 0.146), (0.10, 0, 0)), ("e", (0, 0.085, 0.462), (0.106, 0.190, 0.116), (-0.05, 0, 0)), ("e", (0, 0.245, 0.462), (0.106, 0.115, 0.114), (0, 0, 0)), ("e", (0, -0.235, 0.440), (0.090, 0.078, 0.110), (0.3, 0, 0)),
        ("t", [(0, -0.205, 0.490), (0, -0.290, 0.575), (0, -0.375, 0.668)], [0.108, 0.095, 0.074]), ("e", (0, -0.398, 0.700), (0.066, 0.078, 0.056), (0.15, 0, 0)), ("e", (0.034, -0.425, 0.676), (0.032, 0.046, 0.034), (0, 0, 0), "both"),
        ("e", (0, -0.500, 0.672), (0.033, 0.066, 0.027), (0.10, 0, 0)), ("e", (0.012, -0.522, 0.660), (0.021, 0.036, 0.021), (0, 0, 0), "both"), ("e", (0, -0.480, 0.640), (0.024, 0.062, 0.014), (0.10, 0, 0)), ("e", (0.026, -0.448, 0.722), (0.018, 0.018, 0.012), (0.3, 0, 0), "both"),
        ("e", (0.069, -0.392, 0.690), (0.0075, 0.034, 0.052), (0.12, 0.16, 0.10), "both"), ("e", (0.058, -0.388, 0.734), (0.016, 0.026, 0.012), (0, 0.5, 0), "both"),
        ("t", [(0.062, -0.205, 0.420), (0.078, -0.175, 0.330), (0.088, -0.150, 0.262)], [0.058, 0.050, 0.036], "both"), ("t", [(0.088, -0.150, 0.262), (0.086, -0.162, 0.170), (0.082, -0.178, 0.075)], [0.035, 0.027, 0.0235], "both"),
        ("t", [(0.082, -0.180, 0.078), (0.082, -0.196, 0.040)], [0.024, 0.026], "both"), ("e", (0.082, -0.218, 0.024), (0.031, 0.040, 0.021), (0, 0, 0), "both"),
        ("e", (0.070, 0.225, 0.390), (0.050, 0.085, 0.100), (0.45, 0, 0), "both"), ("t", [(0.084, 0.175, 0.330), (0.092, 0.160, 0.285), (0.088, 0.240, 0.215), (0.084, 0.312, 0.152)], [0.052, 0.044, 0.030, 0.021], "both"),
        ("t", [(0.084, 0.316, 0.156), (0.084, 0.296, 0.090), (0.084, 0.275, 0.034)], [0.020, 0.019, 0.022], "both"), ("e", (0.084, 0.243, 0.022), (0.029, 0.041, 0.020), (0, 0, 0), "both"),
        *[("e", (0.082 + dx, -0.250, 0.017), (0.0085, 0.014, 0.012), (0, 0, 0), "both") for dx in (-0.022, -0.008, 0.008, 0.022)], *[("e", (0.084 + dx, 0.208, 0.016), (0.008, 0.014, 0.011), (0, 0, 0), "both") for dx in (-0.021, -0.007, 0.007, 0.021)],
        ("t", [(0, 0.310, 0.500), (0, 0.42, 0.435), (0, 0.49, 0.36), (0, 0.54, 0.285)], [0.030, 0.021, 0.016, 0.008])],
    "voxel": 0.0048, "smooth": 14, "hairs": 170000, "width": 0.00046, "lift": 0.34, "color": dog_color, "length": dog_len, "flow": dog_flow, "under": 0.55}

LIE = {"H": (0.03, 0.245, 0.135), "hr": (0, 9, 0), "C": (0.0, -0.08, 0.158), "cr": (-4, 0, 0), "A": (0, -0.345, 0.270), "hd": (0, -1, -0.10), "roll": 0, "tail": (-18, 60, 10), "wag": [14], "WR": (-0.085, -0.468, 0.034), "WL": (0.095, -0.440, 0.034), "PR": (0.05, -1, -0.16), "PL": (-0.05, -1, -0.16),
       "eb": (0.9, 0.5, -0.8), "FR": (-0.165, 0.165, 0.030), "FL": (0.175, 0.120, 0.030), "hm": (0.0, 1.0, 0.10), "kn": (0.6, -0.6, 0.6), "QR": (0, -1, -0.05), "QL": (0, -1, -0.05)}
SIT = {"H": (0, 0.24, 0.130), "hr": (-42, 0, 0), "C": (0, 0.010, 0.330), "cr": (-38, 0, 0), "A": (0, -0.215, 0.600), "hd": (0, -1, -0.10), "roll": 0, "tail": (14, 70, 14), "wag": [10], "WR": (-0.075, -0.155, 0.078), "WL": (0.075, -0.155, 0.078), "PR": (0, -1, -0.75), "PL": (0, -1, -0.75),
       "eb": (0.2, 1, 0), "FR": (-0.125, 0.10, 0.030), "FL": (0.125, 0.10, 0.030), "hm": (0.0, 1.0, 0.22), "kn": (0.35, -1.0, 0.8), "QR": (0, -1, -0.05), "QL": (0, -1, -0.05)}
STAND = {"H": (0, 0.24, 0.470), "hr": (0, 0, 0), "C": (0, -0.08, 0.450), "cr": (0, 0, 0), "A": (0, -0.365, 0.665), "hd": (0, -1, -0.08), "roll": 0, "tail": (6, 6, 6), "wag": [0], "WR": (-0.082, -0.178, 0.078), "WL": (0.082, -0.178, 0.078), "PR": (0, -1, -0.75), "PL": (0, -1, -0.75),
         "eb": (0.2, 1, 0), "FR": (-0.084, 0.275, 0.034), "FL": (0.084, 0.275, 0.034), "hm": (0, 0.04, 0.116), "kn": (0.15, -1, 0.25), "QR": (0, -1, -0.10), "QL": (0, -1, -0.10)}
BOW = {**STAND, "H": (0, 0.285, 0.455), "hr": (24, 0, 0), "C": (0, -0.020, 0.262), "cr": (17, 0, 0), "A": (0, -0.300, 0.365), "hd": (0, -1, 0.18), "tail": (48, 25, 10), "WR": (-0.095, -0.500, 0.036), "WL": (0.095, -0.480, 0.036), "PR": (0, -1, -0.16), "PL": (0, -1, -0.16), "eb": (0.6, 0.6, -0.7), "hm": (0, 0.10, 0.116)}


def dog(S, at, yaw, rows, watch=None, wag=0.0, name="dog", calm=1.0, size=1.0):
    """rows = [(khung, tư thế)]. watch(g) → điểm thế giới con chó nhìn theo (đầu xoay một phần, mắt theo hết)."""
    put = moves.place(at, yaw, size)
    inv, path = put.inverted(), moves.through([(f, {k: v for k, v in p.items()}) for f, p in rows])

    def pose(g):
        p = {k: list(v) for k, v in path(g).items()}
        t = g / FPS
        br = math.sin(t * TAU / 2.9)
        p["C"][2] += 0.0035 * br * calm
        p["cr"][0] += 0.9 * br * calm
        p["H"][2] += 0.0015 * br
        if watch:
            a, w = Vector(p["A"]), inv @ Vector(watch(g))
            v = (w - a).normalized()
            hd = Vector(p["hd"]).normalized().lerp(v, 0.62)
            p["hd"] = hd + Vector((0.010 * math.sin(t * 1.3), 0, 0.012 * math.sin(t * 1.9 + 1)))
        p["wag"] = [p["wag"][0] + wag * math.sin(t * TAU * 2.6)]
        return p
    b = Beast(S, name, DOG, pose, lambda _g: put)
    b.inv, b.watch = inv, watch
    S.track(name, lambda g: b.at("head", g) @ Vector((0, -0.47, 0.69)))
    S.track(f"{name}_nose", lambda g: b.spot("M", g, "head"))
    return b


def dog_face(b, happy=0.0):
    """Mắt nâu ướt có mí, mũi đen bóng, đường miệng, ria."""
    n = b.name
    b.build()
    wet, blk, rim = col("dog_eye", (0.045, 0.018, 0.007), rough=0.05, coat=1.0), R.solid(f"{n}_nose_m", (0.012, 0.010, 0.010), rough=0.34, coat=0.5, noise=0.35, scale=900), col("dog_rim", (0.016, 0.011, 0.009), rough=0.45)
    pup, lid, seen = col("dog_pupil", (0.002, 0.002, 0.002), rough=0.05, coat=1.0), furry(f"{n}_lid"), col("dog_white", (0.55, 0.50, 0.45), rough=0.2, coat=0.6)
    blink = [f for f in range(0, 2000, 1) if f % 97 in (11, 12, 13, 14)]
    shut = {f: (0.5, 1.0, 1.0, 0.5)[f % 97 - 11] for f in blink}
    for x in (-1, 1):
        c, r = Vector((x * 0.0315, -0.4600, 0.7035)), 0.0118
        out = Vector((x * 0.42, -0.90, 0.10)).normalized()
        k = Kit().ball((0, 0, 0), r, seen, 20)
        for ang, m, lift in ((0.86, wet, 1.012), (0.40, pup, 1.024)):
            k.grid([[(math.sin(a) * math.cos(t) * r * lift, -math.cos(a) * r * lift, math.sin(a) * math.sin(t) * r * lift) for t in np.linspace(0, TAU, 20)] for a in np.linspace(0.001, ang, 6)], m)
        aim = F._frame(Vector((0, -1, 0)), Vector((0, 0, 1)))

        def look(g, c=c, out=out, aim=aim):
            d = out
            if b.watch:
                v = ((b.at("head", g) @ Matrix.Translation(c)).inverted() @ Vector(b.watch(g))).normalized()
                d = out.lerp(v, 0.55).normalized()
            return Matrix.Translation(c) @ (F._frame(d, Vector((0, 0, 1))) @ aim.transposed()).to_4x4()
        b.wear(k.ob(f"{n}_eye{x}"), local=look)
        for up in (1, -1):                                                         # hai mí: vỏ cầu mỏng, mí trên khép khi chớp
            k = Kit()
            g_ = [[Vector((math.sin(t) * 1.13 * r, -math.cos(t) * math.cos(a) * 1.13 * r, math.sin(a) * 1.13 * r)) for t in np.linspace(-1.5, 1.5, 15)] for a in np.linspace(0.40, 1.7, 8)]
            k.grid(g_, lid).tube(g_[0], 0.0011, rim, n=6)
            ob = k.ob(f"{n}_lid{x}{up}")
            ob.data.attributes.new("fur", "FLOAT_COLOR", "POINT").data.foreach_set("color", [v for _ in ob.data.vertices for v in (0.13, 0.066, 0.028, 1)])
            face = (F._frame(out, Vector((0, 0, 1))) @ aim.transposed()).to_4x4()
            b.wear(ob, local=lambda g, c=c, up=up, face=face: Matrix.Translation(c) @ face @ Matrix.Rotation((-(0.10 + 0.72 * max(shut.get(int(g), 0.0), 0.55 * happy)) if up > 0 else 0.0), 4, "X") @ Matrix.Diagonal((1, 1, 1, 1) if up > 0 else (0.96, 0.955, -1.0, 1)))
    k = Kit().ball((0, -0.5560, 0.6700), 1.0, blk, 24, (0.0185, 0.0130, 0.0125)).ball((0, -0.5530, 0.6585), 1.0, blk, 16, (0.0075, 0.0100, 0.0100))
    for x in (-1, 1):
        k.ball((x * 0.0085, -0.5672, 0.6690), 1.0, col("nostril", (0.001, 0.001, 0.001)), 12, (0.0042, 0.0034, 0.0030))
        k.tube([(0, -0.5600, 0.6510), (x * 0.012, -0.5500, 0.6440), (x * 0.026, -0.5150, 0.6440), (x * 0.036, -0.4700, 0.6500 + 0.012 * happy)], 0.0016, rim, n=6, res=5)
        for i in range(7):
            p = Vector((x * (0.020 + 0.002 * (i % 3)), -0.535 + 0.008 * (i % 4), 0.660 - 0.004 * (i // 3)))
            k.tube([p, p + Vector((x * 0.022, -0.004 + 0.004 * i, 0.002 - 0.003 * (i % 3))), p + Vector((x * 0.046, 0.004 + 0.007 * i, -0.010 - 0.004 * (i % 3)))], 0.00022, col("whisker", (0.6, 0.58, 0.54), rough=0.4), n=4, res=3, radii=[1, 0.8, 0.3])
    b.wear(k.ob(f"{n}_nose"))
    return b
