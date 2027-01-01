"""Ghế gỗ cạnh hố than của phim `coals`: soi gan bàn chân bằng kính lúp, ngâm chân vào xô nước, vòm chân ửng đỏ có nốt phồng. C02, C15, C16.

Người ngồi ở (0, −3.95) quay mặt về −y, hố than sáng sau lưng; người khám ngồi đối diện trên thùng gỗ."""
import math

import bpy
import coals_kit as K
import coals_pit as C
import inner
import moves
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from moves import mood
from places_kit import grain, imported
from props import col, Kit

FLOOR, SEAT = -0.105, 0.44
SITTER = Vector((0.0, -3.95, FLOOR))
HEAT = {**K.WALKER, "skin": "#d9a98a", "hair": "#3a2a1d", "top": "tee:#5f6b5c", "bottom": "shorts:#4a4438"}


def raised(q="R", up=0.50, far=0.735, x=0.085, tip=-80, lean=6, look=(0, -0.9, 0.5)):
    """Ngồi, một chân duỗi ra trước để lộ gan bàn chân."""
    s = moves.seat_pose(SEAT, K.SOLE, lean=lean, look=look)
    sx = -1 if q == "R" else 1
    return {**s, f"ft{q}": (sx * x, -far, up), f"ftr{q}": (tip, 0, 0)}


def sitter(S, name, look, pose, keys, drive=None):
    m = moves.Move(pose, drive or {}, lambda _g: Matrix.Translation(SITTER))
    S.person(name, look=look, keys=keys, **m)
    return m


def bench():
    """Ghế băng ván gỗ cũ, bốn chân chéo."""
    w = grain("bench_wood", (0.075, 0.048, 0.030), (0.25, 0.175, 0.110), scale=9, axis=(1, 7, 7), bump=0.8, dist=0.004, rough=0.8)
    k = Kit()
    for i, y in enumerate((-0.135, 0.005, 0.145)):
        k.box((1.52 - 0.02 * i, 0.132, 0.036), (0.01 * i, y + 0.02, SEAT - 0.018), w, 0.006)
    for x in (-0.60, 0.60):
        k.box((0.05, 0.36, 0.05), (x, 0.02, SEAT - 0.061), w, 0.005)
        for y in (-0.12, 0.16):
            k.tube([(x, y, SEAT - 0.05), (x * 1.04, y * 1.35, 0.0)], 0.024, w, n=8)
    k.ob("bench", None, tuple(SITTER))


def skins(who):
    return [o for o in bpy.data.objects if o.name.startswith(f"{who}:") and o.type == "MESH" and o.data.attributes.get("flush")]


def soles(who, *, ash=1.0, red=None):
    """Gan bàn chân sau khi đi trên than: lấm tro xám đen bám ở chỗ tì; red = "R"/"L" → vòm chân ửng đỏ."""
    done = set()
    for ob in skins(who):
        c = inner.co_of(ob)
        low = np.clip((-0.045 - c[:, 2]) / 0.022, 0, 1)
        press = np.zeros(len(c))
        for q, s in (("R", -1), ("L", 1)):
            b, an = moves.J[f"ball{q}"], moves.J[f"ankle{q}"]
            press += np.exp(-((c[:, 0] - b.x) ** 2 / 0.0022 + (c[:, 1] - b.y) ** 2 / 0.0016)) + np.exp(-((c[:, 0] - an.x) ** 2 + (c[:, 1] - an.y - 0.03) ** 2) / 0.0011)
            if q == red:
                x, y = b.lerp(an, 0.52).x - s * 0.018, b.lerp(an, 0.52).y
                hot = np.exp(-((c[:, 0] - x) ** 2 / 0.00075 + (c[:, 1] - y) ** 2 / 0.0018)) + 0.8 * np.exp(-((c[:, 0] - b.x + s * 0.020) ** 2 + (c[:, 1] - b.y + 0.045) ** 2) / 0.00016)
                inner.write(ob, "scald", np.clip(hot, 0, 1) * np.clip(low * 1.5, 0, 1))
        inner.write(ob, "ash", np.clip(low * (0.25 + 0.95 * press), 0, 1) * ash)
        for sl in ob.material_slots:
            m = sl.material
            if m and m.name.split(":")[-1].split(".")[0].endswith("skin") and m.name not in done:
                done.add(m.name)
                _soot(m)


def _soot(m):
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    co = R._coords(nt, (1, 1, 1))
    a, b = R._noise(nt, co, 60, 5, 0.65), R._noise(nt, co, 420, 4, 0.7)
    k = P._m(nt, "MULTIPLY", K._attr(nt, "ash"), P._m(nt, "ADD", P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", a, 0.40), 3.2, clamp=True), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", b, 0.55), 1.6, clamp=True)), clamp=True)
    old = p.inputs["Base Color"].links[0].from_socket
    red = P._mix(nt, P._m(nt, "MULTIPLY", K._attr(nt, "scald"), P._m(nt, "ADD", 0.45, P._m(nt, "MULTIPLY", a, 0.8)), clamp=True), old, (0.62, 0.085, 0.060))
    soot = P._mix(nt, b, (0.030, 0.027, 0.025), (0.24, 0.225, 0.21))
    nt.links.new(P._mix(nt, P._m(nt, "MULTIPLY", k, 0.78), red, soot), p.inputs["Base Color"])


def on_sole(S, who, q, x, y, ob, lift=0.0):
    """Gắn vật nhỏ lên gan bàn chân tại điểm (x, y) của dáng đứng gốc; trục −z của vật hướng ra ngoài."""
    best = None
    for sk in skins(who):
        me = sk.data
        hit = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(f.vertices) for f in me.polygons]).ray_cast(Vector((x, y, -0.4)), Vector((0, 0, 1)))
        if hit[0] and (best is None or hit[0].z < best[0].z):
            best = hit
    best = best or (Vector((x, y, -0.064)), Vector((0, 0, -1)))                    # kẽ ngón chân: không có da ngay dưới, vật kẹt lơ lửng giữa hai ngón
    turn = (-best[1] if best[1].z < 0 else best[1]).to_track_quat("Z", "Y").to_matrix().to_4x4()
    S.move(ob, lambda g: S.bone(who, f"foot{q}", g) @ Matrix.Translation(best[0] - Vector((0, 0, lift))) @ turn)


def crease(who, bl):
    """Kẽ giữa ngón cái và ngón trỏ: chỗ gan bàn chân lõm sâu nhất quanh đó."""
    me = max(skins(who), key=lambda o: len(o.data.vertices)).data
    tree = BVHTree.FromPolygons([tuple(v.co) for v in me.vertices], [tuple(f.vertices) for f in me.polygons])
    z = {x: (tree.ray_cast(Vector((x, bl.y - 0.040, -0.4)), Vector((0, 0, 1)))[0] or Vector((0, 0, 0))).z for x in np.arange(bl.x - 0.034, bl.x + 0.034, 0.001)}
    xs = list(z)

    def deep(i):                                                                    # kẽ thật: hai bên đều có ngón chân nhô ra hơn; mép ngoài bàn chân thì không
        left, right = [z[x] for x in xs[max(0, i - 13):i]], [z[x] for x in xs[i + 1:i + 14]]
        return min(z[xs[i]] - min(left), z[xs[i]] - min(right)) - 0.02 * abs(xs[i] - bl.x) if left and right else -1.0
    return float(xs[max(range(len(xs)), key=deep)])


def loupe(name="loupe", r=0.043):
    """Kính lúp 1935: thấu kính lồi khúc xạ thật, vành đồng, cán gỗ sừng. Trục nhìn = y, cán chúc −z."""
    root = Q.empty(name)
    brass, horn = col("loupe_brass", (0.55, 0.36, 0.13), rough=0.28, metal=1.0), grain("loupe_horn", (0.020, 0.012, 0.008), (0.10, 0.055, 0.028), scale=20, axis=(1, 1, 5), bump=0.1, dist=0.001, rough=0.3, coat=0.5)
    k = Kit().lathe([(r + 0.0055 + 0.0032 * math.cos(t) - 0.0032, 0.0045 * math.sin(t)) for t in np.linspace(0, math.tau, 15)], brass, axis="Y", n=72)
    k.tube([(0, 0, -r - 0.002), (0, 0, -r - 0.022)], 0.0040, brass, n=14)
    k.tube([(0, 0, -r - 0.018), (0, 0, -r - 0.030), (0, 0, -r - 0.085), (0, 0, -r - 0.118)], 0.0078, horn, n=16, radii=[0.75, 1.0, 1.12, 0.8])
    k.ob(f"{name}_body", root)
    m = bpy.data.materials.new("loupe_glass")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Transmission Weight"].default_value, p.inputs["IOR"].default_value, p.inputs["Roughness"].default_value = 1.0, 1.5, 0.0
    R_ = 0.150
    sag = lambda x: math.sqrt(R_ * R_ - x * x) - math.sqrt(R_ * R_ - r * r)  # noqa: E731
    xs = np.linspace(r, 0, 26)
    lens = Q.put(f"{name}_glass", Kit().lathe([*[(x, 0.0006 + sag(x)) for x in xs[::-1]], *[(x, -0.0006 - sag(x)) for x in xs]], m, axis="Y", n=72).mesh(f"{name}_glass"), root)
    lens.visible_shadow = False
    return root


def night(S, *, crowd=16):
    C.ground(S)
    K.bed(S, (-C.PX, C.PX), (-C.PY, C.PY), layers=1)
    K.fireglow(S, (-0.5, 0.5), (-2.0, 2.0), 60)
    C.folk(S, n=crowd, look=(0, 0, 0.8), gap=lambda x, y: y < -1.6)
    K.drift(S, (1.1, 4.0, 1.6), 40)
    bench()


# ================================================================ C02: soi gan bàn chân, không vết bỏng
def sole(S):
    f = lambda w, n=1: S.f("C02", w, n)  # noqa: E731
    a, off, burn = f(0.0), f("walks"), f("burn")
    wig = lambda g: 0.5 - 0.5 * math.cos(max(0.0, g - off) * 0.21)  # noqa: E731
    sitter(S, "bux", K.WALKER, raised(), [(a - 20, mood("calm", 0.6), 0), (off, mood("relief", 0.7), 10), (burn - 4, mood("joy", 0.6), 10)],
           {"+ftrR": lambda g: (1.0, (3.0 * wig(g), 0, 2.0 * wig(g)))})
    heel, face = S.joint("bux", "ankleR", a), Vector((SITTER.x - 0.085, SITTER.y - 0.735 - 0.075, FLOOR + 0.60))
    at = Matrix.Translation((-0.085, -5.46, FLOOR)) @ Matrix.Rotation(math.pi, 4, "Z")
    base = moves.seat_pose(0.36, 0.028, lean=34, look=(0, -0.60, 0.62))
    d = moves.Move(base, {}, lambda _g: at)
    eye = (Vector((0.41, -5.31, 0.78)) - face).normalized()                         # kính nằm đúng giữa ống kính máy quay và gan bàn chân
    glass = lambda g: face + eye * 0.105 + Vector((0.004 * math.sin(g * 0.07), 0, -0.062 + 0.062 * K.st((g - a - 6) / 40) + 0.003 * math.sin(g * 0.11)))  # noqa: E731
    d = d.but("R", **moves.hand_on(lambda g: glass(g) + Vector((0, 0, -0.118)), "R", had=(0.55, -0.55, 0.62), hap=(0.80, 0.30, -0.45), root=lambda _g: at, curl=0.92, down=(-0.5, 0.1, -0.8), body=d.pose))
    d = d.but("L", **moves.hand_on(lambda _g: heel + Vector((-0.004, 0.030, -0.070)), "L", had=(-0.10, -0.92, 0.25), hap=(-0.10, 0.25, 0.96), root=lambda _g: at, curl=0.55, down=(0.5, 0.1, -0.8), body=d.pose, hold=True))
    S.person("doc", look={**K.DOC, "belt": False}, keys=[(a - 20, mood("focus", 0.8), 0), (off + 6, mood("doubt", 0.6), 8), (burn - 6, mood("awe", 0.8), 8)], **d)   # cúi lưng thì thắt lưng lòi qua vạt áo
    S.track("sole", lambda _g: face)
    S.track("glass", glass)
    if S.ghost:
        return
    night(S)
    soles("bux")
    imported("wooden_crate_01", 0.80, (-0.085, -5.50, FLOOR), 0.06)
    lp = loupe()
    S.move(lp, lambda g: Matrix.Translation(glass(g)) @ Matrix.Rotation(math.atan2(eye.x, -eye.y), 4, "Z") @ Matrix.Rotation(math.radians(-16), 4, "X") @ Matrix.Rotation(math.radians(14), 4, "Y"))
    lamp((0.56, -3.93, FLOOR + SEAT), 11)
    P.soft((-1.1, -5.6, 1.5), (0, -4.6, 0.45), 16, (1.0, 0.72, 0.44), 0.7)
    P.soft((1.6, -5.4, 1.9), (0, -4.3, 0.7), 26, (0.62, 0.74, 1.0), 1.1)


def lamp(at, power):
    """Đèn bão đặt trên đất, soi gan bàn chân."""
    ln = imported("Lantern_01", 0.34, at, 0.7)
    ln.name = "ground_lamp"
    li = R.area((at[0], at[1], at[2] + 0.19), (at[0] - 0.6, at[1], at[2] + 0.4), power, (1.0, 0.64, 0.32), 0.10)
    li.visible_camera = False


# ================================================================ C15: người khác ngâm chân vào xô nước
def dip(S):
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    a, b = f(0.0), f("burned")
    tub = SITTER + Vector((-0.02, -0.47, 0.0))
    p = moves.seat_pose(SEAT, K.SOLE, lean=22, look=(0, -0.55, 0.25), hands="hang")
    dn = lambda g: 0.30 * (1 - K.st((g - a + 4) / 22))  # noqa: E731
    p |= {"ftR": (-0.020, -0.415, 0.165), "ftrR": (34, 0, 0), "ftL": (0.215, -0.40, 0.075)}
    m = moves.Move(p, {"+ftR": lambda g: (1.0, (0, -0.02 * dn(g) / 0.30, dn(g))), "+ch": lambda g: (1.0, (3 * math.sin(g * 0.22), 0, 0))}, lambda _g: Matrix.Translation(SITTER))
    m = m.but("R", **moves.hand_on(lambda _g: SITTER + Vector((-0.33, -0.10, SEAT + 0.012)), "R", had=(-0.25, -0.75, -0.60), hap=(0, 0.40, -0.91), root=m["root"], curl=0.8, down=(-0.6, 0.6, -0.2), body=m.pose))   # bấu mép ghế
    m = m.but("L", **moves.hand_on(lambda _g: SITTER + Vector((0.12, -0.40, SEAT + 0.105)), "L", had=(-0.85, -0.45, -0.25), hap=(-0.20, 0.55, -0.80), root=m["root"], curl=0.7, down=(0.7, 0.3, -0.5), body=m.pose))   # tay kia ghì gối
    S.person("hurt", look=HEAT, keys=[(a - 20, mood("pain", 0.75), 0), (b - 6, mood("wince", 1.0), 6), (f(1.0) + 2, mood("pain", 0.9), 10)], **m)
    S.track("foot", lambda g: S.joint("hurt", "ankleR", g))
    S.track("face", lambda g: S.joint("hurt", "head", g))
    if S.ghost:
        return
    night(S)
    soles("hurt", ash=0.6, red="R")
    bucket(S, tub, a + 14)
    lamp((-0.60, -3.93, FLOOR + SEAT), 10)
    P.soft((1.2, -5.7, 1.6), (0, -4.2, 0.7), 18, (1.0, 0.74, 0.48), 0.8)
    P.soft((-1.7, -5.2, 1.9), (0, -4.0, 0.9), 12, (0.55, 0.68, 1.0), 1.1)


def lay_handle(ob, turn=110):
    """Quai xô ngả xuống tựa thành xô; dựng đứng thì nó thành một vòng đen vắt ngang bắp chân người ngâm."""
    if ob.data.get("laid"):
        return
    k = ob.scale.x
    p = inner.co_of(ob)
    up = p[:, 2] * k > 0.40                                                                  # chắc chắn thuộc quai, từ đó lan ra hết mảnh
    link = {}
    e = np.empty(len(ob.data.edges) * 2, np.int32)
    ob.data.edges.foreach_get("vertices", e)
    same = {}
    for i, q in enumerate(np.round(p, 5)):                                                   # đỉnh tách đôi ở đường may ảnh
        same.setdefault(tuple(q), i)
    one = np.array([same[tuple(q)] for q in np.round(p, 5)])
    for a, b in one[e.reshape(-1, 2)]:
        link.setdefault(a, []).append(b)
        link.setdefault(b, []).append(a)
    todo, mine = list({int(one[i]) for i in np.nonzero(up)[0]}), set()
    while todo:
        i = todo.pop()
        if i not in mine:
            mine.add(i)
            todo += link.get(i, [])
    sel = np.isin(one, list(mine))
    z0, a = (p[sel, 2].min() + 0.005 / k), math.radians(turn)
    y, z = p[sel, 1].copy(), p[sel, 2] - z0
    p[sel, 1], p[sel, 2] = y * math.cos(a) - z * math.sin(a), z0 + y * math.sin(a) + z * math.cos(a)
    ob.data.vertices.foreach_set("co", p.astype(np.float32).ravel())
    ob.data["laid"] = 1
    ob.data.update()


def bucket(S, at, hit):
    """Xô gỗ thật, nước gợn khi bàn chân chạm mặt."""
    lay_handle(imported("wooden_bucket_01", 0.50, at, 0.4))
    zt, r = at.z + 0.288, 0.158
    water = R.solid(Q.tagged("tub_water"), (0.02, 0.035, 0.040), rough=0.03, coat=1.0)
    rr, tt = np.linspace(0.002, r, 26), np.linspace(0, math.tau, 64)
    ob = Kit().grid([[(at.x + q * math.cos(t), at.y + q * math.sin(t), zt) for t in tt] for q in rr], water).ob("tub_water")
    w = ob.modifiers.new("wave", "WAVE")
    w.use_normal, w.time_offset, w.speed, w.height, w.width, w.narrowness = False, hit - S.start, 0.012, 0.007, 0.045, 60
    w.start_position_object = None
    w.start_position_x, w.start_position_y = at.x, at.y


# ================================================================ C16: vòm chân đỏ, nốt phồng nhỏ, mẩu than giữa hai ngón
def blister(S):
    f = lambda w, n=1: S.f("C16", w, n)  # noqa: E731
    a, b = f(0.0), f("blister")
    tw = lambda g: math.exp(-max(0.0, g - b) / 14) * math.sin(max(0.0, g - b) * 0.55) * (g > b)  # noqa: E731
    sitter(S, "hurt", HEAT, raised(x=0.075), [(a - 20, mood("worry", 0.8), 0), (b, mood("pain", 0.7), 6)],
           {"+ftrR": lambda g: (1.0, (4.0 * tw(g), 0, 1.5 * math.sin(g * 0.05))), "+toeR": lambda g: (1.0, 6 * tw(g))})
    an, bl = moves.J["ankleR"], moves.J["ballR"]
    arch = bl.lerp(an, 0.52) + Vector((0.018, 0, 0))
    S.track("arch", lambda g: S.bone("hurt", "footR", g) @ Vector((arch.x, arch.y, -0.065)))
    S.track("toes", lambda g: S.bone("hurt", "footR", g) @ Vector((bl.x + 0.002, bl.y - 0.040, -0.065)))
    S.track("sole", lambda g: S.bone("hurt", "footR", g) @ Vector((bl.x, (bl.y + an.y) / 2, -0.075)))
    if S.ghost:
        return
    night(S, crowd=10)
    soles("hurt", ash=0.75, red="R")
    bub = R.flesh("blister", (0.50, 0.19, 0.115), (0.60, 0.27, 0.17), scale=300, bump=0.12, dist=0.0002, sss_scale=0.002, wet=0.7, rough=0.24)
    dome = Kit()
    for x, y, s in ((0, 0, 1.0), (0.011, -0.006, 0.45), (-0.004, 0.013, 0.36)):
        dome.lathe([(0.0082 * s * u, 0.0005 - 0.0023 * s * (1 - u * u) ** 1.35) for u in np.linspace(0, 1, 16)], bub, n=36, mx=Matrix.Translation((x, y, 0)))
    on_sole(S, "hurt", "R", arch.x, arch.y, dome.ob("blister"))
    v, fs = K.lump(12, 14)
    em = bpy.data.meshes.new("ember_bit")
    em.from_pydata([tuple(q) for q in v * 0.0062], [], fs.tolist())
    em.materials.append(col("ember_char", (0.018, 0.016, 0.015), rough=0.9))
    on_sole(S, "hurt", "R", crease("hurt", bl), bl.y - 0.040, Q.put("ember_bit", em), -0.001)
    lamp((-0.60, -3.93, FLOOR + SEAT), 9)
    P.soft((-0.7, -5.8, 1.2), (-0.08, -4.7, 0.45), 13, (1.0, 0.78, 0.56), 0.5)
    P.soft((1.0, -5.5, 1.3), (-0.08, -4.7, 0.5), 7, (0.60, 0.72, 1.0), 0.7)


STAGES = {"sole": sole, "dip": dip, "blister": blister}
