"""D-057 — phim "búa và lông vũ", buồng chân không, phòng sáng chế 1907, phòng khách tối hôm đó (C17, C18, C20–C22)."""
import math

import bpy
import moves
import places
import props as Q
import rig as R
from hammer_kit import FPS, HERE, NORA, TAU, WALT, G, fist, flutter, st, streams, turn
from mathutils import Matrix, Vector
from props import Kit, col, grain


def bowling(name="bowling"):
    """Bóng bowling men xanh vân cẩm thạch, ba lỗ ngón tay."""
    m = Q.mat("bowling", lambda n: R.flesh(n, (0.004, 0.012, 0.075), (0.03, 0.16, 0.42), scale=9, bump=0.0, sss=0.0, wet=1.0, rough=0.12))
    k, dark = Kit().ball((0, 0, 0), 0.108, m, 72), col("bowling_hole", (0.004, 0.004, 0.006), rough=0.9)
    for x, y, r in ((-0.018, 0.020, 0.0125), (0.018, 0.020, 0.0125), (0.0, -0.040, 0.0145)):
        d = Vector((x, y - 0.075, 0.075)).normalized()
        k.lathe([(r, 0.1066), (r * 1.12, 0.1078), (r, 0.1082), (0, 0.1082)], dark, mx=d.to_track_quat("Z", "Y").to_matrix().to_4x4(), n=24)
    root = Q.empty(name)
    k.ob(f"{name}_body", root)
    return root


def chamber(S):
    """Buồng chân không khổng lồ: hút hết không khí, bóng bowling và chùm lông vũ rơi bên nhau, chạm thùng mút cùng lúc."""
    land, top, foam = S.f("C17", "beside"), 16.0, 0.92
    sec = math.sqrt(2 * (top - foam - 0.10) / G)
    f0 = land - sec * FPS

    def z(g, give):
        t = (g - f0) / FPS
        if t <= 0:
            return top
        if t < sec:
            return top - 0.5 * G * t * t
        return foam + 0.10 - give * (1 - math.exp(-(t - sec) * 16))
    S.track("ball", lambda g: Vector((-0.20, 0, z(g, 0.17))))
    S.track("both", lambda g: Vector((0, 0, z(g, 0.0))))
    if S.ghost:
        return
    out = places.vacuum_chamber(S)
    for ob in [q for q in bpy.data.objects if q.name.startswith("rig") and q.type == "MESH"]:
        ob.name = "drop_rig"                                                       # trùng tên với bộ xương người: cảnh dựng sau trong cùng tiến trình sẽ lấy nhầm
    ball = bowling()
    S.move(ball, lambda g: Matrix.Translation((-0.20, 0, z(g, 0.17))) @ turn(0.35, 0.1, 0.2))
    root = Q.empty("bunch")
    for i, (a, b, c, ln) in enumerate(((0.0, 0.10, 0.0, 0.36), (0.55, -0.12, 0.035, 0.32), (-0.60, -0.05, 0.03, 0.33), (1.25, 0.10, -0.03, 0.27), (-1.30, 0.06, -0.02, 0.28), (0.25, 0.30, 0.06, 0.29))):
        f = Q.feather(f"plume{i}", ln)
        f.root.parent, f.root.rotation_mode = root, "XYZ"
        m = Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(b, 4, "Y") @ Matrix.Translation((ln * 0.46, 0, c))
        f.root.matrix_local = m
    S.move(root, lambda g: Matrix.Translation((0.17, 0, z(g, 0.055) - 0.03)) @ turn(0, 0, -math.pi / 2 - 0.2))
    gone = lambda g: 1 - st((g - S.f("C17", "out")) / 20)  # noqa: E731
    for q in out.motes if isinstance(out.motes, (list, tuple)) else [out.motes]:
        S.value(q, "hide_render", lambda g: gone(g) < 0.02)
        for sl in q.material_slots:
            S.value(sl.material.node_tree.nodes["Principled BSDF"].inputs["Alpha"], "default_value", gone)
            S.value(sl.material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "default_value", lambda g: 3.0 * gone(g))
    rnd, bead = R.rng(17), Q.mats_get("foam_bead")
    for i in range(110):                                                           # hạt mút bắn lên, không có khí nên bay theo cung sạch rồi rơi thẳng
        x, a = (-0.20, 1.0) if i < 74 else (0.17, 0.42)
        t0, u, d = land + rnd.uniform(0, 1.5), rnd.uniform(0, TAU), rnd.uniform(0.5, 1.6) * a
        up, r0 = rnd.uniform(0.8, 3.0) * a, rnd.uniform(0.05, 0.13)
        ob = R.dots(f"jump{i}", [((0, 0, 0), rnd.uniform(0.016, 0.026))], bead, 2)
        S.move(ob, lambda g, x=x, u=u, d=d, up=up, t0=t0, r0=r0: (lambda t: Vector((x + math.cos(u) * (r0 + d * t), math.sin(u) * (r0 + d * t), foam - 0.03 + max(0.0, up * t - 0.5 * G * t * t))))(min(2 * up / G, max(0.0, (g - t0) / FPS))))


def booth(S):
    """Sau tấm kính dày: kỹ sư ôm đầu cười không tin nổi, đồng nghiệp giơ hai tay phía sau, màn hình nhấp nháy."""
    f0 = S.f("C17", "bowling")
    m = moves.gesture(moves.stand("curious", seed=2, at=(-0.08, 0, 0), size=0.95, look=(0.1, -3, 1.2)), "head", f0 - 8, 60, "R", up=9)
    S.person("eng", look={"build": "woman", "hairdo": "bob", "hair": "#1a120e", "skin": "#8a5a3c", "top": "polo:#2b4a6b", "bottom": "trousers:#33353a"}, keys=[(f0 - 8, moves.mood("surprise", 0.9), 0), (f0 + 5, {"smile": 0.65, "brow": 0.95, "squint": 0.15, "jaw": 0.20, "grin": 0.0}, 10), (f0 + 14, {"headr": (7, 0, 5)}, 8)], **m)
    n = moves.gesture(moves.stand("waiting", seed=8, at=(0.54, 0.68, 0), yaw=-14, look=(0, -3, 1.2)), "cheer", f0 + 4, 60, "R")
    S.person("pal", look={"build": "man", "hairdo": "curly", "hair": "#3a2a1c", "top": "shirt_rolled:#b9c4cc", "bottom": "trousers:#4a4640"}, keys=[(f0 - 2, moves.mood("joy", 1.0), 8)], **n)
    if S.ghost:
        return
    S.sky((0.010, 0.013, 0.016), 1.0)
    S.exposure, S.far = 0.25, 60.0
    al, dark, wal, k = grain("frame_alu", (0.30, 0.305, 0.31), (0.46, 0.465, 0.47), scale=5, bump=0.12, rough=0.36, metal=0.9), col("booth_dark", (0.03, 0.033, 0.036), rough=0.5), col("booth_wall", (0.30, 0.29, 0.27), rough=0.8), Kit()
    k.box((3.4, 0.30, 0.30), (0, -0.72, 0.98), al, 0.04).box((3.4, 0.30, 0.30), (0, -0.72, 2.02), al, 0.04)
    for s in (-1, 1):
        k.box((0.26, 0.30, 1.3), (s * 0.84, -0.72, 1.5), al, 0.04)
    for i in range(9):
        for z in (0.98, 2.02):
            k.lathe([(0.026, 0), (0.026, 0.018), (0.018, 0.024), (0, 0.024)], al, mx=Matrix.Translation((-0.8 + 0.2 * i, -0.87, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"), n=6)
    k.box((4.2, 0.1, 3.0), (0, 2.6, 1.5), wal).box((0.1, 4, 3.0), (-2.1, 0.8, 1.5), wal).box((0.1, 4, 3.0), (2.1, 0.8, 1.5), wal).box((4.2, 4, 0.1), (0, 0.8, 2.85), wal).box((4.2, 4, 0.05), (0, 0.8, -0.03), dark)
    for x, z, c in ((-1.15, 1.55, (0.10, 0.55, 0.75)), (-0.30, 1.75, (0.65, 0.42, 0.12)), (0.95, 1.60, (0.10, 0.60, 0.35)), (-1.15, 2.15, (0.12, 0.35, 0.75))):
        k.box((0.72, 0.05, 0.44), (x, 2.5, z), dark, 0.012).box((0.68, 0.01, 0.40), (x, 2.47, z), col(f"scr{x}{z}", c, glow=0.9))
        for q in range(4):
            k.box((0.56 - 0.1 * q, 0.004, 0.012), (x - 0.03 * q, 2.462, z + 0.12 - 0.075 * q), col("scr_line", (0.8, 0.95, 1.0), glow=2.5))
    k.box((3.2, 0.6, 0.06), (0, 2.1, 1.05), dark, 0.01)
    k.ob("booth")
    Kit().add([(-0.9, -0.80, 0.9), (0.9, -0.80, 0.9), (0.9, -0.80, 2.1), (-0.9, -0.80, 2.1)], [(0, 1, 2, 3)], Q.glass("booth_glass", (0.80, 0.93, 0.90), 1.6), False).ob("glass")
    R.area((-1.3, -0.4, 2.6), (0, 0, 1.5), 55, (1.0, 0.84, 0.66), 0.9).visible_camera = False
    R.area((1.1, -0.45, 1.7), (0.40, 0.6, 1.6), 34, (1.0, 0.86, 0.70), 0.6).visible_camera = False
    R.area((0.2, 2.3, 2.7), (0.3, 1.2, 1.2), 45, (1.0, 0.88, 0.72), 1.2).visible_camera = False
    R.area((-0.30, -0.56, 1.62), (0.10, 0, 1.52), 30, (0.84, 0.93, 1.0), 0.50).visible_camera = False
    R.area((-2.6, -3.2, 3.2), (0, -0.7, 1.5), 60, (0.85, 0.93, 1.0), 1.6).visible_camera = False


def bern(S):
    """Nhân viên phòng sáng chế, chỉ thấy từ sau lưng. Bút dừng; rồi cả ghế, bút, lọ mực, giấy và người cùng nhấc khỏi sàn, không thứ gì đè lên thứ gì."""
    stop, fall = S.f("C18", "happiest"), S.f("C18", "while")
    sit = Vector((1.02, -1.18, 0))
    seat = moves.seat_pose(0.475, look=(0, -1.0, 0.9), hands="thighs")
    m = moves.stand("seated", seed=4, at=sit, yaw=180, pose=seat, look=seat["look"])
    base = moves.place(sit, 180)
    lift = lambda g, k=1.0, d=0.0: 0.44 * k * st((g - fall - d) / 52) + 0.012 * math.sin(g / FPS * 1.6 + d) * st((g - fall - d) / 20)  # noqa: E731
    tilt = lambda g: 0.10 * st((g - fall) / 60)  # noqa: E731
    root = lambda g: Matrix.Translation((0, 0, lift(g))) @ base @ turn(-tilt(g), 0.05 * st((g - fall) / 60), 0)  # noqa: E731
    desk = 0.7825
    spin = lambda g: 0.02 * math.sin(g * 0.9) if g < stop else 0.0  # noqa: E731
    hold = lambda g: root(g) @ Vector((-0.20, -0.52, desk + 0.10 + 0.17 * st((g - stop + 4) / 10) + spin(g) * 0.4))  # noqa: E731
    free = lambda g: 1 - st((g - fall - 26) / 14)  # noqa: E731 — ngón tay buông, bút trôi bên cạnh
    m = m.but("R", **moves.hand_on(hold, "R", had=(0.25, -0.85, 0.30), hap=(0.55, 0.10, -0.80), root=root, curl=lambda g: 0.35 + 0.40 * free(g)))
    m = m.but("L", **moves.hand_on(lambda g: root(g) @ Vector((0.22, -0.50, desk + 0.035 + 0.20 * st((g - fall - 6) / 40))), "L", had=(-0.35, -0.92, 0.05), hap=(0, 0.05, -1), root=root, curl=0.18))
    m["root"] = root
    m = m.plus({"+ftR": lambda g: (1.0, (0, -0.05 * st((g - fall) / 40), 0.10 * st((g - fall - 4) / 40))), "+ftL": lambda g: (1.0, (0.02 * st((g - fall) / 40), 0.09 * st((g - fall) / 40), 0.05 * st((g - fall) / 40)))})
    S.person("clerk", look={"build": "man", "hairdo": "short", "hair": "#17110d", "top": "coat:#25242a", "bottom": "trousers:#1f1f24", "shoes": "boots:#120e0c"}, keys=[(stop - 2, {"look": (0.35, -3.0, 1.9)}, 14), (fall + 10, {"look": (0.1, -3.0, 1.35), "headr": (-4, 0, 3)}, 26)], **m)
    S.track("pen", lambda g: fist(S, "clerk", "R", g).translation)
    S.track("back", lambda g: root(g) @ Vector((0, 0.10, 1.05)))
    if S.ghost:
        return
    out = places.patent_office(S)
    S.move(out.chair, lambda g: Matrix.Translation((sit.x, sit.y - 0.02, lift(g, 0.92, 3))) @ turn(0.10 * st((g - fall - 3) / 50), -0.06 * st((g - fall) / 60), math.pi))
    pen = Kit().tube([(0, 0, -0.085), (0, 0, 0.075)], 0.0042, col("pen_wood", (0.16, 0.06, 0.025), rough=0.35), n=12, radii=[0.8, 1.0]).lathe([(0.0036, 0.0), (0.0030, 0.02), (0.0004, 0.036)], col("nib", (0.75, 0.62, 0.32), rough=0.2, metal=1.0), at=(0, 0, 0.074), n=12).ob("pen_1907")
    in_hand = Matrix.Rotation(math.radians(118), 4, "Y") @ Matrix.Rotation(0.5, 4, "X")
    leave = fall + 30
    S.move(pen, lambda g: Matrix.Translation(fist(S, "clerk", "R", g).translation + Vector((0, 0, 0.012))) @ turn(0, 0, 0.0) @ in_hand @ Matrix.Translation((0, 0, 0.02)) if g < leave else Matrix.Translation(fist(S, "clerk", "R", leave).translation + Vector((0.0009 * (g - leave), 0.0004 * (g - leave), 0.012 + 0.0032 * (g - leave)))) @ turn(0.006 * (g - leave), 0.010 * (g - leave), 0) @ in_hand @ Matrix.Translation((0, 0, 0.02)))
    ink = Kit().lathe([(0, 0), (0.024, 0), (0.026, 0.006), (0.026, 0.030), (0.012, 0.040), (0.014, 0.050), (0.010, 0.050)], Q.glass("ink_1907", (0.35, 0.42, 0.50)), n=32).lathe([(0.0235, 0.003), (0.0235, 0.022), (0, 0.022)], col("ink_blue", (0.004, 0.006, 0.03), rough=0.1), n=28).ob("inkwell")
    S.move(ink, lambda g: Matrix.Translation((sit.x - 0.34, sit.y + 0.62, desk + lift(g, 0.80, 5))) @ turn(0.25 * st((g - fall - 5) / 60), 0.35 * st((g - fall - 5) / 60), 0))
    rnd = R.rng(23)
    for i in range(15):                                                            # giấy tờ nhấc lên cùng nhau
        sheet, x, y = Q.paper(f"sheet{i}", 0.010), sit.x + rnd.uniform(-0.70, 0.60), sit.y + rnd.uniform(0.50, 1.15)
        k, d, a, b, c = rnd.uniform(0.75, 1.75), rnd.uniform(0, 8), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5)
        S.move(sheet.root, lambda g, x=x, y=y, k=k, d=d, a=a, b=b, c=c, i=i: Matrix.Translation((x + a * 0.25 * st((g - fall) / 70), y + b * 0.2 * st((g - fall) / 70), desk + 0.006 + 0.0012 * i + lift(g, k, d))) @ turn(a * st((g - fall - d) / 60), b * st((g - fall - d) / 60), c + 0.2 * st((g - fall) / 70)))
    tome = Q.book((0.10, 0.045, 0.022), "tome")
    S.move(tome.root, lambda g: Matrix.Translation((sit.x + 0.52, sit.y + 0.62, desk + 0.018 + lift(g, 1.05, 4))) @ turn(0.20 * st((g - fall - 4) / 60), -0.25 * st((g - fall - 4) / 60), 0.3))
    fix = moves.stand("relaxed", seed=2, at=(1.75, 11.35, 3.72), yaw=170, pose=moves.bases()["KNEEL"])
    beat = lambda g: 0.5 + 0.5 * math.sin(g / FPS * 7.5)  # noqa: E731
    fix = fix.plus({"+haR": lambda g: (1.0, (0.0, -0.10, 0.10 + 0.26 * beat(g))), "+ch": lambda g: (1.0, (10 - 6 * beat(g), 0, 0))})
    S.person("roofer", look={"build": "man", "hat": "flatcap:#4a3a28", "top": "shirt_rolled:#b8a98a", "bottom": "trousers:#4a3626", "shoes": "boots:#3a2616"}, extra=True, **fix)


WARM = {**NORA, "top": "sweater:#c9b48f", "belt": None}
HOME = {**WALT, "shoes": "socks:#6b6f74"}
CHEST = Vector((0.0, -0.50, 1.16))
BOOK = (0.055, 0.10, 0.125)


def palms(m, root, at, w, gap=0.118):
    """Hai bàn tay ôm hai mép sách; w(khung) = 1 còn giữ, 0 = đã xoè ra."""
    for q, s in (("R", -1), ("L", 1)):
        m = m.but(q, **moves.hand_on(lambda g, s=s: at(g) + Vector((s * (gap + 0.075 * (1 - w(g))), 0, 0.03 * (1 - w(g)))), q, had=(-s * 0.10, -0.98, 0.05), hap=(-s * 0.92, 0.0, 0.38), root=root, body=m.pose, curl=lambda g: 0.20 + 0.10 * w(g)))
    return m


def rug_drop(S):
    """Đặt tờ giấy lên sách, thả cả hai: rơi như một, đập xuống thảm cùng lúc. Walt quỳ, nhắm một mắt như trọng tài."""
    put_on, go = S.f("C20", "on"), S.f("C20", "drop") + 2
    fall = moves.fall(CHEST, go, G, None, 0.034)
    spot = lambda g: CHEST + Vector((0, 0, 0.010 * math.sin(g / FPS * 1.6))) if g <= go else fall(g)  # noqa: E731
    hands = lambda g: CHEST + Vector((0, 0, 0.010 * math.sin(min(g, go) / FPS * 1.6)))  # noqa: E731
    root = lambda _g: HERE  # noqa: E731
    m = moves.stand("curious", seed=3, size=0.95, sole=0.022, look=(0, -0.5, 1.12))
    m = palms(m, root, hands, lambda g: 1 - moves.st((g - go + 1) / 4))
    lay = lambda g: moves.st5((g - S.f("C20", 0)) / (put_on - S.f("C20", 0) + 4))  # noqa: E731
    away = lambda g: moves.st5((g - put_on - 8) / 10)  # noqa: E731
    sheet = lambda g: CHEST + Vector((-0.20 * (1 - lay(g)), -0.02 * (1 - lay(g)), 0.021 + 0.16 * (1 - lay(g))))  # noqa: E731
    grab = lambda g: sheet(g).lerp(hands(g) + Vector((-0.118, 0, 0)), away(g)) + (Vector((-0.075 * (1 - away(g)), 0, 0.010 * (1 - away(g)))))  # noqa: E731
    laying = moves.hand_on(grab, "R", had=(0.55, -0.80, -0.10), hap=(0.10, -0.05, -1.0), root=root, curl=0.30)
    for k in ("haR", "hadR", "hapR"):
        old, new = m["drive"][k], laying[k]
        m["drive"][k] = lambda g, old=old, new=new: (1.0, Vector(new(g)[1]).lerp(Vector(old(g)[1]), away(g)))
    S.person("nora", look=WARM, keys=[(0, moves.mood("curious", 0.8), 0), (put_on + 12, {"look": (-0.7, -1.2, 0.9), **moves.mood("joy", 0.6)}, 9), (go - 5, {"look": (0, -0.6, 0.5)}, 6), (go + 16, moves.mood("joy", 1.0), 8)], **m)
    kneel = {**moves.bases()["KNEEL"], "look": (0, -0.8, 0.9)}
    w = moves.stand("relaxed", seed=6, at=(-0.92, -0.70, 0), yaw=62, pose=kneel, look=kneel["look"], sole=0.004)
    w = moves.gesture(w, "point", go - 10, 14, "L")
    S.person("walt", look=HOME, keys=[(0, moves.mood("focus", 0.5), 0), (put_on + 4, {"squint": 0.95, "skew": 0.9, "smile": 0.4, "shut": 0.25}, 8), (go + 4, {"look": (0.5, -0.8, 0.05)}, 6), (go + 16, moves.mood("surprise", 1.0), 7)], **w)
    S.track("book", spot)
    if S.ghost:
        return
    places.flat(S)
    S.move(Q.book(BOOK, "novel").root, lambda g: Matrix.Translation(spot(g)) @ turn(0, 0, 0.0))
    S.move(Q.paper("note", 0.0015).root, lambda g: Matrix.Translation(sheet(g) if g < put_on + 5 else spot(g) + Vector((0, 0, 0.0165))) @ turn(0.10 * (1 - lay(g)), -0.35 * (1 - lay(g)), 0.05))
    places.soft((0.9, -1.7, 1.7), (0, -0.2, 1.25), 20, (1.0, 0.82, 0.62), 0.8)


def shove(S):
    """Cùng cú thả, quay chậm: sách gạt không khí sang hai bên; phía trên yên ắng nên tờ giấy nằm im."""
    zero, slow = S.f("C21", 0), 9.5
    t = lambda g: 0.10 + (g - zero) / FPS / slow  # noqa: E731
    drop = lambda g: 0.5 * G * t(g) ** 2  # noqa: E731
    at = lambda g: CHEST + Vector((0, 0, 0.0 - drop(g)))  # noqa: E731
    m = moves.stand("curious", seed=3, size=0.95, look=(0, -0.6, 0.9))
    m = palms(m, lambda _g: HERE, lambda _g: CHEST, lambda _g: 0.0)
    S.person("nora", look=WARM, keys=[(0, {"brow": 0.95, "jaw": 0.30, "lift": 0.25, "look": (0.0, -0.5, 0.6)}, 0)], **m)
    w = moves.stand("relaxed", seed=6, at=(-0.62, -0.05, 0), yaw=20, pose=moves.bases()["KNEEL"], look=(0.5, -0.5, 0.8), sole=0.004)
    S.person("walt", look=HOME, keys=[(0, moves.mood("surprise", 1.0), 0)], **w)
    S.track("book", at)
    if S.ghost:
        return
    places.flat(S)
    S.move(Q.book(BOOK, "novel").root, lambda g: Matrix.Translation(at(g)))
    S.move(Q.paper("note", 0.0015).root, lambda g: Matrix.Translation(at(g) + Vector((0, 0, 0.0165))) @ turn(0, 0, 0.05))
    streams(S, "air", at, lambda g: drop(g) * 1.9, 0.088, spokes=12, squash=(1, 1.38, 0.42, 0.62), front=(0.75, -0.65), w=0.0010)
    places.soft((0.9, -1.7, 1.5), (0, -0.2, 1.1), 20, (1.0, 0.82, 0.62), 0.8)


def lamp_feather(S):
    """Bố thả lông vũ bên đèn; nó chao giữa hai gương mặt đang mỉm cười."""
    zero, never = S.f("C22", 0), S.f("C22", "was")
    start = Vector((0.02, -0.42, 1.50))
    m = moves.stand("curious", seed=3, at=(0.46, -0.30, 0), yaw=-78, size=0.95, look=(0, -0.46, 1.4), sole=0.022)
    S.person("nora", look=WARM, keys=[(0, {"smile": 0.55, "brow": 0.25, "squint": 0.2}, 0), (never, {"smile": 0.40, "brow": 0.65, "squint": 0.05, "jaw": 0.05}, 14)], **m)
    w = moves.stand("curious", seed=6, at=(-0.44, -0.34, 0), yaw=80, look=(0, -0.50, 1.4), sole=0.004)
    let = moves.place((-0.44, -0.34, 0), 80)
    w = w.but("R", **moves.hand_on(lambda g: start + Vector((-0.09, 0.02, -0.01 + 0.02 * st((g - zero) / 8))), "R", had=(0.20, -0.97, 0.05), hap=(0.15, 0.05, -0.98), root=lambda _g: let, body=w.pose, down=(0, 0, -1), out=0.35, curl=lambda g: 0.55 - 0.45 * st((g - zero - 2) / 5), w=lambda g: 1 - st((g - never - 6) / 20)))
    S.person("walt", look=HOME, keys=[(0, moves.mood("calm", smile=0.6), 0), (never, moves.mood("joy", 0.8), 14)], **w)
    fa = flutter(Matrix.Translation(start) @ turn(0, 0, 0.5), zero + 4, 0.2, v=0.16, swing=0.055, beat=1.7, side=(1, 0.1))
    S.track("feather", lambda g: fa(g).translation)
    if S.ghost:
        return
    places.flat(S)
    S.move(Q.feather().root, fa)
