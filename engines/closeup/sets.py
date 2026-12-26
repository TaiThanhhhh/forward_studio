"""D-055 — nơi chốn dựng sẵn bằng Blender, dùng lại cho mọi phim. Mỗi nơi: hàm dựng đồ + hàm đèn, sàn ở `z0`, người quay mặt về −y."""
import math

import bpy
import figure as F
import numpy as np
import rig as R
from mathutils import Vector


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


def living_room(z0=0.0, seat=0.365):
    """Phòng khách ban đêm: sofa, thảm, đèn cây, cửa sổ nhìn ra đèn thành phố. `seat` = cao độ mặt ngồi so với sàn."""
    lift = seat - 0.365
    wood = R.solid("wood", (0.10, 0.045, 0.020), rough=0.32, coat=0.3)
    nt = wood.node_tree
    grain = R._noise(nt, R._coords(nt, (1.2, 14, 1)), 3.0, 8, 0.6)
    nt.links.new(R._ramp(nt, grain, [(0.30, (0.045, 0.018, 0.008)), (0.70, (0.16, 0.075, 0.032))]), nt.nodes["Principled BSDF"].inputs["Base Color"])
    box((9, 9, 0.02), (0, 0, z0 - 0.01), wood, 0.001)
    sofa = F.cloth_mat("sofa", (0.115, 0.050, 0.030), 500)
    box((1.70, 0.78, 0.20 + lift), (0.0, 0.10, z0 + 0.265 + lift / 2), sofa, 0.07)                 # đệm ngồi
    box((1.70, 0.24, 0.62), (0.0, 0.46, z0 + 0.52 + lift), sofa, 0.10)                  # lưng tựa
    for sx in (-1, 1):
        box((0.22, 0.86, 0.50 + lift), (sx * 0.92, 0.10, z0 + 0.33 + lift / 2), sofa, 0.09)
        for dy in (-0.22, 0.40):
            box((0.05, 0.05, 0.14), (sx * 0.86, dy, z0 + 0.07), wood, 0.01)
    box((0.42, 0.13, 0.40), (-0.56, 0.24, z0 + 0.56 + lift), F.cloth_mat("cushion", (0.33, 0.16, 0.035), 700), 0.06, rot=0.15)
    rug = F.cloth_mat("rug", (0.20, 0.16, 0.12), 260)
    rn = rug.node_tree
    wv = rn.nodes.new("ShaderNodeTexWave")
    wv.wave_type, wv.bands_direction, wv.inputs["Scale"].default_value, wv.inputs["Distortion"].default_value = "BANDS", "Y", 1.7, 1.2
    rn.links.new(R._coords(rn), wv.inputs["Vector"])
    rn.links.new(R._ramp(rn, wv.outputs["Fac"], [(0.10, (0.085, 0.040, 0.026)), (0.24, (0.25, 0.20, 0.145))]), rn.nodes["Principled BSDF"].inputs["Base Color"])
    R._bump(rn, rn.nodes["Principled BSDF"], R._noise(rn, R._coords(rn), 420, 4, 0.7), 0.8, 0.006)
    box((2.3, 1.7, 0.018), (0.1, -0.55, z0 + 0.009), rug, 0.008)
    wall = R.solid("wall", (0.100, 0.112, 0.128), rough=0.9)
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


    lived_in(z0, lift, wood, frame)


def lived_in(z0, lift, wood, frame):
    """Dấu vết sinh hoạt: chăn vắt sofa, bàn góc có cốc trà bốc khói, sách mở, ảnh treo tường, dây đèn quanh cửa sổ."""
    throw = F.cloth_mat("throw", (0.42, 0.34, 0.24), 320)
    nt = throw.node_tree
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.bands_direction, wv.inputs["Scale"].default_value = "X", 9.0
    nt.links.new(R._coords(nt), wv.inputs["Vector"])
    nt.links.new(R._ramp(nt, wv.outputs["Fac"], [(0.44, (0.46, 0.38, 0.28)), (0.56, (0.30, 0.09, 0.045))]), nt.nodes["Principled BSDF"].inputs["Base Color"])
    n, m, w = 26, 40, 0.44                                                         # chăn: một dải vải phủ qua lưng tựa, có nếp
    prof = [(-0.31, 0.375), (-0.02, 0.378), (0.27, 0.385), (0.325, 0.46), (0.325, 0.70), (0.345, 0.825), (0.46, 0.845), (0.575, 0.825), (0.592, 0.60)]
    vs = []
    for j in range(m):
        u = j / (m - 1) * (len(prof) - 1)
        i = min(int(u), len(prof) - 2)
        y, z = (prof[i][q] + (prof[i + 1][q] - prof[i][q]) * (u - i) for q in (0, 1))
        for k in range(n):
            x = 0.60 + (k / (n - 1) - 0.5) * w + 0.012 * math.sin(j * 0.5)
            fold = 0.006 * math.sin(k * 0.9 + j * 0.12) + 0.004 * math.sin(k * 2.1 - j * 0.2)
            vs.append((x, y - 0.012 + fold * (1 if j > 14 else 0.3), z0 + z + lift + 0.012 + fold * (0.4 if j > 14 else 1)))
    ob = R.mesh_from("throw", vs, [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(m - 1) for k in range(n - 1)], throw)
    ob.modifiers.new("thick", "SOLIDIFY").thickness = 0.007
    R.subdivide(ob, 1)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.21, depth=0.025, location=(-1.33, 0.10, z0 + 0.50), vertices=64)
    bpy.context.object.data.materials.append(wood)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=0.48, location=(-1.33, 0.10, z0 + 0.25))
    bpy.context.object.data.materials.append(wood)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.02, location=(-1.33, 0.10, z0 + 0.02), vertices=48)
    bpy.context.object.data.materials.append(wood)
    cup = R.solid("cup", (0.62, 0.24, 0.10), rough=0.35, coat=0.6)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.040, depth=0.088, location=(-1.27, 0.02, z0 + 0.557), vertices=48)
    bpy.context.object.data.materials.append(cup)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.024, minor_radius=0.006, location=(-1.222, 0.02, z0 + 0.558), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(cup)
    box((0.15, 0.21, 0.028), (-1.40, 0.16, z0 + 0.527), R.solid("novel", (0.05, 0.13, 0.17), rough=0.6), 0.004, rot=0.4)
    for k, (x, z, w, h, col) in enumerate(((0.36, 1.86, 0.42, 0.56, (0.44, 0.22, 0.08)), (0.76, 1.56, 0.26, 0.34, (0.10, 0.22, 0.25)), (-2.35, 1.72, 0.36, 0.48, (0.36, 0.30, 0.20)))):
        box((w, 0.03, h), (x, 2.235, z0 + z), frame, 0.006)
        box((w - 0.05, 0.03, h - 0.05), (x, 2.229, z0 + z), R.solid(f"mat{k}", (0.60, 0.56, 0.48), rough=0.8), 0.002)
        box((w - 0.15, 0.03, h - 0.17), (x, 2.223, z0 + z), R.solid(f"art{k}", col, rough=0.7, noise=0.6, scale=5.0), 0.002)
    bulbs = [((-2.02 + 2.04 * u, 2.16, z0 + 2.62 - 0.10 * math.sin(math.pi * ((u * 3) % 1))), 0.0085) for u in np.linspace(0, 1, 25)]
    R.dots("fairy", bulbs, R.solid("fairy", (1.0, 0.62, 0.26), glow=30))


def living_room_lights(z0=0.0, start=0, total=900):
    soft = (1.0, 0.80, 0.60)
    R.area((-1.7, -1.7, z0 + 1.548), (0, -0.35, z0 + 0.448), 42, soft, 0.9)                    # đèn chính mềm, ấm, từ trước bên phải người ngồi
    R.area((1.6, -0.6, z0 + 1.448), (0.05, -0.30, z0 + 0.548), 26, soft, 0.7)                  # đèn cây hắt sang bên kia
    R.area((-1.2, 1.7, z0 + 1.748), (0, -0.2, z0 + 0.648), 46, R.COOL, 0.5, size_y=1.6)        # ánh đêm từ cửa sổ: viền lạnh
    R.area((1.3, 1.3, z0 + 1.598), (1.6, 2.2, z0 + 0.848), 16, R.WARM, 0.5)                    # quầng ấm trên kệ sách
    R.area((-2.0, 0.6, z0 + 1.948), (-3.0, 0.4, z0 + 0.848), 14, R.WARM, 0.6)                   # tường trái không đen kịt
    R.area((2.2, -0.35, z0 + 2.148), (3.0, -0.35, z0 + 0.948), 12, R.WARM, 0.5)                 # đèn rọi tranh tường phải
    tv = R.area((0.55, -2.6, z0 + 0.95), (0, 0, z0 + 0.60), 20, (0.42, 0.62, 1.0), 1.3, size_y=0.75)   # ánh TV đổi nhịp trước mặt: phòng có sự sống
    for f in range(-9, 300, 9):                                                    # số vòng chẵn trong cả phim: cuối phim nối liền về đầu
        a = math.tau * (f + start) / total
        tv.data.energy = 15 + 9 * math.sin(a * round(total / 103)) + 6 * math.sin(a * round(total / 36) + 1.1)
        tv.data.keyframe_insert("energy", frame=f)
    R.area((0, 1.6, z0 + 2.45), (0.3, 2.3, z0 + 1.3), 16, R.WARM, 1.6, size_y=0.3)              # tường sau ấm lên, tách người khỏi nền
    R.area((0, -1.0, z0 + 2.248), (0, -0.5, z0 + 0.048), 12, (0.9, 0.9, 1.0), 2.2)              # sáng chung rất nhẹ


SETS = {"living_room": (living_room, living_room_lights)}
