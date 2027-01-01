"""Bếp của phim `coals`: lò nướng mở cửa, ổ bánh trong khuôn kim loại, hai nhiệt kế chỉ cùng một mức, tay chạm bánh rồi tránh khuôn. C05, C06, C07, C19.

Ổ bánh dài theo x, gốc ở giữa đáy khuôn. Người đứng bên trái bàn đảo, quay mặt về +x."""
import math

import bpy
import coals_kit as K
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import props_home as H
import rig as R
from gains_life import dial, needle
from mathutils import Matrix, Vector
from mathutils import noise as mn
from moves import mood
from places_kit import grain, imported
from props import col, Kit

LEN, WID, DEEP = 0.245, 0.118, 0.066                                               # khuôn: dài, rộng miệng, sâu
BAKE = Vector((1.46, -0.80, 0.90))                                                 # chỗ đặt khuôn trên bàn đảo
STOVE = Vector((2.36, 0.62, 0.0))


def _crust(name="crust"):
    """Vỏ bánh: mặt trên nâu sậm, sườn vàng, đường nứt giữa lộ ruột vàng nhạt, lỗ khí li ti."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        co = R._coords(nt, (1, 1, 1))
        a, b = R._noise(nt, co, 42, 6, 0.62), R._noise(nt, co, 330, 4, 0.7)
        top = P._m(nt, "ADD", K._attr(nt, "top"), P._m(nt, "MULTIPLY", P._m(nt, "SUBTRACT", a, 0.5), 0.9), clamp=True)
        c = R._ramp(nt, top, [(0.0, (0.52, 0.27, 0.085)), (0.45, (0.40, 0.165, 0.042)), (0.8, (0.215, 0.072, 0.018)), (1.0, (0.12, 0.036, 0.011))])
        crumb = P._mix(nt, b, (0.52, 0.32, 0.115), (0.80, 0.60, 0.30))
        nt.links.new(P._mix(nt, K._attr(nt, "crumb"), c, crumb), p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Specular IOR Level"].default_value = 0.72, 0.25
        p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.18, 0.006
        R._bump(nt, p, P._m(nt, "ADD", P._m(nt, "MULTIPLY", a, 0.6), b), 0.75, 0.0022)
        return m
    return Q.mat(name, make)


def loaf(name="loaf", x0=0.0, x1=1.0, lift=0.0, seed=2):
    """Ổ bánh vàng nở phồng. x0..x1 = phần lấy theo chiều dài (0..1); mặt cắt ở giữa ổ thì xé nham nhở, lộ ruột."""
    nu, nv = 90, 84
    us, th = np.linspace(x0, x1, nu), np.linspace(0, math.tau, nv, endpoint=False)
    rows, top, crumb = [], [], []

    def ring(u, k, rough=0.0):
        e = min(1.0, max(0.0, (1 - abs(2 * u - 1) ** 7)) ** 0.42)                      # hai đầu bo tròn
        r = []
        for t in th:
            c, s = math.cos(t), math.sin(t)
            y = math.copysign(abs(c) ** 0.62, c) * (WID / 2 - 0.0055)
            if s < 0:
                z = DEEP * 0.52 * (1 - abs(s) ** 0.55)
                y *= 0.70 + 0.25 * (z / (DEEP * 0.52))
            else:
                z = DEEP * 0.52 + abs(s) ** 0.72 * (0.030 + 0.034 * e * (1 - 0.35 * abs(2 * u - 1) ** 2))
            n = mn.fractal(Vector((u * 9, y * 42, z * 42 + seed)), 0.8, 2.0, 4)
            split = math.exp(-((y - 0.007 * math.sin(u * 17 + seed)) / 0.0075) ** 2) * (s > 0.5) * math.exp(-(abs(2 * u - 1) / 0.72) ** 6)
            z += 0.0032 * n * (s > -0.2) - 0.0075 * split
            q = Vector(((u - 0.5) * (LEN - 0.012) * (0.86 + 0.14 * min(1.0, max(0.0, z) / DEEP)), y * (0.55 + 0.45 * e), z))
            q = Vector((q.x, 0, DEEP * 0.55)).lerp(q, k)
            if rough:
                q.x += rough * (0.004 * mn.fractal(Vector((q.y * 60, q.z * 60, seed + 3)), 0.8, 2.0, 4) + 0.012 * mn.noise(Vector((q.y * 16, q.z * 16, seed))))
            r.append((q, max(0.0, s) ** 0.6 * 0.85 + 0.05, min(1.0, split * 1.3)))
        return r
    cut0, cut1 = x0 > 0.01, x1 < 0.99
    for k in np.linspace(0.02, 0.93, 9 if cut0 else 5):
        rows.append([(q, t, 1.0 if cut0 else c) for q, t, c in ring(us[0], k, 1.0 if cut0 else 0)])
    for u in us:
        rows.append(ring(u, 1.0, 1.0 if (cut0 and u < x0 + 0.004) or (cut1 and u > x1 - 0.004) else 0))
    for k in np.linspace(0.93, 0.02, 9 if cut1 else 5):
        rows.append([(q, t, 1.0 if cut1 else c) for q, t, c in ring(us[-1], k, 1.0 if cut1 else 0)])
    v = [tuple(q + Vector((0, 0, lift))) for r in rows for q, _t, _c in r]
    top, crumb = [t for r in rows for _q, t, _c in r], [c for r in rows for _q, _t, c in r]
    f = [(i * nv + j, i * nv + (j + 1) % nv, (i + 1) * nv + (j + 1) % nv, (i + 1) * nv + j) for i in range(len(rows) - 1) for j in range(nv)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    for key, w in (("top", top), ("crumb", crumb)):
        me.attributes.new(key, "FLOAT", "POINT").data.foreach_set("value", np.asarray(w, np.float32))
    me.materials.append(_crust())
    me.update()
    return Q.put(name, me)


def tin(name="tin"):
    """Khuôn bánh kim loại: thành vát, mép cuộn, vệt xước và vết cháy cạnh."""
    m = grain("tin_steel", (0.20, 0.19, 0.18), (0.48, 0.47, 0.455), scale=46, axis=(1, 1, 5), bump=0.10, dist=0.0006, rough=0.30, metal=1.0)

    def loop(k, z):
        a, b, r = LEN / 2 * k, WID / 2 * k + 0.0, 0.016
        out = []
        for cx, cy, t0 in ((a - r, b - r, 0), (-a + r, b - r, 1), (-a + r, -b + r, 2), (a - r, -b + r, 3)):
            out += [(cx + r * math.cos((t0 + q / 7) * math.pi / 2), cy + r * math.sin((t0 + q / 7) * math.pi / 2), z) for q in range(8)]
        return out
    rows = [loop(0.02, 0.0), loop(0.84, 0.0), loop(0.86, 0.003), loop(1.0, DEEP), loop(1.0, DEEP + 0.001), loop(0.988, DEEP), loop(0.852, 0.004), loop(0.02, 0.0015)]
    k = Kit().grid(rows, m, wrap=True)
    k.tube([*loop(1.012, DEEP), loop(1.012, DEEP)[0]], 0.0026, m, n=10)
    return k.ob(name)


def stove(S, open_=80.0, cake=True):
    """Bếp điện quét thật, kê sát tường phải, mặt trước quay về −x; cửa lò mở xuống, vỉ nướng, lòng lò sáng vàng."""
    root = Q.empty("stove", STOVE)
    root.rotation_mode, root.rotation_euler = "XYZ", (0, 0, -math.pi / 2)
    imported("electric_stove", None, (0, -0.0235, 0), 0, root, part="stovetop|dial|hinge|handle_bottom")
    imported("electric_stove", None, (0, -0.0555, 0.524), 0, root, part="grid")
    hinge = Q.empty("door_hinge", (0, -0.268, 0.360), root)
    imported("electric_stove", None, (0, -0.0375, -0.005), 0, hinge, part="door_top")
    hinge.rotation_mode, hinge.rotation_euler = "XYZ", (math.radians(open_), 0, 0)
    lamp = R.area((0, 0, 1), (0, 0, 0), 2.6, (1.0, 0.60, 0.27), 0.28)
    lamp.parent, lamp.matrix_parent_inverse, lamp.matrix_basis = root, Matrix.Identity(4), Matrix.Translation((0, -0.05, 0.672))
    lamp.visible_camera = False
    coil = Q.mat("oven_coil", lambda n: R.solid(n, (1.0, 0.20, 0.03), rough=0.5, glow=7.0))
    k = Kit()
    k.tube([(-0.17, -0.20, 0.680), (-0.17, 0.12, 0.680), (-0.06, 0.12, 0.680), (-0.06, -0.18, 0.680), (0.06, -0.18, 0.680), (0.06, 0.12, 0.680), (0.17, 0.12, 0.680), (0.17, -0.20, 0.680)], 0.0045, coil, n=10, res=3)
    k.ob("oven_coils", root)
    if cake:
        for q in (tin("tin_oven"), loaf("loaf_oven")):
            q.parent, q.matrix_parent_inverse, q.location = root, Matrix.Identity(4), (0, -0.07, 0.540)
        fill = R.area((0, 0, 1), (0, 0, 0), 2.0, (1.0, 0.50, 0.20), 0.25)
        fill.parent, fill.matrix_parent_inverse, fill.matrix_basis = root, Matrix.Identity(4), Matrix.Translation((0, -0.20, 0.45)) @ Matrix.Rotation(math.radians(150), 4, "X")
        fill.visible_camera = False
    return root


def room(S, light=1.0):
    k = places.kitchen(S, "day", "spring")
    S.exposure -= 0.65
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):                                               # tô trái cây của bếp mẫu che khuôn bánh: bỏ
        if o.type == "MESH" and math.hypot(o.matrix_world.translation.x - 1.70, o.matrix_world.translation.y + 1.12) < 0.16 and 0.85 < o.matrix_world.translation.z < 1.15:
            bpy.data.objects.remove(o)
    P.soft((0.6, -2.6, 2.1), (1.4, -0.7, 1.0), 26 * light, (1.0, 0.90, 0.78), 1.4)
    return k


# ================================================================ C05: vào lò nướng
def oven(S):
    if S.ghost:
        return
    room(S)
    stove(S)


# ================================================================ C06: hai nhiệt kế, một con số
def _face():
    return col("dial_white", (0.80, 0.79, 0.75), rough=0.35, coat=0.6), col("dial_black", (0.02, 0.02, 0.022), rough=0.5)


def probe(S, name, tip, lean, value, spin=0.0):
    """Nhiệt kế que: que thép cắm xuống, mặt đồng hồ ở đầu trên nghiêng về ống kính, số chia 100–500 °F."""
    st = col("probe_steel", (0.62, 0.62, 0.63), rough=0.18, metal=1.0)
    d = Vector(lean).normalized()
    head = Vector(tip) + d * 0.135
    Kit().tube([tuple(Vector(tip)), tuple(head)], 0.0019, st, n=12, radii=[0.35, 1, 1, 1, 1]).ob(f"{name}_stem")
    mx = Matrix.Translation(head) @ Matrix.Rotation(spin, 4, "Z") @ Matrix.Rotation(math.radians(-38), 4, "X")
    f, mk = _face()
    r = 0.030
    k = Kit()
    dial(k, mx, r, f, mk, 41, 270)
    k.ob(f"{name}_dial")
    for i, n in enumerate((100, 200, 300, 400, 500)):
        a = math.radians(-135 + 270 * i / 4)
        c = bpy.data.curves.new(f"{name}_n{n}", "FONT")
        c.body, c.size, c.align_x, c.align_y = str(n), r * 0.25, "CENTER", "CENTER"
        c.materials.append(mk)
        o = Q.put(f"{name}_n{n}", c)
        o.matrix_basis = mx @ Matrix.Translation((r * 0.60 * math.sin(a), -r * 0.088, r * 0.60 * math.cos(a))) @ Matrix.Rotation(math.pi / 2, 4, "X")
    c = bpy.data.curves.new(f"{name}_unit", "FONT")
    c.body, c.size, c.align_x, c.align_y = "\u00b0F", r * 0.30, "CENTER", "CENTER"
    c.materials.append(mk)
    Q.put(f"{name}_unit", c).matrix_basis = mx @ Matrix.Translation((0, -r * 0.088, -r * 0.52)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    needle(S, lambda _g: mx, r, value, name=f"{name}_hand", y=-0.105, sweep=270)


def probes(S):
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    if S.ghost:
        return
    room(S)
    a = f(0.0)
    imported("wooden_cutting_board", 0.44, BAKE + Vector((0, 0, 0.0)), 0.06)
    at = BAKE + Vector((0, 0, 0.040))
    tin("tin").location = at
    loaf("loaf").location = at
    H.steam(S, at + Vector((0, 0, 0.09)), 0.24, 0.07, None, 0.45, "loaf_steam")
    rise = lambda g, d: 0.18 + (0.625 - 0.18) * (1 - math.exp(-max(0.0, g - a + 14 - d) / 13.0)) + 0.004 * math.sin(g * 0.7 + d)  # noqa: E731     350 °F = 0,625 của thang 100–500
    probe(S, "in_cake", at + Vector((-0.045, 0.0, 0.055)), (-0.10, -0.10, 1.0), lambda g: rise(g, 0), -0.10)
    probe(S, "on_tin", at + Vector((0.112, -0.060, DEEP - 0.012)), (0.16, -0.30, 1.0), lambda g: rise(g, 4), 0.14)


# ================================================================ C07: chạm bánh, không chạm khuôn
def _tap(S, m, side, spots):
    """Đầu ngón tay phải đi qua các điểm spots = [(khung, điểm)], cổ tay lùi lại theo hướng bàn tay."""
    had, hap = Vector((-0.05, -0.80, -0.60)).normalized(), Vector((0.0, 0.60, -0.80)).normalized()
    fs = [s[0] for s in spots]

    def tip(g):
        return Vector([moves.pchip(fs, [s[1][i] for s in spots], g) for i in range(3)])
    put = m["root"]

    def wrist(g):
        return tip(g) - (put(g).to_3x3() @ had) * 0.170
    return m.but(side, **moves.hand_on(wrist, side, had=had, hap=hap, root=put, curl=0.10, down=(-0.5, 0.35, -0.8), out=0.30, body=m.pose, hold=False))


def tap(S):
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    a, t, no = f(0.0), f("tap"), f("never")
    pan = f("pan")
    at = BAKE + Vector((0, 0, 0.040))
    cake, rim = at + Vector((0.015, 0.0, 0.097)), at + Vector((-0.02, -0.072, DEEP + 0.018))
    m = moves.stand("relaxed", seed=9, at=(0.86, -0.78, 0), yaw=90, sole=0.028, arms=False)
    up = Vector((-0.09, 0.0, 0.10))
    m = _tap(S, m, "R", [(a - 12, cake + up), (t - 5, cake + up * 0.8), (t, cake), (t + 3, cake + Vector((0, 0, -0.004))), (t + 9, cake + up * 0.7), (t + 15, cake + up * 0.4), (t + 19, cake), (t + 26, cake + up), (no + 4, cake + up * 1.1), (pan - 5, rim + Vector((-0.03, 0.0, 0.055))), (pan, rim + Vector((-0.01, 0, 0.022))), (pan + 4, rim + Vector((-0.10, 0.02, 0.12))), (pan + 14, rim + Vector((-0.17, 0.05, 0.17))), (pan + 60, rim + Vector((-0.17, 0.05, 0.165)))])
    m = m.but("look", base={"look": (0.0, -0.62, 1.06)})
    S.person("mia", look=K.BAKER, keys=[(a - 20, mood("curious", 0.7), 0), (t + 4, mood("joy", 0.55), 8), (no, mood("doubt", 0.7), 8), (pan + 1, mood("wince", 0.75), 4)], **m)
    S.track("tips", lambda g: S.joint("mia", "handR", g))
    if S.ghost:
        return
    room(S)
    imported("wooden_cutting_board", 0.44, BAKE, 0.06)
    tin("tin").location = at
    ob = loaf("loaf")
    ob.location = at
    H.steam(S, at + Vector((0, 0, 0.10)), 0.26, 0.07, None, 0.45, "loaf_steam")


# ================================================================ C19: khăn lót cầm khuôn, tay trần bẻ bánh
def share(S):
    f = lambda w, n=1: S.f("C19", w, n)  # noqa: E731
    a, rip = f(0.0), f("remember")
    at = BAKE + Vector((0.02, 0.13, 0.036))
    pan = BAKE + Vector((-0.02, -0.17, 0.0))
    away = lambda g: K.st((g - rip) / 16)  # noqa: E731
    lift = lambda g: K.st((g - rip - 12) / 34)  # noqa: E731
    x_cut = -(0.5 - 0.30) * LEN                                                     # mẩu bẻ ở đầu gần người

    def bit(g):
        return at + Vector((-0.045 * away(g) - 0.10 * lift(g), 0.0, 0.012 * away(g) + 0.20 * lift(g)))
    m = moves.stand("relaxed", seed=9, at=(0.86, -0.78, 0), yaw=90, sole=0.028, arms=False)
    r = m["root"]
    m = m.but("L", **moves.hand_on(lambda g: bit(g) + Vector((x_cut - 0.030, 0.0, 0.075)), "L", had=(-0.10, -0.86, -0.50), hap=(0.0, 0.50, -0.86), root=r, curl=0.62, down=(0.5, 0.35, -0.8), out=0.35, body=m.pose))
    m = m.but("R", **moves.hand_on(lambda _g: pan + Vector((-0.125, 0.0, DEEP + 0.018)), "R", had=(0.10, -0.92, -0.38), hap=(0.0, 0.38, -0.92), root=r, curl=0.70, down=(-0.5, 0.35, -0.8), out=0.35, body=m.pose))
    m = m.but("look", look=lambda g: (1.0, (0.10, -0.62, 1.02 + 0.22 * lift(g))))
    S.person("mia", look=K.BAKER, keys=[(a - 20, mood("curious", 0.6), 0), (rip, mood("joy", 0.75), 10), (rip + 34, mood("relief", 0.8, jaw=0.10), 12)], **m)
    S.track("bit", bit)
    if S.ghost:
        return
    room(S)
    imported("wooden_cutting_board", 0.44, BAKE + Vector((0.02, 0.13, 0)), 0.03)
    big, small = loaf("loaf_big", 0.30, 1.0), loaf("loaf_bit", 0.0, 0.30)
    big.location = at
    S.move(small, lambda g: Matrix.Translation(bit(g)) @ Matrix.Rotation(-0.5 * away(g), 4, "Y"))
    tin("tin").location = pan
    H.steam(S, at + Vector((x_cut, 0, 0.05)), 0.30, 0.06, None, 0.75, "torn_steam")
    cloth = grain("tea_towel", (0.42, 0.10, 0.06), (0.70, 0.62, 0.52), scale=9, axis=(1, 14, 1), bump=0.2, dist=0.001, rough=0.95)
    k = Kit()
    rows = []
    for u in np.linspace(-1, 1, 25):                                                # khăn gấp vắt qua mép khuôn, dưới bàn tay
        rows.append([(pan.x - 0.125 + (0.055 * (v - 0.35) if v > 0 else 0.030 * v), pan.y + 0.062 * u + 0.004 * math.sin(6 * v), pan.z + DEEP + 0.010 - (max(0.0, abs(v - 0.10) - 0.18) ** 1.2) * 0.075 + 0.0022 * math.sin(u * 7 + v * 4)) for v in np.linspace(-1, 1, 21)])
    k.grid(rows, cloth)
    ob = k.ob("towel")
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.006


STAGES = {"oven": oven, "probes": probes, "tap": tap, "share": share}
