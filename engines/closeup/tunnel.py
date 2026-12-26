"""D-055 — bên trong cơ thể: máy quay chui hẳn qua da rồi bay dọc dây thần kinh, giữa bó cơ, động mạch, tĩnh mạch, mỡ và mô liên kết.

  nerve  hành lang trong chân, có lớp da – mỡ – mạc ở cửa vào     press  cùng hành lang, thêm xương và khối cơ ép bẹp dây tại XP
  axon   bên trong dây thần kinh: từng sợi trục có bao myelin

Toạ độ máy tính theo hành lang: x = dọc dây (0 cửa vào … L), y ngang, z cao, gốc là tâm dây. Phóng to khoảng năm lần so với thật.
Kênh dùng: press (0..1 độ ép), cut (0..1 xung chết sau chỗ ép), beat (độ sáng chuỗi xung), noise (0..1 phát loạn), door (0..1 da mở ra ở cửa vào)."""
import math

import bpy
import clips_body as B
import inner
import inside
import numpy as np
import rig as R
from mathutils import Matrix, Quaternion, Vector

L, XP, WALL = 4.2, 2.3, 0.44
HOT = (1.0, 0.40, 0.07)


def line(x):
    x = np.asarray(x, float)
    return np.stack([x, 0.070 * np.sin(1.5 * x + 0.4), 0.050 * np.sin(2.1 * x + 1.2)], -1)


def pipe(name, pts, radius, mat, *, ring=20, u0=0.0, u1=1.0, squash=5.0, tone=0.5, ten=0.0):
    """Ống theo đường `pts`; radius(u, góc) hoặc một số. Ghi sẵn toạ độ thớ dọc (`fib`), vị trí dọc (`u`) cho vật liệu cơ, dây, mạch."""
    p = np.asarray(pts, float)
    n = len(p)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    ref = np.array([0.0, 0.0, 1.0]) if abs(t[:, 2]).max() < 0.9 else np.array([0.0, 1.0, 0.0])
    side = np.cross(t, ref)
    side /= np.linalg.norm(side, axis=1)[:, None]
    up = np.cross(side, t)
    u, a = np.linspace(0, 1, n)[:, None], np.linspace(0, math.tau, ring, endpoint=False)[None]
    r = np.broadcast_to(radius(u, a) if callable(radius) else np.full((1, 1), float(radius)), (n, ring))
    v = p[:, None] + side[:, None] * (np.cos(a) * r)[..., None] + up[:, None] * (np.sin(a) * r)[..., None]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(ring), indexing="ij")
    f = np.stack([i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j], -1).reshape(-1, 4)
    ob = R.mesh_from(name, [tuple(q) for q in v.reshape(-1, 3)], [tuple(int(x) for x in q) for q in f], mat)
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])[:, None] * np.ones((1, ring))
    inner.write(ob, "u", np.broadcast_to(u0 + (u1 - u0) * u, (n, ring)))
    inner.write(ob, "fib", np.stack([far * 0.05, np.cos(a) * r, np.sin(a) * r], -1) / squash + np.array([0, tone * 0.7, tone * 0.3]), "FLOAT_VECTOR")
    inner.write(ob, "tone", np.full((n, ring), tone))
    inner.write(ob, "ten", np.full((n, ring), ten))
    return ob


def bumps(rnd, amp, waves=5):
    """Bán kính gồ ghề tự nhiên theo góc và chiều dài."""
    k = [(rnd.randint(1, 5), rnd.uniform(0.4, 3.2), rnd.uniform(0, 6.28), rnd.uniform(0.4, 1.0)) for _ in range(waves)]
    return lambda u, a: 1 + amp * sum(w * np.sin(m * a + s * 6.28 * u + p) for m, s, p, w in k) / waves


# ---------------------------------------------------------------- vật liệu
def _fiber_mat(name, dark, light, *, grain=900, bump=0.5, wet=0.5, sss=0.012):
    """Mô có thớ chạy dọc: vỏ dây thần kinh, mô liên kết."""
    m, nt, p = R._nodes(name)
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "fib"
    v = at.outputs["Vector"]
    fine, big = R._noise(nt, v, grain, 5, 0.62), R._noise(nt, v, grain * 0.22, 3, 0.5)
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    nt.links.new(fine, mix.inputs[0])
    mix.inputs[1].default_value = 0.55
    half = nt.nodes.new("ShaderNodeMath")
    half.operation, half.inputs[1].default_value = "MULTIPLY", 0.45
    nt.links.new(big, half.inputs[0])
    nt.links.new(half.outputs[0], mix.inputs[2])
    nt.links.new(R._ramp(nt, mix.outputs[0], [(0.36, dark), (0.62, light)]), p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.42, wet, 0.14
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.4, sss
    p.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.22)
    R._bump(nt, p, mix.outputs[0], bump, 0.004)
    return m


def _pulse(m, K, n_frames, *, cut_at=XP / L):
    """Chuỗi xung sáng chạy dọc dây, chết ở chỗ bị ép; `noise` thì từng đoạn tự loé."""
    nt = m.node_tree
    n, p = inside.Nodes(nt), nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "u"
    u = at.outputs["Fac"]
    clock = inside.ticking(n, K, n_frames, 30)
    ph = n.op("FRACT", n.op("SUBTRACT", n.op("MULTIPLY", clock, SPEED / GAP), n.op("MULTIPLY", u, L / GAP)))
    beat = n.op("MULTIPLY", n.op("MULTIPLY", n.op("ADD", n.op("POWER", ph, 26.0), n.op("MULTIPLY", n.op("POWER", ph, 5.0), 0.10)), n.op("SUBTRACT", 1.0, n.step(ph, 0.955, 1.0))), n.val(inside.keys(K, "beat")))
    alive = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", n.val(inside.keys(K, "cut")), n.step(u, cut_at - 0.045, cut_at)))
    wild = nt.nodes.new("ShaderNodeTexWhiteNoise")
    wild.noise_dimensions = "2D"
    pair = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(n.op("FLOOR", n.op("MULTIPLY", u, 34.0)), pair.inputs[0])
    nt.links.new(n.op("FLOOR", n.op("MULTIPLY", clock, 9.0)), pair.inputs[1])
    nt.links.new(pair.outputs[0], wild.inputs["Vector"])
    fizz = n.op("MULTIPLY", n.op("MULTIPLY", n.step(wild.outputs["Value"], 0.80, 0.88), 9.0), n.val(inside.keys(K, "noise")))
    bell = n.op("SINE", n.op("MULTIPLY", n.op("FRACT", n.op("MULTIPLY", u, 34.0)), math.pi))
    p.inputs["Emission Color"].default_value = (*HOT, 1)
    nt.links.new(n.op("ADD", n.op("MULTIPLY", beat, alive), n.op("ADD", n.op("MULTIPLY", fizz, bell), 0.02)), p.inputs["Emission Strength"])


SPEED, GAP = 3.1, 1.15                                                             # xung chạy (đơn vị/giây), khoảng cách hai xung


# ---------------------------------------------------------------- hành lang trong chân
def corridor(K, frames, press=False):
    rnd = R.rng(11)
    n_frames = max(frames) + 2
    muscle = inner.muscle_mat()
    muscle.name = "wall"
    xs = np.linspace(-0.15, L + 0.8, 150)
    mid = line(xs)
    k = 17
    for i in range(k):                                                             # thành: các bó cơ dài xếp quanh hành lang
        a, r = math.tau * i / k + rnd.uniform(-0.07, 0.07), rnd.uniform(0.105, 0.150)
        far = WALL + r * 0.72 + rnd.uniform(0.0, 0.05)
        wob, w2 = rnd.uniform(0, 6), rnd.uniform(0.5, 1.3)
        c = mid + np.stack([xs * 0, math.cos(a) * (far + 0.030 * np.sin(w2 * xs * 2 + wob)), math.sin(a) * (far + 0.030 * np.cos(w2 * xs * 2 + wob))], -1)
        pipe(f"bundle{i}", c, _strands(rnd, r), muscle, ring=72, squash=4.2, tone=rnd.random())
    for i in range(k):                                                             # lớp sau lấp khe
        a = math.tau * (i + 0.5) / k
        c = mid + np.stack([xs * 0, xs * 0 + math.cos(a) * (WALL + 0.24), xs * 0 + math.sin(a) * (WALL + 0.24)], -1)
        pipe(f"back{i}", c, 0.15, muscle, ring=18, squash=4.2, tone=rnd.random() * 0.4)
    nerve = _fiber_mat("cable", (0.50, 0.31, 0.12), (0.92, 0.74, 0.42), grain=760, bump=0.7, wet=0.7)
    _pulse(nerve, K, n_frames)
    groove = bumps(rnd, 0.10)
    cable = pipe("cable", mid, lambda u, a: 0.066 * groove(u, a) * (1 + 0.05 * np.cos(7 * a + 9 * u)), nerve, ring=56, squash=3.0)
    art, vein = R.flesh("art", (0.36, 0.012, 0.010), (0.70, 0.045, 0.030), scale=38, bump=0.25, dist=0.004, sss_scale=0.02, wet=0.9, rough=0.24), R.flesh("ven", (0.030, 0.040, 0.150), (0.10, 0.14, 0.36), scale=34, bump=0.25, dist=0.004, sss_scale=0.02, wet=0.9, rough=0.26)
    pipes = [cable]
    for name, m, r, a0, d in (("art", art, 0.050, 0.55 if press else 2.45, 0.185), ("ven", vein, 0.062, -0.45 if press else 3.75, 0.200), ("ven2", vein, 0.026, 0.05 if press else 3.1, 0.300)):   # chỗ ép: mạch nằm phía sau, chừa mặt trước cho máy
        a = a0 + (0.12 if press else 0.35) * np.sin(1.1 * xs + a0)
        g = bumps(rnd, 0.07)
        pipes.append(pipe(name, mid + np.stack([xs * 0, np.cos(a) * d, np.sin(a) * d], -1), lambda u, b, r=r, g=g: r * g(u, b), m, ring=36))
    tiny = R.flesh("tiny", (0.40, 0.015, 0.010), (0.75, 0.06, 0.04), scale=50, bump=0.1, sss_scale=0.01, wet=0.8)
    for i in range(7):                                                             # mao mạch bò trên dây
        s, turn_, off = np.linspace(rnd.uniform(0, L - 1.4), 0, 60), rnd.uniform(1.5, 4.0) * rnd.choice((-1, 1)), rnd.uniform(0, 6)
        s = np.linspace(s[0], s[0] + rnd.uniform(0.7, 1.4), 60)
        a = off + turn_ * (s - s[0]) + 0.3 * np.sin(9 * s)
        ob = pipe(f"capil{i}", line(s) + np.stack([s * 0, np.cos(a) * 0.0685, np.sin(a) * 0.0685], -1), lambda u, b: 0.0042 * (1 - 0.5 * u), tiny, ring=8)
        pipes.append(ob)
    for i in range(9):                                                             # mao mạch bò trên thành cơ
        s = np.linspace(rnd.uniform(0, L - 1.6), 0, 2)[0]
        s = np.linspace(s, s + rnd.uniform(0.9, 1.8), 70)
        a = rnd.uniform(0, 6.28) + rnd.uniform(-0.7, 0.7) * (s - s[0]) + 0.05 * np.sin(14 * s)
        pipe(f"wallvein{i}", line(s) + np.stack([s * 0, np.cos(a) * (WALL - 0.035), np.sin(a) * (WALL - 0.035)], -1), lambda u, b: 0.008 * (1 - 0.6 * u), rnd.choice((tiny, vein)), ring=8)
    _webs(rnd, press)
    _fat(rnd)
    _dust(rnd, frames)
    if press:
        _press(K, frames, pipes, muscle)
    else:
        _door(K, frames)
    _sparks(K, frames, press)
    R.area((L + 0.7, 0, 0.1), (0, 0, 0), 7, (1.0, 0.36, 0.16), 0.5)                 # quầng đỏ ấm cuối đường
    R.area((L * 0.45, 0.30, 0.38), (L * 0.45, 0, 0), 2.0, (0.45, 0.62, 1.0), 2.6, size_y=0.10)   # viền lạnh từ trên


def _strands(rnd, r):
    """Mặt cắt một bó cơ: nhiều sợi con lồi lên nên có rãnh dọc rõ."""
    n, g, p = rnd.randint(13, 17), bumps(rnd, 0.10), rnd.uniform(0, 6)
    return lambda u, a: r * g(u, a) * (0.93 + 0.085 * np.abs(np.sin(n / 2 * a + p + 0.9 * np.sin(5 * u + p))) ** 0.7)


def _webs(rnd, press=False):
    """Mô liên kết: hàng trăm sợi trắng mảnh giăng từ dây ra thành, có sợi chẻ nhánh."""
    m = _fiber_mat("web", (0.55, 0.42, 0.34), (0.95, 0.85, 0.74), grain=400, bump=0.2, wet=0.8, sss=0.006)
    obs = []
    for i in range(210):
        x, a = rnd.uniform(0.0, L + 0.4), rnd.uniform(0, math.tau)
        x2, chord = x + rnd.uniform(-0.22, 0.22), rnd.random() < 0.4
        a2 = a + (rnd.choice((-1, 1)) * rnd.uniform(0.7, 1.3) if chord else rnd.uniform(-0.5, 0.5))
        r0, r1 = WALL + 0.03 if chord else 0.050, WALL + 0.03                      # hai đầu luôn cắm vào mô, không có đầu cụt lơ lửng
        if press and abs(x - XP) < 0.75:
            continue
        p, q = line(x) + np.array([0, math.cos(a) * r0, math.sin(a) * r0]), line(x2) + np.array([0, math.cos(a2) * r1, math.sin(a2) * r1])
        s = np.linspace(0, 1, 14)[:, None]
        bow = np.array([rnd.uniform(-0.05, 0.05) for _ in range(3)])
        c, w = p + (q - p) * s + bow * np.sin(math.pi * s), 0.0006 + 0.0022 * rnd.random() ** 2.5
        obs.append(pipe(f"web{i}", c, lambda u, b, w=w: w * (1 + 2.2 * (2 * np.abs(u - 0.5)) ** 6), m, ring=7))
        if rnd.random() < 0.35:
            e = c[8] + np.array([rnd.uniform(-0.12, 0.12) for _ in range(3)])
            obs.append(pipe(f"twig{i}", c[8] + (e - c[8]) * s, lambda u, b, w=w: w * 0.7 * (1 - 0.97 * u), m, ring=6))
    inner.join(obs, "webs")


def _fat(rnd):
    """Mỡ: chùm hạt vàng bóng nằm trong khe giữa các bó cơ."""
    m = R.flesh("fat", (0.62, 0.36, 0.09), (0.95, 0.70, 0.27), scale=30, bump=0.12, dist=0.003, sss_scale=0.030, wet=0.9, rough=0.22, radius=(1, 0.6, 0.2))
    spots = []
    for _ in range(34):
        x, a = rnd.uniform(0.0, L + 0.4), rnd.uniform(0, math.tau)
        for _k in range(rnd.randint(5, 12)):
            b, d = a + rnd.gauss(0, 0.13), WALL - 0.005 + rnd.gauss(0, 0.022)
            spots.append((line(x + rnd.gauss(0, 0.07)) + np.array([0, math.cos(b) * d, math.sin(b) * d]), rnd.uniform(0.016, 0.036)))
    R.dots("fat", spots, m, seg=3)


def _dust(rnd, frames):
    """Hạt li ti trôi trong dịch mô: cho cảm giác tốc độ và chiều sâu."""
    m = R.solid("dust", (0.9, 0.6, 0.42), rough=0.3, glow=0.35)
    ob = R.dots("dust", [(line(x) + np.array([0, math.cos(a) * d, math.sin(a) * d]), rnd.uniform(0.0008, 0.0026)) for x, a, d in ((rnd.uniform(0, L), rnd.uniform(0, 6.28), rnd.uniform(0.10, 0.40)) for _ in range(420))], m)
    for f, x in ((frames[0] - 1, 0.0), (frames[-1] + 1, 0.0009 * len(frames))):
        ob.location.x = x
        ob.keyframe_insert("location", index=0, frame=f)
    return ob


def _door(K, frames):
    """Cửa vào: da, mỡ, mạc xếp lớp; `door` 0 → 1 mở rộng dần để máy chui qua."""
    rnd = R.rng(4)
    skin = R.flesh("doorskin", (0.50, 0.250, 0.165), (0.64, 0.350, 0.240), scale=60, bump=0.35, dist=0.004, sss_scale=0.03, wet=0.15, rough=0.5)
    red = R.flesh("dermis", (0.55, 0.10, 0.07), (0.80, 0.28, 0.20), scale=30, bump=0.3, dist=0.004, sss_scale=0.03, wet=0.8, rough=0.3)
    yellow = R.flesh("doorfat", (0.66, 0.38, 0.10), (0.97, 0.72, 0.30), scale=20, bump=0.2, dist=0.004, sss_scale=0.035, wet=0.9, rough=0.24, radius=(1, 0.6, 0.2))
    white = _fiber_mat("fascia", (0.52, 0.36, 0.30), (0.93, 0.83, 0.74), grain=300, bump=0.5, wet=0.9)
    c = line(-0.15)
    for name, x, thick, m, hole in (("doorskin", -0.62, 0.05, skin, 0.15), ("dermis", -0.565, 0.06, red, 0.155), ("fascia", -0.20, 0.03, white, 0.24)):
        prof = [(-thick / 2, 1.0), (-thick / 2, 0.55), (-thick / 2, 0.30), (-thick / 2, 0.16), (-thick / 2, 0.05), (0, 0.0), (thick / 2, 0.05), (thick / 2, 0.30), (thick / 2, 1.0)]
        ring, vs, big = 64, [], []
        lump = bumps(rnd, 0.16)
        for px, t in prof:
            for j in range(ring):
                a = math.tau * j / ring
                k = float(lump(np.array(0.3), np.array(a)))
                r0, r1 = 0.002 + (1.4 - 0.002) * t, hole * k + (1.4 - hole * k) * t
                vs.append((x + px, math.cos(a) * r0, math.sin(a) * r0))
                big.append((x + px + 0.10 * (1 - t) ** 3, math.cos(a) * r1, math.sin(a) * r1))
        n = len(prof)
        ob = R.mesh_from(name, vs, [(i * ring + j, i * ring + (j + 1) % ring, (i + 1) * ring + (j + 1) % ring, (i + 1) * ring + j) for i in range(n - 1) for j in range(ring)], m)
        inner.write(ob, "fib", [(q[1] * 0.02, q[2], q[0]) for q in vs], "FLOAT_VECTOR")
        ob.location = (0, float(c[1]), float(c[2]))
        ob.shape_key_add(name="Basis")
        kb = ob.shape_key_add(name="open")
        kb.data.foreach_set("co", np.array(big).ravel())
        lag = {"doorskin": 0.0, "dermis": 0.05, "fascia": 0.22}[name]
        for f in range(frames[0] - 1, frames[-1] + 2):
            v = inside.value(inside.keys(K, "door"), f)
            kb.value = min(1.0, max(0.0, (v - lag) / (1 - lag)))
            kb.keyframe_insert("value", frame=f)
        R.subdivide(ob, 2)
    spots = []
    for _ in range(520):                                                           # lớp mỡ dưới da: hạt to nhỏ chen nhau quanh lối đi
        a, d, x = rnd.uniform(0, math.tau), 0.17 + 0.42 * rnd.random() ** 0.8, rnd.uniform(-0.52, -0.24)
        spots.append(((x, c[1] + math.cos(a) * d, c[2] + math.sin(a) * d), rnd.uniform(0.022, 0.052)))
    R.dots("doorfat", spots, yellow, seg=3)


def _press(K, frames, pipes, muscle):
    """Chỗ bị ép: dây vắt qua chỏm xương, khối cơ của chân kia đè từ trên xuống nên dây bẹp dí, nở ngang."""
    c = Vector(line(XP))
    bone = R.ball(c + Vector((0, 0, -0.290)), 1.0, B.bone_mat(), seg=96)
    bone.scale, bone.name = (0.34, 0.42, 0.235), "knob"
    R.displace(bone, 0.6, 0.02)
    xs = np.linspace(XP - 0.62, XP + 0.62, 90)
    rnd, pads = R.rng(8), []
    for i in range(7):                                                             # khối cơ đè xuống gồm nhiều bó
        a = (i - 1.5) * 0.105                                                      # lệch ra sau: mặt trước chừa cho máy, khối cơ không trùm lên ống kính
        sag = np.exp(-((xs - XP) / 0.30) ** 2)
        p = np.stack([xs, c.y + a + 0 * xs, c.z + 0.235 + 0.10 * abs(a) - 0.150 * sag * (1 - 2.2 * a * a) + 0.10 * (1 - sag)], -1)
        pads.append(pipe(f"pad{i}", p, _strands(rnd, 0.082), muscle, ring=60, squash=4.2, tone=rnd.random()))
    pad = inner.join(pads, "pad")
    for ob in pipes:
        co = inner.co_of(ob)
        w = np.exp(-(np.abs(co[:, 0] - XP) / 0.21) ** 2.4)
        m = line(co[:, 0])
        flat = co.copy()
        k = 0.80 if ob.name.startswith(("cable", "capil")) else 0.62
        flat[:, 2] = np.where(True, m[:, 2] - 0.036 * w + (co[:, 2] - m[:, 2]) * (1 - k * w), 0)
        flat[:, 1] = m[:, 1] + (co[:, 1] - m[:, 1]) * (1 + 0.95 * w * (k > 0.7) + 0.25 * w * (k < 0.7))
        ob.shape_key_add(name="Basis")
        kb = ob.shape_key_add(name="flat")
        kb.data.foreach_set("co", flat.ravel())
    for f in range(frames[0] - 1, frames[-1] + 2):
        v = inside.value(inside.keys(K, "press"), f)
        pad.location.z = 0.17 * (1 - v) - 0.012 * v
        pad.keyframe_insert("location", index=2, frame=f)
        for ob in pipes:
            kb = ob.data.shape_keys.key_blocks["flat"]
            kb.value = min(1.0, max(0.0, v * 1.12 - 0.12))
            kb.keyframe_insert("value", frame=f)


def _sparks(K, frames, press):
    """Mỗi xung mang theo một ngọn đèn nên thành cơ sáng lên khi nó lướt qua."""
    start = K.get("start") or 0
    for i in range(4):
        li = bpy.data.lights.new("spark", "POINT")
        li.color, li.shadow_soft_size = HOT, 0.05
        ob = bpy.data.objects.new("spark", li)
        bpy.context.collection.objects.link(ob)
        for f in range(frames[0] - 1, frames[-1] + 2):
            x = ((f + start) / 30 * SPEED + i * GAP) % (4 * GAP) - 0.02
            c = line(x)
            power = inside.value(inside.keys(K, "beat"), f) * 0.16 * min(1, max(0, x / 0.2)) * min(1, max(0, (L + 0.3 - x) / 0.3))
            if press or x > XP:
                power *= 1 - inside.value(inside.keys(K, "cut"), f) * min(1, max(0, (x - XP + 0.20) / 0.18))
            ob.location, li.energy = (x, c[1], c[2] + 0.085), power
            ob.keyframe_insert("location", frame=f)
            li.keyframe_insert("energy", frame=f)
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# ---------------------------------------------------------------- bên trong dây thần kinh
def axons(K, frames):
    """Bó sợi trục có bao myelin; mỗi sợi tự phát tín hiệu lúc nào không biết trước."""
    rnd, n_frames, start = R.rng(21), max(frames) + 2, K.get("start") or 0
    sheath, core = _axon_mat("myelin", (0.62, 0.42, 0.24), (0.97, 0.86, 0.66), K, n_frames, 13.0), _axon_mat("axoncore", (0.75, 0.30, 0.10), (1.0, 0.52, 0.20), K, n_frames, 40.0)
    xs, spots, k = np.linspace(-0.6, L, 420), [], 0
    for ring_, count in ((0.205, 6), (0.40, 11), (0.60, 15)):                      # chừa giữa bó một lối cho máy bay qua
        for j in range(count):
            a, seg, off = math.tau * j / count + ring_ * 3 + rnd.uniform(-0.09, 0.09), rnd.uniform(0.34, 0.46), rnd.random()
            r, w = rnd.uniform(0.050, 0.072), rnd.uniform(0, 6)
            c = np.stack([xs, math.cos(a) * ring_ + 0.026 * np.sin(2.3 * xs + w), math.sin(a) * ring_ + 0.026 * np.cos(1.9 * xs + w)], -1)
            ph = lambda u, s=seg, o=off: ((-0.6 + (L + 0.6) * u) / s + o) % 1.0  # noqa: E731
            shape = lambda u, b, r=r, ph=ph: r * (1 - 0.86 * np.exp(-(np.minimum(ph(u), 1 - ph(u)) / 0.045) ** 4)) * (1 + 0.05 * np.sin(3 * b + 17 * u))  # noqa: E731
            obs = [pipe(f"sheath{k}", c, shape, sheath, ring=26, squash=2.0), pipe(f"core{k}", c, r * 0.30, core, ring=12)]
            for ob in obs:
                inner.write(ob, "tone", np.full(len(ob.data.vertices), (k * 0.6180339) % 1))
            spots.append((c, (k * 0.6180339) % 1))
            k += 1
    m = _fiber_mat("endo", (0.30, 0.10, 0.08), (0.62, 0.30, 0.22), grain=300, bump=0.2, wet=0.7, sss=0.006)
    webs = []
    for i in range(260):                                                           # sợi collagen mảnh giữa các sợi trục
        x, a, d = rnd.uniform(-0.3, L - 0.3), rnd.uniform(0, 6.28), rnd.uniform(0.08, 0.62)
        s = np.linspace(0, 1, 16)
        c = np.stack([x + s * rnd.uniform(0.3, 0.9), math.cos(a) * d + 0.05 * np.sin(5 * s + a), math.sin(a) * d + 0.05 * np.cos(4 * s + a)], -1)
        webs.append(pipe(f"col{i}", c, rnd.uniform(0.0008, 0.0024), m, ring=6))
    inner.join(webs, "collagen")
    R.dots("ions", [((rnd.uniform(-0.3, L), rnd.uniform(-0.55, 0.55), rnd.uniform(-0.55, 0.55)), rnd.uniform(0.0012, 0.0040)) for _ in range(700)], R.solid("ions", (0.35, 0.62, 1.0), rough=0.3, glow=1.6))
    for i in range(5):                                                             # đèn loé theo các xung loạn, mỗi đèn một nhịp
        li = bpy.data.lights.new("zap", "POINT")
        li.color, li.shadow_soft_size = HOT, 0.04
        ob = bpy.data.objects.new("zap", li)
        bpy.context.collection.objects.link(ob)
        for f in range(frames[0] - 1, frames[-1] + 2):
            beat = (f + start + i * 5) // 9
            z = R.rng(beat * 31 + i)
            c, _t = spots[z.randrange(0, 17)]
            q, age = c[z.randrange(40, 330)], (f + start + i * 5) % 9
            ob.location, li.energy = (q[0], q[1] * 0.8, q[2] + 0.07), inside.value(inside.keys(K, "noise"), f) * 1.1 * math.exp(-age / 3.0)
            ob.keyframe_insert("location", frame=f)
            li.keyframe_insert("energy", frame=f)
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"
    R.area((L * 0.5, -0.9, 1.1), (L * 0.5, 0, 0), 7, (0.40, 0.58, 1.0), 3.0, size_y=0.4)
    R.area((L + 0.4, 0.2, -0.3), (0, 0, 0), 9, (1.0, 0.34, 0.14), 0.8)


def _axon_mat(name, dark, light, K, n_frames, peak):
    m = _fiber_mat(name, dark, light, grain=260, bump=0.35, wet=0.9, sss=0.020)
    nt = m.node_tree
    n, p = inside.Nodes(nt), nt.nodes["Principled BSDF"]
    at = {q: nt.nodes.new("ShaderNodeAttribute") for q in ("u", "tone")}
    for q, a in at.items():
        a.attribute_name = q
    u, tone = at["u"].outputs["Fac"], at["tone"].outputs["Fac"]
    clock = inside.ticking(n, K, n_frames, 30)
    run = n.op("ADD", n.op("SUBTRACT", n.op("MULTIPLY", clock, n.op("ADD", 1.1, n.op("MULTIPLY", tone, 0.9))), n.op("MULTIPLY", u, 2.4)), n.op("MULTIPLY", tone, 37.0))
    wild = nt.nodes.new("ShaderNodeTexWhiteNoise")                                 # mỗi sợi, mỗi lượt: có lúc phát, có lúc im
    wild.noise_dimensions = "2D"
    pair = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(n.op("FLOOR", run), pair.inputs[0])
    nt.links.new(n.op("MULTIPLY", tone, 91.0), pair.inputs[1])
    nt.links.new(pair.outputs[0], wild.inputs["Vector"])
    on = n.step(wild.outputs["Value"], 0.50, 0.56)
    head = n.op("MULTIPLY", n.op("ADD", n.op("POWER", n.op("FRACT", run), 30.0), n.op("MULTIPLY", n.op("POWER", n.op("FRACT", run), 6.0), 0.12)), n.op("SUBTRACT", 1.0, n.step(n.op("FRACT", run), 0.965, 1.0)))
    p.inputs["Emission Color"].default_value = (*HOT, 1)
    nt.links.new(n.op("ADD", n.op("MULTIPLY", n.op("MULTIPLY", head, on), n.op("MULTIPLY", n.val(inside.keys(K, "noise")), peak)), 0.015), p.inputs["Emission Strength"])
    return m


def headlight(cams, frames, k=1.0):
    """Đèn đi theo máy: ấm, lệch trái phía trên, như đèn nội soi nhưng mềm hơn."""
    rot = Quaternion((1, 0, 0), math.radians(-8)) @ Quaternion((0, 1, 0), math.radians(-10))
    for off, power, color, size in (((-0.10, 0.09, 0.02), 1.5 * k, (1.0, 0.87, 0.76), 0.10), ((0.13, -0.05, 0.0), 0.35 * k, (0.60, 0.74, 1.0), 0.14)):
        ob = R.area((0, 0, 0), (0, 0, -1), power, color, size)
        ob.rotation_mode = "QUATERNION"
        R.bake(ob, "", [m @ Matrix.Translation(off) @ rot.to_matrix().to_4x4() for m in cams], frames, scale=False)


STAGES = {"nerve": corridor, "press": lambda K, fr: corridor(K, fr, True), "axon": axons}
