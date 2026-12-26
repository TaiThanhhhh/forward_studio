"""D-055 — nhìn xuyên cơ thể: da và áo tan theo một làn sóng dọc người, xương hiện theo, tín hiệu chạy trong dây thần kinh.

Mọi mốc nằm trong `K` (tên kênh → [(khung, giá trị)]), lấy từ `takes.T1.blender` nên bám đúng từ đang đọc. `s` = vị trí dọc người, 0 gan bàn chân … 1 đỉnh đầu.
  wave  sóng nhìn xuyên (−0.2 = tắt, 1.12 = cả người)     knee   bán kính (m) vùng nhìn xuyên quanh chỗ bị ép
  open  độ rộng (m) cửa sổ mở trong lớp cơ dọc dây      side   "R" | "L" bên chân đang kể
  signal một xung chạy: vị trí `s` theo thời gian          beat   độ sáng của chuỗi xung lặp lại
  cut   0..1 dây bị chặn ở chỗ ép                          noise  0..1 dây phát tín hiệu loạn
  prick 0..1 kiến bò: đốm sáng li ti loé trên da bàn chân
  brain độ sáng của não                                    numb   0..1 bàn chân tê (da nhợt đi)      pinch  độ sáng chỗ bị ép"""
import bpy
import rig as R

OFF = {"wave": -0.2, "knee": 0.0, "signal": -0.3, "beat": 0.0, "cut": 0.0, "noise": 0.0, "brain": 0.0, "numb": 0.0, "prick": 0.0, "pinch": 0.0, "open": 0.021, "press": 0.0, "door": 1.0}


def keys(K, name):
    return K.get(name) or [(0, OFF[name])]


class Nodes:
    """Viết biểu thức toán bằng node cho gọn."""

    def __init__(self, nt):
        self.nt, self.links = nt, nt.links

    def val(self, pairs, linear=False):
        n = self.nt.nodes.new("ShaderNodeValue")
        for f, v in pairs:
            n.outputs[0].default_value = v
            n.outputs[0].keyframe_insert("default_value", frame=f)
        for fc in self.nt.animation_data.action.fcurves:
            for k in fc.keyframe_points if fc.data_path.startswith(f'nodes["{n.name}"]') else ():
                k.interpolation, k.handle_left_type, k.handle_right_type = "LINEAR" if linear else "BEZIER", "AUTO_CLAMPED", "AUTO_CLAMPED"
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

    def not_arm(self, x):
        """Vùng nhìn xuyên quanh gối không đụng tới cánh tay: tay ôm gối vẫn là tay thật."""
        n = self.nt.nodes.new("ShaderNodeAttribute")
        n.attribute_name = "arm"
        return self.op("MULTIPLY", x, self.op("SUBTRACT", 1.0, n.outputs["Fac"], clamp=True))

    def far(self, at):
        g, v = self.nt.nodes.new("ShaderNodeNewGeometry"), self.nt.nodes.new("ShaderNodeVectorMath")
        v.operation = "DISTANCE"
        v.inputs[1].default_value = at
        self.links.new(g.outputs["Position"], v.inputs[0])
        return v.outputs["Value"]


def xray(mat, K, knee, color, strength=0.5, fixed=None):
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
    wave = n.step(n.op("SUBTRACT", n.val(keys(K, "wave")), n.s() if fixed is None else fixed), 0.0, 0.09)
    near = n.not_arm(n.step(n.op("SUBTRACT", n.val(keys(K, "knee")), n.far(knee)), 0.0, 0.07))
    nt.links.new(n.op("MAXIMUM", wave, near), mix.inputs[0])
    nt.links.new(old, mix.inputs[1])
    nt.links.new(shell.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return mat


def only_in_xray(mat, K, knee):
    """Ngược với xray: xương chỉ hiện đúng chỗ đang nhìn xuyên, tan theo cùng một làn sóng nên không bao giờ lòi qua da hay áo."""
    nt = mat.node_tree
    n = Nodes(nt)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
    old, tr, mix = out.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    wave = n.step(n.op("SUBTRACT", n.val(keys(K, "wave")), n.s()), 0.0, 0.07)
    near = n.not_arm(n.step(n.op("SUBTRACT", n.val(keys(K, "knee")), n.far(knee)), 0.0, 0.05))
    nt.links.new(n.op("MAXIMUM", wave, near), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(old, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def ticking(n, K, n_frames, fps):
    """Đồng hồ chạy theo cả phim, không đếm lại từ 0 ở mỗi câu."""
    a = K.get("start") or 0
    return n.val([(0, a / fps), (n_frames, (a + n_frames) / fps)], linear=True)


def nerve_mat(K, n_frames, at=0.268):
    """Dây thần kinh: một xung chạy có đuôi sáng, chuỗi xung lặp chết ở chỗ bị ép (`at`), và lúc hồi lại thì phát loạn."""
    m = R.solid("nerve", (0.70, 0.46, 0.16), rough=0.35, coat=0.5)
    nt = m.node_tree
    n, p = Nodes(nt), nt.nodes["Principled BSDF"]
    s = n.s()
    d = n.op("SUBTRACT", n.val(keys(K, "signal")), s)
    head = n.op("POWER", 2.718, n.op("MULTIPLY", n.op("POWER", n.op("ABSOLUTE", n.op("DIVIDE", d, 0.020)), 2.0), -1.0))
    tail = n.op("MULTIPLY", n.step(d, 0.0, 0.01), n.op("POWER", 2.718, n.op("MULTIPLY", n.op("ABSOLUTE", d), -7.0)))
    first = n.op("ADD", n.op("MULTIPLY", head, 55.0), n.op("MULTIPLY", tail, 5.0))
    clock = ticking(n, K, n_frames, 24)
    ph = n.op("FRACT", n.op("SUBTRACT", clock, n.op("MULTIPLY", s, 5.0)))
    beat = n.op("MULTIPLY", n.op("POWER", ph, 7.0), n.val(keys(K, "beat")))
    alive = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", n.val(keys(K, "cut")), n.step(s, at - 0.006, at + 0.014)))
    wild = nt.nodes.new("ShaderNodeTexWhiteNoise")                                 # từng đoạn dây loé độc lập, đổi mỗi 1/8 giây
    wild.noise_dimensions = "2D"
    pair = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(n.op("FLOOR", n.op("MULTIPLY", s, 60.0)), pair.inputs[0])
    nt.links.new(n.op("FLOOR", n.op("MULTIPLY", clock, 6.0)), pair.inputs[1])
    nt.links.new(pair.outputs[0], wild.inputs["Vector"])
    fizz = n.op("MULTIPLY", n.op("MULTIPLY", n.step(wild.outputs["Value"], 0.80, 0.86), 22.0), n.val(keys(K, "noise")))
    glow = n.op("ADD", n.op("ADD", first, fizz), n.op("ADD", n.op("MULTIPLY", beat, alive), 0.10))
    p.inputs["Emission Color"].default_value = (1.0, 0.42, 0.07, 1)
    nt.links.new(glow, p.inputs["Emission Strength"])
    return m


def brain_mat(K):
    m = R.flesh("brain", (0.42, 0.13, 0.11), (0.78, 0.40, 0.34), scale=60, bump=0.25, dist=0.001, sss_scale=0.004, glow=(1.0, 0.36, 0.12))
    R.key_input(m, "Emission Strength", keys(K, "brain"))
    return m


def numb(mat, K):
    """Bàn chân tê: da nhợt và lạnh dần từ gan bàn chân lên mắt cá."""
    if not K.get("numb"):
        return
    nt = mat.node_tree
    n, p = Nodes(nt), nt.nodes["Principled BSDF"]
    old = p.inputs["Base Color"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(n.op("MULTIPLY", n.op("SUBTRACT", 1.0, n.step(n.s(), 0.04, 0.29)), own_side(n, K, n.op("MULTIPLY", n.val(keys(K, "numb")), 0.44))), mix.inputs[0])
    nt.links.new(old, mix.inputs[6])
    mix.inputs[7].default_value = (0.58, 0.48, 0.49, 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])


def prick(mat, K, n_frames):
    """Kiến bò: từng ô nhỏ trên da bàn chân loé sáng rồi tắt, mỗi ô một nhịp riêng."""
    if not K.get("prick"):
        return
    nt = mat.node_tree
    n, p = Nodes(nt), nt.nodes["Principled BSDF"]
    cell = nt.nodes.new("ShaderNodeTexVoronoi")
    cell.inputs["Scale"].default_value = 95
    rest = nt.nodes.new("ShaderNodeAttribute")
    rest.attribute_name = "rest"
    nt.links.new(rest.outputs["Vector"], cell.inputs["Vector"])
    tone = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(cell.outputs["Color"], tone.inputs[0])
    clock = ticking(n, K, n_frames, 30)
    beat = n.op("FRACT", n.op("ADD", n.op("MULTIPLY", clock, n.op("ADD", 1.6, n.op("MULTIPLY", tone.outputs[1], 1.8))), tone.outputs[0]))
    flash = n.op("POWER", n.op("SUBTRACT", 1.0, beat), 5.0)
    dot = n.op("SUBTRACT", 1.0, n.step(cell.outputs["Distance"], 0.10, 0.24))
    some = n.step(tone.outputs[2], 0.45, 0.5)
    here = n.op("SUBTRACT", 1.0, n.step(n.s(), 0.07, 0.13))
    lit = n.op("MULTIPLY", n.op("MULTIPLY", dot, flash), n.op("MULTIPLY", n.op("MULTIPLY", some, own_side(n, K, here)), n.val(keys(K, "prick"))))
    p.inputs["Emission Color"].default_value = (1.0, 0.50, 0.14, 1)
    nt.links.new(n.op("MULTIPLY", lit, 26.0), p.inputs["Emission Strength"])


def own_side(n, K, x):
    """Chỉ tính cho bên chân có dây thần kinh đang kể (đặt ở `side` của `blender`)."""
    rest = n.nt.nodes.new("ShaderNodeAttribute")
    rest.attribute_name = "rest"
    sx = n.nt.nodes.new("ShaderNodeSeparateXYZ")
    n.links.new(rest.outputs["Vector"], sx.inputs[0])
    return n.op("MULTIPLY", x, n.op("GREATER_THAN", n.op("MULTIPLY", sx.outputs[0], 1.0 if K.get("side") == "L" else -1.0), 0.0))


def window(mat, K):
    """Mở cửa sổ trong lớp cơ dọc theo dây thần kinh, mép tan mềm."""
    nt = mat.node_tree
    n = Nodes(nt)
    out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
    old, tr, mix = out.inputs["Surface"].links[0].from_socket, nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
    dn = nt.nodes.new("ShaderNodeAttribute")
    dn.attribute_name = "dn"
    gap = n.op("SUBTRACT", 1.0, n.step(n.op("SUBTRACT", dn.outputs["Fac"], n.val(keys(K, "open"))), -0.002, 0.003))
    nt.links.new(own_side(n, K, gap), mix.inputs[0])
    nt.links.new(old, mix.inputs[1])
    nt.links.new(tr.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])


def value(pairs, f):
    """Giá trị của một kênh tại khung f (tuyến tính, đủ để biết lúc nào bật tắt)."""
    a = max((p for p in pairs if p[0] <= f), default=pairs[0], key=lambda p: p[0])
    b = min((p for p in pairs if p[0] >= f), default=pairs[-1], key=lambda p: p[0])
    return a[1] if b[0] <= a[0] else a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0])


def sleep(obs, K, n_frames):
    """Lúc không nhìn xuyên thì tắt hẳn phần bên trong: khung nào không cần thì không tốn giờ dựng."""
    was = None
    for f in range(n_frames):
        off = all(value(keys(K, "wave"), g) < -0.01 and value(keys(K, "knee"), g) < 0.005 for g in (f - 1, f, f + 1))
        if off != was:
            for ob in obs:
                ob.hide_render = off
                ob.keyframe_insert("hide_render", frame=f)
            was = off


def apply(K, knee, n_frames=300):
    """Gắn sóng nhìn xuyên vào người đã dựng (figure.build). `knee`: chỗ bị ép, toạ độ thế giới."""
    numb(bpy.data.materials["skin"], K)
    prick(bpy.data.materials["skin"], K, n_frames)
    for name in ("skin", "shirt", "shorts", "brow", "hair", "hairdo", "lip", "lid", "tooth", "gum", "tongue", "cavity", "socket", "lashes", "sclera", "iris", "pupil"):
        xray(bpy.data.materials[name], K, knee, (0.78, 0.62, 0.52) if name == "skin" else (0.45, 0.60, 0.72), 0.55 if name == "skin" else 0.16, fixed=0.94 if name == "hair" else None)
    deep = [ob for ob in bpy.data.objects if ob.name.startswith(("bone_", "flesh_", "organ_"))]
    window(bpy.data.materials["muscle"], K)
    for m in {ob.data.materials[0] for ob in deep}:
        only_in_xray(m, K, knee)
    sleep(deep, K, n_frames)
    for ob in deep:                                                                # nhoè do máy lướt là đủ: bỏ nhoè biến dạng của từng bó cơ cho nhẹ
        ob.cycles.use_deform_motion = False
    away = "L" if K.get("side") == "L" else "R"                                    # nửa thân có dây thần kinh để trống cơ: thấy xương sườn, tim, phổi, ruột
    for ob in deep:
        if ob.name in (f"flesh_trunk{away}", f"flesh_arm{away}"):
            bpy.data.objects.remove(ob)
    if K.get("pinch"):
        pin = R.solid("pinch", (1.0, 0.015, 0.004), glow=0.01, alpha=0.999)
        R.key_input(pin, "Emission Strength", K["pinch"])
        R.key_input(pin, "Alpha", [(f, min(1.0, v)) for f, v in K["pinch"]])
        R.ball(knee, 0.012, pin).scale = (1.5, 1.5, 0.8)
