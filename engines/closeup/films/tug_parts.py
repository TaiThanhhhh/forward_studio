"""Đồ thật cho phim kéo co: đôi ủng da 1908, băng nhìn tới phân tử, cao su lún vào nền nhám, dây nylon đứt, đám đông 1.600 người."""
import math

import bmesh
import body_kit as BK
import bpy
import elevator_parts as EP
import garments as G
import numpy as np
import props as Q
import rig as R
from hair_shoes import shoe
from mathutils import Matrix, Vector

LO, SOLE = -0.078, 0.022                                                           # đáy bàn chân và bề dày đế trong hệ của người (cổ chân ở z = 0)


# ================================================================ ủng da 1908
def _leather(n):
    m, nt, p = R._nodes(n)
    v = R._coords(nt, (1, 1, 1))
    p.inputs["Base Color"].default_value = (0.012, 0.010, 0.009, 1)
    nt.links.new(R._ramp(nt, R._noise(nt, v, 22, 4, 0.6), [(0.35, (0.24,) * 3), (0.7, (0.46,) * 3)]), p.inputs["Roughness"])
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.35, 0.22
    vo = nt.nodes.new("ShaderNodeTexVoronoi")
    vo.inputs["Scale"].default_value = 520
    nt.links.new(v, vo.inputs["Vector"])
    R._bump(nt, p, vo.outputs["Distance"], 0.25, 0.0006)
    return m


def heel_iron(name="heel_iron"):
    """Vành sắt móng ngựa đóng quanh mép gót, trong hệ giày phải (gắn thẳng vào xương footR được)."""
    iron = Q.grain("iron_rim", (0.34, 0.33, 0.32), (0.66, 0.65, 0.62), scale=90, bump=0.4, dist=0.0006, rough=0.30, metal=1.0)
    z, cx, k = LO - SOLE + 0.0005, -0.0615, Q.Kit()
    arc = [(cx + 0.031 * math.sin(a), -0.020 + 0.034 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 22)]
    path = [(cx - 0.031, -0.062), *arc, (cx + 0.031, -0.062)]
    out, inn = [], []
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
        d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        no = Vector((-d.y, d.x, 0))
        out.append(Vector((x, y, z)) + no * 0.0065)
        inn.append(Vector((x, y, z)) - no * 0.0045)
    up = Vector((0, 0, 0.0100))
    k.grid([out, inn, [p + up for p in inn], [p + up for p in out], out], iron, smooth=False)
    for x, y in path[1::4]:                                                        # đầu đinh
        k.ball((x, y, z - 0.0004), 0.0026, iron, 10, (1, 1, 0.5))
    return k.ob(name)


def boot(name, left=False):
    """Một chiếc ủng cảnh sát thật: da đen, đế nhiều lớp, gót khối viền sắt, dây buộc. Gốc: giữa đế, sát đất; mũi về −y."""
    s, mats = shoe("boots", 0.0040)
    skin = Q.mat("boot_leather", lambda n: _leather(n))
    edge = Q.grain("boot_welt", (0.020, 0.012, 0.007), (0.060, 0.036, 0.020), scale=70, bump=0.5, dist=0.0008, rough=0.55)
    wear = Q.grain("boot_sole", (0.055, 0.032, 0.018), (0.15, 0.095, 0.055), scale=26, bump=0.5, dist=0.0010, rough=0.80)
    ob = G.emit(f"{name}_skin", s, [skin, edge, wear, *mats[3:]], pose=None, ease=0, keep_volume=False)
    ob.modifiers.remove(ob.modifiers["arm"])
    rim = heel_iron(f"{name}_rim")
    root = Q.empty(name)
    c = Vector((0.090, 0.125, -(LO - SOLE)))
    for o in (ob, rim):
        o.parent, o.location = root, c
    if left:
        root.scale = (-1, 1, 1)
    return root


# ================================================================ băng: từng phân tử nước
def _h2o(k, at, rot, o, h, r=0.060):
    k.ball(at, r, o, 14)
    for a in (-0.91, 0.91):
        k.ball(Vector(at) + rot @ Vector((math.sin(a), 0, math.cos(a))) * r * 1.02, r * 0.62, h, 12)


def _mol_mats():
    return (Q.col("mol_o", (0.62, 0.035, 0.025), rough=0.32, coat=0.35), Q.col("mol_h", (0.80, 0.82, 0.84), rough=0.34, coat=0.3),
            Q.col("mol_bond", (0.34, 0.52, 0.66), rough=0.5, alpha=0.75))


def ice_lattice(a=0.335, box=(1.35, 1.9, 1.35), y0=-0.55):
    """Băng Ih thật: ôxy xếp mạng lục giác, mỗi phân tử nối bốn hàng xóm bằng liên kết hiđrô. Mặt trên ở z = 0."""
    o, h, b = _mol_mats()
    c = a * 1.633
    base = [(1 / 3, 2 / 3, 0.0), (2 / 3, 1 / 3, 0.5), (1 / 3, 2 / 3, 0.375), (2 / 3, 1 / 3, 0.875)]
    P = []
    n = int(box[0] / a) + 6
    for i in range(-2 * n, 2 * n):
        for j in range(-2 * n, 2 * n):
            for q in range(int(box[2] / c) + 2):
                for u, v, w in base:
                    x, y, z = a * (i + u + (j + v) * 0.5), a * (j + v) * 0.8660254, -c * (q + w)
                    if abs(x) < box[0] and y0 < y < y0 + box[1] and -box[2] < z < -0.02:
                        P.append((x, y, z))
    P = np.array(P)
    bond, got = a * 0.6125, [[] for _ in P]
    pairs = []
    for i in range(len(P)):
        d = np.linalg.norm(P[i + 1:] - P[i], axis=1)
        pairs += [(i, i + 1 + int(j)) for j in np.nonzero(d < bond * 1.08)[0]]
    rng = np.random.default_rng(4)
    for i in rng.permutation(len(pairs)):                                          # mỗi liên kết có đúng một hiđrô, mỗi ôxy giữ hai
        p, q = pairs[i]
        p, q = (p, q) if len(got[p]) <= len(got[q]) else (q, p)
        if len(got[p]) < 2:
            got[p].append(q)
    k = Q.Kit()
    for i, p in enumerate(P):
        k.ball(p, 0.060, o, 14)
        for j in got[i]:
            k.ball(p + (P[j] - p) / bond * 0.062, 0.037, h, 10)
    for p, q in pairs:
        k.tube([P[p], P[q]], 0.0075, b, n=5)
    return k.ob("ice_lattice")


def loose_water(S, sweep, *, n=150, box=(1.35, 1.9), y0=-0.55, z=(0.10, 0.34), seed=6):
    """Lớp nước lỏng trên mặt băng: phân tử không có chỗ cố định, vừa xoay vừa trôi; sweep(g) = quãng đế giày đã trượt, lớp trên bị kéo theo nhiều hơn."""
    o, h, _b = _mol_mats()
    k = Q.Kit()
    _h2o(k, (0, 0, 0), Matrix.Identity(3), o, h)
    me = k.mesh("water_mol")
    rng = np.random.default_rng(seed)
    pts = []
    while len(pts) < n:                                                            # rải không chồng nhau
        p = rng.uniform((-box[0], y0, z[0]), (box[0], y0 + box[1], z[1]))
        if all(np.linalg.norm(p - q) > 0.132 for q in pts[-900:]):
            pts.append(p)
        elif rng.random() < 0.002:
            n -= 1
    for i, p in enumerate(pts):
        ob = Q.put(f"water_{i}", me)
        f, ph, ax = rng.uniform(0.5, 1.2, 3), rng.uniform(0, 6.28, 6), Vector(rng.normal(size=3)).normalized()
        lift = (p[2] - z[0]) / (z[1] - z[0])

        def at(g, p=p, f=f, ph=ph, ax=ax, lift=lift):
            t = g / 30.0
            q = Vector(p) + Vector([0.045 * (math.sin(f[c] * 3.1 * t + ph[c]) + 0.5 * math.sin(f[c] * 6.7 * t + ph[c + 3])) for c in range(3)])
            q.x = (q.x - sweep(g) * (0.25 + 0.65 * lift) + box[0]) % (2 * box[0]) - box[0]
            return Matrix.Translation(q) @ Matrix.Rotation(ph[0] + t * 2.4 * f[0] + 3.0 * sweep(g) * lift, 4, ax)
        S.move(ob, at)


def sole_chains(S, sweep, *, z=0.47, high=1.15, n=78, wide=2.6, y0=-0.60, deep=1.9, seed=9):
    """Đế cao su ở cỡ phân tử: búi mạch polyme dài quấn nhau, có nút lưu huỳnh. Mặt dưới phẳng ở z."""
    m = Q.col("poly", (0.045, 0.047, 0.052), rough=0.42, coat=0.4)
    knot = Q.col("poly_s", (0.62, 0.40, 0.045), rough=0.4, coat=0.3)
    rng, k = np.random.default_rng(seed), Q.Kit()
    lo, hi = np.array([-wide, y0, z + 0.055]), np.array([wide, y0 + deep, z + high])
    for i in range(n):
        p = rng.uniform(lo, hi)
        if i < n * 0.45:
            p[2] = lo[2] + rng.uniform(0, 0.10)
        d, pts = rng.normal(size=3), []
        for _ in range(44):
            d = d * 0.80 + rng.normal(size=3) * (0.62, 0.55, 0.40)
            d /= np.linalg.norm(d)
            p = p + d * 0.085
            for c in range(3):                                                     # chạm biên thì quay lại
                if not lo[c] < p[c] < hi[c]:
                    p[c], d[c] = np.clip(p[c], lo[c], hi[c]), -d[c] * 0.6
            pts.append(tuple(p))
        k.tube(pts, 0.050, m, n=9, res=2)
        if i % 3 == 0:
            k.ball(pts[20], 0.068, knot, 14)
    ob = k.ob("sole_chains")
    S.move(ob, lambda g: Matrix.Translation((-sweep(g), 0, 0)))
    return ob


# ================================================================ cao su lún vào nền nhám
def ground_z(x, y, seed=3):
    """Độ cao mặt nền phóng to: gờ lớn, gờ vừa, hạt nhỏ."""
    rng, z = np.random.default_rng(seed), np.zeros(np.broadcast(x, y).shape)
    for n, amp, w in ((26, 0.23, 0.20), (90, 0.115, 0.085), (420, 0.034, 0.032)):
        c, h, s = rng.uniform((-1.9, -0.9), (1.9, 1.5), (n, 2)), rng.uniform(0.35, 1.0, n) * amp, rng.uniform(0.75, 1.35, n) * w
        layer = np.zeros_like(z)
        for (cx, cy), a, r in zip(c, h, s, strict=True):
            d2 = ((x - cx) ** 2 + (y - cy) ** 2) / r ** 2
            layer = np.maximum(layer, a * np.clip(1 - d2 / 2.6, 0, 1) ** 0.75)
        z = z + layer
    return z


def _stone(n):
    """Nền nhám cắt ngang: sỏi tròn cạnh nhiều cỡ nằm rời nhau trong vữa hạt mịn (không phải tường đá xếp)."""
    m, nt, p = R._nodes(n)
    v = R._coords(nt, (1, 1, 1))
    grit = R._noise(nt, v, 60, 5, 0.7)
    base = R._ramp(nt, grit, [(0.30, (0.050, 0.050, 0.053)), (0.55, (0.115, 0.112, 0.110)), (0.72, (0.21, 0.20, 0.19))])
    warp, add = nt.nodes.new("ShaderNodeTexNoise"), nt.nodes.new("ShaderNodeMix")
    warp.inputs["Scale"].default_value, warp.inputs["Detail"].default_value = 7.0, 3.0
    nt.links.new(v, warp.inputs["Vector"])
    add.data_type, add.blend_type, add.inputs[0].default_value = "RGBA", "LINEAR_LIGHT", 0.055
    nt.links.new(v, add.inputs[6])
    nt.links.new(warp.outputs["Color"], add.inputs[7])
    for scale, r in ((4.2, 0.36), (11.0, 0.33)):                                    # hai cỡ sỏi, viên nào cũng có vữa bao quanh
        vo, hue, mix = (nt.nodes.new(k) for k in ("ShaderNodeTexVoronoi", "ShaderNodeSeparateColor", "ShaderNodeMix"))
        vo.inputs["Scale"].default_value = scale
        nt.links.new(add.outputs[2], vo.inputs["Vector"])
        nt.links.new(vo.outputs["Color"], hue.inputs[0])
        chip = R._ramp(nt, hue.outputs[0], [(0.0, (0.17, 0.155, 0.14)), (0.35, (0.33, 0.30, 0.26)), (0.65, (0.25, 0.25, 0.255)), (1.0, (0.43, 0.40, 0.35))])
        mix.data_type = "RGBA"
        nt.links.new(R._ramp(nt, vo.outputs["Distance"], [(r - 0.010, (1, 1, 1)), (r + 0.010, (0, 0, 0))]), mix.inputs[0])
        nt.links.new(base, mix.inputs[6])
        nt.links.new(chip, mix.inputs[7])
        base = mix.outputs[2]
    nt.links.new(base, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.88
    R._bump(nt, p, grit, 0.5, 0.010)
    return m


def _sole_cut(n):
    """Đế giày cắt đôi: dưới là cao su màu mật có thớ mảnh (thớ uốn theo chỗ lún), trên là mút trắng lỗ kim. Thuộc tính w = độ cao trong đế, 0 ở đáy."""
    m, nt, p = R._nodes(n)
    w, v = BK.attr(nt, "w"), R._coords(nt, (1, 1, 1))
    gum, dark = (0.40, 0.185, 0.060), (0.20, 0.080, 0.022)
    stops = [(0.0, gum)]
    for q in (0.022, 0.048, 0.078, 0.112, 0.150, 0.192):
        stops += [(q - 0.0035, gum), (q - 0.0010, dark), (q + 0.0010, dark), (q + 0.0035, gum)]
    stops += [(0.268, gum), (0.270, (0.10, 0.045, 0.018)), (0.276, (0.10, 0.045, 0.018)), (0.278, (0.74, 0.72, 0.67)), (1.0, (0.80, 0.78, 0.74))]
    col, mix = R._ramp(nt, w, stops), nt.nodes.new("ShaderNodeMix")
    cells = nt.nodes.new("ShaderNodeTexVoronoi")
    cells.inputs["Scale"].default_value = 42.0
    nt.links.new(v, cells.inputs["Vector"])
    hole = R._ramp(nt, cells.outputs["Distance"], [(0.16, (1, 1, 1)), (0.30, (0, 0, 0))])
    foam = R._ramp(nt, w, [(0.279, (0, 0, 0)), (0.284, (1, 1, 1))])
    mix.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.math_(nt, "MULTIPLY", hole, foam), 0.55), mix.inputs[0])
    nt.links.new(col, mix.inputs[6])
    mix.inputs[7].default_value = (0.36, 0.34, 0.31, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.55
    R._bump(nt, p, R._noise(nt, v, 90, 4, 0.6), 0.22, 0.003)
    return m


def press(S, level, shear=None, *, half=1.86, y0=-0.42, y1=0.75, top=2.4):
    """Gai đế cao su ép xuống nền nhám, cắt dọc để thấy bên trong. level(g) = độ cao mặt đáy khi chưa chạm (thấp dần = ép mạnh dần), chỗ nào nền cao hơn mức đó
    thì cao su lún lại theo đúng hình gờ. shear(g) = kéo ngang phần trên trong khi đáy vẫn dính. Vệt cam = chỗ đang chạm thật."""
    X, Y = np.meshgrid(np.linspace(-1.9, 1.9, 420), np.linspace(y0, 1.5, 190))
    Z = ground_z(X, Y)
    stone = Q.mat("stone_cut", lambda n: _stone(n))
    BK.mesh("rough_ground", np.stack([X, Y, Z], -1), BK.grid_faces(*X.shape, wrap=False), stone)
    zf, d = Z[0], np.linspace(0, 1, 30)
    front = np.stack([np.broadcast_to(X[0], (30, 420)), np.full((30, 420), y0), zf[None] * (1 - d[:, None]) - 2.4 * d[:, None]], -1)
    BK.mesh("ground_cut", front, BK.grid_faces(30, 420, wrap=False), stone)

    # khối cao su: lưới mặt đáy + mặt cắt trước + hai bên + mặt trên, cùng một phép biến dạng
    nx, ny, nz = 420, 60, 72
    xs, ys, ws = np.linspace(-half, half, nx), np.linspace(y0, y1, ny), np.linspace(0, 1, nz) ** 1.6
    bx, by = np.meshgrid(xs, ys)
    gz = ground_z(bx, by) + 0.004
    lum = 0.0
    for c in (-1.32, -0.42, 0.48, 1.38):                                                        # rãnh gai đế, mép bo tròn
        lum = lum + 0.42 * np.clip((0.105 - np.abs(bx - c)) / 0.055, 0, 1) ** 0.5
    fy = np.full(nx, y0 - 0.004)

    def skin(lv, sh):
        bot = np.maximum(gz, lv + lum)
        soft = 0.016
        bot = np.where(np.abs(gz - lv - lum) < soft, np.maximum(bot, (gz + lv + lum) / 2 + (gz - lv - lum) ** 2 / (4 * soft) + soft / 4), bot)
        up = lv + top
        bulge = 1.0 + 0.045 * (0.62 - min(0.62, lv)) / 0.4 * np.sin(np.pi * ws) ** 0.8
        flat = lv + lum + np.zeros_like(bx)
        side = lambda z0, f0, w: np.maximum(z0, lv * (1 - w) + up * w + (z0 - f0) * np.exp(-w * top / 0.45) * (1 - w))  # noqa: E731  — chỗ lún tắt dần khi lên cao; rãnh cắt ngang thớ cao su
        lean = lambda w: sh * w ** 1.25  # noqa: E731
        parts = [np.stack([bx, by, bot], -1)]
        parts.append(np.stack([np.stack([xs * b + lean(w), fy, side(bot[0], flat[0], w)], -1) for w, b in zip(ws, bulge, strict=True)]))
        for e in (0, -1):
            parts.append(np.stack([np.stack([np.full(ny, xs[e]) * b + lean(w), ys, side(bot[:, e], flat[:, e], w)], -1) for w, b in zip(ws, bulge, strict=True)]))
        parts.append(np.stack([bx + lean(1.0), by, np.full_like(bx, up)], -1))
        return np.concatenate([p.reshape(-1, 3) for p in parts])
    faces, at = [], 0
    for r, c in ((ny, nx), (nz, nx), (nz, ny), (nz, ny), (ny, nx)):
        faces += [tuple(at + q for q in f) for f in BK.grid_faces(r, c, wrap=False)]
        at += r * c
    rub = Q.mat("sole_cut", lambda n: _sole_cut(n))
    lv = [level(g) for g in S.film]
    stops = np.linspace(max(lv), min(lv), 9) if max(lv) - min(lv) > 1e-4 else np.array([lv[0], lv[0] - 0.01])
    ob = BK.mesh("tread", skin(stops[0], 0.0), faces, rub)
    high = np.concatenate([np.zeros(nx * ny), np.repeat(ws, nx), np.repeat(ws, ny), np.repeat(ws, ny), np.ones(nx * ny)])
    ob.data.attributes.new("w", "FLOAT", "POINT").data.foreach_set("value", high.astype(np.float32))
    step = stops[0] - stops[1]
    for i, q in enumerate(stops[1:], 1):
        BK.shape(S, ob, f"L{i}", skin(q, 0.0), lambda g, i=i: max(0.0, 1.0 - abs((stops[0] - level(g)) / step - i)))
    if shear:
        ref = skin(stops[-1], 1.0) - skin(stops[-1], 0.0) + skin(stops[0], 0.0)
        BK.shape(S, ob, "shear", ref, lambda g: shear(g))

    # vệt chạm thật trên mặt cắt: sáng lên đúng chỗ nền cao hơn mức ép
    m, nt, p = R._nodes("touch_line")
    lvl = BK.value(S, nt, level)
    on = BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", BK.attr(nt, "h"), lvl), 70.0, clamp=True)
    p.inputs["Base Color"].default_value = p.inputs["Emission Color"].default_value = (1.0, 0.62, 0.16, 1)
    p.inputs["Emission Strength"].default_value = 0.95
    nt.links.new(on, p.inputs["Alpha"])
    zs = ground_z(xs, np.full(nx, y0))
    rows = [np.stack([xs, np.full(nx, y0 - 0.010), zs + dz], -1) for dz in (-0.006, 0.0, 0.007)]
    line = BK.mesh("touch", np.stack(rows), BK.grid_faces(3, nx, wrap=False), m)
    a = line.data.attributes.new("h", "FLOAT", "POINT")
    a.data.foreach_set("value", np.tile(zs, 3).astype(np.float32))
    line.visible_shadow = False
    return ob


def micro_light(S, tint=(0.030, 0.034, 0.040)):
    S.sky(tint, 1.0)
    S.far, S.exposure = 60.0, 0.0
    BK.lamp((-2.4, -2.6, 2.6), (0, 0, 0.3), 150, (1.0, 0.88, 0.74), 1.6)
    BK.lamp((2.6, 1.4, 1.9), (0, 0, 0.4), 120, (0.62, 0.80, 1.0), 1.2)
    BK.lamp((0.6, -3.4, 0.4), (0, 0, 0.4), 34, (0.92, 0.95, 1.0), 2.2)


# ================================================================ số trên cân
def digits(text, m, at, h=0.05, name="led"):
    """Số bảy vạch phẳng, quay mặt về −y; at = góc dưới trái."""
    w, t, x, k = h * 0.5, h * 0.075, 0.0, Q.Kit()
    seg = {"a": (0, h, w, h), "g": (0, h / 2, w, h / 2), "d": (0, 0, w, 0), "f": (0, h / 2, 0, h), "b": (w, h / 2, w, h), "e": (0, 0, 0, h / 2), "c": (w, 0, w, h / 2)}
    for ch in text:
        if ch == ".":
            k.box((t * 2, 0.002, t * 2), (x - h * 0.10, 0, 0), m)
            x += h * 0.06
            continue
        for q in EP.SEG[int(ch)]:
            x0, z0, x1, z1 = seg[q]
            flat = z0 == z1
            k.box((abs(x1 - x0) - t * 0.8 if flat else t * 1.7, 0.002, t * 1.7 if flat else abs(z1 - z0) - t * 0.8), (x + (x0 + x1) / 2, 0, (z0 + z1) / 2), m, t * 0.3)
        x += w + h * 0.26
    return k.ob(name, None, at)


# ================================================================ dây nylon 5 cm đứt
def nylon_mat():
    return Q.grain("nylon_lay", (0.46, 0.43, 0.36), (0.74, 0.71, 0.63), scale=130, axis=(1, 1, 1), bump=0.35, dist=0.0006, rough=0.42, coat=0.25)


def nylon_break(S, z, cut, *, r=0.0255, seed=3):
    """Dây ba tao to bằng cổ tay: căng, xước dần vài sợi, rồi đứt; hai đầu tưa ra và giật về hai phía."""
    m, rng = nylon_mat(), np.random.default_rng(seed)
    for sg in (-1, 1):
        root = Q.empty(f"half{sg}")
        rp = EP.rope(f"nylon{sg}", [(0, 0, 0), (sg * 0.8, 0, 0), (sg * 1.9, 0, 0)], r, strands=3, wires=11, pitch=r * 9.5, mat=m)
        rp.parent = root
        k = Q.Kit()
        for _ in range(130):                                                       # tua sợi ở đầu đứt, cong về phía vừa bật ra
            a, ro, ln = rng.uniform(0, 6.283), r * math.sqrt(rng.uniform(0.02, 0.9)), rng.uniform(0.03, 0.105)
            fl, cu = rng.uniform(0.15, 0.95), rng.normal(size=2) * 0.018
            d = Vector((0, math.cos(a), math.sin(a)))
            pts = [Vector((sg * 0.02, 0, 0)) + d * ro + Vector((-sg * ln * u, 0, 0)) + d * ln * fl * u ** 1.8 + Vector((0, *(cu * math.sin(3.1 * u)))) for u in np.linspace(0, 1, 9)]
            k.tube(pts, 0.00085, m, n=5)
        tuft = k.ob(f"tuft{sg}", root)
        S.value(tuft, "hide_render", lambda g: g < cut)

        def fly(g, sg=sg):
            t = max(0.0, (g - cut) / 30.0)
            hum = 0.0012 * math.sin(g * 2.6) if t <= 0 else 0.0
            x = sg * 1.5 * (1 - math.exp(-t * 7.0))
            return Matrix.Translation((x, 0.05 * sg * math.sin(t * 24) * math.exp(-t * 4), z + hum + 0.07 * math.sin(t * 19) * math.exp(-t * 4) - 0.9 * t * t)) @ Matrix.Rotation(sg * 0.5 * math.sin(t * 15) * math.exp(-t * 5), 4, "Y")
        S.move(root, fly)
    for i in range(16):                                                            # vài sợi nhỏ bật ra trước khi đứt
        a, x0, f1 = rng.uniform(0, 6.283), rng.uniform(-0.09, 0.09), cut - rng.uniform(4, 34)
        d, ln = Vector((0, math.cos(a), math.sin(a))), rng.uniform(0.025, 0.06)
        side = 1 if rng.random() < 0.5 else -1
        fib = Q.Kit().tube([d * r * 0.95 + Vector((side * ln * u, 0, 0)) + d * ln * 0.75 * u ** 1.6 for u in np.linspace(0, 1, 9)], 0.0009, m, n=5).ob(f"pop{i}")
        S.move(fib, lambda g, x0=x0, f1=f1: Matrix.Translation((x0, 0, z)) @ Matrix.Diagonal((*(max(0.01, min(1.0, (g - f1) / 3.0)),) * 3, 1)), scale=True)
        S.value(fib, "hide_render", lambda g, f1=f1: g < f1 or g >= cut)


# ================================================================ đám đông: bản sao của những người đang kéo thật
def crowd_copies(names, step, times, *, axis=0.0, shift=0.45):
    """Gom những người tên trong `names` thành một nhóm rồi đặt bản sao dọc dây (và soi gương sang bên kia dây): hàng trăm người, bộ nhớ của một đội."""
    col = bpy.data.collections.new(f"team_{names[0]}")
    col["keep"] = True
    tops = tuple(f"{n}:" for n in names)
    for ob in bpy.data.objects:
        if ob.name.startswith(tops):
            col.objects.link(ob)
    sg = 1 if step > 0 else -1
    for i in range(times):
        for flip in (1, -1):
            if i == 0 and flip == 1:
                continue
            e = bpy.data.objects.new(f"copy{names[0]}_{i}{flip}", None)
            e.instance_type, e.instance_collection = "COLLECTION", col
            e.location, e.scale = (step * i + (sg * shift if flip < 0 else 0), 2 * axis if flip < 0 else 0, 0), (1, flip, 1)
            bpy.context.scene.collection.objects.link(e)


def crumbs(S, center, f0, *, n=80, color=(0.12, 0.09, 0.07), way=(0, 0, 0.8), size=(0.002, 0.007), speed=1.0, seed=2, name="crumb", floor=0.0):
    """Mảnh vụn văng lên rồi rơi xuống đất: hạt méo nhiều cỡ, không phải những viên bi. center(g) = chỗ văng."""
    rng, m = np.random.default_rng(seed), Q.col(f"{name}_{color}", color, rough=0.95)
    shapes = []
    for _ in range(4):
        b = bpy.data.meshes.new(name)
        v = rng.normal(size=(9, 3))
        v = v / np.linalg.norm(v, axis=1, keepdims=True) * rng.uniform(0.55, 1.0, (9, 1)) * (1, 0.8, 0.6)
        bm = bmesh.new()
        bmesh.ops.convex_hull(bm, input=[bm.verts.new(q) for q in v])
        bm.to_mesh(b)
        bm.free()
        b.materials.append(m)
        shapes.append(b)
    for i in range(n):
        ob = Q.put(f"{name}{seed}_{i}", shapes[i % 4])
        t0, r = f0 + rng.uniform(0, 7), rng.uniform(*size)
        v = (Vector(way) + Vector(rng.normal(size=3)) * 0.42) * speed * rng.uniform(0.5, 1.25)
        off, ax = Vector(rng.normal(size=3)) * 0.018, Vector(rng.normal(size=3)).normalized()

        def at(g, t0=t0, r=r, v=v, off=off, ax=ax):
            t = max(0.0, (g - t0) / 30.0)
            p = Vector(center(t0)) + off
            if v.z > 0 or p.z > floor:                                             # rơi tới đất thì nằm lại
                disc = v.z ** 2 + 2 * 9.8 * max(0.0, p.z - floor)
                t = min(t, (v.z + math.sqrt(disc)) / 9.8)
            q = p + v * t + Vector((0, 0, -4.9 * t * t))
            q.z = max(q.z, floor)
            return Matrix.Translation(q) @ Matrix.Rotation(t * 14, 4, ax) @ Matrix.Scale(r if g >= t0 else r * 0.01, 4)
        S.move(ob, at, scale=True)
