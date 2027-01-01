"""Phim `twitch`: bên trong cơ thể (C05–C08): cơ thả lỏng, thân não, mạng neuron, một neuron bắn lệch, tuỷ sống."""
import math

import body_kit as BK
import neuro_kit as NK
import numpy as np
import props as Q
import rig as R
import tunnel as T
from mathutils import Matrix

FPS = 30
CALM, HOT = (0.30, 0.62, 1.0), (1.0, 0.50, 0.12)                                   # xanh = nhịp ngủ, cam = tín hiệu lạc
SPACE = (0.006, 0.0065, 0.014)


def ramp(g, a, b):
    x = min(1.0, max(0.0, (g - a) / max(1e-6, b - a)))
    return x * x * (3 - 2 * x)


def _lights(at=(0, 0, 0), key=60, rim=52, warm=(1.0, 0.86, 0.72), cool=(0.42, 0.62, 1.0)):
    x, y, z = at
    BK.lamp((x - 0.95, y - 1.45, z + 0.95), at, key, warm, 0.9)
    BK.lamp((x + 1.15, y + 0.35, z + 0.75), at, rim, cool, 0.9)
    return BK.lamp((x + 0.75, y - 1.35, z - 0.70), at, 12, (0.55, 0.62, 1.0), 1.0)


# ================================================================ C05: bó cơ buông lỏng
def c05(S):
    """Bó sợi cơ đang căng (ngắn, phồng) duỗi dài ra, võng xuống; xung trên dây thần kinh thưa dần rồi tắt."""
    a, go = S.f("C05", 0), S.f("C05", "go")
    if S.ghost:
        return
    BK.dark(S, (0.012, 0.0055, 0.0060), exposure=0.12)
    tone = lambda g: 0.92 * (1 - ramp(g, a + 24, go + 14)) + 0.05 * (1 - ramp(g, a + 10, go)) * math.sin(g * 0.9)  # noqa: E731
    hero, mate = NK.fibre_mat(S, "loose", pitch=0.036, pull=lambda g: 1.1 * tone(g) ** 2), NK.fibre_mat(S, "loose_b", pitch=0.036, dark=(0.16, 0.014, 0.012), light=(0.46, 0.11, 0.075))
    rows = [(0.0, 0.0), (0.05, 0.40), (0.06, -0.41), (0.38, 0.20), (0.40, -0.22), (0.34, 0.62), (0.36, -0.64), (0.76, 0.0), (0.72, 0.44), (0.74, -0.45), (0.10, 0.82), (0.12, -0.84)]
    for i, (y, z) in enumerate(rows):
        obs = NK.fibre(S, f"f{i}", (0, 0, 0), 0.196, hero if i < 3 else mate, half=2.2, axis="X", squeeze=lambda g, i=i: max(0.0, tone(g - 1.5 * (i % 4))), short=0.30, seed=20 + i, nuclei=10 if i < 5 else 3)
        root = Q.empty(Q.tagged(f"f{i}_root"))
        for ob in obs:
            ob.parent = root
        S.move(root, lambda g, y=y, z=z, i=i: Matrix.Translation((0, y * (1 + 0.10 * tone(g)), z * (1 + 0.10 * tone(g)) - 0.035 * (1 - tone(g)) * (1 + 0.4 * math.sin(i * 2.1)))) @ Matrix.Rotation(0.03 * (1 - tone(g)) * math.sin(i * 1.7), 4, "Y"))
    beats = BK.count(lambda g: 150 * max(0.0, 1 - ramp(g, a + 14, go + 6)) + 8, a - 12)
    nm = BK.nerve_mat(S, "motor", HOT, beat=beats, amp=lambda g: 8.0 * (1 - 0.92 * ramp(g, a + 26, go + 8)), spread=1.0, tail=8.0)
    NK.endplate(S, "endplate", (0, 0, 0), nm, r=0.205, frm=(-0.50, -0.80, 1.25))
    _lights((0, -0.1, 0), 70, 58)


# ================================================================ C06, C07: thân não rồi mạng neuron
def c06stem(S):
    """Thân não và tiểu não thật; vùng giữa sáng lên theo nhịp chậm."""
    a, w = S.f("C06", 0), S.f("C06", "brainstem")
    if S.ghost:
        return
    BK.dark(S, SPACE, exposure=0.12)
    on = lambda g: ramp(g, a + 4, w + 4) * (0.72 + 0.28 * math.sin((g - a) * 0.22))  # noqa: E731
    BK.stem(S, on, size=9.0, spot=(0.0, -0.10, 0.02), color=CALM, turn=0.55, spine=False)
    BK.lamp((-0.9, -1.3, 1.0), (0, 0, 0), 60, (1.0, 0.84, 0.70), 0.9)
    BK.lamp((1.2, 0.7, 0.8), (0, 0, 0), 62, (0.42, 0.62, 1.0), 0.8)


SPOTS = [((0.0, 0.0, 0.0), 1.0, 4), ((-0.80, 0.42, 0.52), 0.86, 11), ((0.82, 0.36, 0.40), 0.90, 12), ((-0.66, 0.30, -0.66), 0.84, 13), ((0.74, 0.44, -0.62), 0.88, 14), ((0.06, 0.95, 0.95), 0.90, 15), ((0.02, 1.05, -0.98), 0.90, 16)]


def _net(S, fire, hot):
    """Bảy neuron nối nhau. fire(i, khung) = độ sáng thân i; hot(i) = màu."""
    for i, (p, sz, seed) in enumerate(SPOTS):
        axon = [(0.02, -0.02, -0.5), (0.06 * (-1) ** i, -0.05, -0.95), (0.02, 0, -1.6)] if i == 0 else None
        m = NK.soma_mat(S, f"soma{i}", lambda g, i=i: fire(i, g), hot=hot(i))
        NK.neuron(S, f"n{i}", p, m, size=sz, seed=seed, arms=8, axon=axon, axon_mat=BK.nerve_mat(S, f"ax{i}", hot(i), beat=lambda g: (g - 600) / FPS * 1.2, amp=lambda g: 3.0 * fire(0, g), spread=0.9, tail=9.0) if axon else None)


def _wires(S, name, mat_of):
    """Sợi trục nối từ neuron giữa ra sáu neuron quanh nó; u chạy từ giữa ra ngoài."""
    for i, (p, sz, _s) in enumerate(SPOTS[1:], 1):
        q, d = np.array(p, float), np.array(p, float) / np.linalg.norm(p)
        side = np.cross(d, (0.2, 1, 0.1))
        ctrl = np.array([d * 0.15, d * 0.34 + side * 0.24, q * 0.55 - side * 0.34, q - d * (0.32 * sz) + side * 0.12, q - d * 0.148 * sz])
        u_ = np.linspace(0, 1, 110)[:, None]
        c = sum(math.comb(4, j) * u_**j * (1 - u_) ** (4 - j) * ctrl[j] for j in range(5))              # cong liền một mạch, không gãy góc như ống nước
        c += np.sin(math.pi * u_) * (0.016 * np.sin(u_ * 17 + i * 2.1) * side + 0.012 * np.sin(u_ * 23 + i) * np.cross(d, side))
        T.pipe(f"{name}{i}", c, lambda u, a: 0.0105 * (1 + 2.2 * np.exp(-((u - 0.985) / 0.02) ** 2) + 0.5 * np.exp(-((u - 0.55) / 0.02) ** 2)), mat_of(i), ring=12)


def _pulse(x):
    """Một nhịp mềm: lên trong 1/6 nhịp rồi tắt dần, không nhảy sáng đột ngột (mắt thấy chớp, cổng rung cũng bắt)."""
    x %= 1.0
    return float(ramp(x, 0.0, 0.17)) * math.exp(-max(0.0, x - 0.17) * 3.4) * (1 - float(ramp(x, 0.80, 1.0)))


def c06net(S):
    """Mạng trao tay sang giấc ngủ: các xung rời rạc dần chậm lại và cùng nhịp."""
    n, sl = S.f("C06", "nerves"), S.f("C06", "sleep")
    if S.ghost:
        return
    BK.dark(S, SPACE, exposure=0.12)
    k = lambda g: ramp(g, n + 2, sl)  # noqa: E731
    ph = BK.count(lambda g: 96 - 48 * k(g), n - 20)
    fire = lambda i, g: 0.25 + 0.95 * _pulse(ph(g) + (1 - k(g)) * 0.37 * i)  # noqa: E731
    _net(S, fire, lambda _i: CALM)
    _wires(S, "link", lambda i: BK.nerve_mat(S, f"link{i}", CALM, beat=lambda g, i=i: ph(g) + (1 - k(g)) * 0.37 * i, amp=lambda _g: 5.0, spread=0.8, tail=8.0))
    _lights((0, 0, 0.05), 40, 56)


def c07(S):
    """Một neuron bắn lệch: loé cam, giật, kéo cả cụm theo."""
    s, m = S.f("C07", "some"), S.f("C07", "misfire")
    if S.ghost:
        return
    BK.dark(S, SPACE, exposure=0.12)
    a = S.f("C07", 0)
    slow = lambda g: 0.22 + 0.55 * _pulse((g - a) / FPS * 0.8)  # noqa: E731
    burst = lambda g: ramp(g, s - 3, s + 3) * (0.80 + 0.20 * math.cos((g - s - 3) * 0.24)) * 2.1  # noqa: E731
    late = lambda i, g: ramp(g, m - 1 + 2.2 * i, m + 4 + 2.2 * i) * (0.82 + 0.18 * math.cos((g - m - 4) * 0.22 + 0.9 * i)) * 1.7  # noqa: E731
    _net(S, lambda i, g: max(slow(g) * (1 - ramp(g, s - 6, s - 2)), burst(g)) if i == 0 else max(slow(g) * (1 - ramp(g, m - 2, m + 3)) * 0.6, late(i, g)), lambda _i: HOT)
    _wires(S, "stray", lambda i: BK.nerve_mat(S, f"stray{i}", HOT, beat=lambda g, i=i: max(0.0, (g - m + 9 - 1.3 * i) / FPS * 3.1), amp=lambda g: 8.0 * ramp(g, m - 9, m - 6), spread=0.9, tail=8.0))
    _lights((0, 0, 0.05), 40, 56)


# ================================================================ C08: xung lao xuống tuỷ sống
def c08(S):
    """Cột sống thật với tuỷ sống bên trong; vệt sáng lao từ trên xuống rồi rẽ ra rễ thần kinh."""
    sh, sp, a = S.f("C08", "shoots"), S.f("C08", "spine"), S.f("C08", 0)
    front = lambda g: 1.05 - 2.35 * ((g - sh + 5) / (sp + 14 - sh)) if g > sh - 5 else 1.05  # noqa: E731
    S.track("spark", lambda g: Matrix.Translation((0, 0, max(-1.10, front(g)))).to_translation())
    if S.ghost:
        return
    del a
    import anatomy as A  # noqa: PLC0415
    import inner  # noqa: PLC0415
    BK.dark(S, SPACE, exposure=0.10)
    size = 7.4
    bone = R.flesh(Q.tagged("vertebra"), (0.58, 0.45, 0.32), (0.88, 0.78, 0.62), scale=16, bump=0.45, dist=0.006, rough=0.55, wet=0.28, sss=0.35, sss_scale=0.03)
    disc = R.flesh(Q.tagged("disc"), (0.50, 0.40, 0.38), (0.80, 0.74, 0.70), scale=14, bump=0.3, dist=0.005, rough=0.4, wet=0.6, sss_scale=0.03)
    names = [f"{q} thoracic vertebra" for q in ("second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth")] + [f"{q} lumbar vertebra" for q in ("first", "second", "third")]
    got, spine_at = [], []
    for nm in names:
        try:
            ob = inner.light(A.weld(A.load([nm], bone, name=Q.tagged(nm.replace(" ", "_"))), 0.0002), 9000)
        except Exception as e:  # noqa: BLE001
            print("thiếu đốt:", nm, repr(e)[:80])
            continue
        co = inner.co_of(ob)
        got.append((ob, co))
    allco = np.concatenate([c for _o, c in got])
    mid = (allco.min(0) + allco.max(0)) / 2
    top = float((allco[:, 2].max() - mid[2]) * size) + 0.02                         # tuỷ nằm gọn trong cột sống, hai đầu ra ngoài khung hình
    for ob, co in got:
        q = (co - mid) * size
        ob.data.vertices.foreach_set("co", q.ravel())
        ob.data.update()
        BK.slice_(ob, (0.0, 0, 0), (1, 0, 0), bone)                                # bổ dọc: thấy ống sống bên trong
        band = q[(np.abs(q[:, 0]) < 0.05)]
        ys = np.sort(band[:, 1])
        gap = int(np.argmax(np.diff(ys))) if len(ys) > 5 else 0
        spine_at.append((q[:, 2].mean(), (ys[gap] + ys[gap + 1]) / 2 if len(ys) > 5 else 0.1))
    spine_at.sort()
    zs = np.linspace(-top, top, 200)
    yc = np.interp(zs, [z for z, _y in spine_at], [y for _z, y in spine_at])
    for _ in range(60):
        yc[1:-1] = (yc[:-2] + 2 * yc[1:-1] + yc[2:]) / 4
    path = np.stack([0 * zs, yc, zs], 1)[::-1]
    u_of = lambda g: (top - front(g)) / (2 * top)  # noqa: E731
    cordm = BK.nerve_mat(S, "cord_live", HOT, beat=lambda g: min(0.999, max(0.0, u_of(g))), amp=lambda g: 9.0 * ramp(g, sh - 6, sh - 1), spread=1.0, tail=7.0, base=((0.62, 0.50, 0.42), (0.95, 0.88, 0.78)))
    T.pipe("cord", path, lambda u, a_: 0.052 * (1 + 0.05 * np.sin(3 * a_ + 5 * u)), cordm, ring=40)
    for i, z in enumerate(np.linspace(-top + 0.25, top - 0.10, 13)):
        y0 = float(np.interp(z, zs, yc))
        for s in (-1, 1):
            root = NK.smooth_path([(0, y0, z + 0.10), (s * 0.07, y0 - 0.01, z + 0.03), (s * 0.20, y0 - 0.03, z - 0.07), (s * 0.36, y0 - 0.10, z - 0.26), (s * 0.52, y0 - 0.30, z - 0.55), (s * 0.60, y0 - 0.62, z - 0.86), (s * 0.62, y0 - 0.95, z - 1.10)], 70, 12)
            du = (top - z) / (2 * top)
            m = BK.nerve_mat(S, f"root{i}{s}", HOT, beat=lambda g, du=du: min(0.999, max(0.0, (u_of(g) - du) * 3.0)), amp=lambda g, du=du: 7.0 * (0.02 < (u_of(g) - du) * 3.0 < 0.98), spread=1.0, tail=7.0)
            T.pipe(f"root{i}{s}", root, lambda u, a_: (0.022 + 0.012 * np.exp(-((u - 0.24) / 0.05) ** 2)) * (1 - 0.45 * u), m, ring=16)
    del disc
    BK.lamp((-1.2, -1.2, 0.9), (0, 0, 0), 60, (1.0, 0.86, 0.72), 0.9)
    BK.lamp((1.3, 0.8, 0.4), (0, 0, 0), 66, (0.42, 0.62, 1.0), 0.9)
    BK.lamp((0.6, -1.4, -1.2), (0, 0, -0.6), 16, (0.60, 0.66, 1.0), 0.9)


STAGES = {"loose": c05, "stem": c06stem, "net": c06net, "misfire": c07, "spine": c08}
