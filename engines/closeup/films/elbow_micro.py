"""Mặt cắt cùi chỏ (C07, C08) và sợi trục có bao myelin (C09) của phim `elbow`.

Mặt cắt: 1 đơn vị = 1 cm, mặt cắt ở y = 0 quay về máy, da ở trên, xương ở dưới."""
import math

import body_kit as BK
import inner
import numpy as np
import props as Q
import rig as R
import tunnel as T
from elbow_inside import fat_mat, lobes
from elbow_kit import ramp
from mathutils import Euler, Matrix, Vector

TAU = math.tau
TOPZ, SKIN, FASC = 0.42, 0.27, 0.05                                                # mặt da, đáy da, đáy mỡ ngay trên dây
NC, NW, NH = np.array([0.0, -0.20]), 0.265, 0.190                                   # tâm dây, nửa rộng, nửa cao
#            cao độ lúc thường → lúc bị ép (giữa chỗ chạm)
LEVELS = np.array([(-9.0, -9.0), (-0.42, -0.42), (-0.39, -0.405), (-0.01, -0.175), (0.05, -0.155), (0.27, -0.085), (0.42, 0.045), (9.0, 8.625)])


def top(x):
    return TOPZ - 0.055 * x ** 2


def under(x):
    return SKIN - 0.050 * x ** 2 + 0.008 * np.sin(7 * x) + 0.005 * np.sin(17 * x + 1)


def floor(x):
    """Mặt xương: rãnh ở giữa, mỏm xương trong bên trái, mỏm khuỷu bên phải."""
    return -0.42 + 0.46 * (1 / (1 + np.exp(-(np.abs(x + 0.02) - 0.56) / 0.085))) * np.where(x < 0, 1.0, 0.90) - 0.10 * np.clip(np.abs(x) - 0.95, 0, None) ** 1.2


def press(x, y, z, p=1.0):
    """Toạ độ sau khi góc bàn ấn xuống: da lõm, mỡ dồn sang bên, dây bẹp ra; xương đứng yên."""
    e = np.exp(-(x / 0.50) ** 2) * np.exp(-((y - 0.05) / 1.1) ** 2)
    zz = z + p * e * (np.interp(z, LEVELS[:, 0], LEVELS[:, 1]) - z)
    side = p * 0.62 * x * np.exp(-((z - NC[1]) / 0.24) ** 2) * np.exp(-(x / 0.46) ** 2) * np.exp(-((y - 0.05) / 1.1) ** 2)
    ridge = p * 0.035 * np.exp(-((np.abs(x) - 0.72) / 0.20) ** 2) * np.clip((z - FASC) / 0.3, 0, 1)           # da phồng quanh chỗ lõm
    return np.stack([x + side, y - 0.030 * p * e * np.exp(-((z - NC[1]) / 0.2) ** 2), zz + ridge], -1)


def put(S, name, x, y, z, mat, amount, wrap=False, extra=None):
    """Lưới (n, m) cộng một dáng "ép"."""
    co = np.stack([x, y, z], -1)
    ob = Q.Kit().grid(co, mat, wrap=wrap).ob(Q.tagged(name))
    c = inner.co_of(ob)
    BK.shape(S, ob, "press", press(c[:, 0], c[:, 1], c[:, 2]), amount)
    for k, v in (extra or {}).items():
        if len(v.ravel()) == len(c):
            inner.write(ob, k, v)
    return ob


def tint(m, name, color, k=1.0):
    nt, p = m.node_tree, m.node_tree.nodes["Principled BSDF"]
    x = nt.nodes.new("ShaderNodeMix")
    x.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.attr(nt, name), k, clamp=True), x.inputs[0])
    nt.links.new(p.inputs["Base Color"].links[0].from_socket, x.inputs[6])
    x.inputs[7].default_value = (*color, 1)
    nt.links.new(x.outputs[2], p.inputs["Base Color"])
    return m


def layer(S, name, lo, hi, mat, amount, *, wide=2.1, nx=300, nt=16, relief=None, back=3.0):
    """Một lớp mô: mặt cắt ở y = 0 (có gồ ghề relief(x, z)) và mặt trên chạy lùi vào sâu."""
    x, t = np.meshgrid(np.linspace(-wide, wide, nx), np.linspace(0, 1, nt), indexing="ij")
    z = lo(x) + (hi(x) - lo(x)) * t
    y = relief(x, z) if relief else np.zeros_like(x)
    put(S, name, x, y, z, mat, amount, extra={"sep": np.clip(1 + y / 0.010, 0, 1) if relief else y})
    x, d = np.meshgrid(np.linspace(-wide, wide, 150), np.linspace(0, 1, 40) ** 1.6 * back, indexing="ij")
    put(S, f"{name}_top", x, d, hi(x) + 0 * d, mat, amount)


def spongy(name="spongy"):
    """Xương xốp: vách xương ngà đan lưới, trong hốc là tuỷ đỏ sậm."""
    m = R.flesh(Q.tagged(name), (0.20, 0.022, 0.016), (0.42, 0.085, 0.045), scale=16, bump=0.3, dist=0.004, rough=0.35, wet=0.7, sss_scale=0.02)
    return tint(m, "wall", (0.88, 0.76, 0.56))


def nerve_face(S, amount, spark):
    """Dây cắt ngang: vỏ ngoài, chín bó sợi có vỏ riêng, mỗi bó đầy đầu sợi trục li ti."""
    rnd = np.random.RandomState(3)
    coat = R.flesh(Q.tagged("epi"), (0.70, 0.50, 0.29), (0.95, 0.84, 0.62), scale=24, bump=0.4, dist=0.004, rough=0.30, wet=0.8, sss=0.5, sss_scale=0.02)
    a, q = np.meshgrid(np.linspace(0, TAU, 120, endpoint=False), np.linspace(0, 1, 22), indexing="ij")
    wob = 1 + 0.018 * np.sin(5 * a) + 0.012 * np.sin(9 * a + 1)
    put(S, "epi_face", (NW * q * np.cos(a) * wob).T, (-0.030 - 0.022 * np.sqrt(np.clip(1 - q ** 4, 0, 1)) + 0.010 * np.sin(26 * q) * np.sin(7 * a)).T, (NC[1] + NH * q * np.sin(a) * wob).T, coat, amount, wrap=True)
    d = np.linspace(0, 1, 24) ** 1.5 * 3 - 0.031
    aa, dd = np.meshgrid(np.linspace(0, TAU, 120, endpoint=False), d, indexing="ij")
    w2 = 1 + 0.018 * np.sin(5 * aa) + 0.012 * np.sin(9 * aa + 1)
    put(S, "epi_side", (NW * np.cos(aa) * w2).T, dd.T, (NC[1] + NH * np.sin(aa) * w2).T, coat, amount, wrap=True)
    peri = R.flesh(Q.tagged("peri"), (0.55, 0.30, 0.15), (0.80, 0.54, 0.31), scale=40, bump=0.2, dist=0.002, rough=0.28, wet=0.8, sss_scale=0.01)
    endo = R.flesh(Q.tagged("endo"), (0.86, 0.68, 0.42), (1.0, 0.92, 0.72), scale=50, bump=0.1, dist=0.001, rough=0.3, wet=0.6, sss=0.5, sss_scale=0.012)
    nt, p = endo.node_tree, endo.node_tree.nodes["Principled BSDF"]
    vor = nt.nodes.new("ShaderNodeTexVoronoi")                                      # đầu sợi trục: chấm tròn sáng, viền myelin sậm
    vor.inputs["Scale"].default_value = 150
    nt.links.new(R._coords(nt), vor.inputs["Vector"])
    core = BK.math_(nt, "SMOOTH_MIN", BK.math_(nt, "MULTIPLY", vor.outputs["Distance"], 2.1), 1.0, 0.2)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(BK.math_(nt, "POWER", core, 2.5), mix.inputs[0])
    nt.links.new(p.inputs["Base Color"].links[0].from_socket, mix.inputs[6])
    mix.inputs[7].default_value = (0.42, 0.24, 0.11, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Emission Color"].default_value = (1.0, 0.42, 0.10, 1)
    nt.links.new(BK.math_(nt, "MULTIPLY", BK.value(S, nt, spark), BK.math_(nt, "SUBTRACT", 1.0, core, clamp=True)), p.inputs["Emission Strength"])
    spots = [(0.0, 0.01, 0.074), (-0.115, 0.075, 0.058), (0.005, 0.120, 0.050), (0.120, 0.070, 0.060), (0.165, -0.030, 0.056), (0.090, -0.100, 0.058), (-0.035, -0.112, 0.056), (-0.140, -0.065, 0.056), (-0.195, 0.022, 0.044)]
    for i, (x0, z0, r0) in enumerate(spots):
        w = 1 + 0.05 * np.sin(3 * a + i) + 0.03 * np.sin(5 * a + 2 * i)
        out = -0.052 - rnd.uniform(0.004, 0.022)
        for nm, mat, k, dy in (("peri", peri, 1.0, 0.0), ("endo", endo, 0.86, -0.006)):
            put(S, f"{nm}{i}", (x0 + r0 * k * q * np.cos(a) * w).T, (out + dy - 0.012 * np.sqrt(np.clip(1 - q ** 6, 0, 1)) + (0.018 * q ** 8 if nm == "peri" else 0)).T, (NC[1] + z0 + r0 * k * q * np.sin(a) * w).T, mat, amount, wrap=True)
    red = inner.vessel_mat(Q.tagged("tiny_a"), (0.40, 0.010, 0.008), (0.70, 0.04, 0.03))
    for x0, z0, r0 in ((-0.055, 0.075, 0.012), (0.065, 0.045, 0.010), (0.045, -0.045, 0.011), (-0.090, -0.015, 0.012), (0.215, 0.035, 0.010), (-0.030, -0.045, 0.008)):
        put(S, "tiny", (x0 + r0 * q[::4] * np.cos(a[::4])).T, (-0.062 - 0.006 * (1 - q[::4] ** 2)).T, (NC[1] + z0 + r0 * q[::4] * np.sin(a[::4])).T, red, amount, wrap=True)


def block(S, amount, spark):
    """Khối mô thật cắt ngang ngay trên dây thần kinh."""
    flat = lambda fn, k: (lambda x: fn(x) + k)  # noqa: E731
    fascia_hi = lambda x: np.maximum(np.minimum(FASC + 0.05 - 0.02 * x ** 2, under(x) - 0.05), floor(x) + 0.03)  # noqa: E731
    skin_c = R.hexlin("#c08a64")
    derm = R.flesh(Q.tagged("dermis"), (0.66, 0.29, 0.22), (0.92, 0.62, 0.50), scale=26, bump=0.5, dist=0.006, rough=0.42, wet=0.45, sss=0.5, sss_scale=0.03, radius=(1, 0.4, 0.25))
    epid = R.flesh(Q.tagged("epidermis"), tuple(c * 0.62 for c in skin_c), tuple(c * 0.95 for c in skin_c), scale=30, bump=0.45, dist=0.006, rough=0.5, wet=0.05, sss=0.6, sss_scale=0.02)
    layer(S, "dermis", under, flat(top, -0.020), derm, amount, relief=lambda x, z: 0.010 * np.sin(31 * x + 9 * z) * np.sin(43 * z + 5 * np.sin(6 * x)), nt=22)
    layer(S, "epidermis", flat(top, -0.022), top, epid, amount, relief=lambda x, z: 0 * x - 0.004, nt=5)
    fat = tint(fat_mat("fat_cut"), "sep", (0.95, 0.83, 0.66), 0.85)
    layer(S, "fat", fascia_hi, under, fat, amount, relief=lambda x, z: lobes(x, z, 0.075, 5, 0.034), nx=520, nt=46)
    loose = tint(R.flesh(Q.tagged("loose"), (0.52, 0.27, 0.17), (0.84, 0.62, 0.46), scale=16, bump=0.5, dist=0.008, rough=0.4, wet=0.6, sss_scale=0.02), "sep", (0.80, 0.55, 0.40), 0.3)
    layer(S, "loose", floor, fascia_hi, loose, amount, relief=lambda x, z: 0.030 + lobes(x, z, 0.11, 9, 0.020), nx=360, nt=36)
    fas = R.flesh(Q.tagged("fascia"), (0.74, 0.66, 0.58), (0.97, 0.93, 0.86), scale=30, bump=0.3, dist=0.003, rough=0.25, wet=0.8, sss_scale=0.01)
    layer(S, "fascia", flat(fascia_hi, -0.012), flat(fascia_hi, 0.006), fas, amount, relief=lambda x, z: 0 * x - 0.010, nt=4)
    cort = R.flesh(Q.tagged("cortical"), (0.66, 0.53, 0.37), (0.93, 0.85, 0.68), scale=18, bump=0.25, dist=0.003, rough=0.4, wet=0.5, sss=0.4, sss_scale=0.03, radius=(1, 0.7, 0.45))
    layer(S, "cortical", flat(floor, -0.13), floor, cort, amount, relief=lambda x, z: 0 * x - 0.014, nt=10)
    x, t = np.meshgrid(np.linspace(-2.1, 2.1, 520), np.linspace(0, 1, 170), indexing="ij")
    z = -2.0 + (floor(x) - 0.12 + 2.0) * t
    cell = -lobes(x, z, 0.085, 11, 1.0)
    ob = Q.Kit().grid(np.stack([x, -0.010 + 0.075 * np.clip((cell - 0.45) / 0.5, 0, 1), z], -1), spongy()).ob(Q.tagged("spongy"))
    inner.write(ob, "wall", np.clip(1 - (cell - 0.30) / 0.22, 0, 1).ravel())
    nerve_face(S, amount, spark)
    rnd = np.random.RandomState(8)
    red, blue = inner.vessel_mat(Q.tagged("cap_a"), (0.40, 0.010, 0.008), (0.70, 0.04, 0.03)), inner.vessel_mat(Q.tagged("cap_v"), (0.10, 0.03, 0.10), (0.24, 0.07, 0.17))
    a, q = np.meshgrid(np.linspace(0, TAU, 24, endpoint=False), np.linspace(0, 1, 6), indexing="ij")
    for i in range(16):                                                             # mạch nhỏ bị cắt ngang trong da và mỡ
        x0, r0 = rnd.uniform(-1.7, 1.7), rnd.uniform(0.007, 0.018)
        z0 = float(under(x0)) + rnd.uniform(-0.05, 0.03)
        put(S, f"cap{i}", (x0 + 1.3 * r0 * q * np.cos(a)).T, (-0.016 - 0.008 * (1 - q ** 2)).T, (z0 + r0 * q * np.sin(a)).T, red if i % 3 else blue, amount, wrap=True)


def lamps(look=(0, 0, 0), k=1.0):
    for at, p, c, s in (((-2.6, -3.4, 2.6), 170, (1.0, 0.89, 0.77), 1.6), ((3.0, -1.4, 2.4), 120, (0.50, 0.68, 1.0), 1.3), ((0.6, -3.6, -1.2), 26, (1.0, 0.66, 0.50), 1.6)):
        R.area(at, look, p * k, c, s).visible_camera = False


# ================================================================ C07: da mỏng, mỡ mỏng, rồi tới dây
def slice_(S):
    S.track("n", lambda _g: Vector((0, -0.05, NC[1])))
    if S.ghost:
        return
    BK.dark(S, (0.020, 0.010, 0.009), exposure=0.1)
    block(S, lambda _g: 0.0, lambda _g: 0.0)
    lamps()


# ================================================================ C08: góc bàn ép dây vào xương
def _crush(S):
    f = lambda w, n=1: S.f("C08", w, n)  # noqa: E731
    hit, deep, go = f("bump") + 3, f("crush") - 2, f("bone") + 5
    down = lambda g: ramp(g, hit, deep)  # noqa: E731

    def amount(g):
        if g < go:
            return down(g)
        return 1 - ramp(g, go - 1, go + 27) - 0.05 * ramp(g, go + 12, go + 22) * (1 - ramp(g, go + 22, go + 36))   # phồng lại chậm, vồng nhẹ rồi êm

    def tipz(g):                                                                    # đầu góc bàn
        start = TOPZ + 1.25 * (1 - ramp(g, f(0.0) - 6, hit)) ** 1.2
        return start - (TOPZ - 0.055) * down(g) + 1.5 * ramp(g, go, go + 15)
    return amount, tipz, (hit, deep, go)


def crush(S):
    amount, tipz, (_hit, deep, go) = _crush(S)
    S.track("n", lambda _g: Vector((0, -0.05, NC[1])))
    if S.ghost:
        return
    BK.dark(S, (0.020, 0.010, 0.009), exposure=0.1)
    block(S, amount, lambda g: 5.0 * ramp(g, deep - 5, deep + 3) * (0.86 + 0.14 * math.sin(g * 0.30)) * (1 - ramp(g, go + 4, go + 24)))
    wood = Q.grain("corner_wood", (0.20, 0.075, 0.022), (0.55, 0.26, 0.085), scale=1.5, axis=(5, 5, 0.35), bump=0.35, dist=0.010, rough=0.34, coat=0.35)
    w = 5.0
    ob = Q.Kit().box((w, w, w), (0, 0, 0), wood, 0.10).ob(Q.tagged("corner"))
    turn = Euler((0, 0, 0)).to_matrix()
    d = Vector((1, 1, -1)).normalized()                                             # đỉnh góc quay thẳng xuống, hơi ngả ra sau
    want = Vector((0.10, -0.42, -1.0)).normalized()
    turn = d.rotation_difference(want).to_matrix() @ turn
    tip = turn @ (Vector((1, 1, -1)) * (w / 2 - 0.058))
    S.move(ob, lambda g: Matrix.Translation(Vector((0.0, 0.10, tipz(g))) - tip) @ turn.to_4x4())
    lamps()
    R.area((-1.2, -2.6, 0.4), (0, 0, 0.2), 34, (1.0, 0.88, 0.76), 0.8).visible_camera = False


# ================================================================ C09: xung nhảy từ eo này sang eo khác
LONG, GAP, RAD = 1.55, 0.085, 0.165                                                # đoạn myelin, eo Ranvier, bán kính


def fibre_line(k):
    """Đường của sợi trục thứ k: chạy về phía +y (về phía cổ), lượn nhẹ."""
    ox, oz, ph = ((0.0, 0.0, 0.0), (-0.50, -0.52, 1.0), (0.52, -0.20, 2.1), (0.05, -0.62, 3.0), (0.50, 0.42, 4.2), (-1.05, -0.95, 5.1), (1.02, 0.08, 0.7), (0.55, -0.98, 2.6))[k]
    return lambda y: np.stack([ox + 0.16 * np.sin(0.30 * y + ph) + 0.03 * np.sin(1.1 * y + ph), y, oz + 0.12 * np.cos(0.26 * y + ph)], -1)


def jump(S):
    """Số eo mà xung đã tới ở khung g: đứng một nhịp ở eo rồi nhảy vụt qua đoạn myelin."""
    f0, f1 = S.f("C09", "signal"), S.f("C09", 1.0)
    every = 7.0                                                                     # khung cho một lần nhảy

    def at(g):
        t = max(0.0, (g - f0) / every)
        k = math.floor(t)
        return k + ramp(t - k, 0.30, 1.0)
    at.f0, at.f1, at.every = f0, f1, every
    return at


def axon(S):
    hop = jump(S)
    y0, pitch = -4.0, LONG + GAP
    main = fibre_line(0)
    spot = lambda g: Vector(main(np.array(y0 + pitch * hop(g))))  # noqa: E731
    soft = lambda g: Vector(main(np.array(y0 + pitch * max(-0.4, (g - hop.f0) / hop.every - 0.15))))  # noqa: E731
    S.track("spark", spot)
    S.track("ride", soft)
    S.track("start", lambda _g: Vector(main(np.array(y0 + pitch * 0.6))))
    if S.ghost:
        return
    BK.dark(S, (0.016, 0.010, 0.022), exposure=0.1)
    end = pitch * 34
    S.shutter = 0.12                                                               # máy chạy cùng xung: nền trôi rất nhanh, để mặc định thì nhoè hết
    R.area(tuple(spot(0) + Vector((-1.5, -1.0, 1.6))), tuple(spot(0) + Vector((0, 0.8, 0))), 40, (1.0, 0.86, 0.72), 0.9).visible_camera = False      # đèn đứng ở chỗ xuất phát
    cold = R.flesh(Q.tagged("myelin_far"), (0.50, 0.35, 0.20), (0.88, 0.74, 0.50), scale=9, bump=0.35, dist=0.006, rough=0.28, wet=0.8, sss=0.5, sss_scale=0.05, radius=(1, 0.6, 0.3))
    for k in range(8):
        shift = (0.0, 0.7, 1.1, 0.35, 0.9, 0.2, 1.3, 0.55)[k]
        n = 34 if k < 5 else 22
        warm = k in (0, 1, 2)
        m = R.flesh(Q.tagged(f"myelin{k}"), (0.56, 0.39, 0.20), (0.97, 0.84, 0.58), scale=11, bump=0.35, dist=0.006, rough=0.25, wet=0.85, sss=0.5, sss_scale=0.05, radius=(1, 0.6, 0.3)) if warm else cold
        core = R.flesh(Q.tagged(f"axolemma{k}"), (0.42, 0.22, 0.20), (0.74, 0.48, 0.40), scale=24, bump=0.3, dist=0.003, rough=0.3, wet=0.8, sss=0.4, sss_scale=0.03) if warm else cold
        if warm:
            lag = (0, 0.4, 0.8)[k]
            for mat, power, tail in ((core, 20.0, 0.55), (m, 1.2, 0.30)):           # eo sáng rực, dưới myelin chỉ ửng nhẹ khi xung vụt qua
                nt, p = mat.node_tree, mat.node_tree.nodes["Principled BSDF"]
                d = BK.math_(nt, "SUBTRACT", BK.value(S, nt, lambda g, lag=lag: hop(g) + (0.0 if g > hop.f0 - 2 else -2) - lag), BK.attr(nt, "hopu"))
                rise = BK.math_(nt, "SMOOTH_MIN", BK.math_(nt, "MULTIPLY", BK.math_(nt, "ADD", d, 0.16), 7.0), 1.0, 0.1)
                wave = BK.math_(nt, "MULTIPLY", BK.math_(nt, "MAXIMUM", rise, 0.0), BK.math_(nt, "EXPONENT", BK.math_(nt, "DIVIDE", BK.math_(nt, "MAXIMUM", d, 0.0), -tail)))
                nt.links.new(BK.math_(nt, "MULTIPLY", wave, power * (1.0 if k == 0 else 0.45)), p.inputs["Emission Strength"])
                p.inputs["Emission Color"].default_value = (1.0, 0.44, 0.10, 1)
        line, sleeves, bare = fibre_line(k), [], []
        for i in range(-3, n):
            a = y0 + shift * (k > 0) + pitch * i + GAP / 2
            ys = np.linspace(a, a + LONG, 46)
            u = np.linspace(0, 1, 46)
            nuc = 0.18 * np.exp(-((u - 0.5) / 0.06) ** 2)                           # nhân tế bào Schwann phồng ở giữa đoạn
            cuts = sum(0.055 * np.exp(-((u - q) / 0.008) ** 2) for q in (0.24, 0.40, 0.63, 0.79))   # khe Schmidt–Lanterman
            prof = np.clip(np.sin(math.pi * u), 0, 1) ** 0.16 * (1 + 0.10 * np.exp(-((u - 0.045) / 0.035) ** 2) + 0.10 * np.exp(-((u - 0.955) / 0.035) ** 2)) - cuts
            fn = lambda uu, an, prof=prof, nuc=nuc, i=i: RAD * np.maximum(0.40, prof[:, None] + nuc[:, None] * np.clip(np.cos(an - 1.2 - i), 0, 1) ** 3)  # noqa: E731
            ob = T.pipe(f"my{k}_{i}", line(ys), fn, m, ring=30)
            inner.write(ob, "hopu", np.repeat(i + 0.5 + u - 0.5 + 0.02, 30))
            sleeves.append(ob)
            yb = np.linspace(a - GAP - 0.09, a + 0.09, 14)
            fb = T.pipe(f"no{k}_{i}", line(yb), lambda uu, an: RAD * 0.43 * (1 - 0.16 * np.exp(-((uu - 0.5) / 0.2) ** 2)), core, ring=22)
            inner.write(fb, "hopu", np.full(14 * 22, float(i)))
            bare.append(fb)
        inner.join(sleeves, Q.tagged(f"myelin{k}"))
        inner.join(bare, Q.tagged(f"nodes{k}"))
    rnd = R.rng(12)                                                                 # sợi collagen mảnh giữa các sợi trục
    col_ = T._fiber_mat(Q.tagged("collagen"), (0.30, 0.22, 0.26), (0.62, 0.50, 0.52), grain=200, bump=0.2, wet=0.5, sss=0.01)
    obs = []
    for i in range(70):
        ph, x, z = rnd.uniform(0, 6), rnd.uniform(-1.3, 1.4), rnd.uniform(-1.4, 0.9)
        if math.hypot(x, z) < 0.32 or (x < 0.15 and z > -0.75):
            continue
        ys = np.linspace(-9, end * 0.75, 70)
        obs.append(T.pipe(f"co{i}", np.stack([x + 0.16 * np.sin(0.30 * ys) + 0.10 * np.sin(0.7 * ys + ph), ys, z + 0.10 * np.cos(0.6 * ys + ph)], -1), rnd.uniform(0.003, 0.008), col_, ring=6))
    inner.join(obs, Q.tagged("collagen"))
    wall = inner.vessel_mat(Q.tagged("capillary"), (0.24, 0.016, 0.018), (0.52, 0.060, 0.045))
    ys = np.linspace(-9, end * 0.8, 120)
    T.pipe(Q.tagged("capillary"), np.stack([1.15 + 0.2 * np.sin(0.4 * ys), ys, 0.75 + 0.15 * np.cos(0.5 * ys)], -1), 0.20, wall, ring=30)
    for at, p, c, s in (((-1.6, -1.2, 1.5), 46, (1.0, 0.86, 0.72), 0.9), ((1.5, 0.8, 0.9), 34, (0.46, 0.60, 1.0), 0.8)):   # hai đèn đi cùng xung
        ob = R.area(at, (0, 0, 0), p, c, s)
        ob.visible_camera = False
        q = (-Vector(at)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        S.move(ob, lambda g, at=at, q=q: Matrix.Translation(soft(g) + Vector(at)) @ q)


STAGES = {"slice": slice_, "crush": crush, "axon": axon}
