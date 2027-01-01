"""Phim `mile` — mọi cảnh trong cơ thể: ATP cạn sau vài giây (C03), creatine phosphate chuyền năng lượng (C04), máu đỏ tới muộn (C05), mao mạch thưa hồng cầu (C06), glycogen bị cắt và lactate dồn lại (C07), ty thể trả nợ (C08), tiểu động mạch giãn (C11, C16), tim và động mạch chân (C12), ty thể vào guồng (C13).

Cơ chạy dọc trục z. Một mắt xích cơ dài U = 0,30 đơn vị; phân tử được phóng to nhiều lần cho dễ đọc."""
import math

import body_kit as BK
import downhill_inside as DI
import energy_kit as EK
import numpy as np
import props as Q
from energy_kit import st
from mathutils import Matrix, Vector
from veins_inside import _capillary

FPS = 30
U = DI.U
DARK = (0.012, 0.0055, 0.0050)


def _ramp(g, a, b):
    return st((g - a) / max(1.0, b - a))


def _lights(at=(0, 0, 0), k=1.0):
    x, y, z = at
    BK.lamp((x - 0.55, y - 0.80, z + 0.55), at, 7.5 * k, (1.0, 0.84, 0.68), 0.45)
    BK.lamp((x + 0.65, y + 0.10, z + 0.35), at, 7.0 * k, (0.48, 0.70, 1.0), 0.40)
    BK.lamp((x + 0.35, y - 0.75, z - 0.60), at, 2.2 * k, (1.0, 0.55, 0.36), 0.45)


def _fibres(S, L, *, main=(0.0, 0.0), warmth=lambda _g: 0.25, rows=(1, 2), n=7, top=1.05, wall_y=0.62):
    """Các chuỗi mắt xích thật (đĩa Z, sợi mảnh, sợi dày có đầu myosin) làm bối cảnh; chuỗi chính ở `main`."""
    Q.shared("comb", DI.comb_mesh)
    Q.shared("thick", DI.thick_mesh)
    if main is not None:
        DI.chain(S, "main", n, DI.even(n, L, top=top), at=main, own=DI.hot_mats(S, warmth, "main"))
    DI.crowd_of(S, L, top + 0.05, n=n, rows=rows)
    DI.wall(S, y=wall_y)


def _done(d0=0.75, depth=0.70):
    DI.haze_all(d0, depth)


# ================================================================ C03: vài giây năng lượng có sẵn
def c03_fiber(S):
    """Đầu myosin đang kéo nhờ ATP. Mỗi ATP bật ra một phosphate rồi tối đi; tới "seconds" thì quanh sợi cơ chỉ còn ADP trơ."""
    f0, few, sec, end = S.f("C03", 0), S.f("C03", "few"), S.f("C03", "seconds"), S.f("C03", 1.0)
    S.track("atp", lambda g: EK.drift((-0.030, -0.170, 0.010), 11, 0.006)(g).translation)
    if S.ghost:
        return
    DI.deep(S, 1.1)
    tired = lambda g: _ramp(g, sec, end)   # noqa: E731
    phase = BK.count(lambda g: 95 * (1 - 0.92 * tired(g)), f0 - 5)
    L = lambda g: U * (0.94 - 0.085 * (0.5 - 0.5 * math.cos(math.tau * phase(g))))   # noqa: E731  kéo từng nhịp, chậm dần khi hết ATP
    _fibres(S, L, warmth=lambda g: 0.55 * (1 - tired(g)))
    hit = few + 6
    EK.carrier(S, "hero_atp", "adp", EK.drift((-0.030, -0.170, 0.010), 11, 0.006), 0.0300, leave=hit)
    spots = EK.cloud(46, (0.22, 0.17, 0.40), 4, hole=0.075, at=(0, -0.10, 0), gap=0.055)
    for i, p in enumerate(q for q in spots if (q - Vector((-0.03, -0.17, 0.01))).length > 0.075):
        go = f0 + 10 + (end - 14 - f0) * ((i * 0.618) % 1) ** 0.85
        EK.carrier(S, f"atp{i}", "adp", EK.drift(p, 30 + i, 0.010), 0.0155 + 0.004 * ((i * 0.37) % 1), leave=go)
    _lights((0, -0.05, 0))
    DI.specks(S, 160, (0.4, 0.3, 0.6), (0, -0.05, 0))
    _done()


# ================================================================ C04: nhiên liệu dự phòng
def c04_pc(S):
    """Creatine phosphate (xanh lục) trao phosphate vàng của nó cho ADP: ATP sống lại. Rồi cả đám creatine trao hết sau khoảng mười lăm giây."""
    f0, adds, fif, sec = S.f("C04", 0), S.f("C04", "adds"), S.f("C04", "fifteen"), S.f("C04", "seconds")
    A, B = Vector((-0.012, -0.200, 0.040)), Vector((0.010, -0.200, -0.040))
    S.track("swap", lambda _g: Vector((0.0, -0.20, 0.0)))
    if S.ghost:
        return
    DI.deep(S, 1.1)
    L = lambda g: U * (0.93 - 0.04 * (0.5 - 0.5 * math.cos((g - f0) * 0.22)))   # noqa: E731
    _fibres(S, L, warmth=lambda g: 0.30)
    give = adds - 2
    lean = lambda g: _ramp(g, f0 - 4, give - 8) - 0.8 * _ramp(g, give + 12, give + 34)   # noqa: E731

    def cr_pose(g):
        k = lean(g)
        return Matrix.Translation(A + Vector((-0.034 * (1 - k) - 0.012, 0, 0.030 * (1 - k) - 0.012 * k + 0.002 * math.sin(g * 0.10)))) @ Matrix.Rotation(0.95 + 0.25 * (1 - k), 4, "Y") @ Matrix.Rotation(-0.25, 4, "X")

    def adp_pose(g):
        k = lean(g)
        return Matrix.Translation(B + Vector((0.030 * (1 - k) - 0.012, 0, -0.022 * (1 - k) - 0.004 * math.sin(g * 0.09)))) @ Matrix.Rotation(-0.62 - 0.20 * (1 - k), 4, "Y") @ Matrix.Rotation(0.2, 4, "X")
    size = 0.034
    cr, ad, pi = EK.put("cr_hero", "cr"), EK.put("adp_hero", "adp"), EK.put("pi_hero", "pi")
    S.move(cr, lambda g: cr_pose(g) @ Matrix.Scale(size, 4), scale=True)
    S.move(ad, lambda g: adp_pose(g) @ Matrix.Scale(size, 4), scale=True)

    def pi_pose(g):
        a, b = cr_pose(g) @ (EK.CP3 * size), adp_pose(g) @ (EK.P3 * size)
        u = _ramp(g, give, give + 20)
        p = a.lerp(b, u) + Vector((0.012, -0.012, 0)) * math.sin(math.pi * u)
        return Matrix.Translation(p) @ cr_pose(g).to_3x3().lerp(adp_pose(g).to_3x3(), u).to_4x4() @ Matrix.Scale(size * (1 + 0.18 * math.sin(math.pi * u)), 4)
    S.move(pi, pi_pose, scale=True)
    spots = EK.cloud(60, (0.24, 0.18, 0.42), 9, hole=0.075, at=(0, -0.10, 0), gap=0.052)
    clear = [p for p in spots if math.hypot(p.x, p.z) > 0.105 or p.y > -0.10]
    for i, p in enumerate(clear):
        go = fif - 12 + (sec + 10 - fif) * ((i * 0.618) % 1)
        if i % 3 == 2:
            EK.carrier(S, f"adp{i}", "adp", EK.drift(p, 60 + i, 0.010), 0.0165, join=go + 14)
        else:
            EK.carrier(S, f"cp{i}", "cr", EK.drift(p, 60 + i, 0.010), 0.0185, leave=go)
    _lights((0, -0.08, 0))
    DI.specks(S, 160, (0.4, 0.3, 0.6), (0, -0.05, 0))
    _done()


# ================================================================ C05: oxy tới muộn
def c05_artery(S):
    """Trong động mạch dẫn xuống chân: ban đầu máu thưa và chậm, đám hồng cầu dày mới ùa tới sau, đúng từ "late"."""
    f0, late = S.f("C05", "oxygen"), S.f("C05", "late")
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.008, 0.006), exposure=0.0)
    pts = [(0.10 * math.sin(0.9 * y), y, 0.08 * math.cos(0.7 * y) - 0.08) for y in np.linspace(-2.6, 6.5, 90)]
    BK.wall(Q.tagged("artery"), pts, 0.86, BK.lumen_mat("artery_in", (0.30, 0.026, 0.020), (0.66, 0.150, 0.095), cell=15, bump=0.6), folds=0.030)
    trip = BK.count(lambda g: 60 * (0.45 + 2.6 * _ramp(g, late - 22, late + 6)), f0 - 8)
    BK.blood(S, pts, 0.80, lambda g: -trip(g), n=210, r=0.105, fill=0.88, pale=0, clear=0.42, keep=lambda g: 0.10 + 0.90 * _ramp(g, late - 26, late + 10))
    BK.lamp((0.2, -1.2, 0.45), (0, 1.8, 0), 4, (1.0, 0.86, 0.76), 0.35)
    BK.lamp((-0.35, 1.3, 0.30), (0, 3.2, 0), 1.6, (1.0, 0.72, 0.60), 0.35)
    BK.glow_end((0, 5.6, 0), (0, 0, 0), 9, 0.9)


def _tube_lights():
    BK.lamp((-0.95, -1.45, 0.95), (0, 0, 0), 46, (1.0, 0.86, 0.72), 0.9)
    BK.lamp((1.15, 0.35, 0.75), (0, 0, 0), 46, (0.50, 0.70, 1.0), 0.9)
    BK.lamp((0.75, -1.35, -0.70), (0, 0, 0), 12, (1.0, 0.52, 0.38), 1.0)


def c06_cap(S):
    """Mao mạch giữa các sợi cơ đang co: chỉ lác đác vài hồng cầu đi qua, chân thiếu oxy."""
    f0 = S.f("C06", "minutes")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.05)
    work = lambda g: 0.5 - 0.5 * math.cos((g - f0) * 0.30)   # noqa: E731
    _capillary(S, lambda g: (g - f0) / FPS * 0.34 + 0.1, name="cap6", n=4, swell=lambda g: 0.30 * work(g))
    _tube_lights()


# ================================================================ C07: đốt đường dự trữ, dồn nợ
def c07_pantry(S):
    """Hạt glycogen giữa các sợi cơ bị cắt dần từng mắt đường; ty thể bên cạnh chưa chạy; phân tử lactate dồn đầy khoảng trống."""
    f0, burn0, wo, debt, end = S.f("C07", 0), S.f("C07", "burn"), S.f("C07", "without"), S.f("C07", "debt"), S.f("C07", 1.0)
    S.track("grain", lambda _g: Vector((-0.02, -0.19, 0.03)))
    if S.ghost:
        return
    DI.deep(S, 1.1)
    L = lambda g: U * (0.92 - 0.05 * (0.5 - 0.5 * math.cos((g - f0) * 0.26)))   # noqa: E731
    _fibres(S, L, main=(0.0, 0.06), warmth=lambda _g: 0.35)
    EK.glycogen(S, "gly", (-0.02, -0.19, 0.03), 0.074, lambda g: 0.88 * _ramp(g, burn0 - 14, end + 16), seed=3, units=460, mol=0.0092)
    for i, (x, y, z, r) in enumerate(((0.17, -0.06, 0.20, 0.050), (-0.20, -0.02, -0.17, 0.052), (0.15, 0.0, -0.24, 0.046))):
        EK.glycogen(S, f"gl{i}", (x, y, z), r, lambda g, i=i: 0.85 * _ramp(g, burn0 + 8 * i, end + 10), seed=20 + i, units=150, mol=0.0092)
    EK.mito(S, "idle", (0.185, 0.03, -0.02), 0.135, lambda _g: 0.0, rot=(0.05, 0.10, -0.25))
    spots = EK.cloud(120, (0.24, 0.13, 0.40), 14, hole=0.0, at=(0, -0.12, 0), gap=0.026)
    spots.sort(key=lambda p: p.z)
    n = 0
    for i, p in enumerate(spots):
        if (p - Vector((-0.02, -0.19, 0.03))).length < 0.085 or p.y < -0.235:
            continue
        born = wo + (debt + 16 - wo) * ((i * 0.618) % 1)
        src = Vector((-0.02, -0.19, 0.03)) + (p - Vector((-0.02, -0.19, 0.03))).normalized() * 0.06
        d, ob = EK.drift((0, 0, 0), 200 + i, 0.006), EK.put(f"lac{n}", "lac")

        def pose(g, p=p, src=src, born=born, d=d):
            u = 1 - math.exp(-max(0.0, g - born) / 9.0)
            return Matrix.Translation(src.lerp(p, u)) @ d(g) @ Matrix.Scale(max(1e-5, 0.0165 * _ramp(g, born, born + 6)), 4)
        S.move(ob, pose, scale=True)
        n += 1
    _lights((0, -0.08, 0))
    _done()


# ================================================================ ty thể làm việc
def _powerhouse(S, on, o2_from, *, lactate=None, make=True, n_o2=46):
    """Ty thể xẻ đôi giữa các sợi cơ: khí oxy bơi vào (trái), ATP mới đi ra (phải). lactate = khung bắt đầu dọn nợ."""
    EK.mito(S, "power", (0.0, -0.115, 0.0), 0.155, on, rot=(0.06, 0.10, 0.0))
    EK.mito(S, "powerb", (0.255, 0.10, 0.20), 0.13, lambda g: 0.8 * on(g - 5), rot=(0.0, -0.10, -0.35), detail=False)
    EK.mito(S, "powerc", (-0.255, 0.08, -0.23), 0.13, lambda g: 0.8 * on(g - 9), rot=(0.0, 0.08, 0.35), detail=False)
    rnd = np.random.RandomState(5)
    for i in range(n_o2):                                                          # O2: từ mao mạch bên trái trôi vào nếp gấp
        p0 = Vector((-0.30 - 0.05 * rnd.rand(), rnd.uniform(-0.24, -0.02), rnd.uniform(-0.30, 0.34)))
        p1 = Vector((rnd.uniform(-0.035, 0.015), -0.150, rnd.uniform(-0.115, 0.115)))
        t0, life, spin = o2_from + i * 2.1 - 22 + rnd.uniform(-3, 3), rnd.uniform(46, 62), EK.drift((0, 0, 0), 400 + i, 0.005, 1.3)
        ob = EK.put(f"o2_{i}", "o2")

        def go(g, p0=p0, p1=p1, t0=t0, life=life, spin=spin):
            u = (g - t0) / life
            e = st(u)
            mid = (p0 + p1) / 2 + Vector((0, -0.05, 0))
            p = p0 * (1 - e) ** 2 + mid * 2 * e * (1 - e) + p1 * e ** 2
            return Matrix.Translation(p) @ spin(g) @ Matrix.Scale(max(1e-5, 0.0098 * _ramp(u, 0.0, 0.12 + 1e-3) * (1 - _ramp(u, 0.88, 1.0))) if 0 < u < 1 else 1e-5, 4)
        S.move(ob, go, scale=True)
    if make:
        for i in range(20):                                                        # ATP mới: rời ty thể sang phải, tới sợi cơ
            t0 = o2_from + 26 + i * 5.0
            p0, p1 = Vector((0.045, -0.165, rnd.uniform(-0.10, 0.10))), Vector((0.21 + 0.08 * rnd.rand(), rnd.uniform(-0.20, -0.06), rnd.uniform(-0.26, 0.28)))
            d = EK.drift((0, 0, 0), 700 + i, 0.004, 0.7)
            EK.carrier(S, f"new{i}", "adp", lambda g, p0=p0, p1=p1, t0=t0, d=d: Matrix.Translation(p0.lerp(p1, 1 - math.exp(-max(0.0, g - t0) / 26.0))) @ d(g), 0.0165, shown=lambda g, t0=t0: _ramp(g, t0, t0 + 8))
    if lactate is not None:
        for i, p in enumerate(EK.cloud(74, (0.26, 0.10, 0.36), 31, at=(0, -0.13, 0), gap=0.034)):
            if math.hypot(p.x, p.y + 0.115) < 0.085 and abs(p.z) < 0.17:
                continue
            t0, d = lactate + 58 * ((i * 0.618) % 1), EK.drift((0, 0, 0), 900 + i, 0.006)
            ob = EK.put(f"lact{i}", "lac")
            goal = Vector((0.0, -0.150, max(-0.11, min(0.11, p.z * 0.5))))

            def clean(g, p=p, t0=t0, d=d, goal=goal):
                e = st((g - t0) / 26.0)
                return Matrix.Translation(p.lerp(goal, e)) @ d(g) @ Matrix.Scale(max(1e-5, 0.0150 * (1 - _ramp(e, 0.80, 1.0))), 4)
            S.move(ob, clean, scale=True)


def c08_in(S):
    """Sau khi dừng: vẫn thở dốc để oxy vào ty thể, lactate được đưa vào và dọn dần, năng lượng nạp lại."""
    f0, stop = S.f("C08", "puffing"), S.f("C08", "stop")
    if S.ghost:
        return
    DI.deep(S, 1.1)
    _fibres(S, lambda _g: U * 0.96, main=(0.0, 0.10), warmth=lambda _g: 0.06)
    _powerhouse(S, lambda g: 0.35 + 0.65 * _ramp(g, f0 - 4, stop), f0 - 30, lactate=f0 - 10)
    _lights((0, -0.08, 0))
    _done()


def c13_in(S):
    """Oxy đuổi kịp: từng đàn O2 đổ vào ty thể, nếp gấp ấm dần lên, ATP mới đi ra không ngớt."""
    f0, c, up = S.f("C13", 0), S.f("C13", "catches"), S.f("C13", "up")
    if S.ghost:
        return
    DI.deep(S, 1.15)
    L = lambda g: U * (0.92 - 0.05 * (0.5 - 0.5 * math.cos((g - f0) * 0.24)))   # noqa: E731
    _fibres(S, L, main=(0.0, 0.10), warmth=lambda g: 0.15 + 0.35 * _ramp(g, c, up + 10))
    _powerhouse(S, lambda g: 0.10 + 0.90 * _ramp(g, c - 8, up + 8), f0 - 14, n_o2=60)
    _lights((0, -0.08, 0))
    _done()


# ================================================================ mạch máu mở ra
def _open(S, sq, name, seed, r=0.36, n=95):
    ys, way, d = np.linspace(-0.9, 2.5, 60), {}, 0.0
    BK.arteriole(S, sq, r=r)
    for g in range(int(S.film[0]) - 3, int(S.film[-1]) + 4):                       # lòng mạch rộng ra thì dòng máu mạnh lên
        way[g] = d
        d += 0.012 + 0.046 * (1 - sq(g))
    lo, hi = min(way), max(way)
    BK.blood(S, np.stack([0 * ys, ys, 0 * ys], -1), r * 0.86, lambda g: way[max(lo, min(hi, int(round(g))))], n=n, r=0.047, seed=seed, name=name, fill=0.84, pale=0, clear=0.45, narrow=lambda g: 1 - 0.42 * sq(g))
    BK.bed(S, y=1.5, z=(-3.0, 2.4), wide=2.2, seed=12, fat=0, webs=0)
    BK.lamp((1.0, -1.35, 1.10), (0, 0.3, 0), 60, (1.0, 0.86, 0.72), 0.9)
    BK.lamp((-1.25, 0.9, 0.95), (0, 0.6, 0), 55, (0.52, 0.72, 1.0), 0.8)
    a = np.linspace(0, math.tau, 48, endpoint=False)                               # đáy tối của lòng mạch: che thớ cơ hậu cảnh cắt ngang qua lòng ống
    BK.mesh(f"{name}_end", np.stack([0.37 * np.cos(a), 0 * a + 1.42, 0.37 * np.sin(a)], -1), [tuple(range(48))], Q.col(f"{name}_dark", (0.010, 0.0015, 0.0015), rough=0.9))
    BK.glow_end((0.0, 1.36, 0.0), (0, 0, 0), 0.9, 0.3)


def c11_valve(S):
    """Tiểu động mạch trong cơ chân: vòng cơ trơn đang siết, buông lỏng từ từ, lòng mạch rộng gần gấp đôi, máu ùa qua."""
    v, o = S.f("C11", "vessels"), S.f("C11", "wide")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    _open(S, lambda g: 0.95 * (1 - _ramp(g, v - 6, o + 8)) + 0.03 * math.sin(g * 0.3) ** 2, "open11", 23)


def c16_in(S):
    """Khởi động nhẹ: cũng mạch đó mở sẵn từ trước, nhìn từ góc khác, máu chạy đều."""
    f = S.f("C16", "before")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    _open(S, lambda g: 0.60 * (1 - _ramp(g, f - 10, f + 20)) + 0.02 * math.sin(g * 0.3) ** 2, "open16", 29, n=105)


# ================================================================ C12: tim và dòng máu xuống chân
def c12_heart(S):
    """Quả tim người đập nhanh lúc gắng hết sức."""
    f0 = S.f("C12", 0)
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    n = BK.count(172, f0 - 6)
    BK.heart(S, lambda g: BK.beats(n(g), 0)[0], lambda g: BK.beats(n(g), 0)[1], at=(0.0, 0.0, 0.0), size=5.0)
    BK.bed(S, y=0.95, z=(-1.3, 1.4), wide=1.4, seed=5, fat=0, webs=0)
    BK.lamp((-0.95, -1.55, 1.0), (0, 0, 0), 66, (1.0, 0.86, 0.72), 1.0)
    BK.lamp((1.15, 0.55, 0.80), (0, 0, 0), 64, (0.52, 0.72, 1.0), 0.9)
    BK.lamp((0.75, -1.45, -0.75), (0, 0, 0), 12, (1.0, 0.50, 0.36), 1.0)


def c12_flow(S):
    """Động mạch xuống cơ: từ dòng thưa lúc nghỉ, máu dồn lên dày đặc và lao nhanh theo từng nhịp tim ở chữ "ten"."""
    f0, ten = S.f("C12", "get"), S.f("C12", "ten")
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.008, 0.006), exposure=0.0)
    on = lambda g: _ramp(g, ten - 10, ten + 14)   # noqa: E731
    beat = lambda g: math.exp(-(((g - ten) / FPS * 2.8) % 1.0) * 4.0)   # noqa: E731
    pts = [(0.10 * math.sin(0.9 * y), y, 0.08 * math.cos(0.7 * y) - 0.08) for y in np.linspace(-2.6, 6.5, 90)]
    w = BK.wall(Q.tagged("artery12"), pts, 0.86, BK.lumen_mat("artery12_in", (0.30, 0.026, 0.020), (0.66, 0.150, 0.095), cell=15, bump=0.6), folds=0.030, seed=8)
    co = np.array([v.co for v in w.data.vertices])
    mid = np.repeat(np.array(pts), len(co) // len(pts), 0)
    BK.shape(S, w, "pulse", mid + (co - mid) * 1.08, lambda g: beat(g) * (0.3 + 0.7 * on(g)))
    trip = BK.count(lambda g: 60 * (0.35 + 3.4 * on(g)) * (0.6 + 1.0 * beat(g)), f0 - 8)
    BK.blood(S, pts, 0.80, trip, n=250, r=0.105, seed=17, fill=0.88, pale=0, clear=0.42, keep=lambda g: 0.10 + 0.90 * on(g))
    BK.lamp((0.2, -1.2, 0.45), (0, 1.8, 0), 15, (1.0, 0.86, 0.76), 0.35)
    BK.lamp((-0.35, 1.3, 0.30), (0, 3.2, 0), 10, (1.0, 0.72, 0.60), 0.35)
    BK.glow_end((0, 5.6, 0), (0, 0, 0), 24, 0.9)


STAGES = {f.__name__: f for f in (c03_fiber, c04_pc, c05_artery, c06_cap, c07_pantry, c08_in, c11_valve, c12_heart, c12_flow, c13_in, c16_in)}
