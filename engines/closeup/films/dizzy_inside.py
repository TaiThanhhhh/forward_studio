"""D-057 — sân khấu bên trong cơ thể của phim dizzy (C03, C05, C06, C11, C12, C13, C14)."""
import math

import body_kit as BK
import moves
import numpy as np
import places
import props as Q
import rig as R
from dizzy_kit import (
    BEN_OUT,
    COOL_BLUE,
    FPS,
    TAU,
    dark_world,
    face,
    grain,
    key_light,
    lerp,
    patch_move,
    ramp,
    rim_light,
    xform,
)
from mathutils import Matrix, Vector
from props import Kit, col


# ================================================================ C03a: Trong tĩnh mạch chân & van một chiều
def vein_valve(S):
    """Tĩnh mạch sâu ở chân xẻ dọc: hai chiếc van như cửa một chiều, máu lên thì mở, máu dội xuống thì khép."""
    f0, f_doors, f_ev = S.f("C03", 0), S.f("C03", "doors"), S.f("C03", "every")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0050), exposure=0.1)
    zv = (-0.42, 0.62)
    rad = lambda z: 0.300 + sum(0.075 * math.exp(-((z - q - 0.30) / 0.19) ** 2) for q in zv)   # noqa: E731  xoang phình sau mỗi van
    soft = {"scale": 12, "bump": 0.4, "dist": 0.006, "wet": 0.7, "sss_scale": 0.02}
    rim = R.flesh(Q.tagged("vrim"), (0.50, 0.17, 0.17), (0.82, 0.46, 0.42), rough=0.32, **soft)
    out = R.flesh(Q.tagged("vout"), (0.060, 0.045, 0.130), (0.20, 0.15, 0.30), rough=0.36, **soft)
    BK.split_vein("deep_vein", rad, -2.0, 2.4, BK.lumen_mat("vein_in", (0.20, 0.030, 0.050), (0.60, 0.175, 0.170), cell=17, bump=0.5, dist=0.006), rim, out)
    gate = lambda g: BK.s1(g, f0 - 14, f0 + 6) * (1 - BK.s1(g, f_doors - 10, f_doors + 4)) + 0.94 * BK.s1(g, f_ev - 10, f_ev + 2)   # noqa: E731  khép đúng từ "doors"
    leaf = R.flesh(Q.tagged("leaf"), (0.66, 0.40, 0.33), (0.97, 0.82, 0.71), scale=14, bump=0.20, dist=0.004, rough=0.26, wet=0.95, sss=0.8, sss_scale=0.05, radius=(1.0, 0.42, 0.28))
    for q, z in enumerate(zv):
        BK.valve(S, z, 0.302, gate, mat=leaf, name=f"v{q}", front=-0.05)
    dist, way = 0.0, {}
    for g in range(int(f0) - 3, int(S.film[-1]) + 4):                              # van khép: máu dội nhẹ rồi đứng lại
        way[g] = dist
        dist += 0.050 * gate(g) ** 1.3 - 0.006 * math.exp(-((g - f_doors - 2) / 4.0) ** 2)
    zs = np.linspace(-1.9, 2.3, 80)
    BK.blood(S, np.stack([0 * zs, 0 * zs + 0.06, zs], -1), 0.20, lambda g: way[max(min(way), min(max(way), int(round(g))))], n=210, r=0.041, seed=3, name="up", fill=0.92, lane=lambda c, g: min(1.0, *[1 - (1 - gate(g)) * BK.s1(c[2], z - 0.05, z + 0.40) * (1 - BK.s1(c[2], z + 0.47, z + 0.56)) for z in zv]), mat=BK.red_mat("vred", (0.34, 0.008, 0.012), (0.62, 0.030, 0.030)))
    BK.bed(S, y=0.85, z=(-1.8, 2.2), wide=1.5, seed=3, fat=0, webs=0)
    key_light((-1.15, -1.55, 1.25), (0.0, 0.0, 0.1), 62, (1.0, 0.87, 0.74), 0.9)
    rim_light((1.25, 0.30, 0.95), (0.0, 0.0, 0.1), 44, (0.52, 0.72, 1.0), 0.8)
    key_light((0.55, -1.75, -0.75), (0.0, 0.1, 0.0), 14, (1.0, 0.62, 0.46), 1.0)


# ================================================================ C03b: Ký ức đi bộ trên phố, bơm cơ bắp chân
def calf_pump(S):
    f0, f_ev, _f_up = S.f("C03", "every"), S.f("C03", "every"), S.f("C03", "up")
    m = moves.walk(1.25, frm=(0.0, 2.2), to=(0.0, -2.2), start=f_ev - 20, seed=7)
    S.person(
        "ben", look={
            **BEN_OUT,
            "xray": {"at": ["kneeR", "ankleR"], "r": 0.145, "amount": [(0, 1.0), (1000, 1.0)], "show": ["muscle", "vessel"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("calm", 0.75), 1)],
        **m,
    )
    S.track("ben", lambda g: S.joint("ben", "ankleR", g))
    if S.ghost:
        return
    places.city_street(S, weather="dry", time="day", on="sidewalk", style="shops")
    key_light((-1.4, -0.6, 1.1), (0.0, 0.0, 0.42), 36, (1.0, 0.90, 0.76), 1.0)
    # Gợi nhắc người đi bộ mờ hậu cảnh
    Q.bystander(S, lambda g: (1.5, 4.0 - (g % 240) * 0.03, 0, g * 0.03), "walk", seed=4, name="shopper1")
    Q.bystander(S, lambda g: (-1.7, -3.5 + (g % 260) * 0.025, 180, g * 0.025), "walk", seed=9, name="shopper2")


# ================================================================ C05: Tĩnh mạch chủ ít máu & tim đổ đầy ít
def low_vein(S):
    """Tĩnh mạch chủ dưới: lòng rộng mà chỉ còn lác đác hồng cầu bò lên."""
    f0 = S.f("C05", 0)
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.005, 0.012), exposure=0.15)
    zs = np.linspace(-1.6, 3.6, 130)
    line = np.stack([0.55 * BK.sm(zs, 0.6, 3.6) ** 2, 0.25 * np.sin(zs * 0.8) * BK.sm(zs, 0.4, 2.0), zs], -1)
    BK.wall("cava", line, 0.42, BK.lumen_mat("cava_in", (0.130, 0.022, 0.055), (0.46, 0.120, 0.160), cell=12, bump=0.55, dist=0.008), seed=9)
    BK.blood(S, line, 0.40, lambda g: 0.030 * (g - f0) + 0.10 * math.sin(g / FPS * 6.6) / 6.6, n=230, r=0.050, seed=11, name="low", fill=0.88, pale=2, clear=0.30, keep=lambda g: lerp(0.62, 0.16, ramp(g, f0 - 4, f0 + 22)), mat=BK.red_mat("lred", (0.32, 0.008, 0.014), (0.60, 0.030, 0.032)))
    BK.glow_end((0.50, 0.10, 3.2), (0.0, 0.0, 1.0), 10, 0.6, (1.0, 0.26, 0.16))


def heart_low(S):
    """Tim thật xẻ mặt trước: hai tâm thất vơi dần nên mỗi nhịp bơm yếu."""
    f_gets, f_heart = S.f("C05", "gets"), S.f("C05", "heart")
    S.track("heart", lambda _g: Vector((0.0, 0.0, 0.62)))
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    n = BK.count(70)
    BK.heart(S, lambda g: 0.62 * BK.beats(n(g), 70)[0], lambda g: 0.7 * BK.beats(n(g), 70)[1], at=(0.0, 0.0, 0.62), size=5.2, rot=(0.0, 0.0, 0.0), cut=-0.012, fill=lambda g: lerp(0.95, 0.42, ramp(g, f_gets - 4, f_heart + 6)))
    BK.bed(S, y=0.95, z=(-0.7, 1.9), wide=1.4, seed=5, fat=0, webs=0)
    key_light((-0.95, -1.55, 1.65), (0.0, 0.0, 0.62), 62, (1.0, 0.86, 0.72), 1.0)
    rim_light((1.15, 0.55, 1.45), (0.0, 0.0, 0.62), 60, (0.52, 0.72, 1.0), 0.9)
    key_light((0.75, -1.45, -0.10), (0.0, 0.0, 0.62), 12, (1.0, 0.50, 0.36), 1.0)


# ================================================================ C06: Thước gỗ ánh sáng tim→não & mắt mờ
def brain_foot(S):
    f0, f_not = S.f("C06", 0), S.f("C06", "notices")
    m = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.35))
    m = patch_move(m, lambda _f: {"headr": (0, 0, 0)}, ("headr",), root=lambda _g: xform((0.0, 0.0, 0.0), (0, 0, 0.0)))
    S.person(
        "ben", look={
            **BEN_OUT,
            "xray": {"at": ["chest", "neck", "head"], "r": 0.24, "amount": [(0, 0.85), (1000, 0.85)], "show": ["heart", "vessel", "brain"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("focus", 0.65), 1), (f_not, face("fear", 0.68, shut=0.45), 8)],
        **m,
    )
    S.track("mid", lambda g: (S.joint("ben", "chest", g) + S.joint("ben", "head", g)) * 0.5)
    if S.ghost:
        return
    dark_world(S, (0.025, 0.020, 0.032), exposure=0.22)
    # Thước gỗ một foot dựng đứng: vạch 0 ngang tim, đầu kia gần chạm tầm não
    from clips_things import _text  # noqa: PLC0415
    wood, ink = grain("ruler_wood", (0.50, 0.30, 0.13), (0.82, 0.60, 0.34), scale=5, axis=(6, 6, 0.5), bump=0.25, dist=0.0006, rough=0.42), col("ruler_ink", (0.035, 0.022, 0.015), rough=0.6)
    y0, z0 = -0.225, 1.285
    rk = Kit().box((0.0045, 0.036, 0.3208), (-0.18, y0, z0 + 0.1524), wood, 0.0012)
    for i in range(12 * 8 + 1):
        w = 0.0145 if i % 8 == 0 else 0.0100 if i % 4 == 0 else 0.0060
        rk.box((0.0006, w, 0.0007 if i % 8 else 0.0011), (-0.1826, y0 - 0.018 + w / 2, z0 + i * 0.3048 / 96), ink)
    rk.ob("height_ruler")
    for i in range(1, 13):
        _text(str(i), 0.0135, ink, (-0.1829, y0 + 0.0075, z0 + i * 0.0254 - (0.004 if i == 12 else 0)), (math.pi / 2, 0, -math.pi / 2))
    key_light((-1.15, -0.95, 1.72), (0.0, 0.0, 1.48), 64, (1.0, 0.86, 0.72), 1.2)
    rim_light((1.15, 0.95, 1.85), (0.0, 0.0, 1.48), 36, (0.50, 0.72, 1.0), 1.1)


# ================================================================ C11, C12: Ngã ba động mạch cảnh, đầu dây cảm biến áp, thân não
SPOT = (-0.015, 0.30, 1.02)                                                         # chỗ dây thiệt hầu vào hành não


def _neck(S, pulse_fn, fired, amp, alarm, on):
    BK.dark(S, (0.010, 0.0042, 0.0042), exposure=0.1)
    tube_, _small = BK.carotid(S, pulse_fn)
    nm = BK.nerve_mat(S, f"sinus{on}", beat=fired, amp=amp, spread=0.95, tail=11.0)
    rows = BK.tree_on(tube_, (-0.10, -0.125, 0.52), (-0.10, -0.12, 0.16), seed=4, twigs=20, thick=0.0085, lift=0.003)
    net = BK.nerves("endings", rows, nm)
    way = [(-0.10, -0.118, 0.44), (-0.115, -0.135, 0.54), (-0.10, -0.12, 0.68), (-0.01, -0.02, 0.86), (0.0, 0.14, 0.97), SPOT]
    BK.cable("sinus_nerve", way, 0.024, nm, u0=0.42, u1=1.0, flare=0.75)
    co = np.array([v.co[:] for v in net.data.vertices])                            # lưới đầu mút nằm trên thành mạch nên phồng theo thành
    c = np.array([-0.02, 0.02, 0.0]) * 1.0
    d = co - np.stack([np.interp(co[:, 2], [0.0, 0.27, 0.5], [0.0, -0.125, -0.145]), np.full(len(co), 0.04), co[:, 2]], -1) + 0 * c
    d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]
    BK.shape(S, net, "pulse", co + d * 0.050 * np.exp(-((co[:, 2] - 0.22) / 0.30) ** 2)[:, None], pulse_fn)
    BK.stem(S, alarm, size=8.8, at=(0.05, 0.47, 1.16), spot=SPOT, turn=0.30, spine=True)
    jug = R.flesh(Q.tagged("jugular"), (0.055, 0.045, 0.140), (0.17, 0.13, 0.30), scale=10, bump=0.28, dist=0.005, wet=0.8, rough=0.28, sss_scale=0.03)
    zs = np.linspace(-1.5, 1.9, 80)
    BK.wall("jugular", np.stack([-0.40 + 0.05 * np.sin(1.3 * zs), 0.20 + 0.04 * np.cos(1.1 * zs), zs], -1), lambda u, a: 0.165 + 0.02 * np.sin(9 * u + a), jug, seed=7)
    vag = BK.nerve_mat(S, f"vagus{on}")
    BK.cable("vagus", [(-0.20, 0.02, -1.5), (-0.215, 0.05, -0.6), (-0.255, 0.05, 0.1), (-0.27, 0.08, 0.6), (-0.16, 0.14, 1.02)], 0.030, vag, seed=5)
    BK.bed(S, y=1.15, z=(-1.6, 2.4), wide=1.9, seed=6, fat=0, webs=0)


def carotid_on(S):
    f0, f_str = S.f("C11", 0), S.f("C11", "stretch")
    S.track("fork", lambda _g: Vector((-0.06, 0.0, 0.20)))
    S.track("stem", lambda _g: Vector((0.03, 0.34, 1.08)))
    S.track("sig", lambda g: Vector((-0.09, -0.12, lerp(0.30, 0.92, ramp(g, f_str - 4, f_str + 40)))))
    if S.ghost:
        return
    n = BK.count(75)
    up = lambda g: math.exp(-(((n(g) + 0.02) % 1.0 - 0.17) / 0.10) ** 2) + 0.30 * math.exp(-(((n(g) + 0.02) % 1.0 - 0.42) / 0.12) ** 2)   # noqa: E731
    _neck(S, up, lambda g: n(g) - 0.10, lambda g: lerp(5.0, 9.0, ramp(g, f0, f_str)), lambda g: 0.16 + 0.10 * up(g - 14), "a")
    key_light((0.85, -1.35, 0.95), (-0.05, 0.0, 0.25), 58, (1.0, 0.86, 0.72), 0.9)
    rim_light((-1.05, 0.10, 0.95), (-0.05, 0.0, 0.30), 40, (0.50, 0.72, 1.0), 0.8)
    key_light((0.60, -1.10, 1.85), (0.0, 0.1, 1.10), 26, (1.0, 0.84, 0.70), 0.8)


def carotid_off(S):
    _f0, f_fade, f_quiet, f_alarm = S.f("C12", 0), S.f("C12", "fades"), S.f("C12", "quiet"), S.f("C12", "alarm")
    S.track("fork", lambda _g: Vector((-0.06, 0.0, 0.20)))
    S.track("stem", lambda _g: Vector((0.03, 0.34, 1.08)))
    if S.ghost:
        return
    n = BK.count(75)
    live = lambda g: 1 - ramp(g, f_fade - 12, f_quiet + 6)   # noqa: E731
    up = lambda g: (0.16 + 0.84 * live(g)) * math.exp(-(((n(g) + 0.02) % 1.0 - 0.17) / 0.10) ** 2)   # noqa: E731
    _neck(S, up, lambda g: n(g) - 0.10, lambda g: 9.0 * live(g) ** 1.6, lambda g: 0.10 + 1.0 * ramp(g, f_quiet + 14, f_alarm + 8) * (0.80 + 0.20 * math.sin((g - f_quiet) * 0.42)), "b")
    k = key_light((0.85, -1.35, 0.95), (-0.05, 0.0, 0.25), 58, (1.0, 0.86, 0.72), 0.9)
    S.value(k.data, "energy", lambda g: lerp(26, 58, live(g)))
    rim_light((-1.05, 0.10, 0.95), (-0.05, 0.0, 0.30), 40, (0.50, 0.72, 1.0), 0.8)
    t = key_light((0.60, -1.10, 1.85), (0.0, 0.1, 1.10), 14, (1.0, 0.84, 0.70), 0.8)
    S.value(t.data, "energy", lambda g: lerp(3.0, 14, live(g)))


# ================================================================ C13: Tim đập nhanh & mạch máu co chặt
def rescue(S):
    f0, f_race = S.f("C13", 0), S.f("C13", "race")
    S.track("heart", lambda _g: Vector((0.0, 0.0, 0.14)))
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    n = BK.count(lambda g: lerp(72.0, 142.0, ramp(g, f0 + 24, f_race + 14)), f0 - 6)
    BK.heart(S, lambda g: BK.beats(n(g), 0)[0], lambda g: BK.beats(n(g), 0)[1], at=(0.0, 0.0, 0.14), size=5.0)
    BK.bed(S, y=0.95, z=(-1.2, 1.5), wide=1.4, seed=5, fat=0, webs=0)
    key_light((-0.95, -1.55, 1.15), (0.0, 0.0, 0.14), 66, (1.0, 0.86, 0.72), 1.0)
    rim_light((1.15, 0.55, 0.95), (0.0, 0.0, 0.14), 64, (0.52, 0.72, 1.0), 0.9)
    key_light((0.75, -1.45, -0.60), (0.0, 0.0, 0.14), 12, (1.0, 0.50, 0.36), 1.0)


def squeeze(S):
    """Tiểu động mạch: vòng cơ trơn siết lại đúng từ "squeeze", lòng mạch gấp nếp và hẹp đi."""
    f_ves, f_sq = S.f("C13", "vessels"), S.f("C13", "squeeze")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    sq = lambda g: 0.06 * math.sin(g * 0.2) ** 2 + 0.94 * ramp(g, f_sq - 12, f_sq + 14)   # noqa: E731
    BK.arteriole(S, sq, r=0.32)
    ys = np.linspace(2.5, -0.9, 60)
    BK.blood(S, np.stack([0 * ys, ys, 0 * ys], -1), 0.27, lambda g: 0.045 * (g - f_ves), n=90, r=0.050, seed=29, name="sq", fill=0.80, pale=1, narrow=lambda g: 1 - 0.50 * sq(g))
    BK.bed(S, y=2.3, z=(-3.2, 2.4), wide=2.2, seed=8, fat=0, webs=0)
    key_light((-1.0, -1.35, 1.10), (0.0, 0.3, 0.0), 60, (1.0, 0.86, 0.72), 0.9)
    rim_light((1.25, 0.9, 0.95), (0.0, 0.6, 0.0), 55, (0.52, 0.72, 1.0), 0.8)
    BK.glow_end((0.0, 2.3, 0.0), (0.0, 0.0, 0.0), 5, 0.3)


def arm_vein(S):
    """C17: tĩnh mạch tay của phi hành gia. Huyết tương (dịch vàng) rỉ ra ngoài, lòng mạch hẹp lại, hồng cầu chen nhau hơn."""
    f0, f_shed, f_fluid = S.f("C17", 0), S.f("C17", "shed"), S.f("C17", "fluid")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.006, 0.012), exposure=0.15)
    zs = np.linspace(-1.2, 4.2, 140)
    line = np.stack([0.40 * BK.sm(zs, 1.0, 4.2) ** 2, 0.45 * BK.sm(zs, 0.8, 4.0) ** 2, zs], -1)
    slim = lambda g: 1 - 0.17 * ramp(g, f_shed, f_fluid + 12)   # noqa: E731
    w = BK.wall("arm_vein", line, 0.40, BK.lumen_mat("arm_in", (0.150, 0.030, 0.060), (0.52, 0.160, 0.170), cell=13, bump=0.55, dist=0.008), seed=14)
    co = np.array([v.co[:] for v in w.data.vertices])
    mid = np.stack([np.interp(co[:, 2], zs, line[:, 0]), np.interp(co[:, 2], zs, line[:, 1]), co[:, 2]], -1)
    an = np.arctan2(co[:, 1] - mid[:, 1], co[:, 0] - mid[:, 0])
    BK.shape(S, w, "slim", mid + (co - mid) * (0.80 + 0.05 * np.sin(6 * an + 1.5 * co[:, 2]))[:, None], lambda g: (1 - slim(g)) / 0.17)
    BK.blood(S, line, 0.37, lambda g: 0.026 * (g - f0), n=170, r=0.050, seed=17, name="arm", fill=0.86, pale=2, narrow=slim, mat=BK.red_mat("ared", (0.34, 0.008, 0.012), (0.62, 0.030, 0.030)))
    plasma = R.solid(Q.tagged("plasma"), (0.98, 0.80, 0.42), rough=0.05, trans=0.75, ior=1.34, coat=1.0, glow=0.10)
    rnd = np.random.RandomState(41)
    for _i in range(90):                                                            # giọt dịch len qua khe tế bào thành mạch rồi biến khỏi lòng mạch
        a, z0, t0, sz = rnd.uniform(0, TAU), rnd.uniform(-0.2, 2.2), rnd.uniform(-6, 62), rnd.uniform(0.010, 0.026)
        ob = R.ball((0, 0, 0), 1.0, plasma, 20)

        def seep(g, a=a, z0=z0, t0=t0, sz=sz):
            t = (g - f_shed - t0) / 26.0
            q = BK.s1(t, 0.0, 1.0)
            rr = lerp(0.20, 0.40 * slim(g) + 0.01, q)
            z = z0 + 0.10 * t
            c = (float(np.interp(z, zs, line[:, 0])), float(np.interp(z, zs, line[:, 1])))
            k = sz * BK.s1(t, 0.0, 0.25) * (1 - BK.s1(t, 0.86, 1.05))
            return Matrix.Translation((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Diagonal((max(1e-4, k * (1 + 0.8 * q)), max(1e-4, k * (1 - 0.4 * q)), max(1e-4, k * (1 - 0.3 * q)), 1))
        S.move(ob, seep, scale=True)
    BK.glow_end((0.36, 0.40, 3.8), (0.0, 0.0, 1.0), 10, 0.6, (1.0, 0.34, 0.20))


# ================================================================ C14: Cơ đùi giãn mạch kéo áp tụt thêm
def muscle_open(S):
    """C14: tiểu động mạch trong cơ đùi giãn bung ra đúng từ "open": vòng cơ trơn buông lỏng, máu ùa vào."""
    f0, f_open, f_wide = S.f("C14", 0), S.f("C14", "open"), S.f("C14", "wide")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0045, 0.0045), exposure=0.1)
    sq = lambda g: 0.92 * (1 - ramp(g, f_open - 6, f_wide)) + 0.05 * math.sin(g * 0.35) ** 2   # noqa: E731
    BK.arteriole(S, sq, r=0.36)
    ys, way, d = np.linspace(-0.9, 2.5, 60), {}, 0.0
    for g in range(int(f0) - 3, int(S.film[-1]) + 4):                              # lòng mạch rộng ra thì dòng máu mạnh lên
        way[g] = d
        d += lerp(0.012, 0.055, 1 - sq(g))
    BK.blood(S, np.stack([0 * ys, ys, 0 * ys], -1), 0.31, lambda g: way[max(min(way), min(max(way), int(round(g))))], n=150, r=0.050, seed=23, name="open", fill=0.84, pale=1, clear=0.45, narrow=lambda g: 1 - 0.50 * sq(g))
    BK.bed(S, y=1.5, z=(-3.0, 2.4), wide=2.2, seed=12, fat=0, webs=0)
    key_light((1.0, -1.35, 1.10), (0.0, 0.3, 0.0), 60, (1.0, 0.86, 0.72), 0.9)
    rim_light((-1.25, 0.9, 0.95), (0.0, 0.6, 0.0), 55, (0.52, 0.72, 1.0), 0.8)
    BK.glow_end((0.0, 2.3, 0.0), (0.0, 0.0, 0.0), 5, 0.3)


def thigh_open(S):
    f0, f_pres = S.f("C14", 0), S.f("C14", "pressure")
    m = moves.stand("tired", seed=7).plus(moves.idle("tired", 7, look=False, k=0.4))
    m = patch_move(m, root=lambda _g: xform((0.0, 0.0, 0.0), (0, 0, 0.0)))
    S.person(
        "ben", look={
            **BEN_OUT,
            "xray": {"at": ["chest", "hipR", "kneeR", "hipL", "kneeL"], "r": 0.22, "amount": [(0, 1.0), (1000, 1.0)], "show": ["heart", "muscle", "vessel"], "glass": 0.85},
        },
        seed=7,
        keys=[(f0, face("strain", 0.72), 1), (f_pres, face("fear", 0.65), 10)],
        **m,
    )
    S.track("thigh", lambda g: S.joint("ben", "thighR", g))
    if S.ghost:
        return
    dark_world(S, (0.030, 0.012, 0.018), exposure=0.28)
    key_light((-1.2, -1.6, 1.45), (0.0, 0.0, 0.92), 62, (1.0, 0.84, 0.68), 1.4)
    rim_light((1.3, 1.4, 1.75), (0.0, 0.0, 0.92), 38, COOL_BLUE, 1.2)
