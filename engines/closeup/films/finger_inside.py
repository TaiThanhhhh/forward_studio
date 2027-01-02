"""Bên trong bàn tay phải của phim `finger`: xương, cơ, gân thật (BodyParts3D) phóng 10 lần, tay úp trên bàn gỗ, da trong. C05 → C10.

1 đơn vị cảnh = 10 cm. x = về phía ngón cái, y = về phía khuỷu (ngón tay chỉ −y, như người ngồi), z = lên khỏi mu bàn tay. Gốc ở hàng khớp gốc ngón."""
import math

import anatomy as A
import beats
import body_kit as BK
import elbow_inside as EI
import figure as F
import finger_kit as K
import inner
import numpy as np
import props as Q
import rig as R
from mathutils import Vector

ORG = np.array([-0.2568, -0.1363, 0.7266])
AX = np.stack([np.array(q) / np.linalg.norm(q) for q in ((-0.994, 0.111, 0.021), (0.043, 0.197, 0.979))])
TURN = np.stack([AX[0], AX[1], np.cross(AX[0], AX[1])])
NAMES = {1: "index", 2: "middle", 3: "ring", 4: "little"}
META = {1: "second", 2: "third", 3: "fourth", 4: "fifth"}
TABLE = -0.235                                                                     # mặt bàn nằm dưới lòng bàn tay
AXES = {}                                                                          # ngón → (khớp gốc, khớp giữa, khớp đầu) trong cảnh


def scene(p):
    return (np.asarray(p, float) - ORG) @ TURN.T * 10


def bring(name, parts, mat, *, sub=0, test=None, limit=None):
    have = [n for n in parts if n in A._table()]
    ob = A.weld(A.load(have, mat, name=Q.tagged(name)), 0.0002)
    if test:
        A.keep(ob, test)
    if limit:
        inner.light(ob, limit)
    if sub:
        R.subdivide(ob, sub)
    co = scene(inner.co_of(ob))
    ob.data.vertices.foreach_set("co", co.ravel())
    ob.data.update()
    return ob, co


def joints(rows):
    """Tim ba khớp của mỗi ngón, đo từ đầu các đốt xương. rows = {ngón: [đỉnh đốt gần, giữa, xa]}."""
    for k, segs in rows.items():
        AXES[k] = [s[s[:, 1] > np.percentile(s[:, 1], 88)].mean(0) for s in segs]


def finger_of(co):
    """Mỗi đỉnh thuộc ngón nào: gần trục ngón nào nhất (chỉ tính phía trước khớp gốc)."""
    d = []
    for k in (1, 2, 3, 4):
        a = np.array([*AXES[k], AXES[k][2] + (AXES[k][2] - AXES[k][1]) * 1.1])
        best = np.full(len(co), 9.0)
        for p, q in zip(a[:-1], a[1:], strict=True):
            t = np.clip(((co - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)[:, None]
            best = np.minimum(best, np.linalg.norm(co - p - (q - p) * t, axis=1))
        d.append(best)
    return np.argmin(np.stack(d), 0) + 1


def bend(co, k, deg, *, own=None, band=0.10):
    """Gập ngón k: deg = (gốc, giữa, đầu), dương = gập xuống lòng bàn tay. Xoay lần lượt từ đầu ngón về gốc, chuyển mềm ở mỗi khớp."""
    out = co.copy()
    mine = (finger_of(co) == k if own is None else np.asarray(own, bool)) & (co[:, 1] < AXES[k][0][1] + band)
    for j in (2, 1, 0):
        c = AXES[k][j]
        way = AXES[k][min(j + 1, 2)] - c if j < 2 else AXES[k][2] - AXES[k][1]
        way = way / np.linalg.norm(way)
        w = BK.sm(((co - c) @ way + band * 0.6) / band) * mine
        a = np.radians(deg[j]) * w
        y, z = out[:, 1] - c[1], out[:, 2] - c[2]
        ca, sa = np.cos(a), np.sin(a)                                               # quay quanh trục x: đầu ngón (−y) đi xuống (−z)
        out[:, 1], out[:, 2] = np.where(w > 0, c[1] + y * ca - z * sa, out[:, 1]), np.where(w > 0, c[2] + y * sa + z * ca, out[:, 2])
    return out


def slid(co, k, pull, own=None):
    """Gân ngón k trượt dọc mu bàn tay (pull > 0 = bị kéo về phía đầu ngón, đơn vị cảnh)."""
    out = co.copy()
    mine = np.abs(co[:, 0] - lane(k, co[:, 1])) < 0.055 if own is None else own
    w = BK.sm((co[:, 1] + 0.05) / 0.10) * BK.sm((1.45 - co[:, 1]) / 0.5) * mine
    out[:, 1] -= pull * w
    return out


LANE = {1: ((0.0, 0.299), (0.2, 0.259), (0.4, 0.213), (0.6, 0.157), (0.8, 0.07)), 2: ((0.0, 0.097), (0.2, 0.079), (0.4, 0.065), (0.6, 0.056), (0.8, 0.03)),
        3: ((0.0, -0.105), (0.2, -0.093), (0.4, -0.071), (0.6, -0.03), (0.8, 0.0)), 4: ((0.0, -0.290), (0.2, -0.232), (0.4, -0.175), (0.6, -0.086), (0.8, -0.03))}


def lane(k, y):
    """Đường gân duỗi chung của ngón k trên mu bàn tay (đo từ lưới thật): x theo y."""
    ys, xs = zip(*LANE[k], strict=True)
    return np.interp(y, ys, xs)


# ================================================================ vật liệu
def tendon_mat(name, warm=0.0):
    a, b = np.array((0.50, 0.53, 0.55)), np.array((0.90, 0.94, 0.95))
    glow = np.array((1.0, 1.0 - 0.28 * warm, 1.0 - 0.55 * warm))
    return R.flesh(Q.tagged(name), tuple(a * glow), tuple(b * glow), scale=46, bump=0.30, dist=0.0022, rough=0.24, wet=0.85, sss=0.35, sss_scale=0.012)


def glass_mat(S, see=None, tone="#c08a64", body=0.10):
    """Da nhìn xuyên: giữa trong, mép dày lên như da thật giơ trước đèn. see(khung) 0 = da thường, 1 = trong hẳn."""
    m = F.skin_mat(R.hexlin(tone))
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.40
    thin = BK.math_(nt, "ADD", body, BK.math_(nt, "MULTIPLY", BK.math_(nt, "POWER", lw.outputs["Facing"], 1.9), 0.78), clamp=True)
    if see:                                                                        # tan theo vân loang, không mờ đều cả mảng
        v = BK.math_(nt, "MULTIPLY_ADD", BK.value(S, nt, see), 1.7, -0.35)
        gone = BK.math_(nt, "MULTIPLY_ADD", BK.math_(nt, "SUBTRACT", v, R._noise(nt, R._coords(nt), 3.2, 4, 0.6)), 3.2, 0.5, clamp=True)
        thin = BK.math_(nt, "ADD", thin, BK.math_(nt, "SUBTRACT", 1.0, gone), clamp=True)
    nt.links.new(thin, p.inputs["Alpha"])
    return m


# ================================================================ cả bàn tay
def hand(S, *, lift=None, fold=None, pull=None, flex=None, spare=0.0, bands=True, tug=None, see=None):
    """Dựng tay. lift = {ngón: hàm(khung) 0..1} ngón nhấc lên; fold(khung) 0..1 ngón giữa gập; pull(khung) 0..1 cơ cẳng tay co;
    spare = sáng riêng hai gân phụ của trỏ và út; tug(khung) 0..1 = dải mô căng. Trả về hàm điểm trên gân ngón k."""
    lift, fold, tug = lift or {}, fold or (lambda _g: 0.0), tug or (lambda _g: 0.0)
    bone = R.flesh(Q.tagged("hand_ivory"), (0.46, 0.31, 0.17), (0.74, 0.58, 0.38), scale=9, bump=0.38, dist=0.006, rough=0.46, wet=0.35, sss=0.4, sss_scale=0.05, radius=(1.0, 0.7, 0.45))
    segs, obs = {}, []
    for k, nm in NAMES.items():
        rows = []
        for part in ("proximal", "middle", "distal"):
            ob, co = bring(f"{nm}_{part}", [f"{part} phalanx of right {nm} finger"], bone, sub=2)
            rows.append(co)
            obs.append((ob, co, k))
        segs[k] = rows
    joints(segs)
    for nm in ("proximal phalanx of right thumb", "distal phalanx of right thumb", "right first metacarpal bone", *(f"right {q} metacarpal bone" for q in META.values()),
               "right capitate", "right hamate", "right lunate", "right scaphoid", "right radius", "right ulna"):
        bring(nm.replace(" ", "_")[:24], [nm], bone, sub=2 if "meta" in nm or "phal" in nm else 1)
    mus = inner.muscle_mat()
    mus.node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value = 0.03
    for q in mus.node_tree.nodes:
        if q.type == "BUMP":
            q.inputs["Distance"].default_value = 0.010
    for i, nm in enumerate(("set of dorsal interossei of right hand", "abductor digiti minimi of right hand", "right extensor carpi ulnaris", "right extensor carpi radialis longus", "right extensor carpi radialis brevis", "right brachioradialis")):
        ob = inner.pack(Q.tagged(f"side{i}"), [nm], mus, 12000)
        ob.data.vertices.foreach_set("co", scene(inner.co_of(ob)).ravel())
        ob.data.update()
    common, slip = mus, {}
    cords = (("cords", "right extensor digitorum", 0.0), ("spare_index", "right extensor indicis", spare), ("spare_pinky", "right extensor digiti minimi", spare), ("thumb_cord", "right extensor pollicis longus", 0.0))
    ups = {k: (-24, -5, -3) for k in NAMES}
    hook = (72, 96, 48)
    for name, nm, warm in cords:
        raw = A.weld(A.load([nm], common, name=Q.tagged(name)), 0.0002)
        R.subdivide(raw, 1)
        co = scene(inner.co_of(raw))
        raw.data.vertices.foreach_set("co", co.ravel())
        raw.data.update()
        raw.data.materials.clear()
        raw.data.materials.append(common)
        raw.data.materials.append(tendon_mat(f"{name}_white", warm))
        mid = np.array([np.mean([co[v][1] for v in f.vertices]) for f in raw.data.polygons])
        edge = 1.55 if name == "cords" else 1.05                                     # từ cổ tay ra ngón là gân trắng, phía trên là bụng cơ đỏ
        raw.data.polygons.foreach_set("material_index", (mid < edge).astype(int))
        inner.write(raw, "fib", np.stack([co[:, 1] * 0.10, co[:, 0] * 0.10, co[:, 2] * 0.10], -1), "FLOAT_VECTOR")
        inner.write(raw, "tone", np.full(len(co), 0.55))
        inner.write(raw, "ten", BK.sm((edge + 0.45 - co[:, 1]) / 0.45))
        which = {"cords": (1, 2, 3, 4), "spare_index": (1,), "spare_pinky": (4,), "thumb_cord": ()}[name]
        for k in which:
            own = None if name == "cords" else np.ones(len(co), bool)
            if k in lift:
                BK.shape(S, raw, f"up{k}", bend(slid(co, k, -0.055, own), k, ups[k], own=own), lift[k])
            if k == 2:
                fold_keys(S, raw, lambda u, c=co, o=own: bend(slid(c, 2, 0.11 * u, o), 2, tuple(q * u for q in hook), own=o), fold)
        if pull and name == "cords":                                                 # bụng cơ phồng lên khi kéo
            fat = co.copy()
            w = np.exp(-((co[:, 1] - 2.55) / 0.55) ** 2)
            ax = np.stack([np.interp(co[:, 1], np.linspace(1.6, 3.3, 12), [co[np.abs(co[:, 1] - y) < 0.1].mean(0)[j] if (np.abs(co[:, 1] - y) < 0.1).any() else 0.0 for y in np.linspace(1.6, 3.3, 12)]) for j in (0, 2)], 1)
            fat[:, 0] = ax[:, 0] + (co[:, 0] - ax[:, 0]) * (1 + 0.20 * w)
            fat[:, 2] = ax[:, 1] + (co[:, 2] - ax[:, 1]) * (1 + 0.34 * w)
            BK.shape(S, raw, "pull", fat, pull)
        slip[name] = co
    for ob, co, k in obs:
        if k in lift:
            BK.shape(S, ob, f"up{k}", bend(co, k, ups[k], own=np.ones(len(co), bool)), lift[k])
        if k == 2:
            fold_keys(S, ob, lambda u, c=co: bend(c, 2, tuple(q * u for q in hook), own=np.ones(len(c), bool)), fold)
    top = slip["cords"]
    if bands:
        weave(S, top, fold, tug)
    strap(top)
    sk = A.outer(A.weld(A.keep(A.load("skin", glass_mat(S, see), name=Q.tagged("glass_hand")), lambda c: c.x < float(np.interp(c.z, [0.60, 0.80, 0.90, 1.06], [-0.195, -0.200, -0.190, -0.165])) and 0.60 < c.z < 1.06), 0.0002))
    R.subdivide(sk, 1)
    raw = inner.co_of(sk)
    inner.write(sk, "rest", raw, "FLOAT_VECTOR")
    co = scene(raw)
    sk.data.vertices.foreach_set("co", co.ravel())
    sk.data.update()
    sk.visible_shadow = False
    near = finger_of(co)
    for k, fn in lift.items():
        BK.shape(S, sk, f"up{k}", bend(co, k, ups[k], own=near == k, band=0.16), fn)
    fold_keys(S, sk, lambda u: bend(co, 2, tuple(q * u for q in hook), own=near == 2, band=0.16), fold)

    def on(k, y):
        q = top[(np.abs(top[:, 0] - lane(k, y)) < 0.05) & (np.abs(top[:, 1] - y) < 0.05)]
        return Vector((float(lane(k, y)), y, float(q[:, 2].max()) if len(q) else 0.0))
    return on


def fold_keys(S, ob, dress, fold, steps=4):
    """Gập góc lớn bằng nhiều dáng nối nhau: đỉnh đi theo cung tròn, không cắt thẳng qua xương."""
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis")
    for i in range(1, steps + 1):
        k = ob.shape_key_add(name=f"fold{i}")
        k.data.foreach_set("co", np.asarray(dress(i / steps), np.float32).ravel())
        S.value(k, "value", lambda g, i=i: max(0.0, 1 - abs(fold(g) * steps - i)))


def weave(S, top, fold, tug):
    """Dải mô nối gân áp út với gân hai bên: bó sợi dẹt chạy chéo, chỗ bám xoè ra hoà vào gân. Lưới thật không có nên dựng thêm đúng vị trí giải phẫu."""
    mat, rnd = tendon_mat("band_white", 0.22), np.random.RandomState(5)

    def up(x, y):
        q = top[(np.abs(top[:, 0] - x) < 0.030) & (np.abs(top[:, 1] - y) < 0.05)]
        return float(np.percentile(q[:, 2], 80)) if len(q) else None
    for n, (k, y3, yk, wide) in enumerate(((2, 0.34, 0.15, 0.050), (4, 0.30, 0.13, 0.042))):
        a, b = np.array([lane(3, y3), y3, 0.0]), np.array([lane(k, yk), yk, 0.0])
        a[2], b[2] = (up(a[0], a[1]) or 0.0) - 0.010, (up(b[0], b[1]) or 0.0) - 0.010
        for i in range(15):
            s = (i - 7) / 7
            u = np.linspace(0.0, 1.0, 40)[:, None]
            c = a + (b - a) * u
            flare = 1 + 0.9 * np.abs(2 * u - 1) ** 3
            c[:, 1:2] += s * wide * flare * 0.5 + 0.004 * np.sin(7 * u + rnd.rand() * 6)
            c[:, 2:3] += -0.020 * np.sin(np.pi * np.clip(u, 0, 1)) * (1 - 0.3 * abs(s)) + rnd.uniform(-0.002, 0.002)
            rad = 0.0056 * (1 - 0.88 * np.abs(2 * u[:, 0] - 1) ** 6)              # hai đầu vuốt nhọn, chìm vào thân gân
            tight = c.copy()
            tight[:, 2:3] += 0.016 * np.sin(np.pi * np.clip(u, 0, 1))                # căng lên: hết võng, đầu bên kia bị kéo theo gân ngón giữa
            pulled = tight.copy()
            if k == 2:
                pulled[:, 1:2] -= 0.11 * np.clip(u, 0, 1)
            ob = EI.mesh(f"band{n}_{i}", EI.strand(c, 0.0, 0.0, rad, 8), 40, 8, mat)
            BK.shape(S, ob, "tight", EI.strand(tight, 0.0, 0.0, rad * 0.9, 8), lambda g: max(0.0, tug(g) * (1 - fold(g))))
            BK.shape(S, ob, "pulled", EI.strand(pulled, 0.0, 0.0, rad * 0.85, 8), fold)


def strap(top):
    """Dây chằng ngang cổ tay giữ các gân áp vào xương: nhiều sợi mảnh chạy chéo, ôm cong xuống hai bên, mép thưa dần."""
    mat, rnd = tendon_mat("strap_white", 0.10), np.random.RandomState(9)
    near = top[(top[:, 1] > 0.62) & (top[:, 1] < 1.06)]
    xs = np.linspace(-0.285, 0.285, 46)

    def crest(y):
        z = [near[(np.abs(near[:, 0] - x) < 0.05) & (np.abs(near[:, 1] - y) < 0.05)][:, 2] for x in xs]
        h = np.array([q.max() if len(q) else np.nan for q in z])
        ok = ~np.isnan(h)
        h = np.interp(xs, xs[ok], h[ok]) if ok.any() else np.zeros(len(xs))
        h = np.convolve(np.pad(h, 7, mode="edge"), np.ones(15) / 15, "valid")
        return h + 0.010 - 2.6 * np.maximum(0, np.abs(xs) - 0.13) ** 2
    for i in range(34):
        u = rnd.normal(0, 0.42)
        y = 0.84 + 0.10 * u
        c = np.stack([xs, y + 0.16 * xs + 0.008 * np.sin(xs * 14 + rnd.rand() * 6), crest(y) + rnd.uniform(-0.003, 0.004)], 1)
        ends = np.clip((1 - np.abs(np.linspace(-1, 1, len(xs)))) / 0.12, 0.05, 1)
        EI.mesh(f"strap{i}", EI.strand(c, 0.0, 0.0, 0.0042 * ends * rnd.uniform(0.7, 1.15), 6), len(xs), 6, mat)


def desk_scene(S, key=70, rim=46, warm=(1.0, 0.84, 0.66), cool=(0.40, 0.62, 1.0)):
    """Mặt bàn gỗ tối, đèn xiên một bên: gân và xương nổi khối."""
    BK.dark(S, (0.010, 0.012, 0.018), exposure=0.10)
    wood = K.places.oak(Q.tagged("under_oak"), (0.040, 0.019, 0.009), (0.110, 0.056, 0.026), "X", 0.038)
    Q.Kit().box((9, 9, 0.2), (0, 1.0, TABLE - 0.1), wood, 0.0).ob(Q.tagged("under_table"))
    for at, p, c, s in (((1.9, -0.9, 1.9), key, warm, 0.7), ((-2.0, 0.9, 1.1), rim, cool, 0.8), ((0.3, 3.4, 1.9), key * 0.35, warm, 1.0)):
        ob = R.area(at, (0, 0.4, 0), p, c, s)
        ob.visible_camera = ob.visible_glossy = False


# ================================================================ C05 → C10: một bàn tay, sáu câu
def inside(S):
    """Da trong dần (C05), cơ cẳng tay kéo gân (C06), gân phụ của trỏ và út (C07), ngón áp út chỉ có một gân (C08), dải mô (C09), gập ngón giữa thì gân bị giữ (C10)."""
    f = S.f
    a, last = f("C05", 0), f("C10", 1.0)
    up = lambda at, rise=7, hold=12, down=9: lambda g: beats.stroke(at, up=rise, hold=hold, down=down, wind=0.06, over=0.05)(g)  # noqa: E731
    pulls = [up(f("C05", "lift"), 8, 16, 12), up(f("C06", "pulling"), 10, 26, 14)]
    index = [*pulls, up(f("C07", "index") - 3, 7, 14, 10)]
    pinky = [up(f("C05", "lift") + 9, 8, 14, 12), up(f("C07", "pinky") - 3, 7, 22, 10)]
    tries = [f("C08", "doesnt") - 4, f("C10", "hold")]                                # áp út cố nhấc: chỉ nhúc nhích rồi rơi lại
    ring = lambda g: sum(0.16 * max(0.0, up(t, 6, 10, 7)(g)) * (1 + 0.25 * math.sin(g * 1.9)) for t in tries)  # noqa: E731
    most = lambda rows: lambda g: max(0.0, max(q(g) for q in rows))  # noqa: E731
    fold = lambda g: beats.ease((g - f("C10", "fold") + 2) / 20)  # noqa: E731
    tug = lambda g: max(0.0, *(up(f("C09", w), 7, 14, 10)(g) for w in ("bands", "tie", "next")), beats.ease((g - f("C10", 0)) / 10))  # noqa: E731
    see = lambda g: beats.ease((g - a - 4) / 26) * (1 - beats.ease((g - last + 20) / 18))  # noqa: E731
    S.track("knuckles", lambda _g: Vector((0.0, 0.10, 0.06)))
    S.track("fingers", lambda _g: Vector((0.05, -0.55, -0.02)))
    def cord_at(g):
        u = beats.ease((g - f("C06", "pulling")) / max(1, f("C06", 1.0) - f("C06", "pulling") - 4))
        y = 1.9 - 1.5 * u
        return Vector((0.07 + 0.143 * u, y, 0.10))
    S.track("cord", cord_at)
    S.track("band", lambda _g: Vector((0.0, 0.235, 0.085)))
    S.track("muscle", lambda _g: Vector((0.03, 2.35, 0.22)))
    S.track("index", lambda _g: Vector((0.27, 0.05, 0.05)))
    S.track("pinky", lambda _g: Vector((-0.25, 0.08, 0.02)))
    S.track("ring", lambda _g: Vector((-0.09, 0.12, 0.05)))
    if S.ghost:
        return
    desk_scene(S)
    hand(S, lift={1: most(index), 3: ring, 4: most(pinky)}, fold=fold, pull=most(pulls), spare=1.0, tug=tug, see=see)


STAGES = {"inside": inside}
