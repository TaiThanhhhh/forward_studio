"""D-052 (mẫu) — MỘT cú máy liền trong Blender cho phim "Why does your foot fall asleep?".

blender -b --factory-startup -P engines/closeup/oneshot_foot.py -- --out <thư mục> [--scale 50] [--samples 16] [--step 1] [--frames 0,40]
Không cắt cảnh: máy lượn quanh người ngồi bắt chéo chân → lao vào bàn chân → chạy theo tín hiệu lên não → vòng về gối bị ép."""
import argparse
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import clips_body as B  # noqa: E402
import figure as F  # noqa: E402
import numpy as np  # noqa: E402
import rig as R  # noqa: E402
from mathutils import Vector  # noqa: E402

N = 256
# mốc theo lời đọc (khung hình 30 fps): 0 câu hỏi · 51 "Your foot talks to your brain" · 155 "But when you cross your legs" · 206 "you squash that line"
SIGNAL = [(0, -0.12), (50, -0.12), (58, 0.0), (92, 0.27), (108, 0.52), (134, 0.93), (140, 1.0)]
XRAY = [(0, -0.2), (46, -0.2), (62, 0.14), (88, 0.50), (104, 0.80), (124, 1.12), (148, 1.12), (174, -0.2), (N, -0.2)]
KNEE = [(0, 0.0), (194, 0.0), (218, 0.20), (N, 0.20)]                            # bán kính vùng nhìn xuyên quanh gối bị ép
CUT = [(0, 0.0), (212, 0.0), (224, 1.0), (N, 1.0)]                                # dây bị đè: xung không qua được gối
CROSS = [(0, 0.0), (158, 0.0), (180, 0.95), (202, 1.93), (212, 2.0), (N, 2.0)]    # nhấc chân rồi vắt qua gối trái đúng lúc đọc "cross your legs"
# khung, vị trí máy, điểm nhìn, tiêu cự, khẩu
CAM = [(0, (-0.55, -1.75, 0.60), (-0.02, -0.36, 0.86), 32, 3.2), (34, (-0.56, -1.30, 0.52), (-0.07, -0.50, 0.58), 36, 2.6),
       (57, (-0.44, -1.00, 0.52), (-0.085, -0.56, 0.42), 42, 2.6), (76, (-0.66, -0.94, 0.66), (-0.09, -0.52, 0.58), 40, 2.8),
       (92, (-0.86, -0.78, 0.86), (-0.09, -0.42, 0.76), 38, 3.2), (105, (-0.90, -0.52, 1.02), (-0.06, -0.14, 0.88), 38, 3.2),
       (118, (-0.80, -0.48, 1.24), (-0.01, -0.05, 1.14), 38, 3.2), (136, (-0.56, -0.60, 1.50), (0.00, -0.08, 1.52), 42, 2.8),
       (152, (0.10, -0.86, 1.52), (0.00, -0.08, 1.48), 40, 2.8), (180, (1.02, -1.28, 1.14), (0.03, -0.36, 0.86), 34, 3.2),
       (212, (0.98, -0.86, 0.98), (0.09, -0.42, 0.90), 42, 2.6), (N, (0.72, -0.60, 0.93), (0.09, -0.40, 0.925), 50, 2.4)]


def spline(keys, dims):
    """Đường cong bậc ba tự nhiên qua các khoá → vị trí, vận tốc và gia tốc đều liên tục: máy không khựng ở khoá nào."""
    t = np.array([k[0] for k in keys], float)
    y = np.array([k[1] for k in keys], float).reshape(len(keys), dims)
    n, h = len(t), np.diff(t)
    a, b = np.zeros((n, n)), np.zeros((n, dims))
    a[0, 0], a[0, 1], b[0] = 2 * h[0], h[0], 0                                    # hai đầu cho trôi tự nhiên
    a[-1, -1], a[-1, -2] = 2 * h[-1], h[-1]
    for i in range(1, n - 1):
        a[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    m = np.linalg.solve(a, b)

    def at(x):
        i = min(max(int(np.searchsorted(t, x, side="right")) - 1, 0), n - 2)
        u, v = t[i + 1] - x, x - t[i]
        return (m[i] * u ** 3 + m[i + 1] * v ** 3) / (6 * h[i]) + (y[i] / h[i] - m[i] * h[i] / 6) * u + (y[i + 1] / h[i] - m[i + 1] * h[i] / 6) * v
    return at


class Nodes:
    """Viết biểu thức toán bằng node cho gọn."""

    def __init__(self, nt):
        self.nt, self.links = nt, nt.links

    def val(self, pairs):
        n = self.nt.nodes.new("ShaderNodeValue")
        for f, v in pairs:
            n.outputs[0].default_value = v
            n.outputs[0].keyframe_insert("default_value", frame=f)
        for fc in self.nt.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation, k.handle_left_type, k.handle_right_type = "BEZIER", "AUTO_CLAMPED", "AUTO_CLAMPED"
        return n.outputs[0]

    def op(self, kind, *xs, clamp=False):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = kind, clamp
        for i, x in enumerate(xs):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                self.links.new(x, n.inputs[i])
        return n.outputs[0]

    def s(self):
        n = self.nt.nodes.new("ShaderNodeAttribute")
        n.attribute_name = "s"
        return n.outputs["Fac"]

    def step(self, x, lo, hi):
        n = self.nt.nodes.new("ShaderNodeMapRange")
        n.interpolation_type, n.clamp = "SMOOTHSTEP", True
        self.links.new(x, n.inputs["Value"])
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = lo, hi
        return n.outputs["Result"]

    def far(self, at):
        g, v = self.nt.nodes.new("ShaderNodeNewGeometry"), self.nt.nodes.new("ShaderNodeVectorMath")
        v.operation = "DISTANCE"
        v.inputs[1].default_value = at
        self.links.new(g.outputs["Position"], v.inputs[0])
        return v.outputs["Value"]


def xray(mat, knee, color, strength=0.5, fixed=None):
    """Bọc một vật liệu bất kỳ: khi sóng nhìn xuyên đi qua, lớp đó hoá vỏ kính mỏng chỉ sáng ở mép."""
    nt = mat.node_tree
    n = Nodes(nt)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
    old = out.inputs["Surface"].links[0].from_socket
    tr, em, shell, mix = (nt.nodes.new(k) for k in ("ShaderNodeBsdfTransparent", "ShaderNodeEmission", "ShaderNodeMixShader", "ShaderNodeMixShader"))
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs[0].default_value = 0.35
    em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), strength
    nt.links.new(n.op("POWER", lw.outputs["Facing"], 2.4), shell.inputs[0])
    nt.links.new(tr.outputs[0], shell.inputs[1])
    nt.links.new(em.outputs[0], shell.inputs[2])
    wave = n.step(n.op("SUBTRACT", n.val(XRAY), n.s() if fixed is None else fixed), 0.0, 0.09)
    near = n.step(n.op("SUBTRACT", n.val(KNEE), n.far(knee)), 0.0, 0.07)
    nt.links.new(n.op("MAXIMUM", wave, near), mix.inputs[0])
    nt.links.new(old, mix.inputs[1])
    nt.links.new(shell.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def only_in_xray(mat, knee):
    """Ngược với xray: xương chỉ hiện đúng chỗ đang nhìn xuyên, tan theo cùng một làn sóng nên không bao giờ lòi qua da hay áo."""
    nt = mat.node_tree
    n = Nodes(nt)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
    old, tr, mix = out.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    wave = n.step(n.op("SUBTRACT", n.val(XRAY), n.s()), 0.0, 0.07)
    near = n.step(n.op("SUBTRACT", n.val(KNEE), n.far(knee)), 0.0, 0.05)
    nt.links.new(n.op("MAXIMUM", wave, near), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(old, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def nerve_mat():
    """Dây thần kinh: một xung chạy từ bàn chân lên não có đuôi sáng; sau đó xung lặp lại và chết ở chỗ gối bị đè."""
    m = R.solid("nerve", (0.70, 0.46, 0.16), rough=0.35, coat=0.5)
    nt = m.node_tree
    n, p, s = Nodes(nt), nt.nodes["Principled BSDF"], None
    s = n.s()
    d = n.op("SUBTRACT", n.val(SIGNAL), s)
    head = n.op("POWER", 2.718, n.op("MULTIPLY", n.op("POWER", n.op("ABSOLUTE", n.op("DIVIDE", d, 0.020)), 2.0), -1.0))
    tail = n.op("MULTIPLY", n.step(d, 0.0, 0.01), n.op("POWER", 2.718, n.op("MULTIPLY", n.op("ABSOLUTE", d), -7.0)))
    first = n.op("ADD", n.op("MULTIPLY", head, 55.0), n.op("MULTIPLY", tail, 5.0))
    ph = n.op("FRACT", n.op("SUBTRACT", n.op("MULTIPLY", s, 5.0), n.val([(0, 0.0), (N, N / 24)])))
    beat = n.op("MULTIPLY", n.op("POWER", ph, 7.0), n.val([(0, 0.0), (150, 0.0), (184, 9.0), (N, 9.0)]))
    alive = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", n.val(CUT), n.step(s, 0.262, 0.282)))
    glow = n.op("ADD", first, n.op("ADD", n.op("MULTIPLY", beat, alive), 0.10))
    p.inputs["Emission Color"].default_value = (1.0, 0.42, 0.07, 1)
    nt.links.new(glow, p.inputs["Emission Strength"])
    for k in nt.animation_data.action.fcurves:                                    # nhịp xung chạy đều
        if k.keyframe_points[-1].co.y == N / 24:
            for q in k.keyframe_points:
                q.interpolation = "LINEAR"
    return m


def brain_mat():
    m = R.flesh("brain", (0.42, 0.13, 0.11), (0.78, 0.40, 0.34), scale=60, bump=0.25, dist=0.001, sss_scale=0.004, glow=(1.0, 0.36, 0.12))
    R.key_input(m, "Emission Strength", [(0, 0.0), (128, 0.0), (138, 0.42), (150, 0.22), (N, 0.15)])
    return m


def box(size, at, mat, bevel=0.02, rot=0.0, seg=4):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at, rotation=(0, 0, rot))
    ob = bpy.context.object
    ob.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = ob.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = bevel, seg
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.materials.append(mat)
    return ob


def room(z0):
    """Phòng khách ban đêm: sofa, thảm, đèn cây, cửa sổ nhìn ra đèn thành phố."""
    wood = R.solid("wood", (0.10, 0.045, 0.020), rough=0.32, coat=0.3)
    nt = wood.node_tree
    grain = R._noise(nt, R._coords(nt, (1.2, 14, 1)), 3.0, 8, 0.6)
    nt.links.new(R._ramp(nt, grain, [(0.30, (0.045, 0.018, 0.008)), (0.70, (0.16, 0.075, 0.032))]), nt.nodes["Principled BSDF"].inputs["Base Color"])
    box((9, 9, 0.02), (0, 0, z0 - 0.01), wood, 0.001)
    sofa = F.cloth_mat("sofa", (0.115, 0.050, 0.030), 500)
    box((1.70, 0.78, 0.20), (0.0, 0.10, z0 + 0.265), sofa, 0.07)                 # đệm ngồi
    box((1.70, 0.24, 0.62), (0.0, 0.46, z0 + 0.52), sofa, 0.10)                  # lưng tựa
    for sx in (-1, 1):
        box((0.22, 0.86, 0.50), (sx * 0.92, 0.10, z0 + 0.33), sofa, 0.09)
        for dy in (-0.22, 0.40):
            box((0.05, 0.05, 0.14), (sx * 0.86, dy, z0 + 0.07), wood, 0.01)
    box((0.42, 0.13, 0.40), (-0.56, 0.24, z0 + 0.56), F.cloth_mat("cushion", (0.33, 0.16, 0.035), 700), 0.06, rot=0.15)
    rug = F.cloth_mat("rug", (0.20, 0.16, 0.12), 260)
    rn = rug.node_tree
    wv = rn.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction, wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = "BANDS", "Y", 5.5, 0.6
    rn.links.new(R._coords(rn), wv.inputs["Vector"])
    rn.links.new(R._ramp(rn, wv.outputs["Fac"], [(0.10, (0.085, 0.040, 0.026)), (0.24, (0.25, 0.20, 0.145))]), rn.nodes["Principled BSDF"].inputs["Base Color"])
    R._bump(rn, rn.nodes["Principled BSDF"], R._noise(rn, R._coords(rn), 420, 4, 0.7), 0.8, 0.006)
    box((2.3, 1.7, 0.018), (0.1, -0.55, z0 + 0.009), rug, 0.008)
    wall = R.solid("wall", (0.085, 0.095, 0.120), rough=0.9)
    box((9, 0.1, 4), (0, 2.3, z0 + 2), wall, 0.01)
    box((0.1, 9, 4), (-3.0, 0, z0 + 2), wall, 0.01)
    box((0.1, 9, 4), (3.0, 0, z0 + 2), wall, 0.01)
    canvas = R.solid("canvas", (0.36, 0.20, 0.09), rough=0.8, noise=0.7, scale=3.0)
    box((0.03, 1.15, 0.80), (2.93, -0.35, z0 + 1.55), R.solid("frame2", (0.05, 0.03, 0.02), rough=0.4), 0.006)
    box((0.035, 1.05, 0.70), (2.925, -0.35, z0 + 1.55), canvas, 0.002)
    night = R.solid("night", (0.004, 0.007, 0.016), rough=0.2, glow=0.25)
    box((1.9, 0.02, 1.7), (-1.0, 2.23, z0 + 1.65), night, 0.002)
    frame = R.solid("frame", (0.30, 0.27, 0.23), rough=0.5)
    for dx in (-0.97, 0.0, 0.97):
        box((0.06, 0.07, 1.80), (-1.0 + dx, 2.21, z0 + 1.65), frame, 0.008)
    for dz in (-0.87, 0.87):
        box((2.0, 0.07, 0.06), (-1.0, 2.21, z0 + 1.65 + dz), frame, 0.008)
    rnd = R.rng(5)
    for k, col in enumerate(((1.0, 0.62, 0.25), (1.0, 0.80, 0.55), (0.45, 0.65, 1.0), (1.0, 0.35, 0.16))):
        lamp = R.solid(f"city{k}", col, glow=22)
        R.dots(f"city{k}", [((-1.0 + rnd.uniform(-0.92, 0.92), 2.19, z0 + 1.65 + (rnd.random() ** 1.7) * 1.3 - 0.80), rnd.uniform(0.006, 0.014)) for _ in range(34)], lamp)
    metal = R.solid("metal", (0.55, 0.38, 0.18), rough=0.25, metal=1.0)
    lx, ly = 1.30, 1.05
    bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=1.45, location=(lx, ly, z0 + 0.74))
    bpy.context.object.data.materials.append(metal)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.025, location=(lx, ly, z0 + 0.03))
    bpy.context.object.data.materials.append(metal)
    bpy.ops.mesh.primitive_cone_add(radius1=0.20, radius2=0.13, depth=0.28, location=(lx, ly, z0 + 1.55), vertices=64, end_fill_type="NOTHING")
    shade = bpy.context.object
    shade.data.materials.append(R.solid("shade", (1.0, 0.70, 0.40), glow=3.2, rough=0.9))
    shade.data.polygons.foreach_set("use_smooth", [True] * len(shade.data.polygons))
    shelf = R.solid("shelf", (0.13, 0.065, 0.030), rough=0.5)
    inks = [R.solid(f"book{k}", c, rough=0.7) for k, c in enumerate(((0.30, 0.05, 0.03), (0.04, 0.12, 0.20), (0.35, 0.25, 0.10), (0.10, 0.16, 0.08), (0.42, 0.38, 0.32)))]
    for lv in range(4):                                                            # kệ sách sát tường sau, bên phải khung
        z = z0 + 0.55 + lv * 0.42
        box((1.5, 0.28, 0.03), (1.75, 2.08, z), shelf, 0.004)
        x = 1.05
        while x < 2.42:
            w, h = rnd.uniform(0.025, 0.055), rnd.uniform(0.20, 0.31)
            if rnd.random() < 0.86:
                box((w, 0.19, h), (x + w / 2, 2.06, z + 0.015 + h / 2), rnd.choice(inks), 0.003, seg=2)
            x += w + 0.004
    leaf, pot = R.solid("leaf", (0.030, 0.095, 0.035), rough=0.45, coat=0.2), R.solid("pot", (0.45, 0.40, 0.34), rough=0.6)
    bpy.ops.mesh.primitive_cone_add(radius1=0.11, radius2=0.15, depth=0.26, location=(-1.45, 1.25, z0 + 0.13), vertices=48)
    bpy.context.object.data.materials.append(pot)
    for k in range(16):                                                            # cây lá dài
        a, r, h = k * 2.4, rnd.uniform(0.25, 0.52), rnd.uniform(0.55, 1.15)
        c, s = math.cos(a), math.sin(a)
        spine = [Vector((-1.45 + c * r * u, 1.25 + s * r * u, z0 + 0.24 + h * (u * 1.5 - 0.75 * u * u))) for u in np.linspace(0, 1, 9)]
        side = Vector((-s, c, 0))
        vs = [q + side * w * 0.055 * math.sin(math.pi * min(1, 0.12 + 0.88 * i / 8)) for i, q in enumerate(spine) for w in (-1, 1)]
        R.mesh_from(f"leaf{k}", vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)], leaf)


def lights(z0):
    soft = (1.0, 0.80, 0.60)
    R.area((-1.7, -1.7, 1.9), (0, -0.35, 0.80), 42, soft, 0.9)                    # đèn chính mềm, ấm, từ trước bên phải người ngồi
    R.area((1.6, -0.6, 1.8), (0.05, -0.30, 0.90), 26, soft, 0.7)                  # đèn cây hắt sang bên kia
    R.area((-1.2, 1.7, 2.1), (0, -0.2, 1.0), 46, R.COOL, 0.5, size_y=1.6)        # ánh đêm từ cửa sổ: viền lạnh
    R.area((1.3, 1.3, 1.95), (1.6, 2.2, 1.2), 16, R.WARM, 0.5)                    # quầng ấm trên kệ sách
    R.area((-2.0, 0.6, 2.3), (-3.0, 0.4, 1.2), 14, R.WARM, 0.6)                   # tường trái không đen kịt
    R.area((2.2, -0.35, 2.5), (3.0, -0.35, 1.3), 12, R.WARM, 0.5)                 # đèn rọi tranh tường phải
    R.area((0, -1.0, 2.6), (0, -0.5, 0.4), 12, (0.9, 0.9, 1.0), 2.2)              # sáng chung rất nhẹ


def shoot(cam):
    cd = cam.data
    pos, look = spline([(k[0], k[1]) for k in CAM], 3), spline([(k[0], k[2]) for k in CAM], 3)
    lens = spline([(k[0], (k[3], k[4])) for k in CAM], 2)
    cam.rotation_mode = "QUATERNION"
    last = None
    for f in range(-1, N + 2):
        x = min(max(f, 0), N)
        p, q = Vector(pos(x)), Vector(look(x))
        rot = (q - p).to_track_quat("-Z", "Y")
        if last and rot.dot(last) < 0:
            rot.negate()
        last = rot.copy()
        cam.location, cam.rotation_quaternion = p, rot
        cd.lens, cd.dof.aperture_fstop = (float(v) for v in lens(x))
        cd.dof.focus_distance = (q - p).length
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_quaternion", frame=f)
        cd.keyframe_insert("lens", frame=f)
        cd.dof.keyframe_insert("focus_distance", frame=f)
        cd.dof.keyframe_insert("aperture_fstop", frame=f)


def bloom(sc):
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    rl, gl, co = nt.nodes.new("CompositorNodeRLayers"), nt.nodes.new("CompositorNodeGlare"), nt.nodes.new("CompositorNodeComposite")
    gl.glare_type, gl.quality = "BLOOM", "MEDIUM"
    for name, v in (("Threshold", 1.2), ("Strength", 0.45), ("Size", 0.5)):
        if name in gl.inputs:
            gl.inputs[name].default_value = v
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], co.inputs["Image"])
    sc.render.compositor_device = "GPU"


def build(samples):
    sc = R.reset(N, samples=samples)
    skin, bone = R.flesh("skin", (0.55, 0.295, 0.200), (0.68, 0.390, 0.270), scale=360, bump=0.16, dist=0.0005, sss_scale=0.005, wet=0.06, rough=0.52, radius=(1, 0.36, 0.2)), B.bone_mat()
    arm = F.build(skin, bone, nerve_mat(), brain_mat())
    cross, last = spline(CROSS, 1), None
    for f in range(0, N + 5, 4):
        k = max(0.0, 1 - max(0, f - 204) / 24) * min(1.0, max(0, f - 196) / 10)     # vắt xong bàn chân còn đung đưa chút rồi nằm im
        last = F.sit(arm, cross=min(2.0, max(0.0, float(cross(min(f, N))[0]))), sway=0.05 * k * math.sin(f * 0.3), frame=f)
    pose = last
    knee = pose["R"]["knee"] + Vector((-0.004, 0.040, -0.045))
    sc.frame_set(N)
    ob = bpy.data.objects["nerve"]
    ids = [v.index for v in ob.data.vertices if abs(ob.data.attributes["s"].data[v.index].value - 0.268) < 0.004]
    knee = sum((ob.data.vertices[i].co for i in ids), Vector()) / len(ids)          # chỗ bị ép nằm đúng trên dây, không ước lượng
    for name in ("skin", "shirt", "shorts", "brow", "hair", "haircap", "sclera", "iris", "pupil"):
        xray(bpy.data.materials[name], knee, (0.78, 0.62, 0.52) if name == "skin" else (0.45, 0.60, 0.72), 0.55 if name == "skin" else 0.16, fixed=0.94 if name == "hair" else None)
    pin = R.solid("pinch", (1.0, 0.015, 0.004), glow=0.01)
    R.key_input(pin, "Emission Strength", [(0, 0.0), (208, 0.0), (222, 5.0), (N, 3.0)])
    b = R.ball(knee, 0.012, pin)
    b.scale = (1.5, 1.5, 0.8)
    b.hide_render = True
    b.keyframe_insert("hide_render", frame=0)
    b.hide_render = False
    b.keyframe_insert("hide_render", frame=206)
    for m in {ob.data.materials[0] for ob in bpy.data.objects if ob.name.startswith("bone_")}:
        only_in_xray(m, knee)
    room(F.SEAT)
    lights(F.SEAT)
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera, cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.dof.use_dof = cam, "VERTICAL", 36, 0.01, True
    shoot(cam)
    sc.cycles.transparent_max_bounces = 24
    sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.45
    bloom(sc)
    return sc, pose, knee


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scale", type=int, default=100)
    ap.add_argument("--samples", type=int, default=20)
    ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--frames")
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
    t0 = time.time()
    sc, pose, knee = build(a.samples)
    sc.render.resolution_percentage = a.scale
    os.makedirs(a.out, exist_ok=True)
    print(f"ONESHOT dựng cảnh {time.time() - t0:.1f}s", {k: tuple(round(x, 3) for x in v) for k, v in pose["R"].items()}, tuple(round(x, 3) for x in knee), flush=True)
    todo = [int(x) for x in a.frames.split(",")] if a.frames else range(0, N, a.step)
    t1 = time.time()
    for f in todo:
        sc.frame_set(f)
        sc.render.filepath = os.path.join(a.out, f"f{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)
    print(f"ONESHOT {len(todo)} khung {time.time() - t1:.1f}s", flush=True)


main()
