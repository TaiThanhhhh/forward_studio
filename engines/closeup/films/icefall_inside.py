"""Trong cơ thể của phim `icefall`: ngực hít giật (C05), khí quản (C05), bắp cơ cẳng tay nguội dần (C09). Một đơn vị = 10 cm (ngực), 7 cm (cẳng tay)."""
import math

import anatomy as A
import beats
import belly_water as W
import body_kit as BK
import bpy
import dive
import icefall_air as AIR
import icefall_man as H
import inner
import numpy as np
import props as Q
import rig as R
from mathutils import Vector


def bring(name, parts, mat, put, *, test=None, limit=None, sub=0):
    ob = A.weld(A.load(parts, mat, name=Q.tagged(name)), 0.0002)
    if test:
        A.keep(ob, test)
    if limit:
        inner.light(ob, limit)
    if sub:
        R.subdivide(ob, sub)
    co = put(inner.co_of(ob))
    ob.data.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    ob.data.update()
    return ob, co


def skinned(ob, r, voxel, rounds=14):
    """Bọc một mặt liền quanh cây phế quản, mạch máu (BodyParts3D không có mặt ngoài của phổi): hợp các hạt bán kính r quanh mọi đỉnh rồi làm mịn."""
    g = bpy.data.node_groups.new("lung_wrap", "GeometryNodeTree")
    g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    i, o, pt, vol, me = (g.nodes.new(k) for k in ("NodeGroupInput", "NodeGroupOutput", "GeometryNodeMeshToPoints", "GeometryNodePointsToVolume", "GeometryNodeVolumeToMesh"))
    vol.resolution_mode = me.resolution_mode = "VOXEL_SIZE"
    for n, k, v in ((vol, "Voxel Size", voxel), (vol, "Radius", r), (me, "Voxel Size", voxel), (me, "Threshold", 0.1)):
        n.inputs[k].default_value = v
    for a, c in ((i.outputs[0], pt.inputs[0]), (pt.outputs[0], vol.inputs[0]), (vol.outputs[0], me.inputs[0]), (me.outputs[0], o.inputs[0])):
        g.links.new(a, c)
    ob.modifiers.new("wrap", "NODES").node_group = g
    q = ob.modifiers.new("soft", "SMOOTH")
    q.factor, q.iterations = 0.5, rounds
    bpy.context.view_layer.update()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mat = ob.data.materials[0]
    ob.modifiers.clear()
    ob.data = new
    new.materials.clear()
    new.materials.append(mat)
    new.polygons.foreach_set("use_smooth", [True] * len(new.polygons))
    return inner.co_of(ob)


# ================================================================ C05: ngực
def _chest(p):
    return (np.asarray(p, float) - (0.0, -0.095, 1.270)) * 10


def _gulp(S):
    """0 = xẹp, 1 = hít căng: một cú hít giật rồi thở gấp liên hồi."""
    f0, g0 = S.f("C05", 0), S.f("C05", "lungs")

    def fn(g):
        t = g - f0
        fast = 0.45 + 0.30 * math.sin(t * math.tau / 17.0)                         # nhịp gấp, khoảng 100 lần một phút như đo khi sốc lạnh
        big = beats.ease((g - g0 + 7) / 9) * (1 - beats.ease((g - g0 - 14) / 16))
        return fast + (1.15 - fast) * big
    return fn


def _swell(co, k=1.0):
    """Hít vào: cơ hoành hạ xuống kéo đáy phổi theo, hai lá nở sang hai bên và ra trước."""
    low = np.clip((0.2 - co[:, 2]) / 1.9, 0, 1)
    low = low * low * (3 - 2 * low)
    out = co.copy()
    out[:, 2] -= 0.62 * k * low
    out[:, 0] *= 1 + 0.085 * k
    out[:, 1] -= 0.10 * k * np.clip(0.4 - co[:, 1], 0, 1)
    return out


STOP, AIM = Vector((0.05, -3.35, 0.10)), Vector((0.0, 0.0, -0.15))


def lungs(S):
    f0 = S.f("C05", 0)
    dive.through(S, f0, f0 + 26, STOP, AIM, tone="#d08a16", size=1.05, unit=10.0, layers=("web", "muscle"), tilt=0.2)
    k = _gulp(S)
    if S.ghost:
        return
    BK.dark(S, (0.016, 0.0055, 0.0055), exposure=0.35)
    pink = R.flesh(Q.tagged("lung"), (0.50, 0.17, 0.155), (0.86, 0.50, 0.45), scale=3.6, bump=0.30, dist=0.020, rough=0.26, wet=0.9, sss=0.55, sss_scale=0.07)
    _net(pink)
    pipe = R.flesh(Q.tagged("trachea"), (0.60, 0.38, 0.32), (0.90, 0.74, 0.66), scale=9, bump=0.2, dist=0.008, rough=0.28, wet=0.9, sss_scale=0.04)
    dome = R.flesh(Q.tagged("dome"), (0.30, 0.040, 0.030), (0.62, 0.15, 0.11), fiber=(1, 0.2, 0.2), scale=7, bump=0.4, dist=0.02, rough=0.3, wet=0.85, sss_scale=0.05)
    bone = R.flesh(Q.tagged("rib"), (0.62, 0.50, 0.36), (0.90, 0.80, 0.64), scale=8, bump=0.3, dist=0.01, rough=0.45, wet=0.5, sss_scale=0.05)
    for side in ("right", "left"):
        ob, _co = bring(f"lung_{side}", [f"{side} lung"], pink, _chest)
        co = skinned(ob, 0.17, 0.045)
        BK.shape(S, ob, "in", _swell(co), k)
    for name, parts, mat, lim in (("trachea", ["trachea", "main bronchus"], pipe, None), ("dome", ["diaphragm"], dome, 40000)):
        ob, co = bring(name, parts, mat, _chest, limit=lim, sub=1 if name == "trachea" else 0)
        BK.shape(S, ob, "in", _swell(co, 1.0) if name == "dome" else co * (1.0, 1.0, 1.0) + (0, 0, -0.06), k)
    ob, co = bring("heart", ["heart"], BK.myo_mat(), _chest, limit=40000)
    BK.shape(S, ob, "in", _swell(co) * (1, 1, 1), k)
    have = [n for n in A.names_like("rib") if n.endswith(" rib") and any(s in n for s in ("right", "left"))]
    bring("cage", have or ["thoracic vertebral column"], bone, _chest, test=lambda c: c.y > -0.105, limit=90000)
    bring("spine", ["thoracic vertebral column"], bone, _chest, limit=40000)
    BK.lamp((-2.6, -3.4, 2.6), (0, 0, 0), 150, (1.0, 0.86, 0.74), 1.0)
    BK.lamp((2.9, -1.8, 1.2), (0.3, 0, 0), 46, (0.55, 0.74, 1.0), 1.0)              # ánh lạnh phía trái: nước đá ngay ngoài da
    BK.lamp((0.4, 2.6, 2.4), (0, 0, 0.2), 80, (1.0, 0.45, 0.30), 1.2)
    BK.glow_end((0, -1.6, -3.4), (0, 0, -1), 26, 1.2)


def _net(m):
    """Mặt phổi chia ô đa giác nhỏ viền sẫm như phổi thật."""
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature, v.inputs["Scale"].default_value = "DISTANCE_TO_EDGE", 5.5
    nt.links.new(R._coords(nt), v.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", 1.0, BK.math_(nt, "MULTIPLY", v.outputs["Distance"], 14.0), clamp=True), 0.45), mix.inputs[0])
    nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (0.26, 0.075, 0.090, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])


def airway(S):
    """Trong khí quản: các vòng sụn, chỗ chia hai phía dưới; hơi lạnh lùa xuống rồi máy lùi ngược ra theo hơi thở."""
    k, f0, own, end = _gulp(S), S.f("C05", "grab"), S.f("C05", "own"), S.f("C06", 0)
    z = H.B.path([(f0 - 4, 6.6), (f0 + 10, 4.6), (own - 4, 2.7), (own + 4, 2.6), (end, 6.4)])
    S.track("fly", lambda g: Vector((0.10 * math.sin(g * 0.05), -0.12, z(g))))
    S.track("fork", lambda g: Vector((0.0, 0.0, z(g) - 3.0)))
    AIR.veil(S, "C05", "out", "breath", (0, -1))
    if S.ghost:
        return
    BK.dark(S, (0.020, 0.006, 0.006), exposure=0.30)
    kit, way = Q.Kit(), [(0, 0.05, 11), (0, 0.02, 6), (0, 0, 2.4), (0, 0, 0.4)]
    kit.tube(way, 1.0, None, n=40, res=10)
    for x, r in ((-1, 0.80), (1, 0.70)):
        kit.tube([(0, 0, 1.0), (x * 0.42, 0.02, 0.1), (x * 1.35, 0.10, -1.3), (x * 2.9, 0.30, -3.2)], r, None, n=36, res=10, radii=[1.0, 1.0, 0.95, 0.85])
    mat = R.flesh(Q.tagged("mucosa"), (0.56, 0.20, 0.165), (0.88, 0.50, 0.42), scale=5, bump=0.35, dist=0.012, rough=0.20, wet=1.0, sss=0.5, sss_scale=0.06)
    ob = BK.blend("airway_wall", kit, mat, 0.045, 10)
    co = inner.co_of(ob)
    low = co[:, 2] < 0.7
    ax = np.where(low[:, None], np.stack([np.clip((0.7 - co[:, 2]) / 3.9, 0, 1) * 2.9 * np.sign(co[:, 0]), 0.3 * np.clip((0.7 - co[:, 2]) / 3.9, 0, 1), co[:, 2]], 1), np.stack([0 * co[:, 0], 0 * co[:, 0], co[:, 2]], 1))
    d = co - ax
    r = np.linalg.norm(d[:, :2], axis=1)
    front = np.clip(0.62 - d[:, 1] / np.maximum(r, 1e-6), 0, 1)                      # sụn hình chữ C: mặt sau khí quản là màng mềm, không có vòng
    ring = np.maximum(0, np.sin(co[:, 2] * math.tau / 0.62)) ** 0.7 * front
    wob = 0.03 * np.sin(co[:, 2] * 1.3 + 2 * np.arctan2(d[:, 1], d[:, 0]))
    co2 = co.copy()
    calm = np.where(low, np.clip((np.abs(co[:, 0]) - 0.12) / 0.45, 0, 1), 1.0)       # đúng chỗ chia hai thì mặt phẳng mịn, không có vòng
    co2[:, :2] -= d[:, :2] * ((0.085 * ring + wob) * calm)[:, None]
    ob.data.vertices.foreach_set("co", co2.astype(np.float32).ravel())
    ob.data.update()
    wide = co2.copy()
    wide[:, :2] += (co2 - ax)[:, :2] * 0.07
    BK.shape(S, ob, "in", wide, k)
    _motes(S, k)
    BK.lamp((0.3, -0.3, 9.5), (0, 0, 2), 130, (0.70, 0.85, 1.0), 0.7)
    lead = BK.lamp((0, 0, 4), (0, 0, 0), 34, (1.0, 0.84, 0.72), 0.35)
    from mathutils import Matrix  # noqa: PLC0415
    S.move(lead, lambda g: Matrix.Translation((0.25, -0.35, z(g) - 0.1)))
    for x in (-1, 1):
        BK.glow_end((x * 2.3, 0.2, -2.5), (x * 0.5, 0, 0), 16, 0.5, (1.0, 0.42, 0.26))


def _motes(S, k, n=520):
    """Hơi lạnh ngưng thành hạt sương li ti lùa theo luồng khí: hít vào chạy xuống, thở ra chạy ngược lên."""
    rnd = np.random.default_rng(3)
    a, rr, z0 = rnd.uniform(0, math.tau, n), 0.86 * np.sqrt(rnd.uniform(0, 1, n)), rnd.uniform(0, 9, n)
    size = 0.004 + 0.010 * rnd.uniform(0, 1, n) ** 3

    def fn(g):
        go = 3.4 * k(g) + 0.030 * g
        z = 9.0 - (z0 + go * (1 - 0.5 * rr ** 2)) % 9.0 + 0.9
        swirl = a + 0.10 * g * (0.4 + 0.3 * rr)
        v = np.stack([0 * z, 0 * z, size * (1 + 9 * abs(k(g + 1) - k(g - 1)))], 1)
        return np.stack([rr * np.cos(swirl), rr * np.sin(swirl), z], 1), size, v
    W.beads(S, "mist_drops", fn, Q.col("cold_mist", (0.80, 0.90, 1.0), rough=0.3, glow=0.35), 2)


# ================================================================ C09: cẳng tay
ORG, SC = np.array((-0.232, -0.098, 0.925)), 14.0
MUSCLES = ("right flexor carpi radialis", "right palmaris longus", "right flexor digitorum superficialis", "right flexor digitorum profundus", "humeral head of right flexor carpi ulnaris", "ulnar head of right flexor carpi ulnaris", "right brachioradialis", "right flexor pollicis longus", "humeral head of right pronator teres", "right extensor carpi radialis longus")


def _arm(p):
    return (np.asarray(p, float) - ORG) * SC


def _squeeze(co, deg=1.0):
    """Bắp co: bụng cơ phồng ngang, co ngắn về phía khuỷu."""
    z = co[:, 2]
    t = np.clip((z - z.min()) / max(1e-6, z.max() - z.min()), 0, 1)
    edge = np.linspace(0, 1, 15)
    i = np.clip(np.digitize(t, edge) - 1, 0, 13)
    mid = np.array([co[i == j].mean(0) if (i == j).any() else (np.nan,) * 3 for j in range(14)])
    ok = ~np.isnan(mid[:, 0])
    c = np.stack([np.interp(t, (edge[:-1] + 1 / 28)[ok], mid[ok, a]) for a in (0, 1)], 1)
    belly = np.exp(-((t - 0.60) / 0.20) ** 2)
    out = co.copy()
    out[:, :2] = c + (co[:, :2] - c) * (1 + 0.24 * deg * belly)[:, None]
    out[:, 2] += 0.13 * deg * np.exp(-((t - 0.45) / 0.25) ** 2)
    return out


def forearm(S):
    f0, mus, stop = S.f("C09", 0), S.f("C09", "muscles"), S.f("C09", "stop")
    dive.through(S, f0, f0 + 24, (0.35, -2.75, 0.25), (0.0, 0.0, 0.05), tone="#d08a16", size=0.85, unit=14.0, layers=("web",), tilt=0.1)
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.0055, 0.0060), exposure=0.30)

    def pull(g, late=0.0):
        u = 0.0
        for a, up, k in ((f0 + 4, 5, 1.0), (mus - 6, 12, 0.72), (stop - 2, 24, 0.42)):  # mỗi lần co một chậm và yếu hơn
            u = max(u, k * beats.ease((g - a - late) / up) * (1 - beats.ease((g - a - late - up - 4) / (up * 1.3))))
        stiff = 0.40 * beats.ease((g - stop) / 40)                                  # cuối cùng cứng đờ, run nhẹ, không nhả ra hết
        return max(u, stiff) + 0.025 * math.sin(g * 1.9 + late) * beats.ease((g - mus) / 30)
    obs = []
    red = R.flesh(Q.tagged("cold_muscle"), (0.22, 0.020, 0.018), (0.60, 0.115, 0.085), fiber=(0, 0, 1), scale=12, bump=0.55, dist=0.010, rough=0.28, wet=0.85, sss=0.45, sss_scale=0.05)
    _tendon(red)
    have = [n for n in MUSCLES if n in A._table()]
    for i, n in enumerate(have):
        ob, co = bring(f"bundle{i}", [n], red, _arm, sub=1)
        z = co[:, 2]
        t = (z - z.min()) / (z.max() - z.min())
        ob.data.attributes.new("gân", "FLOAT", "POINT").data.foreach_set("value", np.clip(np.maximum((0.34 - t) / 0.16, (t - 0.93) / 0.08), 0, 1).astype(np.float32))
        BK.shape(S, ob, "pull", _squeeze(co), lambda g, i=i: max(0.0, pull(g, 2.0 * (i % 4))))
        obs.append(ob)
    bone = R.flesh(Q.tagged("rib"), (0.62, 0.50, 0.36), (0.90, 0.80, 0.64), scale=8, bump=0.3, dist=0.01, rough=0.45, wet=0.5, sss_scale=0.05)
    bring("bones", ["right radius", "right ulna"], bone, _arm, sub=1)
    a, zz = np.meshgrid(np.linspace(-0.25, math.pi + 0.25, 70), np.linspace(-3.4, 3.4, 90))          # nền: mỡ và cân bọc quanh cẳng tay
    rr = 2.5 + 0.22 * np.sin(a * 5 + zz) + 0.12 * np.sin(zz * 4.3 + a * 3) + 0.07 * np.sin(a * 17 + zz * 9)
    wrap = R.flesh(Q.tagged("arm_fat"), (0.30, 0.105, 0.040), (0.62, 0.33, 0.14), scale=5, bump=0.5, dist=0.04, rough=0.32, wet=0.8, sss_scale=0.10)
    BK.mesh("arm_wrap", np.stack([rr * np.cos(a), rr * np.sin(a) * 0.9, zz], -1), BK.grid_faces(90, 70, False), wrap)
    warm = BK.lamp((-2.2, -2.6, 1.8), (0, 0, 0), 95, (1.0, 0.80, 0.66), 0.9)
    cold = BK.lamp((2.4, -2.4, 0.6), (0, 0, 0), 60, (0.42, 0.64, 1.0), 1.1)
    S.value(warm.data, "energy", lambda g: 95 - 62 * beats.ease((g - f0 - 8) / 50))
    S.value(cold.data, "energy", lambda g: 20 + 85 * beats.ease((g - f0 - 8) / 50))
    BK.lamp((0.3, 2.4, 1.0), (0, 0, 0), 46, (1.0, 0.40, 0.28), 1.0)


def _tendon(m):
    """Hai đầu cơ chuyển thành gân trắng ngà (thuộc tính `gân`)."""
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(BK.attr(nt, "gân"), mix.inputs[0])
    nt.links.new(src, mix.inputs[6])
    mix.inputs[7].default_value = (0.78, 0.70, 0.60, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])


STAGES = {"lungs": lungs, "airway": airway, "forearm": forearm}
