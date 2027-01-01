"""Chăn thật (D-064): tấm vải được thả lên người đang nằm bằng bộ mô phỏng vải của Blender, đi theo từng cú đá, cái kéo tay, rồi lưu toạ độ từng khung.

    ob = blanket.cover(S, "hero", f0, f1, mat, bed=(x, y, z, rộng, dài), at=(x, y), size=(1.7, 1.75), hold=[((u, v), bán kính, hàm(khung) → điểm)])

Kết quả lưu ở assets/cache/cloth/ theo dáng người: dựng lại cùng cảnh thì không phải mô phỏng nữa. Cùng một f0 thì khung nào cũng ra đúng một tấm chăn, nên f0, f1 phải là số cố định của cảnh, không lấy theo S.film."""
import hashlib
import os

import bpy
import numpy as np
import places_kit as P
from mathutils import Matrix, Vector

HOME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "cache", "cloth")
WARM = 46                                                                          # khung cho vải rơi xuống, nằm yên trước khi phim bắt đầu
#        khớp đầu, khớp cuối, xương giữ hai khớp, bán kính đầu, cuối (đã tính quần áo)
LIMBS = [(f"hip{q}", f"knee{q}", f"thigh{q}", 0.112, 0.082) for q in "RL"] + [(f"knee{q}", f"ankle{q}", f"shin{q}", 0.080, 0.066) for q in "RL"] + [(f"ankle{q}", f"ball{q}", f"foot{q}", 0.056, 0.046) for q in "RL"] + \
        [(f"sh{q}", f"el{q}", f"arm{q}", 0.070, 0.058) for q in "RL"] + [(f"el{q}", f"wr{q}", f"fore{q}", 0.056, 0.044) for q in "RL"]
WIND = 260.0                                                                       # sức gió khi lift = 0 (âm thì mạnh hơn)
HAND = 0.13                                                                        # bàn tay: nối dài cẳng tay


def _tube(a, b, ra, rb, n=14):
    """Ống bo hai đầu nối a với b."""
    d = (b - a)
    ln = d.length
    turn = d.to_track_quat("Z", "Y").to_matrix().to_4x4() if ln > 1e-6 else Matrix.Identity(4)
    prof = [(ra * np.sin(q), -ra * np.cos(q)) for q in np.linspace(0.02, np.pi / 2, 5)] + [(rb * np.cos(q), ln + rb * np.sin(q)) for q in np.linspace(0, np.pi / 2 - 0.02, 5)]
    v = np.array([(r * np.cos(t), r * np.sin(t), z) for r, z in prof for t in np.linspace(0, 2 * np.pi, n, endpoint=False)])
    m = np.array(Matrix.Translation(a) @ turn)
    v = v @ m[:3, :3].T + m[:3, 3]
    i, j = (q.ravel() for q in np.meshgrid(np.arange(len(prof) - 1), np.arange(n), indexing="ij"))
    return v, np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], 1)


def _solid(name, v, f):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(q) for q in v], [], [tuple(int(k) for k in q) for q in f])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.modifiers.new("hit", "COLLISION")
    ob.collision.thickness_outer, ob.collision.cloth_friction, ob.collision.damping = 0.008, 22, 0.6
    return ob


def _parts(S, who, torso):
    """Khối va chạm của người: [(xương, đỉnh lúc đứng gốc, mặt)]."""
    import moves  # noqa: PLC0415
    J = moves.J
    rows = [(bone, *_tube(J[a], J[b], ra, rb)) for a, b, bone, ra, rb in LIMBS if a in J and b in J]
    for q in "RL":
        a, b = J[f"wr{q}"], J[f"wr{q}"] + (J[f"wr{q}"] - J[f"el{q}"]).normalized() * HAND
        rows.append((f"hand{q}", *_tube(a, b, 0.048, 0.044)))
    for bone, c, r in torso:                                                       # thân: bầu dục
        u, w = np.meshgrid(np.linspace(0.02, np.pi - 0.02, 12), np.linspace(0, 2 * np.pi, 18, endpoint=False), indexing="ij")
        v = np.stack([r[0] * np.sin(u) * np.cos(w), r[1] * np.sin(u) * np.sin(w), r[2] * np.cos(u)], 2).reshape(-1, 3) + np.array(c)
        i, j = (q.ravel() for q in np.meshgrid(np.arange(11), np.arange(18), indexing="ij"))
        rows.append((bone, v, np.stack([i * 18 + j, (i + 1) * 18 + j, (i + 1) * 18 + (j + 1) % 18, i * 18 + (j + 1) % 18], 1)))
    return rows


TORSO = (("pelvis", (0, -0.06, 0.90), (0.215, 0.190, 0.21)), ("chest", (0, -0.06, 1.22), (0.215, 0.205, 0.27)), ("pelvis", (0, -0.07, 1.05), (0.200, 0.190, 0.20)), ("pelvis", (0, -0.085, 0.79), (0.190, 0.165, 0.17)))


def simulate(S, who, f0, f1, *, bed, at, size, drop, n, hold, lift, mass, bend, slack, torso, extra, turn, gust):
    """Toạ độ vải từng khung f0 … f1: mảng (khung, đỉnh, 3)."""
    parts, gs = [p for w in who for p in _parts(S, w, torso)], list(range(int(f0), int(f1) + 1))
    owner = [w for w in who for _ in range(len(parts) // len(who))]
    ms = np.array([[np.array(S.bone(w, p[0], g)) for g in gs] for w, p in zip(owner, parts, strict=True)])
    held = [np.array([tuple(h[2](g)) for g in gs]) for h in hold]
    up = [float(lift(g)) if lift else 1.0 for g in gs]
    nx, ny = n
    sig = hashlib.sha1(ms.round(4).tobytes() + b"".join(h.round(4).tobytes() for h in held) + repr((bed, at, size, drop, n, [(h[0], h[1]) for h in hold], up, mass, bend, slack, torso, extra, turn, gust, WARM, WIND, LIMBS)).encode()
                       + open(__file__, "rb").read()).hexdigest()[:16]
    path = os.path.join(HOME, f"{sig}.npz")
    if os.path.exists(path):
        return np.load(path)["co"]
    sc = bpy.context.scene
    was = (sc.frame_current, sc.frame_start, sc.frame_end, tuple(sc.gravity), sc.render.fps)
    hide = [ob for ob in sc.collection.all_objects if ob.type in ("MESH", "ARMATURE") and not ob.hide_viewport]     # cảnh đã dựng không phải tính lại mỗi khung
    for ob in hide:
        ob.hide_viewport = True
    made = []
    for (_bone, v, f), m in zip(parts, ms, strict=True):
        ob = _solid("_hit", v, f)
        for t, q in [(1, m[0]), (WARM, m[0])] + [(WARM + i, q) for i, q in enumerate(m)][1:]:
            ob.matrix_world = Matrix(q.tolist())
            loc, rot, sca = ob.matrix_world.decompose()
            ob.rotation_mode, ob.location, ob.rotation_quaternion, ob.scale = "QUATERNION", loc, rot, sca
            for k in ("location", "rotation_quaternion"):
                ob.keyframe_insert(k, frame=t)
        made.append(ob)
    boxes = ([bed] if bed else []) + list(extra)
    for x, y, z, w, d in boxes:                                                    # nệm: khối bo cạnh
        h = 0.30
        xs = np.array([-w / 2, -w / 2 + 0.03, w / 2 - 0.03, w / 2])
        ys = np.array([-d / 2, -d / 2 + 0.03, d / 2 - 0.03, d / 2])
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        rim = (np.abs(X) > w / 2 - 0.01) | (np.abs(Y) > d / 2 - 0.01)
        top = np.stack([x + X, y + Y, z - 0.03 * rim], 2).reshape(-1, 3)
        low = top.copy()
        low[:, 2] = z - h
        i, j = (q.ravel() for q in np.meshgrid(np.arange(3), np.arange(3), indexing="ij"))
        f = np.stack([i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1], 1)
        ring = [0, 4, 8, 12, 13, 14, 15, 11, 7, 3, 2, 1]
        side = [(ring[a], ring[(a + 1) % 12], ring[(a + 1) % 12] + 16, ring[a] + 16) for a in range(12)]
        made.append(_solid("_bed", np.vstack([top, low]), [tuple(q)[::1] for q in f] + [q[::-1] for q in side]))
    U, V = np.meshgrid(np.linspace(-0.5, 0.5, nx), np.linspace(-0.5, 0.5, ny), indexing="ij")
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    X, Y = U * size[0], V * size[1]
    co = np.stack([at[0] + c * X - s * Y, at[1] + s * X + c * Y, drop + 0.012 * np.sin(9 * U + 3 * V) + 0.010 * np.sin(11 * V)], 2).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"))
    me = bpy.data.meshes.new("_cloth")
    me.from_pydata([tuple(q) for q in co], [], [tuple(int(k) for k in q) for q in np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)])
    cloth = bpy.data.objects.new("_cloth", me)
    sc.collection.objects.link(cloth)
    grp, hooks = cloth.vertex_groups.new(name="pin"), []
    for (uv, r, _fn), h in zip(hold, held, strict=True):                           # chỗ bàn tay nắm: đi theo bàn tay
        near = np.hypot((U.ravel() - uv[0] + 0.5) * size[0], (V.ravel() - uv[1] + 0.5) * size[1]) < r
        grp.add([int(q) for q in np.nonzero(near)[0]], 1.0, "REPLACE")
        hooks.append((near, h))
    if hooks:
        cloth.shape_key_add(name="base")
        base0, prev = co.copy(), None
        for t in range(1, WARM + len(gs)):
            if t > WARM or t in (1, 12, 26, WARM):
                now = base0.copy()
                for near, h in hooks:
                    goal = h[max(0, t - WARM)]
                    mid = base0[near].mean(0)
                    k = min(1.0, max(0.0, (t - 1) / 25))
                    now[near] = base0[near] + (goal - mid) * k * k * (3 - 2 * k)
                key = cloth.shape_key_add(name=f"k{t}", from_mix=False)
                key.data.foreach_set("co", now.astype(np.float32).ravel())
                a = prev if prev is not None else t
                if prev is not None:
                    key.value = 0.0
                    key.keyframe_insert("value", frame=a)
                key.value = 1.0
                key.keyframe_insert("value", frame=t)
                if last := (cloth.data.shape_keys.key_blocks[-2] if prev is not None else None):
                    last.value = 0.0
                    last.keyframe_insert("value", frame=t)
                prev = t
        act = cloth.data.shape_keys.animation_data.action
        for fc in act.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    m = cloth.modifiers.new("cloth", "CLOTH")
    q = m.settings
    q.quality, q.mass, q.air_damping = 10, mass, 1.6
    q.tension_stiffness, q.compression_stiffness, q.shear_stiffness, q.bending_stiffness, q.bending_damping = 22, 18, 8, bend, 1.0
    q.shrink_min = q.shrink_max = -slack
    if hold:
        q.vertex_group_mass, q.pin_stiffness = "pin", 1.0
    m.collision_settings.collision_quality, m.collision_settings.distance_min = 4, 0.006
    m.collision_settings.use_self_collision, m.collision_settings.self_distance_min = True, 0.007
    m.point_cache.frame_start, m.point_cache.frame_end = 1, WARM + len(gs)
    sc.frame_start, sc.frame_end, sc.gravity = 1, WARM + len(gs), (0, 0, -9.81)
    if lift:                                                                       # trọng lực giảm dần, gió từ dưới thổi lên: phải là keyframe, đổi tay giữa chừng thì vải đứng yên
        wind = bpy.data.objects.new("_wind", None)
        sc.collection.objects.link(wind)
        wind.location, wind.rotation_euler = (at[0], at[1], -3), (np.radians(gust[0]), np.radians(gust[1]), 0)
        with bpy.context.temp_override(object=wind, active_object=wind):
            bpy.ops.object.forcefield_toggle()
        wind.field.type, wind.field.flow, wind.field.noise = "WIND", 0.0, 1.6
        for t, v in [(1, up[0]), *((WARM + i, v) for i, v in enumerate(up))]:
            q.effector_weights.gravity, wind.field.strength = max(0.0, v), WIND * max(0.0, 1.0 - v)
            q.effector_weights.keyframe_insert("gravity", frame=t)
            wind.field.keyframe_insert("strength", frame=t)
        made.append(wind)
    out = []
    for t in range(1, WARM + len(gs)):
        sc.frame_set(t)
        if t >= WARM:
            ev = cloth.evaluated_get(bpy.context.evaluated_depsgraph_get())
            row = np.empty(len(ev.data.vertices) * 3, np.float32)
            ev.data.vertices.foreach_get("co", row)
            out.append(row.reshape(-1, 3))
    for ob in [*made, cloth]:
        bpy.data.objects.remove(ob)
    for ob in hide:
        ob.hide_viewport = False
    sc.frame_start, sc.frame_end, sc.gravity = was[1], was[2], was[3]
    sc.frame_set(was[0])
    out = np.array(out)
    assert np.isfinite(out).all() and np.ptp(out[-1], axis=0).max() < 6, "chăn bị nổ tung: giảm tốc độ cú đá hoặc tăng quality"
    os.makedirs(HOME, exist_ok=True)
    np.savez_compressed(path, co=out)
    print(f"  chăn: {len(gs)} khung, {nx * ny} điểm → {sig}", flush=True)
    return out


def cover(S, who, f0, f1, mat, *, bed=None, at=(0, 0), size=(1.75, 1.75), drop=0.95, n=(74, 74), hold=(), lift=None, mass=0.55, bend=2.2, slack=0.0, thick=0.022, torso=TORSO, extra=(), turn=0.0, gust=(0, 0), name="blanket", under=None):
    """Đắp chăn lên `who` (một tên hoặc nhiều tên). bed = (tâm x, tâm y, mặt nệm z, rộng, dài). lift(khung) = hệ số trọng lực (âm: chăn bay lên; gust = độ nghiêng luồng gió quanh X, Y). thick = độ dày bông. under = vật liệu mặt dưới."""
    import belly_water as W  # noqa: PLC0415
    who = (who,) if isinstance(who, str) else tuple(who)
    co = simulate(S, who, f0, f1, bed=bed, at=tuple(at), size=size, drop=drop, n=n, hold=list(hold), lift=lift, mass=mass, bend=bend, slack=slack, torso=torso, extra=tuple(extra), turn=turn, gust=tuple(gust))
    nx, ny = n
    i, j = (q.ravel() for q in np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing="ij"))
    faces = np.stack([i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1], 1)
    ob = W.morph(S, name, lambda g: co[int(np.clip(round(g) - int(f0), 0, len(co) - 1))], faces, mat, shadow=True)
    if under:
        ob.data.materials.append(under)
    m = ob.modifiers.new("puff", "SOLIDIFY")
    m.thickness, m.offset, m.use_even_offset, m.material_offset = thick, 1.0, False, 1 if under else 0
    m = ob.modifiers.new("soft", "SUBSURF")
    m.levels = m.render_levels = 1
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


_ = (P, Vector)
