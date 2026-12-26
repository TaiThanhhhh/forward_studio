"""D-051 — lưới giải phẫu thật (BodyParts3D, CC BY 4.0) cho clip cận cảnh. Chạy bên trong Blender.

Toạ độ gốc: mm, x = trái/phải, −y = phía trước, z = lên; ở đây đổi sang mét. Bên phải cơ thể có x âm."""
import os
from functools import lru_cache

import bmesh
import bpy

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "lib", "3d", "bodyparts3d")
CREDIT = "BodyParts3D, © The Database Center for Life Science licensed under CC Attribution 4.0 International"


@lru_cache(maxsize=1)
def _table():
    out = {}
    for fn in ("partof_element_parts.txt", "isa_element_parts.txt"):
        with open(os.path.join(BASE, fn), encoding="utf-8") as fh:
            for line in fh.read().splitlines()[1:]:
                _cid, name, el = line.split("\t")[:3]
                out.setdefault(name.strip(), set()).add(el.strip())
    return out


def ids(*names):
    t, out = _table(), []
    for n in names:
        if n not in t:
            raise KeyError(f"BodyParts3D không có '{n}'")
        out += [e for e in sorted(t[n]) if e not in out]
    return out


def names_like(*words):
    return sorted(n for n in _table() if all(w in n for w in words))


def load(names, mat=None, *, join=True, name=None):
    """Nạp mọi mảnh thuộc các tên giải phẫu → một vật (join) hoặc danh sách vật, đơn vị mét."""
    obs = []
    for el in ids(*([names] if isinstance(names, str) else names)):
        bpy.ops.object.select_all(action="DESELECT")
        bpy.ops.wm.obj_import(filepath=os.path.join(BASE, "obj", f"{el}.obj"), forward_axis="Y", up_axis="Z", global_scale=0.001)
        for ob in bpy.context.selected_objects:
            bpy.context.view_layer.objects.active = ob
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            ob.data.materials.clear()
            if mat:
                ob.data.materials.append(mat)
            ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
            obs.append(ob)
    if join and len(obs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for ob in obs:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
        obs = [obs[0]]
    if name:
        obs[0].name = name
    return obs[0] if join else obs


def keep(ob, test):
    """Chỉ giữ phần lưới có đỉnh thoả test(co) — cắt lấy đúng một đoạn chi."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not test(v.co)], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob


def weld(ob, dist=0.0004, outward=False):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=dist)
    if outward:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.update()
    return ob


def largest(ob):
    """Chỉ giữ mảng liền lớn nhất của lưới."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    left, best = set(bm.verts), set()
    while left:
        island, stack = set(), [next(iter(left))]
        while stack:
            v = stack.pop()
            if v not in island:
                island.add(v)
                stack += [w for e in v.link_edges if (w := e.other_vert(v)) not in island]
        left -= island
        best = max(best, island, key=len)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in best], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def outer(ob):
    """Bỏ vỏ trong của da (BodyParts3D cho da hai lớp cách nhau 2 mm): từ mỗi đỉnh bắn tia ra nửa cầu phía ngoài, không tia nào thoát = vỏ trong."""
    import math  # noqa: PLC0415

    from mathutils import Vector  # noqa: PLC0415
    from mathutils.bvhtree import BVHTree  # noqa: PLC0415
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    ds = [Vector((math.cos(a) * r, math.sin(a) * r, z)) for z, n in ((0.9, 3), (0.45, 6), (0.0, 8), (-0.45, 6), (-0.9, 3)) for r in (math.sqrt(1 - z * z),)
          for a in (math.tau * k / n for k in range(n))]
    dead = []
    for v in bm.verts:
        o = v.co + v.normal * 0.0004
        if all(tree.ray_cast(o, d)[0] for d in sorted((d for d in ds if d.dot(v.normal) > 0.05), key=lambda d: -d.dot(v.normal))):
            dead.append(v)
    bmesh.ops.delete(bm, geom=dead, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return ob
