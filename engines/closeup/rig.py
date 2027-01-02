"""D-051 — bộ đồ nghề chung cho các clip cận cảnh dựng bằng Blender (Cycles). Chạy BÊN TRONG Blender, không import từ pipeline.

Mỗi clip = một cảnh nhỏ: nền tối, một nguồn sáng ấm từ bên, viền lạnh mỏng, một vật chính, máy trôi chậm, nét nông.
Tất định: mọi chuyển động là hàm của khung hình (keyframe / driver), nhiễu dùng seed cố định."""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

FPS = 30
WARM, COOL, DEEP = (1.0, 0.72, 0.46), (0.42, 0.6, 1.0), (0.004, 0.0035, 0.003)


def clear():
    """Dọn sạch cảnh mà không nạp lại giao diện (chế độ xem trực tiếp)."""
    for kind in ("objects", "meshes", "curves", "materials", "lights", "cameras", "textures", "worlds", "actions", "shape_keys", "fonts"):
        col = getattr(bpy.data, kind)
        if hasattr(col, "remove"):
            bpy.data.batch_remove(list(col))


def reset(frames, size=(1080, 1920), samples=64, live=False):
    if live:
        clear()
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 0, frames - 1
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = size
    sc.render.resolution_percentage = 100
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if os.environ.get("CLOSEUP_DEVICE") == "CPU":                                  # xem thử khi card đang bận dựng bản thật
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("CLOSEUP_THREADS", 6))
    for kind in () if os.environ.get("CLOSEUP_DEVICE") == "CPU" else ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            for d in prefs.devices:
                d.use = d.type == kind
            if any(d.use for d in prefs.devices):
                cy.device = "GPU"
                break
        except TypeError:
            continue
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold = samples, True, 0.03
    cy.use_denoising, cy.denoiser = True, ("OPTIX" if cy.device == "GPU" else "OPENIMAGEDENOISE")
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 8, 2, 3, 6
    cy.sample_clamp_indirect, cy.caustics_reflective, cy.caustics_refractive, cy.seed = 4, False, False, 7
    sc.render.use_persistent_data = True
    cy.use_preview_denoising, cy.preview_samples, cy.preview_denoising_start_sample = True, 24, 1
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.render.image_settings.file_format, sc.render.image_settings.quality = "JPEG", 94
    w = bpy.data.worlds.new("dark")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (*DEEP, 1)
    return sc


# ---------------------------------------------------------------- vật liệu
def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def _bump(nt, bsdf, chain, strength=0.5, distance=0.01):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, distance
    nt.links.new(chain, b.inputs["Height"])
    nt.links.new(b.outputs[0], bsdf.inputs["Normal"])
    return b


def _coords(nt, scale=(1, 1, 1), kind="Object"):
    """kind="rest": toạ độ lúc đứng yên (thuộc tính `rest`) nên vân da, thớ vải bám theo người, không trôi khi cử động."""
    tc, mp = nt.nodes.new("ShaderNodeAttribute" if kind == "rest" else "ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
    if kind == "rest":
        tc.attribute_name, kind = "rest", "Vector"
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[kind], mp.inputs[0])
    return mp.outputs[0]


def _noise(nt, vec, scale=5.0, detail=6.0, rough=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = scale, detail, rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    while len(el) < len(stops):
        el.new(0.5)
    for e, (p, c) in zip(el, stops, strict=True):
        e.position, e.color = p, (*c, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def flesh(name, dark, light, *, fiber=None, wet=0.6, rough=0.38, sss=0.6, radius=(1.0, 0.25, 0.12), sss_scale=0.02,
          scale=14.0, bump=0.35, dist=0.004, glow=None, coords="Object"):
    """Mô sống: màu loang theo nhiễu, dưới da ăn sáng (SSS), lớp ướt bên ngoài. `fiber` = hướng thớ (x, y, z) cho cơ, gân."""
    m, nt, p = _nodes(name)
    s = tuple(0.06 if f else 1.0 for f in fiber) if fiber else (1, 1, 1)
    v = _coords(nt, s, coords)
    fine, broad = _noise(nt, v, scale * (4 if fiber else 1), 8, 0.6), _noise(nt, _coords(nt, kind=coords), scale * 0.35, 3, 0.5)
    mix = nt.nodes.new("ShaderNodeMath")
    mix.operation = "MULTIPLY_ADD"
    nt.links.new(fine, mix.inputs[0])
    mix.inputs[1].default_value = 0.65
    half = nt.nodes.new("ShaderNodeMath")
    half.operation = "MULTIPLY"
    half.inputs[1].default_value = 0.35
    nt.links.new(broad, half.inputs[0])
    nt.links.new(half.outputs[0], mix.inputs[2])
    col = _ramp(nt, mix.outputs[0], [(0.36, dark), (0.64, light)])
    nt.links.new(col, p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Radius"].default_value = radius
    p.inputs["Subsurface Scale"].default_value = sss_scale
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = wet, 0.12
    _bump(nt, p, fine, bump, dist)
    if glow:
        p.inputs["Emission Color"].default_value = (*glow, 1)
        p.inputs["Emission Strength"].default_value = 0.0
    return m


def solid(name, color, *, rough=0.4, metal=0.0, coat=0.0, glow=0.0, trans=0.0, ior=1.45, alpha=1.0, noise=0.0, scale=30.0):
    m, nt, p = _nodes(name)
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, metal
    p.inputs["Coat Weight"].default_value, p.inputs["IOR"].default_value = coat, ior
    p.inputs["Transmission Weight"].default_value, p.inputs["Alpha"].default_value = trans, alpha
    if glow:
        p.inputs["Emission Color"].default_value, p.inputs["Emission Strength"].default_value = (*color, 1), glow
    if noise:
        _bump(nt, p, _noise(nt, _coords(nt), scale, 8, 0.6), noise, 0.003)
    return m


def ghost(name, color=(0.55, 0.72, 1.0), strength=0.5, power=2.6):
    """Vỏ trong suốt chỉ sáng ở mép (da, xương mờ quanh phần đang nói tới)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, tr, em = (nt.nodes.new(k) for k in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent",
                                                  "ShaderNodeEmission"))
    lw, pw = nt.nodes.new("ShaderNodeLayerWeight"), nt.nodes.new("ShaderNodeMath")
    lw.inputs[0].default_value = 0.35
    pw.operation, pw.inputs[1].default_value = "POWER", power
    em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), strength
    nt.links.new(lw.outputs["Facing"], pw.inputs[0])
    nt.links.new(pw.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return m


def pulse_emission(name, base, hot, *, sss=0.4, **kw):
    """Vật liệu mềm có xung sáng chạy dọc trục: tín hiệu thần kinh, khói gió."""
    m, _nt, p = _nodes(name)
    p.inputs["Base Color"].default_value, p.inputs["Roughness"].default_value = (*base, 1), 0.35
    p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = sss, 0.02
    add_pulse(m, hot, **kw)
    return m


def add_pulse(m, hot, *, axis="X", length=1.0, period=26, width=0.10, idle=0.05, peak=2.2, frames=75, soft=False, by=None):
    """Thêm xung sáng chạy dọc trục (toạ độ vật thể 0..length) vào một vật liệu có sẵn.
    soft = sóng tròn hai phía, lệch pha theo từng vật (khói, gió); mặc định đầu sóng gắt, đuôi mờ dần. by = nút vân nhân vào độ sáng."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(_coords(nt), sep.inputs[0])
    t = nt.nodes.new("ShaderNodeValue")
    for f in (0, frames - 1):
        t.outputs[0].default_value = f / period
        t.outputs[0].keyframe_insert("default_value", frame=f)
    linear(nt)

    def math_(op, a, b=None, c=None):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    lag = math_("SUBTRACT", t.outputs[0], math_("DIVIDE", sep.outputs[axis], length))
    if soft:
        wave = math_("SINE", math_("MULTIPLY", math_("ADD", lag, nt.nodes.new("ShaderNodeObjectInfo").outputs["Random"]), 2 * math.pi))
        tail = math_("POWER", math_("MULTIPLY_ADD", wave, 0.5, 0.5), 1.0 / max(width, 1e-3))
    else:                                                                         # 0 ở đầu sóng, tăng dần phía sau
        tail = math_("POWER", math_("SUBTRACT", 1.0, math_("FRACT", lag)), 1.0 / max(width, 1e-3))
    if by:
        tail = math_("MULTIPLY", tail, math_("MULTIPLY_ADD", nt.nodes[by].outputs["Fac"], 0.75, 0.25))
    nt.links.new(math_("MULTIPLY_ADD", tail, peak, idle), p.inputs["Emission Strength"])
    p.inputs["Emission Color"].default_value = (*hot, 1)


# ---------------------------------------------------------------- khoá, ánh sáng, máy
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


def hexlin(h):
    """Mã màu #RRGGBB → màu tuyến tính."""
    return tuple((c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4) for c in (int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def linear(owner):
    ad = owner.animation_data
    for fc in ad.action.fcurves if ad and ad.action else ():
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"


def frame_keys(shapes, frames):
    """Lưới đổi dáng từng khung (mỗi khung một shape key): thẳng giữa hai khung liền nhau; ở chỗ cắt góc và khung cuối thì đứng yên để nhoè chuyển động không quét sang dáng khác."""
    every = set(frames)
    held = {f for f in every if f in CUTS or f + 1 not in every}
    for fc in shapes.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "CONSTANT" if round(k.co.x) in held else "LINEAR"


def key(obj, path, pairs, index=-1, ease="BEZIER"):
    """Khoá một thuộc tính: pairs = [(khung, giá trị)]."""
    for f, v in pairs:
        if index >= 0:
            getattr(obj, path)[index] = v
        else:
            setattr(obj, path, v)
        obj.keyframe_insert(path, index=index, frame=f)
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path == path and index in (-1, fc.array_index):
            for k in fc.keyframe_points:
                k.interpolation = ease


def curves(owner):
    """Nơi ghi đường chuyển động của `owner` (vật hoặc cây node). Blender 4.4+ chỉ chạy action đã gắn khe, nên gắn ngay ở đây."""
    ad = owner.animation_data or owner.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(owner.name)
    if ad.action_slot is None:
        kind = "NODETREE" if isinstance(owner, bpy.types.NodeTree) else "OBJECT"
        ad.action_slot = ad.action.slots.new(kind, owner.name or "node")
    return ad.action.fcurves


CUTS = set()   # khung cuối trước mỗi chỗ cắt cảnh: vật giữ nguyên chỗ, nếu không hiệu ứng nhoè quét qua cú nhảy sang góc sau


def bake(owner, path, mats, frames, *, scale=True):
    """Ghi thẳng cả dãy ma trận thành khoá vị trí, hướng (và cỡ) — nhanh hơn keyframe_insert hàng trăm lần."""
    rows, last = [], None
    for m in mats:
        loc, q, sc = m.decompose()
        if last and q.dot(last) < 0:
            q.negate()
        last = q
        rows.append((*loc, *q, *sc))
    rows, fcs = np.array(rows), curves(owner)
    for name, at, n in (("location", 0, 3), ("rotation_quaternion", 3, 4), ("scale", 7, 3))[:3 if scale else 2]:
        for i in range(n):
            fc = fcs.new(path + name, index=i)
            fc.keyframe_points.add(len(frames))
            co = np.empty(2 * len(frames), np.float32)
            co[0::2], co[1::2] = frames, rows[:, at + i]
            fc.keyframe_points.foreach_set("co", co)
            fc.keyframe_points.foreach_set("interpolation", [0 if f in CUTS else 1 for f in frames])    # 1 = LINEAR, 0 = CONSTANT
            fc.update()


def key_input(mat, socket, pairs):
    p = mat.node_tree.nodes["Principled BSDF"].inputs[socket]
    for f, v in pairs:
        p.default_value = v
        p.keyframe_insert("default_value", frame=f)


def aim(obj, at):
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = (Vector(at) - obj.location).to_track_quat("-Z", "Y")


def area(loc, at, power, color, size=1.0, shape="RECTANGLE", size_y=None):
    li = bpy.data.lights.new("area", "AREA")
    li.energy, li.color, li.shape, li.size, li.size_y = power, color, shape, size, size_y or size
    ob = bpy.data.objects.new("area", li)
    ob.location = loc
    aim(ob, at)
    bpy.context.collection.objects.link(ob)
    return ob


def low_key(at=(0, 0, 0), r=1.0, k=1.0, *, side=-1, warm=WARM, cool=COOL, fill=0.05, top=0.0, card=0.0):
    """Ánh sáng chữ ký: ấm từ một bên phía trước, viền lạnh phía sau bên kia, rất ít sáng bù. r = bán kính vật chính.
    card = tấm hắt lớn dài để kim loại, sơn bóng có vệt phản chiếu thay vì đen kịt."""
    a, e = Vector(at), 60 * r * r * k
    area(a + Vector((side * 2.2, -1.7, 1.5)) * r, a, e, warm, 1.3 * r)
    area(a + Vector((-side * 2.0, 2.0, 1.3)) * r, a, e * 1.1, cool, 0.5 * r, size_y=2.2 * r)
    area(a + Vector((side * 1.6, 2.2, 0.2)) * r, a, e * 0.45, warm, 0.5 * r, size_y=1.8 * r)
    if fill:
        area(a + Vector((-side * 1.5, -3.0, -0.4)) * r, a, e * fill, (0.8, 0.86, 1.0), 3 * r)
    if card:
        area(a + Vector((side * 2.6, -0.4, 0.6)) * r, a, e * card, warm, 1.1 * r, size_y=4.5 * r)
        area(a + Vector((-side * 0.6, -1.4, 3.0)) * r, a, e * card * 0.6, (1.0, 0.9, 0.8), 3.5 * r, size_y=0.9 * r)
    if top:
        area(a + Vector((0, -0.3, 3.0)) * r, a, e * top, warm, 1.0 * r)


def backdrop(at=(0, 2, 0), r=3.0, warm=(0.075, 0.042, 0.022), dark=(0.003, 0.0026, 0.0022)):
    """Nền gần đen có một quầng ấm rất mờ sau vật chính."""
    bpy.ops.mesh.primitive_plane_add(size=r * 6, location=at, rotation=(math.pi / 2, 0, 0))
    ob = bpy.context.object
    m = bpy.data.materials.new("backdrop")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, em, g = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeTexGradient")
    g.gradient_type = "SPHERICAL"
    nt.links.new(_coords(nt, (1 / (r * 1.5),) * 3), g.inputs[0])
    nt.links.new(_ramp(nt, g.outputs["Fac"], [(0.0, dark), (1.0, warm)]), em.inputs[0])
    nt.links.new(em.outputs[0], out.inputs[0])
    ob.data.materials.append(m)
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False
    return ob


def camera(path, look, *, lens=70, fstop=2.0, focus=None, frames=75):
    """path/look: hai điểm (đầu, cuối) — máy trôi chậm, êm ở hai đầu. focus: điểm lấy nét (mặc định = điểm nhìn)."""
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    cd.lens, cd.sensor_fit, cd.sensor_height, cd.clip_start = lens, "VERTICAL", 36, 0.001
    cd.dof.use_dof, cd.dof.aperture_fstop = fstop is not None, fstop or 8
    path = [Vector(p) for p in (path if isinstance(path[0], (tuple, list, Vector)) else (path, path))]
    look = [Vector(p) for p in (look if isinstance(look[0], (tuple, list, Vector)) else (look, look))]
    cam.rotation_mode = "QUATERNION"
    for i in range(0, frames + 5, 5):
        t = min(1.0, i / max(1, frames - 1))
        s = t * 0.72 + (t * t * (3 - 2 * t)) * 0.28                              # gần đều: đoạn nào của clip cũng còn trôi
        pos, at = path[0].lerp(path[-1], s), look[0].lerp(look[-1], s)
        cam.location = pos
        cam.rotation_quaternion = (at - pos).to_track_quat("-Z", "Y")
        cd.dof.focus_distance = ((Vector(focus) if focus else at) - pos).length
        cam.keyframe_insert("location", frame=i)
        cam.keyframe_insert("rotation_quaternion", frame=i)
        cd.dof.keyframe_insert("focus_distance", frame=i)
    return cam


# ---------------------------------------------------------------- hình khối
def mesh_from(name, verts, faces, mat=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    if mat:
        me.materials.append(mat)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def tube(name, pts, radius, mat=None, *, res=6, bevel=8, radii=None):
    """Ống mềm qua các điểm: dây thần kinh, mạch máu, sợi dây."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.use_fill_caps = "3D", radius, bevel, res, True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = radii[i] if radii else 1.0
    sp.use_endpoint_u, sp.order_u = True, min(4, len(pts))
    ob = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(ob)
    if mat:
        cu.materials.append(mat)
    return ob


def ball(loc, r, mat, seg=48):
    """Quả cầu; tạo thẳng bằng bmesh vì bpy.ops cập nhật lại cả cảnh sau mỗi vật (vài trăm vật là mất cả phút)."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(3, seg // 2), radius=r)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(mat)
    ob = bpy.data.objects.new("ball", me)
    ob.location = loc
    bpy.context.collection.objects.link(ob)
    return ob


def dots(name, spots, mat, seg=1):
    """Rất nhiều hạt đứng yên gộp vào MỘT lưới: spots = [(tâm, bán kính)] — thêm từng quả một thì dựng cảnh lâu gấp trăm lần."""
    bm = bmesh.new()
    for at, r in spots:
        bmesh.ops.create_icosphere(bm, subdivisions=seg, radius=r, matrix=Matrix.Translation(Vector(at)))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def rng(seed):
    return random.Random(seed)


def subdivide(ob, levels=2, simple=False):
    m = ob.modifiers.new("sub", "SUBSURF")
    m.levels = m.render_levels = levels
    m.subdivision_type = "SIMPLE" if simple else "CATMULL_CLARK"
    return m


def settle(obs):
    """Làm mịn sẵn một lần lưới của người và quần áo, thay vì để Blender làm mịn lại ở mọi khung.

    Nhoè chuyển động bắt Blender tính lại cả cảnh vài lần mỗi khung, lớp SUBSURF chiếm hơn nửa thời gian đó. Đo 30/12/2026:
    cảnh hai người 3,2 → 1,7 giây/khung. Lưới có shape key (môi, mắt) và lưới có lớp khác xen giữa thì giữ nguyên."""
    done = 0
    for ob in obs:
        if ob.type != "MESH" or ob.data.shape_keys:
            continue
        kinds = [m.type for m in ob.modifiers]
        if "SUBSURF" not in kinds or "ARMATURE" not in kinds:
            continue
        at = kinds.index("SUBSURF")
        if "ARMATURE" not in kinds[:at] or not set(kinds[:at]) <= {"ARMATURE", "CORRECTIVE_SMOOTH"}:
            continue
        if ob.data.users > 1:
            ob.data = ob.data.copy()
        name = ob.modifiers[at].name
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_move_to_index(modifier=name, index=0)
            bpy.ops.object.modifier_apply(modifier=name)
        done += 1
    return done


def displace(ob, scale, strength, *, kind="CLOUDS", depth=4, mid=0.5, coords="LOCAL"):
    t = bpy.data.textures.new(f"{ob.name}_{kind}", kind)
    t.noise_scale = scale
    if hasattr(t, "noise_depth"):
        t.noise_depth = depth
    if ob.type == "CURVE":                                                     # curve không nhận DISPLACE → đổi sang lưới
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.convert(target="MESH")
    m = ob.modifiers.new("disp", "DISPLACE")
    m.texture, m.strength, m.mid_level, m.texture_coords = t, strength, mid, coords
    return m


def bounds(obs):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for ob in obs:
        for c in ob.bound_box:
            w = ob.matrix_world @ Vector(c)
            lo, hi = Vector(map(min, lo, w)), Vector(map(max, hi, w))
    return lo, hi


def normalise(obs, size, center=(0, 0, 0), rot=None):
    """Đưa một nhóm lưới về tâm `center`, cạnh lớn nhất = size (ghi thẳng vào đỉnh để nhiễu bề mặt đúng tỉ lệ)."""
    lo, hi = bounds(obs)
    k = size / max(hi - lo)
    m = Matrix.Translation(center) @ (rot or Matrix.Identity(4)) @ Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)
    for ob in obs:
        ob.data.transform(m @ ob.matrix_world)
        ob.matrix_world = Matrix.Identity(4)
        ob.data.update()
    return k
