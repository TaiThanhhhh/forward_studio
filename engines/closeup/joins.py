"""D-071 — chuyển cảnh do vật trong cảnh làm: vật thật quét sát ống kính, phủ kín khung đúng chỗ cắt, rồi rời khung ở cảnh sau.

    joins.sweep(S, ob, "C01", "out")      cuối C01: `ob` từ mép phải vào, khung cuối phủ kín
    joins.sweep(S, ob2, "C02", "in")      đầu C02: cùng thứ đó đang phủ kín, đi tiếp ra mép trái
    joins.gust(S, "C03", "out")           đám tuyết, bụi dày dần tới kín khung

Vật đặt trong hệ của máy quay (x phải, y lên, −z trước mặt); `shoot._camera` gọi `attach` sau khi biết đường máy thật."""
import math

import bpy
import numpy as np
import rig as R
from mathutils import Matrix

SPAN = 8                                                                           # số khung vật đi từ mép tới chỗ phủ kín


def _when(S, shot, edge):
    return S.f(shot, 1.0) if edge == "out" else S.f(shot, 0)


def _along(g, f, edge, span):
    """Quãng đường −1..1: 0 = phủ kín ở khung f; "out" đi vào từ bên phải, "in" đi ra bên trái, cùng chiều nên mắt thấy một chuyển động."""
    u = (g - f) / span
    return max(-1.0, min(0.0, u)) if edge == "out" else max(0.0, min(1.0, u))


def _put(S, ob, fn, lo, hi):
    S.__dict__.setdefault("glass", []).append((ob, fn, lo, hi))
    return ob


def sweep(S, ob, shot, edge, *, far=0.060, path=(0.115, -0.012), spin=-2.6, tilt=(0, 0, 0), span=SPAN, side=1, way=None):
    """ob = vật có gốc ở tâm, đủ to để phủ kín khung ở khoảng cách `far`. path = (đi ngang bao xa, lệch dọc ở mép). side=-1: vào từ bên trái.
    way = hướng vật chạy trên màn hình, ví dụ (0, 1) là dâng từ dưới lên (máy hạ xuống qua mặt cát); mặc định chạy ngang."""
    f, go = _when(S, shot, edge), way or (-side, 0)
    lean = Matrix.Rotation(tilt[0], 4, "X") @ Matrix.Rotation(tilt[1], 4, "Y") @ Matrix.Rotation(tilt[2], 4, "Z")

    def at(g):
        u = _along(g, f, edge, span)
        u = math.copysign(abs(u) ** 1.25, u)                                       # chậm lại chút khi sát kính: mắt kịp nhận ra vật
        return Matrix.Translation((go[0] * path[0] * u, go[1] * path[0] * u + path[1] * abs(u), -far)) @ Matrix.Rotation(spin * u * side, 4, "Z") @ lean
    return _put(S, ob, at, f - span, f + span)


def gust(S, shot, edge, mat, *, n=420, seed=3, span=10, size=(0.0015, 0.0090), side=1, way=None):
    """Cơn tuyết (bụi phấn) tạt ngang ống kính: hạt gần to và nhoè, dày tới kín khung ở chỗ cắt."""
    import belly_water as BW  # noqa: PLC0415
    f, rnd, go = _when(S, shot, edge), np.random.default_rng(seed), way or (-side, 0)
    d = rnd.uniform(0.035, 0.16, n)
    y, r = rnd.uniform(-0.62, 0.62, n) * d, rnd.uniform(*size, n) * (0.5 + d / 0.10)
    x0 = rnd.uniform(-0.36, 0.36, n) * d
    v, faces = BW._ico(2)
    lump = 1 + 0.16 * rnd.uniform(-1, 1, (n, len(v), 1))
    me = bpy.data.meshes.new(f"gust_{shot}{edge}")
    f_all = (np.array(faces)[None] + np.arange(n)[:, None, None] * len(v)).reshape(-1, 3)
    co = (np.stack([x0, y, -d], 1)[:, None] + np.array(v)[None] * r[:, None, None] * lump).reshape(-1, 3)
    me.from_pydata(co.tolist(), [], f_all.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(f"gust_{shot}{edge}", me)
    bpy.context.scene.collection.objects.link(ob)

    def at(g):
        u = _along(g, f, edge, span)
        return Matrix.Translation((go[0] * 0.17 * u, go[1] * 0.24 * u + 0.035 * u * abs(go[0]), 0)) @ Matrix.Rotation(0.25 * u, 4, "Z")
    return _put(S, ob, at, f - span, f + span)


def sheet(name, mat, *, wide=0.075, high=0.062, rough=0.006, seed=1, edge=0.010):
    """Mảng vật liệu lồi lõm đủ phủ kín khung (cát, bùn, nước): mép không đều nên lúc vào và ra trông như vật thật, không như tấm phẳng."""
    rnd = np.random.default_rng(seed)
    ph, n = rnd.uniform(0, 6.28, 12), 64
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n))
    wob = lambda q, k: np.sin(q * 3.1 + ph[k]) * 0.5 + np.sin(q * 7.3 + ph[k + 1]) * 0.3 + np.sin(q * 17.0 + ph[k + 2]) * 0.2  # noqa: E731
    x = u * (wide + edge * wob(v, 0) * np.abs(u) ** 4)
    y = v * (high + edge * wob(u, 3) * np.abs(v) ** 4)
    z = rough * (0.6 * np.sin(u * 5 + ph[6] + 2 * np.sin(v * 3 + ph[7])) + 0.4 * np.sin(v * 9 + ph[8] + 2 * np.sin(u * 6 + ph[9]))) - 0.030 * np.maximum(np.abs(u), np.abs(v)) ** 6
    me = bpy.data.meshes.new(name)
    idx = np.arange(n * n).reshape(n, n)
    quads = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me.from_pydata(np.stack([x, y, z], -1).reshape(-1, 3).tolist(), [], quads.tolist())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def attach(S, mats, frames, start):
    """Gọi từ shoot._camera: đặt các vật của chỗ nối vào đúng đường máy `mats` (một ma trận mỗi khung của góc máy này)."""
    for ob, fn, lo, hi in S.__dict__.get("glass", ()):
        mine = [(m, f) for m, f in zip(mats, frames, strict=True) if lo <= f + start <= hi]
        if len(mine) < 3 or ob.get("held"):
            continue
        ob["held"] = True
        ob.rotation_mode, ob.visible_shadow = "QUATERNION", False                  # vật sát kính không được đổ bóng lên cả cảnh
        R.bake(ob, "", [m @ fn(f + start) for m, f in mine], [f for _m, f in mine], scale=False)
        a, b = mine[0][1], mine[-1][1]
        for f, off in ((a - 1, True), (a, False), (b, False), (b + 1, True)):
            ob.hide_render = off
            ob.keyframe_insert("hide_render", frame=f)

