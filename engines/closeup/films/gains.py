"""D-057 — phim "vì sao khoẻ lên trước khi to ra". Tess (28) đi suốt phim: hy vọng, nghi ngờ trước gương, hiểu ra.

Mỗi câu một hàm dựng cảnh (c01 … c23); đồ dùng chung nằm ở đầu file: động tác cuốn tạ theo một hàm co cơ, cánh tay kính (cơ, dây thần kinh, xung),
"hội trường" thớ cơ có dây thần kinh chẻ nhánh (hall) và sợi cơ nhìn siêu gần (fibre). Trình tự luôn đúng: xung tới trước, thớ cơ co sau, tay nhúc nhích sau cùng."""
import math
from types import SimpleNamespace as NS

import bpy
import gains_inside as GI
import gains_life as GL
import gains_mind as GM
import moves
import moves_core as MC
import numpy as np
import props as Q
import rig as R
from gains_kit import (
    FPS,
    NEW_KG,
    OLD_KG,
    TESS,
    along,
    arm_nerve,
    baggy,
    bell,
    cooler,
    glass,
    gym,
    lifter,
    mood,
    muscles,
    st,
    tess,
    turn,
    wood_bench,
)
from mathutils import Matrix, Vector
from props import Kit, col, grain


# ================================================================ C01, C23: lần cuốn tạ mở và khép phim
def c01(S):
    up, but, big = S.f("C01", "stronger"), S.f("C01", "but"), S.f("C01", "bigger")
    e = along([(0, 0.86), (4, 0.85), (17, 0.02), (19, 0.0), (but - 1, 0.90), (but + 17, 0.04), (but + 20, 0.0)])
    m = lifter(e, heavy=0.6, shake=lambda f: 0.8 * st((f - up) / 10) * (1 - st((f - but + 3) / 5)))
    grab = big - 6
    w = lambda f: st((f - but + 2) / 14)
    rest_l = lambda f: m["root"](f) @ (MC.trunk(m.pose(f))[2] @ Vector((0.20, -0.22, 0.98)))
    pinch = lambda f: m.spot(f, down=0.160, out=0.015, front=0.085) + m["root"](f).to_3x3() @ Vector((-0.032 * st((f - grab - 2) / 7), -0.02, -0.01))

    def arc_l(f):
        u = w(f)
        return rest_l(f).lerp(pinch(f), u) + m["root"](f).to_3x3() @ Vector((0.0, -0.10 * 4 * u * (1 - u), 0.0))

    m2 = m.but("L", **moves.hand_on(arc_l, "L", had=(-0.78, -0.52, 0.34), hap=(0.35, 0.88, 0.30), root=m["root"], body=m.pose, down=(0.30, -0.85, -0.42), w=w, curl=lambda f: 0.40 + 0.35 * st((f - grab + 3) / 5), out=0.35))
    eye = m.bell
    S.person("tess", look=TESS, keys=[(-5, {**mood("focus", 0.8), "look": (0, -3, 1.30)}, 1), (up - 4, {**mood("strain", 0.55)}, 8), (but - 12, {**mood("surprise", 0.55, smile=0.5), "look": (-0.35, -0.45, 1.42)}, 7),
                                       (but + 3, {**mood("curious", 0.8), "look": (-0.75, -0.5, 1.15)}, 8), (big + 4, {**mood("doubt", 1.0), "look": (-0.62, -0.42, 1.16)}, 8)], size=0.94, **m2)
    S.track("bell", lambda g: eye(g).translation)
    S.track("sleeve", lambda f: m.spot(f, down=0.160, out=0.015, front=0.085))
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, OLD_KG)
    baggy(S, "tess", "R", lambda g: st((g - grab - 2) / 7))


# ================================================================ C04 ngoài: da và áo hoá kính
def c04out(S):
    a, b = S.l("C04", 0), S.l("C04", "muscle")
    m = lifter(lambda f: 0.13 + 0.015 * math.sin(f / 9), heavy=0.3)
    tess(S, m, [(-5, {**mood("doubt", 0.8), "look": (-0.8, -1.0, 1.25)}, 1)], look={"xray": glass(amount=[(a + 1, 0.0), (a + 17, 1.0), (b + 4, 1.0)], r=0.13)})
    S.track("arm", lambda g: m.spot(g, 0.16, 0.0, 0.03))
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, OLD_KG)
    muscles(S, "tess", "R")
    arm_nerve(S, "tess", "R", [])
    cooler((-0.75, -0.55, 1.55), 7)


# ================================================================ C05: tín hiệu yếu


def c05out(S):
    """Tuần đầu: quả tạ nhỏ lên được nửa đường thì khựng, tay run, rồi chìm xuống."""
    w = S.f("C05", "weaker")
    e = along([(w - 26, 0.02), (w + 6, 0.50), (w + 14, 0.545), (w + 22, 0.52), (w + 46, 0.12), (w + 60, 0.0)])
    m = lifter(e, heavy=1.0, shake=lambda f: 4.2 * st((f - w + 2) / 10) * (1 - 0.5 * st((f - w - 30) / 12)))
    tess(S, m, [(-5, {**mood("focus"), "look": (-0.15, -1.0, 1.2)}, 1), (w - 6, {**mood("strain", 0.9), "look": (-0.45, -1.3, 1.22)}, 9), (w + 13, {**mood("pain", 0.85), "headr": (6, 0, 3)}, 8), (w + 30, {**mood("tired", 0.9), "look": (-0.2, -0.8, 0.8)}, 10)])
    S.track("bell", lambda g: m.bell(g).translation)
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, OLD_KG)


# ================================================================ C06: bốn tuần sau
def c06cal(S):
    """Tờ lịch trên cột phòng tập: bốn hàng dấu gạch chạy tới, phía sau Tess cuốn tạ đều và êm hơn hẳn C05."""
    a, b = S.f("C06", 0), S.f("C06", "study")
    top = [(a - 22 + 34 * i, float(i % 2)) for i in range(5)]
    m = lifter(along(top), heavy=0.35, at=(0.42, 0.55, 0), yaw=-14)
    tess(S, m, [(-5, {**mood("focus", 0.6), "look": (0, -3, 1.4)}, 1), (a + 26, {**mood("calm", smile=0.45), "look": (0, -3, 1.4)}, 10)])
    S.track("cal", lambda _g: Vector((-0.36, -0.86, 1.33)))
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, OLD_KG)
    c = Q.calendar(S, crossed=lambda g: 28 * st((g - a + 6) / (b - a + 2)), rows=5)
    c.root.location, c.root.rotation_mode, c.root.rotation_euler = (-0.36, -0.86, 1.54), "XYZ", (0, 0, 0.30)
    k = Kit().box((0.46, 0.10, 3.3), (0, 0.062, 1.65), grain("pillar", (0.17, 0.165, 0.16), (0.27, 0.262, 0.25), scale=5, bump=0.35, dist=0.003, rough=0.8), 0.012)
    k.lathe([(0.005, -0.004), (0.005, -0.012), (0.0, -0.013)], col("nail", (0.6, 0.6, 0.6), rough=0.3, metal=1.0), (0, 0, 1.54), "Y", 12)
    ob = k.ob("pillar")
    ob.location, ob.rotation_euler = (-0.36, -0.86, 0), (0, 0, 0.30)
    R.area((-0.75, -1.75, 2.0), (-0.36, -0.86, 1.35), 12, (1.0, 0.88, 0.74), 0.5).visible_camera = False


# ================================================================ C07: chiếc phanh ở mặt sau
def c07(S):
    hid, oth = S.f("C07", "hidden"), S.f("C07", "other")
    e = lambda f: 0.57 + 0.018 * math.sin(f / 4.5) + 0.012 * math.sin(f / 2.3)
    m = lifter(e, heavy=0.9, shake=lambda f: 1.2 + 2.0 * st((f - hid) / 14))
    f0 = S.f("C07", 0)
    tess(S, m, [(-5, {**mood("focus"), "look": (-0.3, -0.9, 1.25)}, 1), (hid, {**mood("strain", 1.0), "look": (-0.6, -1.5, 1.30)}, 10), (oth, {**mood("pain", 0.8), "look": (-0.7, -2.2, 1.42), "headr": (2, 0, 4)}, 8)],
         look={"xray": glass(amount=[(0, 1.0)], r=0.135)})
    S.track("elbow", lambda g: m.spot(g, 0.255, 0.0, 0.0))
    S.track("arm", lambda g: m.spot(g, 0.17, 0.0, 0.0))
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, OLD_KG)
    muscles(S, "tess", "R", bic=lambda f: 0.85 + 0.15 * math.sin(f / 3.1), tri=lambda f: st((f - hid + 2) / 12) * (0.9 + 0.1 * math.sin(f / 2.7)), bulge=lambda f: 0.8)
    arm_nerve(S, "tess", "R", [((f0 - 30 + 5 * i) / FPS, 1.0) for i in range(34)], speed=1.2)
    cooler((-0.9, 0.45, 1.6), 9)
    cooler((-0.75, -0.7, 1.5), 5)


# ================================================================ C09: cùng cơ ấy, nặng hơn
def c09(S):
    mus, more, f0 = S.f("C09", "muscle"), S.f("C09", "more"), S.f("C09", 0)
    e = along([(mus - 4, 0.05), (mus + 30, 0.88), (mus + 60, 0.86)])
    m = lifter(e, heavy=0.65, shake=lambda f: 0.35)
    tess(S, m, [(-5, {**mood("focus", 0.8), "look": (-0.3, -1.2, 1.1)}, 1), (mus + 8, {**mood("strain", 0.35), "look": (-0.3, -1.0, 1.25)}, 8), (more + 6, {**mood("surprise", 0.7, smile=0.45), "look": (-0.28, -0.55, 1.36)}, 8), (more + 20, {**mood("joy", 0.75), "headr": (7, 0, 0)}, 7)],
         look={"xray": glass(amount=[(S.l("C09", 0), 1.0), (S.l("C09", "muscle") + 10, 1.0), (S.l("C09", "more") + 4, 0.0)], r=0.13)})
    S.track("bell", lambda g: m.bell(g).translation)
    S.track("arm", lambda g: m.spot(g, 0.17, 0.0, 0.03))
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, NEW_KG)
    muscles(S, "tess", "R", bic=lambda f: st((f - mus + 8) / 7), tri=lambda f: 0.12, bulge=e)
    arm_nerve(S, "tess", "R", [((f0 - 6 + 4 * i) / FPS, 1.0) for i in range(24)], speed=1.4)
    cooler((-0.75, -0.6, 1.5), 6)


# ================================================================ C21, C22: theo dõi con số, không theo dõi gương
def easel_mirror(at, yaw):
    """Gương đứng của phòng tập: khung nhôm đen, chân có bánh xe."""
    k, blk = Kit(), col("powder_black", (0.020, 0.021, 0.023), rough=0.42)
    k.box((0.92, 0.012, 1.52), (0, -0.012, 0.88), col("mirror", (0.86, 0.88, 0.88), rough=0.012, metal=1.0), 0.002)
    for s in (-1, 1):
        k.box((0.032, 0.045, 1.58), (s * 0.476, 0, 0.88), blk, 0.006).box((0.05, 0.50, 0.035), (s * 0.476, 0, 0.075), blk, 0.008)
        for q in (-1, 1):
            k.lathe([(0.0, -0.012), (0.030, -0.012), (0.030, 0.012), (0, 0.012)], blk, (s * 0.476, q * 0.22, 0.032), "X", 20)
    for z in (0.095, 1.665):
        k.box((0.98, 0.045, 0.032), (0, 0, z), blk, 0.006)
    ob = k.ob("easel_mirror")
    ob.location, ob.rotation_euler = at, (0, 0, math.radians(yaw))
    return ob


BARS = (0.020, 0.024, 0.030, 0.037, 0.046, 0.057)


def notebook(S, last):
    """Sổ tay giấy kẻ mở sẵn: dãy cột bút chì cao dần, cột cuối mọc theo ngòi bút last(f) 0..1. Gốc: gáy sổ, mặt giấy z = 0.012, đọc từ phía −y."""
    root = Q.empty("notebook")
    k, pap, cov, line_ = Kit(), grain("page", (0.66, 0.61, 0.50), (0.76, 0.71, 0.60), scale=40, bump=0.12, dist=0.0004, rough=0.9), grain("cover", (0.10, 0.045, 0.022), (0.20, 0.10, 0.05), scale=70, bump=0.5, dist=0.0006, rough=0.6), col("ruled", (0.34, 0.42, 0.52), rough=0.9)
    lead = col("lead", (0.030, 0.030, 0.034), rough=0.45)
    for s in (-1, 1):
        k.box((0.112, 0.162, 0.003), (s * 0.057, 0, 0.0015), cov, 0.001)
        pts = [[(s * x, y, 0.004 + 0.0085 * math.sin(math.pi * min(1, (x + 0.002) / 0.105)) ** 0.6) for y in np.linspace(-0.077, 0.077, 5)] for x in np.linspace(0.0, 0.106, 14)]
        k.grid(pts, pap)
        for i in range(10):
            k.box((0.094, 0.0005, 0.0002), (s * 0.055, -0.066 + 0.0145 * i, 0.0127), line_)
    k.tube([(0, -0.08, 0.006), (0, 0.08, 0.006)], 0.002, cov)
    put_ = lambda i: 0.018 + 0.0145 * i
    for i, h in enumerate(BARS[:-1]):
        for j in range(7):                                                          # tô bằng nét chì xiên, không phải khối đặc
            k.box((0.0014, h * 1.0, 0.0003), (put_(i) - 0.0040 + 0.00135 * j, -0.055 + h / 2 + 0.0006 * ((j * 7) % 3), 0.0130), lead)
        k.box((0.0100, 0.0009, 0.0003), (put_(i), -0.055 + h, 0.0131), lead)
    k.box((0.093, 0.0010, 0.0003), (0.054, -0.0555, 0.0131), lead)
    k.ob("notebook_body", root)
    b = Kit()
    for j in range(7):
        b.box((0.0014, 1.0, 0.0003), (-0.0040 + 0.00135 * j, 0.5, 0), lead)
    new = b.ob("bar_new", root, (put_(5), -0.055, 0.0130))
    S.value(new, "scale", lambda g: max(0.002, BARS[-1] * last(g)), 1)
    return NS(root=root, tip=lambda g: Vector((put_(5) + 0.0035 * math.sin(g * 1.9), -0.055 + max(0.004, BARS[-1] * last(g)), 0.0135)))


def pencil():
    """Bút chì gỗ lục giác, gốc ở đầu ngòi, thân theo +z."""
    root = Q.empty("pencil")
    k = Kit().lathe([(0.0, 0.0), (0.0010, 0.003), (0.0036, 0.016, 1), (0.0036, 0.150), (0.0036, 0.150)] and [(0.0002, 0.0), (0.0010, 0.004)], col("lead", (0.03, 0.03, 0.034), rough=0.45), n=8)
    k.lathe([(0.0010, 0.004), (0.0037, 0.019)], col("pencil_wood", (0.62, 0.42, 0.22), rough=0.7), n=12).lathe([(0.0037, 0.019), (0.0037, 0.142)], col("pencil_paint", (0.70, 0.22, 0.03), rough=0.35), n=6, smooth=False)
    k.lathe([(0.0039, 0.142), (0.0039, 0.153)], col("ferrule", (0.6, 0.55, 0.4), rough=0.3, metal=1.0), n=16).lathe([(0.0036, 0.153), (0.0036, 0.163), (0, 0.164)], col("eraser", (0.55, 0.18, 0.16), rough=0.8), n=16)
    k.ob("pencil_body", root)
    return root


def c21(S):
    """Ngồi quay lưng lại gương, mở sổ trên đùi, ghi thêm một cột."""
    f0, tr = S.f("C21", 0), S.f("C21", "track")
    at, yaw = (-2.35, -0.6, 0), 62
    seat = 0.44
    m = moves.stand("seated", seed=3, at=at, yaw=yaw, size=0.94, pose=moves.seat_pose(seat, hands="hang"))
    put = MC.place(at, yaw, 0.94)
    book = put @ Matrix.Translation((0.035, -0.335, seat + 0.215)) @ turn(0.42, 0, 0.0)
    last = along([(tr + 3, 0.0), (S.f("C21", "not") - 3, 1.0)])
    tip = lambda g: book @ (Vector((0.018 + 0.0145 * 5 + 0.0035 * math.sin(g * 1.9), -0.055 + max(0.004, BARS[-1] * last(g)), 0.0135)))
    p_dir = (put.to_3x3() @ Vector((-0.30, 0.10, 0.62))).normalized()
    m = m.but("R", **moves.hand_on(lambda g: tip(g) + p_dir * 0.055, "R", had=(0.42, -0.80, -0.42), hap=(0.72, 0.20, -0.66), root=m["root"], body=m.pose, down=(0, -0.4, -1.0), out=0.35, curl=0.75))
    m = m.but("L", **moves.hand_on(lambda g: book @ Vector((-0.085, -0.02, -0.012)), "L", had=(-0.10, -0.90, 0.35), hap=(-0.10, 0.25, 0.95), root=m["root"], body=m.pose, down=(0, -0.4, -1.0), out=0.35, curl=0.35))
    tess(S, m, [(-5, {**mood("calm", smile=0.35), "look": (0.3, -2, 1.2)}, 1), (f0 + 12, {**mood("focus", 0.5, smile=0.3), "look": (0.03, -0.40, 0.62)}, 10)])
    S.track("book", lambda _g: book @ Vector((0.05, -0.02, 0.012)))
    S.track("tip", tip)
    gym(S, mirror=None)
    if S.ghost:
        return
    easel_mirror((-3.02, -0.95, 0), 62 + 6)
    wood_bench(tuple(put @ Vector((0, 0.03, 0))), yaw)
    n = notebook(S, last)
    S.move(n.root, lambda _g: book)
    pen = pencil()
    S.move(pen, lambda g: Matrix.Translation(tip(g)) @ p_dir.to_track_quat("Z", "Y").to_matrix().to_4x4())
    towel(S, lambda _g: put @ Matrix.Translation((-0.42, 0.02, 0.455)) @ turn(0, 0, 0.3), fold=True)
    R.area(tuple(put @ Vector((0.7, -1.3, 1.9))), tuple(put @ Vector((0, -0.3, 0.8))), 26, (1.0, 0.86, 0.70), 0.7).visible_camera = False


def towel(S, fn, fold=False, name="towel"):
    """Khăn tập vải bông: gấp để trên ghế, hoặc vắt qua cạnh trên của gương (gốc ở cạnh, hai vạt buông xuống ±y)."""
    m = Q.fabric("terry", (0.42, 0.62, 0.60), 260)
    hem = Q.fabric("hem", (0.70, 0.70, 0.66), 400)
    k = Kit()
    if fold:
        for i in range(4):
            k.box((0.27 - 0.006 * i, 0.17 - 0.005 * i, 0.013), (0.002 * (i % 2), 0, 0.007 + 0.0125 * i), m, 0.006)
    else:
        u, v = np.linspace(-0.62, 0.46, 60), np.linspace(-0.17, 0.17, 26)
        pts = []
        for a in u:
            d = abs(a)
            row = []
            for b in v:
                wave = 0.016 * math.sin(b * 46 + 1.3 * a) * st(d / 0.25)
                if d < 0.035:
                    t = a / 0.035 * math.pi / 2
                    y, z = 0.036 * math.sin(t), 0.034 * math.cos(t) - 0.004
                else:
                    y, z = math.copysign(0.036 + 0.012 * st(d / 0.4) + abs(wave), a), -(d - 0.035) - 0.004
                row.append((b * (1 - 0.10 * st(d / 0.5)) + 0.02 * math.sin(a * 5), y, z))
            pts.append(row)
        k.grid(pts, lambda _c, i, _j: hem if i < 2 or i > 56 or 6 <= i <= 8 else m)
    ob = k.ob(name)
    if not fold:
        s = ob.modifiers.new("thick", "SOLIDIFY")
        s.thickness = 0.005
    S.move(ob, fn)
    return ob


def c21b(S):
    """Vắt khăn che góc gương, nháy mắt."""
    n, mi = S.f("C21", "not"), S.f("C21", "mirror")
    edge = Vector((-0.86, 0.62, 0.0)) + Matrix.Rotation(math.radians(8), 4, "Z") @ Vector((-0.18, 0.0, 1.683))
    land = mi - 2
    fly = lambda f: edge + Vector((0.16, -0.30, 0.20)) * (1 - st((f - n + 6) / (land - n + 6)))
    m = moves.stand("curious", seed=3, at=(-0.36, 0.22, 0), yaw=-14, size=0.94)
    m = m.but("R", **moves.hand_on(lambda f: fly(f) + Vector((0.035, -0.055, 0.012)), "R", had=(-0.72, 0.42, 0.55), hap=(-0.35, 0.55, -0.75), root=m["root"], body=m.pose, w=lambda f: 1 - st((f - land - 8) / 16), curl=lambda f: 0.8 - 0.55 * st((f - land) / 5), out=0.7))
    tess(S, m, [(-5, {**mood("calm", smile=0.5), "look": (-1.0, 0.3, 1.6)}, 1), (land - 1, {**mood("joy", 0.7), "look": (-0.35, -2.4, 1.42)}, 7), (land + 9, {**mood("joy", 0.9), "headr": (2, 0, 6)}, 5)])
    S.track("edge", lambda _g: edge)
    gym(S, mirror=None)
    if S.ghost:
        return
    easel_mirror((-0.86, 0.62, 0), 8)
    sway_ = lambda f: 0.35 * math.exp(-max(0, f - land) / 9) * math.sin((f - land) / 3.2) if f > land else 0.5 * (1 - st((f - n + 6) / (land - n + 6)))
    towel(S, lambda f: Matrix.Translation(fly(f)) @ turn(0.4 * sway_(f), 0, math.radians(8)))


def c22(S):
    """Bàn tay lướt qua quả tạ cũ, sang quả nặng hơn, nắm rồi nhấc gọn."""
    f0, cl, wk = S.f("C22", 0), S.f("C22", "climbs"), S.f("C22", "working")
    spots = [Vector((-0.55 - 1.17 + 2.34 * i / 10, 3.32, 0.95 + 0.018 + 0.0165 * 6 ** 0.5 * 0.8)) for i in range(11)]
    a, b, lift_ = 3, 7, cl + 14
    over = along([(f0 - 6, 0.0), (f0 + 9, 0.0), (cl, 1.0)])
    up = along([(cl - 4, 0.065), (cl + 7, 0.0), (lift_, 0.0), (wk + 10, 0.20)])
    base = Matrix.Translation(spots[b]) @ turn(0.30, 0, math.pi / 2)

    def hand(f):
        p = spots[a].lerp(spots[b], over(f))
        return p + Vector((0.0, -0.10 * st((f - lift_) / 24), up(f) + 0.012 * math.sin(math.pi * over(f))))
    m = moves.stand("curious", seed=4, at=(-0.62, 2.72, 0), yaw=180, size=0.94, look=(0, -0.6, 0.9))
    m = m.but("R", **moves.hand_on(hand, "R", had=(0.62, -0.72, -0.30), hap=(0.05, -0.36, -0.93), root=m["root"], body=m.pose, curl=lambda f: 0.30 + 0.65 * st((f - cl - 2) / 7), out=0.7))
    tess(S, m, [(-5, {**mood("focus", 0.5), "look": (0.1, -0.62, 0.95)}, 1), (cl + 4, {**mood("calm", smile=0.4), "look": (-0.2, -0.60, 0.98)}, 8), (wk, {**mood("joy", 0.8), "look": (-0.2, -0.50, 1.15)}, 8)])
    S.track("hand", hand)
    gym(S)
    if S.ghost:
        return
    for i in range(11):
        bpy.data.objects[f"db0_{i}"].data = Q._dumbbell_mesh((1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12)[i])
    d = bpy.data.objects[f"db0_{b}"]
    S.move(d, lambda f: Matrix.Translation(hand(f) - spots[b]) @ base if f > lift_ else base)
    R.area((-1.2, 2.2, 1.7), (-0.4, 3.3, 1.0), 14, (1.0, 0.84, 0.66), 0.5).visible_camera = False


def c23(S):
    """Khép phim: luồng sáng chạy dưới da trước, tay nâng sau; khung cuối khớp khung đầu của C01."""
    f0, ner, first, end = S.f("C23", 0), S.f("C23", "nerves"), S.f("C23", "first"), S.f("C23", 1)
    e = along([(f0 - 14, 0.9), (f0 + 14, 0.02), (ner + 9, 0.0), (first + 2, 0.86), (end + 9, 0.86)])
    m = lifter(e, heavy=0.45, shake=lambda f: 0.3)
    k0, k1 = S.l("C23", "your"), S.l("C23", "got")
    tess(S, m, [(-5, {**mood("calm"), "look": (0, -3, 1.35)}, 1), (ner - 4, {**mood("focus", 0.5, smile=0.2), "look": (-0.3, -1.4, 1.2)}, 9), (first - 6, {**mood("calm", smile=0.6, brow=0.3), "look": (-0.40, -0.5, 1.30)}, 8), (first + 9, {**mood("joy", 0.95), "look": (-0.25, -1.2, 1.35)}, 8)],
         look={"xray": glass(amount=[(k0 - 8, 0.0), (k0 + 4, 0.9), (k1 + 2, 0.9), (k1 + 13, 0.0)], r=0.12, k=1.2)})
    S.track("bell", lambda g: m.bell(g).translation)
    S.track("arm", lambda g: m.spot(g, 0.17, 0.0, 0.03))
    gym(S, behind=False)
    if S.ghost:
        return
    bell(S, m, NEW_KG)
    muscles(S, "tess", "R", bic=lambda f: st((f - ner - 8) / 5), bulge=e)
    arm_nerve(S, "tess", "R", [((ner - 6) / FPS + 0.07 * i, 1.0) for i in range(5)], speed=1.5, power=14)
    cooler((-0.75, -0.6, 1.5), 5)

STAGES = {
    "c01": c01, "c02": GL.c02, "c03": GL.c03, "c04out": c04out, "c04in": GI.c04in, "c05in": GI.c05in, "c05out": c05out, "c06cal": c06cal, "c06in": GI.c06in, "c07": c07, "c08": GL.c08, "c09": c09,
    "c10": GM.c10, "c10ped": GM.c10ped, "c11": GL.c11, "c12": GI.c12, "c13": GI.c13, "c13b": GI.c13b, "c14": GL.c14, "c15": GL.c15, "c16": GL.c16, "c16jar": GL.c16jar, "c17": GM.c17, "c17grip": GM.c17grip,
    "c18": GM.c18, "c19": GM.c19, "c20": GM.c20, "c21": c21, "c21b": c21b, "c22": c22, "c23": c23,
}
