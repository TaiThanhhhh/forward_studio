"""D-057 — phim downhill, ở nhà: lối vào căn hộ (treo mũ, tờ lịch, nắng quét qua tường), phòng ngủ sáng ngày thứ hai và ban đêm, cầu thang đi ngang từng bậc rồi sáu tuần sau chạy xuống hai bậc một."""
import math
from functools import lru_cache

import bpy
import moves
import numpy as np
import places
import props as Q
import rig as R
from downhill_kit import BEN, FPS, Kit, along, bump, glow, ramp, st, warm, window
from mathutils import Matrix, Vector
from moves_core import STAND_Z, arm_fk, plant, reach_z, trunk
from places_in import linen, oak, outside, shell
from places_kit import begin, dust, fbm, planks, plaster, soft, sunlight, trees

HOME = {**BEN, "hat": None, "bottom": "shorts:#4a5561", "shoes": "socks:#efeae0", "socks": None}
LATER = {**BEN, "hat": None, "top": "hoodie:#4f6b74", "bottom": "jeans:#25344a", "shoes": "sneakers:#e9e5da:#b5281c"}
GRAN = {"build": "woman", "age": "old", "skin": "#d3a184", "hair": "#e6e3dd", "hairdo": "bun", "top": "sweater:#7a4a68", "bottom": "trousers:#3a3f47", "shoes": "sneakers:#d8d2c4", "glasses": True}


# ================================================================ cầu thang
RISE, RUN, Y0 = 0.175, 0.27, 0.35                                                  # đúng số đo của places.stairs_home


def tread(i):
    return Vector((0.0, Y0 + RUN * (i - 0.5), RISE * i))


def rail(y):
    """Mặt trên tay vịn bên phải cảnh (x = 0,555)."""
    return Vector((0.555, y, 1.012 + (y - Y0) / RUN * RISE))


def sideways(i0, cycles, x=0.10):
    """Đi ngang xuống cầu thang như người đau đùi: mặt quay vào tay vịn, hai tay bám, chân dưới thả xuống một bậc trong lúc gối chân trên phải gập giữ cả người, rồi chân kia mới xuống theo.

    cycles = khung bắt đầu của từng bậc. m.load(g) = 0..1 đùi TRÁI (chân trên) đang ghì; m.y(g) = chỗ của người."""
    at = tread(i0) + Vector((x, 0, 0))
    put = Matrix.Translation(at) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    base = {**moves.bases(0.0)["STAND"], "look": (0.1, -0.9, 1.0)}

    @lru_cache(None)
    def state(f):
        low = {"R": 0.0, "L": 0.0}
        lift = {"R": 0.0, "L": 0.0}
        for c in cycles:
            for q, a, b in (("R", c, c + 15), ("L", c + 21, c + 33)):
                u = (f - a) / (b - a)
                low[q] += st(u)
                lift[q] += bump(u, 0.35, 2.0) * 0.045
        out, s = {}, dict(base)
        for q, sx in (("R", -1), ("L", 1)):
            u = low[q] - math.floor(low[q]) if low[q] != int(low[q]) else 0.0
            n = math.floor(low[q])
            down = n + st((u - 0.30) / 0.70)
            z = -RISE * down + lift[q]
            out |= plant(q, sx * 0.055 - RUN * (n + st(u / 0.75)), 0.02, sx * -7, 14 * bump(u, 0.5, 2) if u else 0.0, 0.0, z)
        mid = 0.62 * max(low.values()) + 0.38 * min(low.values())
        hold = sum(bump((f - c + 2) / 24, 0.5, 1.6) for c in cycles)
        t = f / FPS
        s |= out
        s["pel"] = (-RUN * mid + 0.035 * hold + 0.004 * math.sin(t * 9), 0.045 + 0.030 * hold, STAND_Z - RISE * (0.80 * max(low.values()) + 0.20 * min(low.values())) - 0.030)
        s["pelr"], s["sp"], s["ch"] = (13 + 7 * hold, 5, 4 * hold), (8, 0, -3 * hold), (5, 0, -3)
        s["splayR"] = s["splayL"] = 10.0
        reach_z(s, 0.0)
        c = trunk(s)[2]
        s |= {**arm_fk(c, "R", flex=55, abd=20), **arm_fk(c, "L", flex=55, abd=20)}
        s["_mid"], s["_hold"] = mid, hold
        return s
    names = ("pel", "pelr", "sp", "ch", *(f"{c}{q}" for c in ("ft", "ftr", "mtp", "splay", "ha", "had", "hap", "pol", "elb", "on") for q in "RL"))
    m = moves.Move(base, {k: (lambda f, k=k: (1.0, state(f)[k])) for k in names}, lambda _f: put)

    def hand(q, ahead, late):
        def fn(f):                                                                 # tay trượt từng nấc theo sau bước chân
            n = sum(st((f - c - late) / 10) for c in cycles)
            return rail(at.y - RUN * n + ahead) + Vector((0, 0, 0.012 + 0.010 * math.sin(math.pi * (n % 1.0))))
        return fn
    for q, ahead, late in (("R", -0.24, 3), ("L", 0.16, 20)):
        m = m.but(q, **moves.hand_on(hand(q, ahead, late), q, had=(0.12 if q == "R" else -0.12, -0.92, -0.35), hap=(0, 0.35, -0.94), root=m["root"], body=m.pose, curl=0.95, out=0.9))
    m.load = lambda f: state(f)["_hold"]
    m.y = lambda f: at.y - RUN * state(f)["_mid"]
    m.place = lambda f: Vector((at.x, m.y(f), at.z - RISE * state(f)["_mid"]))
    return m


def staircase(S, time="day"):
    """Cầu thang của places, thêm một việc: gọt đầu song lan can cho nằm gọn dưới tay vịn (bản gốc nhô lên 3 cm)."""
    places.stairs_home(S, time=time)
    for ob in [o for o in bpy.data.objects if o.name.startswith("staircase") and o.type == "MESH"]:
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        post = (np.abs(co[:, 0] - 0.555) < 0.0075) & (co[:, 1] > Y0 - 0.001) & (co[:, 1] < Y0 + RUN * 15)
        co[post, 2] = np.minimum(co[post, 2], RISE / RUN * (co[post, 1] - Y0) + 0.985)
        ob.data.vertices.foreach_set("co", co.reshape(-1))
        ob.data.update()


def tote(name="tote", color=(0.55, 0.46, 0.33)):
    """Túi vải đi chợ căng đồ: rau, ổ bánh mì, quai vải. Gốc: chỗ tay xách."""
    c, k = Q.fabric("tote_cloth", color, 420), Kit()
    ring = lambda w, d, z, e: [(w * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), d * math.copysign(abs(math.sin(a)) ** e, math.sin(a)), z + 0.008 * math.sin(3 * a)) for a in np.linspace(0, math.tau, 48, endpoint=False)]
    k.grid([ring(0.02, 0.01, -0.62, 0.6), ring(0.135, 0.060, -0.615, 0.6), ring(0.160, 0.080, -0.52, 0.65), ring(0.165, 0.078, -0.38, 0.65), ring(0.170, 0.060, -0.26, 0.7)][::-1], c, wrap=True)
    for s in (-1, 1):
        k.tube([(-0.07, s * 0.055, -0.27), (-0.045, s * 0.03, -0.10), (0, 0, 0.0), (0.045, s * 0.03, -0.10), (0.07, s * 0.055, -0.27)], 0.008, c, n=8, res=5)
    crust, leaf, stem = Q.grain("crust", (0.24, 0.11, 0.035), (0.55, 0.32, 0.12), scale=22, bump=0.5, dist=0.004, rough=0.75), Q.grain("leek", (0.03, 0.12, 0.02), (0.14, 0.30, 0.06), scale=8, axis=(1, 1, 0.1), bump=0.2, rough=0.5), Q.col("leek_white", (0.62, 0.68, 0.50), rough=0.45)
    k.tube([(0.06, 0.0, -0.45), (0.085, 0.0, -0.22), (0.12, 0.0, -0.04)], 0.032, crust, n=14, res=5, radii=[1, 1.0, 0.45])
    for i in range(7):
        a = i * 0.9
        k.tube([(-0.07, 0, -0.4), (-0.08 + 0.01 * math.cos(a), 0.01 * math.sin(a), -0.25), (-0.09 + 0.05 * math.cos(a), 0.035 * math.sin(a), -0.10 + 0.02 * math.sin(i * 2.2))], 0.010, leaf if i > 1 else stem, n=6, res=4, radii=[1, 1, 0.25])
    return k.ob(name)


def granny(S, name, frm, start, pat=None, cadence=112, seed=4):
    """Bà hàng xóm xách túi đi chợ, xuống thang nhẹ tênh sát tường bên trái; pat = (khung, điểm) vỗ vai người khi đi ngang."""
    p = tread(frm)
    m = moves.stairs(frm, RISE, RUN, up=False, start=start, cadence=cadence, frm=(-0.33, p.y, p.z), seed=seed, look=(0, -3, 1.0)).ride(lambda _g: Matrix.Translation((0, 0, p.z)))   # moves.stairs bỏ qua độ cao của frm
    m = m.but("R", **moves.hand_on(lambda g: m["root"](g) @ Vector((-0.215, -0.05 + 0.02 * math.sin(g * 0.25), 0.735)), "R", had=(0, -0.15, -0.98), hap=(0.98, 0.0, 0.0), root=m["root"], body=m.pose, curl=1.0))
    if pat:
        f0, point = pat
        rest = lambda g: m["root"](g) @ Vector((0.30, -0.10, 0.86))

        def hand(g):
            u = ramp(g, f0 - 12, f0) * (1 - ramp(g, f0 + 13, f0 + 24))
            tap = 0.035 * abs(math.sin((g - f0) * 0.42)) if f0 < g < f0 + 15 else 0.0
            return rest(g).lerp(point(g) + Vector((0, 0, 0.012 + tap)), u)
        m = m.but("L", **moves.hand_on(hand, "L", had=(0.55, -0.6, -0.1), hap=(0, 0, -1), root=m["root"], body=m.pose, curl=0.18, w=lambda g: ramp(g, f0 - 14, f0 - 4) * (1 - ramp(g, f0 + 18, f0 + 30))))
    S.person(name, look=GRAN, size=1.0, keys=[(0, {**moves.mood("joy", 0.5), "look": (0, -3, 1.1)}, 0), *([(pat[0] - 8, {"look": (0.8, -0.6, 1.25), **moves.mood("joy", 0.8)}, 8)] if pat else [])], **m)
    return m


def carry_tote(S, who, name="tote"):
    bag = tote(name)
    S.move(bag, lambda g: Matrix.Translation(S.joint(who, "handR", g) + Vector((0, 0, -0.02))) @ Matrix.Rotation(1.45 + 0.10 * math.sin(g * 0.21), 4, "Z") @ Matrix.Rotation(0.07 * math.sin(g * 0.25), 4, "Y"))
    return bag


def c01s(S):
    """Một thoáng tương lai: vẫn người ấy, đi tất, đứng hình giữa cầu thang, miệng há, hai tay bám chặt tay vịn."""
    a = S.f("C01", "later")
    m = sideways(6, [a - 9.5])
    still = lambda g: a + 0.35 * math.sin((g - a) * 1.9) + (g - a) * 0.05
    m = moves.Move(m["base"], {k: (lambda g, fn=fn: fn(still(g))) for k, fn in m["drive"].items()}, m["root"])
    S.person("ben", look=HOME, keys=[(0, {**moves.mood("surprise", 1.0, jaw=0.85, tilt=0.7, sad=0.35, lift=0.3), "look": (-1.6, -1.1, 0.95)}, 0)], **m)
    if S.ghost:
        return
    staircase(S, "morning")
    warm((0.4, -0.6, 2.2), (0.1, 1.8, 2.3), 26, (1.0, 0.88, 0.74), 1.0)


def c06(S):
    """Ngày thứ hai trên cầu thang: đi ngang từng bậc, đùi chân trên sáng cam lúc gối gập hạ người; bà hàng xóm vượt qua, vỗ vai."""
    a, st_, mean, end = S.f("C06", 0.0), S.f("C06", "stairs"), S.f("C06", "mean"), S.f("C06", 1.0)
    m = sideways(10, [a - 26, a + 14, st_ + 4, end + 6])
    down = m.pose
    S.person("ben", look={**HOME, "xray": window(S, "L", st_, mean - 1, r=0.12)}, root=m["root"], base=m["base"], drive=m["drive"],
             keys=[(0, {**moves.mood("strain", 0.8), "look": (-0.6, -0.55, 0.2)}, 0), (mean - 1, {**moves.mood("pain", 0.55, brow=0.6, jaw=0.35, squint=0.1), "look": (-0.55, -0.95, 1.05)}, 0), (mean + 9, {"look": (-0.95, -1.0, 1.50), **moves.mood("doubt", 0.9, sad=0.5, tilt=0.5)}, 7)])
    S.track("ben", m.place)
    shoulder = lambda g: S.bone("ben", "chest", g) @ Vector((0.13, 0.015, 1.415))
    pat = mean + 8
    n = 14                                                                         # bà ở ngang vai Ben đúng lúc vỗ
    steps = (tread(n).y - m.y(pat)) / RUN
    granny(S, "gran", n, pat - steps * 60 / 100 * FPS - 6, (pat, shoulder), cadence=100)
    S.track("gran", lambda g: S.people["gran"].root(g).translation)
    del down
    if S.ghost:
        return
    staircase(S, "morning")
    glow(S, "ben", "L", lambda g: min(1.0, m.load(g)), 1.7)
    carry_tote(S, "gran")
    warm((1.3, m.y(mean) - 0.7, m.place(mean).z + 1.9), m.place(mean) + Vector((0, 0, 1.4)), 16, (1.0, 0.88, 0.74), 0.7)


def leaps(S, clock, faces=()):
    """Sáu tuần sau: xuống cầu thang thoăn thoắt từng bậc tự nhiên, không vịn, huýt sáo; tới sàn dừng lại."""
    p, n = tread(10), 10
    m0 = moves.stairs(n, RISE, RUN, up=False, start=0, cadence=138, frm=(-0.08, p.y, p.z), look=(0, -4, 1.2), seed=3)
    m = moves.Move(m0["base"], {k: (lambda g, fn=fn: fn(clock(g))) for k, fn in m0["drive"].items()}, lambda g: Matrix.Translation((0, 0, p.z)) @ m0["root"](clock(g)))   # moves.stairs bỏ qua độ cao của frm
    m.arrive = m0.arrive
    S.person("ben", look=LATER, keys=list(faces), **m)
    S.track("ben", lambda g: m["root"](g).translation)
    return m


WHISTLE = {**moves.mood("joy", 0.45, brow=0.35), "smile": 0.05, "grin": 0.0, "jaw": 0.16, "lift": 0.0, "look": (0.3, -4, 1.4)}


def c07s(S):
    a, end = S.f("C07", "up"), S.f("C07", 1.0)
    # tới sàn trước khi hết câu 15 khung
    probe = moves.stairs(10, RISE, RUN, up=False, start=0, cadence=138, frm=(0, tread(10).y, tread(10).z))
    f0 = end - 15 - probe.arrive
    leaps(S, lambda g: g - f0, faces=[(0, WHISTLE, 0), (end - 19, {**moves.mood("curious", 1.0), "look": (1.9, 1.4, 2.1)}, 9)])
    if S.ghost:
        return
    staircase(S, "day")
    warm((0.9, -2.6, 1.9), (0, 0.2, 1.2), 30, (1.0, 0.88, 0.74), 1.0)
    del a


def c08s(S):
    """Thời gian chạy ngược: Ben đi giật lùi lên cầu thang."""
    a, b = S.f("C08", 0.0), S.f("C08", "on")
    probe = moves.stairs(10, RISE, RUN, up=False, start=0, cadence=138, frm=(0, tread(10).y, tread(10).z))
    leaps(S, lambda g: probe.arrive - 7 - (g - a) * 1.25, faces=[(0, {**WHISTLE, "look": (0, -4, 1.3)}, 0)])
    if S.ghost:
        return
    staircase(S, "day")
    warm((0.9, -2.6, 1.9), (0, 0.8, 1.4), 30, (1.0, 0.88, 0.74), 1.0)
    del b


# ================================================================ lối vào căn hộ: móc áo, tờ lịch, cửa sổ
WALL = 0.95                                                                        # mặt tường có móc áo (y)
PEG = Vector((-0.62, WALL - 0.075, 1.690))
CAL = Vector((-0.12, WALL - 0.012, 1.735))


def cap(name="cap", color="#213b57"):
    """Mũ lưỡi trai sáu múi, đường may, cúc đỉnh, lưỡi cong. Gốc: giữa mép mũ, lưỡi hướng −y."""
    c, k = Q.fabric("cap_cloth", R.hexlin(color), 700), Kit()
    seam = Q.fabric("cap_seam", tuple(q * 0.55 for q in R.hexlin(color)), 700)
    rad = lambda u, a: (0.092 * math.cos(u * 1.45) ** 0.55 * (1 + 0.012 * abs(math.sin(3 * a))), 0.118 * math.sin(u * 1.5) ** 0.95)
    k.grid([[(rad(u, a)[0] * math.cos(a), rad(u, a)[0] * 1.10 * math.sin(a), rad(u, a)[1]) for a in np.linspace(0, math.tau, 72, endpoint=False)] for u in np.linspace(0, 0.985, 18)], c, wrap=True)
    for i in range(6):
        a = math.tau * i / 6 + math.pi / 6
        k.tube([(rad(u, a)[0] * math.cos(a) * 1.004, rad(u, a)[0] * 1.10 * math.sin(a) * 1.004, rad(u, a)[1] + 0.001) for u in np.linspace(0, 0.98, 14)], 0.0013, seam, n=5)
    k.ball((0, 0, 0.1185), 0.008, seam, 14, (1, 1, 0.55))
    vis = lambda u, v, z: (0.084 * math.sin(u) * (1 - 0.08 * v), -0.101 * math.cos(u) * (1 - 0.0 * v) - 0.070 * v * math.cos(u) ** 0.55, z - 0.020 * v + 0.0 - 0.022 * math.sin(u) ** 2 * v)
    us = np.linspace(-1.12, 1.12, 26)
    for z in (0.004, 0.000):
        k.grid([[vis(u, v, z) for u in us] for v in np.linspace(0, 1, 9)], c if z else seam)
    k.tube([vis(u, 1, 0.002) for u in us], 0.0024, c, n=6)
    for v in (0.35, 0.6, 0.85):
        k.tube([vis(u, v, 0.0046) for u in us[1:-1]], 0.0006, seam, n=4)
    return k.ob(name)


def runner_shoe(k, mx, tone=(0.62, 0.60, 0.55), sole=(0.80, 0.79, 0.75)):
    """Giày chạy đế xốp dày để trên kệ: thân lưới, đế cong, dây."""
    up, foam, lace = Q.fabric("rack_mesh", tone, 500), Q.col("rack_foam", sole, rough=0.7), Q.col("rack_lace", (0.75, 0.20, 0.05), rough=0.8)
    prof = lambda v: (0.036 + 0.014 * math.sin(v * 3.0) + 0.004 * math.sin(v * 7), 0.145 - 0.29 * v)
    ring = lambda v, z0, h, w: [(w * prof(v)[0] * math.cos(a), prof(v)[1], z0 + h * (0.5 + 0.5 * math.sin(a))) for a in np.linspace(0, math.tau, 20, endpoint=False)]
    vs = np.linspace(0.01, 0.99, 18)
    k.grid([ring(v, 0.004 + 0.018 * max(0, v - 0.7) ** 1.2 * 3, 0.034 + 0.006 * (1 - v), 1.0 if 0.03 < v < 0.97 else 0.4) for v in vs], foam, wrap=True, mx=mx)
    k.grid([ring(v, 0.030, (0.075 if v < 0.45 else 0.075 - 0.075 * (v - 0.45)) * (0.6 if v < 0.03 or v > 0.97 else 1.0), 0.86 if 0.03 < v < 0.97 else 0.35) for v in vs], up, wrap=True, mx=mx)
    for i in range(5):
        y = 0.01 - 0.022 * i
        k.tube([(-0.022, y, 0.093 - 0.004 * i), (0, y - 0.004, 0.103 - 0.005 * i), (0.022, y, 0.093 - 0.004 * i)], 0.0022, lace, n=5, res=3, mx=mx)


def entry(S, sun=None, season="summer", bike=True):
    """Lối vào căn hộ thập niên 2020: tường vữa ấm, ván gỗ có chốt treo, kệ giày, cây, cửa sổ có cây bạch dương ngoài trời; nắng vào từ bên trái."""
    begin(S, far=300.0, exposure=0.15)
    outside(S, "city", "day", 2, (0, 1))
    x0, x1, y0, h = -2.3, 2.4, -3.4, 2.7
    w = plaster("entry_wall", (0.63, 0.575, 0.50))
    shell(S, x0, x1, y0, WALL, h, {"N": w, "S": w, "E": plaster("entry_deep", (0.17, 0.235, 0.225)), "W": w}, planks("entry_floor", (0.30, 0.20, 0.12), (0.47, 0.34, 0.215)), windows=[("W", -1.9, 0.45, 0.55, 2.4, 2, 0), ("N", 0.95, 1.85, 0.80, 2.25, 1, 0)], doors=[("S", 0.6, 1.5, 2.1)],
          skirting=Q.col("skirt_white", (0.62, 0.61, 0.58), rough=0.5), sill=oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X"))
    k, wood, blk = Kit(), oak("oak_white", (0.38, 0.27, 0.165), (0.56, 0.43, 0.285), "X", 0.5), Q.col("frame_black", (0.022, 0.023, 0.025), rough=0.4)
    k.box((1.30, 0.022, 0.110), (-1.02, WALL - 0.011, PEG.z + 0.005), wood, 0.006)
    for i in range(5):
        x = PEG.x - 0.25 * i + 0.05 * 0
        k.tube([(x, WALL - 0.02, PEG.z), (x, WALL - 0.060, PEG.z + 0.012), (x, WALL - 0.078, PEG.z + 0.020)], 0.0105, wood, n=12, res=3).ball((x, WALL - 0.080, PEG.z + 0.021), 0.0145, wood, 16)
    for i, (x, c, long_) in enumerate(((PEG.x - 0.50, (0.055, 0.10, 0.13), 0.86), (PEG.x - 0.75, (0.42, 0.24, 0.07), 0.74))):    # áo gió, áo khoác treo
        m = Q.fabric(f"hung{i}", c, 640)
        k.grid([[(x + 0.17 * w_ * math.sin(q) * (0.62 + 0.45 * v), WALL - 0.085 - 0.060 * w_ * math.cos(q), PEG.z + 0.02 - long_ * v) for q in np.linspace(0, math.tau, 44, endpoint=False) for w_ in (max(0.10, min(1, 0.2 + v * 6)) * (1 + 0.11 * math.sin(q * 7 + v * 3 + i)),)] for v in np.linspace(0, 1, 16)], m, wrap=True)
    k.box((1.05, 0.30, 0.030), (0.16, WALL - 0.16, 0.905), wood, 0.006)                 # kệ tường: tô đựng chìa khoá, thư, bút
    for x in (-0.28, 0.60):
        k.box((0.022, 0.24, 0.15), (x, WALL - 0.13, 0.82), blk, 0.003)
    por = Q.col("stoneware", (0.60, 0.575, 0.52), rough=0.35, coat=0.3)
    k.lathe([(0, 0.004), (0.05, 0.004), (0.082, 0.045), (0.079, 0.045), (0.05, 0.010), (0, 0.010)], por, (0.42, WALL - 0.17, 0.92), n=40)
    for i in range(3):
        k.tube([(0.42 + 0.02 * i, WALL - 0.18, 0.940), (0.445 + 0.02 * i, WALL - 0.14 - 0.01 * i, 0.955), (0.47 + 0.012 * i, WALL - 0.125, 0.945)], 0.0035, Q.col("brass", (0.62, 0.44, 0.16), rough=0.3, metal=1.0), n=6)
    k.box((0.95, 0.30, 0.03), (-1.0, WALL - 0.16, 0.36), wood, 0.006).box((0.95, 0.30, 0.03), (-1.0, WALL - 0.16, 0.10), wood, 0.006)
    for x in (-1.46, -0.54):
        k.box((0.028, 0.29, 0.38), (x, WALL - 0.16, 0.19), blk, 0.003)
    for x, z, a, tone in ((-1.28, 0.375, 0.1, (0.05, 0.16, 0.20)), (-1.16, 0.375, -0.05, (0.05, 0.16, 0.20)), (-0.84, 0.375, 0.05, (0.66, 0.64, 0.58)), (-0.72, 0.375, -0.12, (0.66, 0.64, 0.58)), (-1.2, 0.115, 0.0, (0.24, 0.12, 0.06)), (-1.08, 0.115, 0.06, (0.24, 0.12, 0.06)), (-0.78, 0.115, 0.0, (0.35, 0.35, 0.36)), (-0.66, 0.115, 0.04, (0.35, 0.35, 0.36))):
        runner_shoe(k, Matrix.Translation((x, WALL - 0.17, z)) @ Matrix.Rotation(a, 4, "Z"), tone)
    k.box((0.9, 1.5, 0.012), (0.0, -0.45, 0.006), linen("mat_rug", (0.34, 0.27, 0.20)), 0.004)
    k.ob("entry_things")
    places.big_plant("rubber", (2.0, 0.45, 0), 1.5, 17, 5, S=S)
    birch = {}
    had = set(bpy.data.objects)
    for sea in ("summer", "autumn"):
        trees(S, f"out_{sea}", [(1.5, 6.2, -3.4, 0.95), (3.6, 8.5, -3.8, 1.05), (-0.6, 9.5, -3.6, 1.0)], "birch", sea, 1)
        birch[sea] = [o for o in bpy.data.objects if o not in had and not o.hide_render]     # bản mẫu nằm ở gốc toạ độ, luôn ẩn
        had = set(bpy.data.objects)
    sunob = sunlight((-88, 24), 5.0, (1.0, 0.88, 0.70), 0.8)
    soft((1.6, -2.6, 2.2), (-0.2, 0.4, 1.3), 34, (1.0, 0.90, 0.80), 1.8)
    sky = R.area((x0 + 0.12, -0.7, 1.5), (0, 0.4, 1.2), 90, (0.86, 0.93, 1.0), 2.2, size_y=1.8)
    sky.visible_camera = sky.visible_glossy = False
    dust(S, (3.4, 3, 2.2), 60, (0.012, 0.01, 0.015), (-0.4, 0, 1.3), 0.0014, (1.0, 0.88, 0.66), 1.0)
    return sunob, sky, birch


def sweep(S, sunob, sky, day):
    """Ngày đêm trôi: day(g) = số ngày đã qua (0 = trưa). Nắng quét từ sáng tới chiều, tối thì chỉ còn ánh xanh qua cửa."""
    def sun(g):
        u = (day(g) + 0.5) % 1.0                                                   # 0 nửa đêm, 0,25 sáng, 0,5 trưa, 0,75 tối
        up = math.sin((u - 0.25) * math.tau)
        return u, up
    aim = lambda az, el: Matrix.Translation(Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))) * 40) @ (-Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)))).to_track_quat("-Z", "Y").to_matrix().to_4x4()

    def place(g):
        u, up = sun(g)
        return aim(math.radians(-128 + 76 * min(1, max(0, (u - 0.25) * 2))), math.radians(8 + 30 * max(0.0, up)))
    S.move(sunob, place)
    S.value(sunob.data, "energy", lambda g: 4.8 * ramp(sun(g)[1], -0.05, 0.75))          # đêm thì mặt trời tắt hẳn, chỗ nó quay về hướng đông không lộ ra
    for i in range(3):
        S.value(sunob.data, "color", lambda g, i=i: ((1.0, 1.0, 1.0)[i] * (1, 0.90, 0.74)[i] * max(0.0, sun(g)[1]) + (1.0, 0.52, 0.22)[i] * (1 - max(0.0, sun(g)[1]))), i)
        S.value(sky.data, "color", lambda g, i=i: (0.86, 0.93, 1.0)[i] * ramp(sun(g)[1], -0.7, 0.6) + (0.25, 0.42, 1.0)[i] * (1 - ramp(sun(g)[1], -0.7, 0.6)), i)
    S.value(sky.data, "energy", lambda g: 66 + 24 * ramp(sun(g)[1], -0.7, 0.7))
    if S.world:
        for nd in S.world.node_tree.nodes:
            if nd.type == "BACKGROUND" and not nd.inputs[1].is_linked:
                k = nd.inputs[1].default_value
                S.value(nd.inputs[1], "default_value", lambda g, k=k: k * (0.68 + 0.32 * ramp(sun(g)[1], -0.7, 0.7)))


def noodles(name="noodles"):
    """Hộp mì giấy: thành loe, sợi mì, hành lá. Gốc: đáy."""
    k, box_, nd = Kit(), Q.col("mi_box", (0.70, 0.67, 0.60), rough=0.7), Q.col("mi", (0.74, 0.53, 0.24), rough=0.45, coat=0.3)
    k.lathe([(0, 0.0), (0.042, 0.0), (0.058, 0.085), (0.0605, 0.087), (0.057, 0.0855), (0.055, 0.070), (0, 0.068)], box_, n=48).lathe([(0.0455, 0.02), (0.0530, 0.058)], Q.col("mi_band", (0.55, 0.10, 0.04), rough=0.6), n=48)
    rnd = R.rng(4)
    for i in range(34):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0.01, 0.045)
        k.tube([(r * math.cos(a + j * 0.8) * (1 - 0.1 * j), r * math.sin(a + j * 0.8), 0.070 + 0.012 * math.sin(j * 1.7 + i) + 0.004) for j in range(5)], 0.0021, nd, n=6, res=3)
    for _ in range(12):
        a, r = rnd.uniform(0, 6.28), rnd.uniform(0, 0.04)
        k.lathe([(0.003, 0), (0.004, 0.002), (0.0025, 0.002)], Q.col("scallion", (0.10, 0.36, 0.05), rough=0.5), (r * math.cos(a), r * math.sin(a), 0.082), n=10)
    return k.ob(name)


def c05h(S):
    """Vừa chạy về: ném mũ trúng móc, đứng ăn mì, tỉnh bơ; nắng quét qua tường hai ngày."""
    a, eat, end = S.f("C05", 0.0), S.f("C05", "takes"), S.f("C05", "peaks")
    go = a + 5.0                                                                   # khung mũ rời tay
    m = moves.stand("relaxed", seed=3, at=(0.42, -0.02, 0), yaw=-62)
    c0 = Vector((0.08, -0.05, 1.42))
    flight = 13.0
    tcap = lambda g: (g - go) / flight
    v0 = (PEG + Vector((0, -0.012, 0.045)) - c0) / (flight / FPS) + Vector((0, 0, 0.5 * 9.81 * flight / FPS))

    def capat(g):
        t = (g - go) / FPS
        if g <= go:
            return Matrix.Translation(c0 + Vector((0.22, -0.10, -0.12)) * (1 - ramp(g, go - 8, go))) @ Matrix.Rotation(-1.0, 4, "Z")
        if g >= go + flight:                                                       # móc qua khoá sau mũ, đung đưa rồi đứng
            s = (g - go - flight) / FPS
            return Matrix.Translation(PEG + Vector((0, -0.012, 0.012))) @ Matrix.Rotation(0.30 * math.exp(-3.4 * s) * math.sin(13 * s), 4, "Y") @ Matrix.Rotation(-1.30, 4, "X") @ Matrix.Translation((0, 0.088, -0.02))
        p = c0 + v0 * t + Vector((0, 0, -4.905 * t * t))
        u = tcap(g)
        return Matrix.Translation(p) @ Matrix.Rotation(-1.0 - 5.3 * u, 4, "Z") @ Matrix.Rotation(-1.30 * st(u), 4, "X") @ Matrix.Translation((0, 0.088 * u, -0.02 * u))
    hand = lambda g: c0 + Vector((0.22, -0.10, -0.12)) * (1 - ramp(g, go - 8, go)) + Vector((-0.10, 0.05, 0.02)) * ramp(g, go, go + 6) + Vector((0.05, 0.0, 0.0))
    m = m.but("R", **moves.hand_on(hand, "R", had=(-0.1, -0.95, 0.25), hap=(0.2, 0.1, -0.95), root=m["root"], body=m.pose, curl=lambda g: 0.75 - 0.6 * ramp(g, go - 1, go + 2), w=lambda g: 1 - ramp(g, go + 8, go + 18)))
    bowl = lambda g: m["root"](g) @ Vector((0.10, -0.30, 1.12 + 0.05 * bite(g)))
    bite = lambda g: 0.5 - 0.5 * math.cos(max(0.0, g - eat) / 17 * math.tau)
    m = m.but("L", **moves.hand_on(lambda g: bowl(g) + Vector((0, 0, 0.035)), "L", had=(-0.75, -0.62, 0.0), hap=(-0.4, -0.2, 0.88), root=m["root"], body=m.pose, curl=0.5))
    mouth = lambda g: S.joint("ben", "eyes", g) + (S.bone("ben", "head", g).to_3x3() @ Vector((0, -0.035, -0.075)))
    tip = lambda g: (bowl(g) + Vector((0, 0, 0.085))).lerp(m["root"](g) @ Vector((0.0, -0.17, 1.44)), bite(g))
    m = m.but("haR", "hadR", "hapR", "curlR", "polR", **{k: _mixed(m["drive"][k], fn, lambda g: ramp(g, go + 10, eat + 2)) for k, fn in moves.hand_on(lambda g: tip(g) + (m["root"](g).to_3x3() @ Vector((-0.115, -0.055, 0.075))), "R", had=(0.55, -0.35, 0.35), hap=(0.55, 0.3, -0.6), root=m["root"], body=m.pose, curl=0.62).items() if k in ("haR", "hadR", "hapR", "curlR", "polR")})
    S.person("ben", look={**BEN, "hat": None}, keys=[(0, {**moves.mood("joy", 0.8), "look": (-1.2, -0.9, 1.6)}, 0), (go + flight + 2, {"look": (0.15, -0.55, 1.30), "jaw": 0.25}, 8), (eat + 10, {**moves.mood("joy", 0.55), "look": (0.6, -1.5, 1.4)}, 8)], **m)
    del mouth
    if S.ghost:
        return
    sunob, sky, birch = entry(S)
    for ob in birch["autumn"]:
        ob.hide_render = True
    day = along([(eat - 2, 0.10), (end - 2, 1.04)])                                 # một đêm trôi qua, đổi sáng mềm: hai đêm trong một giây là nhấp nháy
    sweep(S, sunob, sky, lambda g: day(g))
    ob = cap()
    S.move(ob, capat)
    bowl_ob = noodles()
    S.move(bowl_ob, lambda g: Matrix.Translation(bowl(g)) if g > go + 3 else Matrix.Translation(bowl(g)))
    k = Kit()
    for s in (-1, 1):
        k.tube([(0, 0, 0), (-0.21, -0.02 * s, 0.10)], 0.0026, Q.col("chopstick", (0.36, 0.20, 0.09), rough=0.5), n=8, radii=[0.7, 1.2])
    k.tube([(0.002, 0, 0.0), (0.004, 0.004, -0.035), (-0.004, 0.002, -0.075), (0.006, 0.006, -0.105)], 0.0022, Q.col("mi", (0.74, 0.53, 0.24), rough=0.45), n=6, res=4)
    st_ob = k.ob("sticks")
    S.move(st_ob, lambda g: Matrix.Translation(tip(g)) @ m["root"](g).to_3x3().to_4x4() @ Matrix.Rotation(0.25, 4, "Z") @ Matrix.Scale(1.0 if g > eat - 4 else 1e-3, 4), scale=True)
    calendar(S, 0)


def _mixed(a, b, w):
    def fn(g):
        (_wa, x), (_wb, y), u = a(g), b(g), w(g)
        x, y = np.atleast_1d(np.array(x, float)), np.atleast_1d(np.array(y, float))
        v = x * (1 - u) + y * u
        return max(_wa, u), v if len(v) > 1 else float(v[0])
    return fn


SHOE_LINE = [(-0.0135, 0.007), (-0.0120, -0.0035), (-0.0115, -0.0085), (0.0125, -0.0085), (0.0145, -0.0045), (0.0120, -0.0010), (0.0050, 0.0015), (0.0010, 0.0075), (-0.0040, 0.0060), (-0.0090, 0.0075), (-0.0135, 0.0070)]


def calendar(S, cell, crossed=0, draw=None):
    """Tờ lịch cạnh móc mũ, ô ngày chạy bộ có hình chiếc giày vẽ tay. draw(g) 0..1 = nét bút đã vẽ tới đâu (None = vẽ xong)."""
    cal = Q.calendar(S, crossed, None, "wallcal")
    cal.root.location = CAL
    ink, q = Q.col("marker_ink", (0.56, 0.012, 0.010), rough=0.45), cal.cell(cell)
    n = len(SHOE_LINE) - 1
    for i, (a, b) in enumerate(zip(SHOE_LINE, SHOE_LINE[1:], strict=False)):
        d = Vector((b[0] - a[0], 0, b[1] - a[1]))
        ob = Kit().tube([(0, 0, 0), d], 0.0011, ink, n=6).ob(f"shoeline{i}", cal.root, q + Vector((a[0], -0.0012, a[1])))
        if draw:
            at = ob.location.copy()
            S.move(ob, lambda g, i=i, at=at: Matrix.Translation(at) @ Matrix.Scale(max(1e-4, min(1.0, draw(g) * n - i)), 4), scale=True)
    return cal, q


def pen_tip(u, q):
    """Điểm ngòi bút khi đã vẽ được phần u của chiếc giày (toạ độ thế giới)."""
    n = len(SHOE_LINE) - 1
    s = min(n - 1e-6, max(0.0, u) * n)
    i = int(s)
    a, b = SHOE_LINE[i], SHOE_LINE[i + 1]
    return CAL + q + Vector((a[0] + (b[0] - a[0]) * (s - i), -0.002, a[1] + (b[1] - a[1]) * (s - i)))


def c07h(S):
    """Vẽ chiếc giày nhỏ vào ngày chạy, nhăn mặt lúc cúi cất bút; rồi nắng quét, các ngày bị gạch, lá ngoài cửa sổ từ xanh sang vàng."""
    a, on, end = S.f("C07", 0.0), S.f("C07", "protect"), S.f("C07", "up")
    cell, done = 9, a + 21
    draw = lambda g: 0.25 + 0.75 * ramp(g, a - 2, done)
    q0 = Vector((-3 * 0.039 + 0.039 * (cell % 7), -0.0040, -0.016 - 0.180 - 0.039 * (cell // 7 + 0.5)))
    tip = lambda g: pen_tip(draw(g), q0).lerp(Vector((0.16, WALL - 0.24, 1.20)), ramp(g, done + 2, done + 14))
    lean = Vector((0.71, -0.58, 0.39)).normalized()                               # thân bút ngả về phía tay
    gone = lambda g: 0.0 if g < on else 6.0
    m = moves.stand("relaxed", seed=5, at=(0.20, 0.36, 0), yaw=-128, look=(0.1, -0.6, 1.45))
    base = m["root"]
    m["root"] = lambda g: Matrix.Translation((0, -gone(g), 0)) @ base(g)
    m = m.but("R", **moves.hand_on(lambda g: Matrix.Translation((0, -gone(g), 0)) @ (tip(g) + Vector((0.055, -0.045, 0.030))), "R", had=lambda g: base(g).to_3x3().inverted() @ Vector((-0.80, 0.55, 0.10)), hap=lambda g: base(g).to_3x3().inverted() @ Vector((0.25, 0.55, -0.80)), root=m["root"], body=m.pose, curl=0.62))
    m = m.plus({"+pelr": lambda g: (ramp(g, done + 2, done + 14), (15, 0, 0)), "+sp": lambda g: (ramp(g, done + 2, done + 14), (10, 0, 0))})
    S.person("ben", look={**HOME, "bottom": "joggers:#5b6168"}, keys=[(0, {**moves.mood("focus", 0.5, smile=0.35), "look": (0.05, -0.62, 1.47)}, 0), (done + 5, {**moves.mood("pain", 0.9), "look": (0.0, -0.8, 0.9)}, 6)], **m)
    S.track("tip", tip)
    if S.ghost:
        return
    sunob, sky, birch = entry(S)
    day = along([(on, 0.10), (end - 1, 1.04)])
    sweep(S, sunob, sky, lambda g: day(g))
    calendar(S, cell, lambda g: 10 + 25 * ramp(g, on, end - 2) if g >= on else 9.0, draw)
    turn = on + (end - on) * 0.45
    for sea, flag in (("summer", lambda g: g >= turn), ("autumn", lambda g: g < turn)):
        for ob in birch[sea]:
            for g in S.film:
                ob.hide_render = flag(g)
                ob.keyframe_insert("hide_render", frame=round(g) - S.start)
    ob = cap()
    ob.matrix_world = Matrix.Translation(PEG + Vector((0, -0.012, 0.012))) @ Matrix.Rotation(-1.30, 4, "X") @ Matrix.Translation((0, 0.088, -0.02))
    k = Kit()
    k.lathe([(0, 0), (0.0011, 0.001), (0.0030, 0.012), (0.0058, 0.020), (0.0058, 0.105), (0.0050, 0.110), (0, 0.110)], Q.col("pen_body", (0.62, 0.05, 0.03), rough=0.35, coat=0.5), n=18).lathe([(0.0061, 0.018), (0.0061, 0.040)], Q.col("pen_grip", (0.02, 0.02, 0.022), rough=0.7), n=18)
    pen = k.ob("pen")
    ang = lean.to_track_quat("Z", "Y").to_matrix().to_4x4()
    S.move(pen, lambda g: Matrix.Translation(Vector((0, -gone(g), 0)) + tip(g)) @ ang)
    warm((-0.7, -0.9, 1.9), (0.1, 0.5, 1.45), 12, (1.0, 0.86, 0.70), 0.6)


# ================================================================ phòng ngủ
def c05b(S):
    """Sáng ngày thứ hai: chuông reo, định đứng dậy, đùi không chịu, ngồi phịch lại, mắt tròn xoe."""
    a, two, end = S.f("C05", "peaks"), S.f("C05", "two"), S.f("C05", 1.0)
    up, top, sit = a + 6, a + 25, a + 37
    m0 = moves.sit_to_stand(0, 58, seat=0.50, at=(-1.02, 0.30, 0), sole=0.0, look=(0, -3, 1.2))
    clock = along([(a - 30, 12.0), (up, 16.0), (top - 2, 33.5), (top + 4, 34.0), (sit, 17.0), (sit + 20, 15.0)])
    shake = lambda g: ramp(g, top - 6, top) * (1 - ramp(g, sit - 5, sit)) * math.sin(g * 2.7)
    thump = lambda g: -0.022 * math.exp(-(g - sit + 2) / 5) * math.cos((g - sit + 2) * 0.7) if g > sit - 2 else 0.0
    m = moves.Move(m0["base"], {k: (lambda g, fn=fn: fn(clock(g))) for k, fn in m0["drive"].items()}, m0["root"])
    m = m.plus({"+pel": lambda g: (1.0, (0.004 * shake(g), 0, thump(g))), "+pelr": lambda g: (1.0, (1.5 * shake(g), 0, shake(g)))})
    S.person("ben", look=HOME, keys=[(0, {**moves.mood("calm", 1.0, smile=0.35, shut=0.15), "look": (0.4, -3, 1.2)}, 0), (top - 5, {**moves.mood("pain", 0.85), "look": (0, -0.9, 0.5)}, 5), (sit - 1, {**moves.mood("surprise", 1.0, jaw=0.5, tilt=0.4), "look": (0, -0.8, 0.45)}, 5), (sit + 14, {"look": (0.1, -3, 1.25)}, 7)], **m)
    del two, end
    if S.ghost:
        return
    places.bedroom(S, "morning")
    ph = Q.phone(True)
    S.move(ph.root, lambda g: Matrix.Translation((-0.52 + 0.004 * math.sin(g * 2.6), 0.46, 0.592)) @ Matrix.Rotation(0.5 + 0.05 * math.sin(g * 2.9), 4, "Z") @ Matrix.Rotation(-math.pi / 2, 4, "X"))
    warm((-0.2, -1.5, 1.7), (-1.0, 0.2, 1.05), 20, (1.0, 0.88, 0.74), 0.8)


def sleeper(S, open_at=None):
    """Đêm: ngủ ấm áp trong chăn bông phủ kín cả giường tới ngang ngực, đầu tựa gối; open_at = khung mở mắt, nhăn mặt."""
    bx_ben, by_ben, bz_ben = -0.95, 1.18, 0.530
    lie = {**moves.bases(0.0)["LIE"], "look": (0.45, 0.65, 2.2), "headr": (11, 0, 4)}
    put = Matrix.Translation((bx_ben, by_ben, bz_ben))
    keys = [(0, {"shut": 1.0, "jaw": 0.12, "smile": 0.15}, 0)]
    if open_at:
        keys += [(open_at, {"skew": 0.95, "shut": 0.10, "knit": 0.8, "grin": 0.55, "lift": 0.4, "smile": 0.0, "look": (0.45, -0.3, 2.4)}, 5)]
    S.person("ben", look={**HOME, "watch": None}, base=lie, keys=keys, root=lambda _g: put, drive=moves.idle("lying", 3, k=0.8))
    S.track("bed", lambda _g: Vector((bx_ben, by_ben, 0.65)))
    if S.ghost:
        return
    places.bedroom(S, "night")
    S.exposure -= 0.55                                                             # khuya thật: chỉ còn ánh trăng và chút đèn ngủ
    # gối ngủ êm nằm ngang đỡ dưới gáy Ben
    k_pil = Kit()
    k_pil.box((0.64, 0.40, 0.12), (bx_ben, 1.94, 0.575), linen("head_pillow", (0.70, 0.69, 0.65)), 0.055)
    k_pil.ob("head_pillow")
    # chăn bông phủ kín toàn giường (x: -2.36..-0.24, y: 0.04..1.60), gồ cao qua ngực/bụng/tay/chân (0% xuyên áo/quần hay lộ chăn gốc)
    xs, ys = np.linspace(-2.36, -0.24, 96), np.linspace(0.04, 1.60, 96)
    X, Y = np.meshgrid(xs, ys)
    dx, dy = X - bx_ben, Y - by_ben
    torso = 0.265 * np.exp(-((dx / 0.40) ** 2) - ((dy - 0.10) / 0.42) ** 2)
    legs = 0.215 * np.exp(-((dx / 0.36) ** 2) - ((dy + 0.48) / 0.48) ** 2)
    quilt = 0.012 * np.sin(X * 19 + Y * 9) + 0.016 * (fbm(X * 4.5, Y * 4.5, 12, 4) - 0.5)
    Z = 0.675 + np.maximum(torso, legs) + quilt
    # rủ mềm xuống ba mép nệm (trái, phải, chân giường) nằm ngoài hẳn mép chăn sẵn có bên dưới (-2.28..-0.32, y>=0.24)
    dl = np.clip((-2.24 - X) / 0.12, 0, 1)
    dr = np.clip((X + 0.36) / 0.12, 0, 1)
    df = np.clip((0.18 - Y) / 0.14, 0, 1)
    drape = np.maximum(np.maximum(dl, dr), df) ** 1.4
    Z = Z * (1 - drape) + 0.22 * drape
    # bo nhẹ ngay mép gập cổ (y = 1.60) để không dựng tường cứng che mặt
    edge_y = np.clip((Y - 1.50) / 0.10, 0, 1)
    Z = Z - 0.055 * (edge_y ** 2)
    k = Kit()
    k.grid(np.stack([X, Y, Z], 2), linen("night_duvet", (0.36, 0.43, 0.54)))
    ob = k.ob("nightduvet")
    ob.modifiers.new("t", "SOLIDIFY").thickness = 0.036
    # nếp ga trắng gập ngược mép chăn ngang dưới cằm/xương quai xanh (y: 1.48..1.60)
    yc = np.linspace(1.48, 1.60, 16)
    Xc, Yc = np.meshgrid(xs, yc)
    dxc, dyc = Xc - bx_ben, Yc - by_ben
    tc = 0.265 * np.exp(-((dxc / 0.40) ** 2) - ((dyc - 0.10) / 0.42) ** 2)
    qc = 0.012 * np.sin(Xc * 19 + Yc * 9) + 0.014 * (fbm(Xc * 4.5, Yc * 4.5, 12, 4) - 0.5)
    eyc = np.clip((Yc - 1.50) / 0.10, 0, 1)
    Zc = 0.678 + tc + qc - 0.055 * (eyc ** 2) + 0.016 * np.sin(np.clip((Yc - 1.48) / 0.12, 0, 1) * math.pi)
    dlc = np.clip((-2.24 - Xc) / 0.12, 0, 1)
    drc = np.clip((Xc + 0.36) / 0.12, 0, 1)
    drapec = np.maximum(dlc, drc) ** 1.4
    Zc = Zc * (1 - drapec) + 0.25 * drapec
    kc = Kit()
    kc.grid(np.stack([Xc, Yc, Zc], 2), linen("duvet_cuff", (0.76, 0.75, 0.71)))
    cuff = kc.ob("duvet_cuff")
    cuff.modifiers.new("t", "SOLIDIFY").thickness = 0.022
    warm((0.6, 0.4, 2.0), (-1.0, 1.6, 0.7), 5.0, (0.50, 0.64, 1.0), 0.9)
    warm((-0.35, 1.2, 1.45), (-1.0, 1.75, 0.70), 1.6, (1.0, 0.74, 0.50), 0.4)


def c13n(S):
    sleeper(S)


def c13f(S):
    sleeper(S, S.f("C13", "touchy") + 5)


STAGES = {"c01s": c01s, "c06": c06, "c07s": c07s, "c08s": c08s, "c05h": c05h, "c07h": c07h, "c05b": c05b, "c13n": c13n, "c13f": c13f}
