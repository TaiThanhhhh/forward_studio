"""D-051 — clip cận cảnh đồ vật và hiện tượng (Blender/Cycles). Chuyển động tính bằng công thức, không mô phỏng ngẫu nhiên."""
import math
import os

import bpy
import rig as R
from mathutils import Matrix, Vector

FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts")


def _box(size, mat, loc=(0, 0, 0), bevel=0.02, seg=4, rot=(0, 0, 0)):
    x, y, z = (s / 2 for s in size)
    v = [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    ob = R.mesh_from("box", v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
    ob.location, ob.rotation_euler = loc, rot
    m = ob.modifiers.new("bevel", "BEVEL")
    m.width, m.segments = bevel, seg
    return ob


def _lathe(prof, mat, n=96, axis="Z", loc=(0, 0, 0)):
    v = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for r, z in prof for k in range(n)]
    f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(prof) - 1) for k in range(n)]
    ob = R.mesh_from("lathe", v, f, mat)
    ob.data.transform({"X": Matrix.Rotation(math.pi / 2, 4, "Y"), "Y": Matrix.Rotation(-math.pi / 2, 4, "X"), "Z": Matrix.Identity(4)}[axis])
    ob.location = loc
    return ob


def _text(s, size, mat, loc, rot=(math.pi / 2, 0, 0), extrude=0.0):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = s, size, "CENTER", "CENTER", extrude
    bold = [f for f in sorted(os.listdir(FONT)) if f.lower().endswith((".ttf", ".otf")) and "bold" in f.lower()] if os.path.isdir(FONT) else []
    if bold:
        cu.font = bpy.data.fonts.load(os.path.join(FONT, bold[0]))
    ob = bpy.data.objects.new("t", cu)
    ob.location, ob.rotation_euler = loc, rot
    cu.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    return ob


def _wood(name="wood", dark=(0.16, 0.065, 0.025), light=(0.46, 0.23, 0.10), axis=(1, 0.05, 1), rough=0.42, coat=0.3):
    m = R.flesh(name, dark, light, scale=9, bump=0.18, dist=0.002, sss=0.0, wet=coat, rough=rough)
    m.node_tree.nodes["Mapping"].inputs["Scale"].default_value = axis
    return m


def _table(z=0.0, size=6):
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z))
    bpy.context.object.data.materials.append(_wood("table", (0.05, 0.018, 0.008), (0.17, 0.07, 0.03), axis=(0.6, 9, 1), rough=0.3, coat=0.5))


# ------------------------------------------------------------------ búa và lông vũ
def _hammer():
    steel = R.solid("steel", (0.46, 0.45, 0.44), rough=0.34, metal=1.0, noise=0.16, scale=60)
    root = bpy.data.objects.new("hammer", None)
    bpy.context.collection.objects.link(root)
    parts = [_lathe([(0, -0.62), (0.21, -0.62), (0.235, -0.59), (0.235, -0.44), (0.20, -0.40), (0.15, -0.34), (0.14, -0.20)], steel, axis="X"),
             _box((0.42, 0.27, 0.30), steel, bevel=0.035)]
    for s in (-1, 1):                                                             # càng nhổ đinh cong
        cl = R.tube(f"claw{s}", [(0.16, s * 0.05, 0.02), (0.38, s * 0.075, 0.04), (0.58, s * 0.10, -0.04), (0.74, s * 0.125, -0.20)], 0.075, steel,
                    radii=[1.5, 1.25, 0.9, 0.35])
        parts.append(cl)
    h = _lathe([(0.0, -2.3), (0.13, -2.3), (0.155, -2.2), (0.14, -1.6), (0.105, -0.9), (0.10, -0.3), (0.115, 0.17), (0.0, 0.17)], _wood(axis=(1, 1, 0.08)))
    h.scale = (0.8, 1.15, 1)
    for p in [*parts, h]:
        p.parent = root
    return root


def _feather(n=150, length=2.3):
    root = bpy.data.objects.new("feather", None)
    bpy.context.collection.objects.link(root)
    white = R.flesh("barb", (0.62, 0.56, 0.48), (0.93, 0.89, 0.82), scale=20, bump=0.05, sss=0.5, sss_scale=0.05, wet=0.0, rough=0.55, radius=(1, 0.8, 0.6))
    quill = R.flesh("quill", (0.70, 0.58, 0.42), (0.90, 0.82, 0.68), scale=10, bump=0.05, sss=0.4, wet=0.4, rough=0.35)
    spine = [Vector((length * (t / 12 - 0.5), 0.0, 0.16 * math.sin(math.pi * t / 12))) for t in range(13)]
    R.tube("rachis", spine, 0.022, quill, radii=[1.3 - 1.1 * t / 12 for t in range(13)]).parent = root
    rnd = R.rng(12)
    for i in range(n):
        u = 0.10 + 0.88 * i / (n - 1)
        k = u * 12
        a = spine[int(k)].lerp(spine[min(12, int(k) + 1)], k % 1)
        w = 0.44 * (math.sin(math.pi * min(1, (u - 0.06) / 0.94) ** 0.72) ** 0.75) + 0.02
        for s in (-1, 1):
            if rnd.random() < 0.02:                                             # vài chỗ tách sợi như lông thật
                continue
            q, j = w * rnd.uniform(0.93, 1.03) * (1.0 if s > 0 else 0.72), rnd.uniform(-0.012, 0.012)
            pts = [a, a + Vector((0.13 * q + j, s * 0.42 * q, 0.03 * q)), a + Vector((0.42 * q + j, s * 0.80 * q, 0.0)), a + Vector((0.80 * q + j, s * 1.02 * q, -0.10 * q))]
            t = R.tube(f"b{i}{s}", pts, 0.0082, white, res=4, bevel=2, radii=[1.0, 0.95, 0.75, 0.15])
            t.parent = root
    for i in range(26):                                                          # lông tơ ở gốc
        a, s = spine[0].lerp(spine[2], rnd.random()), rnd.choice((-1, 1))
        d = Vector((rnd.uniform(0, 0.22), s * rnd.uniform(0.10, 0.26), rnd.uniform(-0.1, 0.1)))
        R.tube(f"down{i}", [a, a + d * 0.5 + Vector((0, 0, 0.05)), a + d], 0.0035, white, res=4, bevel=1, radii=[1, 0.8, 0.2]).parent = root
    return root


def _motes(n, box, frames, r=0.006, color=(1, 0.8, 0.55), glow=1.6, drift=(0, 0, 0.12), seed=2):
    m, rnd = R.solid("mote", color, glow=glow), R.rng(seed)
    for _i in range(n):
        p = Vector([rnd.uniform(-b, b) for b in box])
        ob = R.ball(p, r * rnd.uniform(0.4, 1.2), m, seg=8)
        for f in (0, frames):
            ob.location = p + Vector(drift) * (f / 30) * rnd.uniform(0.4, 1.4)
            ob.keyframe_insert("location", frame=f)
        R.linear(ob)


def hammer_steel(frames):
    """Búa thật rơi chậm trước nền tối: thép xước, cán gỗ."""
    h = _hammer()
    h.rotation_euler = (0.25, 0.5, 0.35)
    R.key(h, "rotation_euler", [(0, 0.42), (frames, 0.72)], index=1, ease="LINEAR")
    R.key(h, "location", [(0, 0.28), (frames, 0.02)], index=2, ease="LINEAR")
    R.low_key((0, 0, 0), 1.0, 0.9, side=-1, card=0.9)
    _motes(45, (1.6, 1.2, 2.2), frames)
    R.backdrop((0, 4, 0), 2.4)
    R.camera([(-0.9, -4.6, 0.8), (-0.6, -4.1, 0.65)], [(0.0, 0, -0.42), (0.0, 0, -0.34)], lens=50, fstop=0.8, focus=(0, -0.25, 0), frames=frames)


def feather_soft(frames):
    """Lông vũ ngược sáng chao trong không khí, thấy từng sợi."""
    h = _feather()
    for f in range(0, frames + 1, 3):
        t = f / 30
        h.rotation_euler = (0.55 + 0.20 * math.sin(t * 2.1), -0.42 + 0.16 * math.sin(t * 1.7 + 1), 0.28 + 0.10 * math.sin(t * 1.3))
        h.location = (0.10 * math.sin(t * 1.9), 0, 0.10 - 0.09 * t)
        h.keyframe_insert("rotation_euler", frame=f)
        h.keyframe_insert("location", frame=f)
    R.low_key((0, 0, 0), 1.0, 1.35, side=-1, fill=0.03)
    _motes(60, (1.6, 1.4, 2.0), frames)
    R.backdrop((0, 4, 0), 2.4)
    R.camera([(-0.55, -3.2, 0.9), (-0.25, -2.9, 0.75)], [(0.0, 0, 0.05), (0.0, 0, 0.0)], lens=50, fstop=0.7, frames=frames)


def moon_dust(frames):
    """Búa và lông vũ chạm bụi Mặt Trăng cùng lúc; hạt bụi bay theo cung, không có khí nên không cuộn."""
    from mathutils import noise
    n, size, v = 180, 7.0, []
    pits = [(-0.44, 0.0, 0.55, 0.16), (1.0, 0.5, 0.42, 0.10), (2.0, 2.3, 0.7, 0.16), (-2.1, 1.7, 0.55, 0.13), (0.3, 3.2, 0.9, 0.2)]
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - 0.5) * size, (j / n - 0.4) * size
            z = 0.10 * noise.noise(Vector((x, y, 1)) * 0.7) + 0.05 * noise.noise(Vector((x, y, 4)) * 3) + 0.022 * noise.noise(Vector((x, y, 7)) * 14)
            for a, b, r, d in pits[2:]:
                q = math.hypot(x - a, y - b) / r
                z += d * (0.45 * math.exp(-((q - 1.05) / 0.22) ** 2) - max(0.0, 1 - q * q))
            v.append((x, y, z))
    g = R.mesh_from("moon", v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)],
                    R.flesh("dust", (0.09, 0.088, 0.085), (0.24, 0.232, 0.22), scale=30, bump=0.7, dist=0.012, sss=0.0, wet=0.0, rough=1.0))
    g.location.z = -0.02
    hit = int(frames * 0.30)
    ham, fea = _hammer(), _feather(n=90, length=1.5)
    ham.scale, fea.scale, fea.rotation_euler, ham.rotation_euler = (0.27,) * 3, (0.42,) * 3, (0.30, 0.10, 0.45), (1.35, 0.1, 0.55)
    for ob, x, y, z0 in ((ham, -0.36, 0.0, 0.09), (fea, 0.36, 0.0, 0.07)):
        for f in range(0, hit + 1):                                              # g Mặt Trăng, tỉ lệ cảnh
            t = (hit - f) / 30
            ob.location = (x, y, z0 + 1.35 * t + 0.81 * t * 0.5 * (2 * hit / 30 - t))
            ob.keyframe_insert("location", frame=f)
        R.linear(ob)
    rnd, m = R.rng(8), R.solid("grain", (0.20, 0.195, 0.185), rough=1.0)
    for i in range(260):
        big = i < 190
        a, sp, el = rnd.random() * 6.283, rnd.uniform(0.35, 1.25) * (1 if big else 0.35), rnd.uniform(0.5, 1.25)
        x, y = (-0.36, 0.0) if big else (0.36, 0.0)
        ob = R.ball((x, y, -0.3), rnd.uniform(0.005, 0.017), m, seg=6)
        rx = rnd.uniform(0.05, 0.28)
        for f in range(hit, frames + 1, 4):
            t = (f - hit) / 30
            z = sp * math.sin(el) * t - 0.81 * t * t
            ob.location = (x + math.cos(a) * (rx + sp * math.cos(el) * t), y + math.sin(a) * (rx + sp * math.cos(el) * t), max(-0.02, z))
            ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("location", frame=0)
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy, sun.angle, sun.color = 4.2, 0.004, (1.0, 0.95, 0.88)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(62), 0, math.radians(-58))
    bpy.context.collection.objects.link(so)
    R.area((2.5, 2.5, 1.2), (0, 0, 0), 14, R.COOL, 1.5)
    R.camera([(-0.25, -3.9, 1.05), (-0.12, -3.4, 0.78)], [(0.02, 0, 0.26), (0.02, 0, 0.05)], lens=56, fstop=1.6, focus=(0, 0, 0.1), frames=frames)


# ------------------------------------------------------------------ đồng hồ, cân, lịch
def _dial(frames, label, ticks, start, end, *, unit="", ease=(0.1, 0.75), red=None):
    face, ink = R.solid("face", (0.80, 0.74, 0.62), rough=0.5), R.solid("ink", (0.02, 0.018, 0.016), rough=0.6)
    brass = R.solid("brass", (0.60, 0.36, 0.13), rough=0.24, metal=1.0, noise=0.06, scale=30)
    _lathe([(0.0, 0.04), (1.0, 0.04), (1.0, 0.0), (1.12, -0.05), (1.17, -0.16), (1.12, -0.26), (1.02, -0.22), (0.99, -0.12)], brass, axis="Y", loc=(0, 0, 0))
    _lathe([(0.0, 0.0), (1.0, 0.0)], face, axis="Y")
    ang = lambda u: math.radians(225 - 270 * u)  # noqa: E731
    big = len(ticks) - 1
    for i in range(big * 5 + 1):
        u, major = i / (big * 5), i % 5 == 0
        r0, m = (0.76 if major else 0.83), (R.solid("redzone", (0.62, 0.03, 0.015), rough=0.5) if red and red[0] <= u <= red[1] else ink)
        d = Vector((math.cos(ang(u)), 0, math.sin(ang(u))))
        c = d * ((r0 + 0.92) / 2)
        _box((0.92 - r0, 0.008, 0.026 if major else 0.012), m, (c.x, -0.012, c.z), 0.002, 1, (0, -ang(u), 0))
        if major:
            p = d * 0.60
            _text(str(ticks[i // 5]), 0.17, ink, (p.x, -0.012, p.z))
    _text(label, 0.10, ink, (0, -0.012, 0.30))
    if unit:
        _text(unit, 0.10, ink, (0, -0.012, -0.66))
    piv = bpy.data.objects.new("piv", None)
    bpy.context.collection.objects.link(piv)
    nd = R.mesh_from("needle", [(-0.22, -0.05, -0.030), (0.80, -0.05, -0.004), (0.80, -0.05, 0.004), (-0.22, -0.05, 0.030)], [(0, 1, 2, 3)], R.solid("needle", (0.55, 0.02, 0.012), rough=0.35, coat=0.6))
    nd.modifiers.new("s", "SOLIDIFY").thickness = 0.018
    nd.parent = piv
    _lathe([(0.0, -0.10), (0.05, -0.10), (0.075, -0.08), (0.08, -0.03)], brass, axis="Y")
    for f in range(frames + 1):
        t = min(1, max(0, (f / frames - ease[0]) / (ease[1] - ease[0])))
        u = start + (end - start) * (1 - math.exp(-6.5 * t) * math.cos(4.5 * t)) if t > 0 else start  # vọt quá chỉ 2,5 %: kim không được chỉ sai số đang đọc
        piv.rotation_euler = (0, -ang(min(1.02, max(-0.02, u))), 0)
        piv.keyframe_insert("rotation_euler", frame=f)
    glass = R.solid("glass", (1, 1, 1), rough=0.02, trans=1.0, ior=1.2)
    _lathe([(0.0, -0.20), (0.55, -0.185), (1.0, -0.14)], glass, axis="Y").visible_shadow = False
    R.low_key((0, 0, 0), 1.1, 0.55, side=-1, card=0.35)
    R.backdrop((0, 3, 0), 2.6)
    R.camera([(-1.1, -4.6, 0.6), (-0.7, -4.1, 0.4)], [(0, 0, -0.10), (0, 0, -0.06)], lens=48, fstop=0.9, focus=(0, -0.05, 0.1), frames=frames)


def gauge_vacuum(frames):
    """Đồng hồ áp suất tụt về 0: không khí bị hút ra."""
    _dial(frames, "AIR PRESSURE", [0, 20, 40, 60, 80, 100], 0.97, 0.0, unit="%")


def scale_steady(frames):
    """Kim cân đứng nguyên: cân nặng không đổi."""
    _dial(frames, "WEIGHT", [0, 50, 100, 150, 200, 250], 0.62, 0.66, unit="lb", ease=(0.0, 0.9))


def speed_climb(frames):
    """Kim tốc độ leo tiếp."""
    _dial(frames, "MPH", [0, 60, 120, 180, 240, 300], 0.40, 0.60, ease=(0.08, 0.8), red=(0.8, 1.0))


def _calendar(frames, first, last, start=9, step=11, turn=20):
    """Lịch bloc: vài tờ cuối lật chậm đủ để đọc rồi dừng ở ngày cần nói."""
    paper, red, ink = R.solid("paper", (0.82, 0.77, 0.67), rough=0.8, noise=0.05, scale=80), R.solid("red", (0.50, 0.03, 0.02), rough=0.5), R.solid("ink", (0.03, 0.025, 0.02), rough=0.7)
    _box((1.5, 0.16, 1.7), paper, (0, 0.09, 0), 0.015)
    _box((1.54, 0.20, 0.30), red, (0, 0.08, 0.92), 0.02)
    _text("DAY", 0.19, paper, (0, -0.03, 0.915))
    for x in (-0.42, 0.42):
        R.tube(f"ring{x}", [(x, 0.10, 0.98), (x, -0.06, 1.02), (x, -0.06, 1.16), (x, 0.10, 1.16)], 0.022, R.solid("chrome", (0.7, 0.7, 0.7), rough=0.15, metal=1))
    bpy.context.scene.render.use_motion_blur = True
    seq = list(range(first, last + 1))
    for i, d in enumerate(seq):
        t = _text(str(d), 0.98 if d < 100 else 0.72, ink, (0, -0.004, -0.02))
        page = bpy.data.objects.new(f"page{i}", None)
        page.location = (0, 0.0 - 0.0022 * (len(seq) - i), 0.76)
        bpy.context.collection.objects.link(page)
        sheet = _box((1.46, 0.002, 1.56), paper, (0, 0, 0), 0.0005, 1)
        sheet.location = (0, 0, -0.79)
        t.location = (0, -0.0028, -0.79)
        sheet.parent = t.parent = page
        if i < len(seq) - 1:
            f0 = start + i * step
            R.key(page, "rotation_euler", [(f0, 0.0), (f0 + turn, -6.1)], index=0)                 # lật qua gáy rồi khuất hẳn sau tập lịch
            R.key(page, "location", [(f0 + turn, page.location.z), (f0 + turn + 1, 40)], index=2, ease="CONSTANT")
    R.low_key((0, 0, 0.1), 1.1, 0.8, side=-1)
    _table(-0.86)
    R.backdrop((0, 3, 0), 2.6)
    R.camera([(-1.3, -5.2, 0.9), (-0.85, -4.7, 0.62)], [(0, 0, 0.02), (0, 0, 0.0)], lens=48, fstop=1.0, focus=(0, -0.02, 0), frames=frames)


def calendar_21(frames):
    """Lịch lật tới ngày 21."""
    _calendar(frames, 19, 21)


def calendar_66(frames):
    """Lịch lật tới ngày 66."""
    _calendar(frames, 64, 66)


def coffee_pour(frames):
    """Cà phê buổi sáng rót vào cốc sứ, mặt nước dâng và gợn, hơi nóng bay."""
    por = R.flesh("cup", (0.80, 0.755, 0.69), (0.87, 0.83, 0.765), scale=3, bump=0.03, sss=0.2, wet=0.9, rough=0.22)
    _lathe([(0.0, 0.0), (0.44, 0.0), (0.50, 0.05), (0.60, 0.5), (0.64, 1.05), (0.625, 1.08), (0.60, 1.05), (0.56, 0.5), (0.46, 0.10), (0.0, 0.08)], por)
    R.tube("handle", [(0.60, 0, 0.84), (0.92, 0, 0.88), (0.98, 0, 0.52), (0.80, 0, 0.27), (0.57, 0, 0.30)], 0.062, por)
    cof = R.solid("coffee", (0.050, 0.016, 0.006), rough=0.05, coat=1.0)
    n, rad = 90, 40
    v = [(0, 0, 0)] + [(0.565 * i / rad * math.cos(2 * math.pi * k / n), 0.565 * i / rad * math.sin(2 * math.pi * k / n), 0) for i in range(1, rad + 1) for k in range(n)]
    f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)] + [(1 + i * n + k, 1 + (i + 1) * n + k, 1 + (i + 1) * n + (k + 1) % n, 1 + i * n + (k + 1) % n) for i in range(rad - 1) for k in range(n)]
    s = R.mesh_from("surface", v, f, cof)
    w = s.modifiers.new("w", "WAVE")
    w.height, w.width, w.narrowness, w.speed, w.start_position_x, w.start_position_y, w.time_offset, w.falloff_radius = 0.018, 0.10, 14, 0.035, -0.10, 0.02, -60, 0.6
    R.key(s, "location", [(0, 0.52), (frames, 0.90)], index=2, ease="LINEAR")
    st = R.tube("stream", [(-0.10 - 0.62 * (k / 9) ** 1.7, 0.02, 0.45 + 2.2 * (k / 9)) for k in range(10)], 0.052, R.solid("stream", (0.09, 0.028, 0.009), rough=0.04, trans=0.35, ior=1.33, coat=1), radii=[0.62 + 0.05 * k for k in range(10)])
    R.displace(st, 0.16, 0.035)
    steam = bpy.data.materials.new("steam")
    steam.use_nodes = True
    nt = steam.node_tree
    nt.nodes.clear()
    out, vol = nt.nodes.new("ShaderNodeOutputMaterial"), nt.nodes.new("ShaderNodeVolumePrincipled")
    mp = R._coords(nt, (2.2, 2.2, 0.9))
    mover = nt.nodes["Mapping"].inputs["Location"]
    for fr, z in ((0, 0.0), (frames, -1.6)):
        mover.default_value = (0, 0, z)
        mover.keyframe_insert("default_value", frame=fr)
    R.linear(nt)
    dens = R._ramp(nt, R._noise(nt, mp, 2.4, 5, 0.6), [(0.50, (0, 0, 0)), (0.80, (0.9, 0.9, 0.9))])
    nt.links.new(dens, vol.inputs["Density"])
    vol.inputs["Color"].default_value = (0.95, 0.9, 0.85, 1)
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.42, depth=1.5, location=(0.12, 0.05, 1.85))
    bpy.context.object.data.materials.append(steam)
    _table(0)
    R.low_key((0, 0, 0.7), 1.0, 0.9, side=-1)
    R.backdrop((0, 3, 1), 2.4)
    R.camera([(-1.1, -3.0, 2.25), (-0.75, -2.7, 2.0)], [(0, 0, 0.80), (0, 0, 0.84)], lens=48, fstop=1.0, focus=(0, -0.3, 0.95), frames=frames)


# ------------------------------------------------------------------ xe, tạ, gió
def brake_light(frames):
    """Đèn phanh bật đỏ rực trong mưa đêm, giọt nước đọng trên vỏ đèn."""
    paint = R.solid("paint", (0.020, 0.024, 0.034), rough=0.22, metal=0.6, coat=1.0)
    _box((4.2, 0.6, 2.6), paint, (0, 0.38, 0), 0.12, 6)
    lens = R.solid("lens", (0.40, 0.004, 0.004), rough=0.10, trans=0.35, coat=1.0)
    _box((1.75, 0.16, 0.62), lens, (0.1, 0.06, 0.12), 0.09, 6)
    hot = R.solid("led", (1.0, 0.012, 0.004), glow=0.3)
    on = int(frames * 0.22)
    R.key_input(hot, "Emission Strength", [(0, 0.3), (on, 0.3), (on + 3, 5.5), (frames, 4.8)])
    for i in range(9):
        for j in range(3):
            b = R.ball((-0.62 + 0.18 * i, -0.012, -0.06 + 0.18 * j), 0.052, hot, seg=20)
            b.scale = (1, 0.35, 1)
    li = bpy.data.lights.new("spill", "AREA")
    li.color, li.size, li.size_y, li.shape = (1.0, 0.05, 0.02), 1.7, 0.5, "RECTANGLE"
    for f, e in ((0, 0.0), (on, 0.0), (on + 3, 26.0), (frames, 23.0)):
        li.energy = e
        li.keyframe_insert("energy", frame=f)
    lo = bpy.data.objects.new("spill", li)
    lo.location = (0.1, -0.25, 0.12)
    lo.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.collection.objects.link(lo)
    water, rnd = R.solid("water", (1, 1, 1), rough=0.02, trans=1.0, ior=1.33), R.rng(31)
    for i in range(230):
        x, z, r = rnd.uniform(-1.3, 1.35), rnd.uniform(-1.0, 1.15), rnd.uniform(0.008, 0.030)
        on_lens = abs(x - 0.1) < 0.80 and abs(z - 0.12) < 0.27
        d = R.ball((x, -0.02 if on_lens else 0.08, z), r, water, seg=14)
        d.scale = (1, 0.55, 1.15)
        if i % 17 == 0:
            R.key(d, "location", [(rnd.randrange(0, 30), z), (frames + 10, z - rnd.uniform(0.4, 0.9))], index=2)
    R.low_key((0, 0, 0.1), 1.3, 0.5, side=-1, cool=(0.35, 0.5, 1.0), card=0.5)
    R.camera([(-1.7, -4.3, 0.9), (-1.1, -3.8, 0.6)], [(0.05, 0, 0.12), (0.08, 0, 0.12)], lens=46, fstop=0.9, focus=(0, -0.02, 0.12), frames=frames)


def barbell_load(frames):
    """Bánh tạ trượt vào đòn, bụi phấn rung ra."""
    iron = R.solid("iron", (0.035, 0.036, 0.040), rough=0.55, metal=0.5, noise=0.5, scale=40)
    steel = R.solid("bar", (0.55, 0.54, 0.52), rough=0.24, metal=1.0, noise=0.05, scale=120)
    _lathe([(0.0, -3.0), (0.125, -3.0), (0.125, 0.35), (0.19, 0.36), (0.19, 0.50), (0.06, 0.50), (0.06, 3.0)], steel, axis="X", loc=(0.4, 0, 0))
    prof = [(0.135, -0.09), (0.30, -0.09), (0.32, -0.05), (0.86, -0.05), (0.90, -0.10), (1.05, -0.10), (1.08, -0.07), (1.08, 0.07), (1.05, 0.10), (0.90, 0.10), (0.86, 0.05), (0.32, 0.05), (0.30, 0.09), (0.135, 0.09), (0.135, -0.09)]
    white = R.solid("num", (0.62, 0.58, 0.50), rough=0.7)
    for i, x in enumerate((0.60, 0.38)):
        p = _lathe(prof, iron, axis="X", loc=(x, 0, 0))
        t = _text("45", 0.30, white, (-0.052, 0.0, 0.58), rot=(math.pi / 2, 0, -math.pi / 2), extrude=0.008)
        t.parent = p
        if i:
            R.key(p, "location", [(0, -1.4), (int(frames * 0.45), x), (frames, x)], index=0)
            R.key(p, "rotation_euler", [(0, -0.5), (int(frames * 0.45), 0.0), (int(frames * 0.6), 0.02), (frames, 0.0)], index=0)
    R.low_key((0.2, 0, 0), 1.2, 1.7, side=-1, card=1.2)
    _motes(50, (1.4, 1.0, 1.4), frames, r=0.007, color=(1, 0.93, 0.85), glow=0.8, drift=(0, 0, -0.15))
    R.backdrop((0.5, 3.5, 0), 2.6)
    R.camera([(-3.7, -2.9, 0.95), (-3.2, -2.6, 0.7)], [(0.15, 0, 0.0), (0.2, 0, 0.05)], lens=46, fstop=1.0, focus=(0.3, -0.4, 0.3), frames=frames)


def iron_ball(frames):
    """Quả tạ sắt thô, phấn bám, xoay chậm."""
    b = R.ball((0, 0, 0), 1.0, R.flesh("cast", (0.022, 0.021, 0.021), (0.12, 0.115, 0.11), scale=5, bump=0.6, dist=0.02, sss=0.0, wet=0.05, rough=0.55), 96)
    b.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.75
    R.displace(b, 0.22, 0.018)
    R.key(b, "rotation_euler", [(0, -0.55), (frames, 0.15)], index=2, ease="LINEAR")
    _text("16 LB", 0.26, R.solid("paint", (0.58, 0.52, 0.42), rough=0.8), (0, -1.0, 0.1), extrude=0.012).parent = b
    R.low_key((0, 0, 0), 1.2, 1.5, side=-1, card=0.8)
    _motes(70, (1.7, 1.2, 1.8), frames, r=0.008, color=(1, 0.93, 0.85), glow=0.9, drift=(0.05, 0, -0.10))
    R.backdrop((0, 4, 0), 2.6)
    R.camera([(-1.0, -5.4, 0.9), (-0.6, -4.9, 0.6)], [(0, 0, -0.05), (0, 0, -0.05)], lens=48, fstop=0.9, focus=(0, -0.95, 0.1), frames=frames)


def _air(frames, half, *, wake=1.0, n=23, up=False):
    """Khói gió chạy quanh một vật: dòng thế quanh trụ bán kính `half`, sau lưng xoáy với độ rộng `wake`.
    up = gió đi từ dưới lên (vật đang rơi); mặc định từ trái sang phải."""
    from mathutils import noise
    m = R.pulse_emission("smoke", (0.30, 0.36, 0.46), (0.42, 0.66, 1.0), axis="Z" if up else "X", length=2.6, period=30, width=0.45, idle=0.04, peak=0.55, frames=frames, soft=True, sss=0.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.42
    rnd = R.rng(17)
    for layer in (-0.55, 0.0, 0.5):
        for i in range(n):
            y0 = (i - (n - 1) / 2) * 0.125 + rnd.uniform(-0.03, 0.03)
            if abs(y0) < 0.05:                                                   # dòng ngay giữa sẽ kẹt ở điểm dừng trước mũi vật
                continue
            pts, x, y = [], -3.2, y0
            for _k in range(84):
                r2 = max(half * half * 1.02, x * x + y * y)
                q = half * half / (r2 * r2)
                vx, vy = 1 - q * (x * x - y * y), -q * 2 * x * y
                if x > half * 0.35:
                    core = math.exp(-(y0 / (half * wake * 1.05)) ** 2)            # đường sát thân rời ra, cuộn trong vệt gió
                    s = min(1, (x - half * 0.35) / 1.2) * core
                    y += 0.17 * s * wake * noise.noise(Vector((x * 1.6, y0 * 6, layer * 3 + 9))) * 1.7
                    vy *= 1 - s
                pts.append((x, y, layer + 0.10 * noise.noise(Vector((x * 0.8, y0 * 3, layer))) * max(0, x + 0.5)))
                x, y = x + 0.105 * max(0.35, vx), y + 0.105 * vy
            R.tube(f"s{layer}{i}", [(p[1], p[2] * 0.55, p[0]) if up else (p[0], p[2] * 0.55, p[1]) for p in pts[::2]], 0.0045 if layer else 0.0062, m, res=5, bevel=2)
    R.low_key((0, 0, 0), 1.2, 0.9, side=-1)
    R.backdrop((0.4, 4, 0), 3.0, warm=(0.030, 0.034, 0.046))
    look = [(0, 0, 0.18), (0, 0, 0.28)] if up else [(0.35, 0, 0), (0.55, 0, 0)]
    R.camera([(-0.9, -5.0, 0.9), (-0.5, -4.6, 0.6)] if up else [(-0.35, -5.4, 0.7), (0.15, -4.9, 0.5)], look, lens=60 if up else 40, fstop=1.0,
             focus=(0, -0.2, 0), frames=frames)


def air_hammer(frames):
    """Búa chẻ gió đi xuống: gió khép lại ngay sau cán."""
    h = _hammer()
    h.scale, h.location = (0.52,) * 3, (0.0, 0.0, 0.0)
    R.key(h, "rotation_euler", [(0, -0.2), (frames, 0.35)], index=2, ease="LINEAR")
    h.rotation_euler[0] = math.pi                                                # đầu búa đi trước, cán dựng lên trên
    _air(frames, 0.34, wake=0.45, up=True)


def air_feather(frames):
    """Lông vũ nằm ngang chắn gió: gió dội lại, vệt xoáy rộng giữ nó lơ lửng."""
    h = _feather()
    h.scale = (0.66,) * 3
    for f in range(0, frames + 1, 3):
        t = f / 30
        h.rotation_euler = (0.42 + 0.12 * math.sin(t * 3.1), 0.16 * math.sin(t * 2.3), 0.22)
        h.location = (0.05 * math.sin(t * 2.3), 0, 0.03 * math.sin(t * 3.7))
        h.keyframe_insert("rotation_euler", frame=f)
        h.keyframe_insert("location", frame=f)
    _air(frames, 0.60, wake=1.6, up=True)


def book_paper(frames):
    """Tờ giấy nằm trên quyển sách, cả hai rơi cùng nhau."""
    cover = R.solid("cover", (0.20, 0.035, 0.022), rough=0.5, noise=0.35, scale=60)
    pages, sheet = R.solid("pages", (0.74, 0.67, 0.54), rough=0.85, noise=0.4, scale=90), R.solid("sheet", (0.88, 0.85, 0.78), rough=0.75)
    root = bpy.data.objects.new("pair", None)
    bpy.context.collection.objects.link(root)
    for k, (z, m, dx) in enumerate(((0.0, pages, 0.0), (0.155, cover, 0.05), (-0.155, cover, 0.05))):
        _box((1.5 + dx, 2.0 + dx, 0.28 if not k else 0.035), m, (dx / 2, 0, z), 0.012).parent = root
    _box((0.05, 2.05, 0.345), cover, (-0.765, 0, 0), 0.02).parent = root
    n = 40
    v = [((i / n - 0.5) * 1.22, (j / n - 0.5) * 1.68, 0.178 + 0.05 * (max(0, i / n - 0.72) / 0.28) ** 2 * (j / n) + 0.035 * (max(0, 0.2 - j / n) / 0.2) ** 2)
         for j in range(n + 1) for i in range(n + 1)]
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    R.mesh_from("paper", v, f, sheet).parent = root
    ink = R.solid("ink", (0.10, 0.09, 0.085), rough=0.8)
    for k in range(13):
        w = 0.92 if k % 5 != 4 else 0.5
        _box((w, 0.014, 0.0012), ink, (-0.46 + w / 2 - 0.02, 0.62 - k * 0.1, 0.1805), 0.0002, 1).parent = root
    R.key(root, "rotation_euler", [(0, -0.10), (frames, 0.10)], index=1, ease="LINEAR")
    root.rotation_euler = (0.30, -0.10, -0.42)
    R.key(root, "location", [(0, 0.34), (frames, -0.10)], index=2, ease="LINEAR")
    _motes(80, (1.8, 1.4, 2.4), frames, drift=(0, 0, 1.0))
    R.low_key((0, 0, 0), 1.2, 0.8, side=-1, card=0.3)
    R.backdrop((0, 4.5, 0), 2.6)
    R.camera([(-1.1, -5.0, 2.5), (-0.7, -4.5, 2.2)], [(0, 0, 0.05), (0, 0, 0.0)], lens=48, fstop=0.9, focus=(0, -0.5, 0.1), frames=frames)


def weight_dial(frames):
    """Kim cân vọt lên: vật nặng."""
    _dial(frames, "WEIGHT", [0, 5, 10, 15, 20, 25], 0.0, 0.80, unit="lb", ease=(0.06, 0.7))


def air_wide(frames):
    """Gió đập vào vật cản to: vệt xoáy rộng phía sau kéo ngược lại."""
    b = R.ball((0, 0, 0), 0.62, R.solid("body", (0.30, 0.15, 0.08), rough=0.5, coat=0.3), 64)
    b.scale = (0.55, 1, 1)
    _air(frames, 0.62, wake=1.5)


def air_slim(frames):
    """Gió trượt qua vật thon: vệt phía sau hẹp."""
    b = R.ball((0, 0, 0), 0.34, R.solid("body", (0.30, 0.15, 0.08), rough=0.5, coat=0.3), 64)
    b.scale = (2.3, 1, 1)
    _air(frames, 0.34, wake=0.35)


CLIPS = {f.__name__: f for f in (
    hammer_steel, feather_soft, moon_dust, air_hammer, air_feather, book_paper, weight_dial, gauge_vacuum, scale_steady, speed_climb, calendar_21, calendar_66, coffee_pour,
    brake_light, barbell_load, iron_ball, air_wide, air_slim)}
