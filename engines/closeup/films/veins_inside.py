"""Phim `veins` — mọi cảnh cận cẳng tay và bên trong cơ thể, dựng từ lưới người thật (`veins_real`) và đồ nghề `body_kit`, `neuro_kit`.

Đơn vị: cẳng tay và lát cắt tính bằng mét (đứng dọc, khuỷu ở trên); cảnh trong mạch và khối mô tính theo đơn vị cảnh."""
import math

import body_kit as BK
import neuro_kit as NK
import numpy as np
import props as Q
import rig as R
import tunnel as T
import veins_real as VR
from mathutils import Matrix, Vector
from veins_kit import ANA, LEO, st

FPS = 30
DARK = (0.012, 0.0055, 0.0060)
NAVY = (0.010, 0.012, 0.018)


def _lights(at=(0, 0, 0), key=52, rim=50):
    x, y, z = at
    BK.lamp((x - 0.95, y - 1.45, z + 0.95), at, key, (1.0, 0.86, 0.72), 0.9)
    BK.lamp((x + 1.15, y + 0.35, z + 0.75), at, rim, (0.50, 0.70, 1.0), 0.9)
    BK.lamp((x + 0.75, y - 1.35, z - 0.70), at, 12, (1.0, 0.52, 0.38), 1.0)


# ================================================================ cẳng tay cận cảnh
def _arm(S, name, **kw):
    BK.dark(S, NAVY, exposure=0.05)
    a = VR.forearm(S, name, LEO["skin"], **kw)
    VR.lights()
    return a


def c01_macro(S):
    """Cẳng tay thật: cơ phồng lên, rồi gân xanh nổi thành gờ dưới da."""
    f0, v, p = S.f("C01", 0), S.f("C01", "veins"), S.f("C01", "pop")
    if S.ghost:
        return
    _arm(S, "arm1", swell=lambda g: st((g - f0) / max(1, p - f0)), veins=lambda g: 0.12 + 0.88 * st((g - v + 4) / 14.0))


def c17_loop(S):
    """Khung cuối: gân còn phẳng, cơ phồng trước, gân nổi sau; khớp về khung đầu phim."""
    m, p = S.f("C17", "muscle"), S.f("C17", "pushed")
    if S.ghost:
        return
    _arm(S, "arm17", swell=lambda g: st((g - m + 4) / 14.0), veins=lambda g: 0.10 + 0.90 * st((g - p + 2) / 13.0))


def c14_macro(S):
    """Từ bên ngoài: gờ tĩnh mạch đội da lên đúng lúc "against your skin"."""
    a = S.f("C14", "against")
    if S.ghost:
        return
    _arm(S, "arm14", swell=lambda g: 0.4 + 0.6 * st((g - a + 6) / 14.0), veins=lambda g: 0.25 + 0.80 * st((g - a + 2) / 14.0))


def _wipe(S, name, press, go, stop, color, *, cuff=None, arm=None, enter=None):
    """Ngón này đè giữ gần cổ tay, ngón kia vuốt lên phía khuỷu: đoạn gân giữa hai ngón xẹp và cứ xẹp."""
    prog = lambda g: st((g - go) / max(1.0, stop - go))   # noqa: E731
    a = arm(prog)
    hold, slide = VR.pointing(S, f"{name}_hold", color, "L", cuff=cuff), VR.pointing(S, f"{name}_slide", color, "R", cuff=cuff)

    def at_hold(g):
        p, n = a["on"](-0.02, 0.030 * (1 - st((g - press + 6) / 8.0)) - 0.0012)
        return VR.aim(p, n, (-1.0, -0.10, -0.42), 0.50)

    def at_slide(g):
        u = prog(g)
        off = 1 - st((g - go + 9) / 8.0) + st((g - stop - 5) / 10.0)
        p, n = a["on"](0.06 + 0.98 * u, 0.045 * off - 0.0012)
        return VR.aim(p, n, (1.0, -0.10, -0.30), 0.55)
    gone = Matrix.Translation((0, 0, -5))                                          # enter = khung hai bàn tay mới vào hình (trước đó góc máy khác)
    show = lambda fn: fn if enter is None else (lambda g: fn(g) if g >= enter else gone)   # noqa: E731
    S.move(hold, show(at_hold))
    S.move(slide, show(at_slide))
    return a


def c10_wipe(S):
    """Thí nghiệm tự làm: đè một ngón, vuốt về phía khuỷu, gân nằm phẳng."""
    if S.ghost:
        return
    _wipe(S, "ana", S.f("C10", "press"), S.f("C10", "wipe") + 3, S.f("C10", "elbow") + 6, ANA["skin"], arm=lambda prog: _arm(S, "arm10", swell=lambda _g: 0.7, veins=lambda _g: 1.0, wipe=prog))


# ================================================================ trong động mạch
def _artery(S, shot, word, speed, *, squeeze, n, pulse=0.05):
    f0 = S.f(shot, word)
    beat = lambda g: math.exp(-(((g - f0) / FPS * (2.6 if speed > 2 else 1.1)) % 1.0) * 4.0)   # noqa: E731
    pts = [(0.10 * math.sin(0.9 * y), y, 0.08 * math.cos(0.7 * y) - 0.08) for y in np.linspace(-2.6, 6.5, 90)]
    w = BK.wall(Q.tagged("artery"), pts, 0.86, BK.lumen_mat("artery_in", (0.30, 0.026, 0.020), (0.66, 0.150, 0.095), cell=15, bump=0.6), folds=0.030)
    co = np.array([v.co for v in w.data.vertices])
    mid = np.repeat(np.array(pts), len(co) // len(pts), 0)
    BK.shape(S, w, "pulse", mid + (co - mid) * (1 + pulse), beat)
    trip = BK.count(lambda g: speed * (0.55 + 1.1 * beat(g)) * 60, f0 - 8)          # máu xô theo từng nhịp tim
    BK.blood(S, pts, 0.80, trip, n=n, r=0.105, fill=0.88, pale=0, clear=0.42)
    BK.lamp((0.2, -1.2, 0.45), (0, 1.8, 0), 15, (1.0, 0.86, 0.76), 0.35)
    BK.lamp((-0.35, 1.3, 0.30), (0, 3.2, 0), 10, (1.0, 0.72, 0.60), 0.35)
    BK.glow_end((0, 5.6, 0), (0, 0, 0), 16 + 10 * squeeze, 0.9)


def c02_artery(S):
    """Động mạch lúc rướn hết sức: máu lao đi thành từng đợt dồn."""
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.008, 0.006), exposure=0.0)
    _artery(S, "C02", "blood", 3.0, squeeze=1.0, n=210, pulse=0.075)


def c03_artery(S):
    """Cùng động mạch đó lúc ngồi yên: máu trôi thong thả."""
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.008, 0.006), exposure=0.0)
    _artery(S, "C03", "still", 0.75, squeeze=0.2, n=120, pulse=0.03)


def c04_crush(S):
    """Bó sợi cơ siết lại, phình ngang và ép dẹt động mạch chạy giữa chúng."""
    m, c, v = S.f("C04", "muscles"), S.f("C04", "crush"), S.f("C04", "vessels")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    sq = lambda g: 0.30 * st((g - m) / 10.0) + 0.70 * st((g - c + 3) / (v - c + 8.0))   # noqa: E731
    mat = NK.fibre_mat(S, "crush", pitch=0.036)
    k = 0
    for s in (-1, 1):
        for x, y, r in ((0.40, 0.02, 0.215), (0.62, -0.30, 0.20), (0.80, 0.12, 0.215), (0.56, 0.42, 0.21), (1.02, -0.22, 0.20), (1.20, 0.25, 0.22), (0.98, 0.55, 0.22)):
            k += 1
            obs = NK.fibre(S, f"b{k}", (0, 0, 0), r, mat, half=2.1, squeeze=sq, short=0.26, seed=k, nuclei=5 if y < 0.2 else 0)
            root = Q.empty(Q.tagged(f"b{k}_root"))
            S.move(root, lambda g, s=s, x=x, y=y: Matrix.Translation((s * (x - 0.105 * sq(g) * (1.0 if x < 0.5 else 0.8)), y, 0)))
            for ob in obs:
                ob.parent = root
    for i, x in enumerate((-0.50, -0.05, 0.42)):
        NK.fibre(S, f"back{i}", (x, 0.88, 0), 0.24, mat, half=2.1, squeeze=sq, short=0.2, seed=40 + i, nuclei=0)
    zs = np.linspace(-1.9, 1.9, 120)
    c_ = np.stack([0.02 * np.sin(1.6 * zs), 0.03 * np.cos(1.3 * zs) - 0.02, zs], -1)
    wall = R.flesh(Q.tagged("artery"), (0.40, 0.045, 0.034), (0.76, 0.20, 0.145), scale=13, bump=0.5, dist=0.006, rough=0.32, wet=0.7, sss_scale=0.03)
    ob = T.pipe(Q.tagged("artery"), c_, lambda u, a: 0.185 * T.bumps(R.rng(4), 0.05)(u, a), wall, ring=56)
    co = np.array([q.co for q in ob.data.vertices])
    mid = np.repeat(c_, 56, 0)
    grip = np.exp(-(co[:, 2] / 0.85) ** 6)[:, None]
    d = co - mid
    flat = np.concatenate([d[:, :1] * (1 - 0.66 * grip), d[:, 1:2] * (1 + 0.22 * grip), d[:, 2:]], 1)
    BK.shape(S, ob, "crush", mid + flat, sq)
    red = R.flesh(Q.tagged("vasa"), (0.50, 0.012, 0.010), (0.80, 0.05, 0.035), scale=60, bump=0.1, sss_scale=0.01, wet=0.8)
    rows = BK.tree_on(ob, (0.05, -0.20, 1.2), (0.0, -0.2, 0.2), seed=8, twigs=5, thick=0.0060, lift=0.002)
    vasa = BK.nerves("vasa", rows, red, tips=False)
    q = np.array([p.co for p in vasa.data.vertices])
    g_ = np.exp(-(q[:, 2] / 0.85) ** 6)[:, None]
    cx = np.interp(q[:, 2], zs, c_[:, 0])[:, None]
    BK.shape(S, vasa, "crush", np.concatenate([cx + (q[:, :1] - cx) * (1 - 0.66 * g_), q[:, 1:2] * (1 + 0.22 * g_), q[:, 2:]], 1), sq)
    _lights()


# ================================================================ mao mạch
R_CAP = 0.120


def _capillary(S, flow, *, name="cap", n=15, swell=None, half=2.0, cell=0.118):
    """Mao mạch xẻ dọc giữa các sợi cơ: thành chỉ một lớp tế bào nội mô, nhân phồng vào lòng; hồng cầu gập lại đi hàng một. flow(khung) = quãng đường đã đi."""
    wall_in = BK.lumen_mat(f"{name}_in", (0.60, 0.170, 0.130), (0.90, 0.46, 0.36), cell=9, bump=0.5, dist=0.004)
    rim = R.flesh(Q.tagged(f"{name}_rim"), (0.74, 0.40, 0.33), (0.97, 0.74, 0.62), scale=26, bump=0.2, dist=0.002, wet=0.95, rough=0.2, sss=0.8, sss_scale=0.03, radius=(1, 0.5, 0.35))
    BK.split_vein(name, lambda z: R_CAP * (1 + 0.05 * math.sin(3.1 * z)), -half, half, wall_in, rim, rim, thick=0.016, open_=0.12, n=200, ring=64)
    nuc = R.flesh(Q.tagged(f"{name}_nuc"), (0.22, 0.085, 0.24), (0.48, 0.25, 0.46), scale=40, bump=0.2, dist=0.002, rough=0.35, wet=0.8, sss_scale=0.01)
    rnd = np.random.RandomState(7)
    for i in range(11):
        z, a = -half + 0.2 + i * (2 * half - 0.3) / 11 + rnd.uniform(-0.05, 0.05), rnd.uniform(0.15, math.pi - 0.15)
        k = Q.Kit().ball((0, 0, 0), 0.030, nuc, 20, (1.2, 0.42, 2.7)).ob(Q.tagged(f"{name}_n"))
        k.matrix_world = Matrix.Translation((math.cos(a) * R_CAP * 0.97, math.sin(a) * R_CAP * 0.97, z)) @ Matrix.Rotation(a + math.pi / 2, 4, "Z")
    # hồng cầu ép qua lòng mạch hẹp: đĩa cong thành hình dù, mặt lồi đi trước
    me = BK.rbc(Q.tagged(f"{name}_cell"), BK.red_mat(f"{name}_red", (0.46, 0.010, 0.010), (0.78, 0.060, 0.034)), 1.0, 40)
    co = np.array([v.co for v in me.vertices])
    r2 = np.hypot(co[:, 0], co[:, 1])
    co[:, 2] = co[:, 2] * 1.15 - 0.62 * r2 ** 2.2 + 0.25
    co[:, :2] *= (1 - 0.10 * r2 ** 2)[:, None]
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    gap = 2 * half / n
    for i in range(n):
        ob = Q.put(f"{name}_c{i}", me)
        j, w = rnd.uniform(-0.05, 0.05), rnd.uniform(0, 6)

        def ride(g, i=i, j=j, w=w):
            z = (i * gap + j + flow(g)) % (2 * half) - half
            wob = 0.05 * math.sin(flow(g) * 5 + w)
            fade = BK.s1(half - abs(z), 0.0, 0.12)
            return Matrix.Translation((0.006 * math.sin(w), 0.012, z)) @ Matrix.Rotation(wob * 2, 4, "X") @ Matrix.Rotation(wob, 4, "Y") @ Matrix.Rotation(w, 4, "Z") @ Matrix.Scale(max(1e-4, cell * 0.92 * fade), 4)
        S.move(ob, ride, scale=True)
    fm = NK.fibre_mat(S, f"{name}_fib", pitch=0.034, dark=(0.19, 0.017, 0.014), light=(0.52, 0.130, 0.090))
    grow = swell or (lambda _g: 0.0)
    for i, (x, y, r) in enumerate(((-0.40, 0.10, 0.23), (0.41, 0.13, 0.235), (0.0, 0.42, 0.235), (-0.62, 0.52, 0.24), (0.60, 0.55, 0.24), (-0.90, 0.05, 0.24), (0.92, 0.08, 0.24), (0.0, 0.92, 0.25))):
        obs = NK.fibre(S, f"{name}_f{i}", (0, 0, 0), r, fm, half=half + 0.1, seed=60 + i, nuclei=5 if i < 3 else 0)
        root = Q.empty(Q.tagged(f"{name}_f{i}_root"))
        push = np.array([x, y]) / math.hypot(x, y)
        S.move(root, lambda g, x=x, y=y, r=r, push=push: Matrix.Translation((x + push[0] * 0.10 * r / 0.23 * grow(g), y + push[1] * 0.10 * grow(g), 0)) @ Matrix.Diagonal((1 + 0.22 * grow(g), 1 + 0.22 * grow(g), 1, 1)), scale=True)
        for ob in obs:
            ob.parent = root


def _fluid(S, start, back, *, n=150, name="plasma", seed=3):
    """Huyết tương trong lọt qua khe giữa các tế bào nội mô: giọt nhỏ, trong, ánh vàng rất nhạt. back = True: từ mô chảy ngược vào mạch."""
    water = R.solid(Q.tagged(name), (1.0, 0.93, 0.74), rough=0.03, trans=0.92, ior=1.34, coat=1.0)
    rnd = np.random.RandomState(seed)
    me = {}
    for i in range(n):
        a = rnd.choice([rnd.uniform(-0.14, 0.35), rnd.uniform(math.pi - 0.35, math.pi + 0.14)])   # hai mép xẻ: chỗ khán giả thấy rõ dịch chui ra
        z, size, far = rnd.uniform(-1.2, 1.2), rnd.uniform(0.0055, 0.0140), rnd.uniform(0.12, 0.34)
        key = i % 5
        if key not in me:
            b = R.ball((0, 0, 0), 1.0, water, 20)
            me[key] = b.data
            import bpy  # noqa: PLC0415
            bpy.data.objects.remove(b)
        ob = Q.put(f"{name}{i}", me[key])
        ob.visible_shadow = False
        ph, w, dz = rnd.uniform(0, 1), rnd.uniform(0, 6), rnd.uniform(-0.12, 0.12)

        def go(g, a=a, z=z, size=size, far=far, ph=ph, w=w, dz=dz):
            t = (g - start(g) if callable(start) else g - start) / 46.0 + ph
            on = 0.0 if t - ph < 0 else BK.s1(t - ph, 0, 0.25)
            t %= 1.0
            u = 1 - t if back else t
            r = R_CAP * 0.86 + (far + 0.03) * u ** 0.8
            aa = a + 0.10 * math.sin(3 * u + w)
            y = math.sin(aa) * r * 0.55 - 0.055 * math.sin(math.pi * min(1, u * 1.2))
            squeeze = 1 - 0.55 * math.exp(-((r - R_CAP * 1.05) / 0.020) ** 2)          # đang lách qua khe: thắt nhỏ lại
            fade = BK.s1(t, 0.0, 0.10) * (1 - BK.s1(t, 0.86, 1.0)) * on
            return Matrix.Translation((math.cos(aa) * r, y, z + dz * u)) @ Matrix.Diagonal((1, 1, squeeze, 1)) @ Matrix.Scale(max(1e-4, size * fade * (0.6 + 0.4 * squeeze)), 4)
        S.move(ob, go, scale=True)


def c05_capillary(S):
    """Lách theo hàng hồng cầu trong mao mạch chỉ vừa một tế bào."""
    f0 = S.f("C05", 0)
    flow = lambda g: (g - f0) / FPS * 0.42   # noqa: E731
    S.track("cap_cell", lambda g: Vector((0, 0, -0.75 + flow(g))))
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    _capillary(S, flow, name="cap5")
    _lights((0, 0, 0), 40, 44)


def c06_leak(S):
    """Áp lực ép dịch trong chui qua thành mạch ra ngoài; các sợi cơ quanh đó căng phồng."""
    f0, f_cl, f_m = S.f("C06", 0), S.f("C06", "forces"), S.f("C06", "muscle")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    _capillary(S, lambda g: (g - f0) / FPS * 0.34 + 0.4, name="cap6", swell=lambda g: st((g - f_m + 8) / 30.0))
    _fluid(S, f_cl, False)
    _lights((0, 0, 0), 40, 46)


def c15_return(S):
    """Nghỉ rồi: dịch lách trở lại vào mao mạch, sợi cơ xẹp về cỡ cũ."""
    f0, f_b = S.f("C15", "the"), S.f("C15", "back")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    _capillary(S, lambda g: (g - f0) / FPS * 0.20 + 0.9, name="cap15", swell=lambda g: 1 - st((g - f_b + 10) / 40.0))
    _fluid(S, f0 - 40, True, seed=9)
    _lights((0, 0, 0), 40, 46)


# ================================================================ lát cắt cẳng tay, trong tĩnh mạch, van
Z_CUT = 0.955


def c09_compare(S):
    """Hai khúc cẳng tay thật cắt ngang, lúc nghỉ và lúc bơm cơ: cơ dày hơn, tĩnh mạch vẫn đúng cỡ đó."""
    if S.ghost:
        return
    BK.dark(S, NAVY, exposure=0.1)
    root, spots = VR.stump(S, "rest", (-0.058, 0, 0), Z_CUT)
    _r, spots2 = VR.stump(S, "pump", (0.062, 0, 0), Z_CUT, swell=0.16)
    f = S.f("C09", 0)
    lv = Q.Kit()
    ring = R.solid(Q.tagged("mark"), (0.45, 0.72, 1.0), rough=0.3, glow=3.0)
    for c in (spots[0], spots2[0]):                                                 # cùng một tĩnh mạch ở hai lát: hai vòng đánh dấu bằng nhau
        lv.tube([c + Vector((0.0056 * math.cos(a), 0.0056 * math.sin(a), 0.0024)) for a in np.linspace(0, math.tau, 40)], 0.00035, ring, n=8)
    ob = lv.ob(Q.tagged("marks"))
    S.move(ob, lambda g: Matrix.Translation((0, 0, 0 if g > f + 6 else -9)))
    BK.lamp((-0.30, -0.35, 0.42), (0, 0, 0), 4.2, (1.0, 0.90, 0.78), 0.25)
    BK.lamp((0.38, 0.30, 0.30), (0, 0, 0), 4.4, (0.60, 0.78, 1.0), 0.25)
    BK.lamp((0.0, -0.60, 0.05), (0, 0, -0.05), 1.6, (1.0, 0.80, 0.66), 0.4)


def c09_vein(S):
    """Trong lòng tĩnh mạch: máu sẫm trôi đều về tim."""
    f0 = S.f("C09", "they're")
    if S.ghost:
        return
    BK.dark(S, (0.016, 0.010, 0.022), exposure=0.0)
    pts = [(0.16 * math.sin(0.8 * y), y, 0.12 * math.cos(0.6 * y) - 0.12) for y in np.linspace(-2.6, 6.5, 90)]
    BK.wall(Q.tagged("vein"), pts, 0.98, BK.lumen_mat("vein_in", (0.17, 0.030, 0.060), (0.46, 0.145, 0.190), cell=13, bump=0.5), folds=0.045)
    BK.blood(S, pts, 0.90, lambda g: (g - f0) / FPS * 1.0, n=170, r=0.105, fill=0.88, pale=0, clear=0.42, mat=BK.red_mat("dark_red", (0.20, 0.006, 0.018), (0.42, 0.026, 0.040)))
    BK.lamp((0.2, -1.2, 0.45), (0, 1.8, 0), 15, (1.0, 0.88, 0.84), 0.35)
    BK.lamp((-0.35, 1.3, 0.30), (0, 3.2, 0), 10, (0.80, 0.74, 1.0), 0.35)
    BK.glow_end((0, 5.6, 0), (0, 0, 0), 16, 0.9, (0.75, 0.30, 0.42))


def c11_valve(S):
    """Tĩnh mạch xẻ dọc: van hai lá mở cho máu đi lên, máu vừa tụt lại là hai lá đóng sập."""
    f0, w, b = S.f("C11", 0), S.f("C11", "won't"), S.f("C11", "back")
    if S.ghost:
        return
    BK.dark(S, (0.016, 0.009, 0.016), exposure=0.1)
    shut = lambda g: st((g - w + 1) / 8.0)   # noqa: E731
    open_ = lambda g: max(0.0, (0.90 + 0.08 * math.sin(g * 0.35)) * (1 - shut(g)) + 0.03 * math.sin(max(0, g - w) * 0.9) * math.exp(-max(0, g - w) / 8.0) * shut(g))   # noqa: E731
    rad = lambda z: 0.40 * (1 + 0.24 * math.exp(-((z - 0.30) / 0.26) ** 2) - 0.03 * math.exp(-((z + 0.05) / 0.10) ** 2))   # noqa: E731  xoang phình ngay sau van
    lum = BK.lumen_mat("v11_in", (0.24, 0.045, 0.075), (0.58, 0.20, 0.23), cell=13, bump=0.5)
    rim = R.flesh(Q.tagged("v11_rim"), (0.60, 0.30, 0.30), (0.90, 0.66, 0.62), scale=26, bump=0.25, dist=0.003, wet=0.9, rough=0.24, sss_scale=0.03)
    out = R.flesh(Q.tagged("v11_out"), (0.10, 0.11, 0.28), (0.26, 0.28, 0.50), scale=18, bump=0.35, dist=0.005, wet=0.7, rough=0.34, sss_scale=0.03, radius=(0.5, 0.6, 1.0))
    BK.split_vein("v11", rad, -1.9, 1.9, lum, rim, out, thick=0.055)
    BK.valve(S, -0.05, 0.40, open_, name="v11_valve", front=-0.06)
    back_ = lambda g: -0.16 * math.sin(math.pi * min(1.0, max(0.0, (g - w + 6) / 14.0)))   # noqa: E731
    go = BK.count(lambda g: 0.95 * (1 - shut(g)) * 60, f0 - 6)
    up = lambda g: go(g) + back_(g)   # noqa: E731
    pts = [(0, 0.06, z) for z in np.linspace(-1.85, 1.85, 40)]

    def lane(c, g):
        near = math.exp(-((c[2] - 0.42) / 0.26) ** 2)
        return 1 - near * (0.42 + 0.50 * shut(g))
    BK.blood(S, pts, lambda u: 0.34, up, n=150, r=0.052, fill=0.92, pale=0, lane=lane, clear=0.2, mat=BK.red_mat("v11_red", (0.24, 0.007, 0.018), (0.50, 0.032, 0.040)))
    BK.bed(S, y=0.75, z=(-1.9, 1.9), wide=1.7, seed=11, fat=16, webs=0)
    _lights((0, 0, 0.2), 40, 46)
    _ = b


def c08_scan(S):
    """Ảnh cộng hưởng từ thật của đùi trên màn hình phòng chụp: trước tập và sau tập, cơ đùi trước dày thêm một phần mười."""
    import places  # noqa: PLC0415
    ten = S.f("C08", "ten")
    if S.ghost:
        return
    places.begin(S, far=60.0, exposure=0.15)
    S.sky((0.020, 0.026, 0.034), 0.6)
    frame, desk = Q.col("mon_frame", (0.022, 0.024, 0.028), rough=0.35), Q.col("mon_desk", (0.20, 0.21, 0.22), rough=0.5)
    k = Q.Kit().box((0.74, 0.035, 1.12), (0, 0.030, 0.0), frame, 0.012).box((0.70, 0.004, 1.08), (0, 0.011, 0.0), R.solid(Q.tagged("mon_black"), (0.004, 0.005, 0.006), rough=0.15, coat=0.5), 0.002)
    k.box((2.6, 0.9, 0.04), (0, -0.05, -0.80), desk, 0.008).box((0.10, 0.10, 0.24), (0, 0.10, -0.68), frame, 0.01).box((3.6, 0.05, 3.0), (0, 1.3, 0.2), Q.col("mri_wall2", (0.10, 0.14, 0.17), rough=0.8))
    k.ob("monitor")
    z = 0.700
    glow = lambda nm, v, grain_=0.10: _grey(nm, v, grain_)   # noqa: E731
    mats = {"muscle": glow("mr_muscle", 0.30), "fat": glow("mr_fat", 0.88), "bone": glow("mr_bone", 0.03, 0.02), "marrow": glow("mr_marrow", 0.70), "skin": glow("mr_skin", 0.45), "ves": glow("mr_ves", 0.05, 0.02)}
    edge = R.solid(Q.tagged("mr_edge"), (1.0, 0.50, 0.12), rough=0.5, glow=2.6)
    muscles = [q.strip() for q in VR.LEG_M.split("|")]
    front = {"right rectus femoris", "right vastus lateralis", "right vastus medialis", "right vastus intermedius"}
    femur = VR.cap(VR.load("right femur", mats["bone"]), z, mats["bone"])
    c0 = np.array([v.co for v in femur.data.vertices]).mean(0)
    sk = VR._skin(mats["fat"], lambda c: -0.200 < c.x < -0.012 and z - 0.03 < c.z < z + 0.03, sub=0)
    co = np.array([v.co for v in sk.data.vertices])
    import bpy  # noqa: PLC0415
    bpy.data.objects.remove(sk)
    co = co[(np.abs(co[:, 2] - z) < 0.013) & (co[:, 0] > -0.200)]               # bỏ bàn tay buông cạnh đùi
    th = np.linspace(-math.pi, math.pi, 200, endpoint=False)
    d = co[:, :2] - c0[:2]
    a, rr = np.arctan2(d[:, 1], d[:, 0]), np.linalg.norm(d, axis=1)
    rad = np.array([np.max(rr[np.abs(np.angle(np.exp(1j * (a - t)))) < 0.08], initial=0.0) for t in th])
    rad = np.interp(th, th[rad > 0], rad[rad > 0], period=math.tau)
    for _ in range(8):
        rad = (np.roll(rad, 1) + 2 * rad + np.roll(rad, -1)) / 4
    size, faces = 2.75, {}
    rim = np.stack([np.cos(th) * rad, np.sin(th) * rad], -1)
    c1 = (rim.max(0) + rim.min(0)) / 2                                             # tâm tiết diện đùi nằm giữa màn hình

    def grow(p, k_):
        """Cơ đùi trước dày thêm k_ (diện tích): giãn ra quanh xương đùi, chỉ ở nửa trước."""
        an = np.arctan2(p[:, 1], p[:, 0])
        w = np.exp(-(np.abs(np.angle(np.exp(1j * (an + math.pi / 2 + 0.25)))) / 1.55) ** 6)
        return p * (1 + (math.sqrt(1 + k_) - 1) * w * BK.sm(np.linalg.norm(p, axis=1), 0.010, 0.022) * 1.35)[:, None]

    def put(ob_co, faces_, mat, cx, cz, dy, k_=0.0, anim=None, nm="mr"):
        """Tiết diện (x, y cơ thể) → mặt phẳng màn hình (x ngang, z lên = phía trước đùi)."""
        flat = lambda p: np.stack([cx + (p[:, 0] - c1[0]) * size, np.full(len(p), dy), cz - (p[:, 1] - c1[1]) * size], -1)   # noqa: E731
        ob = BK.mesh(Q.tagged(nm), flat(ob_co), faces_, mat)
        ob.visible_shadow = False
        if anim:
            BK.shape(S, ob, "grow", flat(grow(ob_co, k_)), anim)
        return ob
    rows = [("bone", femur)]
    for q in muscles:
        ob = VR.load(q, mats["muscle"], lambda c: z - 0.03 < c.z < z + 0.03)
        ob = ob and VR.cap(ob, z, mats["muscle"])
        if ob:
            rows.append((q, ob))
    for q in ("right femoral artery", "right femoral vein", "right great saphenous vein", "right deep femoral artery"):
        ob = VR.load(q, mats["ves"], lambda c: z - 0.03 < c.z < z + 0.03)
        ob = ob and VR.cap(ob, z, mats["ves"])
        if ob:
            rows.append(("ves", ob))
    for nm, ob in rows:
        faces[ob.name] = (nm, np.array([v.co for v in ob.data.vertices])[:, :2] - c0[:2], [tuple(p.vertices) for p in ob.data.polygons])
        bpy.data.objects.remove(ob)
    on = lambda g: st((g - ten + 8) / 18.0)   # noqa: E731
    circ = lambda r_: np.stack([np.cos(th) * r_, np.sin(th) * r_], -1)   # noqa: E731
    fan = lambda n: [(j, (j + 1) % n, n) for j in range(n)]   # noqa: E731
    for cz, anim in ((0.27, None), (-0.27, on)):
        for r_, mat, dy in ((rad, mats["skin"], 0.0080), (rad - 0.0022, mats["fat"], 0.0076)):
            put(np.concatenate([circ(r_), [[0, 0]]]), fan(200), mat, 0, cz, dy, 0.10, anim)
        for i, (nm, p, f) in enumerate(faces.values()):
            mat = mats["muscle"] if nm not in ("bone", "ves") else mats[nm]
            put(p, f, mat, 0, cz, 0.0070 - 0.00002 * i, 0.10, anim if nm not in ("bone",) else None)
        r_b = np.linalg.norm(faces[next(iter(faces))][1], axis=1).max()
        put(np.concatenate([circ(np.full(200, r_b * 0.55)), [[0, 0]]]), fan(200), mats["marrow"], 0, cz, 0.0060)
    lead = [p for nm, p, _f in faces.values() if nm in front]                       # đường cam: viền nhóm cơ đùi trước lúc TRƯỚC tập, đặt y nguyên lên ảnh SAU tập
    q = np.concatenate(lead)
    an = np.arctan2(q[:, 1], q[:, 0])
    span = np.linspace(-math.pi + 0.05, -0.05, 90) - 0.25
    line = np.array([np.max(np.linalg.norm(q[np.abs(np.angle(np.exp(1j * (an - t)))) < 0.07], axis=1), initial=0.0) for t in span])
    good = line > 0.02
    span, line = span[good], line[good]
    for _ in range(4):
        line[1:-1] = (line[:-2] + 2 * line[1:-1] + line[2:]) / 4
    for cz in (0.27, -0.27):
        Q.Kit().tube([((math.cos(t) * r_ - c1[0]) * size, 0.004, cz - (math.sin(t) * r_ - c1[1]) * size) for t, r_ in zip(span, line, strict=True)], 0.0016, edge, n=6).ob(Q.tagged("mr_line"))
    BK.lamp((-0.9, -1.2, 0.9), (0, 0, 0), 9, (0.72, 0.85, 1.0), 0.8)
    BK.lamp((1.1, -0.4, 0.5), (0, 0.2, 0), 7, (1.0, 0.84, 0.66), 0.6)


def _grey(name, v, grain_):
    """Điểm ảnh cộng hưởng từ: tự sáng, xám, có hạt nhiễu."""
    m, nt, p = R._nodes(Q.tagged(name))
    c = R._coords(nt)
    no = BK.math_(nt, "ADD", BK.math_(nt, "MULTIPLY", R._noise(nt, c, 420, 2, 0.5), 0.6), BK.math_(nt, "MULTIPLY", R._noise(nt, c, 60, 4, 0.6), 0.4))
    s = BK.math_(nt, "MULTIPLY", BK.math_(nt, "ADD", 1.0, BK.math_(nt, "MULTIPLY", BK.math_(nt, "SUBTRACT", no, 0.5), grain_ * 9)), v * 0.62)
    p.inputs["Base Color"].default_value = (0, 0, 0, 1)
    p.inputs["Emission Color"].default_value = (0.92, 0.97, 1.0, 1)
    p.inputs["Roughness"].default_value = 0.3
    nt.links.new(s, p.inputs["Emission Strength"])
    return m


# ================================================================ khối mô: cơ đẩy tĩnh mạch lên da
def _block(S, shove, *, flow):
    BK.dark(S, (0.016, 0.018, 0.024), exposure=0.1)
    root, path, r = VR.layers(S, shove)
    f0 = S.start if hasattr(S, "start") else 0
    pts = path[2:]
    got = BK.blood(S, pts, r * 0.92, lambda g: (g - f0) / FPS * flow, n=46, r=0.034, fill=0.9, pale=0, clear=0.05, mat=BK.red_mat("blk_red", (0.24, 0.007, 0.018), (0.50, 0.032, 0.040)), name="blk")
    for ob in got:
        ob.parent = root
    BK.lamp((-1.6, -2.0, 1.7), (0, 0, 0), 62, (1.0, 0.88, 0.76), 0.9)
    BK.lamp((1.9, 0.6, 1.5), (0, 0.3, 0.3), 70, (0.58, 0.76, 1.0), 0.8)
    BK.lamp((0.9, -2.2, -0.9), (0, 0, -0.6), 14, (1.0, 0.70, 0.55), 1.0)


def c13_layers(S):
    """Khối mô cắt ra: da, mỡ, tĩnh mạch nằm kẹp giữa, cơ ở dưới."""
    if S.ghost:
        return
    _block(S, lambda _g: 0.0, flow=0.7)


def c14_shove(S):
    """Cơ phồng lên từ dưới, đẩy tĩnh mạch áp sát da, da đội thành gờ."""
    a, b = S.f("C14", "swollen"), S.f("C14", "up")
    if S.ghost:
        return
    _block(S, lambda g: 0.25 * st((g - a + 4) / 14.0) + 0.75 * st((g - b + 16) / 26.0), flow=0.7)


STAGES = {f.__name__: f for f in (c01_macro, c17_loop, c14_macro, c10_wipe, c02_artery, c03_artery, c04_crush, c05_capillary, c06_leak, c15_return, c09_compare, c09_vein, c11_valve, c08_scan, c13_layers, c14_shove)}
