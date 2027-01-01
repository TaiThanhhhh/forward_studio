"""Bên trong cơ thể của phim chuột rút: dây thần kinh bị phong bế, tuỷ sống, neuron vận động, bản vận động, thoi cơ, cơ quan gân Golgi, máu.

Màu nhất quán cả phim: cam = "go", xanh = "stop"."""
import math

import body_kit as BK
import moves
import neuro_kit as NK
import numpy as np
from cramp_kit import MARCUS_LAB, ramp01
from mathutils import Matrix, Vector

FPS = 30
DARK = (0.012, 0.0055, 0.0060)


def ramp(g, a, b):
    return ramp01((g - a) / max(1e-6, b - a))


def _lights(at=(0, 0, 0), key=60, rim=52, warm=(1.0, 0.86, 0.72), cool=(0.50, 0.70, 1.0)):
    x, y, z = at
    BK.lamp((x - 0.95, y - 1.45, z + 0.95), at, key, warm, 0.9)
    BK.lamp((x + 1.15, y + 0.35, z + 0.75), at, rim, cool, 0.9)
    return BK.lamp((x + 0.75, y - 1.35, z - 0.70), at, 12, (1.0, 0.52, 0.38), 1.0)


def c08gate(S):
    """Dây thần kinh ở chân: thuốc tê loang quanh dây, xung từ bàn chân đi lên tới đó thì tắt."""
    f0, f_b = S.f("C08", 0), S.f("C08", "blocked")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    NK.blocked_nerve(S, lambda _g: 7.0, lambda g: ramp(g, f0 + 2, f_b + 12))
    BK.bed(S, y=0.85, z=(-1.9, 1.9), wide=1.7, seed=8, fat=8, webs=0)
    _lights((0, 0, 0))


def c09cord(S):
    """Đốt sống cắt ngang: tuỷ sống với cánh bướm chất xám; sừng trước sáng lên, đó là ổ neuron vận động."""
    f_cell = S.f("C09", "nerve")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    NK.cord(S, size=12.0, fire=lambda g: 3.4 * ramp(g, f_cell - 16, f_cell + 6) * (0.75 + 0.25 * math.sin(g * 0.5)))
    BK.lamp((-0.9, -0.8, 1.6), (0, 0, 0), 58, (1.0, 0.88, 0.74), 0.8)
    BK.lamp((1.1, 0.9, 0.9), (0, 0, 0), 46, (0.52, 0.72, 1.0), 0.8)


def _cell(S, name, fire, axon_beat, amp, *, go=None, stop=None, shake=None):
    """Một neuron vận động giữa các neuron mờ phía sau, sợi "go" tới từ bên trái, sợi "stop" từ bên phải."""
    skin = NK.soma_mat(S, f"{name}_soma", fire)
    axon = [(0.02, -0.02, -0.55), (-0.05, -0.04, -0.95), (0.03, 0.0, -1.5), (0.0, 0.05, -2.4)]
    root, _spots, _tips = NK.neuron(S, name, (0, 0, 0), skin, seed=4, axon=axon, axon_mat=BK.nerve_mat(S, f"{name}_ax", beat=axon_beat, amp=amp, spread=0.9, tail=9.0))
    if shake:
        S.move(root, lambda g: Matrix.Translation((0.004 * shake(g) * math.sin(g * 0.92), 0, 0.003 * shake(g) * math.cos(g * 0.71))))
    far = NK.soma_mat(S, f"{name}_far", None, dark=(0.10, 0.09, 0.17), light=(0.28, 0.24, 0.32))
    for i, (p, sz) in enumerate((((-0.95, 1.25, 0.55), 1.0), ((0.90, 1.05, -0.25), 0.85), ((0.35, 1.7, 1.05), 1.0))):
        NK.neuron(S, f"{name}_n{i}", p, far, size=sz, seed=11 + i, arms=7)
    for side, spec, col in ((-1, go, NK.GO), (1, stop, NK.STOP)):
        if not spec:
            continue
        beat, power = spec
        m = BK.nerve_mat(S, f"{name}_in{side}", col, beat=beat, amp=power, spread=1.15, tail=7.0, idle=0.0)
        rows = []
        for i in range(7):
            a, b = -1.05 + 0.36 * i, (-0.75, 0.15, -0.30, 0.45, -0.60, 0.05, -0.35)[i]
            d = np.array([side * math.cos(a) * math.cos(b), math.sin(b) - 0.20, math.sin(a)])
            d /= np.linalg.norm(d)
            rows.append((d * np.array([0.150, 0.138, 0.168]), d))
        NK.inputs(S, f"{name}_go" if side < 0 else f"{name}_stop", rows, (side * 1.7, -0.15, 0.35), m, r=0.0105, seed=5 + side)
    _lights((0, 0, 0.05), 46, 60)


def c09cell(S):
    """Neuron vận động bắn xung xuống sợi trục."""
    f_tell = S.f("C09", "tell")
    if S.ghost:
        return
    BK.dark(S, (0.007, 0.0065, 0.014), exposure=0.1)
    n = lambda g: (g - f_tell) / FPS * 1.7   # noqa: E731
    _cell(S, "motor", lambda g: 0.15 + 0.95 * math.exp(-((n(g) + 0.06) % 1.0) * 5.0), n, lambda _g: 7.5)


def c09fibre(S):
    """Bản vận động: xung tới, sóng điện lan dọc sợi cơ, cả bó co ngắn lại và phình to đúng từ "squeeze"."""
    f_when, f_sq = S.f("C09", "when"), S.f("C09", "squeeze")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    sq = lambda g: ramp(g, f_sq - 4, f_sq + 12)   # noqa: E731
    m = NK.fibre_mat(S, "fibre9", pitch=0.036, flash=lambda g: -0.4 + 2.4 * ramp(g, f_when + 4, f_sq + 6))
    back = NK.fibre_mat(S, "fibre9b", pitch=0.036, dark=(0.15, 0.013, 0.011), light=(0.42, 0.10, 0.070))
    NK.fibre(S, "hero", (0, 0, 0), 0.200, m, half=2.0, axis="X", squeeze=sq, seed=3, nuclei=12, bend=0.0)
    for i, (y, z) in enumerate(((0.10, 0.43), (0.12, -0.44), (0.42, 0.20), (0.44, -0.22), (0.36, 0.66), (0.38, -0.68), (0.80, 0.0), (0.75, 0.46), (0.76, -0.46))):
        NK.fibre(S, f"mate{i}", (0, y, z), 0.205, back, half=2.0, axis="X", squeeze=sq, seed=20 + i, nuclei=5 if i < 4 else 0)
    nm = BK.nerve_mat(S, "plate", NK.GO, beat=lambda g: (g - f_when) / FPS * 1.6 + 0.55, amp=lambda _g: 8.0, spread=1.0, tail=8.0)
    NK.endplate(S, "endplate", (0, 0, 0), nm, r=0.2, frm=(-0.45, -0.75, 1.25))
    _lights((0, -0.1, 0))


def c10spindle(S):
    """Thoi cơ: cơ bị kéo, vòng dây quanh sợi nội thoi giãn ra và bắn xung "go"."""
    f0 = S.f("C10", 0)
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    pull = lambda g: 0.5 - 0.5 * math.cos((g - f0) / FPS * 2 * math.pi / 1.5)   # noqa: E731
    n = BK.count(lambda g: 95 + 130 * pull(g), f0 - 6)
    NK.spindle(S, BK.nerve_mat(S, "ia", NK.GO, beat=n, amp=lambda g: 5.0 + 3.0 * pull(g), spread=2.2, tail=8.0), stretch=pull)
    m = NK.fibre_mat(S, "around", pitch=0.036, dark=(0.17, 0.015, 0.012), light=(0.46, 0.115, 0.080))
    NK.pack_of(S, "big", m, [(-0.46, 0.16), (0.50, 0.22), (-0.20, 0.50), (0.24, 0.54), (-0.74, 0.50), (0.76, 0.58), (0.0, 0.86)], 0.185, half=2.0, nuclei=6)
    _lights((0, 0, 0.05))


def c10tendon(S):
    """Cơ quan gân Golgi: nhánh dây luồn giữa sợi collagen, bị kéo thì bắn xung "stop"."""
    f0 = S.f("C10", "and")
    if S.ghost:
        return
    BK.dark(S, (0.007, 0.0065, 0.012), exposure=0.1)
    pull = lambda g: 0.5 - 0.5 * math.cos((g - f0) / FPS * 2 * math.pi / 1.5)   # noqa: E731
    n = BK.count(lambda g: 85 + 90 * pull(g), f0 - 6)
    NK.golgi(S, BK.nerve_mat(S, "ib", NK.STOP, beat=n, amp=lambda g: 5.5 + 3.0 * pull(g), spread=2.2, tail=8.0), pull=pull)
    BK.bed(S, y=1.15, z=(-1.9, 2.4), wide=1.9, seed=9, fat=6, webs=0)
    _lights((0, 0, 0.1))


def c10cell(S):
    """Hai luồng tin cùng tới một neuron: "go" bên trái, "stop" bên phải; neuron đứng yên, cân bằng."""
    f_stop = S.f("C10", "stop")
    if S.ghost:
        return
    BK.dark(S, (0.007, 0.0065, 0.014), exposure=0.1)
    n = lambda g: g / FPS * 1.5   # noqa: E731
    calm = lambda g: 1 - ramp(g, f_stop - 4, f_stop + 12)   # noqa: E731
    _cell(S, "balance", lambda g: 0.10 + 0.8 * calm(g) * math.exp(-(n(g) % 1.0) * 4.0), n, lambda g: 6.0 * calm(g), go=(lambda g: n(g) + 0.3, lambda _g: 4.5), stop=(lambda g: n(g) * 1.2, lambda g: 5.0 + 5.0 * (1 - calm(g))))


def c11fibres(S):
    """Cơ mỏi: sợi xỉn màu, run lẩy bẩy từng nhịp không đều."""
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    m = NK.fibre_mat(S, "tired", pitch=0.036, tired=0.42, dark=(0.20, 0.030, 0.026), light=(0.50, 0.17, 0.13))
    spots = [(0.0, 0.0), (-0.40, 0.10), (0.41, 0.09), (-0.20, 0.36), (0.22, 0.38), (-0.66, 0.40), (0.68, 0.42), (0.0, 0.72), (-0.45, 0.72), (0.46, 0.74)]
    for i, (x, y) in enumerate(spots):
        jit = lambda g, i=i: max(0.0, 0.30 + 0.22 * math.sin(g * 0.95 + i * 1.7) * math.sin(g * 0.23 + i) + 0.10 * math.sin(g * 1.9 + 2.3 * i))   # noqa: E731
        NK.fibre(S, f"tired{i}", (x, y, 0), 0.198, m, half=2.0, squeeze=jit, seed=40 + i, nuclei=8 if i < 5 else 3)
    _lights((0, 0, 0))


def c11spindle(S):
    """Thoi cơ gào to hơn: xung dày và sáng dần từ "louder"."""
    f_go, f_loud = S.f("C11", "go"), S.f("C11", "louder")
    if S.ghost:
        return
    BK.dark(S, DARK, exposure=0.1)
    up = lambda g: ramp(g, f_go - 4, f_loud + 14)   # noqa: E731
    n = BK.count(lambda g: 110 + 260 * up(g), f_go - 10)
    NK.spindle(S, BK.nerve_mat(S, "ia_hot", (1.0, 0.24, 0.03), beat=n, amp=lambda g: 4.0 + 8.0 * up(g), spread=2.2, tail=5.0), stretch=lambda g: 0.5 + 0.5 * math.sin(g * 0.8) * up(g))
    m = NK.fibre_mat(S, "around11", pitch=0.036, tired=0.35, dark=(0.17, 0.015, 0.012), light=(0.46, 0.115, 0.080))
    NK.pack_of(S, "big", m, [(-0.46, 0.16), (0.50, 0.22), (-0.20, 0.50), (0.24, 0.54), (-0.74, 0.50), (0.76, 0.58), (0.0, 0.86)], 0.185, half=2.0, nuclei=6)
    _lights((0, 0, 0.05))


def c11cell(S):
    """Neuron mất cân bằng: "stop" tắt dần, "go" dồn dập, neuron bắn liên tục."""
    f_stop, f_weak = S.f("C11", "stop"), S.f("C11", "weaker")
    if S.ghost:
        return
    BK.dark(S, (0.010, 0.0060, 0.010), exposure=0.1)
    hot = lambda g: ramp(g, f_stop + 4, f_weak + 14)   # noqa: E731
    n = BK.count(lambda g: 100 + 300 * hot(g), f_stop - 10)
    _cell(S, "storm", lambda g: 0.18 + (0.45 + 1.05 * hot(g)) * math.exp(-(n(g) % 1.0) * 2.2), n, lambda g: 5.0 + 5.0 * hot(g), go=(lambda g: n(g) + 0.4, lambda g: 5.0 + 5.0 * hot(g)),
          stop=(lambda g: g / FPS * lerp_(1.8, 0.8, hot(g)), lambda g: 8.0 * (1 - hot(g)) ** 1.5), shake=hot)


def lerp_(a, b, u):
    return a + (b - a) * u


def c14vein(S):
    """Trong lòng mạch: hồng cầu trôi trong huyết tương, muối hoà tan (chấm sáng nhỏ li ti) vẫn thưa đều như cũ."""
    f0 = S.f("C14", 0)
    if S.ghost:
        return
    BK.dark(S, (0.030, 0.008, 0.006), exposure=0.0)
    ys = np.linspace(-2.6, 5.0, 90)
    pts = np.stack([0.10 * np.sin(0.7 * ys), ys, 0.08 * np.cos(0.6 * ys)], -1)
    BK.wall("wall14", pts, 0.78, BK.lumen_mat("endo14", (0.30, 0.034, 0.030), (0.66, 0.17, 0.12)))
    BK.blood(S, pts, 0.74, lambda g: (g - f0) / FPS * 1.15, n=120, r=0.095, fill=0.86, pale=0)
    import props as Q  # noqa: PLC0415
    import rig as R  # noqa: PLC0415
    ion = R.solid(Q.tagged("ion"), (0.95, 0.97, 1.0), rough=0.1, glow=1.5)
    rnd = np.random.RandomState(4)
    for i in range(70):
        q, a, y0, r = math.sqrt(rnd.rand()) * 0.62, rnd.uniform(0, 6.283), rnd.uniform(0, 5.6), rnd.uniform(0.0035, 0.006)
        ob = R.ball((0, 0, 0), r, ion, 10)
        S.move(ob, lambda g, q=q, a=a, y0=y0, i=i: Matrix.Translation((math.cos(a) * q + 0.02 * math.sin(g * 0.07 + i), (y0 + (g - f0) / FPS * 1.0 * (1 - q)) % 5.6 - 1.2, math.sin(a) * q + 0.02 * math.cos(g * 0.06 + i))))
    BK.lamp((0.15, -1.7, 0.30), (0, 0.6, 0), 11, (1.0, 0.86, 0.74), 0.5)
    BK.lamp((-0.30, 0.9, 0.35), (0, 2.2, 0), 9, (1.0, 0.62, 0.48), 0.5)
    BK.glow_end((0, 4.4, 0), (0, 0, 0), 16, 0.9)


def c14throat(S):
    """Vị chua chạm họng: tín hiệu chạy theo dây từ thành họng lên thân não rồi xuống tuỷ sống."""
    f0 = S.f("C14", "so")
    mv = moves.stand("relaxed", seed=7, at=(0.0, 0.0, 0.0), yaw=0.0, face="surprise", look=(0.0, -1.5, 1.52))
    look = {**MARCUS_LAB, "xray": {"at": ["head", "neck"], "r": 0.17, "amount": [(S.l("C14", "so"), 0.9), (S.l("C14", 1), 0.9)], "show": ["bone", "brain", "nerve"], "glass": 0.55}}
    S.person("hero", look=look, seed=7, keys=[(f0, moves.mood("pain", 0.55), 5), (f0 + 34, {**moves.mood("relief", 0.9), "smile": 0.3}, 8)], **mv)
    if S.ghost:
        return
    BK.dark(S, (0.014, 0.012, 0.020), exposure=0.15)
    n = lambda g: (g - f0) / FPS * 1.5   # noqa: E731
    m = BK.nerve_mat(S, "reflex", NK.STOP, beat=n, amp=lambda g: 8.0 * ramp(g, f0, f0 + 8), spread=1.0, tail=6.0, idle=0.12)
    way = [(0.012, -0.070, 1.505), (0.014, -0.055, 1.525), (0.010, -0.036, 1.552), (0.004, -0.024, 1.575), (0.0, -0.012, 1.560), (0.0, 0.004, 1.50), (0.0, 0.010, 1.40), (0.0, 0.016, 1.28)]
    BK.cable("reflex", way, 0.0040, m, u0=0.0, u1=1.0)
    for i in range(7):                                                             # đầu dây toả trên thành sau họng
        a = i / 6 * 2 - 1
        NK.T.pipe(f"twig{i}", NK.smooth_path([(0.012, -0.070, 1.505), (0.012 * a, -0.076, 1.500 - 0.010 * abs(a)), (0.017 * a, -0.079, 1.485 - 0.018 * (i % 3) / 2)], 24, 4), lambda u, _a: 0.0016 * (1 - 0.45 * u), m, ring=8, u0=0.02, u1=0.0)
    BK.lamp((1.3, -0.9, 1.75), (0, 0, 1.5), 60, (1.0, 0.88, 0.74), 1.0)
    BK.lamp((-0.7, 0.9, 1.9), (0, 0, 1.5), 60, (0.55, 0.75, 1.0), 1.0)


def c14calm(S):
    """Neuron đang bắn loạn dịu lại: thân tối dần, sợi trục im."""
    f_calm, f_n = S.f("C14", "calmed"), S.f("C14", "nerve")
    if S.ghost:
        return
    BK.dark(S, (0.007, 0.0065, 0.014), exposure=0.1)
    hot = lambda g: 1 - ramp(g, f_calm - 2, f_n + 12)   # noqa: E731
    n = BK.count(lambda g: 60 + 320 * hot(g), f_calm - 12)
    _cell(S, "calming", lambda g: 0.08 + 1.3 * hot(g) * math.exp(-(n(g) % 1.0) * 2.2), n, lambda g: 9.0 * hot(g), stop=(lambda g: g / FPS * 1.9, lambda g: 5.0 + 5.0 * (1 - hot(g))), shake=hot)


STAGES = {f.__name__: f for f in (c08gate, c09cord, c09cell, c09fibre, c10spindle, c10tendon, c10cell, c11fibres, c11spindle, c11cell, c14vein, c14throat, c14calm)}
__all__ = ["STAGES", "Vector"]
