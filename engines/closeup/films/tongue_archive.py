"""Phim `tongue`, trong nhà: kho báo cũ (C03), bảng ghim (C04), hai thanh thép và gỗ (C07)."""
import math
import os

import belly_water as W
import bpy
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
import tongue_kit as T
import tug_parts as TP
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from moves import mood
from moves_core import _pose, STAND_Z
from props import col, grain, Kit

ease, path, st = T.ease, T.path, T.st
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
DOC = {"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "bun", "top": "sweater:#8c6a3c", "bottom": "trousers:#2b2e36", "shoes": "sneakers:#cfc8b8", "glasses": "#1c1410", "face": 31}


# ================================================================ giấy báo
def paper_mat(name, front, back=None, *, tone=(1.0, 0.97, 0.90), rough=0.85):
    """Giấy in ảnh `front` (mặt sau `back`), toạ độ ảnh ở thuộc tính `uvw`; thiếu ảnh thì giấy trơn ngả vàng."""
    def make(n):
        m, nt, p = R._nodes(n)
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "uvw"

        def img(file, flip=False):
            f = os.path.join(IMG, file)
            if not os.path.exists(f):
                q = nt.nodes.new("ShaderNodeRGB")
                q.outputs[0].default_value = (0.55, 0.47, 0.34, 1)
                return q.outputs[0]
            t, v = nt.nodes.new("ShaderNodeTexImage"), at.outputs["Vector"]
            t.image = bpy.data.images.load(f, check_existing=True)
            if flip:
                mp = nt.nodes.new("ShaderNodeMapping")
                mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (-1, 1, 1), (1, 0, 0)
                nt.links.new(v, mp.inputs[0])
                v = mp.outputs[0]
            nt.links.new(v, t.inputs["Vector"])
            return t.outputs[0]
        last = img(front)
        if back:
            geo, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(geo.outputs["Backfacing"], mx.inputs[0])
            nt.links.new(last, mx.inputs[6])
            nt.links.new(img(back, True), mx.inputs[7])
            last = mx.outputs[2]
        tint = nt.nodes.new("ShaderNodeMix")
        tint.data_type, tint.blend_type, tint.inputs[0].default_value, tint.inputs[7].default_value = "RGBA", "MULTIPLY", 1.0, (*tone, 1)
        nt.links.new(last, tint.inputs[6])
        nt.links.new(tint.outputs[2], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = rough
        R._bump(nt, p, R._noise(nt, R._coords(nt), 38, 5, 0.6), 0.25, 0.0008)
        return m
    return Q.mat(name, make)


def _uv(ob, u, v):
    ob.data.attributes.new("uvw", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.stack([u, v, 0 * u], -1).astype(np.float32).ravel())
    return ob


def leaf(name, w, h, mat, z, *, lift=0.004, seed=1, n=26):
    """Tờ giấy phẳng w × h, góc trái dưới tại gốc, hơi gợn. Trả về vật."""
    x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    zz = z + lift * (P.fbm(x * 2.2 + seed, y * 2.2, seed, 3) - 0.35) * (4 * x * (1 - x) + 0.5)
    ob = P.put(name, P.quads(name, np.stack([x * w, y * h, zz], -1).reshape(-1, 3), W.grid_faces(n, n), mat))
    return _uv(ob, x, y)


def bundle(name, w, h, d, mat, edge, *, seed=1, sag=0.0):
    """Một tờ báo gấp: mặt trên in chữ, cạnh thấy nhiều lớp giấy. Gốc = tâm đáy."""
    root = Q.empty(name)
    k, r = Kit(), R.rng(seed)
    n = max(3, int(d / 0.0016))
    for i in range(n):
        e = r.uniform(-0.0022, 0.0022)
        k.box((w - 0.002 + e, h - 0.002 + r.uniform(-0.002, 0.002), d / n * 0.72), (e * 0.5, 0, d * (i + 0.5) / n), edge, 0)
    k.ob(f"{name}_leaves", root)
    top = leaf(f"{name}_face", w, h, mat, d + 0.0004, lift=0.0016 + sag, seed=seed)
    top.parent = root
    top.location = (-w / 2, -h / 2, 0)
    return root


def decks(ob):
    """Cao độ các tầng kệ của một mẫu quét: bắn tia từ trên xuống ở giữa kệ."""
    me = ob.data
    tr = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    lo, hi = np.min([v.co for v in me.vertices], 0), np.max([v.co for v in me.vertices], 0)
    c, z, out = (lo + hi) / 2, float(hi[2]) + 0.1, []
    for _ in range(60):
        hit, no, _i, _d = tr.ray_cast(Vector((float(c[0]), float(c[1]), z)), Vector((0, 0, -1)))
        if hit is None:
            break
        if no.z > 0.5:
            out.append(float(hit.z))
        z = hit.z - 0.004
    return out


def stacks(S, *, lamp=True):
    """Kho lưu trữ: ba vách kệ gỗ quét thật chất thùng hồ sơ, sàn ván, tường vàng cũ, đèn bàn."""
    P.begin(S, far=60.0, exposure=0.10)
    S.sky((0.020, 0.018, 0.016), 1.0)
    P.plane("floor", -3.4, 3.4, -3.4, 3.4, P.planks("archive_floor", (0.13, 0.075, 0.040), (0.27, 0.17, 0.095)))
    wall = P.plaster("archive_wall", (0.33, 0.28, 0.205))
    k = Kit()
    for s in (-1, 1):
        k.box((6.8, 0.1, 3.0), (0, s * 3.3, 1.5), wall).box((0.1, 6.8, 3.0), (s * 3.3, 0, 1.5), wall)
    k.box((6.8, 6.8, 0.1), (0, 0, 3.05), wall)
    k.ob("archive_room")
    rnd, first = R.rng(6), None
    edge = grain("paper_edge", (0.40, 0.32, 0.20), (0.66, 0.56, 0.40), scale=40, axis=(0.3, 0.3, 14), bump=0.4, dist=0.0008, rough=0.9)
    for side in range(4):
        spin = Matrix.Rotation(side * math.pi / 2, 4, "Z")
        for i in range(-2, 3):
            at = spin @ Vector((i * 1.04, 2.98, 0))
            sh = P.imported("Shelf_01", None, at, side * math.pi / 2)
            first = first or decks(sh)
            for z in [q for q in first if q < 1.95]:
                x = -0.44
                while x < 0.36:
                    if rnd.random() < 0.70:
                        w = rnd.uniform(0.20, 0.25)
                        b = P.imported("cardboard_box_01", w * 1.05, spin @ Vector((i * 1.04 + x + w / 2, 2.955, z + 0.001)), side * math.pi / 2 + math.pi / 2 + rnd.uniform(-0.05, 0.05))
                        b.scale = [q * f for q, f in zip(b.scale, (0.92, 1.0, 1.0), strict=True)]
                        x += w + 0.02
                    else:                                                          # chồng báo buộc nằm trên kệ
                        h = rnd.uniform(0.05, 0.13)
                        c = Kit().box((0.24, 0.17, h), (0, 0, h / 2), edge, 0.004)
                        ob = c.ob(f"shelf_papers{side}{i}{x:.2f}{z:.2f}")
                        ob.matrix_basis = Matrix.Translation(spin @ Vector((i * 1.04 + x + 0.13, 2.96, z + 0.001))) @ Matrix.Rotation(side * math.pi / 2, 4, "Z")
                        x += 0.27
    if lamp:
        P.soft((0.3, 0.2, 2.75), (0, 0, 0.8), 34, (1.0, 0.80, 0.56), 0.9)
        P.soft((-2.0, 1.4, 2.3), (0, -0.2, 1.0), 26, (0.72, 0.82, 1.0), 1.3)
        P.soft((2.2, -0.6, 2.2), (0, 0, 1.0), 16, (1.0, 0.86, 0.68), 1.2)
    return edge


TOP = 0.788                                                                        # mặt bàn thép quét thật
PW, PH = 0.29, 0.40


def _desk():
    return P.imported("metal_office_desk", None, (0, 0.16, 0), math.pi)


def press(S):
    """C03: nhà nghiên cứu lật báo cũ rồi đặt từng tờ lên chồng ngày càng cao."""
    f = lambda w, n=1: S.f("C03", w, n)  # noqa: E731
    a = f(0)
    b0, b1 = f("dug") - 6, f("a") + 1                                              # lật trang
    put0, put1 = f("hundred") + 2, f("real") - 2                                   # đặt tờ lên chồng
    put2, put3 = f("cases") + 4, f("newspapers") + 8
    pile = Vector((-0.50, 0.13, TOP))
    base_h = 0.196
    turn = lambda g: ease(g, b0, b1)  # noqa: E731
    y0 = -0.06

    def curl(g, n=40):
        """Mặt cắt của tờ đang lật: mép ngoài đi trước."""
        t, s = turn(g), np.linspace(0, 1, n)
        ph = math.pi * np.array([st(1.75 * t - 0.75 * (1 - q)) for q in s])
        ph = np.where(t > 0.995, math.pi, ph)
        dx, dz = np.cos(ph) * PW / (n - 1), np.sin(ph) * PW / (n - 1)
        x, z = np.concatenate([[0], np.cumsum(dx[:-1])]), np.concatenate([[0], np.cumsum(dz[:-1])])
        return x, z
    corner = lambda g: Vector((float(curl(g)[0][-1]), y0 + 0.10, TOP + 0.016 + float(curl(g)[1][-1])))  # noqa: E731
    pose = _pose((0, 0.03, STAND_Z - 0.004), (9, 0, 0), (9, 0, 0), (9, 0, 0), feet={"R": (-0.11, 0.0, 6, 0), "L": (0.11, -0.05, -6, 0)}, look=(0, -0.62, 0.80), splay=(5, 5))
    root = moves.place((0.0, -0.44, 0), 180, 0.94)
    m = moves.Move(pose, {}, lambda _g: root).plus(moves.idle("curious", 5, arms=False, shift=False, look=False, k=0.5))
    glance = path([(a, (0.05, -0.62, 0.80)), (put0 - 4, (0.05, -0.62, 0.80)), (put0 + 12, (0.55, -0.62, 0.95)), (put3 + 4, (0.50, -0.62, 1.0))])
    m = m.but("look", look=lambda g: (1.0, glance(g)))
    home = Vector((0.20, y0 + 0.05, TOP + 0.020))
    rest_l = Vector((-0.20, y0 + 0.02, TOP + 0.022))
    out = lambda g: ease(g, b0 - 12, b0 - 1) * (1 - ease(g, b1 - 3, b1 + 9))  # noqa: E731

    def right(g):                                                                  # tay phải (phía +x) dắt mép tờ báo sang trái
        return home.lerp(corner(g) + Vector((0, 0, 0.012)), out(g))
    ways = {}

    def sheet_at(i, g):                                                            # tờ báo gấp thứ i: từ giữa bàn bay sang chồng
        s, e = ((put0, put1), (put2, put3))[i]
        p0, p1 = Vector((-0.06 + 0.02 * i, 0.24, TOP + 0.020)), pile + Vector((0.004 * i, -0.005 * i, base_h + 0.0145 * i))
        u = ease(g, s, e)
        return p0.lerp(p1, u) + Vector((0, 0, 0.13 * math.sin(math.pi * u) + 0.0015)) if g < e else p1
    ways["at"] = sheet_at

    def left(g):                                                                   # tay trái (phía −x) bê hai tờ lần lượt
        pts = rest_l
        for i, (s, e) in enumerate(((put0, put1), (put2, put3))):
            k = ease(g, s - 12, s - 1) * (1 - ease(g, e + 1, e + 10))
            hold = sheet_at(i, g) + Vector((0.02, -0.100, 0.022))
            pts = pts.lerp(hold, k)
        return pts + Vector((0, 0, 0.019))
    flat = {"had": (0, -0.97, -0.10), "hap": (0, 0.06, -1.0)}
    m = m.but("R", **moves.hand_on(lambda g: right(g), "R", root=m["root"], body=m.pose, curl=lambda g: 0.22 + 0.45 * out(g), out=0.5, had=lambda g: (0.15 * out(g), -0.95, 0.10), hap=lambda g: (0.55 * out(g), 0.06, -1.0 + 0.3 * out(g))))
    m = m.but("L", **moves.hand_on(left, "L", root=m["root"], body=m.pose, curl=0.12, out=0.5, **flat))
    S.person("doc", look=DOC, keys=[(a - 5, mood("focus", 0.7), 0), (put0, mood("curious", 0.8), 12), (f("real"), mood("awe", 0.7), 10), (put3, mood("doubt", 0.7), 12)], **m)
    S.track("page", lambda g: Vector((0.0, y0 + PH / 2, TOP + 0.02)))
    S.track("pile", lambda g: pile + Vector((0, 0, base_h)))
    if S.ghost:
        return
    edge = stacks(S)
    _desk()
    pages = [paper_mat(f"news{i}", f"tongue_news{i}.jpg") for i in range(5)]
    left_, right_ = leaf("page_left", PW, PH, pages[0], 0.0, seed=2), leaf("page_right", PW, PH, pages[3], 0.0, seed=3)
    under = Kit()
    for i in range(6):
        under.box((PW * 2 - 0.004 * i, PH - 0.002 * (i % 3), 0.0016), (0, y0 + PH / 2, TOP + 0.0012 + 0.0019 * i), edge, 0)
    under.ob("page_block")
    left_.location, right_.location = (-PW, y0, TOP + 0.0135), (0, y0, TOP + 0.0135)
    n, k = 40, 14
    turnm = paper_mat("news_turn", "tongue_news1.jpg", "tongue_news2.jpg")
    v = np.linspace(0, 1, k)

    def sheet(g):
        x, z = curl(g, n)
        lag = 1 + 0.10 * math.sin(math.pi * turn(g)) * (v - 0.25)                   # góc dưới được tay dắt đi trước
        Z = TOP + 0.0165 + z[:, None] * lag[None]
        return np.stack([np.repeat(x[:, None], k, 1), np.broadcast_to(y0 + v * PH, (n, k)), Z], -1).reshape(-1, 3)
    fs = W.grid_faces(n, k)
    ob = W.morph(S, "page_turning", sheet, fs, turnm, shadow=True)
    uu, vv = np.meshgrid(np.linspace(0, 1, n), v, indexing="ij")
    _uv(ob, uu, vv)
    rnd, z = R.rng(8), 0.0                                                         # chồng báo đã có sẵn
    i = 0
    while z < base_h - 0.004:
        d = 0.0140
        b = bundle(f"old{i}", 0.30, 0.215, d, pages[i % 5], edge, seed=i + 2)
        b.matrix_basis = Matrix.Translation(pile + Vector((rnd.uniform(-0.007, 0.007), rnd.uniform(-0.007, 0.007), z))) @ Matrix.Rotation(rnd.uniform(-0.06, 0.06), 4, "Z")
        z += d
        i += 1
    for i in range(2):
        b = bundle(f"fresh{i}", 0.30, 0.215, 0.0140, pages[(i * 2 + 4) % 5], edge, seed=30 + i)
        cut = f("hundred") - 0.5                                                   # trước khi cắt góc, hai tờ này chưa nằm trên bàn (chúng che trang đang lật)
        S.move(b, lambda g, i=i, cut=cut: Matrix.Translation(sheet_at(i, g) if g > cut else (0, 0, -9)) @ Matrix.Rotation(0.04 - 0.09 * i, 4, "Z"))
    for j, (x, y, hh) in enumerate(((0.62, 0.30, 9), (0.62, 0.02, 5), (-0.80, 0.34, 7))):
        for i in range(hh):
            b = bundle(f"side{j}_{i}", 0.30, 0.215, 0.0140, pages[(i + j) % 5], edge, seed=50 + i + 10 * j)
            b.matrix_basis = Matrix.Translation((x + rnd.uniform(-0.008, 0.008), y + rnd.uniform(-0.008, 0.008), TOP + 0.014 * i)) @ Matrix.Rotation(rnd.uniform(-0.10, 0.10), 4, "Z")
    P.imported("desk_lamp_arm_01", 0.62, (0.40, 0.46, TOP), 2.5)
    P.soft((0.28, 0.42, TOP + 0.50), (0.0, 0.12, TOP), 5.0, (1.0, 0.76, 0.48), 0.10)
    P.imported("stationery_supplies", None, (0.36, 0.30, TOP), 0.4, part="pencilcup")
    del ways


# ================================================================ C04: bảng ghim
def board(S):
    """Bảng ghim của nhà nghiên cứu: năm ảnh lan can chiếm giữa bảng; cô ghim nốt tấm cuối đúng lúc nói "railings"."""
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    a, hit = f(0), f("railings")
    bz, by = 1.36, 0.0
    w, h = 0.158, 0.118
    slot = Vector((0.085, by - 0.004, 1.415))
    root = moves.place((0.40, -0.50, 0), 162, 0.94)
    m = moves.Move({**moves.STAND, "look": (0.0, -1.0, 1.42)}, {}, lambda _g: root).plus(moves.idle("curious", 7, arms=False, shift=False, look=False, k=0.7))
    photo = path([(a - 5, (0.20, -0.30, 1.16)), (f("kids"), (0.20, -0.30, 1.18)), (hit - 3, tuple(slot + Vector((0, -0.010, 0)))), (hit + 2, tuple(slot)), (f(1.0) + 3, tuple(slot))])
    away = lambda g: ease(g, hit + 14, hit + 30)  # noqa: E731
    pin = Vector((0.0, 0.0, h / 2 - 0.008))
    tip = lambda g: photo(g) + pin + Vector((0.02, -0.30, -0.20)) * away(g)  # noqa: E731
    import habit_home as HH  # noqa: PLC0415
    m = HH.reach_tip(m, "L", lambda g: tip(g) + Vector((0, -0.010, 0)), (0.06, -0.62, 0.78), (0.06, -0.78, -0.62), curl=0.16)
    look = path([(a - 5, tuple(m.own((0.2, -0.3, 1.2)))), (hit - 8, tuple(m.own(slot))), (f("top"), tuple(m.own((-0.1, 0.0, 1.35)))), (f(1.0) + 3, tuple(m.own((-0.1, 0.0, 1.35))))])
    m = m.but("look", look=lambda g: (1.0, look(g)))
    S.person("doc", look=DOC, keys=[(a - 5, mood("focus", 0.6), 0), (hit + 4, mood("proud", 0.8), 14)], **m)
    S.track("slot", lambda _g: Vector(slot))
    if S.ghost:
        return
    P.begin(S, far=60.0, exposure=0.06)
    S.sky((0.030, 0.028, 0.026), 1.0)
    wall = P.plaster("office_wall", (0.20, 0.27, 0.27))
    Kit().box((6, 0.1, 3.2), (0, 0.085, 1.6), wall).ob("office_wall")
    P.plane("floor", -3, 3, -4, 0.1, P.planks("office_floor", (0.20, 0.12, 0.065), (0.36, 0.235, 0.135)))
    cork = grain("cork", (0.26, 0.155, 0.075), (0.56, 0.385, 0.215), scale=95, bump=0.7, dist=0.0014, rough=0.92)
    oak = grain("board_oak", (0.17, 0.095, 0.045), (0.34, 0.215, 0.115), scale=6, axis=(6, 6, 0.6), bump=0.3, dist=0.001, rough=0.5, coat=0.2)
    bw, bh = 0.98, 1.10
    k = Kit().box((bw, 0.018, bh), (0, by + 0.012, bz), cork)
    for s in (-1, 1):
        k.box((0.036, 0.032, bh + 0.07), (s * (bw / 2 + 0.016), by + 0.010, bz), oak, 0.004).box((bw + 0.0, 0.032, 0.036), (0, by + 0.010, bz + s * (bh / 2 + 0.016)), oak, 0.004)
    k.ob("board")
    rows = [(-0.33, 1.77, "pole0"), (-0.10, 1.785, "fence0"), (0.13, 1.76, "pole1"), (0.345, 1.78, "gate0"), (-0.32, 1.585, "fence1"), (0.33, 1.59, "pole2"),
            (-0.095, 1.60, "rail0"), (0.105, 1.592, "rail1"), (-0.105, 1.42, "rail2"), (-0.10, 1.235, "rail3"), (-0.335, 1.36, "gate1")]
    rnd = R.rng(12)
    red, steel = col("pin_red", (0.62, 0.035, 0.025), rough=0.22, coat=0.6), col("pin_steel", (0.6, 0.6, 0.6), rough=0.25, metal=1.0)
    pins = Kit()

    def print_(name, file, at, tilt, size=(w, h)):
        m_ = paper_mat(f"print_{file}", f"tongue_{file}.jpg", tone=(1, 1, 1), rough=0.32)
        o = leaf(name, size[0], size[1], m_, 0.0, lift=0.0022, seed=rnd.randint(1, 90), n=14)
        o.data.transform(Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Translation((-size[0] / 2, -size[1] / 2, 0)))
        o.matrix_basis = Matrix.Translation(at) @ Matrix.Rotation(tilt, 4, "Y")
        return o

    def pin_(kit, at):
        kit.lathe([(0.0, -0.0125), (0.0044, -0.0120), (0.0050, -0.0100), (0.0030, -0.0070), (0.0030, -0.0045), (0.0058, -0.0032), (0.0058, -0.0022), (0, -0.002)], red, at, "Y", 18)
        kit.tube([at, at + Vector((0, 0.008, 0))], 0.0006, steel, n=6)
    for i, (x, z, file) in enumerate(rows):
        print_(f"photo{i}", file, (x, by - 0.0035, z), rnd.uniform(-0.05, 0.05))
        pin_(pins, Vector((x, by - 0.004, z + h / 2 - 0.008)))
    for i, (x, z, file, size) in enumerate(((0.325, 1.40, "card_age", (0.165, 0.105)), (0.10, 1.225, "card_rail", (0.165, 0.105)), (-0.32, 1.13, "clip0", (0.17, 0.22)), (0.33, 1.10, "clip1", (0.17, 0.22)), (0.0, 1.00, "clip2", (0.22, 0.17)))):
        print_(f"card{i}", file, (x, by - 0.0035, z), rnd.uniform(-0.04, 0.04), size)
        pin_(pins, Vector((x, by - 0.004, z + size[1] / 2 - 0.008)))
    pins.ob("pins")
    last = print_("photo_last", "rail4", (0, 0, 0), 0)
    S.move(last, lambda g: Matrix.Translation(photo(g)) @ Matrix.Rotation(0.10 * (1 - ease(g, hit - 20, hit)) - 0.02, 4, "Y") @ Matrix.Rotation(-0.35 * (1 - ease(g, hit - 24, hit - 2)), 4, "X"))
    lp = Kit()
    pin_(lp, Vector((0, 0, 0)))
    lp = lp.ob("pin_last")
    S.move(lp, lambda g: Matrix.Translation(photo(g) + pin + Vector((0, -0.0005, 0))))
    P.soft((-1.1, -1.5, 2.5), (0, 0, 1.4), 38, (1.0, 0.88, 0.72), 0.8)
    P.soft((1.6, -1.6, 2.0), (0.2, -0.2, 1.4), 20, (0.76, 0.88, 1.0), 1.2)


# ================================================================ C07: hai thanh, thép và gỗ
WARM, COLD_, BAR = 37.0, -10.0, 0.160
ALPHA = {"steel": 1.3e-5, "wood": 1.2e-7}                                          # khuếch tán nhiệt (m²/s): thép ~50 W/mK, gỗ ~0,1 W/mK


def heat(kind, z, t):
    """Nhiệt độ thật dọc thanh sau t giây chân thanh chạm nguồn ấm 37 °C, lúc đầu −10 °C (nghiệm erfc của thanh dài)."""
    x = np.asarray(z, float) / (2 * math.sqrt(ALPHA[kind] * max(t, 1e-3)))
    y = 1 / (1 + 0.3275911 * x)
    er = y * (0.254829592 + y * (-0.284496736 + y * (1.421413741 + y * (-1.453152027 + y * 1.061405429)))) * np.exp(-x * x)
    return COLD_ + (WARM - COLD_) * er


IRON = [(0.0, (0.002, 0.001, 0.020)), (0.16, (0.030, 0.003, 0.130)), (0.36, (0.235, 0.006, 0.260)), (0.56, (0.680, 0.070, 0.070)), (0.74, (0.950, 0.270, 0.008)), (0.90, (1.0, 0.680, 0.060)), (1.0, (1.0, 0.960, 0.700))]


def _bars(S, thermal=False, clock=None):
    """Thanh thép và thanh gỗ cùng cỡ đứng trên tấm sưởi; thermal = nhìn qua máy ảnh nhiệt."""
    z0, w = TOP + 0.052, 0.026
    xs = {"steel": -0.034, "wood": 0.034}
    n = 90
    for kind, x in xs.items():
        prof = np.linspace(0, BAR, n)
        c = 0.0022
        ring = np.array([(-w / 2 + c, -w / 2), (w / 2 - c, -w / 2), (w / 2, -w / 2 + c), (w / 2, w / 2 - c), (w / 2 - c, w / 2), (-w / 2 + c, w / 2), (-w / 2, w / 2 - c), (-w / 2, -w / 2 + c)])
        co = np.concatenate([np.stack([np.repeat(ring[None, :, 0], n, 0) + x, np.repeat(ring[None, :, 1], n, 0), np.repeat(prof[:, None], 8, 1) + z0], -1).reshape(-1, 3), [(q[0] + x, q[1], z0 + BAR) for q in ring]])
        f = W.grid_faces(n, 8, True)
        cap = np.array([(0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)]) + n * 8
        if thermal:
            m = _thermal_mat(S, f"heat_{kind}", kind, z0, clock)
        elif kind == "steel":
            m = grain("bar_steel", (0.34, 0.35, 0.36), (0.56, 0.57, 0.58), scale=4, axis=(16, 16, 0.4), bump=0.03, dist=0.0002, rough=0.30, metal=0.95)
        else:
            m = grain("bar_wood", (0.32, 0.19, 0.095), (0.62, 0.43, 0.25), scale=34, axis=(3.0, 3.0, 0.16), bump=0.35, dist=0.0005, rough=0.62)
        P.put(f"bar_{kind}", P.quads(f"bar_{kind}", co, np.concatenate([f, cap]), m, smooth=False))
    return z0


def _iron(nt, t):
    return R._ramp(nt, t, IRON)


def _thermal_mat(S, name, kind, z0, clock):
    """Màu giả của máy ảnh nhiệt: mỗi điểm sáng theo nhiệt độ tính bằng phương trình truyền nhiệt."""
    m, nt, out = W._new(name)
    vec, _g = W._pos(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(vec, sep.inputs[0])
    z = T.BK.math_(nt, "SUBTRACT", sep.outputs["Z"], z0)
    half = W._clock(S, nt, lambda g: 1.0 / (2 * math.sqrt(ALPHA[kind] * max(clock(g), 0.02))))
    x = T.BK.math_(nt, "MULTIPLY", z, half)
    # erfc bằng nút: cùng công thức với heat()
    y = T.BK.math_(nt, "DIVIDE", 1.0, T.BK.math_(nt, "MULTIPLY_ADD", x, 0.3275911, 1.0))
    poly = 1.061405429
    for c in (-1.453152027, 1.421413741, -0.284496736, 0.254829592):
        poly = T.BK.math_(nt, "MULTIPLY_ADD", y, poly, c)
    er = T.BK.math_(nt, "MULTIPLY", T.BK.math_(nt, "MULTIPLY", y, poly), T.BK.math_(nt, "EXPONENT", T.BK.math_(nt, "MULTIPLY", T.BK.math_(nt, "MULTIPLY", x, x), -1.0)))
    em = nt.nodes.new("ShaderNodeEmission")
    grainy = R._noise(nt, vec, 900, 2, 0.5)
    shade = T.BK.math_(nt, "ADD", T.BK.math_(nt, "MULTIPLY_ADD", er, 0.90, 0.055), T.BK.math_(nt, "MULTIPLY", T.BK.math_(nt, "SUBTRACT", grainy, 0.5), 0.05), clamp=True)
    nt.links.new(_iron(nt, shade), em.inputs[0])
    em.inputs[1].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs[0])
    m["own"] = True
    return m


def _flat_heat(name, level, spread=0.05):
    """Vật nền trong ảnh nhiệt: một mức nhiệt, hơi loang."""
    m, nt, out = W._new(name)
    vec, _g = W._pos(nt)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.4
    n = T.BK.math_(nt, "MULTIPLY", T.BK.math_(nt, "SUBTRACT", R._noise(nt, vec, 9, 4, 0.6), 0.5), spread * 2)
    v = T.BK.math_(nt, "SUBTRACT", T.BK.math_(nt, "ADD", n, level), T.BK.math_(nt, "MULTIPLY", lw.outputs["Facing"], spread * 1.4), clamp=True)
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(_iron(nt, v), em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _plate(body, top):
    """Tấm sưởi phòng thí nghiệm: thân sơn trắng ngà, mặt gốm, núm vặn. Mặt trên ở TOP + 0,052."""
    k = Kit().box((0.205, 0.190, 0.040), (0, 0.0, TOP + 0.024), body, 0.010).box((0.178, 0.165, 0.009), (0, 0.0, TOP + 0.0475), top, 0.0035)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.lathe([(0.010, 0), (0.010, 0.005), (0, 0.005)], top, (sx * 0.08, sy * 0.075, TOP), n=14)
    k.lathe([(0.0135, 0), (0.0125, 0.013), (0, 0.0135)], body, (0.062, -0.0945, TOP + 0.024), "Y", 28, mx=Matrix.Translation((0, -0.189, 0)) @ Matrix.Diagonal((1, -1, 1, 1)))
    return k


def bars(S):
    """C07 nửa đầu: bàn thí nghiệm, tay đặt nốt thanh gỗ cạnh thanh thép trên tấm sưởi 37 độ."""
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    a = f(0)
    set_ = f("pulls") - 2
    grab = lambda g: ease(g, set_ + 3, set_ + 18)  # noqa: E731
    down = lambda g: 0.055 * (1 - ease(g, a - 8, set_))  # noqa: E731
    root = moves.place((-0.02, 0.60, 0), 0, 0.94)
    m = moves.Move({**moves.STAND, "look": (0.03, -0.62, 0.98)}, {}, lambda _g: root).plus(moves.idle("curious", 3, arms=False, shift=False, look=False, k=0.6), {"+sp": lambda _g: (1.0, (7, 0, 0)), "+ch": lambda _g: (1.0, (8, 0, 0))})
    z0 = TOP + 0.052
    spot = lambda g: Vector((0.034 + 0.012 + 0.12 * grab(g), 0.012 + 0.06 * grab(g), z0 + BAR * 0.70 + down(g) + 0.03 * grab(g)))  # noqa: E731
    m = m.but("L", **moves.hand_on(spot, "L", root=m["root"], body=m.pose, had=(-0.45, -0.86, 0.05), hap=(-0.86, 0.45, -0.10), curl=lambda g: 0.62 - 0.38 * grab(g), out=0.6))
    m = m.but("R", **moves.hand_on(lambda _g: Vector((-0.27, 0.12, TOP + 0.020)), "R", root=m["root"], body=m.pose, had=(0.15, -0.95, -0.05), hap=(0, 0.05, -1), curl=0.25, out=0.5))
    S.person("doc", look={**DOC, "suit": "lab", "gloves": "#3b6ea8"}, keys=[(a - 5, mood("focus", 0.8), 0), (f("heat"), mood("curious", 0.8), 10)], **m)
    S.track("bars", lambda _g: Vector((0, 0, z0 + BAR * 0.5)))
    if S.ghost:
        return
    places.sport_lab(S, "evening", treadmill=None, plates=False, people=False)
    _desk()
    _bars(S)
    wood = bpy.data.objects.get("bar_wood") or next(o for o in bpy.data.objects if o.name.startswith("bar_wood"))
    S.move(wood, lambda g: Matrix.Translation((0, 0, down(g))))
    _plate(col("plate_body", (0.60, 0.61, 0.60), rough=0.35, coat=0.3), col("plate_top", (0.055, 0.058, 0.062), rough=0.22, coat=0.4)).ob("hotplate")
    scr = col("plate_lcd", (0.004, 0.007, 0.006), rough=0.1, coat=0.8)
    Kit().box((0.074, 0.002, 0.024), (-0.030, -0.0955, TOP + 0.025), scr, 0.0008).ob("plate_screen")
    TP.digits("37", col("plate_digit", (0.25, 0.95, 0.55), glow=2.6), (-0.050, -0.0972, TOP + 0.0175), 0.0155, "plate_read")
    P.imported("industrial_microscope", 0.42, (0.52, 0.34, TOP), -0.5)
    P.imported("clipboard", 0.31, (-0.42, 0.16, TOP), 0.3)
    P.soft((-0.9, -1.1, 1.9), (0, 0, 0.95), 20, (1.0, 0.93, 0.84), 0.8)
    P.soft((0.9, -0.7, 1.5), (0, 0, 0.92), 9, (0.70, 0.84, 1.0), 0.5)


def thermal(S):
    """C07 nửa sau: cùng khung cảnh qua máy ảnh nhiệt; hai phút thật nén vào hai giây. Vệt ấm leo cao trong thép, gần như không nhích trong gỗ."""
    f = lambda w, n=1: S.f("C07", w, n)  # noqa: E731
    h0, h1 = f("heat"), f("faster") + 6
    secs = lambda g: 0.6 + 119.4 * min(1.0, max(0.0, (g - h0) / (h1 - h0)))  # noqa: E731
    if S.ghost:
        return
    P.begin(S, far=20.0, exposure=0.0)
    S.shutter = 0.02                                                               # chữ số đổi tức thì: để màn trập mở thì hai số nhoè vào nhau
    S.sky((0.010, 0.002, 0.045), 1.0)
    z0 = _bars(S, True, secs)
    _plate(_flat_heat("heat_body", 0.42), _flat_heat("heat_top", 0.965, 0.02)).ob("hotplate_heat")
    Kit().box((2.2, 1.0, 0.03), (0, 0.2, TOP - 0.015), _flat_heat("heat_desk", 0.17, 0.05)).ob("desk_heat")
    Kit().box((4, 0.05, 3), (0, 1.4, 1.2), _flat_heat("heat_wall", 0.10, 0.04)).ob("wall_heat")
    white, ink = col("hud_white", (0.95, 0.96, 0.98), glow=1.0), col("hud_ink", (0.003, 0.003, 0.008), rough=0.9)
    on = lambda x, z: (0.012 + (x - 0.012) * 0.80, 0.935 + (z - 0.935) * 0.80)  # noqa: E731   chữ dán trên màn hình máy ảnh, trước mọi vật
    (x, lo), (_x, hi), y = on(0.084, z0 + 0.050), on(0.084, z0 + BAR - 0.006), -0.112  # thang nhiệt bên phải
    m, nt, out = W._new("hud_scale")
    vec, _g = W._pos(nt)
    sep, em = nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeEmission")
    nt.links.new(vec, sep.inputs[0])
    nt.links.new(_iron(nt, T.BK.math_(nt, "DIVIDE", T.BK.math_(nt, "SUBTRACT", sep.outputs["Z"], lo), hi - lo, clamp=True)), em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    Kit().box((0.0094, 0.001, hi - lo + 0.0018), (x, y + 0.0008, (lo + hi) / 2), white).box((0.0078, 0.001, hi - lo), (x, y, (lo + hi) / 2), m).ob("hud_bar")
    del ink

    def label(text, at, h):
        cu = bpy.data.curves.new(f"hud_{text}", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = text, h, "CENTER", "CENTER"
        cu.materials.append(white)
        o = P.put(f"hud_{text}", cu, None, at)
        o.rotation_euler = (math.pi / 2, 0, 0)
        return o
    label("37°C", (x - 0.001, y, hi + 0.0068), 0.0078)
    label("-10°C", (x - 0.001, y, lo - 0.0068), 0.0078)
    label("STEEL", (on(-0.034, 0)[0], y, on(0, z0 + BAR + 0.012)[1]), 0.0096)
    label("WOOD", (on(0.034, 0)[0], y, on(0, z0 + BAR + 0.012)[1]), 0.0096)
    for i in range(13):                                                            # đồng hồ tua nhanh: 0:00 → 2:00
        s = i * 10
        o = label(f"{s // 60}:{s % 60:02d}", (0, y, 0), 0.0125)
        S.move(o, lambda g, i=i: Matrix.Translation((on(0, 0)[0], y, on(0, z0 + BAR + 0.034)[1])) @ Matrix.Rotation(math.pi / 2, 4, "X") @ Matrix.Scale(1.0 if min(12, int(secs(g) / 10 + 0.02)) == i else 1e-4, 4), scale=True)
    S.track("front", lambda g: Vector((-0.034, 0, z0 + min(BAR, 0.9 * 2 * math.sqrt(ALPHA["steel"] * secs(g))))))


def photos(S):
    """Không có trong phim: nơi chụp các tấm ảnh cũ (lan can, cột, cổng lưới, hàng rào) để in lên báo và bảng ghim."""
    import tongue_yard as Y  # noqa: PLC0415
    T.places.snowy_park(S, "day", stall=False, people=False, falling=False)
    Y._fence(0.98, -1.2)
    T.railing(S, Vector((0, 0, 0.92)), x0=-0.9, x1=2.2, frost=0.7)
    T.railing(S, Vector((0, -7.0, 0.80)), x0=-3.2, x1=3.2, frost=0.5, name="old_rail")
    P.imported("modular_chainlink_fence", None, (5.2, 1.0, 0), 0.0, part="door_gate|door_frame")
    for i in (0, 1):
        P.imported("modular_chainlink_fence", None, (6.2 + 1.86 * i + 0.93, 1.0, 0), 0.0, part="fence_double$")
        P.imported("modular_chainlink_fence", None, (4.25 - 1.86 * i - 0.93, 1.0, 0), 0.0, part="fence_double$")
    iron = T.steel_mat("flag_pole", 0.5)
    Kit().tube([(-4.6, 1.0, -0.1), (-4.6, 1.0, 5.2)], 0.042, iron, n=24).tube([(-6.4, 3.0, -0.1), (-6.4, 3.0, 2.6)], 0.035, iron, n=20).box((0.46, 0.02, 0.46), (-6.4, 2.955, 2.35), col("stop_red", (0.45, 0.02, 0.02), rough=0.4), 0.004, (0, math.pi / 4, 0)).ob("poles")


STAGES = {"photos": photos, "press": press, "board": board, "bars": bars, "thermal": thermal}
