"""Người chìm vào đồ vật: dựng thật từng sân khấu, vài khung mỗi góc máy, đo xem da và quần áo lún vào vật đặc bao sâu. Không render.

blender -b --factory-startup -P touch.py -- spec.json out.json  →  [{stage, f, who, part, thing, cm, n}]"""
import json
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import events  # noqa: E402
import lens  # noqa: E402
import numpy as np  # noqa: E402
import shoot  # noqa: E402
from mathutils import Quaternion, Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

NEAR = 0.38                                                                        # tim đầu, tim ngực cách ống kính dưới mức này là thân đã chạm máy
POP = 0.5                                                                          # vật dời quá nửa mét giữa hai khung lấy mẫu mà trước sau đứng yên
DEEP, FEW = 0.018, 10                                                              # lún quá 1,8 cm và có ít nhất ngần này điểm mới tính
JOINTS = ("head", "chest", "belly", "handR", "handL", "kneeR", "kneeL", "ankleR", "ankleL", "ballR", "ballL", "thighR", "thighL")
SOFT = ("water", "grass", "leaf", "leaves", "ray", "murk", "spray", "drop", "bubble", "foam", "smoke", "glass", "pane", "lid", "cavity", "haze", "dust", "cloud", "steam", "hair", "fur", "blade", "electrode")
DIRS = (Vector((0, 0, 1)), Vector((1, 0.013, 0.007)).normalized(), Vector((-1, 0.011, 0.017)).normalized(), Vector((0.019, 1, 0.005)).normalized(), Vector((0.007, -1, 0.013)).normalized())


def solid(ob):
    """Vật đặc nhìn thấy được: bỏ nước, kính, khói, cỏ, tóc."""
    if ob.type != "MESH" or ob.hide_render or any(k in ob.name.lower() for k in SOFT):
        return False
    mats = [q.material for q in ob.material_slots if q.material]
    for m in mats:
        p = m.node_tree and next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if p is None or p.inputs["Transmission Weight"].default_value > 0.3 or (not p.inputs["Alpha"].is_linked and p.inputs["Alpha"].default_value < 0.9):
            return False
    return bool(mats)


def points(dg, ob, step):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    ev.to_mesh_clear()
    co, m = co.reshape(-1, 3)[::step], np.array(ob.matrix_world)
    return co @ m[:3, :3].T + m[:3, 3]


def outward(co, faces):
    """Khối kín có mặt quay lộn xộn hoặc quay vào trong thì xoay cho cùng hướng ra ngoài: đầu gối nằm DƯỚI mặt bàn từng bị báo là lún 30 cm.

    Mặt hở (sàn, vải, lá) giữ nguyên. Hộp bo tròn gồm sáu mảnh rời nên phải dán đỉnh trùng chỗ trước khi dò cạnh."""
    _u, ids = np.unique(np.round(co, 5), axis=0, return_inverse=True)
    ids, edge, out = ids.ravel(), {}, list(faces)
    rim = [[(int(ids[a]), int(ids[b])) for a, b in zip(f, (*f[1:], f[0]), strict=True) if ids[a] != ids[b]] for f in faces]
    for i, es in enumerate(rim):
        for a, b in es:
            edge.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    left = set(range(len(faces)))
    while left:
        i = left.pop()
        turn, todo, shut = {i: False}, [i], True
        while todo:
            i = todo.pop()
            for a, b in rim[i]:
                two = edge[(min(a, b), max(a, b))]
                if len(two) != 2:
                    shut = False
                    continue
                k, way = next((q for q in two if q[0] != i), two[0])
                if k in left:
                    left.discard(k)
                    turn[k] = turn[i] ^ (way == (a < b))                       # hai mặt kề nhau phải đi cạnh chung ngược chiều
                    todo.append(k)
        if not shut:
            continue
        mid, vol = co[faces[i][0]], 0.0
        for k, back in turn.items():
            q = co[list(faces[k])] - mid
            part = sum(float(np.dot(q[0], np.cross(q[n], q[n + 1]))) for n in range(1, len(q) - 1))
            vol += -part if back else part
        for k, back in turn.items():
            if back != (vol < 0):
                out[k] = faces[k][::-1]
    return out


def tree(dg, ob):
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    n = len(me.polygons)
    if not n or n > 600000:
        ev.to_mesh_clear()
        return None
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    m = np.array(ob.matrix_world)
    co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    faces = [tuple(p.vertices) for p in me.polygons]
    out = BVHTree.FromPolygons(co.tolist(), outward(co, faces) if n <= 20000 else faces), co.min(0), co.max(0)
    ev.to_mesh_clear()
    return out


def buried(bvh, p):
    """Độ sâu của điểm p trong vật (0 = ở ngoài): từ trong nhìn ra, mặt đầu tiên gặp phải quay lưng lại."""
    p, back = Vector(p), 0
    for i, d in enumerate(DIRS):
        hit, no, _i, far = bvh.ray_cast(p, d, 0.6)
        if hit is None or no.dot(d) <= 0:
            continue
        if i == 0 and far < 0.30 and no.z > 0.7:                                   # nằm dưới mặt sàn, mặt nệm
            back += 3
        back += 1
    return bvh.find_nearest(p)[3] if back >= 4 else 0.0


def own_body(dg, obs):
    """Tay của một người lún vào thân áo của chính mình: (độ sâu lớn nhất, số điểm). Tay áo không tính là thân."""
    hands, vs, fs = [], [], []
    for ob in obs:
        ev = ob.evaluated_get(dg)
        me, m = ev.to_mesh(), np.array(ob.matrix_world)
        at, n = me.attributes.get("rest"), len(me.vertices)
        if at and at.domain == "POINT" and n:
            rest, co = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
            at.data.foreach_get("vector", rest)
            me.vertices.foreach_get("co", co)
            rest, co = rest.reshape(-1, 3), co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            far = (np.abs(rest[:, 0]) > 0.20) & (rest[:, 2] < 0.93) & (rest[:, 2] > 0.55)
            hands.append(co[far][::3])
            if not ob.name.split(":")[-1].startswith("skin"):
                mid = (np.abs(rest[:, 0]) < 0.17) & (rest[:, 2] > 0.86) & (rest[:, 2] < 1.36)
                base = sum(len(v) for v in vs)
                fs += [tuple(base + i for i in p.vertices) for p in me.polygons if all(mid[i] for i in p.vertices)]
                vs.append(co)
        ev.to_mesh_clear()
    pts = np.concatenate(hands) if hands else np.zeros((0, 3))
    if not len(pts) or len(fs) < 50:
        return 0.0, 0
    bvh, deep = BVHTree.FromPolygons(np.concatenate(vs).tolist(), fs), []
    for p in pts:
        p, back = Vector(p), 0
        near = bvh.find_nearest(p, 0.12)
        if near[0] is None or (p - near[0]).dot(near[1]) > 0:
            continue
        for d in DIRS[1:]:
            _h, no, _i, _f = bvh.ray_cast(p, d, 0.6)
            back += no is not None and no.dot(d) > 0
        if back >= 3:
            deep.append(near[3])
    deep = np.array(deep)
    return (float(deep.max()), int((deep > DEEP).sum())) if len(deep) else (0.0, 0)


def look(s, name, frames):
    st, dg, rows, still = s.stages[name], bpy.context.evaluated_depsgraph_get(), [], {}
    mains = [w for w in st.people if w not in st.crowd]
    tag = lambda ob: ob.name.split("/")[-1]  # noqa: E731
    own = {w: [ob for ob in bpy.data.objects if tag(ob).startswith(f"{w}:") and ob.type == "MESH" and not any(k in tag(ob) for k in ("hair", "lash", "brow", "tooth", "gum", "tongue", "cavity", "eye", "iris", "lid"))] for w in mains}
    things = [ob for ob in s.kits[name].all_objects if ":" not in ob.name and solid(ob)]
    for f in frames:
        s.sc.frame_set(f)
        dg.update()
        for w in mains:
            v = np.concatenate([points(dg, ob, max(1, len(ob.data.vertices) // 1500)) for ob in own[w]] or [np.zeros((0, 3))])
            if not len(v):
                continue
            lo, hi, g = v.min(0), v.max(0), f + s.start
            cm, k = own_body(dg, own[w])
            if cm > DEEP and k >= FEW:
                rows.append({"stage": name, "f": g, "who": w, "part": "tay", "thing": "thân mình", "cm": round(cm * 100, 1), "n": k})
            at = {j: np.array(st.joint(w, j, g)) for j in JOINTS}
            for ob in things:
                moved = ob.animation_data or ob.data.shape_keys or (ob.parent and ob.parent.animation_data)
                if ob.name not in still or moved:
                    still[ob.name] = tree(dg, ob)
                t = still[ob.name]
                if t is None or (t[1] > hi).any() or (t[2] < lo).any():
                    continue
                near = v[((v > t[1] - 0.01) & (v < t[2] + 0.01)).all(1) | ((v[:, :2] > t[1][:2]) & (v[:, :2] < t[2][:2])).all(1) & (v[:, 2] < t[2][2]) & ((t[2] - t[1]).max() > 0.3)]              # vật nhỏ cầm tay: chỉ xét điểm nằm trong khung bao của nó
                d = np.array([buried(t[0], p) for p in near]) if len(near) else np.zeros(0)
                hot = d > DEEP
                if hot.sum() >= FEW:
                    p = near[hot][d[hot].argmax()]
                    rows.append({"stage": name, "f": g, "who": w, "part": min(at, key=lambda j: np.linalg.norm(at[j] - p)), "thing": ob.name, "cm": round(float(d.max()) * 100, 1), "n": int(hot.sum())})
    return rows


def blocked(s, name, i, frames):
    """Người đi ngang quá sát ống kính: màn hình tối hoặc nhoè kín vài khung. Cận cảnh cố ý (lấy nét gần) thì không tính."""
    st, cam, rows = s.stages[name], s.shot[i], []
    at, q = lens._track(cam, "location", 3, frames), lens._track(cam, "rotation_quaternion", 4, frames)
    focus, zoom = lens._track(cam.data, "dof.focus_distance", 1, frames)[:, 0], lens._track(cam.data, "lens", 1, frames)[:, 0] / 36
    for w in st.people:
        for k, f in enumerate(frames):
            for j in ("head", "chest"):
                v = np.array(st.joint(w, j, f + s.start)) - at[k]
                d, (x, y, z) = float(np.linalg.norm(v)), v @ np.array(Quaternion(q[k]).to_matrix())
                seen = z < 0 and abs(y / z) * zoom[k] < 0.6 and abs(x / z) * zoom[k] < 0.36              # nửa khung dọc 9:16, chừa mép cho bề ngang thân
                if d < NEAR and seen and focus[k] > 2 * d:
                    rows.append({"stage": name, "f": f + s.start, "who": w, "part": "đầu" if j == "head" else "ngực", "thing": "ống kính", "cm": round(d * 100, 1), "n": 1, "lens": 1})
    return rows


def seen(sc, cam, ob):
    """Máy quay có thấy vật không: bắn tia tới vài chục đỉnh, tia phải tới đúng vật đó chứ không dừng ở vật che."""
    dg, eye = bpy.context.evaluated_depsgraph_get(), cam.matrix_world.translation
    vs = ob.data.vertices
    for i in range(0, len(vs), max(1, len(vs) // 40)):
        ray = ob.matrix_world @ vs[i].co - eye
        hit, at, _n, _i, who, _m = sc.ray_cast(dg, eye + ray.normalized() * 0.03, ray.normalized(), distance=ray.length)
        if hit and who.name == ob.name or not hit and ray.length > 0.03:
            return True
    return False


def popped(s, name, i, frames):
    """Đồ vật nhảy vào hoặc ra khỏi hình giữa cảnh: giấu vật bằng cách dời đi xa mà hiện lại lệch khung cắt."""
    cam, rows = s.shot[i], []
    for ob in s.kits[name].all_objects:
        act = ob.animation_data and ob.animation_data.action
        if not solid(ob) or not act or len(frames) < 4 or not any(c.data_path == "location" for c in act.fcurves):
            continue
        d = np.linalg.norm(np.diff(lens._track(ob, "location", 3, frames), axis=0), axis=1)
        for k in np.flatnonzero(d > POP):
            if d[k] < 6 * max(d[max(0, k - 1):k].max(initial=0), d[k + 1:k + 2].max(initial=0)):
                continue                                                           # chạy nhanh đều thì hai bên cũng lớn
            for f in frames[k:k + 2]:
                s.sc.frame_set(f)
                box = np.array([[*(ob.matrix_world @ Vector(c)), 1] for c in ob.bound_box]) @ np.array(cam.matrix_world.inverted()).T
                z, zoom = -box[:, 2], cam.data.lens / 36
                ok = z > 0.02
                near = ok.any() and (np.abs(box[ok, 0] / z[ok]) * zoom).min() < 0.28 and (np.abs(box[ok, 1] / z[ok]) * zoom).min() < 0.5
                if near and seen(s.sc, cam, ob):
                    rows.append({"stage": name, "f": int(frames[k + 1]) + s.start, "who": ob.name.split("/")[-1], "part": "nhảy", "thing": "khung hình", "cm": round(float(d[k]) * 100, 1), "n": 1, "pop": 1})
                    break
    return rows


def main():
    src, out = sys.argv[sys.argv.index("--") + 1:][:2]
    with open(src, encoding="utf-8") as fh:
        spec = json.load(fh)
    total, spec["start"] = int(spec["total"]), 0
    cams = sorted(spec["cams"], key=lambda c: c["keys"][0]["f"])
    at, rows = [int(c["keys"][0]["f"]) for c in cams] + [total], []
    for name in spec["only"]:
        fr = sorted({f for i, c in enumerate(cams) if c["stage"] == name for f in np.linspace(at[i] + 2, max(at[i] + 2, at[i + 1] - 3), 4).astype(int).tolist()})
        dense = sorted({*fr, *(int(f) for i, c in enumerate(cams) if c["stage"] == name for f in range(at[i] + 1, at[i + 1] - 1, 4))})
        try:
            s = shoot.Set(dense, spec, 1)
            s.build()
            st = s.stages[name]
            rows.append({"stage": name, "f": fr[0], "worn": {k: v for k, v in st.__dict__.get("worn", {}).items() if k not in st.crowd}})
            rows += look(s, name, fr)
            for i, span in s.span.items():
                rows += blocked(s, name, i, span) + popped(s, name, i, span)
            rows += [{"stage": name, "f": int(ev.f), "event": ev.kind} for ev in s.stages[name].__dict__.get("events", ())]
            rows += [{"stage": name, "f": int(ev.f), "event": ev.kind, "lack": p} for ev, p in events.missing(s.stages[name])]
        except Exception:  # noqa: BLE001 — một sân khấu hỏng không được che các sân khấu khác
            rows.append({"stage": name, "f": fr[0], "error": " | ".join(traceback.format_exc().strip().splitlines()[-3:])})
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, default=str)


main()
