"""D-051 — clip cận cảnh cho đường phố, sân tập, thời tiết và điện thoại. Mọi chuyển động là hàm của số khung (đạn đạo, xoay, trôi)."""
import math

import anatomy as A
import bpy
import numpy as np
import rig as R
from clips_body import bone_mat, muscle_mat
from clips_things import _air, _box, _dial, _lathe, _motes, _table, _text, _wood
from mathutils import Vector
from mathutils.kdtree import KDTree


# ------------------------------------------------------------------ đồ nghề chung
def _empty(name, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(name, None)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    return ob


def _join(root, *obs):
    for o in obs:
        o.parent = root
    return root


def _studio(frames, path, look, *, r=1.1, k=1.0, card=0.5, lens=48, fstop=0.9, focus=None, side=-1, warm=None, at=(0, 0, 0), back=4):
    R.low_key(at, r, k, side=side, card=card)
    R.backdrop((at[0], at[1] + back, at[2]), 2.6, **({"warm": warm} if warm else {}))
    R.camera(path, look, lens=lens, fstop=fstop, focus=focus, frames=frames)


def _throw(n, mat, frames, *, at, f0, speed, r=0.01, g=3.0, cone=1.0, up=1.0, seed=5, seg=8, floor=None, spread=0.0, every=None):
    """Hạt bắn theo đường đạn đạo: tia lửa, bụi băng, giọt nước. every = bắn lặp mỗi N khung."""
    rnd = R.rng(seed)
    for _i in range(n):
        s = f0 + (rnd.randrange(every) if every else rnd.uniform(0, 3))
        v = Vector((rnd.gauss(0, cone), rnd.gauss(0, cone), abs(rnd.gauss(up, up * 0.35)))) * speed * rnd.uniform(0.5, 1.15)
        p0 = Vector(at) + Vector([rnd.uniform(-spread, spread) for _ in range(3)])
        ob = R.ball(p0, r * rnd.uniform(0.4, 1.2), mat, seg=seg)
        R.key(ob, "scale", [(0, (0, 0, 0)), (s, (1, 1, 1))], ease="CONSTANT")
        for f in range(int(s), frames + 1, 2):
            t = (f - s) / 30
            q = p0 + v * t + Vector((0, 0, -0.5 * g * t * t))
            if floor is not None and q.z < floor:
                q.z = floor
            ob.location = q
            ob.keyframe_insert("location", frame=f)


def _smooth(xs, ys, n):
    t = np.linspace(xs[0], xs[-1], n)
    y = np.interp(t, xs, ys)
    k = np.ones(5) / 5
    y[2:-2] = np.convolve(y, k, "valid")
    return t, y


def _shoe(upper=(0.42, 0.035, 0.02), leg=(0.05, 0.055, 0.075), tread=True):
    """Giày chạy: đế ngoài có gai, đế giữa xốp, thân vải, dây buộc, ống quần. Mũi giày hướng +x, dài 2 đơn vị, đế ở z = 0."""
    root, n, m = _empty("shoe"), 60, 28
    xs = [-1.0, -0.96, -0.86, -0.6, -0.2, 0.1, 0.4, 0.65, 0.85, 0.96, 1.0]
    t, w = _smooth(xs, [0.02, 0.15, 0.25, 0.29, 0.25, 0.27, 0.34, 0.35, 0.27, 0.13, 0.02], n)
    _, h = _smooth(xs, [0.20, 0.55, 0.74, 0.78, 0.70, 0.50, 0.36, 0.30, 0.26, 0.20, 0.16], n)
    lift = lambda x: 0.10 * max(0, (x - 0.55) / 0.45) ** 2 + 0.03 * max(0, (-0.75 - x) / 0.25) ** 2  # noqa: E731

    def sole(z0, z1, grow, mat, bulge):
        v = []
        for i in range(n):
            for z, g in ((z0, grow), ((z0 + z1) / 2, grow + bulge), (z1, grow)):
                v += [(t[i] * (1 + grow * 0.4), s * (w[i] + g * min(1, w[i] * 8)), z + lift(t[i])) for s in (-1, 1)]
        q = 6
        f = [(i * q + a, (i + 1) * q + a, (i + 1) * q + b, i * q + b) for i in range(n - 1) for a, b in ((0, 2), (2, 4), (4, 5), (5, 3), (3, 1), (1, 0))]
        ob = R.mesh_from("sole", v, [*f, (0, 2, 4, 5, 3, 1), tuple((n - 1) * q + k for k in (1, 3, 5, 4, 2, 0))], mat)
        R.subdivide(ob, 1)
        return ob

    foam = R.solid("foam", (0.74, 0.71, 0.66), rough=0.75, noise=0.35, scale=90)
    rub = R.solid("rubber", (0.018, 0.018, 0.020), rough=0.55, noise=0.4, scale=60)
    cloth = R.flesh("knit", tuple(c * 0.55 for c in upper), upper, scale=120, bump=0.8, dist=0.006, sss=0.0, wet=0.0, rough=0.85)
    _join(root, sole(0.05, 0.24, 0.030, foam, 0.02), sole(0.0, 0.07, 0.018, rub, 0.0))
    v, f = [], []
    for i in range(n):
        for j in range(m + 1):
            a = math.pi * j / m
            c, s = math.cos(a), math.sin(a)
            v.append((t[i], w[i] * math.copysign(abs(c) ** 0.72, c), 0.20 + lift(t[i]) + (h[i] - 0.16) * s ** 0.80))
    f = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n - 1) for j in range(m)]
    _join(root, R.mesh_from("upper", v, f, cloth))
    white = R.solid("lace", (0.80, 0.77, 0.70), rough=0.8, noise=0.4, scale=200)
    for k in range(6):
        x = -0.10 + k * 0.105
        i = int((x + 1) / 2 * (n - 1))
        z = 0.20 + (h[i] - 0.16)
        for s in (-1, 1):
            _join(root, R.tube(f"l{k}{s}", [(x - 0.03, -s * 0.13, z - 0.02), (x, 0, z + 0.028), (x + 0.075, s * 0.13, z - 0.045)], 0.017, white))
    if leg:
        _join(root, R.tube("sock", [(-0.52, 0, 0.62), (-0.52, 0, 0.98)], 0.235, R.solid("sock", (0.72, 0.70, 0.66), rough=0.9, noise=0.5, scale=60)),
              R.tube("trouser", [(-0.52, 0, 0.92), (-0.50, 0, 1.5), (-0.44, 0, 3.4)], 0.30,
                     R.flesh("cloth", tuple(c * 0.6 for c in leg), leg, scale=40, bump=0.5, dist=0.02, sss=0.0, wet=0.0, rough=0.9), radii=[1.0, 1.1, 1.35]))
    if tread:
        rnd = R.rng(4)
        for i in range(3, n - 3, 3):
            for s in (-0.66, 0, 0.66):
                b = _box((0.045, max(0.03, w[i] * 0.42), 0.05), rub, (t[i], s * w[i], lift(t[i]) - 0.012), 0.008, 2)
                b.rotation_euler = (0, 0, (0.35 if s else 0) * math.copysign(1, s) + rnd.uniform(-0.03, 0.03))
                b.parent = root
    return root


def _golf(r=0.5, scuffed=False):
    """Bóng gôn: 380 lõm rải đều trên mặt cầu, lõm thật trên lưới."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=8, radius=1.0)
    ob, k = bpy.context.object, 380
    pts = []
    for i in range(k):
        z = 1 - 2 * (i + 0.5) / k
        a, q = i * math.pi * (3 - math.sqrt(5)), math.sqrt(1 - z * z)
        pts.append(Vector((q * math.cos(a), q * math.sin(a), z)))
    kd = KDTree(k)
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    rad = 0.093
    for v in ob.data.vertices:
        d = kd.find(v.co)[2]
        if d < rad:
            e = d / rad
            v.co *= 1 - 0.020 * (1 - e * e) ** 0.8
        v.co *= r
    white = (0.80, 0.79, 0.76) if not scuffed else (0.62, 0.56, 0.46)
    m = R.flesh("ball", (0.30, 0.22, 0.13) if scuffed else tuple(c * 0.94 for c in white), white, scale=(7 if scuffed else 3) / r, bump=0.9 if scuffed else 0.02,
                dist=0.006 * r, sss=0.15, sss_scale=0.01, wet=0.15 if scuffed else 0.9, rough=0.55 if scuffed else 0.28, radius=(1, 0.9, 0.8))
    ob.data.materials.append(m)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    if scuffed:
        rnd, gash = R.rng(8), R.solid("gash", (0.10, 0.065, 0.035), rough=0.9)
        for i in range(16):
            a, z = rnd.uniform(-2.6, -0.5), rnd.uniform(-0.7, 0.7)
            d = Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * rnd.uniform(0.08, 0.2)
            c = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
            R.tube(f"g{i}", [((c + d * u).normalized() * r * 0.997) for u in (-1, 0, 1)], 0.007 * r / 0.5, gash, radii=[0.2, 1, 0.3]).parent = ob
    return ob


# ------------------------------------------------------------------ đồng hồ số
def speed_zero(frames):
    """Kim tốc độ tụt về 0: xe dừng hẳn."""
    _dial(frames, "MPH", [0, 10, 20, 30, 40], 0.72, 0.0, ease=(0.05, 0.9))


def speed_12(frames):
    """Kim tốc độ xe đạp lên 12 dặm một giờ."""
    _dial(frames, "MPH", [0, 5, 10, 15, 20], 0.15, 0.60)


def speed_72(frames):
    """Thang máy rơi tới 72 dặm một giờ."""
    _dial(frames, "MPH", [0, 20, 40, 60, 80], 0.0, 0.90, ease=(0.02, 0.85), red=(0.75, 1.0))


def rpm_342(frames):
    """Số vòng xoay kỷ lục: 342 vòng mỗi phút."""
    _dial(frames, "SPINS / MIN", [0, 100, 200, 300, 400], 0.10, 0.855, ease=(0.05, 0.8))


def cuff_400(frames):
    """Huyết áp vọt qua 400 khi nhấc tạ nặng."""
    _dial(frames, "PRESSURE", [0, 100, 200, 300, 400, 500], 0.24, 0.84, unit="mmHg", ease=(0.05, 0.75), red=(0.6, 1.0))


def incline_1(frames):
    """Độ dốc máy chạy nhích lên 1%."""
    _dial(frames, "INCLINE", [0, 1, 2, 3, 4], 0.0, 0.25, unit="%", ease=(0.1, 0.7))


def _crown():
    ch = R.solid("chrome", (0.70, 0.69, 0.66), rough=0.18, metal=1.0)
    _lathe([(0.0, 1.10), (0.09, 1.10), (0.09, 1.24), (0.17, 1.25), (0.17, 1.42), (0.0, 1.43)], ch)


def stopwatch_time(frames):
    """Đồng hồ bấm giây: canh đúng khoảnh khắc."""
    _crown()
    _dial(frames, "SECONDS", [0, 10, 20, 30, 40, 50, 60], 0.05, 0.62, ease=(0.0, 1.0))


def stopwatch_12(frames):
    """Mười đến mười lăm phút."""
    _crown()
    _dial(frames, "MINUTES", [0, 5, 10, 15, 20], 0.02, 0.62, ease=(0.0, 0.85), red=(0.5, 0.75))


# ------------------------------------------------------------------ phanh, xe
def pedal_press(frames):
    """Bàn chân nhấn bàn đạp phanh rồi nhả."""
    rub, st = R.solid("rubber", (0.022, 0.022, 0.024), rough=0.6, noise=0.4, scale=50), R.solid("arm", (0.40, 0.39, 0.38), rough=0.35, metal=1.0, noise=0.2, scale=60)
    piv = _empty("pivot", (0.35, 0, 2.2))
    parts = [_box((0.10, 0.80, 0.62), rub, (0, 0, 0), 0.05)]
    parts += [_box((0.05, 0.74, 0.045), rub, (-0.06, 0, -0.24 + 0.12 * k), 0.018) for k in range(5)]
    parts += [_box((0.04, 0.86, 0.68), st, (0.06, 0, 0), 0.03), R.tube("arm", [(0.08, 0, 0.1), (0.16, 0, 0.8), (0.0, 0, 2.2)], 0.07, st)]
    for p in parts:
        p.location = Vector(p.location) + Vector((0, 0, -2.2))
        p.parent = piv
    sh = _shoe(upper=(0.12, 0.07, 0.035))
    sh.rotation_euler = (0, -1.12, 0)
    foot = _empty("foot")
    sh.parent, sh.location = foot, (-0.62, 0.0, -0.42)
    foot.scale = (0.85,) * 3
    a, b = int(frames * 0.22), int(frames * 0.42)
    R.key(piv, "rotation_euler", [(0, 0.02), (a, 0.02), (b, -0.13), (int(frames * 0.6), -0.12), (int(frames * 0.85), 0.0)], index=1)
    R.key(foot, "location", [(0, -0.42), (a, -0.10), (b, 0.18), (int(frames * 0.6), 0.16), (int(frames * 0.85), -0.12)], index=0)
    carpet = R.flesh("carpet", (0.012, 0.012, 0.014), (0.035, 0.034, 0.036), scale=160, bump=1.0, dist=0.02, sss=0.0, wet=0.0, rough=1.0)
    _box((6, 5, 0.1), carpet, (0, 0, -1.25), 0.02)
    _studio(frames, [(-1.6, -4.6, 0.9), (-1.2, -4.2, 0.6)], [(-0.10, 0, 0.0), (-0.05, 0, -0.02)], k=1.25, card=0.8, focus=(0, -0.35, 0))


def brake_disc(frames):
    """Đĩa phanh nóng đỏ dần khi má phanh kẹp."""
    st = R.solid("disc", (0.42, 0.41, 0.40), rough=0.30, metal=1.0, noise=0.18, scale=80)
    hot = R.flesh("ring", (0.20, 0.19, 0.185), (0.34, 0.33, 0.32), scale=30, bump=0.25, dist=0.003, sss=0.0, wet=0.0, rough=0.32, glow=(1.0, 0.16, 0.02))
    hot.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.9
    R.key_input(hot, "Emission Strength", [(0, 0.0), (int(frames * 0.2), 0.05), (int(frames * 0.7), 0.30), (frames, 0.26)])
    root = _empty("disc")
    _join(root, _lathe([(0.52, -0.07), (1.02, -0.07), (1.04, -0.05), (1.04, 0.05), (1.02, 0.07), (0.52, 0.07), (0.52, -0.07)], hot, axis="Y"),
          _lathe([(0.0, -0.20), (0.24, -0.20), (0.28, -0.16), (0.30, -0.10), (0.53, -0.09), (0.53, 0.02), (0.0, 0.02)], st, axis="Y"))
    dark = R.solid("hole", (0.004, 0.004, 0.004), rough=0.9)
    for i in range(36):
        a, r = i * 2 * math.pi / 36, (0.64, 0.78, 0.92)[i % 3]
        _join(root, _lathe([(0.0, -0.075), (0.028, -0.075), (0.028, -0.06)], dark, n=16, axis="Y", loc=(r * math.cos(a), 0, r * math.sin(a))))
    for i in range(5):
        a = i * 2 * math.pi / 5
        _join(root, _lathe([(0.0, -0.26), (0.035, -0.26), (0.045, -0.20)], st, n=6, axis="Y", loc=(0.16 * math.cos(a), 0, 0.16 * math.sin(a))))
    R.key(root, "rotation_euler", [(0, 0.0), (int(frames * 0.75), 7.5), (frames, 8.2)], index=1)
    cal = R.solid("caliper", (0.52, 0.03, 0.015), rough=0.3, coat=1.0)
    c = _box((0.46, 0.44, 0.92), cal, (0.86, 0, 0.12), 0.09, 6)
    R.key(c, "location", [(0, -0.05), (int(frames * 0.2), 0.0)], index=1)
    _throw(46, R.solid("spark", (1.0, 0.35, 0.05), glow=14), frames, at=(0.62, -0.10, 0.45), f0=int(frames * 0.2), speed=1.5, r=0.008, g=5, cone=0.55, up=0.7, every=30)
    _studio(frames, [(-1.7, -4.1, 0.9), (-1.2, -3.8, 0.6)], [(0.10, 0, 0.0), (0.14, 0, 0.02)], k=0.9, card=0.8, focus=(0.2, -0.1, 0.2))


def _wheel(r=1.0):
    """Bánh xe đạp trong mặt phẳng xz, trục y."""
    root = _empty("wheel")
    rub = R.solid("tyre", (0.020, 0.020, 0.021), rough=0.62, noise=0.6, scale=60)
    al = R.solid("alu", (0.62, 0.61, 0.59), rough=0.24, metal=1.0, noise=0.05, scale=90)
    ring = lambda rr, rad, mat, sy=1.0: _lathe([(rr + rad * math.cos(a), sy * rad * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 21)], mat, n=140, axis="Y")  # noqa: E731
    _join(root, ring(r * 0.955, 0.045, rub), ring(r * 0.895, 0.028, al, 0.9), _lathe([(0.0, -0.16), (0.05, -0.16), (0.05, -0.11), (0.09, -0.10), (0.09, -0.07), (0.045, -0.06), (0.045, 0.06), (0.09, 0.07), (0.09, 0.10), (0.0, 0.10)], al, axis="Y"))
    for i in range(28):
        a = i * 2 * math.pi / 28
        s, b = (-1 if i % 2 else 1), a + (0.62 if i % 4 < 2 else -0.62)
        _join(root, R.tube(f"sp{i}", [(0.08 * math.cos(b), s * 0.085, 0.08 * math.sin(b)), (r * 0.875 * math.cos(a), 0, r * 0.875 * math.sin(a))], 0.0055, al))
    red = R.solid("reflector", (0.9, 0.24, 0.03), rough=0.2, coat=1.0)
    _join(root, _box((0.05, 0.03, 0.20), red, (0.55, 0.0, 0), 0.01))
    for i in range(96):                                                          # gai lốp để thấy bánh đang lăn
        a = i * 2 * math.pi / 96
        k = _box((0.018, 0.055, 0.03), rub, (r * math.cos(a), 0, r * math.sin(a)), 0.005, 2, rot=(0, -a, 0.4 * (-1) ** i))
        k.parent = root
    return root


def _fork(root):
    paint = R.solid("frame", (0.03, 0.13, 0.24), rough=0.25, coat=1.0, metal=0.3)
    for s in (-1, 1):
        _join(root, R.tube(f"fork{s}", [(0, s * 0.13, 0), (-0.05, s * 0.14, 0.55), (-0.16, s * 0.12, 1.06), (-0.20, s * 0.03, 1.16)], 0.034, paint))
    return _join(root, R.tube("head", [(-0.20, 0, 1.12), (-0.33, 0, 1.75)], 0.058, paint))


def _asphalt(z=-1.0, frames=0, speed=0.0):
    m = R.flesh("asphalt", (0.018, 0.018, 0.019), (0.085, 0.082, 0.078), scale=26, bump=1.0, dist=0.02, sss=0.0, wet=0.15, rough=0.75)
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 0, z))
    ob = bpy.context.object
    ob.data.materials.append(m)
    if speed:
        R.key(ob, "location", [(0, 0.0), (frames, -speed * frames / 30)], index=0, ease="LINEAR")
    return ob


def wheel_spin(frames):
    """Bánh xe đạp quay, nan hoa loé sáng."""
    w = _wheel()
    R.key(w, "rotation_euler", [(0, 0.0), (frames, 5.2)], index=1, ease="LINEAR")
    _fork(_empty("f"))
    _studio(frames, [(-2.6, -4.6, 0.7), (-2.1, -4.4, 0.45)], [(0, 0, 0.15), (0, 0, 0.1)], k=1.0, card=1.0, focus=(-0.2, -0.3, 0.1))


def fork_steer(frames):
    """Xe nghiêng, bánh trước tự bẻ lái vào phía đang đổ."""
    lean, steer = _empty("lean", (0, 0, -1.0)), _empty("steer")
    w = _wheel()
    R.key(w, "rotation_euler", [(0, 0.0), (frames, 4.0)], index=1, ease="LINEAR")
    _join(steer, w, _fork(_empty("f")))
    ch = R.solid("bar", (0.03, 0.03, 0.032), rough=0.5, metal=0.6)
    _join(steer, R.tube("bar", [(-0.30, -0.85, 1.70), (-0.36, -0.4, 1.80), (-0.33, 0, 1.76), (-0.36, 0.4, 1.80), (-0.30, 0.85, 1.70)], 0.042, ch))
    steer.parent, steer.location = lean, (0, 0, 1.0)
    a, b = int(frames * 0.12), int(frames * 0.5)
    R.key(lean, "rotation_euler", [(0, 0.0), (b, 0.30), (int(frames * 0.95), 0.10)], index=0)
    R.key(steer, "rotation_euler", [(a, 0.0), (b + 5, -0.55), (int(frames * 0.95), -0.15)], index=2)
    _asphalt(-1.0, frames, 1.6)
    _studio(frames, [(4.6, -2.7, 0.55), (4.2, -2.5, 0.4)], [(0, 0, 0.32), (0, 0, 0.28)], r=1.3, k=1.0, card=0.9, side=1, focus=(0.6, -0.2, 0), back=5)


def tire_road(frames):
    """Vệt lốp lăn trên nhựa đường, nhìn sát mặt đất."""
    root, w = _empty("roll", (0, 0, 0)), _wheel()
    R.key(w, "rotation_euler", [(0, 0.0), (frames, 2.4)], index=1, ease="LINEAR")
    w.parent = root
    _fork(root)
    root.scale = (1.5,) * 3
    _asphalt(-1.5, frames, 3.6)
    _throw(60, R.solid("grit", (0.20, 0.18, 0.15), rough=0.9), frames, at=(-0.1, 0, -1.48), f0=0, speed=0.9, r=0.012, g=5, cone=0.5, up=0.5, floor=-1.49, every=60)
    _studio(frames, [(1.9, -3.7, -1.05), (1.5, -3.5, -1.12)], [(0.05, 0, -0.85), (0.05, 0, -0.90)], k=1.1, card=0.8, at=(0, 0, -0.8), fstop=0.7, focus=(0.1, -0.08, -1.45), side=1)


# ------------------------------------------------------------------ ném, trượt, xoay
def protractor_38(frames):
    """Thước đo góc: kim hạ từ 45° xuống 38°."""
    brass, ink = R.solid("brass", (0.66, 0.45, 0.18), rough=0.36, metal=0.35, noise=0.10, scale=70), R.solid("ink", (0.02, 0.016, 0.012), rough=0.7)
    pol, n = lambda r, a: (r * math.cos(math.radians(a)) - 0.95, r * math.sin(math.radians(a)) - 0.85), 91  # noqa: E731
    v = [(x, y, z) for a in range(n) for r in (1.12, 1.80) for x, z in (pol(r, a),) for y in (0.0, 0.05)]
    f = []
    for i in range(n - 1):
        o, p = i * 4, (i + 1) * 4
        f += [(o, p, p + 2, o + 2), (o + 1, o + 3, p + 3, p + 1), (o + 2, p + 2, p + 3, o + 3), (o, o + 1, p + 1, p)]
    R.mesh_from("arc", v, f, brass, smooth=False)
    for a in range(0, 91):
        big = 0.17 if a % 15 == 0 else (0.11 if a % 5 == 0 else 0.055)
        (x0, z0), (x1, z1) = pol(1.785, a), pol(1.785 - big, a)
        R.tube(f"t{a}", [(x0, -0.004, z0), (x1, -0.004, z1)], 0.0075 if a % 5 == 0 else 0.004, ink)
        if a % 15 == 0 and 0 < a < 90:
            x, z = pol(1.40, a)
            _text(str(a), 0.17, ink, (x, -0.006, z))
    for a in (0, 90):
        R.tube(f"e{a}", [(*pol(0.0, a)[:1], 0.025, pol(0.0, a)[1]), (pol(1.8, a)[0], 0.025, pol(1.8, a)[1])], 0.030, brass)
    red, piv = R.solid("needle", (0.62, 0.03, 0.015), rough=0.3, coat=0.7), _empty("p", (-0.95, -0.05, -0.85))
    _join(piv, R.tube("n", [(0, 0, 0), (1.92, 0, 0)], 0.024, red, radii=[1.3, 0.45]), _lathe([(0, -0.06), (0.07, -0.06), (0.09, -0.02), (0.09, 0.03)], brass, axis="Y"))
    rad = math.radians
    R.key(piv, "rotation_euler", [(0, -rad(45)), (int(frames * 0.18), -rad(45)), (int(frames * 0.6), -rad(37.2)), (int(frames * 0.75), -rad(38))], index=1)
    _studio(frames, [(-1.0, -5.0, 0.7), (-0.6, -4.6, 0.45)], [(-0.05, 0, 0.0), (-0.02, 0, 0.02)], k=1.0, card=0.5, focus=(0.2, -0.05, 0.2))


def chalk_45(frames):
    """Bảng đen vật lý: vẽ đường ném 45 độ bằng phấn."""
    board = R.flesh("board", (0.010, 0.022, 0.018), (0.030, 0.052, 0.044), scale=2.2, bump=0.25, dist=0.004, sss=0.0, wet=0.0, rough=0.85)
    bpy.ops.mesh.primitive_plane_add(size=9, location=(0, 0.02, 0), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(board)
    chalk = R.flesh("chalk", (0.25, 0.25, 0.24), (0.80, 0.79, 0.75), scale=70, bump=1.0, dist=0.01, sss=0.0, wet=0.0, rough=1.0)
    yel = R.flesh("yellow", (0.35, 0.25, 0.05), (0.86, 0.66, 0.16), scale=70, bump=1.0, dist=0.01, sss=0.0, wet=0.0, rough=1.0)
    R.tube("ground", [(-0.95, 0, -0.62), (0.95, 0, -0.60)], 0.016, chalk)
    R.tube("aim", [(-0.80, 0, -0.61), (-0.18, 0, 0.01)], 0.013, chalk)
    R.tube("ang", [(-0.80 + 0.30 * math.cos(a), 0, -0.61 + 0.30 * math.sin(a)) for a in np.linspace(0, math.pi / 4, 6)], 0.011, chalk)
    _text("45°", 0.22, chalk, (-0.30, 0.0, -0.47))
    arc = [(-0.80 + 1.62 * u, 0, -0.61 + 1.62 * u * (1 - u) * 1.0) for u in np.linspace(0, 1, 24)]
    a, b = 2, int(frames * 0.62)
    for k in range(1, 24):                                                       # nét phấn hiện dần theo đầu viên phấn
        seg = R.tube(f"a{k}", [arc[k - 1], arc[k]], 0.020, yel)
        R.key(seg, "scale", [(0, (0, 0, 0)), (a + (b - a) * k / 23, (1, 1, 1))], ease="CONSTANT")
    stick = _lathe([(0, 0), (0.035, 0.0), (0.042, 0.02), (0.045, 0.55), (0, 0.56)], R.solid("stick", (0.84, 0.70, 0.30), rough=0.9))
    stick.rotation_euler = (0.9, 0.5, 0)
    for k in range(24):
        stick.location = Vector(arc[k]) + Vector((0, -0.01, 0))
        stick.keyframe_insert("location", frame=a + (b - a) * k / 23)
    R.key(stick, "location", [(b + 6, -0.02), (b + 16, -1.2)], index=1)
    _throw(40, chalk, frames, at=(0, -0.03, -0.15), f0=0, speed=0.10, r=0.006, g=0.5, cone=0.6, up=0.1, spread=0.4, every=60)
    R.low_key((0, 0, 0), 1.1, 2.0, side=-1, card=0.9)
    R.camera([(-0.7, -4.6, 0.35), (-0.45, -4.2, 0.2)], [(0, 0, -0.18), (0, 0, -0.18)], lens=52, fstop=1.2, focus=(0, 0, -0.2), frames=frames)


def _smoke(frames, dense=9.0):
    """Khói cuộn: mật độ theo nhiễu, loãng dần ra rìa khối."""
    m = bpy.data.materials.new("smoke")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, vol, mul, g = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeVolumePrincipled", "ShaderNodeMath", "ShaderNodeTexGradient"))
    g.gradient_type, mul.operation = "SPHERICAL", "MULTIPLY"
    puffs = R._ramp(nt, R._noise(nt, R._coords(nt, (2.4,) * 3), 1.6, 7, 0.62), [(0.44, (0, 0, 0)), (0.62, (dense,) * 3)])
    nt.links.new(R._coords(nt, (1.05,) * 3), g.inputs[0])
    nt.links.new(puffs, mul.inputs[0])
    nt.links.new(g.outputs["Fac"], mul.inputs[1])
    nt.links.new(mul.outputs[0], vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.62, 0.58, 0.54, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    return m


def cannon_fire(frames):
    """Đại bác nhả đạn: lửa đầu nòng, khói, quả đạn vụt ra."""
    iron = R.solid("iron", (0.05, 0.05, 0.053), rough=0.42, metal=0.9, noise=0.4, scale=40)
    gun = _empty("gun", (-0.35, 0, -0.45))
    gun.rotation_euler = (0, math.radians(45), 0)                                # trục nòng +z → chếch 45° sang phải
    prof = [(0, -0.62), (0.07, -0.60), (0.09, -0.52), (0.05, -0.46), (0.27, -0.42), (0.30, -0.36), (0.27, -0.30), (0.26, 0.10), (0.285, 0.13), (0.26, 0.17), (0.20, 0.95), (0.25, 1.02), (0.25, 1.10), (0.20, 1.12), (0.14, 1.12), (0.14, 0.4), (0, 0.4)]
    _join(gun, _lathe(prof, iron))
    R.key(gun, "location", [(0, -0.35), (12, -0.35), (15, -0.47), (30, -0.38)], index=0)
    wood = _wood(axis=(1, 1, 0.1))
    for y in (-0.42, 0.42):
        _lathe([(0.0, -0.05), (0.09, -0.07), (0.09, 0.07), (0, 0.05)], iron, axis="Y", loc=(-0.38, y, -0.72))
        _lathe([(0.44, -0.05), (0.54, -0.05), (0.54, 0.05), (0.44, 0.05), (0.44, -0.05)], wood, axis="Y", loc=(-0.38, y, -0.72))
        for k in range(8):
            a = k * math.pi / 4
            R.tube(f"k{y}{k}", [(-0.38 + 0.08 * math.cos(a), y, -0.72 + 0.08 * math.sin(a)), (-0.38 + 0.46 * math.cos(a), y, -0.72 + 0.46 * math.sin(a))], 0.030, wood)
    d = Vector((math.sin(math.radians(45)), 0, math.cos(math.radians(45))))
    mouth = Vector((-0.35, 0, -0.45)) + d * 1.12
    ball = R.ball(mouth - d * 0.5, 0.13, iron)
    R.key(ball, "location", [(0, mouth - d * 0.5), (12, mouth - d * 0.5), (19, mouth + d * 1.9), (24, mouth + d * 4)], ease="LINEAR")
    fire = R.solid("fire", (1.0, 0.36, 0.06), glow=0.01)
    R.key_input(fire, "Emission Strength", [(0, 0), (11, 0), (13, 22), (17, 6), (21, 0)])
    fl = R.ball(mouth + d * 0.18, 0.16, fire)
    fl.rotation_euler = (0, math.radians(45), 0)
    R.key(fl, "scale", [(0, (0, 0, 0)), (11, (0, 0, 0)), (13, (1.1, 1.1, 2.0)), (18, (1.5, 1.5, 2.6)), (21, (0, 0, 0))])
    puff = R.ball(mouth, 1.0, _smoke(frames))
    R.key(puff, "scale", [(0, (0, 0, 0)), (12, (0.02,) * 3), (17, (0.42, 0.34, 0.42)), (32, (0.72, 0.60, 0.70)), (frames, (0.95, 0.8, 0.95))])
    R.key(puff, "location", [(12, mouth), (17, mouth + d * 0.35), (frames, mouth + d * 0.75 + Vector((0, 0, 0.25)))])
    _throw(50, R.solid("spark", (1, 0.45, 0.08), glow=20), frames, at=mouth, f0=12, speed=2.2, r=0.012, g=4, cone=0.6, up=0.9)
    _table(-1.26, 9)
    _studio(frames, [(-1.4, -5.6, 0.7), (-1.0, -5.2, 0.5)], [(0.02, 0, -0.05), (0.05, 0, 0.0)], r=1.3, k=1.0, card=0.9, focus=(0, -0.3, 0))


def _skate():
    """Giày trượt nghệ thuật: thân da cao cổ, dây buộc, gót, hai trụ thép và lưỡi có răng mũi. Mũi hướng +x, lưỡi chạm băng ở z = 0."""
    root = _empty("skate")
    hide = R.flesh("boot", (0.70, 0.66, 0.60), (0.88, 0.85, 0.79), scale=26, bump=0.25, dist=0.003, sss=0.1, wet=0.5, rough=0.36)
    dark = R.solid("heel", (0.045, 0.020, 0.010), rough=0.28, coat=0.8)
    st, lace = R.solid("steel", (0.62, 0.62, 0.64), rough=0.16, metal=1.0), R.solid("lace", (0.90, 0.88, 0.83), rough=0.8)
    tights = R.solid("tights", (0.62, 0.40, 0.29), rough=0.6, noise=0.05, scale=200)
    # (cao, tâm x, nửa dài, nửa rộng): lát cắt ngang thân giày từ đế lên cổ
    cut = [(0.42, 0.12, 0.70, 0.215), (0.45, 0.12, 0.735, 0.245), (0.55, 0.115, 0.735, 0.255), (0.66, 0.075, 0.685, 0.25), (0.76, 0.0, 0.59, 0.24), (0.86, -0.10, 0.475, 0.23),
           (0.98, -0.20, 0.365, 0.215), (1.12, -0.255, 0.305, 0.20), (1.30, -0.275, 0.29, 0.20), (1.50, -0.285, 0.305, 0.215), (1.66, -0.29, 0.325, 0.23), (1.70, -0.29, 0.325, 0.23),
           (1.71, -0.29, 0.30, 0.205), (1.60, -0.29, 0.27, 0.18)]
    n = 72
    at = lambda k, z, cx, a, b: (cx + a * math.copysign(abs(math.cos(k)) ** 0.86, math.cos(k)), b * math.copysign(abs(math.sin(k)) ** 0.86, math.sin(k)), z)  # noqa: E731
    v = [at(2 * math.pi * k / n, *c) for c in cut for k in range(n)]
    f = [(q * n + k, q * n + (k + 1) % n, (q + 1) * n + (k + 1) % n, (q + 1) * n + k) for q in range(len(cut) - 1) for k in range(n)] + [tuple(range(n - 1, -1, -1))]
    body = R.mesh_from("body", v, f, hide)
    R.subdivide(body, 2)
    front = lambda z, q=1.0: next(np.interp(z, (c0[0], c1[0]), (c0[1] + c0[2] * q, c1[1] + c1[2] * q)) for c0, c1 in zip(cut, cut[1:], strict=False) if c0[0] <= z <= c1[0])  # noqa: E731
    parts = [body]
    for k in range(9):                                                         # dây buộc vắt qua lưỡi gà, từ mu bàn chân lên cổ giày
        z = 0.74 + 0.108 * k
        for s in (-1, 1):
            z2 = z + 0.07
            parts.append(R.tube(f"lace{k}{s}", [(front(z, 0.80) + 0.01, -s * 0.125, z), (front(z) + 0.035, -s * 0.06, z + 0.02), (front(z2) + 0.035, s * 0.06, z2 - 0.02), (front(z2, 0.80) + 0.01, s * 0.125, z2)], 0.015, lace))
    parts += [_box((1.42, 0.44, 0.045), dark, (0.12, 0, 0.405), 0.02), _box((0.46, 0.38, 0.10), dark, (-0.36, 0, 0.345), 0.03)]
    # lưỡi: một tấm thép mỏng, đáy hơi cong, mũi có răng
    prof = [(-0.78, 0.035), (-0.70, 0.010), (-0.35, 0.0), (0.25, 0.0), (0.52, 0.012), (0.60, 0.030), (0.625, 0.012), (0.655, 0.050), (0.685, 0.032), (0.71, 0.082), (0.745, 0.075), (0.75, 0.135),
            (0.68, 0.165), (-0.74, 0.140)]
    k = len(prof)
    w = [(x, y, z) for y in (-0.018, 0.018) for x, z in prof]
    parts.append(R.mesh_from("blade", w, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1)), *((q, (q + 1) % k, k + (q + 1) % k, k + q) for q in range(k))], st, smooth=False))
    for x0, x1, top in ((-0.50, -0.20, 0.30), (0.26, 0.56, 0.39)):              # hai trụ hình thang nối lưỡi với tấm đế
        c = (x0 + x1) / 2
        u = [(x, y, z) for y in (-0.024, 0.024) for x, z in ((c - 0.07, 0.12), (c + 0.07, 0.12), (x1, top), (x0, top))]
        parts.append(R.mesh_from(f"post{c}", u, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], st, smooth=False))
        parts.append(_box((x1 - x0 + 0.10, 0.30, 0.02), st, (c, 0, top), 0.008))
    parts.append(R.tube("leg", [(-0.29, 0, 1.50), (-0.29, 0, 1.70), (-0.30, 0, 2.0), (-0.32, 0, 2.7), (-0.33, 0, 3.7)], 0.165, tights, radii=[0.9, 0.95, 1.25, 1.85, 1.9]))
    return _join(root, *parts)


def blade_ice(frames):
    """Lưỡi giày trượt xoay trên mặt băng, vụn băng văng lên."""
    ice = R.flesh("ice", (0.30, 0.42, 0.52), (0.62, 0.74, 0.82), scale=3, bump=0.5, dist=0.01, sss=0.5, sss_scale=0.3, wet=1.0, rough=0.16, radius=(0.4, 0.7, 1.0))
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, 0))
    bpy.context.object.data.materials.append(ice)
    rnd, scr = R.rng(21), R.solid("scratch", (0.80, 0.88, 0.94), rough=0.8)
    for i in range(70):                                                          # vết xoáy cũ trên băng
        r, a, x, y = rnd.uniform(0.4, 2.8), rnd.uniform(0, 6.28), rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 1.5)
        s = rnd.uniform(0.3, 1.1)
        R.tube(f"s{i}", [(x + r * math.cos(a + s * k / 6), y + r * math.sin(a + s * k / 6), 0.0) for k in range(7)], rnd.uniform(0.002, 0.005), scr, radii=[0.1, 1, 1, 1, 1, 1, 0.1])
    bpy.context.scene.render.use_motion_blur = True
    sk = _skate()
    R.key(sk, "rotation_euler", [(0, -0.5), (frames, 11.0)], index=2, ease="LINEAR")
    _throw(170, R.solid("shav", (0.86, 0.93, 1.0), rough=0.5, glow=0.12), frames, at=(0.1, 0, 0.02), f0=0, speed=1.0, r=0.010, g=4.5, cone=0.8, up=0.55, spread=0.35, floor=0.004, every=60)
    R.low_key((0, 0, 0.8), 1.5, 0.75, side=-1, card=0.6)
    R.backdrop((0, 6, 1), 3.4, warm=(0.030, 0.038, 0.055))
    R.camera([(-1.3, -5.4, 0.95), (-0.9, -4.9, 0.70)], [(0, 0, 0.80), (0, 0, 0.72)], lens=46, fstop=0.9, focus=(0, -0.25, 0.4), frames=frames)


def spin_top(frames):
    """Con quay đồng xoay mãi, nghiêng nhẹ: đã xoay thì không tự mất."""
    br, dk = R.solid("brass", (0.66, 0.44, 0.17), rough=0.20, metal=1.0, noise=0.06, scale=80), R.solid("groove", (0.05, 0.03, 0.012), rough=0.6, metal=0.6)
    tilt, top = _empty("tilt", (0, 0, -0.80)), _empty("top")
    _join(top, _lathe([(0, 0), (0.03, 0.03), (0.10, 0.20), (0.45, 0.50), (0.74, 0.66), (0.80, 0.74), (0.78, 0.84), (0.50, 0.92), (0.16, 0.97), (0.09, 1.05), (0.075, 1.55), (0.11, 1.62), (0.10, 1.70), (0, 1.72)], br))
    for i in range(3):
        a = i * 2.094
        _join(top, R.tube(f"g{i}", [((0.20 + 0.09 * k) * math.cos(a + k * 0.22), (0.20 + 0.09 * k) * math.sin(a + k * 0.22), 0.965 - 0.018 * k) for k in range(6)], 0.020, dk, radii=[0.3, 1, 1, 1, 1, 0.3]))
    top.parent = tilt
    R.key(top, "rotation_euler", [(0, 0.0), (frames, 31.0)], index=2, ease="LINEAR")
    for f in range(0, frames + 1, 3):
        a = f / 30 * 2.6
        tilt.rotation_euler = (0.13 * math.cos(a), 0.13 * math.sin(a), 0)
        tilt.keyframe_insert("rotation_euler", frame=f)
    _table(-0.80)
    _studio(frames, [(-1.2, -4.6, 1.15), (-0.8, -4.2, 0.9)], [(0, 0, -0.05), (0, 0, -0.05)], k=0.9, card=0.9, focus=(0, -0.6, 0))


def rope_tight(frames):
    """Dây thừng căng: ba tao xoắn vào nhau, sợi tua rung lên."""
    root, rnd = _empty("rope"), R.rng(14)
    m = R.flesh("hemp", (0.20, 0.11, 0.045), (0.58, 0.39, 0.19), scale=26, bump=0.9, dist=0.02, sss=0.1, wet=0.0, rough=0.9)
    for s in range(3):
        for y in range(7):
            pts = []
            for k in range(90):
                x, a = -2.4 + 4.8 * k / 89, 2.6 * (-2.4 + 4.8 * k / 89) + s * 2.094
                c = Vector((x, 0.20 * math.cos(a), 0.20 * math.sin(a)))
                b = -7.5 * x + y * 0.9
                q = 0.125 if y else 0.0
                pts.append(c + Vector((0, q * math.cos(b), q * math.sin(b))))
            R.tube(f"y{s}{y}", pts, 0.062, m, res=3).parent = root
    for i in range(260):                                                         # tua sợi
        x, a = rnd.uniform(-1.6, 1.6), rnd.uniform(0, 6.28)
        p, d = Vector((x, 0.36 * math.cos(a), 0.36 * math.sin(a))), Vector((rnd.uniform(-0.3, 0.3), math.cos(a), math.sin(a)))
        R.tube(f"t{i}", [p, p + d * 0.05, p + d * rnd.uniform(0.08, 0.20) + Vector((rnd.uniform(-0.1, 0.1), 0, -0.02))], 0.003, m, res=2, bevel=1, radii=[1, 0.8, 0.3]).parent = root
    root.rotation_euler = (0, 0.42, 0)
    for f in range(frames + 1):
        root.location = (0.02 * math.sin(f * 0.21), 0, 0.022 * math.sin(f * 2.3) * math.exp(-(f % 25) / 9))
        root.keyframe_insert("location", frame=f)
        root.rotation_euler[0] = 0.10 * math.sin(f * 0.10)
        root.keyframe_insert("rotation_euler", frame=f)
    _motes(110, (1.3, 0.9, 1.6), frames, r=0.007, color=(1, 0.85, 0.6), glow=0.8, drift=(0, 0, -0.25))
    _studio(frames, [(-0.7, -4.0, 0.5), (-0.4, -3.6, 0.35)], [(0, 0, 0), (0, 0, 0)], k=1.0, card=0.6, fstop=0.7, focus=(0, -0.35, 0))


def _granule(name, dark, light, scale=30):
    return R.flesh(name, dark, light, scale=scale, bump=1.0, dist=0.05, sss=0.0, wet=0.05, rough=0.85)


def shoe_ice(frames):
    """Giày trượt dài trên băng: gai đế không bám được."""
    ice = R.flesh("ice", (0.26, 0.38, 0.50), (0.60, 0.73, 0.82), scale=2.4, bump=0.35, dist=0.01, sss=0.5, sss_scale=0.3, wet=1.0, rough=0.10, radius=(0.4, 0.7, 1.0))
    bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -0.03))
    bpy.context.object.data.materials.append(ice)
    s = _shoe(upper=(0.05, 0.12, 0.30))
    s.scale = (0.78,) * 3
    R.key(s, "location", [(0, -0.75), (int(frames * 0.2), -0.6), (frames, 0.85)], index=0, ease="LINEAR")
    R.key(s, "rotation_euler", [(0, 0.0), (int(frames * 0.5), -0.10), (frames, 0.04)], index=1)
    fr = R.solid("shav", (0.86, 0.93, 1.0), rough=0.5, glow=0.1)
    _throw(90, fr, frames, at=(0.5, -0.1, 0.0), f0=0, speed=0.9, r=0.012, g=4.5, cone=0.5, up=0.4, spread=0.35, floor=-0.02, every=60)
    R.low_key((0, 0, 0.5), 1.3, 0.9, side=-1, card=0.6)
    R.backdrop((0, 6, 1), 3.4, warm=(0.030, 0.038, 0.055))
    R.camera([(-1.0, -4.9, 0.75), (-0.5, -4.6, 0.55)], [(0, 0, 0.55), (0.05, 0, 0.5)], lens=46, fstop=1.0, focus=(0, -0.3, 0.3), frames=frames)


def shoe_rubber(frames):
    """Giày ghì xuống thảm cao su: gai đế cắn chặt, hạt cao su nảy lên."""
    m = _granule("track", (0.16, 0.022, 0.012), (0.40, 0.075, 0.040))
    bpy.ops.mesh.primitive_plane_add(size=10, location=(0, 0, -0.03))
    bpy.context.object.data.materials.append(m)
    s = _shoe(upper=(0.62, 0.40, 0.05))
    s.scale = (0.78,) * 3
    a = int(frames * 0.25)
    R.key(s, "location", [(0, 0.42), (a, 0.0), (frames, 0.0)], index=2)
    R.key(s, "rotation_euler", [(0, -0.30), (a, 0.0), (int(frames * 0.5), 0.0), (frames, 0.16)], index=1)
    _throw(80, m, frames, at=(0.1, -0.2, 0.0), f0=a - 1, speed=0.8, r=0.018, g=4.5, cone=0.7, up=0.8, spread=0.3, floor=-0.01)
    _studio(frames, [(-1.0, -4.9, 0.75), (-0.6, -4.5, 0.55)], [(0, 0, 0.5), (0, 0, 0.45)], r=1.3, k=1.0, at=(0, 0, 0.4), fstop=0.9, focus=(0.1, -0.3, 0.1), lens=46)


def belt_run(frames):
    """Băng máy chạy cuốn đi dưới giày."""
    belt = R.flesh("belt", (0.012, 0.012, 0.013), (0.040, 0.040, 0.042), scale=34, bump=0.9, dist=0.02, sss=0.0, wet=0.1, rough=0.7)
    ob = _box((40, 1.7, 0.08), belt, (0, 0.1, -0.07), 0.01)
    line = R.solid("mark", (0.62, 0.60, 0.55), rough=0.8)
    for k in range(26):
        _box((0.10, 1.7, 0.002), line, (-16 + 1.6 * k, 0.1, -0.028), 0.0005, 1).parent = ob
    v = 3.0
    R.key(ob, "location", [(0, 6.0), (frames, 6.0 - v * frames / 30)], index=0, ease="LINEAR")
    al = R.solid("rail", (0.40, 0.40, 0.41), rough=0.28, metal=1.0, noise=0.08, scale=80)
    for y in (-0.86, 1.06):
        _box((14, 0.22, 0.20), al, (0, y, -0.06), 0.04)
    s = _shoe(upper=(0.04, 0.30, 0.27))
    s.scale = (0.78,) * 3
    T = 22                                                                       # một nhịp: chạm, bị cuốn lùi, nhấc, vung tới
    for f in range(0, frames + T, 1):
        u = (f % T) / T
        if u < 0.5:
            x, z, p = 0.75 - v * (u * T / 30), 0.0, max(0, (u - 0.32) / 0.18) * 0.45 - max(0, 0.08 - u) * 2
        else:
            q = (u - 0.5) / 0.5
            x0 = 0.75 - v * (0.5 * T / 30)
            x, z, p = x0 + (0.75 - x0) * (q * q * (3 - 2 * q)), 0.42 * math.sin(math.pi * q), 0.45 * (1 - q) - 0.16 * q
        s.location, s.rotation_euler = (x, 0, z), (0, p, 0)
        s.keyframe_insert("location", frame=f)
        s.keyframe_insert("rotation_euler", frame=f)
    _studio(frames, [(-1.0, -4.9, 0.85), (-0.6, -4.6, 0.65)], [(0.05, 0, 0.45), (0.05, 0, 0.42)], r=1.3, k=1.1, card=0.8, at=(0, 0, 0.4), focus=(0.1, -0.3, 0.2), lens=46)


# ------------------------------------------------------------------ thang máy
def _elevator_floor():
    st = R.solid("plate", (0.34, 0.34, 0.35), rough=0.30, metal=1.0, noise=0.12, scale=60)
    _box((9, 16, 0.1), st, (0, 0, -0.08), 0.01)
    for i in range(-9, 10):
        for j in range(-5, 12):
            b = _box((0.17, 0.035, 0.02), st, (i * 0.17, j * 0.17, -0.025), 0.009, 2)
            b.rotation_euler = (0, 0, math.pi / 4 * (1 if (i + j) % 2 else -1))


def shoes_float(frames):
    """Đôi giày lơ lửng, mũi chân chới với không chạm sàn thang máy."""
    _elevator_floor()
    for k, (y, ph) in enumerate(((-0.34, 0.0), (0.42, 1.4))):
        s = _shoe(upper=(0.12, 0.07, 0.035), leg=(0.06, 0.07, 0.10))
        s.scale = (0.72,) * 3
        for f in range(0, frames + 1, 3):
            t = f / 30
            s.location = (0.08 * math.sin(t * 1.4 + ph) - 0.1 * k, y, 0.24 + 0.09 * math.sin(t * 2.2 + ph))
            s.rotation_euler = (0, 0.30 + 0.14 * math.sin(t * 2.7 + ph), 0.10 * (1 - 2 * k))
            s.keyframe_insert("location", frame=f)
            s.keyframe_insert("rotation_euler", frame=f)
    _motes(60, (1.2, 1.0, 1.2), frames, drift=(0, 0, 0.5))
    _studio(frames, [(-1.0, -4.8, 0.65), (-0.7, -4.4, 0.45)], [(0.02, 0, 0.55), (0.02, 0, 0.5)], r=1.3, k=1.0, card=0.8, at=(0, 0, 0.5), focus=(0.1, -0.5, 0.3), lens=46)


def safety_brake(frames):
    """Phanh dự phòng: hai má thép ngoạm ray, tia lửa toé."""
    rail = R.solid("rail", (0.50, 0.49, 0.47), rough=0.26, metal=1.0, noise=0.12, scale=70)
    jaw, bolt = R.solid("jaw", (0.42, 0.17, 0.02), rough=0.38, coat=0.6, noise=0.2, scale=40), R.solid("bolt", (0.30, 0.30, 0.31), rough=0.35, metal=1.0)
    r = _box((0.20, 0.34, 9), rail, (0, 0, 0), 0.02)
    _box((0.62, 0.08, 9), rail, (0, 0.20, 0), 0.02)
    marks = R.solid("scratch", (0.16, 0.15, 0.14), rough=0.7, metal=1.0)
    rnd = R.rng(3)
    for _ in range(46):
        z = rnd.uniform(-4, 4)
        _box((0.12 * rnd.random() + 0.02, 0.002, 0.012), marks, (rnd.uniform(-0.06, 0.06), -0.171, z), 0.0005, 1).parent = r
    a = int(frames * 0.30)
    R.key(r, "location", [(0, -0.6), (a, 1.2), (int(frames * 0.6), 1.62), (frames, 1.66)], index=2)
    for s in (-1, 1):
        g = _empty(f"jaw{s}")
        _join(g, _box((0.34, 0.60, 1.05), jaw, (s * 0.30, -0.02, 0), 0.05, 5), _box((0.09, 0.42, 0.9), rail, (s * 0.10, -0.02, 0), 0.015))
        for z in (-0.32, 0.32):
            _join(g, _lathe([(0, -0.36), (0.07, -0.36), (0.08, -0.33), (0.08, -0.28)], bolt, n=6, axis="Y", loc=(s * 0.32, 0, z)))
        R.key(g, "location", [(0, s * 0.24), (a - 5, s * 0.24), (a, s * 0.0502)], index=0)
    sp = R.solid("spark", (1.0, 0.42, 0.07), glow=22)
    for s in (-1, 1):
        _throw(95, sp, frames, at=(s * 0.08, -0.2, 0.5), f0=a, speed=1.7, r=0.010, g=5, cone=0.75, up=0.9, every=max(6, int(frames * 0.34)), seed=5 + s)
    li = bpy.data.lights.new("arc", "POINT")
    li.color, li.shadow_soft_size = (1.0, 0.5, 0.15), 0.1
    for f in range(0, frames + 1, 2):
        li.energy = 0 if f < a or f > frames * 0.7 else 14 + 9 * math.sin(f * 2.1)
        li.keyframe_insert("energy", frame=f)
    lo = bpy.data.objects.new("arc", li)
    lo.location = (0, -0.55, 0.5)
    bpy.context.collection.objects.link(lo)
    _studio(frames, [(-1.2, -4.3, 0.7), (-0.8, -3.9, 0.45)], [(0, 0, 0.08), (0, 0, 0.05)], k=0.9, card=0.9, focus=(0, -0.3, 0.1))


def floor_drop(frames):
    """Bảng số tầng thang máy lao từ 15 xuống 1."""
    st, dark = R.solid("panel", (0.36, 0.36, 0.37), rough=0.26, metal=1.0, noise=0.12, scale=90), R.solid("glass", (0.006, 0.006, 0.007), rough=0.08, coat=1.0)
    _box((2.6, 0.2, 5), st, (0, 0.12, 0), 0.03)
    _box((1.34, 0.10, 1.75), dark, (0, 0.0, 0.10), 0.05)
    led = R.solid("led", (1.0, 0.020, 0.006), glow=1.5)
    R.mesh_from("arrow", [(-0.20, -0.055, -0.40), (0.20, -0.055, -0.40), (0, -0.055, -0.62)], [(0, 1, 2)], led)
    f0 = 3
    for i, d in enumerate(range(15, 0, -1)):
        f1 = f0 + max(2, round(8 * 0.80 ** i))
        t = _text(str(d), 0.92, led, (0, -0.055, 0.34))
        R.key(t, "scale", [(0, (1, 1, 1) if not i else (0, 0, 0)), *([(f0, (1, 1, 1))] if i else []), *([(f1, (0, 0, 0))] if d > 1 else [])], ease="CONSTANT")
        f0 = f1
    for z in (-1.25, -1.62):
        _lathe([(0, -0.03), (0.13, -0.03), (0.15, 0.0), (0.15, 0.04)], st, axis="Y", loc=(0, 0, z))
    _studio(frames, [(-1.1, -4.7, 0.7), (-0.7, -4.2, 0.4)], [(0, 0, 0.0), (0, 0, 0.02)], k=0.7, card=0.7, focus=(0, -0.05, 0.2))


# ------------------------------------------------------------------ mưa, nước
def _water(name="water"):
    return R.solid(name, (1, 1, 1), rough=0.01, trans=1.0, ior=1.33)


def rain_drops(frames):
    """Mưa quay chậm, từng giọt ngược sáng lao xuống."""
    w, rnd = _water(), R.rng(41)
    for i in range(150):
        y = rnd.uniform(-2.2, 2.6)
        r = rnd.uniform(0.016, 0.036)
        o = R.ball((rnd.uniform(-1.5, 1.5), y, 0), r, w, seg=16)
        o.scale, o.visible_shadow = (1, 1, rnd.uniform(1.15, 1.8)), False
        z0, v = rnd.uniform(-2, 7.5), rnd.uniform(2.3, 3.0)
        R.key(o, "location", [(0, z0), (frames, z0 - v * frames / 30)], index=2, ease="LINEAR")
        R.key(o, "rotation_euler", [(0, 0.10), (frames, 0.10)], index=1)
        if i % 9 == 0:                                                           # vệt mưa xa
            t = R.tube(f"st{i}", [(0, 0, 0), (0.03, 0, 0.5)], 0.004, w)
            t.location = (rnd.uniform(-1.4, 1.4), 2.4, 0)
            R.key(t, "location", [(0, z0), (frames, z0 - 6 * frames / 30)], index=2, ease="LINEAR")
    R.area((-1.8, 3.4, 1.5), (0, 0, 0), 260, (0.62, 0.78, 1.0), 1.6, size_y=3.0)
    R.area((2.2, 2.6, 0.3), (0, 0, 0), 170, R.WARM, 0.9, size_y=2.4)
    R.area((-1.5, -3, 2), (0, 0, 0), 40, (0.8, 0.88, 1.0), 2.0)
    R.backdrop((0, 5, 0), 2.8, warm=(0.034, 0.046, 0.066))
    R.camera([(-0.3, -4.2, -0.5), (0.0, -3.9, -0.35)], [(0, 0, 0.25), (0, 0, 0.15)], lens=50, fstop=0.5, focus=(0, -0.3, 0), frames=frames)


def drop_splash(frames):
    """Một giọt mưa đập xuống mặt nước: vương miện bắn lên, sóng lan ra."""
    w = R.solid("pool", (0.05, 0.09, 0.13), rough=0.03, coat=1.0)
    hit, n = int(frames * 0.22), 150
    v = [((i / n - 0.5) * 6, (j / n - 0.5) * 6, 0) for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    pool = R.mesh_from("pool", v, f, w)
    m = pool.modifiers.new("w", "WAVE")
    m.height, m.width, m.narrowness, m.speed, m.time_offset, m.falloff_radius = 0.07, 0.30, 5.0, 0.05, hit, 2.2
    clear = _water()
    d = R.ball((0, 0, 0), 0.11, clear)
    R.key(d, "location", [(0, 2.6), (hit, 0.05), (hit + 1, -1.0)], index=2, ease="LINEAR")
    k, q = 240, 14                                                                # vành vương miện: loe miệng, mép răng cưa
    crown = []
    for i in range(q + 1):
        u = i / q
        for j in range(k):
            a = 2 * math.pi * j / k
            jag = 1 + 0.34 * u ** 3 * (abs(math.cos(a * 6)) ** 1.6 - 0.4)
            r = 0.40 + 0.20 * u ** 2
            crown.append((r * math.cos(a), r * math.sin(a), 0.50 * u * jag))
    fc = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(q) for j in range(k)]
    c = R.mesh_from("crown", crown, fc, clear)
    so = c.modifiers.new("s", "SOLIDIFY")
    so.thickness = 0.022
    R.key(c, "scale", [(0, (0, 0, 0)), (hit, (0.15, 0.15, 0.05)), (hit + 9, (0.95, 0.95, 1.05)), (hit + 16, (1.25, 1.25, 0.9)), (hit + 28, (1.6, 1.6, 0.0)), (hit + 29, (0, 0, 0))])
    for i in range(24):
        a = 2 * math.pi * i / 12 + (0.26 if i > 11 else 0)
        o = R.ball((0, 0, 0), 0.030 if i < 12 else 0.017, clear, seg=16)
        vr, vz = (0.62, 2.15) if i < 12 else (0.95, 1.75)
        R.key(o, "scale", [(0, (0, 0, 0)), (hit + 6, (1, 1, 1))], ease="CONSTANT")
        for g in range(hit + 6, frames + 1, 2):
            t = (g - hit - 6) / 30
            z = 0.42 + vz * t - 0.5 * 5.2 * t * t
            o.location = ((0.42 + vr * t) * math.cos(a), (0.42 + vr * t) * math.sin(a), max(-0.05, z))
            o.keyframe_insert("location", frame=g)
    jet = _lathe([(0.0, 0.70), (0.045, 0.67), (0.055, 0.60), (0.035, 0.50), (0.045, 0.28), (0.10, 0.10), (0.24, 0.0)], clear)
    R.key(jet, "scale", [(0, (0, 0, 0)), (hit + 20, (1, 1, 0.0)), (hit + 34, (1, 1, 1.1)), (hit + 48, (1.2, 1.2, 0.1))])
    for back in (R.area((-2.2, 3.2, 1.6), (0, 0, 0.2), 230, (0.62, 0.78, 1.0), 1.4, size_y=2.4), R.area((2.4, 2.2, 0.9), (0, 0, 0.2), 150, R.WARM, 0.8, size_y=1.8)):
        back.visible_glossy = False                                            # chỉ sáng trong giọt nước, không in hình ô đèn lên mặt hồ
    R.area((-1.4, -2.6, 2.2), (0, 0, 0), 60, (0.85, 0.9, 1.0), 1.6)
    R.backdrop((0, 5, 0.5), 3.0, warm=(0.034, 0.046, 0.066))
    R.camera([(-0.6, -5.3, 1.75), (-0.4, -4.8, 1.45)], [(0, 0, 0.22), (0, 0, 0.18)], lens=50, fstop=1.0, focus=(0, -0.4, 0.2), frames=frames)


def umbrella_drops(frames):
    """Mưa nảy trên vòm ô căng."""
    cloth = R.flesh("silk", (0.22, 0.014, 0.012), (0.42, 0.040, 0.028), scale=70, bump=0.35, dist=0.004, sss=0.2, wet=0.55, rough=0.45)
    ch, clear, k = R.solid("tip", (0.6, 0.6, 0.6), rough=0.2, metal=1), _water(), 128
    seam = R.solid("seam", (0.10, 0.008, 0.007), rough=0.6)

    def top(r, a):
        """Vòm tám múi: căng ở gọng, võng lên giữa hai gọng."""
        c = 0.5 - 0.5 * math.cos(8 * a)
        return 0.62 - 0.74 * r ** 2.1 + 0.17 * c * r ** 3

    w = lambda r, a: (1.12 * r * (1 - 0.05 * r * (0.5 - 0.5 * math.cos(8 * a))) * math.cos(a), 1.12 * r * (1 - 0.05 * r * (0.5 - 0.5 * math.cos(8 * a))) * math.sin(a), top(r, a))  # noqa: E731
    v = [w(r, a) for r in np.linspace(0.001, 1, 34) for a in np.linspace(0, 2 * math.pi, k, endpoint=False)]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(33) for j in range(k)]
    root = _empty("umbrella")
    _join(root, R.mesh_from("canopy", v, f, cloth), R.tube("tip", [(0, 0, 0.58), (0, 0, 0.80)], 0.022, ch, radii=[1.2, 0.6]),
          R.tube("shaft", [(0, 0, 0.6), (0, 0, -1.25)], 0.020, ch), R.tube("hook", [(0, 0, -1.2), (0, 0, -1.55), (0.10, 0, -1.70), (0.22, 0, -1.58), (0.22, 0, -1.48)], 0.042, _wood(axis=(1, 1, 0.2))))
    for j in range(8):
        a = j * math.pi / 4
        _join(root, R.ball(w(1, a), 0.022, ch, seg=16), R.tube(f"seam{j}", [Vector(w(r, a)) + Vector((0, 0, 0.004)) for r in np.linspace(0.03, 1, 12)], 0.007, seam))
    rnd, spots = R.rng(52), []
    for _ in range(900):
        r, a = math.sqrt(rnd.random()) * 0.98, rnd.uniform(0, 6.28)
        spots.append((Vector(w(r, a)) + Vector((0, 0, 0.004)), rnd.uniform(0.004, 0.015)))
    beads = R.dots("beads", spots, clear, 2)
    beads.parent, beads.visible_shadow = root, False
    for i in range(30):                                                          # giọt rơi trúng rồi vỡ thành tia nhỏ
        r, a, h = math.sqrt(rnd.random()) * 0.9, rnd.uniform(-2.9, -0.2), rnd.randrange(2, frames)
        p = Vector(w(r, a))
        o = R.ball(p, 0.018, clear, seg=12)
        o.scale = (1, 1, 1.7)
        R.key(o, "location", [(h - 12, p.z + 2.0), (h, p.z), (h + 1, -30)], index=2, ease="LINEAR")
        if i % 2 == 0:
            _throw(8, clear, frames, at=p, f0=h, speed=0.6, r=0.009, g=5, cone=0.7, up=1.0, seed=60 + i)
    for _i in range(70):                                                          # mưa rơi quanh ô
        o = R.ball((rnd.uniform(-1.5, 1.5), rnd.uniform(-1.8, 2.2), 0), rnd.uniform(0.008, 0.016), clear, seg=10)
        o.scale, z0 = (1, 1, 2.2), rnd.uniform(-2, 6)
        R.key(o, "location", [(0, z0), (frames, z0 - 3.4 * frames / 30)], index=2, ease="LINEAR")
    root.rotation_euler = (0.10, 0.16, 0.2)
    R.area((-2.2, 3.0, 2.4), (0, 0, 0.2), 200, (0.62, 0.78, 1.0), 1.6, size_y=2.4)
    R.area((-2.4, -2.0, 2.0), (0, 0, 0.2), 150, R.WARM, 1.4)
    R.area((2.6, 1.6, 1.4), (0, 0, 0.2), 110, R.COOL, 0.8, size_y=2.0)
    R.backdrop((0, 5.5, 0.4), 3.2, warm=(0.034, 0.046, 0.066))
    R.camera([(-0.9, -6.2, 0.95), (-0.6, -5.8, 0.75)], [(0.02, 0, -0.10), (0.02, 0, -0.08)], lens=48, fstop=0.8, focus=(0, -0.7, 0.3), frames=frames)


def water_glass(frames):
    """Cốc nước lạnh: bọt khí nổi lên, giọt đọng ngoài thành cốc."""
    cy = bpy.context.scene.cycles                                                # thành cốc, nước, bọt: tia sáng phải xuyên qua hơn chục mặt
    cy.max_bounces, cy.transmission_bounces = 20, 20
    gl, clear = R.solid("glass", (1, 1, 1), rough=0.0, trans=1.0, ior=1.45), _water()
    for prof, m in (([(0.0, 0.0), (0.52, 0.0), (0.56, 0.04), (0.66, 1.85), (0.63, 1.86), (0.60, 1.84), (0.52, 0.16), (0.0, 0.14)], gl),
                    ([(0.0, 0.15), (0.515, 0.17), (0.585, 1.42), (0.0, 1.42)], clear)):
        A.weld(_lathe(prof, m), 1e-5, outward=True)                              # mặt lộn trong thì nước thành gương đen
    rnd = R.rng(33)
    bub = R.solid("bubble", (1, 1, 1), rough=0.0, trans=1.0, ior=0.8)
    for _ in range(60):
        a, r, z = rnd.uniform(0, 6.28), 0.46 * math.sqrt(rnd.random()), rnd.uniform(-0.8, 1.3)
        o = R.ball((r * math.cos(a), r * math.sin(a), 0), rnd.uniform(0.006, 0.018), bub, seg=12)
        for f in range(0, frames + 1, 3):
            o.location[2] = min(1.40, max(0.18, z + 0.55 * f / 30))
            o.keyframe_insert("location", index=2, frame=f)
    for _ in range(170):
        a, z = rnd.uniform(0, 6.28), rnd.uniform(0.1, 1.45)
        r = 0.555 + 0.10 * z / 1.85
        o = R.ball((r * math.cos(a), r * math.sin(a), z), rnd.uniform(0.008, 0.024), clear, seg=12)
        o.visible_shadow = False
    _table(0)
    R.area((-1.6, 2.6, 1.4), (0, 0, 0.9), 150, R.WARM, 1.0, size_y=2.4)
    _studio(frames, [(-1.0, -4.6, 1.7), (-0.7, -4.2, 1.5)], [(0, 0, 0.85), (0, 0, 0.85)], k=0.7, card=0.5, at=(0, 0, 0.9), focus=(0, -0.6, 0.9), warm=(0.50, 0.29, 0.13))
    bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs[0]         # cốc nước là thấu kính: nhìn xuyên ra cả hai bên phòng
    bg.default_value = (1.5, 0.95, 0.50, 1)
    bpy.context.scene.world.cycles_visibility.diffuse = False


# ------------------------------------------------------------------ gôn
def golf_macro(frames):
    """Bóng gôn mới, lõm hiện rõ dưới ánh sáng xiên."""
    b = _golf(0.95)
    R.key(b, "rotation_euler", [(0, 0.0), (frames, 0.7)], index=2, ease="LINEAR")
    _studio(frames, [(-1.0, -5.0, 0.7), (-0.6, -4.5, 0.45)], [(0, 0, 0), (0, 0, 0)], k=0.75, card=0.25, focus=(0, -0.85, 0.1))


def golf_scuffed(frames):
    """Bóng gôn cũ trầy xước, bám đất."""
    b = _golf(0.95, scuffed=True)
    R.key(b, "rotation_euler", [(0, -0.2), (frames, 0.45)], index=2, ease="LINEAR")
    grass = R.flesh("grass", (0.018, 0.045, 0.010), (0.085, 0.16, 0.035), scale=6, bump=0.1, sss=0.3, wet=0.2, rough=0.5, radius=(0.4, 1, 0.2))
    rnd = R.rng(19)
    for i in range(620):
        x, y, h = rnd.uniform(-1.9, 1.9), rnd.uniform(-1.2, 2.4), rnd.uniform(0.18, 0.46)
        if x * x + y * y < 0.36:
            continue
        d = Vector((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), h))
        R.tube(f"b{i}", [(x, y, -1.05), Vector((x, y, -1.05)) + d * 0.6, Vector((x, y, -1.05)) + d + Vector((d.x, d.y, -0.02))], 0.018, grass, res=3, bevel=1, radii=[1, 0.8, 0.1])
    _studio(frames, [(-1.0, -5.0, 0.5), (-0.6, -4.5, 0.3)], [(0, 0, -0.1), (0, 0, -0.1)], k=0.85, card=0.3, focus=(0, -0.85, 0.1))


def dimple_deep(frames):
    """Sát mặt bóng: từng lõm nông như vết in."""
    b = _golf(3.0)
    R.key(b, "rotation_euler", [(0, 0.0), (frames, 0.10)], index=2, ease="LINEAR")
    R.area((-4.0, -3.4, 2.4), (0, -3, 0), 300, R.WARM, 0.7)
    R.area((3.4, -2.6, 1.4), (0, -3, 0), 130, R.COOL, 0.6, size_y=2)
    R.camera([(-0.9, -5.0, 0.7), (-0.6, -4.8, 0.45)], [(0, -3.0, 0.05), (0, -3.0, 0.0)], lens=46, fstop=0.8, focus=(0, -2.96, 0.05), frames=frames)


def air_smooth(frames):
    """Bóng nhẵn: gió rời ra sớm, vệt xoáy phía sau rất rộng."""
    R.ball((0, 0, 0), 0.5, R.solid("smooth", (0.78, 0.77, 0.74), rough=0.18, coat=0.8), 80)
    _air(frames, 0.54, wake=1.7)


def air_dimple(frames):
    """Bóng có lõm: gió bám lâu hơn, vệt sau lưng hẹp lại."""
    b = _golf(0.5)
    R.key(b, "rotation_euler", [(0, 0.0), (frames, -9.0)], index=1, ease="LINEAR")
    _air(frames, 0.54, wake=0.5)


# ------------------------------------------------------------------ điện thoại, pin
def _phone(frames, *, frost=0.0, off=None, on=None):
    """Điện thoại màn hình sáng; frost = băng bám viền, off/on = khung màn hình tắt / bật lại."""
    al, black = R.solid("frame", (0.30, 0.31, 0.33), rough=0.22, metal=1.0), R.solid("face", (0.004, 0.004, 0.005), rough=0.05, coat=1.0)
    root = _empty("phone")
    _join(root, _box((1.50, 0.16, 3.05), al, (0, 0, 0), 0.075, 8), _box((1.43, 0.02, 2.98), black, (0, -0.075, 0), 0.02))
    keys = [(0, 1.0), *([(off, 1.0), (off + 2, 0.25), (off + 4, 0.8), (off + 6, 0.0)] if off else []), *([(1, 0.0), (on, 0.0), (on + 6, 1.0)] if on else [])]
    parts = []

    def lit(name, color, e):
        m = R.solid(name, color, glow=e)
        R.key_input(m, "Emission Strength", [(f, k * e) for f, k in keys])
        p = m.node_tree.nodes["Principled BSDF"].inputs
        p["Base Color"].default_value, p["Specular IOR Level"].default_value = (0, 0, 0, 1), 0.0
        return m

    wall, white, red = lit("wall", (0.020, 0.075, 0.16), 0.9), lit("white", (0.85, 0.92, 1.0), 1.5), lit("low", (1.0, 0.045, 0.015), 1.3)
    parts.append(_box((1.33, 0.004, 2.84), wall, (0, -0.087, 0), 0.001, 1))
    y = -0.092
    parts += [_text("7:42", 0.42, white, (0, y, 0.92)), _text("14°F", 0.17, white, (0, y, 0.58))]
    parts += [_box((w, 0.003, h), white, (x, y, z), 0.0005, 1) for w, h, x, z in ((0.62, 0.02, 0, 0.09), (0.62, 0.02, 0, -0.21), (0.02, 0.32, -0.31, -0.06), (0.02, 0.32, 0.31, -0.06), (0.04, 0.12, 0.345, -0.06))]
    parts += [_box((0.13, 0.003, 0.24), red, (-0.22, y, -0.06), 0.0005, 1), _text("20%", 0.14, white, (0, y, -0.42))]
    for p in parts:
        p.parent = root
    if off or on:                                                                # nguồn sáng tắt hẳn thì chữ không được để lại bóng xám
        for p in parts:
            R.key(p, "scale", [(0, (1, 1, 1) if off else (0, 0, 0)), ((off + 6) if off else on, (0, 0, 0) if off else (1, 1, 1))], ease="CONSTANT")
    if frost:
        ice, rnd = R.flesh("rime", (0.55, 0.68, 0.80), (0.92, 0.96, 1.0), scale=60, bump=0.6, dist=0.004, sss=0.5, sss_scale=0.03, wet=0.6, rough=0.35, radius=(0.6, 0.8, 1), glow=(0.45, 0.68, 1.0)), R.rng(77)
        ice.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.16
        for i in range(70):                                                      # tinh thể băng mọc từ viền vào
            side, u = rnd.choice("LRTB"), rnd.uniform(-1, 1)
            p = {"L": (-0.74, 1.5 * u), "R": (0.74, 1.5 * u), "T": (0.74 * u, 1.51), "B": (0.74 * u, -1.51)}[side]
            a = {"L": 0, "R": math.pi, "T": -math.pi / 2, "B": math.pi / 2}[side] + rnd.uniform(-0.7, 0.7)
            ln, q = rnd.uniform(0.10, 0.42) * frost, Vector((p[0], -0.094, p[1]))
            d = Vector((math.cos(a), 0, math.sin(a)))
            g = _empty(f"ic{i}", q)
            _join(g, R.tube("t", [(0, 0, 0), d * ln * 0.5, d * ln], 0.007, ice, res=2, bevel=2, radii=[1.6, 1, 0.2]))
            for k in range(1, 5):
                for s in (-1, 1):
                    e = Vector((math.cos(a + s * 1.05), 0, math.sin(a + s * 1.05))) * ln * 0.34 * (1 - k / 7)
                    _join(g, R.tube("t", [d * ln * k / 6, d * ln * k / 6 + e], 0.0045, ice, res=2, bevel=1, radii=[1, 0.2]))
            R.key(g, "scale", [(0, (0.35,) * 3), (int(frames * rnd.uniform(0.5, 0.95)), (1, 1, 1))])
            g.parent = root
        rime = []
        for _ in range(1500):
            s, u = rnd.choice((-1, 1)), rnd.uniform(-1, 1)
            x, z = (s * (0.75 - abs(rnd.gauss(0, 0.06))), 1.5 * u) if rnd.random() < 0.65 else (0.74 * u, s * (1.51 - abs(rnd.gauss(0, 0.06))))
            rime.append(((x, -0.088, z), rnd.uniform(0.005, 0.022)))
        _join(root, R.dots("rime", rime, ice))
        _motes(90, (1.4, 1.2, 2.0), frames, r=0.012, color=(0.86, 0.93, 1.0), glow=0.7, drift=(0.12, 0, -0.45))
    root.rotation_euler = (0, 0, 0.26)
    R.key(root, "rotation_euler", [(0, 0.34), (frames, 0.16)], index=2, ease="LINEAR")
    root.scale = (0.80,) * 3
    warm = (0.028, 0.036, 0.052) if frost else None
    _studio(frames, [(-0.8, -5.4, 0.4), (-0.5, -4.9, 0.25)], [(0, 0, 0), (0, 0, 0)], r=1.2, k=0.65, card=0.5, warm=warm, focus=(0, -0.1, 0))


def phone_frost(frames):
    """Điện thoại đóng băng viền ngoài trời lạnh."""
    _phone(frames, frost=1.0)


def phone_off(frames):
    """Màn hình chớp rồi tắt ngấm."""
    _phone(frames, frost=0.7, off=int(frames * 0.30))


def phone_warm(frames):
    """Ấm lên, màn hình sáng lại."""
    _phone(frames, on=int(frames * 0.28))


def _ions(frames, cold):
    """Hạt mang điện bơi trong chất lỏng giữa hai điện cực."""
    rnd = R.rng(88)
    tint, hot = ((0.22, 0.46, 0.80), (0.30, 0.62, 1.0)) if cold else ((0.80, 0.36, 0.08), (1.0, 0.42, 0.06))
    grain = R.flesh("electrode", (0.018, 0.017, 0.018), (0.085, 0.080, 0.080), scale=18, bump=0.8, dist=0.02, sss=0.0, wet=0.5, rough=0.4)
    for s in (-1, 1):
        for _ in range(150):
            x, y = rnd.uniform(-1.6, 1.6), rnd.uniform(-1.0, 1.2)
            o = R.ball((x, y, s * (1.72 + rnd.uniform(-0.14, 0.4))), rnd.uniform(0.13, 0.27), grain, seg=24)
            o.scale = (1, rnd.uniform(0.7, 1.1), rnd.uniform(0.7, 1.1))
    core = R.solid("ion", hot, glow=2.2 if not cold else 1.0, rough=0.3)
    shell = R.ghost("shell", tint, 0.9, 1.4)
    speed = 1.25 if not cold else 0.16
    for i in range(64):
        x, y, z0, ph = rnd.uniform(-1.05, 1.05), rnd.uniform(-0.9, 0.9), rnd.uniform(0, 3.0), rnd.uniform(0, 6.28)
        g = _empty(f"ion{i}")
        _join(g, R.ball((0, 0, 0), 0.040, core, seg=20), R.ball((0, 0, 0), 0.082, shell, seg=24))
        for f in range(0, frames + 1, 3):
            t = f / 30
            z = -1.5 + (z0 + speed * t) % 3.0
            g.location = (x + 0.07 * math.sin(t * 2.1 * (0.3 if cold else 1) + ph), y, z)
            g.keyframe_insert("location", frame=f)
            s = min(1.0, (z + 1.5) / 0.25, (1.5 - z) / 0.25)
            g.scale = (max(0.01, s),) * 3
            g.keyframe_insert("scale", frame=f)
    if cold:                                                                     # chất lỏng đặc lại: sợi băng mảnh giăng ngang
        ice = R.solid("slush", (0.55, 0.72, 0.90), rough=0.15, trans=0.8, ior=1.31, alpha=0.6)
        for i in range(130):
            p = Vector((rnd.uniform(-1.3, 1.3), rnd.uniform(-0.8, 1.0), rnd.uniform(-1.4, 1.4)))
            d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 0.4), rnd.gauss(0, 1))).normalized() * rnd.uniform(0.12, 0.42)
            R.tube(f"n{i}", [p - d, p, p + d], rnd.uniform(0.006, 0.016), ice, res=2, bevel=2, radii=[0.1, 1, 0.1])
    _motes(140, (1.2, 0.9, 1.4), frames, r=0.007, color=tint, glow=0.9, drift=(0, 0, 0.1 if not cold else 0.01))
    R.area((-2.4, 1.6, 0.8), (0, 0, 0), 110, tint, 1.2, size_y=2.4)
    R.area((2.2, -1.6, 1.2), (0, 0, 0), 60, R.WARM if not cold else (0.7, 0.85, 1.0), 1.2)
    R.area((0, -3.0, -1.6), (0, 0, -1.5), 30, (0.9, 0.9, 1.0), 1.6)
    R.backdrop((0, 3.2, 0), 2.4, warm=(0.075, 0.034, 0.012) if not cold else (0.018, 0.040, 0.075))
    R.camera([(-0.6, -4.5, 0.15), (-0.3, -4.1, 0.05)], [(0, 0, 0), (0, 0, 0)], lens=48, fstop=0.6, focus=(0, -0.3, 0), frames=frames)


def ions_swim(frames):
    """Hạt mang điện bơi nhanh qua chất lỏng ấm."""
    _ions(frames, False)


def ions_cold(frames):
    """Chất lỏng đặc lại vì lạnh, hạt gần như đứng yên."""
    _ions(frames, True)


def battery_cell(frames):
    """Pin trong suốt: điện vẫn còn đầy bên trong."""
    st = R.solid("cap", (0.60, 0.59, 0.57), rough=0.24, metal=1.0, noise=0.05, scale=80)
    gl = R.solid("glass", (1, 1, 1), rough=0.0, trans=1.0, ior=1.2)
    _lathe([(0.0, 1.15), (0.24, 1.15), (0.24, 1.32), (0.20, 1.34), (0.0, 1.34)], st)
    _lathe([(0.0, 1.17), (0.62, 1.17), (0.66, 1.13), (0.66, 0.98), (0.63, 0.95), (0, 0.95)], st)
    _lathe([(0.0, -1.2), (0.62, -1.2), (0.66, -1.16), (0.66, -1.0), (0.63, -0.97), (0, -0.97)], st)
    _lathe([(0.62, -0.98), (0.64, -0.96), (0.64, 0.94), (0.62, 0.96)], gl).visible_shadow = False
    e = R.solid("charge", (1.0, 0.34, 0.04), glow=1.1)
    R.key_input(e, "Emission Strength", [(f, 1.0 + 0.35 * math.sin(f * 0.22)) for f in range(0, frames + 1, 6)])
    core = _lathe([(0.0, -0.95), (0.54, -0.95), (0.56, -0.92), (0.56, 0.32), (0.54, 0.35), (0.0, 0.35)], e)
    R.key(core, "scale", [(0, (1, 1, 0.97)), (int(frames * 0.5), (1, 1, 1.0)), (frames, (1, 1, 0.98))])
    for z in (-0.52, -0.09, 0.34):
        _lathe([(0.572, z - 0.02), (0.60, z), (0.572, z + 0.02)], st)
    rnd, sp = R.rng(9), R.solid("spark", (1.0, 0.62, 0.22), glow=6)
    for _ in range(46):
        a, z = rnd.uniform(0, 6.28), rnd.uniform(-0.9, 0.2)
        o = R.ball((0.585 * math.cos(a), 0.585 * math.sin(a), z), rnd.uniform(0.006, 0.013), sp, seg=8)
        R.key(o, "location", [(0, z), (frames, z + rnd.uniform(0.1, 0.5))], index=2, ease="LINEAR")
    _table(-1.21)
    _studio(frames, [(-1.0, -5.0, 0.7), (-0.6, -4.6, 0.5)], [(0, 0, 0.02), (0, 0, 0.02)], k=0.6, card=0.8, focus=(0, -0.6, 0))


# ------------------------------------------------------------------ cơ thể: tay, hông, vai
BICEPS = ["long head of right biceps brachii", "short head of right biceps brachii"]
ARM = ["right brachialis", "long head of right triceps brachii", "medial head of right triceps brachii", "lateral head of right triceps brachii"]


def _pick(*names):
    return [n for n in names if n in A._table()]


def _arm(frames, grow, peak):
    """Bắp tay thật dưới lớp da mờ: tín hiệu tới thì cơ co (peak), lớn dần thì phồng ra (grow)."""
    m = muscle_mat("biceps", glow=(1.0, 0.13, 0.03))
    b = A.load(_pick(*BICEPS), m)
    A.load(_pick(*ARM), muscle_mat("arm"))
    A.load(_pick("right humerus", "right radius", "right ulna", "right scapula", "right clavicle"), bone_mat())
    co = [v.co.copy() for v in b.data.vertices]
    c = sum(co, Vector()) / len(co)
    zs = [v.z for v in co]
    lo, hi = min(zs), max(zs)
    b.shape_key_add(name="rest")
    up = b.shape_key_add(name="full")
    for i, v in enumerate(co):                                                   # bụng cơ phồng nhiều nhất ở giữa, hai đầu gân đứng yên
        u = math.sin(math.pi * (v.z - lo) / (hi - lo)) ** 1.6
        up.data[i].co = Vector((c.x + (v.x - c.x) * (1 + grow * u), c.y + (v.y - c.y) * (1 + grow * 1.2 * u) - 0.004 * u, v.z))
    n = 3 if peak else 1
    for k in range(n):
        a, d = int(frames * k / n), frames / n
        for f, s in ((a, 0.0), (a + d * 0.45, 1.0), (a + d * 0.95, 0.15 if peak else 1.0)):
            up.value = s
            up.keyframe_insert("value", frame=int(f))
            R.key_input(m, "Emission Strength", [(int(f), 0.02 + peak * s)])
    at = Vector((c.x, c.y, (lo + hi) / 2 - 0.01))
    sk = A.load("skin", R.ghost("skin", (0.90, 0.80, 0.70), 0.42, 2.0))
    A.keep(sk, lambda q: q.x < (c.x + 0.026 if q.z < at.z + 0.075 else -0.145) and 0.92 < q.z < 1.42)   # dưới nách: chỉ lấy cánh tay, bỏ thân
    R.low_key(at, 0.17, 1.0, side=-1)
    R.backdrop(at + Vector((0, 0.6, 0)), 0.42)
    R.camera([at + Vector((-0.16, -0.78, 0.07)), at + Vector((-0.10, -0.70, 0.04))], [at, at], lens=60, fstop=2.4, focus=at + Vector((0, -0.03, 0)), frames=frames)


def arm_pull(frames):
    """Cùng một bắp tay, kéo mạnh hơn: mỗi nhịp tín hiệu là một lần co."""
    _arm(frames, 0.10, 0.16)


def arm_grow(frames):
    """Bắp tay to dần."""
    _arm(frames, 0.30, 0.0)


def hip_twist(frames):
    """Xương chậu vặn sang một bên theo bước chân."""
    bone = bone_mat()
    root = _empty("hips", (0, 0.02, 0.92))
    hip = A.load(_pick("hip bone", "sacrum", "coccyx"), bone)
    hip.parent, hip.matrix_parent_inverse = root, root.matrix_world.inverted()
    A.load(_pick("lumbar vertebra", "intervertebral disk of lumbar vertebra"), bone)
    bpy.context.view_layer.update()
    hip.matrix_parent_inverse.translation = -root.location
    legs = []
    for s, sg in (("right", -1), ("left", 1)):
        j = _empty(f"hip_{s}", (sg * 0.0877, -0.079, 0.8112))                        # tâm chỏm xương đùi, đo từ lưới
        fe = A.load(_pick(f"{s} femur"), bone)
        fe.parent = j
        fe.matrix_parent_inverse.translation = -j.location
        legs.append((j, sg))
    for f in range(0, frames + 1, 3):
        a = math.sin(f / 30 * 3.2)
        root.rotation_euler = (0, 0, 0.24 * a)
        root.keyframe_insert("rotation_euler", frame=f)
        for j, sg in legs:
            c, s = math.cos(0.24 * a), math.sin(0.24 * a)
            j.location = (sg * 0.0877 * c + 0.099 * s, sg * 0.0877 * s - 0.099 * c + 0.02, 0.8112)
            j.rotation_euler = (-0.30 * a * sg, 0, 0)
            j.keyframe_insert("location", frame=f)
            j.keyframe_insert("rotation_euler", frame=f)
    at = Vector((0, 0.0, 0.93))
    R.low_key(at, 0.24, 1.0, side=-1)
    R.backdrop(at + Vector((0, 0.9, 0)), 0.6)
    R.camera([at + Vector((-0.30, -1.36, 0.22)), at + Vector((-0.20, -1.25, 0.16))], [at, at], lens=62, fstop=3.0, focus=at + Vector((0, -0.08, 0)), frames=frames)


def torso_twist(frames):
    """Lồng ngực và hai tay xoay ngược lại, bù phần vặn của hông."""
    bone = bone_mat()
    piv = _empty("chest", (0, 0.03, 1.2))
    trunk = A.load(_pick("rib", "thoracic vertebra", "body of sternum", "manubrium", "scapula", "clavicle"), bone)
    trunk.parent = piv
    trunk.matrix_parent_inverse.translation = -piv.location
    hum = {}
    for s, sg in (("right", -1), ("left", 1)):
        o = A.load(_pick(f"{s} humerus", f"{s} radius", f"{s} ulna"), bone)
        top = max((v.co for v in o.data.vertices), key=lambda c: c.z)
        j = _empty(f"sh_{s}", Vector(top) - piv.location)
        o.parent = j
        o.matrix_parent_inverse.translation = -Vector(top)
        j.parent = piv
        hum[sg] = j
    for f in range(0, frames + 1, 3):
        a = math.sin(f / 30 * 3.2)
        piv.rotation_euler = (0, 0, -0.20 * a)
        piv.keyframe_insert("rotation_euler", frame=f)
        for sg, j in hum.items():
            j.rotation_euler = (0.50 * a * sg, 0, 0)
            j.keyframe_insert("rotation_euler", frame=f)
    at = Vector((0, 0.0, 1.19))
    R.low_key(at, 0.34, 1.0, side=-1)
    R.backdrop(at + Vector((0, 1.0, 0)), 0.8)
    R.camera([at + Vector((-0.42, -2.0, 0.22)), at + Vector((-0.28, -1.85, 0.14))], [at, at], lens=60, fstop=3.0, focus=at + Vector((0, -0.10, 0)), frames=frames)


CLIPS = {f.__name__: f for f in (
    speed_zero, speed_12, speed_72, rpm_342, cuff_400, incline_1, stopwatch_time, stopwatch_12, pedal_press, brake_disc, wheel_spin, fork_steer, tire_road,
    protractor_38, chalk_45, cannon_fire, blade_ice, spin_top, rope_tight, shoe_ice, shoe_rubber, belt_run, shoes_float, safety_brake, floor_drop, rain_drops,
    drop_splash, umbrella_drops, water_glass, golf_macro, golf_scuffed, dimple_deep, air_smooth, air_dimple, phone_frost, phone_off, phone_warm, ions_swim,
    ions_cold, battery_cell, arm_pull, arm_grow, hip_twist, torso_twist)}
