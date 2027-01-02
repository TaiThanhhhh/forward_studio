"""Các cảnh trên đồi của phim `horse`: người chạy ngang vai ngựa (C01), nhìn từ cao (C03), ngựa ì ạch toả nhiệt (C10), cận da (C11), trạm nước và nhiệt kế (C14), hoàng hôn bên máng (C20)."""
import math

import bpy
import downhill_kit as DK
import horse_gait as G
import horse_land as L
import horse_tack as T
import joins
import moves
import numpy as np
import places_kit as P
import props as Q
import real
import rig as R
import treadmill_kit as TK
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
LAND = L.LAND


def duo(S, f0, *, speed=3.7, gain=0.45, horse_y=0.0, gap=0.45, extra=None, horse=None, ryl=(0.0, -6.0, 1.9), **kw):
    """Ngựa có người cưỡi và người chạy trên cùng lối; tới khung f0 thì người chạy đúng ngang vai ngựa. Trả về (nhịp ngựa, người chạy, người cưỡi, lời giải)."""
    go = L.steed(y0=horse_y, f0=f0, speed=speed, **(horse or {}))
    solve = G.tracks(S, go)
    man = L.man(y0=horse_y - gap, f0=f0, speed=speed + gain, **kw)
    if extra:
        man = extra(man)
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("strain", 0.55), "jaw": 0.25}, 0)], **man)
    ride = T.rider(go, solve, look=ryl)
    S.track("run", man.at)
    S.track("pair", lambda g: (man.at(g) + solve(g)["body"] @ V3((0, -0.45, 0))) / 2 * 1.0 + V3((0, 0, 1.0)) - V3((0, 0, (solve(g)["body"] @ V3((0, -0.45, 0))).z / 2)))
    return go, man, ride, solve


def mount(S, go, ride, *, coat="bay", name="horse", look=None, keys=None, pad=(0.50, 0.49, 0.45), who="ride", **kw):
    """Dựng con ngựa, yên cương; người cưỡi đã khai báo trước bằng S.person(who)."""
    h = G.build(S, go, name, coat, **kw)
    T.tack(S, h, pad=pad, reins=T.holds(ride, h))
    return h


def face_light(S, man, power=42, at=(-1.7, -1.9, 2.3)):
    """Một đèn mềm chạy theo người, lệch hẳn một bên mặt."""
    return DK.fill(S, man, at=at, power=power, color=(1.0, 0.90, 0.78), size=1.1, name="facekey")


def shade_sheet(S, shot, edge, *, color=(0.004, 0.005, 0.007), dense=1.0, way=(-1, 0), span=12, size=0.20):
    """Bóng mây (hoặc nắng loé, hơi nóng) tràn qua ống kính: mảng đặc ở giữa, mờ dần ở mép trước và sau."""
    n = Q.tagged(f"veil_{shot}{edge}")
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, tr, em, tc, sep = (nt.nodes.new(q) for q in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeTexCoord", "ShaderNodeSeparateXYZ"))
    em.inputs[0].default_value = (*color, 1)
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    ripple = P._m(nt, "MULTIPLY_ADD", R._noise(nt, tc.outputs["Object"], 26, 4, 0.55), 0.05, -0.025)
    d = P._m(nt, "ABSOLUTE", P._m(nt, "ADD", sep.outputs["X" if way[0] else "Y"], ripple))
    soft = P._m(nt, "SUBTRACT", 1.0, P._m(nt, "DIVIDE", P._m(nt, "SUBTRACT", d, 0.045), size - 0.065), clamp=True)
    nt.links.new(P._m(nt, "MULTIPLY", P._m(nt, "POWER", soft, 1.4), dense), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.cycles.emission_sampling = "NONE"
    ob = R.mesh_from(f"veil_{shot}{edge}", [(-size, -size, 0), (size, -size, 0), (size, size, 0), (-size, size, 0)], [(0, 1, 2, 3)], m)
    ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False
    return joins.sweep(S, ob, shot, edge, far=0.060, path=(0.235, 0.0), spin=0.0, span=span, way=way)


# ================================================================ C01 và khung lặp cuối C20
def _pass(S, f0, a, b):
    """f0 = khung người chạy ngang đúng vai ngựa; a..b = đoạn hiện trên hình."""
    go, man, ride, solve = duo(S, f0, horse={"neck": (0.12, 0.0, 0.0)})
    S.person("ride", look=L.RIDE, keys=[(a + 30, {"look": (-1.6, -3.4, 1.55), **moves.mood("surprise", 0.45)}, 9)], **ride)
    hits = L.kicks(S, "h", go, a, b)
    if S.ghost:
        return
    S.shutter = 0.20
    L.moor(S, "noon", center=(0, 0))
    mount(S, go, ride, wet=lambda _g: 0.25)
    DK.cloth(S, "run", man)
    DK.squash(S, "run", man)
    DK.spray(S, man, a, b, chips=10, puffs=2, r=0.12)
    dust(S, hits, a, b)
    face_light(S, man)
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.8)


def dust(S, hits, a, b, *, r=0.20, color=(0.42, 0.31, 0.21), k=0.34, name="hoofdust", per=2, back=1.1, life=0.9):
    """Bụi đất khô bốc theo móng, kéo về sau."""
    rnd = R.rng(4)
    spots = [(g + rnd.uniform(0, 2), p + V3((rnd.uniform(-0.1, 0.1), rnd.uniform(0, 0.25), 0.05)), V3((rnd.uniform(-0.5, 0.5), rnd.uniform(0.2, back), rnd.uniform(0.25, 0.8))), r * rnd.uniform(0.7, 1.4)) for g, _q, p in hits if a - 20 <= g <= b for _ in range(per)]
    DK.cloud(S, spots, lambda g: g, name=name, mat=DK.puff_mat(name, color, k), life=life)


def pass_(S):
    _pass(S, S.f("C01", 1.0), S.f("C01", 0), S.f("C01", 1.0))


def again(S):
    """Đuôi C20: đúng cú chạy của C01, dừng lại ở đúng khung đầu phim."""
    end = S.f("C20", 1.0)
    _pass(S, end + S.f("C01", 1.0) - S.f("C01", 0), S.f("C20", "pack"), end)


# ================================================================ C03: từ trên cao
def far(S):
    a, b = S.f("C03", 0), S.f("C03", 1.0)
    go, man, ride, _solve = duo(S, a + 60, speed=3.6, gain=0.30, gap=1.3)
    S.person("ride", look=L.RIDE, extra=True, **ride)
    if S.ghost:
        return
    S.shutter = 0.25
    L.moor(S, "noon", near=13.0)
    mount(S, go, ride, voxel=0.010, hairs=0.3)
    sd, d = P.toward(L.SKY["noon"]["sun"]), 150.0
    k = Kit()
    rnd = np.random.default_rng(5)
    for i, (x, y, rr) in enumerate(((0, 0, 34), (34, 16, 26), (-32, 10, 24), (12, -26, 22), (-18, -22, 20), (48, -10, 18))):
        w = 1 + 0.20 * np.sin(np.linspace(0, tau, 40, endpoint=False) * 3 + i) + 0.10 * rnd.uniform(-1, 1, 40)
        k.add([(x + rr * w[j] * math.cos(t), y + rr * w[j] * math.sin(t), 0.2 * i) for j, t in enumerate(np.linspace(0, tau, 40, endpoint=False))], [tuple(range(40))], Q.col("cloudgobo", (0.5, 0.5, 0.5)), False)
    ob = k.ob("cloudshadow")
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = False
    S.move(ob, lambda g: sd * d + V3((95 - 120 * (g - a) / (b - a), 40 - 40 * (g - a) / (b - a), 0)))
    for li in (o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type == "SUN"):
        li.data.angle = math.radians(3.0)
    shade_sheet(S, "C03", "out", span=13)
    tape = joins.sheet("tapefly_C03in", Q.fabric("finish_tape", (0.62, 0.045, 0.035), 500), rough=0.010, seed=5)
    joins.sweep(S, tape, "C03", "in", tilt=(0.1, 0, 0.35))
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.9)


# ================================================================ C10: cỗ máy nóng
def heat_mat(name, k=0.55, color=(1.0, 0.96, 0.90)):
    """Hơi nước mỏng bốc từ lưng ngựa: sáng khi ngược nắng, tan ở mép."""
    return DK.puff_mat(name, color, k)


def rising(S, name, at, a, b, *, every=3.0, k=0.16, r=0.30, v=(0.1, 0.9, 0.75), spread=(0.16, 0.45), life=1.5, seed=3):
    """Cụm hơi bốc liên tục từ một chỗ đang chuyển động."""
    rnd, spots = R.rng(seed), []
    for g in np.arange(a - 30 * life, b, every):
        spots.append((g, at(g) + V3((rnd.uniform(-1, 1) * spread[0], rnd.uniform(-1, 1) * spread[1], 0)), V3(v) + V3((rnd.uniform(-0.2, 0.2), rnd.uniform(-0.3, 0.3), rnd.uniform(-0.15, 0.25))) - V3((0, 1.6, 0)), r * rnd.uniform(0.6, 1.3)))
    DK.cloud(S, spots, lambda g: g, name=name, mat=heat_mat(name, k), life=life)


def beside(S):
    a, b, pat = S.f("C10", 0), S.f("C10", 1.0), S.f("C10", "shed")
    go, man, ride, solve = duo(S, a + 60, speed=2.9, gain=0.12, gap=0.25, horse={"neck": (0.34, 0.0, -0.10), "tired": 0.55, "stride": 2.3}, cadence=164)
    ride = T.pat(ride, type("H", (), {"solve": staticmethod(solve)}), pat - 14, pat + 32, "R")
    S.person("ride", look=L.RIDE, keys=[(pat - 20, {"look": (-0.5, -1.1, 1.3), **moves.mood("doubt", 0.6)}, 9)], **ride)
    S.track("withers", lambda g: solve(g)["body"] @ V3((0, -0.35, 1.55)))
    if S.ghost:
        return
    S.shutter = 0.20
    L.moor(S, "hot")
    h = mount(S, go, ride, wet=lambda _g: 1.0, breath=(1.9, 1.0), fur=90000)
    lather(S, h)
    DK.cloth(S, "run", man)
    DK.squash(S, "run", man)
    rising(S, "backsteam", lambda g: solve(g)["body"] @ V3((0, 0.30, 1.56)), a, b)
    face_light(S, man, 40)
    import horse_inside as HI  # noqa: PLC0415
    HI.skin_join(S, "C10", "in")
    shade_sheet(S, "C10", "out", color=(0.80, 0.76, 0.70), way=(0, 1), span=14)
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.8)


def lather(S, h, seed=6):
    """Bọt mồ hôi trắng mép lót yên, sau dây cương và trước ngực."""
    rnd, tree, k = np.random.default_rng(seed), T._tree(h), Kit()
    foam = Q.grain("foam", (0.62, 0.60, 0.56), (0.86, 0.85, 0.82), scale=400, bump=0.8, dist=0.002, rough=0.45)
    for s in (-1, 1):
        for _ in range(150):
            if rnd.random() < 0.62:
                y, a = rnd.choice((-0.418, 0.178)) + rnd.normal(0, 0.010), s * rnd.uniform(0.75, 1.50)
            else:
                y, a = rnd.uniform(-0.41, 0.17), s * (1.445 + abs(rnd.normal(0, 0.035)))
            p = T._polar(tree, y, a, 0.0005)
            r = 0.0035 + 0.0065 * rnd.random() ** 2
            k.ball(p, r, foam, 8, (0.7, 1.4, 1.0))
    S.move(k.ob(f"{h.name}_foam"), lambda g: h.solve(g)["body"])


# ================================================================ C11: nhỏ hơn, gần như trần
def bare(S):
    a = S.f("C11", 0)
    slow = 0.45
    go = L.steed(y0=1.5, f0=a, speed=3.3, dx=1.5)
    man = L.man(y0=0.0, f0=a, speed=3.5, clock=lambda g: a + (g - a) * slow, look=(0.1, -7, 1.35))
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("strain", 0.4), "jaw": 0.22}, 0)], **man)
    S.track("run", man.at)
    S.track("nape", lambda g: S.bone("run", "neck", g) @ V3((0.0, 0.060, 1.475)))
    J = moves.J
    S.track("fore", lambda g: S.bone("run", "foreL", g) @ (J["elL"].lerp(J["wrL"], 0.45)))
    del go
    if S.ghost:
        return
    S.shutter = 0.25
    S.near = 0.004
    L.moor(S, "noon", flock=False)
    DK.cloth(S, "run", man)
    TK.sweat_beads(S, "bead", "run", count=30, run=3, wet=0.5)
    beads_on(S, "run", ("neck", "chest"), (1.36, 1.50), 120)
    beads_on(S, "run", ("foreL",), None, 90, limb="L")
    face_light(S, man, 36, at=(1.6, 1.5, 2.3))
    import horse_inside as HI  # noqa: PLC0415
    HI.skin_join(S, "C11", "out")
    shade_sheet(S, "C11", "in", color=(0.80, 0.76, 0.70), way=(0, 1), span=12)
    real.mood(bpy.context.scene, man.at(a + 40) + V3((0, 0, 1.6)), world=0.8)


def beads_on(S, who, bones, zr, n, *, limb=None, seed=3):
    """Giọt mồ hôi li ti dính đúng da (cổ, tay): lấy điểm trên lưới da, gắn vào xương gần nhất."""
    rnd = np.random.default_rng(seed)
    water = Q.glass("sweatdrop", (0.96, 0.97, 0.98), 1.33)
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(f"{who}:skin")]:
        me = ob.data
        co = np.array([tuple(v.co) for v in me.vertices])
        no = np.array([tuple(v.normal) for v in me.vertices])
        if limb:
            A, B = (np.array(moves.J[f"{q}{limb}"]) for q in ("el", "wr"))
            u = ((co - A) @ (B - A)) / ((B - A) @ (B - A))
            ok = (u > 0.12) & (u < 0.85) & (np.linalg.norm(co - A - u[:, None] * (B - A), axis=1) < 0.06)
        else:
            ok = (co[:, 2] > zr[0]) & (co[:, 2] < zr[1]) & (co[:, 1] > 0.0) & (abs(co[:, 0]) < 0.11)
        idx = np.nonzero(ok)[0]
        if not len(idx):
            continue
        k = Kit()
        for i in rnd.choice(idx, min(n, len(idx)), replace=False):
            r = 0.0006 + 0.0012 * rnd.random() ** 2
            m = V3((0, 0, 1)).rotation_difference(V3(no[i])).to_matrix().to_4x4()
            k.ball((0, 0, 0), r, water, 10, (1, 1, 0.62), mx=Matrix.Translation(V3(co[i])) @ m)
        d = k.ob(f"dew_{bones[0]}")
        d.visible_shadow = False
        S.move(d, lambda g: S.bone(who, bones[0], g))


# ================================================================ C14: thêm một độ
def gauge(k, at, h=0.34, *, board=(0.62, 0.58, 0.50)):
    """Nhiệt kế rượu đỏ trên tấm gỗ sơn, vạch chia và số độ C. Gốc ở chân tấm gỗ. Trả về (đáy cột, đỉnh thang)."""
    wood, ink, glass, red = Q.grain("thermo_wood", tuple(c * 0.8 for c in board), board, scale=5, axis=(9, 9, 0.7), bump=0.3, dist=0.001, rough=0.6), Q.col("thermo_ink", (0.02, 0.018, 0.016), rough=0.6), Q.clear_glass("thermo_glass"), Q.col("thermo_red", (0.55, 0.012, 0.010), rough=0.2, coat=0.8)
    x, y, z = at
    k.box((0.085, 0.014, h), (x, y, z + h / 2), wood, 0.006)
    k.tube([(x, y - 0.012, z + 0.045), (x, y - 0.012, z + h - 0.03)], 0.0048, glass, n=14).ball((x, y - 0.013, z + 0.040), 0.0095, red, 18)
    for i in range(21):
        zz = z + 0.07 + (h - 0.12) * i / 20
        w = 0.016 if i % 5 == 0 else 0.009
        for s in (-1, 1):
            k.box((w, 0.0012, 0.0011 if i % 5 else 0.0018), (x + s * (0.008 + w / 2), y - 0.0078, zz), ink)
    return V3((x, y - 0.012, z + 0.045)), z + 0.07, h - 0.12


def digits(name, rows, size=0.014):
    """Số in trên vật: rows = [(chuỗi, chỗ)], mặt chữ quay về −y."""
    ink = Q.col("print_ink", (0.02, 0.018, 0.016), rough=0.6)
    out = []
    for i, (s, at) in enumerate(rows):
        cu = bpy.data.curves.new(Q.tagged(f"{name}{i}"), "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = s, size, "CENTER", "CENTER", 0.0003
        cu.materials.append(ink)
        ob = Q.put(f"{name}{i}", cu)
        ob.location, ob.rotation_euler = at, (math.pi / 2, 0, 0)
        out.append(ob)
    return out


POST = V3((1.02, -5.6, 0))


def column(S, base, level, name="alcohol"):
    """Cột rượu đỏ: level(khung) = cao độ đỉnh."""
    ob = Kit().tube([(0, 0, 0), (0, 0, 1)], 0.0026, Q.col("thermo_red", (0.55, 0.012, 0.010), rough=0.2, coat=0.8), n=12).ob(name)
    S.move(ob, lambda g: Matrix.Translation(base) @ Matrix.Diagonal((1, 1, max(0.001, level(g) - base.z), 1)), scale=True)


def heat(S):
    """Trạm nước trên đồi: nhiệt kế nhích lên, phía sau người và ngựa chậm dần, ngựa chậm hơn hẳn."""
    a, deg, slow, horses, b = S.f("C14", 0), S.f("C14", "degree"), S.f("C14", "slowed"), S.f("C14", "horses"), S.f("C14", 1.0)
    fs = np.arange(a - 200, b + 60)
    vh = np.interp(fs, (a, slow, horses, horses + 30, b + 40), (3.0, 2.7, 1.9, 1.15, 1.0))
    sh = np.concatenate([[0], np.cumsum(vh[:-1] / 30)])
    z0 = float(np.interp(a, fs, sh))
    dist = lambda g: float(np.interp(g, fs, sh)) - z0  # noqa: E731
    go = L.steed(y0=6.6, f0=a, kind="walk", dist=dist, dx=0.9, neck=(0.42, 0.0, -0.12), tired=0.8, stride=1.75)
    solve = G.tracks(S, go)
    man = L.man(y0=6.4, f0=a, speed=2.55, cadence=158, effort=0.8, dx=-0.75, look=(0.1, -5, 0.9))
    S.person("run", look=L.RUN, keys=[(0, {**moves.mood("tired", 0.9), "jaw": 0.3}, 0)], **man)
    ride = T.rider(go, solve, look=(0, -4.5, 1.2))
    S.person("ride", look=L.RIDE, keys=[(0, moves.mood("tired", 0.7), 0)], **ride)
    S.track("run", man.at)
    z = LAND.z(POST.x + float(LAND.way(POST.y)), POST.y)
    spot = V3((POST.x + float(LAND.way(POST.y)) - 1.0, POST.y, z + 1.28))
    S.track("thermo", lambda _g: spot + V3((0, 0, 0.17)))
    if S.ghost:
        return
    S.shutter = 0.22
    L.moor(S, "hot", walls=False)
    mount(S, go, ride, wet=lambda _g: 1.0, breath=(2.2, 1.2))
    DK.cloth(S, "run", man)
    DK.squash(S, "run", man)
    k = Kit()
    post = Q.grain("water_post", (0.17, 0.11, 0.065), (0.36, 0.25, 0.16), scale=5, axis=(8, 8, 0.7), bump=0.5, dist=0.004, rough=0.85)
    k.box((0.095, 0.095, 1.9), (spot.x, spot.y + 0.060, z + 0.85), post, 0.008)
    base, lo, span = gauge(k, spot)
    k.ob("thermopost")
    digits("deg", [(str(d), (spot.x - 0.033, spot.y - 0.0085, lo + span * i / 4)) for i, d in enumerate((0, 10, 20, 30, 40))] + [("\u00b0C", (spot.x + 0.030, spot.y - 0.0085, lo + span + 0.022))], 0.0135)
    at = lambda c: lo + span * c / 40  # noqa: E731
    column(S, base, lambda g: at(24 + 3.2 * (1 - math.exp(-max(0.0, g - a) / 26)) + 3.0 * R_ease((g - deg) / 50)))
    water_table(S, spot + V3((-0.75, 0.55, 0)), z)
    rising(S, "backsteam", lambda g: solve(g)["body"] @ V3((0, 0.30, 1.56)), a, b, k=0.13)
    face_light(S, man, 40)
    shade_sheet(S, "C14", "out", color=(2.4, 2.05, 1.5), way=(-1, 0), span=12)
    real.mood(bpy.context.scene, man.at((a + b) / 2) + V3((0, 0, 1.6)), world=0.8)


def R_ease(u):
    import beats  # noqa: PLC0415
    return beats.ease(u)


def water_table(S, at, z):
    """Bàn gấp với cốc giấy, bình nước, xô và miếng bọt biển."""
    k = Kit()
    cloth, paper, tank, leg = Q.fabric("station_cloth", (0.10, 0.23, 0.42), 300), Q.col("station_cup", (0.80, 0.79, 0.75), rough=0.7), Q.col("station_tank", (0.72, 0.34, 0.05), rough=0.35, coat=0.3), Q.col("station_leg", (0.30, 0.30, 0.31), rough=0.35, metal=0.9)
    k.box((1.15, 0.58, 0.035), (at.x, at.y, z + 0.76), cloth, 0.006).box((1.17, 0.012, 0.34), (at.x, at.y - 0.295, z + 0.60), cloth, 0.004)
    for sx in (-0.5, 0.5):
        for sy in (-0.2, 0.2):
            k.tube([(at.x + sx, at.y + sy, z + 0.75), (at.x + sx * 1.02, at.y + sy, z - 0.05)], 0.012, leg, n=8)
    rnd = R.rng(3)
    for i in range(14):
        x, y = at.x - 0.48 + 0.10 * (i % 7) + rnd.uniform(-0.01, 0.01), at.y - 0.20 + 0.12 * (i // 7)
        k.lathe([(0.026, 0), (0.036, 0.095), (0.034, 0.095), (0.025, 0.004), (0, 0.004)], paper, (x, y, z + 0.778), n=20)
    k.lathe([(0, 0), (0.145, 0), (0.155, 0.02), (0.155, 0.36), (0.13, 0.40), (0, 0.41)], tank, (at.x + 0.38, at.y + 0.08, z + 0.778), n=32)
    k.ob("station")


# ================================================================ C20: hoàng hôn bên máng nước
def trough(S):
    """Đỉnh đồi lúc mặt trời thấp: ngựa cúi uống ở máng đá, người chạy vốc nước uống cạnh nó, rồi cả hai ngẩng nhìn con đường còn dài."""
    a, hot = S.f("C20", 0), S.f("C20", "hottest")
    up = lambda g: R_ease((g - (hot - 8)) / 26)  # noqa: E731
    go = G.Rest((0.95, 0.20), 38, ground=LAND.z, pose=lambda g: (1.62 - 1.42 * up(g), 0.0 + 0.10 * up(g), 0.30 - 0.30 * up(g) + 0.03 * math.sin(g * 0.35) * (1 - up(g))), cocked="HR")
    G.tracks(S, go)
    mz = LAND.z(-0.62, 0.05)
    m = moves.stand("tired", seed=5, at=(-0.62, 0.05, mz), yaw=-28, look=(-0.4, -2.2, 0.9))
    sip = lambda g: R_ease((g - a + 14) / 16) * (1 - R_ease((g - hot + 16) / 20))  # noqa: E731
    mouth = lambda g: m["root"](g) @ V3((0, -0.155, 1.475))  # noqa: E731
    rest = {q: (lambda g, x=x: m["root"](g) @ V3((x * 0.20, -0.22, 1.02))) for q, x in (("R", -1), ("L", 1))}
    for q, x in (("R", -1), ("L", 1)):
        # nhịp tay: vốc nước đưa lên miệng chậm, đường cong, tay trái trễ 3 khung; không có cú chạm mạnh
        sq = lambda g, late=3 * (x > 0): sip(g - late)  # noqa: E731
        pt = lambda g, q=q, x=x, sq=sq: rest[q](g).lerp(mouth(g) + V3((0.030 * x, 0, -0.02)), sq(g)) + V3((0, 0, 0.05 * math.sin(math.pi * sq(g))))  # noqa: E731
        m = m.but(q, **moves.hand_on(pt, q, had=(-x * 0.55, -0.45, 0.65), hap=(-x * 0.1, 0.75, 0.55), root=m["root"], body=m.pose, curl=0.45, w=lambda g, sq=sq: 0.15 + 0.85 * sq(g)))
    S.person("run", look=L.RUN, keys=[(0, moves.mood("tired", 0.6), 0), (hot - 12, {"look": (-1.6, -7, 1.55), **moves.mood("relief", 0.7)}, 12)], **m)
    S.track("run", lambda _g: V3((-0.62, 0.05, mz)))
    if S.ghost:
        return
    L.moor(S, "dusk")
    h = G.build(S, go, "horse", "bay", wet=lambda _g: 0.35, breath=(0.5, 0.7), fur=60000)
    T.tack(S, h)
    tank(S, V3((-0.10, -0.92, LAND.z(-0.10, -0.92))), a, hot)
    import horse_track as HT  # noqa: PLC0415
    joins.gust(S, "C20", "in", HT.dusty(), n=520, size=(0.002, 0.012), seed=9)
    shade_sheet(S, "C20", "in", color=(0.33, 0.235, 0.145), dense=0.985, span=12)
    P.soft((-2.6, -2.0, 2.2), (-0.6, 0, 1.4), 70, (1.0, 0.72, 0.48), 1.2)
    P.soft((2.6, 2.2, 2.6), (0.6, 0, 1.3), 60, (0.60, 0.72, 1.0), 1.8)
    real.mood(bpy.context.scene, V3((-0.62, 0.0, mz + 1.6)), world=0.8)


def tank(S, at, a, hot):
    """Máng đá dài đầy nước, mặt nước gợn quanh mõm ngựa."""
    import belly_water as W  # noqa: PLC0415
    stone = Q.grain("trough_stone", (0.17, 0.155, 0.13), (0.42, 0.39, 0.33), scale=9, bump=0.8, dist=0.012, rough=0.95)
    k = Kit()
    w, d, h = 1.70, 0.62, 0.56
    k.box((w, 0.09, h), (0, -d / 2, h / 2 - 0.03), stone, 0.03).box((w, 0.09, h), (0, d / 2, h / 2 - 0.03), stone, 0.03).box((0.09, d, h), (-w / 2 + 0.04, 0, h / 2 - 0.03), stone, 0.03).box((0.09, d, h), (w / 2 - 0.04, 0, h / 2 - 0.03), stone, 0.03).box((w - 0.05, d, 0.12), (0, 0, 0.05), stone, 0.02)
    ob = k.ob("trough")
    ob.location, ob.rotation_euler = at, (0, 0, 0.10)
    xs, ys = np.linspace(-w / 2 + 0.07, w / 2 - 0.07, 120), np.linspace(-d / 2 + 0.04, d / 2 - 0.04, 46)
    lvl, c = h - 0.11, (0.32, 0.02)

    def waves(X, Y, g):
        r = np.hypot(X - c[0], Y - c[1])
        on = 1 - R_ease((g - hot) / 40)
        return 0.0045 * on * np.sin(r * 46 - g * 0.55) * np.exp(-r * 2.6) + 0.0012 * np.sin(X * 21 + g * 0.16) * np.sin(Y * 17 - g * 0.11)
    wt = W.pond(S, "troughwater", xs, ys, waves, W.surface(S, "trough_water", (0.55, 0.62, 0.55), ripple=0.15))
    wt.location, wt.rotation_euler = at + V3((0, 0, lvl)), (0, 0, 0.10)


STAGES = {"pass": pass_, "again": again, "far": far, "beside": beside, "bare": bare, "heat": heat, "trough": trough}
