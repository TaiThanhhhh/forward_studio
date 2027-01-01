"""Trên mặt đất: C04, C06 (ghế ở nhà), C15 (phòng khám), C18 (nhà ga)."""
import math

import bpy
import coaster_kit as T
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import rig as R
from coaster_kit import ease, FLOOR, path, PITCH, row, SEAT, SIDE
from mathutils import Matrix, Vector
from moves import mood
from places_in import _cushion, linen, shell
from props import col, Kit

HOME = {"build": "woman", "skin": "#d9a27c", "hair": "#5a2f1c", "hairdo": "long", "top": "sweater:#c9694a", "bottom": "jeans:#33435c", "shoes": "socks:#e6dfcf"}
GIRL = {"build": "kid", "skin": "#d9a27c", "hair": "#5a2f1c", "hairdo": "ponytail", "top": "tee:#e8b23a", "bottom": "shorts:#2f5d8c", "shoes": "sneakers:#d8dce2"}
DOC = {"build": "woman", "skin": "#8a5a3c", "hair": "#1a120d", "hairdo": "bun", "suit": "lab", "bottom": "trousers:#2a2f38", "shoes": "sneakers:#d8dce2", "glasses": "#2a2a2e"}
PAD, DEEP = 0.455, 0.052                                                           # mặt nệm khi trống, chỗ lún


def chair(size=1.0, cloth=(0.20, 0.30, 0.30), dent=1.0):
    """Ghế bành gỗ, nệm vải lún đúng chỗ ngồi. Người ngồi mặt về −y, hông ở gốc."""
    k, wood, m = Kit(), places.oak("chair_oak", (0.20, 0.10, 0.045), (0.38, 0.21, 0.10), "X", 0.36), linen("chair_linen", cloth)
    for s in (-1, 1):
        k.tube([(s * 0.36, -0.40, 0.0), (s * 0.355, -0.36, 0.34), (s * 0.355, -0.34, 0.60)], 0.021, wood, n=12, radii=[0.75, 1.0, 1.0], res=5)
        k.tube([(s * 0.36, 0.40, 0.0), (s * 0.355, 0.33, 0.34), (s * 0.35, 0.40, 0.98)], 0.021, wood, n=12, radii=[0.75, 1.0, 0.8], res=5)
        k.tube([(s * 0.355, -0.36, 0.33), (s * 0.355, 0.34, 0.31)], 0.018, wood, n=10)
        k.box((0.060, 0.80, 0.026), (s * 0.360, -0.02, 0.622), wood, 0.012, (0.03, 0, 0))
    for y, z in ((-0.355, 0.32), (0.33, 0.30), (0.40, 0.93)):
        k.tube([(-0.355, y, z), (0.355, y, z)], 0.017, wood, n=10)
    _cushion(k, (0, 0.265, 0.72), (0.64, 0.150, 0.50), m, None, tilt=-0.20)
    T.right(k.ob("chair").data)
    nu, nv = 80, 80                                                                # nệm ngồi: mặt trên lún theo mông và hai đùi
    u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
    edge = np.clip(1 - np.maximum(np.abs(u), np.abs(v)) ** 7, 0, 1) ** 0.5
    x, y = 0.325 * u, -0.055 + 0.330 * v
    k_ = size
    hit = np.exp(-(((np.abs(x) - (0.092 + 0.10 * np.clip(-y, 0, 0.35)) * k_) / (0.140 * k_)) ** 4)) * np.clip((0.23 * k_ - y) / 0.10, 0, 1) * (1 + 0.95 * np.clip((-0.08 - y) / 0.26, 0, 1))
    crease = 0.004 * np.sin(38 * np.hypot(x, y - 0.02) + 3 * np.arctan2(x, y)) * np.exp(-((np.hypot(x / 1.5, y) - 0.17) / 0.06) ** 2)
    z = PAD - 0.040 * (1 - edge) - DEEP * dent * hit + crease * dent + 0.012 * (1 - np.clip(hit, 0, 1)) * edge
    k = Kit()
    ring = [(0.325 * Q._sq(math.cos(a), 9), -0.055 + 0.330 * Q._sq(math.sin(a), 9)) for a in np.linspace(0, math.tau, 96, endpoint=False)]
    k.grid([[(a * r, -0.055 + (b + 0.055) * r, h) for a, b in ring] for r, h in ((0.985, PAD - 0.036), (1.012, PAD - 0.052), (1.018, PAD - 0.085), (1.010, PAD - 0.115), (0.96, PAD - 0.132), (0.0, PAD - 0.132))], m, wrap=True)
    k.grid(np.stack([x, y, z], -1), m)                                             # cùng một khối với đệm: phía dưới mặt nệm là đáy đệm chứ không rỗng
    k.tube([(a * 1.012, -0.055 + (b + 0.055) * 1.012, PAD - 0.046) for a, b in ring[::3]], 0.0042, m, n=6, close=True)
    T.right(k.ob("seat_pad").data)


def _room(S, drift=None):
    old = set(bpy.data.objects)                                                    # sân khấu khác trong cùng phiên cũng có mặt trời riêng
    places.flat(S, "morning", coffee=True)
    if drift:                                                                      # nắng trôi trên sàn: nửa giờ gói vào vài giây
        for li in [o for o in bpy.data.objects if o not in old and o.type == "LIGHT" and o.data.type == "SUN"]:
            base = li.matrix_basis.copy()
            S.move(li, lambda g, base=base: Matrix.Rotation(math.radians(drift(g)), 4, "Z") @ base)


def _seated(S, name, look, f0, *, breath=1.0, phone=True, face=None, size=0.94):
    base = moves.seat_pose(PAD - DEEP + 0.025, 0.0 if look["shoes"].startswith("socks") else moves.SHOE, look=(-0.06, -0.62, 0.86))
    if phone:
        base["onR"] = 0.0                                                          # dáng ngồi ghim tay vào đùi: thả tay cầm máy ra
    m = moves.Move(base, {}, lambda _g: Matrix.Translation((0, 0.02, (PAD - DEEP) * (1 - size))) @ Matrix.Scale(size, 4)).plus(moves.idle("seated", 4, arms=False, look=False, k=1.5 * breath))
    if phone:
        m = moves.carry(m, "phone", "R", look=False)
    S.person(name, look=look, keys=[(f0 - 20, face or mood("calm"), 0)], **m)
    return m


def chair_room(S):
    """C04: xem điện thoại, nệm lún sâu."""
    f = lambda w, n=1: S.f("C04", w, n)  # noqa: E731
    m = _seated(S, "you", HOME, f(0), face=mood("smirk", 0.4))
    S.track("lap", lambda _g: Vector((0, -0.10, PAD + 0.05)))
    if S.ghost:
        return
    _room(S)
    chair()
    ph = Q.phone()
    S.move(ph.root, m.held, scale=True)
    P.soft((-1.6, -2.2, 1.9), (0, 0, 0.8), 30, (1.0, 0.92, 0.82), 1.2)


def chair_life(S):
    """C06 nửa sau: vẫn ghế đó, thở chậm, nắng trôi."""
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    a = f("life")
    m = _seated(S, "you", HOME, a, breath=1.5, face=mood("proud", 0.6))
    if S.ghost:
        return
    _room(S, lambda g: -16 + 30 * (g - a) / 70)
    chair()
    ph = Q.phone()
    S.move(ph.root, m.held, scale=True)
    P.soft((-1.6, -2.2, 1.9), (0, 0, 0.8), 26, (1.0, 0.92, 0.82), 1.2)


def chair_child(S):
    """C06 nửa đầu: cũng chiếc ghế, cô bé năm xưa đung đưa chân."""
    f = lambda w, n=1: S.f("C06", w, n)  # noqa: E731
    a, z = f(0), 0.68
    base = moves.seat_pose((PAD - 0.030) / z + 0.012, moves.SHOE, look=(0.35, -2.2, 1.05))
    kick = lambda g, p: 0.10 * math.sin((g - a) * 0.22 + p)  # noqa: E731
    lift = (PAD - 0.030) / z - 0.36
    m = moves.Move(base, {}, lambda _g: Matrix.Translation((0, -0.14, 0)) @ Matrix.Scale(z, 4)).plus(moves.idle("seated", 9, arms=False, look=False, k=1.6),
        {"+ftR": lambda g: (1.0, (0, 0.05 + kick(g, 0), lift * 0.62 + 0.02 * math.sin(g * 0.22))), "+ftL": lambda g: (1.0, (0, 0.05 + kick(g, math.pi), lift * 0.62 - 0.02 * math.sin(g * 0.22))), "+headr": lambda g: (1.0, (0, 5 * math.sin((g - a) * 0.09), 4 * math.sin((g - a) * 0.11)))})
    S.person("girl", look=GIRL, keys=[(a - 20, mood("joy", 0.8), 0)], **m)
    if S.ghost:
        return
    _room(S, lambda g: 24 - 6 * (g - a) / 40)
    chair(z * 1.05, dent=0.8)
    P.soft((-1.6, -2.2, 1.9), (0, 0, 0.8), 30, (1.0, 0.86, 0.70), 1.2)


# ================================================================ C15: phòng khám
def film_mat(name, path_, power=1.5):
    m, nt, _p = R._nodes(Q.tagged(name))
    for q in [n for n in nt.nodes if n.type != "OUTPUT_MATERIAL"]:
        nt.nodes.remove(q)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    im, em, uv = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeUVMap")
    im.image = bpy.data.images.load(path_, check_existing=True)
    nt.links.new(uv.outputs[0], im.inputs[0])
    nt.links.new(im.outputs[0], em.inputs[0])
    em.inputs[1].default_value = power
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def picture(name, x0, x1, z0, z1, y, m):
    """Tấm ảnh phẳng quay mặt về −y."""
    me = bpy.data.meshes.new(Q.tagged(name))
    me.from_pydata([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="uv")
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    me.materials.append(m)
    return Q.put(name, me)


WALL = 0.95


def clinic(S):
    """Bác sĩ đứng cạnh hộp đèn, chỉ vào phim bụng, quay lại nhún vai."""
    import os  # noqa: PLC0415
    f = lambda w, n=1: S.f("C15", w, n)  # noqa: E731
    a = f(0)
    turn = lambda g: ease(g, f("knows"), f("sure"))  # noqa: E731
    yaw = lambda g: 216 + 128 * turn(g)  # noqa: E731
    m = moves.real("idle2", a - 30, look=(-0.05, -2.0, 1.60), sole=moves.SHOE, head=False)
    root = m["root"]
    m = moves.Move(m["base"], m["drive"], lambda g: Matrix.Translation((0.62, 0.18, 0)) @ Matrix.Rotation(math.radians(yaw(g)), 4, "Z") @ Matrix.Scale(0.94, 4) @ (root(a - 30).inverted() @ root(g)))
    m = moves.gesture(m, "shrug", f("sure") - 2, 26)
    keys = [(a - 20, mood("focus", 0.9), 0), (f("knows"), mood("think", 0.9), 12), (f("sure"), mood("doubt", 1.0, brow=0.6), 10), (f("belly"), mood("smirk", 0.7, brow=0.4), 14)]
    S.person("doc", look=DOC, keys=keys, **m)
    S.track("film", lambda _g: Vector((-0.08, WALL, 1.55)))
    if S.ghost:
        return
    P.begin(S, far=60, exposure=0.05)
    S.sky((0.55, 0.62, 0.70), 0.5)
    paint, tile = P.plaster("clinic_wall", (0.44, 0.53, 0.52)), P.tiles("clinic_floor", (0.52, 0.53, 0.51), (0.34, 0.34, 0.33), (0.6, 0.6), 0.3, 0.0)
    shell(S, -2.6, 2.9, -3.6, WALL + 0.05, 2.75, paint, tile, windows=[("E", -2.6, -0.7, 0.9, 2.3, 2, 0)], doors=[("W", -2.4, -1.5, 2.1)], skirting=col("skirt", (0.6, 0.6, 0.58)))
    k, al = Kit(), col("box_alu", (0.55, 0.56, 0.58), rough=0.32, metal=0.85)
    k.box((1.04, 0.09, 0.70), (-0.08, WALL - 0.005, 1.55), al, 0.012)
    k.box((0.98, 0.012, 0.62), (-0.08, WALL - 0.046, 1.55), col("box_light", (0.86, 0.94, 1.0), glow=1.7), 0.002)
    k.box((0.98, 0.022, 0.022), (-0.08, WALL - 0.056, 1.868), al, 0.004)
    k.tube([(0.40, WALL, 1.20), (0.40, WALL, 0.95), (0.62, WALL, 0.90), (0.62, WALL, 0.42)], 0.006, col("cord", (0.05, 0.05, 0.05)), n=6, res=5)
    k.box((0.075, 0.012, 0.115), (0.62, WALL, 0.36), col("plate", (0.75, 0.75, 0.73)), 0.003)
    k.ob("lightbox")
    img = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
    picture("film_a", -0.52, -0.10, 1.262, 1.850, WALL - 0.056, film_mat("film_a", os.path.join(img, "coaster_xray.jpg"), 1.25))
    picture("film_b", -0.06, 0.36, 1.262, 1.850, WALL - 0.056, film_mat("film_b", os.path.join(img, "coaster_barium.jpg"), 1.25))
    P.imported("modern_wooden_cabinet", 1.5, (-1.75, WALL - 0.30, 0), 0.0)
    P.imported("metal_office_desk", None, (1.95, -0.2, 0), -math.pi / 2)
    P.imported("industrial_microscope", 0.42, (1.95, 0.15, 0.755), 2.2)
    P.imported("clipboard", 0.31, (1.90, -0.45, 0.757), 0.5)
    P.imported("potted_plant_04", 0.75, (-2.2, -1.2, 0), 0.4)
    P.imported("wall_clock", 0.32, (1.35, WALL - 0.02, 2.05), 0.0)
    R.area((-0.08, WALL - 0.12, 1.55), (-0.08, -2, 1.5), 26, (0.84, 0.93, 1.0), 0.9, size_y=0.6).visible_camera = False
    P.soft((-1.7, -2.2, 2.3), (0.5, 0.2, 1.4), 60, (1.0, 0.93, 0.84), 1.6)
    R.area((2.8, -1.6, 1.7), (0, 0, 1.0), 70, (0.86, 0.93, 1.0), 1.8, size_y=1.3).visible_camera = False


# ================================================================ C18: nhà ga
S1, ROWS = 24.0, 6                                                                 # tàu đứng: hàng đầu ở mét 24


def station(S):
    """Sân ga: Nina hớn hở đi lên đầu tàu, Theo rảo về cuối tàu (chuyển động quay từ người thật); giữa tàu còn trống."""
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    a, base = f(0), T.at(S1)
    deck = base.z + FLOOR - 0.02
    x = 1.55
    y0, yb = base.y, base.y + (ROWS - 1) * PITCH
    nina = moves.real("s_Elated_FW", a - 6, cut=(58, 132), at=(x - 0.05, y0 + 3.4, deck), yaw=0, size=0.94, look=(-0.1, -4, 1.4))
    theo = moves.real("s_Rushed_FW", a - 6, cut=(42, 86), at=(x + 0.50, y0 + 2.6, deck), yaw=180, size=1.0, look=(0.1, -4, 1.3))
    S.person("nina", look=T.NINA, keys=[(a - 20, mood("joy", 1.0), 0)], **nina)
    S.person("theo", look=T.THEO, keys=[(a - 20, mood("laugh", 0.8), 0)], **theo)
    queue = [("s_ArmsFolded_ID", 3.1, 1.6, 120), ("s_HandsInPockets_ID", 3.5, 3.4, 75), ("s_OnPhoneRight_ID", 3.2, 5.2, 95)]
    for i, (c, dx, dy, yw) in enumerate(queue):
        lk = T.FANS[(0, 3, 4)[i]]
        S.person(f"wait{i}", look=lk, extra=True, **moves.real(c, a - 40 - 25 * i, at=(dx, y0 + dy, deck), yaw=-yw, size=T.SIZE[lk["build"]]))
    S.track("mid18", lambda _g: Vector((x, y0 + 2.4, deck)))
    S.track("nina", lambda g: S.joint("nina", "chest", g))
    S.track("theo", lambda g: S.joint("theo", "chest", g))
    if S.ghost:
        return
    T.wear(S)
    _platform(S, base, deck, y0, yb)


def _platform(S, base, deck, y0, yb, bar=lambda _g, i, q: -38.0):
    T.park(S, near=None)
    T.track(2, 150)
    T.train(S, lambda _g: S1, ROWS, bar=bar)
    wood, st, gold, dark = P.planks("deck", (0.24, 0.13, 0.07), (0.42, 0.26, 0.14), 0.14, 2.2, 0.55, 0.05), col("gate_steel", (0.56, 0.57, 0.58), rough=0.28, metal=0.9), col("car_gold", (0.80, 0.46, 0.05), rough=0.3, coat=0.7), col("roof_dark", (0.06, 0.075, 0.11), rough=0.6)
    for key in ("Specular IOR Level", "Coat Weight"):
        wood.node_tree.nodes["Principled BSDF"].inputs[key].default_value = 0.0      # nắng thấp chiếu xiên: ván mà bóng thì cháy trắng
    k = Kit()
    for q in (-1, 1):
        k.box((4.0, 16.0, 0.14), (q * 2.85, y0 + 3.0, deck - 0.07), wood, 0.0)
        k.box((0.10, 16.0, 0.02), (q * 0.93, y0 + 3.0, deck + 0.004), gold, 0.002)
        for y in np.arange(y0 - 4.6, y0 + 11, 3.0):
            k.tube([(q * 4.55, y, deck), (q * 4.55, y, deck + 3.3)], 0.085, st, n=14).tube([(q * 4.55, y, deck + 2.6), (q * 3.5, y, deck + 3.35)], 0.05, st, n=10)
            k.tube([(q * 3.4, y, 0), (q * 3.4, y, deck - 0.1)], 0.16, col("post_white", (0.70, 0.69, 0.66)), n=14)
    k.box((11.0, 16.6, 0.12), (0, y0 + 3.0, deck + 3.45), dark, 0.01)
    for y in np.arange(y0 - 4.6, y0 + 11, 1.5):
        k.box((10.6, 0.10, 0.16), (0, y, deck + 3.32), wood, 0.01)
    for y in np.arange(y0 - 4.0, y0 + 10.5, 1.0):                                  # dãy bóng đèn mép mái
        for q in (-1, 1):
            k.ball((q * 1.5, y, deck + 3.16), 0.045, col("bulb", (1.0, 0.74, 0.38), glow=5.0), 10)
    for y in np.arange(y0 + 0.65, y0 + 7.0, PITCH):                                # rào xếp hàng từng dãy ghế, bên +x
        k.tube([(2.55, y, deck), (2.55, y, deck + 1.0), (4.3, y, deck + 1.0), (4.3, y, deck)], 0.020, st, n=10)
        k.tube([(2.55, y, deck + 0.55), (4.3, y, deck + 0.55)], 0.016, st, n=8)
    k.box((0.42, 0.40, 1.02), (-2.2, y0 - 1.2, deck + 0.51), col("booth", (0.020, 0.075, 0.26), rough=0.3, coat=0.6), 0.02)
    for i in range(3):
        k.lathe([(0.032, 0), (0.030, 0.022), (0, 0.026)], col(f"btn{i}", ((0.05, 0.5, 0.12), (0.7, 0.04, 0.03), (0.8, 0.5, 0.05))[i], rough=0.3, glow=0.6), (-2.3 + 0.1 * i, y0 - 1.2, deck + 1.02), n=20)
    k.ob("station")
    P.soft((1.8, y0 - 3.0, deck + 2.6), (0.6, y0 + 1.5, deck + 1.0), 70, (1.0, 0.84, 0.66), 1.6)
    P.soft((2.0, yb + 1.5, deck + 2.7), (0, yb - 2, deck + 1.0), 60, (1.0, 0.84, 0.66), 1.6)


def pick(S):
    """Mỗi người đã yên vị: Nina ghế đầu, Theo ghế chót; giữa tàu không ai ngồi."""
    f = lambda w, n=1: S.f("C18", w, n)  # noqa: E731
    s = lambda _g: S1  # noqa: E731
    base = T.at(S1)
    T.rider(S, "nina", T.NINA, s, 0, 1, keys=[(f("in") - 20, mood("joy", 1.0), 0), (f("front") + 6, mood("laugh", 0.9), 10)], up=lambda g: ease(g, f("front") - 4, f("front") + 8), gaze=(0.5, -3.0, 1.15), seed=5, shod=True)
    T.rider(S, "theo", T.THEO, s, ROWS - 1, 1, keys=[(f("in") - 20, mood("smirk", 1.0), 0), (f("very"), mood("joy", 0.9), 10)], up=lambda g: ease(g, f("very"), f("back")), gaze=(0.5, -3.0, 1.2), seed=8)
    S.track("front", lambda _g: row(S1) @ Vector((SIDE, -0.1, FLOOR + SEAT + 0.55)))
    S.track("rear", lambda _g: row(S1 - (ROWS - 1) * PITCH) @ Vector((SIDE, -0.1, FLOOR + SEAT + 0.55)))
    if S.ghost:
        return
    T.wear(S)
    _platform(S, base, base.z + FLOOR - 0.02, base.y, base.y + (ROWS - 1) * PITCH, bar=lambda _g, i, q: 0.0 if (i, q) in ((0, 1), (ROWS - 1, 1)) else -38.0)


STAGES = {"chair": chair_room, "life": chair_life, "child": chair_child, "clinic": clinic, "station": station, "pick": pick}
_ = path
