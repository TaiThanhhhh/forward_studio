"""D-051 — clip cận cảnh trong cơ thể (Blender/Cycles). Mỗi hàm dựng trọn một cảnh nhỏ; tên hàm = tên clip."""
import math

import anatomy as A
import bmesh
import bpy
import rig as R
from mathutils import Matrix, Vector

RED, DARK_RED, FAT, BONE = (0.48, 0.045, 0.035), (0.16, 0.008, 0.008), (0.86, 0.62, 0.36), (0.78, 0.68, 0.52)
SKIN_D, SKIN_L = (0.50, 0.235, 0.15), (0.72, 0.42, 0.29)
QUADS = ["right rectus femoris", "right vastus lateralis", "right vastus medialis", "right vastus intermedius"]
CALF = ["lateral head of right gastrocnemius", "medial head of right gastrocnemius", "right soleus"]
THIGH = ["right sartorius", "right gracilis", "right adductor longus", "right adductor magnus", "right semitendinosus",
         "right semimembranosus"]
SHIN = ["right tibialis anterior", "right extensor digitorum longus", "right fibularis longus", "right fibularis brevis",
        "right extensor hallucis longus", "right flexor digitorum longus", "right tibialis posterior"]


def muscle_mat(name="muscle", glow=None, fiber=(0, 0, 1), scale=60):
    return R.flesh(name, DARK_RED, RED, fiber=fiber, scale=scale, bump=0.55, dist=0.0016, sss_scale=0.006, wet=0.55, rough=0.42, glow=glow)


def skin_mat(name="skin", scale=420, sss=0.012):
    return R.flesh(name, SKIN_D, SKIN_L, scale=scale, bump=0.22, dist=0.0006, sss_scale=sss, wet=0.12, rough=0.46, radius=(1, 0.32, 0.16))


def bone_mat():
    return R.flesh("bone", (0.52, 0.41, 0.27), BONE, scale=90, bump=0.2, dist=0.0008, sss_scale=0.004, wet=0.25, rough=0.5)


def tendon_mat():
    return R.flesh("tendon", (0.60, 0.47, 0.35), (0.85, 0.76, 0.62), fiber=(0, 0, 1), scale=80, bump=0.35, dist=0.0008, wet=0.6)


def breathe(ob, frames, period, amp, at=None, beats=((0.0, 1.0), (0.32, 0.55))):
    """Phập phồng tuần hoàn quanh tâm `at`: beats = [(pha trong chu kỳ, độ mạnh)]."""
    at = Vector(at or sum((Vector(c) for c in ob.bound_box), Vector()) / 8)
    ob.data.transform(Matrix.Translation(-at))
    ob.location = at
    for f in range(0, frames + 1):
        ph = (f % period) / period
        s = sum(k * math.exp(-(((ph - p + 0.5) % 1 - 0.5) / 0.07) ** 2) for p, k in beats)
        ob.scale = (1 - amp * s,) * 3
        ob.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------ thớ cơ
def _bundle(frames, *, n=5, broken=False, lit="", length=1.6, r=0.05, squeeze=0.0, stretch=0.0):
    """Bó sợi cơ xếp lục giác dọc trục X; `lit` = "few" | "all" sợi được đánh thức (sáng theo xung), `broken` = {hàng: chỗ rách theo x}."""
    base = R.flesh("fiber", (0.22, 0.012, 0.012), (0.62, 0.085, 0.06), fiber=(1, 0, 0), scale=26, bump=0.4, dist=0.004, sss_scale=0.05)
    nt = base.node_tree
    p = nt.nodes["Principled BSDF"]                                    # vân ngang sarcomere
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction = "BANDS", "X"
    wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = 26, 0.6
    nt.links.new(R._coords(nt), wv.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.5, 0.006
    nt.links.new(wv.outputs["Fac"], bump.inputs["Height"])
    old = p.inputs["Normal"].links[0].from_socket
    nt.links.new(old, bump.inputs["Normal"])
    nt.links.new(bump.outputs[0], p.inputs["Normal"])
    hot = base.copy()                                                          # cùng thớ, cùng vân ngang, thêm ánh sáng chạy dọc
    R.add_pulse(hot, (1.0, 0.17, 0.03), length=length, period=30, width=0.55, idle=0.06, peak=0.62, frames=frames, by="Wave Texture")
    root = bpy.data.objects.new("bundle", None)
    bpy.context.collection.objects.link(root)
    rnd, i = R.rng(4), 0
    for row in range(-n, n + 1):
        for col in range(-n, n + 1):
            y, z = (col + 0.5 * (row % 2)) * 2.03 * r, row * 1.76 * r
            if math.hypot(y, z) > (n + 0.2) * 1.8 * r:
                continue
            ph, a = rnd.random() * 6.28, r * 0.10
            pts = [(length * (k / 10 - 0.5), y + a * math.sin(ph + k * 0.9), z + a * math.cos(ph * 1.7 + k * 0.7)) for k in range(11)]
            rad = r * rnd.uniform(0.9, 1.02)
            face = row * 0.8 - col * 0.6 - row % 2 * 0.3                     # càng lớn càng gần mặt bó mà máy nhìn thấy
            mat = hot if face > n * 0.35 and (lit == "all" and rnd.random() < 0.72 or lit == "few" and rnd.random() < 0.16) else base
            if broken and row in broken and math.hypot((col - 1 + 0.5 * (row % 2)) * 2.03 * r, z) > (n + 0.2) * 1.8 * r:      # sợi ngoài cùng, ngay trước ống kính
                gap = broken[row]
                for side in (-1, 1):
                    seg = [q for q in pts if (q[0] - gap) * side > 0.05]
                    seg = seg if side > 0 else seg[::-1]
                    end = Vector(seg[0])
                    ob = R.tube(f"torn{i}{side}", [end - Vector((side * 0.045, 0, 0)), *seg], rad, mat, radii=[0.25, 0.8] + [1.0] * (len(seg) - 1))
                    ob.parent = root
                    R.key(ob, "location", [(0, -side * 0.045), (6, -side * 0.045), (int(frames * 0.34), side * 0.03), (frames, side * 0.04)], index=0)
                    for h in range(7):                                       # sợi con tua ra ở chỗ rách
                        d = Vector((-side * rnd.uniform(0.05, 0.11), rnd.uniform(-0.04, 0.04), rnd.uniform(-0.04, 0.04)))
                        t = R.tube(f"fray{i}{side}{h}", [end, end + d * 0.5, end + d + Vector((0, 0, -0.012))], rad * 0.13, mat, radii=[1, 0.8, 0.2])
                        t.parent = ob
            else:
                R.tube(f"fib{i}", pts, rad, mat).parent = root
            i += 1
    vein = R.solid("capillary", (0.20, 0.004, 0.012), rough=0.25, coat=0.8)
    for k in range(3):
        y0 = rnd.uniform(-0.25, 0.25)
        R.tube(f"cap{k}", [(length * (j / 8 - 0.5), y0 + 0.07 * math.sin(j * 1.3 + k), (n + 0.35) * 1.62 * r + 0.012 * math.sin(j * 2 + k)) for j in range(9)],
               0.009, vein).parent = root
    if squeeze or stretch:
        k = stretch or -squeeze
        R.key(root, "scale", [(4, 1.0), (int(frames * 0.5), 1 + k), (frames, 1 + k * 0.9)], index=0)
        for ax in (1, 2):
            R.key(root, "scale", [(4, 1.0), (int(frames * 0.5), 1 - k * 0.55), (frames, 1 - k * 0.5)], index=ax)
    return root


def _fiber_stage(frames, near=1.45):
    R.low_key((0, 0, 0.1), 0.9, 1.0, side=-1, top=0.25)
    R.backdrop((0, 2.2, 0.2), 1.6, warm=(0.09, 0.028, 0.02))
    R.camera([(-0.42, -near, 0.78), (-0.16, -near * 0.86, 0.66)], [(-0.02, 0, 0.12), (0.06, 0, 0.12)], lens=52, fstop=0.9, focus=(0, -0.28, 0.33), frames=frames)


def muscle_fibers(frames):
    """Bó sợi cơ co lại dưới ánh sáng ấm — 'muscle pulls'."""
    _bundle(frames, squeeze=0.16)
    _fiber_stage(frames)


def fibers_weak(frames):
    """Chỉ vài sợi được đánh thức — tín hiệu còn yếu."""
    _bundle(frames, lit="few", squeeze=0.03)
    _fiber_stage(frames)


def fibers_strong(frames):
    """Rất nhiều sợi cùng sáng và cùng co."""
    _bundle(frames, lit="all", squeeze=0.16)
    _fiber_stage(frames)


def fiber_tear(frames):
    """Sợi cơ bị kéo giãn rồi rách vài chỗ — tổn thương nhỏ sau khi xuống dốc."""
    _bundle(frames, broken={3: -0.10, 1: 0.10, -1: -0.04}, stretch=0.07)
    _fiber_stage(frames, near=1.25)


# ------------------------------------------------------------------ chân
def _leg(show, *, glow=(), rest=(), skin=True, z=(-0.1, 0.665), glow_color=(1.0, 0.13, 0.03)):
    """Chân phải: vỏ da mờ, xương, nhóm cơ `show` thịt thật; `glow` = nhóm đang được nói tới (sáng dần)."""
    bone = A.load(["right femur", "right tibia", "right fibula", "right patella", "right foot"], bone_mat(), name="bones")
    A.keep(bone, lambda c: c.z < 0.80)
    base = muscle_mat()
    out = {"bones": bone}
    if rest:
        out["rest"] = A.keep(A.load(list(rest), base, name="rest"), lambda c: c.z < 0.76)
    if show:
        out["show"] = A.keep(A.load(list(show), muscle_mat("hot", glow=glow_color) if glow else base, name="show"), lambda c: c.z < 0.80)
    if skin:
        sk = A.load("skin", R.ghost("ghost_skin", (0.72, 0.60, 0.52), 0.55, 2.2), name="skin")
        out["skin"] = A.keep(sk, lambda c: c.x < -0.012 and z[0] < c.z < z[1] and not (c.x < -0.18 and c.z > 0.62))
    return out


def thigh_quads(frames):
    """Đùi trước: bốn cơ tứ đầu rực lên trong một cái chân trong mờ."""
    p = _leg(QUADS, glow=QUADS, rest=THIGH + SHIN + CALF)
    R.key_input(p["show"].data.materials[0], "Emission Strength", [(0, 0.0), (int(frames * 0.35), 0.16), (int(frames * 0.6), 0.05), (frames, 0.14)])
    at = (-0.09, -0.08, 0.52)
    R.low_key(at, 0.36, 1.0, side=-1)
    R.backdrop((-0.09, 0.9, 0.55), 0.8)
    R.camera([(-0.52, -0.98, 0.62), (-0.30, -0.92, 0.58)], [(-0.09, -0.07, 0.47), (-0.09, -0.07, 0.50)], lens=62, fstop=2.0, frames=frames)


def knee_joint(frames):
    """Khớp gối chịu lực: xương thật, sụn sáng lên mỗi lần tiếp đất."""
    _leg([], z=(0.2, 0.58))
    glow = R.solid("impact", (1.0, 0.10, 0.02), glow=1.0, rough=0.5)
    ob = R.ball((-0.080, -0.080, 0.374), 0.036, glow)
    ob.scale = (1.15, 0.9, 0.13)
    for f0 in range(6, frames, 26):
        R.key_input(glow, "Emission Strength", [(f0 - 3, 0.2), (f0, 5.0), (f0 + 14, 0.4)])
    at = (-0.085, -0.08, 0.38)
    R.low_key(at, 0.17, 0.9, side=-1)
    R.backdrop((-0.09, 0.7, 0.4), 0.5)
    R.camera([(-0.33, -0.50, 0.43), (-0.24, -0.47, 0.41)], [at, at], lens=60, fstop=2.4, frames=frames)


def calf_cramp(frames):
    """Bắp chân co cứng lại: cơ gồng ngắn, đỏ rực và run nhẹ, không nhả."""
    p = _leg(CALF, glow=CALF, rest=SHIN)
    A.load("right calcaneal tendon", tendon_mat())
    ob = p["show"]
    at = Vector((-0.085, -0.035, 0.24))
    ob.data.transform(Matrix.Translation(-at))
    ob.location = at
    for f in range(frames + 1):
        k = min(1, f / (frames * 0.3))
        k = k * k * (3 - 2 * k)
        tr = 0.006 * k * math.sin(f * 2.1)
        ob.scale = (1 + 0.13 * k + tr, 1 + 0.16 * k + tr, 1 - 0.07 * k)
        ob.keyframe_insert("scale", frame=f)
    R.key_input(ob.data.materials[0], "Emission Strength", [(0, 0.0), (int(frames * 0.3), 0.15), (frames, 0.12)])
    R.low_key(at, 0.24, 1.0, side=-1)
    R.backdrop((-0.09, -0.9, 0.3), 0.7)
    bpy.context.object.rotation_euler = (math.pi / 2, 0, math.pi)
    for li in [o for o in bpy.data.objects if o.type == "LIGHT"]:          # nhìn từ phía sau: lật dàn đèn sang +y
        li.location = Vector((2 * at.x - li.location.x, 2 * at.y - li.location.y, li.location.z))
        R.aim(li, at)
    R.camera([(-0.40, 0.62, 0.32), (-0.27, 0.62, 0.29)], [at, at], lens=62, fstop=2.0, frames=frames)


def _nerve_path():
    return [(-0.080, 0.005, 0.72), (-0.090, -0.012, 0.60), (-0.086, -0.022, 0.48), (-0.080, -0.025, 0.40), (-0.078, -0.030, 0.30),
            (-0.070, -0.040, 0.18), (-0.058, -0.045, 0.06), (-0.052, -0.062, 0.0), (-0.076, -0.11, -0.040), (-0.098, -0.155, -0.050)]


def _leg_nerve(frames, cut=False):
    _leg([], z=(-0.1, 0.70))
    m = R.pulse_emission("nerve", (0.75, 0.50, 0.16), (1.0, 0.42, 0.05), axis="Z", length=0.42, period=22, width=0.22, idle=0.18, peak=2.4, frames=frames)
    pts = _nerve_path()
    if cut:
        hi, lo = [q for q in pts if q[2] >= 0.40], [q for q in pts if q[2] <= 0.40]
        R.tube("up", hi, 0.0042, m)
        dead = R.solid("dead", (0.16, 0.17, 0.2), rough=0.5, glow=0.0)
        ob = R.tube("down", lo, 0.0042, dead)
        toes = R.solid("dead2", (0.16, 0.17, 0.2), rough=0.5)
        pin = R.solid("pinch", (1.0, 0.12, 0.05), glow=9)
        R.key_input(pin, "Emission Strength", [(0, 1), (int(frames * 0.3), 6), (frames, 3.5)])
        b = R.ball((-0.080, -0.025, 0.40), 0.013, pin)
        b.scale = (1.3, 1.3, 0.5)
        end = ob
    else:
        end, toes = R.tube("nerve", pts, 0.0042, m), m
    for k in range(5):
        x = -0.100 - 0.0135 * k                                                # năm nhánh đi giữa các xương bàn, tới đầu ngón
        R.tube(f"toe{k}", [pts[-2], (x * 0.55 - 0.040, -0.155, -0.050), (x, -0.222 + 0.006 * k, -0.062)], 0.0022, toes)
    return end


def leg_nerve(frames):
    """Tín hiệu chạy dọc dây thần kinh từ bàn chân lên."""
    _leg_nerve(frames)
    at = (-0.08, -0.06, 0.22)
    R.low_key(at, 0.34, 0.8, side=-1)
    R.backdrop((-0.09, 0.9, 0.3), 0.8)
    R.camera([(-0.60, -0.98, 0.34), (-0.42, -1.0, 0.30)], [(-0.085, -0.06, 0.20), (-0.085, -0.06, 0.24)], lens=54, fstop=2.4, frames=frames)


def leg_nerve_cut(frames):
    """Dây thần kinh bị ép sau gối: phía dưới tắt."""
    _leg_nerve(frames, cut=True)
    at = (-0.08, -0.05, 0.30)
    R.low_key(at, 0.34, 0.8, side=-1)
    R.backdrop((-0.09, 0.9, 0.3), 0.8)
    R.camera([(-0.60, -0.92, 0.42), (-0.46, -0.80, 0.40)], [(-0.085, -0.05, 0.27), (-0.082, -0.04, 0.33)], lens=56, fstop=2.2, frames=frames)


def foot_tingle(frames):
    """Bàn chân thật với các đốm thần kinh bắn lung tung — kim châm."""
    sk = A.keep(A.load("skin", skin_mat("skin", 300), name="foot"), lambda c: c.x < -0.012 and c.z < 0.16)
    A.weld(sk)
    rnd = R.rng(11)
    pts = [v.co.copy() for v in sk.data.vertices if v.co.z < 0.02 and v.normal.z > -0.3 and v.co.y < -0.02]
    for k in range(34):
        q = pts[rnd.randrange(len(pts))]
        m = R.solid(f"spark{k}", (1.0, 0.40, 0.07), glow=0.0)
        R.ball(q, rnd.uniform(0.0006, 0.0013), m, seg=16)
        f = rnd.randrange(-10, 14)
        while f < frames:
            R.key_input(m, "Emission Strength", [(f - 2, 0.0), (f, rnd.uniform(5, 11)), (f + 5, 0.0)])
            f += rnd.randrange(11, 24)
    at = (-0.08, -0.11, -0.03)
    R.low_key(at, 0.17, 0.85, side=-1)
    R.backdrop((-0.08, 0.7, 0.0), 0.5)
    fl = R.solid("floor", (0.035, 0.022, 0.015), rough=0.28)
    bpy.ops.mesh.primitive_plane_add(size=3, location=(0, 0, -0.0785))
    bpy.context.object.data.materials.append(fl)
    R.camera([(-0.36, -0.46, 0.17), (-0.28, -0.46, 0.13)], [(-0.082, -0.115, -0.02), (-0.082, -0.125, -0.028)], lens=62, fstop=2.2, frames=frames)


# ------------------------------------------------------------------ tim, não, phổi, mạch
def heart_beat(frames, period=26):
    """Trái tim thật (83 mảnh ghép) đập, mặt ướt, mạch vành nổi."""
    ob = A.load("heart", R.flesh("heart", (0.20, 0.012, 0.012), (0.56, 0.085, 0.06), scale=46, bump=0.45, dist=0.0018, sss_scale=0.008, wet=0.85, rough=0.3))
    at = Vector((0.018, -0.122, 1.226))
    breathe(ob, frames, period, 0.055, at)
    R.low_key(at, 0.085, 1.15, side=-1)
    R.backdrop((0.02, 0.5, 1.23), 0.4, warm=(0.10, 0.026, 0.018))
    R.camera([(-0.09, -0.62, 1.27), (-0.04, -0.55, 1.25)], [(0.022, -0.122, 1.222), (0.022, -0.122, 1.226)], lens=62, fstop=2.0, focus=(0.0, -0.165, 1.23), frames=frames)


def heart_fast(frames):
    """Tim đập dồn."""
    heart_beat(frames, period=14)


def _head(skin=True):
    if skin:
        sk = A.load("skin", R.ghost("ghost_head", (0.72, 0.62, 0.55), 0.6, 2.4), name="head")
        return A.keep(sk, lambda c: c.z > 1.33 and abs(c.x) < 0.17)
    return None


def brain_dim(frames):
    """Não trong đầu người, đang sáng rồi tối đi vì thiếu máu."""
    _brain(frames, [(0, 0.24), (int(frames * 0.35), 0.20), (int(frames * 0.75), 0.0), (frames, 0.0)])


def brain_on(frames):
    """Não sáng lên khi nhận tín hiệu."""
    _brain(frames, [(0, 0.0), (int(frames * 0.4), 0.24), (int(frames * 0.65), 0.10), (frames, 0.20)])


def _brain(frames, glow):
    m = R.flesh("brain", (0.36, 0.13, 0.11), (0.78, 0.46, 0.38), scale=40, bump=0.3, dist=0.001, sss_scale=0.01, wet=0.6, glow=(1.0, 0.24, 0.05))
    A.load("brain", m)
    R.key_input(m, "Emission Strength", glow)
    _head()
    at = (0, -0.075, 1.53)
    R.low_key(at, 0.13, 0.9, side=-1)
    R.backdrop((0, 0.7, 1.53), 0.5)
    R.camera([(-0.44, -0.50, 1.56), (-0.32, -0.54, 1.55)], [(0, -0.075, 1.515), (0, -0.08, 1.52)], lens=62, fstop=2.4, frames=frames)


def neck_sensor(frames):
    """Cảm biến huyết áp ở động mạch cổ: một điểm nhỏ nháy sáng."""
    _head()
    A.load([f"{s} {k} carotid artery" for s in ("right", "left") for k in ("common", "internal", "external") if f"{s} {k} carotid artery" in A._table()],
           R.flesh("artery", (0.36, 0.01, 0.01), (0.72, 0.05, 0.035), scale=60, bump=0.2, dist=0.0005, sss_scale=0.004, wet=0.8, glow=(1, 0.08, 0.03)))
    art = bpy.data.materials["artery"]
    # Bộ dữ liệu thiếu đoạn động mạch cảnh chung z 1,37–1,44 và nhánh cảnh trong: nối bằng ống, phình ở xoang cảnh (chỗ có cảm biến)
    for s, x0 in ((-1, 0.0167), (1, 0.0184)):
        up = [(x0, -0.1110 if s < 0 else -0.1080, 1.366), (x0 + 0.004, -0.1108, 1.386), (0.0290, -0.1080, 1.412), (0.0345, -0.1057, 1.434), (0.0340, -0.1052, 1.446)]
        R.tube(f"common{s}", [(s * x, y, z) for x, y, z in [*up, (0.0318, -0.1062, 1.462), (0.0287, -0.107, 1.470)]], 0.0034, art, radii=[1.24, 1.12, 1.05, 1.22, 1.36, 0.8, 0.35])
        R.tube(f"internal{s}", [(s * x, y, z) for x, y, z in [(0.0342, -0.1040, 1.446), (0.0350, -0.0960, 1.470), (0.0310, -0.0900, 1.510), (0.0220, -0.0910, 1.545), (0.0143, -0.0954, 1.570)]], 0.0027, art, radii=[1.4, 1.05, 1.0, 1.0, 1.0])
    spot = Vector((-0.0342, -0.1052, 1.446))
    m = R.solid("sensor", (1.0, 0.45, 0.06), glow=2)
    for f0 in range(8, frames, 18):
        R.key_input(m, "Emission Strength", [(f0 - 5, 0.6), (f0, 14), (f0 + 9, 1)])
    for k in range(9):
        a = k * 2.4
        R.ball(spot + Vector((math.cos(a) * 0.0050, -abs(math.sin(a)) * 0.0050, (k - 4) * 0.0014)), 0.0011, m, seg=12)
    at = (-0.03, -0.085, 1.44)
    R.low_key(at, 0.12, 0.8, side=-1)
    R.backdrop((0, 0.7, 1.45), 0.5)
    R.camera([(-0.36, -0.46, 1.47), (-0.26, -0.38, 1.455)], [(-0.02, -0.08, 1.42), spot], lens=62, fstop=2.0, frames=frames)


def lungs_breathe(frames):
    """Hai lá phổi thật phồng lên sau lồng xương sườn mờ."""
    m = R.flesh("tree", (0.46, 0.09, 0.07), (0.82, 0.32, 0.24), scale=60, bump=0.2, dist=0.0008, sss_scale=0.006, wet=0.6, rough=0.4)
    at = Vector((0, -0.09, 1.19))
    ob = A.load(["right lung", "left lung"], m)
    shell = R.ghost("pleura", (1.0, 0.42, 0.34), 0.75, 1.25)
    for s in (-1, 1):                                                          # vỏ phổi: bao lồi quanh cây phế quản mỗi bên
        me = ob.data.copy()
        hull = bpy.data.objects.new(f"lung{s}", me)
        bpy.context.collection.objects.link(hull)
        A.keep(hull, lambda c, s=s: c.x * s > 0.012)
        bm = bmesh.new()
        bm.from_mesh(me)
        res = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=[e for e in res["geom_interior"] + res["geom_unused"] if isinstance(e, bmesh.types.BMVert)], context="VERTS")
        keep = {f for f in res["geom"] if isinstance(f, bmesh.types.BMFace)}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in keep], context="FACES")
        bm.to_mesh(me)
        bm.free()
        me.materials.clear()
        me.materials.append(shell)
        rm = hull.modifiers.new("r", "REMESH")
        rm.mode, rm.voxel_size = "VOXEL", 0.006
        sm = hull.modifiers.new("s", "SMOOTH")
        sm.factor, sm.iterations = 0.6, 14
        for q in me.polygons:
            q.use_smooth = True
        rm.use_smooth_shade = True
        hull.parent = ob
        hull.matrix_parent_inverse = Matrix.Translation(-at)
    ob.data.transform(Matrix.Translation(-at))
    ob.location = at
    for f in range(0, frames + 1, 2):
        k = 0.5 - 0.5 * math.cos(2 * math.pi * f / 62)
        ob.scale = (0.94 + 0.10 * k, 0.94 + 0.12 * k, 0.95 + 0.07 * k)
        ob.keyframe_insert("scale", frame=f)
    A.load(["trachea"], tendon_mat())
    A.load("rib cage", R.ghost("ribs", (0.85, 0.74, 0.58), 0.16, 1.8))
    R.low_key(at, 0.22, 1.0, side=-1)
    R.backdrop((0, 0.9, 1.2), 0.7)
    R.camera([(-0.36, -1.02, 1.24), (-0.20, -0.98, 1.22)], [(0, -0.09, 1.20), (0, -0.09, 1.20)], lens=58, fstop=2.8, frames=frames)


def _cell(mat):
    """Hồng cầu: đĩa lõm hai mặt."""
    prof = [(0.0, 0.10), (0.25, 0.11), (0.5, 0.17), (0.72, 0.235), (0.9, 0.20), (1.0, 0.0)]
    prof = prof + [(r, -z) for r, z in prof[-2::-1]]
    n, v, f = 28, [], []
    for r, z in prof:
        v += [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for k in range(n)]
    for i in range(len(prof) - 1):
        f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    ob = R.mesh_from("cell", v, f, mat)
    R.subdivide(ob, 1)
    return ob


def blood_flow(frames, speed=1.0, narrow=0.0):
    """Trong lòng mạch: hồng cầu trôi về phía ống kính, thành mạch ẩm và có nếp."""
    wall = R.flesh("wall", (0.24, 0.014, 0.012), (0.60, 0.09, 0.065), scale=5, bump=0.6, dist=0.05, sss_scale=0.15, wet=0.35, rough=0.5)
    bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=16, location=(0, 5, 0), rotation=(math.pi / 2, 0, 0), vertices=96, end_fill_type="NOTHING")
    ob = bpy.context.object
    ob.data.materials.append(wall)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.subdivide(number_cuts=40)
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    R.displace(ob, 0.9, 0.16)
    if narrow:
        for ax in (0, 1):
            R.key(ob, "scale", [(0, 1.0), (int(frames * 0.6), 1 - narrow), (frames, 1 - narrow)], index=ax)
    cell = _cell(R.flesh("rbc", (0.32, 0.008, 0.008), (0.66, 0.035, 0.025), scale=6, bump=0.12, dist=0.02, sss_scale=0.12, wet=0.55, rough=0.3))
    rnd = R.rng(21)
    for i in range(260):
        ob = cell
        if i:                                                                  # không dùng copy(): bản sao dùng chung chuyển động
            ob = bpy.data.objects.new(f"cell{i}", cell.data)
            bpy.context.collection.objects.link(ob)
            R.subdivide(ob, 1)
        rad, a = math.sqrt(rnd.random()) * 0.74 * (1 - narrow), rnd.random() * 6.283
        if narrow:                                                             # lòng mạch hẹp: chừa trống giữa cho ống kính, không để hồng cầu bít tối khung
            rad = 0.25 + rad * 0.55
        y0, v = rnd.uniform(1.2, 14), (1.25 - 0.8 * (rad / 0.8) ** 2) * 0.055 * speed
        ob.scale = (rnd.uniform(0.135, 0.165),) * 3
        e, w = [rnd.uniform(0, 6.28) for _ in range(3)], [rnd.uniform(-1.2, 1.2) for _ in range(3)]
        ob.rotation_euler = e
        for f in (0, frames):
            ob.location = (rad * math.cos(a), y0 - v * f, rad * math.sin(a))
            ob.rotation_euler = [e[j] + w[j] * f / 60 for j in range(3)]
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("rotation_euler", frame=f)
        R.linear(ob)
    for y, e, c in ((-1.2, 26, R.WARM), (2.6, 46, (1.0, 0.45, 0.25)), (7.5, 90, (1.0, 0.30, 0.16))):
        li = bpy.data.lights.new("in", "POINT")
        li.energy, li.color, li.shadow_soft_size = e, c, 0.3
        o = bpy.data.objects.new("in", li)
        o.location = (-0.42 * (1 - 1.5 * narrow), y, 0.52 * (1 - 1.5 * narrow))    # luôn nằm trong lòng mạch, kể cả khi co lại
        bpy.context.collection.objects.link(o)
    R.camera([(0.0, -2.0, 0.05), (0.05, -1.7, 0.02)], [(0, 3, 0), (0, 3, 0)], lens=30, fstop=1.0, focus=(0, 0.9, 0), frames=frames)


def blood_fast(frames):
    """Máu chảy mạnh hơn khi vận động."""
    blood_flow(frames, speed=2.1)


def vessel_squeeze(frames):
    """Mạch máu co hẹp lại để giữ áp lực."""
    blood_flow(frames, speed=0.9, narrow=0.34)


def _leg_veins(mat):
    names = [n for n in ("right great saphenous vein", "right small saphenous vein", "right femoral vein", "right popliteal vein",
                         "right anterior tibial vein", "right posterior tibial vein", "left great saphenous vein", "left small saphenous vein",
                         "left femoral vein", "left popliteal vein", "left anterior tibial vein", "left posterior tibial vein") if n in A._table()]
    return A.keep(A.load(names, mat), lambda c: c.z < 0.70)


def blood_pools(frames):
    """Hai chân trong mờ: máu dồn xuống theo tĩnh mạch, sáng dần từ trên xuống bàn chân."""
    m = R.pulse_emission("pool", (0.40, 0.006, 0.006), (1.0, 0.018, 0.008), axis="Z", length=-0.75, period=34, width=0.5, idle=0.30, peak=1.3, frames=frames)
    _leg_veins(m)
    sk = A.load("skin", R.ghost("ghost_legs", (0.72, 0.58, 0.50), 0.55, 2.2), name="legs")
    A.keep(sk, lambda c: c.z < 0.68 and abs(c.x) < 0.172)
    A.keep(A.load(["right femur", "left femur", "right tibia", "left tibia", "right foot", "left foot", "right patella", "left patella"],
                  R.ghost("bones", (0.8, 0.72, 0.6), 0.22, 1.6)), lambda c: c.z < 0.70)
    at = (0, -0.06, 0.28)
    R.low_key(at, 0.40, 0.7, side=-1)
    R.backdrop((0, 1.1, 0.35), 0.9)
    R.camera([(-0.42, -1.35, 0.42), (-0.26, -1.30, 0.34)], [(0, -0.06, 0.34), (0, -0.06, 0.24)], lens=52, fstop=2.8, frames=frames)


def _surface_veins(ob, view=(-0.30, -0.95)):
    """Mạng tĩnh mạch nông trên mặt cẳng tay đang nhìn thấy: vẽ theo (ngang −1..1, cao z) rồi áp lên da. Bộ dữ liệu chỉ có hai nhánh chính ở mép."""
    n = Vector((*view, 0)).normalized()
    side = Vector((-n.y, n.x, 0))
    seen = [(v.co.z, v.co.dot(side), v.co.copy()) for v in ob.data.vertices if v.normal.dot(n) > 0.12]
    lines = [[(0.30, 1.10), (0.38, 1.03), (0.18, 0.985), (0.26, 0.94), (0.05, 0.89), (0.12, 0.84), (-0.06, 0.78), (0.0, 0.70)],
             [(0.18, 0.985), (-0.18, 0.955), (-0.30, 0.90), (-0.24, 0.84), (-0.42, 0.78), (-0.36, 0.70)],
             [(0.26, 0.94), (0.52, 0.90), (0.48, 0.84), (0.58, 0.77)], [(-0.30, 0.90), (-0.10, 0.865), (0.05, 0.89)], [(-0.24, 0.84), (-0.06, 0.80), (-0.06, 0.78)]]
    out = []
    for ln in lines:
        pts = []
        for (s0, z0), (s1, z1) in zip(ln, ln[1:], strict=False):
            for k in range(24):
                u = k / 24
                u = u * u * (3 - 2 * u)
                pts.append((s0 + (s1 - s0) * u + 0.018 * math.sin(k * 0.52 + z0 * 60), z0 + (z1 - z0) * k / 24))
        row = []
        for s, z in pts:
            cut = [(q, c) for zz, q, c in seen if abs(zz - z) < 0.005]
            if cut:
                lo, hi = min(q for q, _ in cut), max(q for q, _ in cut)
                want = (lo + hi) / 2 + s * (hi - lo) / 2
                row.append(min(cut, key=lambda e: abs(e[0] - want) + abs(e[1].z - z))[1])
        out += [sum(row[max(0, i - 2):i + 3], Vector()) / len(row[max(0, i - 2):i + 3]) for i in range(len(row))]
    return out


def veins_rise(frames):
    """Cẳng tay thật: cơ phồng đẩy tĩnh mạch nổi hẳn lên dưới da."""
    from mathutils.kdtree import KDTree
    sk = A.keep(A.load("skin", skin_mat("skin", 360), name="arm"), lambda c: c.x < -0.165 and 0.60 < c.z < 1.14)
    A.weld(sk)
    A.largest(sk)                                                              # bỏ mẩu da rời khỏi cẳng tay
    bpy.context.view_layer.objects.active = sk
    R.subdivide(sk, 1)
    bpy.ops.object.modifier_apply(modifier="sub")
    veins = A.load(["right cephalic vein", "right basilic vein"], None)
    co = [v.co.copy() for v in veins.data.vertices]
    bpy.data.objects.remove(veins)
    co += _surface_veins(sk)
    kd = KDTree(len(co))
    for i, c in enumerate(co):
        kd.insert(c, i)
    kd.balance()
    sk.shape_key_add(name="flat")
    up = sk.shape_key_add(name="pumped")
    tint = sk.data.color_attributes.new("vein", "FLOAT_COLOR", "POINT")
    nt = sk.data.materials[0].node_tree                                        # da mỏng trên tĩnh mạch ngả xanh
    p, at_, mx = nt.nodes["Principled BSDF"], nt.nodes.new("ShaderNodeVertexColor"), nt.nodes.new("ShaderNodeMix")
    at_.layer_name, mx.data_type = "vein", "RGBA"
    old = p.inputs["Base Color"].links[0].from_socket
    dim = nt.nodes.new("ShaderNodeMath")
    dim.operation, dim.inputs[1].default_value = "MULTIPLY", 0.55
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(at_.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], dim.inputs[0])
    nt.links.new(dim.outputs[0], mx.inputs["Factor"])
    nt.links.new(old, mx.inputs["A"])
    mx.inputs["B"].default_value = (0.20, 0.17, 0.20, 1)
    nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
    axis_z = lambda z: Vector((-0.205 - 0.36 * (1.02 - z) * 0.35, -0.10 - 0.12 * (1.02 - z), z))  # noqa: E731 — trục cẳng tay gần đúng
    for v in sk.data.vertices:
        near = Vector(kd.find(v.co)[0]) - v.co
        deep = -near.dot(v.normal)                                             # tĩnh mạch nằm sâu bao nhiêu dưới chỗ da này
        d = math.sqrt(max(0.0, near.length_squared - deep * deep)) if -0.002 < deep < 0.016 else 1.0
        belly = math.exp(-((v.co.z - 0.97) / 0.07) ** 2)
        out = (v.co - axis_z(v.co.z))
        out.z = 0
        ridge = 0.0032 * math.exp(-(d / 0.0030) ** 2)
        tint.data[v.index].color = (math.exp(-(d / 0.0040) ** 2), 0, 0, 1)
        up.data[v.index].co = v.co + v.normal * ridge + out * 0.10 * belly
    for f, k in ((0, 0.05), (int(frames * 0.55), 1.0), (frames, 0.96)):
        up.value = k
        up.keyframe_insert("value", frame=f)
    at = (-0.225, -0.115, 0.93)
    R.low_key(at, 0.17, 0.9, side=1, fill=0.02)
    R.backdrop((-0.2, 0.8, 0.95), 0.6)
    R.camera([(-0.40, -0.56, 0.98), (-0.34, -0.52, 0.95)], [(-0.225, -0.115, 0.915), (-0.222, -0.11, 0.93)], lens=66, fstop=2.4, frames=frames)


# ------------------------------------------------------------------ da, thần kinh
def _skin_patch(size=3.0, cuts=330, seed=3):
    """Mảng da siêu cận (1 đơn vị = 1 cm): rãnh da đan nhau + lỗ chân lông, dựng bằng lưới thật."""
    from mathutils import noise
    rnd, v = R.rng(seed), []
    pores = [(rnd.uniform(-0.5, 0.5) * size, rnd.uniform(-0.5, 0.5) * size, rnd.uniform(0.018, 0.030)) for _ in range(230)]
    grid, cell = {}, 0.12
    for p in pores:
        grid.setdefault((int(p[0] // cell), int(p[1] // cell)), []).append(p)
    for j in range(cuts + 1):
        for i in range(cuts + 1):
            x, y = (i / cuts - 0.5) * size, (j / cuts - 0.5) * size
            q = Vector((x * 7 + 0.5 * noise.noise(Vector((x, y, 0)) * 3), y * 7 + 0.5 * noise.noise(Vector((x, y, 5)) * 3), 0))
            d = noise.voronoi(q, distance_metric="DISTANCE")[0]
            z = 0.030 * min(1, (d[1] - d[0]) * 2.2) + 0.05 * noise.noise(Vector((x, y, 0.3)) * 0.9) + 0.004 * noise.noise(Vector((x, y, 2)) * 22)
            gx, gy = int(x // cell), int(y // cell)
            for a in (gx - 1, gx, gx + 1):
                for b in (gy - 1, gy, gy + 1):
                    for px, py, pr in grid.get((a, b), ()):
                        z -= 0.05 * math.exp(-((x - px) ** 2 + (y - py) ** 2) / (2 * pr * pr))
            v.append((x, y, z - 0.10 * (x * x + y * y)))
    n = cuts + 1
    f = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(cuts) for i in range(cuts)]
    skin = R.flesh("skin_macro", SKIN_D, SKIN_L, scale=9, bump=0.25, dist=0.01, sss=0.7, sss_scale=0.10, wet=0.25, rough=0.42, radius=(1, 0.32, 0.16))
    return R.mesh_from("patch", v, f, skin), pores


def _drop(loc, r, mat, squash=0.62):
    ob = R.ball(loc, r, mat, seg=40)
    ob.scale = (1, 1, squash)
    ob.visible_shadow = False                                                  # không tính tụ quang: giọt nước không được đổ bóng đen
    return ob


def skin_sweat(frames):
    """Da siêu cận: giọt mồ hôi trồi lên từ lỗ chân lông rồi một giọt lăn đi."""
    _ob, pores = _skin_patch()
    water = R.solid("water", (0.98, 0.99, 1.0), rough=0.01, trans=1.0, ior=1.33)
    rnd = R.rng(9)
    for x, y, _r in sorted(pores, key=lambda p: rnd.random())[:95]:
        r = rnd.uniform(0.035, 0.095)
        d = _drop((x, y, 0.03 - 0.10 * (x * x + y * y) + r * 0.25), r, water)
        f0 = rnd.randrange(-40, int(frames * 0.5))
        for ax, k in ((0, 1), (1, 1), (2, 0.68)):
            R.key(d, "scale", [(f0, 0.02), (f0 + 26, k)], index=ax)
    big = _drop((0.12, 0.3, 0.10), 0.17, water, 0.72)
    R.key(big, "location", [(0, 0.35), (int(frames * 0.4), 0.22), (frames, -0.75)], index=1)
    R.low_key((0, 0, 0), 1.3, 0.9, side=-1, card=0.35)
    R.backdrop((0, 6, 0), 3.0)
    R.camera([(-0.55, -2.5, 1.75), (-0.35, -2.2, 1.5)], [(0, 0.12, 0), (0, 0.05, 0)], lens=62, fstop=0.35, focus=(0, -0.05, 0.08), frames=frames)


def neuron_fire(frames):
    """Một tế bào thần kinh: thân, tua gai, sợi trục có bao myelin; xung sáng chạy dọc."""
    m = R.pulse_emission("axon", (0.55, 0.36, 0.22), (1.0, 0.36, 0.05), length=2.6, period=24, width=0.13, idle=0.03, peak=2.6, frames=frames)
    sheath = R.pulse_emission("myelin", (0.62, 0.42, 0.27), (1.0, 0.30, 0.05), length=2.6, period=24, width=0.13, idle=0.0, peak=0.9, frames=frames)
    far = R.flesh("far", (0.10, 0.06, 0.05), (0.24, 0.15, 0.12), scale=6, bump=0.2, wet=0.3)
    rnd = R.rng(5)
    path = [(-1.7 + 0.34 * k, 0.10 * math.sin(k * 0.8), 0.13 * math.sin(k * 0.55 + 1)) for k in range(14)]
    R.tube("axon", path, 0.050, m)
    for k in range(1, 12):
        a, b = Vector(path[k]), Vector(path[k + 1])
        R.tube(f"sheath{k}", [a.lerp(b, u) for u in (0.10, 0.2, 0.5, 0.8, 0.90)], 0.115, sheath, radii=[0.45, 0.92, 1.0, 0.92, 0.45])
    soma = R.ball(path[0], 0.30, R.flesh("soma", (0.46, 0.20, 0.13), (0.86, 0.52, 0.34), scale=7, bump=0.4, dist=0.03, sss_scale=0.14, wet=0.6), 64)
    R.displace(soma, 0.35, 0.10)
    for k in range(11):
        a, e = rnd.uniform(1.7, 4.6), rnd.uniform(-1.1, 1.1)
        d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        p0 = Vector(path[0]) + d * 0.22
        mid = p0 + d * 0.38 + Vector([rnd.uniform(-0.1, 0.1) for _ in range(3)])
        R.tube(f"den{k}", [p0, mid, mid + d * 0.45 + Vector([rnd.uniform(-0.2, 0.2) for _ in range(3)])], 0.050, soma.data.materials[0], radii=[1.4, 0.75, 0.2])
        for s in range(2):
            q = mid + d * 0.1
            R.tube(f"tw{k}{s}", [mid, q + Vector([rnd.uniform(-0.25, 0.25) for _ in range(3)]), q + d * 0.3 + Vector([rnd.uniform(-0.35, 0.35) for _ in range(3)])],
                   0.024, soma.data.materials[0], radii=[1.0, 0.6, 0.15])
    for k in range(5):                                                        # các sợi khác mờ ở hậu cảnh
        y = rnd.uniform(1.4, 3.0)
        R.tube(f"bg{k}", [(-3 + 1.2 * j, y, rnd.uniform(-1.6, 1.6)) for j in range(6)], 0.06, far)
    R.low_key((0, 0, 0), 1.15, 0.9, side=-1)
    R.backdrop((0, 5, 0), 3.0, warm=(0.05, 0.034, 0.03))
    R.camera([(-2.0, -3.3, 0.95), (-1.45, -3.1, 0.7)], [(-1.35, 0, 0.0), (-0.85, 0, 0.0)], lens=42, fstop=0.7, frames=frames)


CLIPS = {f.__name__: f for f in (
    muscle_fibers, fibers_weak, fibers_strong, fiber_tear, thigh_quads, knee_joint, calf_cramp, leg_nerve, leg_nerve_cut, foot_tingle,
    heart_beat, heart_fast, brain_dim, brain_on, neck_sensor, lungs_breathe, blood_flow, blood_fast, vessel_squeeze, blood_pools,
    veins_rise, skin_sweat, neuron_fire)}
