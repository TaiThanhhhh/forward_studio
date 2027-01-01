"""D-070 — máy lao một mạch từ ngoài vào trong cơ thể, không thấy chỗ cắt.

Nửa ngoài (sân khấu có người): `S.track("dive", dive.into(...))`: máy lao tới da theo cấp số nhân, nên mắt thấy tốc độ phóng to đều, tới khi da
kín khung hình. Nửa trong (sân khấu giải phẫu): `dive.through(...)` dựng đúng mảng da đó rồi lớp mỡ, màng liên kết, cơ; mô bị ống kính rẽ sang hai
bên, lướt qua sát máy, rồi mới tới nơi. Hai nửa nối nhau cùng khoảng cách, cùng tốc độ, cùng màu da. Góc máy của cả hai nửa bám "@dive"."""
import math

import beats
import figure as F
import inner
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector

NEAR = 0.014                                                                       # mét: máy cách da bao nhiêu lúc đổi sang nửa trong


def into(point, normal, start, f0, f1, *, near=NEAR):
    """Nửa ngoài: hàm(khung) → chỗ đặt máy. point(khung), normal(khung) = điểm trên da và hướng ra ngoài da; start = chỗ máy đang đứng ở khung f0.

    Mốc cuối f1 = khung ĐẦU của nửa trong. Nhìn vào "@door" (đặt S.track("door", point))."""
    def at(g):
        p, n, a = Vector(point(g)), Vector(normal(g)).normalized(), Vector(start)
        t = min(1.0, max(0.0, (g - f0) / (f1 - f0)))
        t = t * t * (1.6 - 0.6 * t)                                                # rời chỗ êm, càng gần càng giữ tốc độ phóng đều
        far = a - p
        turn = far.normalized().slerp(n, beats.ease(min(1.0, t * 1.25)))
        return p + turn * near * (far.length / near) ** (1 - t)
    return at


def torch(S, track, point, f0, f1, *, power=0.02):
    """Nửa ngoài: đèn nhỏ cạnh ống kính sáng dần khi máy áp sát, để chỗ da sắp đi qua không chìm trong bóng. power tính cho khoảng cách NEAR."""
    lit = R.area((0, 0, 0), (0, 0, 1), 1.0, (1.0, 0.93, 0.86), 0.03)
    lit.visible_camera = False

    def put(g):
        p, c = Vector(point(g)), Vector(track(g))
        d = c - p
        side = d.orthogonal().normalized()
        at = c + d * 0.4 + side * d.length * 0.9
        return Matrix.Translation(at) @ (p - at).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    S.move(lit, put)
    S.value(lit.data, "energy", lambda g: power * beats.ease((g - f0) / max(1, (f1 - f0) * 0.75)) * min(1.0, (Vector(track(g)) - Vector(point(g))).length / NEAR) ** 2)
    return lit


class Shaft:
    """Ống đi của máy trong nửa trong: gốc ở chỗ máy dừng, trục hướng ngược về phía da."""

    def __init__(self, stop, aim, size, f0, f1, unit, near):
        self.stop, self.out = Vector(stop), (Vector(stop) - Vector(aim)).normalized()
        self.f0, self.f1, self.size = f0, f1, size
        self.skin = 1.45 * size                                                    # da cách chỗ dừng bao xa
        self.top = self.skin + near * unit
        self.q = self.out.to_track_quat("Z", "Y").to_matrix()

    def depth(self, g):
        """Máy còn cách chỗ dừng bao xa (âm = đã trôi thêm vào trong)."""
        n = self.f1 - self.f0
        t = (g - self.f0) / n
        if t <= 0:
            return self.top * (1 - 0.055 * t * n / 3)
        slow = 0.0016 * self.size
        if t >= 1:
            return -slow * (g - self.f1)
        return self.top * (1 - 0.10 * t - 0.90 * (1 - (1 - t ** 1.35) ** 2.2))     # qua da chậm, tăng tốc giữa đường, tới nơi thì hãm

    def cam(self, g):
        return self.stop + self.out * self.depth(g)


def _sheet(S, sh, name, at, mat, *, wide=2.2, oval=1.0, tilt=0.0, bumps=None, curl=0.5, gap=0.24, soft=0.0, seed=1, reach=0.46, na=150, nr=56):
    """Một lớp mô: lưới tròn có tâm ở trục máy. Máy tới gần thì mô rẽ ra như bị ống kính đẩy (giữ diện tích), mép cuộn theo hướng đi."""
    rnd, u = np.random.RandomState(seed), sh.size
    a = np.linspace(0, math.tau, na, endpoint=False)
    r0 = (np.linspace(0.0, 1.0, nr) ** 1.7) * wide * u
    rag = 1 + sum(rnd.uniform(0.03, 0.14) / k ** 0.5 * np.sin(k * a + rnd.uniform(0, 6)) for k in (2, 3, 5, 7, 11, 17))
    RR, AA = np.meshgrid(r0, a, indexing="ij")
    flat = np.stack([RR * np.cos(AA), RR * np.sin(AA)], -1)
    relief = bumps(flat.reshape(-1, 2), rnd).reshape(RR.shape) if bumps else np.zeros_like(RR)
    co, si = math.cos(tilt), math.sin(tilt)
    ea = np.cos(AA) * co + np.sin(AA) * si                                          # khe dài theo thớ
    shape = rag[None] * (oval ** (ea * ea * 2 - 1))

    def fn(g):
        d = (sh.depth(g) - at) / u                                                  # máy còn cách lớp này (phần của size)
        k = min(1.0, max(0.0, (reach - d) / reach))                               # còn cách `reach` thì mô bắt đầu hé
        hole = gap * u * k ** 1.25 * shape + 1e-4 * u
        rr = np.sqrt(RR ** 2 + hole ** 2)
        lip = np.exp(-((rr - hole) / (0.55 * gap * u)) ** 2) * k
        x, y = rr * np.cos(AA), rr * np.sin(AA)
        z = at + relief * (1 - 0.3 * lip) - curl * gap * u * lip * k
        return (np.stack([x, y, z], -1).reshape(-1, 3) @ np.array(sh.q).T) + np.array(sh.stop)
    i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing="ij")
    j2 = (j + 1) % na
    faces = np.stack([i * na + j, (i + 1) * na + j, (i + 1) * na + j2, i * na + j2], -1).reshape(-1, 4)
    import belly_water as W  # noqa: PLC0415
    ob = W.morph(S, Q.tagged(name), fn, faces, mat, shadow=True)
    inner.write(ob, "rest", np.concatenate([flat.reshape(-1, 2), relief.reshape(-1, 1)], 1) * 0.1 / u + np.array((0.24, -0.05, 0.95)), "FLOAT_VECTOR")
    if soft:
        ob.modifiers.new("thick", "SOLIDIFY").thickness = soft * u
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


def _pores(p, rnd):
    """Mặt da nhìn sát: rãnh chéo thành ô nhỏ."""
    out = np.zeros(len(p))
    for _ in range(16):
        a = rnd.choice((0.5, -0.6, 1.9)) + rnd.normal(0, 0.16)
        out += 0.0016 * np.abs(np.sin((p[:, 0] * math.cos(a) + p[:, 1] * math.sin(a)) * rnd.uniform(26, 60) + rnd.uniform(0, 6)))
    return out


def _lobes(u):
    """Mỡ: thuỳ phồng nằm sát nhau, không đều."""
    def fn(p, rnd):
        from mathutils.kdtree import KDTree  # noqa: PLC0415
        n = 900
        c = rnd.uniform(-2.2 * u, 2.2 * u, (n, 2))
        t = KDTree(n)
        for i, q in enumerate(c):
            t.insert((q[0], q[1], 0), i)
        t.balance()
        out = np.empty(len(p))
        for i, (x, y) in enumerate(p):
            near = t.find_n((x, y, 0), 2)
            out[i] = min(1.0, (near[1][2] - near[0][2]) / (0.075 * u))
        return 0.085 * u * np.sqrt(np.clip(out, 0, 1))
    return fn


def _bundles(u, tilt):
    """Bó cơ: gờ dài song song, to nhỏ không đều."""
    def fn(p, rnd):
        v = -p[:, 0] * math.sin(tilt) + p[:, 1] * math.cos(tilt)
        w = p[:, 0] * math.cos(tilt) + p[:, 1] * math.sin(tilt)
        v = v + 0.03 * u * np.sin(2.1 * w / u + 1)
        return 0.030 * u * np.abs(np.sin(v / (0.060 * u))) ** 0.6 + 0.007 * u * np.abs(np.sin(v / (0.014 * u) + 1))
    return fn


def _strands(S, sh, at, mat, n=46, gap=0.20, seed=7):
    """Sợi màng mảnh bắc ngang đường đi: căng ra, rẽ sang hai bên rồi lướt qua ống kính."""
    import belly_water as W  # noqa: PLC0415
    rnd, u, m, k_ = np.random.RandomState(seed), sh.size, 26, 5
    rows = []
    for _ in range(n):
        a, off = rnd.uniform(0, math.pi), rnd.normal(0, 0.30) * u
        t = np.linspace(-1.1, 1.1, m) * u
        x = t * math.cos(a) - off * math.sin(a) + 0.02 * u * np.sin(4 * t / u + rnd.uniform(0, 6))
        y = t * math.sin(a) + off * math.cos(a)
        z = at + rnd.uniform(-0.10, 0.10) * u + 0.05 * u * np.sin(3 * t / u + rnd.uniform(0, 6))
        rows.append((np.stack([x, y, z], 1), rnd.uniform(0.0012, 0.0045) * u))
    c, th = np.stack([r[0] for r in rows]), np.array([r[1] for r in rows])
    ang = np.linspace(0, math.tau, k_, endpoint=False)

    def fn(g):
        p = c.copy()
        d = (sh.depth(g) - p[:, :, 2]) / u
        k = np.clip((0.5 - d) / 0.5, 0, 1)
        r = np.hypot(p[:, :, 0], p[:, :, 1])
        grow = np.sqrt(r ** 2 + (gap * u * k) ** 2) / np.maximum(r, 1e-5)
        p[:, :, :2] *= grow[:, :, None]
        p[:, :, 2] -= 0.18 * u * k * np.exp(-(r / (0.3 * u)) ** 2)
        d1 = np.gradient(p, axis=1)
        d1 /= np.maximum(np.linalg.norm(d1, axis=2, keepdims=True), 1e-9)
        s1 = np.cross(d1, (0, 0, 1.0))
        s1 /= np.maximum(np.linalg.norm(s1, axis=2, keepdims=True), 1e-9)
        s2 = np.cross(d1, s1)
        ring = p[:, :, None] + (s1[:, :, None] * np.cos(ang)[None, None, :, None] + s2[:, :, None] * np.sin(ang)[None, None, :, None]) * th[:, None, None, None]
        return (ring.reshape(-1, 3) @ np.array(sh.q).T) + np.array(sh.stop)
    f = []
    for i in range(n):
        for j in range(m - 1):
            for q in range(k_):
                b, q2 = (i * m + j) * k_, (q + 1) % k_
                f.append((b + q, b + k_ + q, b + k_ + q2, b + q2))
    return W.morph(S, Q.tagged("dive_web"), fn, np.array(f), mat)


def through(S, f0, f1, stop, aim, *, tone="#c08a64", size=1.0, unit=10.0, near=NEAR, tilt=0.5, layers=("fat", "web", "muscle"), lamp=1.0):
    """Nửa trong: từ da tới chỗ máy dừng `stop` (nhìn về `aim`) trong các khung f0..f1. Gọi cả khi S.ghost (đặt track), lưới chỉ dựng khi thật.

    size = khoảng cách điển hình từ máy tới vật chính (đơn vị của sân khấu); unit = số đơn vị cho một mét."""
    sh = Shaft(stop, aim, size, f0, f1, unit, near)
    S.track("dive", sh.cam)
    if S.ghost:
        return sh
    u = size
    # da trong sân khấu phóng to ăn sáng nhiều hơn da người ngoài: hạ màu cho hai nửa khớp nhau (đo ở khung nối)
    hide = F.skin_mat(tuple(c * k for c, k in zip(R.hexlin(tone), (0.38, 0.27, 0.18), strict=False)))
    hide.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.12
    _sheet(S, sh, "dive_skin", sh.skin, hide, bumps=_pores, gap=0.15, curl=0.6, soft=0.012, seed=2, reach=near * unit / u)
    if "fat" in layers:
        fat = R.flesh(Q.tagged("dive_fat"), (0.66, 0.36, 0.075), (0.97, 0.72, 0.26), scale=22 / u, bump=0.14, dist=0.003 * u, sss_scale=0.035 * u, wet=0.8, rough=0.24)
        for i, (z, s) in enumerate(((1.24, 3), (1.08, 4))):
            _sheet(S, sh, f"dive_fat{i}", z * u, fat, bumps=_lobes(u), gap=0.25, curl=0.5, soft=0.03, seed=s)
    if "web" in layers:
        web = R.flesh(Q.tagged("dive_webm"), (0.55, 0.40, 0.32), (0.92, 0.80, 0.70), scale=120 / u, bump=0.2, dist=0.001 * u, sss_scale=0.006 * u, wet=0.8, rough=0.3)
        _strands(S, sh, 0.90 * u, web)
    if "muscle" in layers:
        for i, (z, t, s) in enumerate(((0.72, tilt, 5), (0.50, tilt + 0.25, 6))):
            m = R.flesh(Q.tagged(f"dive_mus{i}"), (0.20, 0.018, 0.014), (0.52, 0.085, 0.060), scale=18 / u, bump=0.25, dist=0.003 * u, sss_scale=0.03 * u, wet=0.75, rough=0.3)
            _sheet(S, sh, f"dive_muscle{i}", z * u, m, bumps=_bundles(u, t), oval=1.9, tilt=t, gap=0.20, curl=0.4, soft=0.03, seed=s)
    lit = R.area((0, 0, 0), (0, 0, 1), 1.0, (1.0, 0.86, 0.72), 0.30 * u)            # đèn nhỏ cạnh ống kính, tắt dần khi tới nơi
    lit.visible_camera = False
    look = (-sh.out).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    side = Vector(sh.q @ Vector((0.22, 0.26, 0.10))) * u
    S.move(lit, lambda g: Matrix.Translation(sh.cam(g) + side) @ look)
    S.value(lit.data, "energy", lambda g: lamp * u * u * (0.50 + 4.0 * beats.ease((g - f0 - 3) / 12)) * (1 - beats.ease((g - f1 + 8) / 16)))
    return sh

