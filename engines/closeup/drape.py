"""Vải rơi thật (D-064): áo, quần vừa may được thả trên cơ thể bằng bộ mô phỏng vải của Blender một lần, rồi lưu dáng đã rủ.

Vải rộng hơn cơ thể vài phần trăm nên tự gấp nếp ở nách, khuỷu, eo, ống quần, thay cho vỏ căng tròn như bơm hơi. Lúc dựng phim không phải tính lại."""
import anatomy as A
import bpy
import inner
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

#        dư vải, cứng uốn, nặng, khung
CLOTH = {"tee": (0.045, 0.35, 0.28, 34), "longsleeve": (0.05, 0.30, 0.25, 34), "tank_covered": (0.03, 0.35, 0.28, 30), "polo": (0.04, 0.6, 0.3, 32), "shirt": (0.05, 0.7, 0.25, 34), "shirt_rolled": (0.05, 0.7, 0.25, 34),
         "sweater": (0.05, 2.0, 0.40, 34), "hoodie": (0.05, 2.4, 0.45, 34), "coat": (0.04, 2.0, 0.35, 32), "jeans": (0.045, 2.5, 0.45, 34), "trousers": (0.05, 1.0, 0.30, 34), "joggers": (0.055, 1.2, 0.35, 34), "slim": (0.03, 1.2, 0.35, 32), "overshirt": (0.05, 1.6, 0.35, 34), "shorts": (0.05, 0.9, 0.25, 32), "pyjamas": (0.06, 0.4, 0.22, 34)}


def body():
    ob = A.load("skin", None, name="_drape_body")
    A.weld(ob)
    A.outer(ob)
    A.largest(ob)
    return inner.light(ob, 42000)


def drape(ob, name, bottom=False):
    """Thả vải rồi ghi lại toạ độ. Cổ áo, cạp quần giữ nguyên chỗ; mọi điểm vẫn ở ngoài da ít nhất nửa khoảng hở ban đầu."""
    if name not in CLOTH:
        return ob
    slack, bend, mass, frames = CLOTH[name]
    sc, was = bpy.context.scene, (bpy.context.scene.frame_current, bpy.context.scene.gravity[:])
    skin, c0 = body(), inner.co_of(ob)
    cloth = bpy.data.objects.new("_drape", ob.data.copy())
    sc.collection.objects.link(cloth)
    z, up = c0[:, 2], c0[:, 2].max()
    pin = np.clip((z - (up - (0.075 if bottom else 0.060))) / 0.03, 0, 1)
    trim_ = np.zeros(len(c0), bool)                                                # bo cổ, bo tay, túi, dây kéo: may sẵn, không thả
    for p in ob.data.polygons:
        if p.material_index:
            trim_[list(p.vertices)] = True
    if bottom:                                                                     # gấu quần quanh giày: giữ như lúc may, kẻo giày thò qua vải
        pin = np.maximum(pin, np.clip((0.46 - z) / 0.34, 0, 1))
    if trim_.any():
        t = KDTree(int(trim_.sum()))
        for i, p in enumerate(c0[trim_]):
            t.insert(Vector(p), i)
        t.balance()
        pin = np.maximum(pin, np.clip(1 - (np.array([t.find(Vector(p))[2] for p in c0]) - 0.012) / 0.03, 0, 1))
    g = cloth.vertex_groups.new(name="pin")
    for lev in np.unique(np.round(pin * 20)):
        if lev:
            g.add([int(i) for i in np.nonzero(np.round(pin * 20) == lev)[0]], lev / 20, "REPLACE")
    m = skin.modifiers.new("hit", "COLLISION")
    skin.collision.thickness_outer, skin.collision.cloth_friction = 0.003, 12
    m = cloth.modifiers.new("cloth", "CLOTH")
    s = m.settings
    s.quality, s.mass, s.air_damping = 9, mass, 3.0
    s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness = 15, 12, 5, min(bend, 1.2)
    s.shrink_min, s.shrink_max, s.vertex_group_mass = -slack, -slack, "pin"
    m.collision_settings.distance_min, m.collision_settings.collision_quality = 0.003, 3
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    sc.gravity = (0, 0, -9.81)
    for f in range(1, frames + 1):
        sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = cloth.evaluated_get(dg)
    c = np.empty(len(c0) * 3, np.float32)
    ev.data.vertices.foreach_get("co", c)
    c = c.reshape(-1, 3).astype(float)
    tree = BVHTree.FromPolygons([v.co for v in skin.data.vertices], [p.vertices for p in skin.data.polygons])
    arm = np.zeros(len(c0), np.float32)
    if "arm" in ob.data.attributes:
        ob.data.attributes["arm"].data.foreach_get("value", arm)
    hem = np.clip((1.03 - c0[:, 2]) / 0.08, 0, 1) * (arm < 0.5) * (not bottom)     # vạt áo phủ ngoài cạp quần: giữ độ xa ban đầu
    gap = np.zeros(len(c0))
    for i, p in enumerate(c0):
        a = tree.find_nearest(Vector(p))
        gap[i] = (Vector(p) - a[0]).dot(a[1])
    need = np.clip(gap * 0.5, 0.0025, 0.012) * (1 - hem) + np.maximum(gap, 0.022) * hem
    if not bottom:                                                                 # cầu vai: nhún, nghiêng người là da lòi ra nếu áo sát
        high = np.clip((c0[:, 2] - 1.20) / 0.05, 0, 1) * (c0[:, 2] > 1.2)
        need = np.maximum(need, high * np.maximum(gap, 0.007))
    most = np.where(bottom & (c0[:, 2] > 0.84), gap + 0.001, np.where((arm > 0.5) & (not bottom), gap + 0.007, 1.0))     # ống tay không loe
    e = np.array([tuple(q.vertices) for q in ob.data.edges])
    deg = np.maximum(np.bincount(e.ravel(), minlength=len(c)), 1)[:, None]
    out = np.zeros(len(c))
    for turn in range(3):                                                          # đẩy khỏi da rồi xoá răng cưa, lần cuối chỉ đẩy
        for i, p in enumerate(c):
            b = tree.find_nearest(Vector(p))
            d = (Vector(p) - b[0]).dot(b[1])
            if d < need[i]:
                c[i] += np.array(b[1]) * (need[i] - d)
                out[i] = 1
            elif d > most[i]:                                                      # cạp và mông quần nằm trong áo: không phồng ra ngoài vạt
                c[i] += np.array(b[1]) * (most[i] - d)
        for _ in range((6, 3, 0)[turn]):
            t = np.zeros_like(c)
            np.add.at(t, e[:, 0], c[e[:, 1]])
            np.add.at(t, e[:, 1], c[e[:, 0]])
            c = c * 0.5 + t / deg * 0.5
    c = c0 * pin[:, None] + c * (1 - pin[:, None])                                 # bo cổ, bo tay liền với thân áo như lúc may
    far = np.linalg.norm(c - c0, axis=1)
    if not np.isfinite(c).all() or far.max() > 0.16:                               # vải bung: giữ bản may
        print(f"drape {name}: bỏ, lệch {far.max():.3f} m")
        c = c0
    ob.data.vertices.foreach_set("co", c.ravel())
    ob.data.update()
    print(f"drape {name}: rủ trung bình {far.mean() * 1000:.0f} mm, xa nhất {far.max() * 1000:.0f} mm, đẩy khỏi da {int(out.sum())}/{len(c)}")
    for q in (cloth, skin):
        bpy.data.objects.remove(q)
    sc.gravity = was[1]
    sc.frame_set(was[0])
    return ob
