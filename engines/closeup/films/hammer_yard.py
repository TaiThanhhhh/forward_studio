"""D-057 — phim "búa và lông vũ", sân sau nhà Nora: thả thử, nhặt búa, sức kéo, hai xe cút kít, thổi lông vũ (C04–C07, C09, C12, C13)."""
import math

import bpy
import moves
import props as Q
import rig as R
from hammer_kit import (
    FPS,
    HAFT,
    HERE,
    NORA,
    QUILL,
    TAU,
    WALT,
    G,
    belt,
    bend,
    clone,
    dent,
    drop_hammer,
    evening,
    fist,
    flatten,
    flutter,
    st,
    threads,
    tool,
    turn,
    walt_sits,
)
from mathutils import Matrix, Vector
from moves_core import _pose
from props import Kit, col, grain

STEP = moves.place((-2.70, 0.60, 0.178), 90, 0.95)                                  # Nora đứng bậc gỗ đầu tiên, mặt ra vườn (+x)
LAWN = moves.place((-2.38, 0.60, 0.0), 90, 0.95)                                    # chỗ dưới chân bậc
BESIDE = ((-2.42, 1.62, 0), 52)                                                     # thùng gỗ của Walt


def yard_try(S):
    f0, lose = S.f("C04", "home") + 3, S.f("C04", "loses")
    m = moves.drop(f0, z=1.32, gap=0.27, reach=0.42, at=STEP.translation, yaw=90, size=0.95, face="joy")
    squat = moves.Move({**_pose((0.02, 0.175, 0.60), (32, 0, 1), (16, 0, 0), (9, 0, 0), feet={"R": (-0.085, 0.01, 6, 0), "L": (0.125, -0.055, -20, 0)}, splay=(10, 16), look=(0.24, -0.62, 0.1)), "onR": 1.0, "onL": 1.0}, {}, lambda _g: STEP)
    m = moves.blend(m, squat, S.f("C04", "feather") + 2, lose + 12)                # cúi xuống theo lông vũ, hai tay chống gối
    S.person("nora", look=NORA, keys=[(S.f("C04", 0.0), moves.mood("joy", 0.8), 0), (S.f("C04", "at"), {"brow": 0.6}, 6), (lose - 3, moves.mood("doubt", 0.9, sad=0.45), 14)], **m)
    nod = S.f("C04", "try")
    walt_sits(S, *BESIDE, look=(-2.6, 0.6, 1.6), keys=[(nod - 4, {"headr": (12, 0, 0)}, 6), (nod + 5, {"headr": (0, 0, 0)}, 8), (f0 + 2, {"look": (-2.1, 0.5, 0.1), **moves.mood("surprise", 0.45)}, 8), (lose - 8, {"look": (-2.2, 0.8, 0.6)}, 10), (lose, moves.mood("joy", 0.8), 14)])
    ham = drop_hammer(S, "nora", f0, 0.045, spin=0.10)
    start = fist(S, "nora", "L", f0) @ QUILL
    fea = flutter(start, f0, 0.075, v=0.68, swing=0.15, side=(0.8, 0.6))
    held = lambda g: fist(S, "nora", "L", g) @ QUILL if g <= f0 else fea(g)  # noqa: E731
    S.track("feather", lambda g: held(g).translation)
    S.track("sink", lambda g: Vector((start.translation.x, start.translation.y, held(g).translation.z)))      # máy chỉ hạ theo lông vũ, không lắc theo nhịp chao
    S.track("hammer", lambda g: ham(g).translation)
    if S.ghost:
        return
    evening(S, face=((-0.4, 0.9, 0.55), (-2.5, 0.6, 1.4)))
    belt(S, "nora")
    S.move(tool().root, ham)
    S.move(Q.feather().root, held)
    at = ham(ham.hit).translation
    flatten(S, (at.x, at.y, 0.012), ham.hit)


LIES = LAWN @ Vector((-0.24, -0.55, 0.045))                                         # chỗ búa nằm
SETTLED = LAWN @ Vector((0.24, -0.60, 0.075))                                       # chỗ lông vũ đậu


def yard_pick(S):
    """Tay Nora nhấc búa khỏi vết lõm trong cỏ; lông vũ còn rung trên ngọn cỏ."""
    grab = S.f("C05", "guess") - 6
    rest = Matrix.Translation(LIES) @ turn(0.06, 0, math.pi / 2 + 0.12) @ HAFT
    lift = LAWN @ Vector((-0.20, -0.44, 0.62))
    over = LIES + Vector((0, 0, 0.26))

    def goal(g):
        a, b = st((g - grab + 13) / 12), st((g - grab - 2) / 24)
        return over.lerp(LIES, a).lerp(lift, b)
    pose = _pose((0, 0.19, 0.37), (54, 0, 4), (16, 0, 2), (10, 0, 0), feet={"R": (-0.15, 0.03, -4, 16), "L": (0.15, 0.06, 4, 16)}, splay=(17, 17), look=(-0.24, -0.6, 0.0))
    m = moves.stand("relaxed", seed=3, at=LAWN.translation, yaw=90, size=0.95, pose=pose, look=pose["look"]).but("R", **moves.hand_on(goal, "R", had=(0.10, -0.72, -0.62), hap=(0.10, 0.60, -0.76), root=lambda _g: LAWN, curl=lambda g: 0.30 + 0.62 * st((g - grab + 4) / 6)))
    S.person("nora", look=NORA, keys=[(0, {"onL": 1.0, **moves.mood("doubt", 0.6)}, 0)], **m)
    walt_sits(S, *BESIDE, look=(-2.0, 0.5, 0.3), keys=[(0, moves.mood("joy", 0.5), 0)])
    S.track("feather", lambda g: SETTLED)
    S.track("hammer", lambda g: goal(g) if g > grab else LIES)
    if S.ghost:
        return
    evening(S, face=((-0.6, 0.9, 0.6), (-2.2, 0.6, 0.5)))
    belt(S, "nora")
    keep = fist(S, "nora", "R", grab).inverted() @ rest
    S.move(tool().root, lambda g: rest if g <= grab else fist(S, "nora", "R", g) @ keep)
    S.move(Q.feather().root, lambda g: Matrix.Translation(SETTLED) @ turn(0.16 + 0.05 * math.sin(g * 0.31), -0.10 + 0.04 * math.sin(g * 0.22 + 1), 1.1))
    dent(LIES - Vector((0, 0, 0.028)), 0.085)


def yard_heft(S):
    """Nora cân búa trong lòng bàn tay, nhìn lông vũ, nhún vai "thì rõ rồi còn gì"."""
    a, b, c = S.f("C05", "heavy"), S.f("C05", "things"), S.f("C05", "fall")

    def goal(g):
        z = 0.0
        for f0, k in ((a, 0.075), (b + 3, 0.055)):
            t = (g - f0) / FPS
            z += k * math.sin(math.pi * min(1.0, max(0.0, t / 0.30))) - 0.35 * k * math.exp(-max(0.0, t - 0.30) * 9) * math.sin(max(0.0, t - 0.30) * 17)
        return LAWN @ Vector((-0.20, -0.36, 1.10 + z))
    w = lambda g: moves.st5((g - c + 4) / 12)  # noqa: E731
    m = moves.stand("curious", seed=3, at=LAWN.translation, yaw=90, size=0.95, look=(-0.2, -0.7, 1.0)).but("R", **moves.hand_on(goal, "R", had=(-0.30, -0.92, 0.05), hap=(0.15, 0.1, 0.97), root=lambda _g: LAWN, curl=0.80))
    m = m.but("L", **moves.hand_on(lambda _g: LAWN @ Vector((0.40, -0.26, 1.14)), "L", had=(0.62, -0.74, 0.15), hap=(-0.15, 0.05, 1.0), root=lambda _g: LAWN, curl=0.16, w=w))
    S.person("nora", look=NORA, keys=[(S.f("C05", 0), moves.mood("focus", 0.5), 0), (b, {"look": (0.35, -0.9, 0.05)}, 9), (b + 4, moves.mood("curious", 0.8), 9),
                                      (c, {"look": (0.9, -2.6, 1.45), "headr": (0, 0, 7), **moves.mood("doubt", 0.6, brow=0.85, smile=0.35, knit=0.0)}, 11)], **m)
    walt_sits(S, *BESIDE, look=(-2.38, 0.6, 1.5), keys=[(0, moves.mood("joy", 0.6), 0)])
    if S.ghost:
        return
    evening(S, face=((-0.5, -0.3, 1.1), (-2.4, 0.6, 1.45)))
    belt(S, "nora")
    S.move(tool().root, lambda g: fist(S, "nora", "R", g) @ Matrix.Translation((-0.10, 0, 0)) @ HAFT)


FACE_UP = Matrix.Rotation(-math.pi / 2, 4, "Z")


def yard_pull(S):
    """Hai tay dang: búa trong lòng tay phải, lông vũ trong lòng tay trái. Sợi sáng kéo xuống đất: một bó và một sợi."""
    pull, hard = S.f("C06", "pull"), S.f("C06", "harder")

    def sink(g):
        t = (g - hard) / FPS
        return 0.0 if t < 0 else 0.085 * (1 - math.exp(-t * 7) * math.cos(t * 13)) + 0.006 * math.sin(t * 21) * math.exp(-t * 0.6)
    goal = lambda g: Vector((-0.56, -0.24, 1.25 - 0.014 * st((g - pull) / 8) - sink(g)))  # noqa: E731
    left = lambda g: Vector((0.55, -0.24, 1.27 + 0.006 * math.sin(g / FPS * 1.7)))  # noqa: E731
    root = lambda _g: HERE  # noqa: E731
    m = moves.stand("curious", seed=6, size=0.95, look=(0.9, -1.0, 1.25)).but("R", **moves.hand_on(goal, "R", had=(-0.55, -0.83, 0.02), hap=(-0.05, 0.05, 1.0), root=root, curl=0.62))
    m = m.but("L", **moves.hand_on(left, "L", had=(0.62, -0.78, 0.02), hap=(0.05, 0.05, 1.0), root=root, curl=0.18))
    S.person("nora", look=NORA, keys=[(S.f("C06", 0), {"look": (0.8, -0.9, 1.2), **moves.mood("curious", 0.8)}, 0), (S.f("C06", "hammer"), {"look": (-0.9, -0.8, 1.15), "brow": 0.7}, 9),
                                      (hard, {**moves.mood("strain", 0.75), "ch": (3, 0, 8), "sp": (2, 0, 3), "headr": (0, 0, -5)}, 7), (hard + 24, moves.mood("focus", 0.9), 14)], **m)
    ham = lambda g: fist(S, "nora", "R", g) @ HAFT @ FACE_UP @ Matrix.Translation((0, 0, -0.03))  # noqa: E731
    fea = lambda g: fist(S, "nora", "L", g) @ turn(0, 0, 0.5) @ Matrix.Translation((0.01, 0, 0.0))  # noqa: E731
    S.track("hammer", lambda g: ham(g).translation)
    S.track("feather", lambda g: fea(g).translation)
    S.track("steel", lambda g: ham(g) @ Vector((-0.079, 0.004, 0.214)))
    if S.ghost:
        return
    evening(S, sun=(112, 23), face=((0.6, -2.0, 1.0), (0, 0, 1.5)))
    belt(S, "nora")
    S.move(tool().root, ham)
    S.move(Q.feather().root, fea)
    rnd, grow = R.rng(4), lambda g: st((g - pull) / 13) * (1 - st((g - S.f("C07", 0) + 2) / 8))
    spots = [Vector((rnd.uniform(-0.055, 0.075), rnd.uniform(-0.024, 0.024), 0.215 + rnd.uniform(-0.02, 0.02))) for _ in range(20)] + [Vector((rnd.uniform(-0.008, 0.008), 0, rnd.uniform(-0.24, 0.16))) for _ in range(12)]
    threads(S, "steel", [lambda g, p=p: Vector((*(ham(g) @ p).xy, ham(g).translation.z - 0.012)) for p in spots], lambda g: ham(g).translation.z - 0.02, grow, r=0.0015, power=3.2)
    threads(S, "down", [lambda g: fea(g).translation], lambda g: fea(g).translation.z - 0.02, grow, r=0.0013, power=3.2)


def rounded(pts, z, r=0.07, grow=0.0, mid=(0, 0.13)):
    """Vòng bốn góc bo tròn."""
    out, c = [], Vector((*mid, 0))
    for i, (x, y) in enumerate(pts):
        p = Vector((x, y, 0))
        u, v = ((Vector((*pts[(i + d) % 4], 0)) - p).normalized() * r for d in (-1, 1))
        for t in (0, 0.25, 0.5, 0.75, 1):
            q = p + u * (1 - t) ** 2 + v * t ** 2
            q += (q - c).normalized() * grow
            out.append((q.x, q.y, z))
    return [*out, out[0]]


def barrow(name, color, load=False):
    """Xe cút kít hiện đại: khay thép dập, khung ống vòng kín làm tay đẩy, bánh hơi có gân. Gốc: dưới trục bánh, trên mặt đất; tay đẩy ở +y."""
    steel, tub, rub, hub = col(f"tray_{name}", color, rough=0.35, coat=0.5), col("barrow_tube", (0.045, 0.047, 0.050), rough=0.4, metal=0.6), col("barrow_tyre", (0.022, 0.022, 0.023), rough=0.85), col("barrow_hub", (0.55, 0.50, 0.08), rough=0.4)
    hold, k = col("barrow_grip", (0.02, 0.02, 0.02), rough=0.75), Kit()
    rim, base = [(-0.31, -0.20), (0.31, -0.20), (0.36, 0.42), (-0.36, 0.42)], [(-0.17, 0.06), (0.17, 0.06), (0.24, 0.34), (-0.24, 0.34)]
    k.grid([[(0, 0.2, 0.336)] * 21, *(rounded(p, z, grow=q) for p, z, q in ((base, 0.336, -0.02), (base, 0.345, 0), (rim, 0.60, 0), (rim, 0.612, 0.010), (rim, 0.600, 0.017), (rim, 0.594, 0.008), (base, 0.333, 0.004), (base, 0.325, -0.02))), [(0, 0.2, 0.325)] * 21], steel)
    k.tube([(-0.055, -0.02, 0.20), (-0.10, 0.02, 0.27), (-0.22, 0.34, 0.31), (-0.27, 0.72, 0.60), (-0.27, 0.98, 0.72), (-0.20, 1.055, 0.735), (0.20, 1.055, 0.735), (0.27, 0.98, 0.72), (0.27, 0.72, 0.60), (0.22, 0.34, 0.31), (0.10, 0.02, 0.27), (0.055, -0.02, 0.20)], 0.0165, tub, n=12, res=6)
    k.tube([(-0.15, 1.055, 0.735), (0.15, 1.055, 0.735)], 0.0215, hold, n=12)
    for s in (-1, 1):
        k.tube([(s * 0.23, 0.42, 0.33), (s * 0.24, 0.62, 0.20), (s * 0.24, 0.66, 0.16), (s * 0.24, 0.50, 0.15), (s * 0.22, 0.32, 0.31)], 0.013, tub, n=9, res=4)
        k.tube([(s * 0.056, 0.0, 0.20), (s * 0.13, -0.17, 0.33), (s * 0.13, -0.19, 0.50)], 0.011, tub, n=8, res=3)
        k.tube([(s * 0.27, 0.80, 0.638), (s * 0.27, 0.95, 0.708)], 0.0205, hold, n=12)
        for y in (0.11, 0.30):
            k.lathe([(0.009, 0), (0.008, 0.005), (0, 0.006)], tub, (s * 0.13, y, 0.337), n=6)
    if load:                                                                       # gạch cũ xếp lộn xộn
        rnd = R.rng(4)
        br = [grain(f"brick{i}", tuple(c * 0.55 for c in q), q, scale=40, bump=0.5, dist=0.002, rough=0.92) for i, q in enumerate(((0.42, 0.13, 0.065), (0.36, 0.105, 0.055), (0.47, 0.18, 0.09)))]
        jig = lambda a: rnd.uniform(-a, a)  # noqa: E731
        for z, n in enumerate((3, 3, 3, 2)):
            for i in range(n):
                for j in range(n):
                    k.box((0.100, 0.205, 0.063), ((i - (n - 1) / 2) * 0.112 + jig(0.008), 0.13 + (j - (n - 1) / 2) * 0.215 * (0.8 if z == 0 else 1), 0.375 + 0.067 * z), rnd.choice(br), 0.004, (jig(0.03), jig(0.03), jig(0.10)))
        k.box((0.100, 0.205, 0.063), (0.10, 0.28, 0.645), br[0], 0.004, (0.25, 0.1, 0.7)).box((0.100, 0.205, 0.063), (-0.08, 0.04, 0.66), br[2], 0.004, (0.05, -0.2, -0.4))
    root = Q.empty(f"barrow_{name}")
    k.ob(f"barrow_{name}_body", root)
    w = Kit().lathe([(0.115, -0.045), (0.165, -0.050), (0.190, -0.036), (0.199, -0.015), (0.199, 0.015), (0.190, 0.036), (0.165, 0.050), (0.115, 0.045), (0.115, -0.045)], rub, axis="X", n=48)
    w.lathe([(0, -0.052), (0.030, -0.052), (0.034, -0.030), (0.112, -0.034), (0.120, -0.046), (0.120, 0.046), (0.112, 0.034), (0.034, 0.030), (0.030, 0.052), (0, 0.052)], hub, axis="X", n=40)
    for i in range(30):
        for s in (-1, 1):
            a = TAU * i / 30 + s * 0.05
            w.box((0.036, 0.016, 0.010), (s * 0.020, 0.198 * math.cos(a), 0.198 * math.sin(a)), rub, 0.002, (a + math.pi / 2, 0, 0))
    for i in range(5):
        a = TAU * i / 5
        w.lathe([(0.013, 0.031), (0.013, 0.036), (0, 0.036)], tub, mx=Matrix.Translation((0, 0.075 * math.cos(a), 0.075 * math.sin(a))) @ Matrix.Rotation(math.pi / 2, 4, "Y"), n=12)
    wheel = w.ob(f"barrow_{name}_wheel", root, (0, 0, 0.20))
    wheel.rotation_mode = "XYZ"
    return root, wheel


BED = 0.085                                                                        # mặt sỏi cao hơn sân


def gravel(x=1.12, y0=-5.2, y1=4.6):
    """Lối sỏi có nẹp gỗ."""
    rnd, edge, k = R.rng(12), grain("edging", (0.16, 0.10, 0.055), (0.34, 0.23, 0.13), scale=6, axis=(8, 0.6, 8), bump=0.4, dist=0.002, rough=0.85), Kit()
    k.box((2 * x, y1 - y0, 0.07), (0, (y0 + y1) / 2, BED - 0.045), grain("gravel_bed", (0.17, 0.155, 0.135), (0.33, 0.30, 0.26), scale=60, bump=1.0, dist=0.01, rough=0.95))
    for s in (-1, 1):
        k.box((0.045, y1 - y0, 0.13), (s * (x + 0.02), (y0 + y1) / 2, 0.055), edge, 0.006)
    k.ob("gravel_bed")
    for i, c in enumerate(((0.30, 0.275, 0.24), (0.42, 0.39, 0.34), (0.22, 0.21, 0.20), (0.36, 0.28, 0.20))):
        one = R.dots(f"pebble{i}", [((0, 0, 0), 0.010)], col(f"pebble{i}", c, rough=0.85), 2).data
        bpy.data.objects.remove(bpy.data.objects[f"pebble{i}"])
        for q in range(3):
            clone(None, f"pebbles{i}{q}", [(rnd.uniform(-x, x), rnd.uniform(y0, y1), BED - 0.007 + rnd.uniform(0, 0.006)) for _ in range(2600)], one)
            bpy.data.objects[f"pebbles{i}{q}_one"].scale = (0.7 + 0.45 * q, 0.6 + 0.35 * q, 0.5 + 0.2 * q)


def barrows(S):
    """Xe gạch nặng và xe không: người rướn, người đẩy một tay, hai bánh vẫn lăn cùng nhịp."""
    go, press, v = S.f("C09", "but"), S.f("C09", "pull"), 0.36
    xs, y0 = (-0.52, 0.55), 0.35                                                   # Nora bên trái khung, Walt bên phải
    grit = lambda g: (0.004 * math.sin(g * 1.31) + 0.003 * math.sin(g * 2.23 + 1)) * (g > go)  # noqa: E731
    n = moves.walk(v, frm=(xs[0], y0 + 1.50, BED), yaw=0, start=go, arms="hold", effort=1.0, look=(0, -3, 0.9))
    w = moves.walk(v, frm=(xs[1], y0 + 1.42, BED), yaw=0, start=go + 1, look=(0.6, -3, 1.2))
    dist = lambda g: max(0.0, n.dist(g))  # noqa: E731
    sag = lambda g: 0.032 * st((g - press + 5) / 7)  # noqa: E731
    lift = lambda g: 0.10 * st((g - go + 10) / 10)  # noqa: E731 — nhấc càng: xe xoay quanh bánh
    heavy = lambda g: Matrix.Translation((xs[0], y0 - dist(g), BED - 0.004 - sag(g) + 0.5 * grit(g))) @ turn(-lift(g) * -1 + 0.4 * grit(g), 0.012 * math.sin(g * 0.21) * (g > go), 0)  # noqa: E731
    light = lambda g: Matrix.Translation((xs[1], y0 - dist(g), BED - 0.004 + abs(grit(g + 9)))) @ turn(lift(g), 0, 0)  # noqa: E731
    push = lambda g: st((g - go + 12) / 14)  # noqa: E731
    n = n.plus({"+pelr": lambda g: (1.0, (20 * push(g), 0, 1.5 * math.sin(g * 0.18))), "+sp": lambda g: (1.0, (7 * push(g), 0, 0)), "+pel": lambda g: (1.0, (0, 0.10 * push(g), -0.075 * push(g)))})
    for q, s in (("R", -1), ("L", 1)):
        n = n.but(q, **moves.hand_on(lambda g, s=s: heavy(g) @ Vector((s * 0.27, 0.90, 0.684)), q, had=(s * -0.12, -0.70, -0.70), hap=(-s * 0.92, -0.10, -0.25), root=n["root"], body=n.pose, curl=0.95, out=0.5))
    w = w.but("R", **moves.hand_on(lambda g: light(g) @ Vector((-0.05, 1.055, 0.735)), "R", had=(0.25, -0.90, -0.40), hap=(0, -0.35, -0.93), root=w["root"], body=w.pose, curl=0.85))
    S.person("nora", look=NORA, keys=[(0, moves.mood("focus", 0.5), 0), (go - 6, moves.mood("strain", 0.95), 12), (S.f("C09", "and"), {"look": (1.4, -1.0, 1.45), **moves.mood("curious", 0.7)}, 12)], **n)
    S.person("walt", look=WALT, keys=[(0, moves.mood("calm", smile=0.4), 0), (S.f("C09", "more", 2), {**moves.mood("joy", 0.7), "look": (-1.4, -1.2, 1.4)}, 12)], **w)
    S.track("wheel", lambda g: heavy(g) @ Vector((0, 0, 0.20)))
    S.track("mid", lambda g: Vector((0.02, y0 - dist(g), 0.30)))
    S.track("pair", lambda g: Vector((0.0, y0 + 0.9 - dist(g), 1.05)))
    if S.ghost:
        return
    evening(S, sun=(98, 24), face=((0.3, -3.4, 1.0), (0, 1.2, 1.3)))
    gravel()
    belt(S, "nora")
    for name, c, mx in (("nora", (0.02, 0.13, 0.075), heavy), ("walt", (0.36, 0.045, 0.018), light)):
        root, wheel = barrow(name, c, name == "nora")
        S.move(root, mx)
        S.value(wheel, "rotation_euler", lambda g: dist(g) / 0.20, 0)
    dug = grain("rut", (0.10, 0.085, 0.07), (0.21, 0.185, 0.155), scale=70, bump=1.0, dist=0.008, rough=0.95)
    rut = Kit().grid([[(x * 0.085, y, 0.004 + 0.018 * math.exp(-((abs(x) - 0.95) / 0.22) ** 2)) for x in [i / 8 - 1.5 for i in range(25)]] for y in (0, 0.5, 1.0, 1.5, 2.0)], dug).ob("rut")   # rãnh bánh nặng để lại
    S.move(rut, lambda g: Matrix.Translation((xs[0], y0 - dist(g) - 0.07, BED)) @ Matrix.Diagonal((1, (dist(g) + 0.14) / 2.0, max(0.02, sag(g) / 0.032), 1)), scale=True)
    rnd = R.rng(31)
    for i in range(26):                                                            # sỏi bật ra khi bánh nặng ép xuống
        x, y, up, f0 = rnd.uniform(-0.12, 0.12), rnd.uniform(-0.17, -0.02), rnd.uniform(0.5, 1.2), press - 3 + i % 5
        ob = R.dots(f"kick{i}", [((0, 0, 0), rnd.uniform(0.005, 0.009))], Q.mats_get("pebble1"))
        S.move(ob, lambda g, x=x, y=y, up=up, f0=f0: (lambda t: Vector((xs[0] + x + 5 * x * t, y0 + y - 0.3 * t, BED + max(0.0, up * t - 0.5 * G * t * t))))(min(2 * up / G, max(0.0, (g - f0) / FPS))))


def prone(at=(0, 0.62, 0.0)):
    """Nằm sấp trên cỏ, chống cằm bằng hai nắm tay, một cẳng chân giơ lên đung đưa."""
    s = _pose((0, 0.0, 0.93), (0, 0, 0), (-15, 0, 0), (-19, 0, 0), feet={"R": (-0.12, 0.06, 6, 40), "L": (0.12, 0.06, -6, 40)}, splay=(6, 6), look=(0, -0.7, 2.6))
    s = moves.turned(s, 82, pivot=(0, 0, 0.93), to=(at[0], at[1], at[2] + 0.135))
    s |= {"haR": (-0.062, at[1] - 0.640, 0.235), "haL": (0.062, at[1] - 0.640, 0.235), "hadR": (0.25, -0.12, 1.0), "hadL": (-0.25, -0.12, 1.0), "hapR": (0.35, 0.95, 0.05), "hapL": (-0.35, 0.95, 0.05), "polR": (-0.35, -0.75, -0.55), "polL": (0.35, -0.75, -0.55), "curlR": 0.9, "curlL": 0.9}
    s |= {"ftL": (0.13, at[1] + 0.62, 0.47), "ftrL": (168, 0, 0)}
    return s


def yard_blow(S):
    """Nora thổi: lông vũ bật lên, búa nằm im. Walt phía sau chỉ vào má mình: không khí!"""
    puff = S.f("C12", "why") + 3
    m = moves.stand("curious", seed=9, pose=prone(), size=0.95).plus({"+ftL": lambda g: (1.0, (0, 0.05 * math.sin(g / FPS * 2.6), 0.02 * math.sin(g / FPS * 2.6)))})
    home = Vector((0.045, -0.36, 0.085))

    def fly(g):
        t = max(0.0, (g - puff) / FPS)
        up = 0.30 * (1 - math.exp(-t / 0.13)) - 0.20 * max(0.0, t - 0.35) * st((t - 0.35) / 0.5)
        go = 0.26 * (1 - math.exp(-t / 0.22))
        side = 0.10 * math.sin(t * 5.2) * st(t / 0.4)
        k = st(t / 0.15)
        return Matrix.Translation(home + Vector((0.06 * k + side, -go * 0.55, up))) @ turn(-0.5 * k * math.cos(t * 6) + 0.15, 0.55 * k * math.cos(t * 5.2), 0.35 + 1.3 * go * 2)
    S.track("feather", lambda g: fly(g).translation)
    S.person("nora", look=NORA, keys=[(S.f("C12", 0), {"look": tuple(home + Vector((0, -0.05, 0.0))), **moves.mood("doubt", 0.7)}, 0), (puff - 9, {"brow": 0.6, "jaw": 0.12}, 6), (puff - 2, {"jaw": 0.22, "squint": 0.55, "knit": 0.35, "smile": -0.35, "brow": 0.0}, 4),
                                      (puff + 9, {"look": (0.12, -0.6, 0.42), "brow": 0.70, "smile": 0.20, "jaw": 0.0, "squint": 0.0, "knit": 0.0, "skew": 0.0}, 8), (S.f("C12", "lose"), {"brow": 0.45, "smile": 0.35, "jaw": 0.0, "look": (0.05, -1.4, 0.42)}, 10)], **m)
    walt_sits(S, (0.62, 2.05, 0), -12, look=(0.0, 0.0, 0.2), mug=False, act=lambda w: moves.gesture(w, "face", puff + 4, 60, "R"), keys=[(puff + 2, moves.mood("joy", 0.8, brow=0.9), 10)])
    if S.ghost:
        return
    evening(S, sun=(112, 23), face=((-0.5, -1.7, 0.5), (0, -0.1, 0.35)), power=22)
    S.move(Q.feather().root, fly)
    ham = tool().root
    ham.matrix_world = Matrix.Translation((-0.26, -0.30, 0.055)) @ turn(0.05, 0, 0.35) @ HAFT


def sail(S):
    """Nora cầm cuống lông vũ dựng đứng trước mắt; một hơi gió làm cả phiến phồng lên như cánh buồm."""
    w = S.f("C13", "a", 1)
    m = moves.stand("curious", seed=4, size=0.95, look=(0.02, -0.4, 1.42))
    hold = Vector((-0.02, -0.40, 1.27))
    m = m.but("R", **moves.hand_on(lambda g: hold + Vector((0, 0, 0.003 * math.sin(g / FPS * 2))), "R", had=(0.55, -0.35, 0.76), hap=(0.72, 0.55, -0.35), root=lambda _g: HERE, body=m.pose, curl=0.72))
    S.person("nora", look=NORA, keys=[(0, moves.mood("curious", 0.9, squint=0.3), 0), (w, moves.mood("surprise", 0.35, smile=0.45), 10)], **m)
    gust = lambda g: st((g - w + 4) / 14) * (1 + 0.25 * math.sin(g / FPS * 7) + 0.10 * math.sin(g / FPS * 13))  # noqa: E731
    base = lambda g: Matrix.Translation(hold + Vector((0.012, -0.022, 0.105))) @ turn(0.10 + 0.10 * gust(g), 0, 0) @ turn(0, -math.pi / 2 + 0.12) @ turn(math.pi / 2 - 0.25)  # noqa: E731
    S.track("feather", lambda g: base(g).translation)
    if S.ghost:
        return
    evening(S, sun=(112, 23), face=((-0.7, -1.7, 1.2), (0, -0.2, 1.45)), power=20)
    f = Q.feather(length=0.22)
    bend(S, f.body, lambda g: 10 + 46 * gust(g))
    S.move(f.root, base)
