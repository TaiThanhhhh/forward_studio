"""Shared helpers, cast, balls, airflow ribbons, and bespoke props for golf (D-057)."""
import math

import bpy
import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

FPS = 30.0
G_EARTH = 9.81
G_MOON = 1.62

# Consistent character sizes passed to BOTH moves.* and S.person(..., size=...)
MAYA_SZ = 0.94
WALT_SZ = 0.98
SCOT_SZ = 0.99
CADDIE_SZ = 0.72
SMITH_SZ = 1.00
TECH_SZ = 0.96
KID_SZ = 0.68
ASTRO_SZ = 1.00
PLAYER_SZ = 1.00

# Recurring cast wardrobes
MAYA = {
    "build": "woman", "skin": "#c48a69", "hair": "#1c120d", "hairdo": "ponytail",
    "top": "polo:#2b5f7a:#eef2f4", "bottom": "slim:#e4ded2", "shoes": "sneakers:#ebe8e0:#2b5f7a",
    "watch": "#26282e",
}
MAYA_LAB = {**MAYA, "top": "polo:#2b5f7a:#eef2f4", "bottom": "slim:#3a3e46"}
MAYA_PLANE = {**MAYA, "top": "sweater:#c97b4b", "bottom": "jeans:#2d4059"}
WALT = {
    "build": "man", "age": "old", "skin": "#d6a482", "hair": "#b8b4ac", "hairdo": "short",
    "beard": "moustache", "hat": "flatcap:#5f5646", "top": "sweater:#4c6148",
    "bottom": "trousers:#4e493e", "shoes": "sneakers:#dcd8ce:#4e493e",
}
SCOT_A = {
    "build": "man", "skin": "#d4a080", "hair": "#4a3220", "hairdo": "short", "beard": "beard",
    "hat": "flatcap:#524638", "top": "jacket:#5b4f3d", "bottom": "trousers:#433c30",
    "shoes": "boots:#3d291a",
}
SCOT_B = {
    "build": "man", "skin": "#cb9776", "hair": "#2c1c12", "hairdo": "short", "beard": "stubble",
    "hat": "flatcap:#3f4b44", "top": "jacket:#464e3e", "bottom": "trousers:#3a362e",
    "shoes": "boots:#332216",
}
CADDIE = {
    "build": "kid", "skin": "#d8a888", "hair": "#5a3c22", "hairdo": "short",
    "hat": "flatcap:#6b5c48", "top": "sweater:#7d684c", "bottom": "trousers:#4a4032",
    "shoes": "boots:#422e1d",
}
SMITH = {
    "build": "man", "age": "old", "skin": "#c8906e", "hair": "#9b968d", "hairdo": "short",
    "beard": "beard", "top": "shirt_rolled:#d8cfc0", "bottom": "trousers:#3b342b",
    "shoes": "boots:#382618",
}
TECH = {
    "build": "woman", "skin": "#8d5b3e", "hair": "#160f0c", "hairdo": "bun", "glasses": True,
    "suit": "lab", "bottom": "slim:#2a2e36", "shoes": "sneakers:#e4e2dc:#2b5f7a",
    "gloves": "#d8e4ec",
}
KID = {
    "build": "kid", "skin": "#b9805e", "hair": "#1f140d", "hairdo": "curly",
    "hat": "cap:#b8382c", "top": "tee:#e4c056", "bottom": "jeans:#314968",
    "shoes": "sneakers:#e8e5de:#b8382c",
}
ASTRO = {
    "build": "man", "skin": "#d8a583", "hair": "#3a2a1e", "suit": "astronaut",
    "visor": "down",  # Historical astronaut: closed gold visor hides face completely
}
PITCHER = {
    "build": "man", "skin": "#9c6848", "hair": "#16100b", "hairdo": "short",
    "hat": "cap:#1e365a", "top": "shirt:#e8e6e0", "bottom": "trousers:#e0ded8",
    "shoes": "sneakers:#1e2228:#d03a2e", "belt": "#1e365a",
}
CATCHER = {
    "build": "man", "skin": "#cf9a78", "hair": "#2a1b12", "hairdo": "short",
    "hat": "cap_back:#8c2420", "top": "vest:#2c323c" if False else "sweater:#2b313b",
    "bottom": "trousers:#dad6ce", "shoes": "sneakers:#1e2228:#8c2420", "gloves": "#6e4222",
}


# ================================================================ math curves
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, float(x)))


def ramp(x):
    t = clamp(x, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def ramp_ab(g, a, b):
    if b <= a:
        return 1.0 if g >= b else 0.0
    return ramp((g - a) / (b - a))


def mixf(a, b, t):
    return a + (b - a) * float(t)


def mixv(a, b, t):
    return Vector(a).lerp(Vector(b), float(t))


def turn_m(rx=0.0, ry=0.0, rz=0.0):
    return Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")


def glow_mat(name, color, power=3.0, alpha=0.85):
    def build(n):
        m, nt, p = R._nodes(n)
        p.inputs["Base Color"].default_value = (*color, 1.0)
        p.inputs["Roughness"].default_value = 0.25
        p.inputs["Emission Color"].default_value = (*color, 1.0)
        p.inputs["Emission Strength"].default_value = power
        if alpha < 0.999:
            p.inputs["Alpha"].default_value = alpha
        m.cycles.emission_sampling = "NONE"
        return m
    return Q.mat(name, build)


def flow_mat(name, color, power=3.2, stripes=3.5, duty=0.55, alpha=0.72, speed=1.0):
    """Translucent glowing ribbon shader animated along X/Y world or local UV via Mapping location."""
    def build(n):
        m, nt, p = R._nodes(n)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.name = "FlowMap"
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.bands_direction = "X"
        wave.wave_profile = "SIN"
        wave.inputs["Scale"].default_value = stripes
        wave.inputs["Distortion"].default_value = 0.15
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], wave.inputs["Vector"])
        cr = R._ramp(nt, wave.outputs["Fac"], [
            (0.0, (0.08, 0.08, 0.08)),
            (max(0.05, 1.0 - duty), (0.14, 0.14, 0.14)),
            (min(0.95, 1.0 - duty + 0.28), (1.0, 1.0, 1.0)),
            (1.0, (1.0, 1.0, 1.0)),
        ])
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = power
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = alpha
        nt.links.new(cr, mul.inputs[0])
        mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(mul.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(em.outputs[0], mx.inputs[2])
        out = next(nd for nd in nt.nodes if nd.type == "OUTPUT_MATERIAL")
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
        m.cycles.emission_sampling = "NONE"
        m["flow_speed"] = speed
        return m
    return Q.mat(name, build)


def animate_flow(S, mat, speed=1.4, phase=0.0):
    mp = mat.node_tree.nodes.get("FlowMap")
    if mp is not None:
        S.value(mp.inputs["Location"], "default_value", lambda g: -(phase + g / FPS * speed), 0)


def soft_light(at, target, power, color=(1.0, 0.91, 0.78), size=1.4, gloss=False):
    li = R.area(at, target, power, color, size)
    li.visible_camera = False
    li.visible_glossy = gloss
    return li


def face_fill(S, who, dist=1.25, height=0.18, side=0.35, power=36.0, color=(1.0, 0.88, 0.74)):
    """Soft warm fill that follows a character's head so faces read clearly on phone screens."""
    li = soft_light((0, 0, 1.5), (0, 0, 1.4), power, color, 0.9)

    def place(g):
        hm = S.bone(who, "head", g)
        p = hm @ Vector((side, -dist, 1.52 + height))
        tgt = hm @ Vector((0.0, -0.10, 1.50))
        d = (tgt - p).normalized()
        q = d.to_track_quat("-Z", "Y")
        return Matrix.Translation(p) @ q.to_matrix().to_4x4()
    S.move(li, place)
    return li


# ================================================================ hands & props
def hold_in_hand(S, who, side, ob, offset=(0.0, -0.02, -0.01), rot=(0.0, 0.0, 0.0), scale=1.0):
    """Strictly attach an object to a character's hand bone via S.bone(who, handR/L, g)."""
    bone = "handR" if side == "R" else "handL"
    loc = Matrix.Translation(moves.J[f"ha{side}"]) @ Matrix.Translation(offset) @ turn_m(*rot) @ Matrix.Scale(scale, 4)
    S.move(ob, lambda g: S.bone(who, bone, g) @ loc, scale=(scale != 1.0))
    return ob


def hand_world(S, who, side, g, offset=(0.0, -0.02, -0.01)):
    bone = "handR" if side == "R" else "handL"
    return S.bone(who, bone, g) @ (moves.J[f"ha{side}"] + Vector(offset))


def raise_hand_pose(m, side, target_fn, *, had=(0.0, -0.65, 0.76), hap=None, down=(0.25, -0.45, -0.86), curl=0.52, w=None, out=0.35):
    """Keep arms cleanly forward of the chest (y <= -0.24) with natural elbow bend."""
    if hap is None:
        hap = (0.0, -0.30, 0.95)
    return m.but(side, **moves.hand_on(
        target_fn, side, root=m["root"], had=had, hap=hap,
        down=(abs(down[0]) if side == "L" else -abs(down[0]), down[1], down[2]),
        curl=curl, w=w, body=m.pose, out=out,
    ))


# ================================================================ golf balls & baseball
def _ball_mesh(name, r, subdiv=6, dimples=0, depth=0.024, rad=0.095, color=(0.86, 0.85, 0.82), scuffed=False, rough=0.22, coat=0.65):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdiv, radius=1.0)
    ob = bpy.context.object
    ob.name = name
    n = len(ob.data.vertices)
    co = np.empty(n * 3, np.float32)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3).astype(float)
    if dimples > 0:
        pts = []
        for i in range(dimples):
            z = 1.0 - 2.0 * (i + 0.5) / dimples
            a = i * math.pi * (3.0 - math.sqrt(5.0))
            q = math.sqrt(max(0.0, 1.0 - z * z))
            pts.append(Vector((q * math.cos(a), q * math.sin(a), z)))
        kd = KDTree(dimples)
        for i, p in enumerate(pts):
            kd.insert(p, i)
        kd.balance()
        for i in range(n):
            v = co[i]
            d = kd.find(Vector((v[0], v[1], v[2])))[2]
            if d < rad:
                e = d / rad
                v *= 1.0 - depth * (1.0 - e * e) ** 0.82
    co *= r
    ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.update()
    if scuffed:
        m = Q.grain(f"{name}_mat", (0.28, 0.21, 0.13), (0.64, 0.58, 0.46), scale=8.0 / max(r, 0.01), bump=0.75, dist=0.004 * max(r / 0.02, 1.0), rough=0.58)
    else:
        m = Q.grain(f"{name}_mat", tuple(c * 0.94 for c in color), color, scale=5.0 / max(r, 0.01), bump=0.03, dist=0.0005, rough=rough, coat=coat)
    ob.data.materials.append(m)
    if scuffed:
        rnd = R.rng(17)
        gash = Q.col("gash_mark", (0.14, 0.09, 0.045), rough=0.88)
        for i in range(14):
            a = rnd.uniform(-2.7, 2.7)
            z = rnd.uniform(-0.78, 0.78)
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-0.3, 0.3), rnd.uniform(-1, 1))) * rnd.uniform(0.08, 0.22)
            c = Vector((math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z))
            pts_t = [((c + d * u).normalized() * r * 0.996) for u in (-1.0, 0.0, 1.0)]
            tb = R.tube(f"{name}_g{i}", pts_t, 0.022 * r, gash, radii=[0.2, 1.0, 0.2])
            tb.parent = ob
    return ob


def smooth_ball(r=0.02135, color=(0.90, 0.89, 0.86), name="smooth_ball", subdiv=5, rough=0.10, coat=1.0):
    root = Q.empty(name)
    ob = _ball_mesh(f"{name}_body", r, subdiv=subdiv, dimples=0, color=color, rough=rough, coat=coat)
    ob.parent = root
    return root


def dimpled_ball(r=0.02135, scuffed=False, color=(0.86, 0.85, 0.82), name="dimpled_ball", subdiv=6, dimples=360, depth=0.028, rad=0.096):
    root = Q.empty(name)
    ob = _ball_mesh(f"{name}_body", r, subdiv=subdiv, dimples=dimples, depth=depth, rad=rad, color=color, scuffed=scuffed, rough=0.26, coat=0.65)
    ob.parent = root
    return root


def cut_ball(r=0.12, name="cut_ball"):
    """Exact hemisphere cutaway of a golf ball showing shallow dimples along its rim and layered core."""
    root = Q.empty(name)
    ob = _ball_mesh(f"{name}_shell", r, subdiv=6, dimples=320, depth=0.032, rad=0.098, color=(0.90, 0.89, 0.86), rough=0.24, coat=0.7)
    # Remove front half (-y < 0)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gone = [v for v in bm.verts if v.co.y < -0.0005]
    bmesh.ops.delete(bm, geom=gone, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.parent = root
    k = Q.Kit()
    shell_m = Q.col("cut_shell", (0.90, 0.89, 0.85), rough=0.35)
    mantle_m = Q.col("cut_mantle", (0.72, 0.78, 0.82), rough=0.45)
    core_m = Q.grain("cut_core", (0.30, 0.050, 0.030), (0.46, 0.095, 0.050), scale=160, rough=0.62)   # cao su lõi: đỏ gạch, lấm tấm hạt độn
    for rad_c, yy, m in ((r * 0.96, -0.001, shell_m), (r * 0.84, -0.002, mantle_m), (r * 0.68, -0.003, core_m)):
        pts = [(rad_c * math.cos(a), yy, rad_c * math.sin(a)) for a in np.linspace(0, math.tau, 64, endpoint=False)]
        k.add([(0, yy, 0), *pts], [(0, 1 + i, 1 + (i + 1) % 64) for i in range(64)], m, False)
    k.ob(f"{name}_layers", root)
    return root


def baseball(r=0.037, name="baseball"):
    """Leather baseball with classic curved figure-8 raised red double stitches."""
    root = Q.empty(name)
    leather = Q.grain(f"{name}_leather", (0.72, 0.67, 0.59), (0.86, 0.82, 0.76), scale=28, bump=0.28, dist=0.0006, rough=0.55)
    red = Q.col(f"{name}_thread", (0.68, 0.06, 0.05), rough=0.65)
    ob = R.ball((0, 0, 0), r, leather, seg=40)
    ob.parent = root
    # Classic tennis/baseball seam curve on unit sphere: r(t) = (a cos t + b cos 3t, a sin t - b sin 3t, c sin 2t)
    a, b, c = 0.72, 0.28, math.sqrt(max(0.0, 4.0 * 0.72 * 0.28))
    ts = np.linspace(0.0, math.tau, 108, endpoint=False)
    pts = [Vector((a * math.cos(t) + b * math.cos(3 * t), a * math.sin(t) - b * math.sin(3 * t), c * math.sin(2 * t))).normalized() for t in ts]
    k = Q.Kit()
    for i in range(len(pts)):
        p0, p1 = pts[i], pts[(i + 1) % len(pts)]
        tang = (p1 - p0).normalized()
        side = tang.cross(p0).normalized()
        # Raised red chevron V stitches
        a_pt = (p0 - side * 0.058).normalized() * (r * 1.018)
        b_pt = (p0 + side * 0.058).normalized() * (r * 1.018)
        c_pt = (p0 + tang * 0.048).normalized() * (r * 1.032)
        k.tube([a_pt, c_pt], r * 0.022, red, n=5)
        k.tube([b_pt, c_pt], r * 0.022, red, n=5)
    k.ob(f"{name}_seam", root)
    return root


def hickory_club(name="hickory_club"):
    """1800s Scottish wooden hickory golf club (shaft + persimmon wood head)."""
    root = Q.empty(name)
    wood = Q.grain("hickory_wood", (0.20, 0.12, 0.06), (0.42, 0.26, 0.13), scale=9, axis=(1, 1, 0.25), bump=0.2, rough=0.55)
    head_m = Q.grain("persimmon_head", (0.14, 0.08, 0.04), (0.30, 0.16, 0.07), scale=12, bump=0.18, rough=0.40, coat=0.45)
    leather = Q.col("hickory_grip", (0.16, 0.09, 0.05), rough=0.72)
    k = Q.Kit()
    k.lathe([(0, 0.135), (0.014, 0.13), (0.013, 0.08), (0.011, -0.14), (0, -0.14)], leather, n=16)
    k.tube([(0, 0, -0.13), (0, 0, -0.97)], 0.0082, wood, n=10, radii=[1.0, 0.72])
    k.box((0.082, 0.048, 0.036), (-0.048, -0.005, -0.985), head_m, 0.014, (0.08, 0.0, 0.0))
    k.box((0.072, 0.006, 0.028), (-0.048, -0.030, -0.985), Q.col("club_brass", (0.58, 0.44, 0.18), rough=0.32, metal=0.9), 0.002)
    k.ob(f"{name}_body", root)
    return root


# ================================================================ airflow ribbons
def ribbon_sheet(name, curves, width=0.016, mat=None, normal=(1, 0, 0), parent=None):
    """Build sleek flat UV-mapped ribbon strips along a list of 3D polylines (NO white snow dots)."""
    n_vec = Vector(normal).normalized()
    verts, faces, uvs = [], [], []
    for pts in curves:
        pts = [Vector(p) for p in pts]
        if len(pts) < 2:
            continue
        base = len(verts)
        dist = 0.0
        for i, p in enumerate(pts):
            if i > 0:
                dist += (p - pts[i - 1]).length
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = t.cross(n_vec)
            if side.length < 1e-4:
                side = t.cross(Vector((0, 0, 1)))
            side.normalize()
            verts.append(p - side * (width * 0.5))
            verts.append(p + side * (width * 0.5))
            uvs.append((dist, 0.0))
            uvs.append((dist, 1.0))
        for i in range(len(pts) - 1):
            a = base + 2 * i
            faces.append((a, a + 1, a + 3, a + 2))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(v) for v in verts], [], faces)
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    uv = mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for li in poly.loop_indices:
            uv.data[li].uv = uvs[mesh.loops[li].vertex_index]
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    ob.visible_shadow = False
    if parent is not None:
        ob.parent = parent
    return ob


def sphere_stream_curve(y0, y1, z_off, r, n=64, *, separate=False, sep_y=0.0, wake_spread=1.0, curl_amp=0.0, curl_freq=10.0, x_off=0.0):
    """Streamline passing over a sphere centered at (0, 0, 0) flowing from y0 (-y) toward y1 (+y)."""
    sgn = 1.0 if z_off >= 0 else -1.0
    h0 = abs(z_off)
    pts = []
    for y in np.linspace(y0, y1, n):
        # Potential-flow-like deflection around sphere
        dist = max(r * 1.03, math.hypot(y, h0))
        bump = (r * r * r) / (dist * dist * 1.25) if abs(y) < r * 2.4 else 0.0
        if separate and y > sep_y:
            dy = y - sep_y
            z = sgn * (max(h0, r * 1.04) + 0.34 * wake_spread * (1.0 - math.exp(-dy / (r * 1.4))))
            # Gentle curl eddy behind separation point
            wob = curl_amp * (1.0 - math.exp(-dy / (r * 0.7))) * math.sin(dy * curl_freq / r + h0 * 8.0)
            x = x_off + wob * 0.25
            z += sgn * wob * 0.65
        else:
            z = sgn * (h0 + bump * (0.48 if h0 > r * 0.9 else 0.92))
            if curl_amp > 0.0 and y > -r * 0.85 and y < r * 1.6:
                env = ramp((y + r * 0.85) / (r * 0.45))
                z += sgn * curl_amp * env * math.sin(y * curl_freq / r + h0 * 5.0)
            x = x_off
        if y < r and y > -r and not (separate and y > sep_y):
            min_z = math.sqrt(max(0.0, (r * 1.035) ** 2 - y * y))
            if abs(z) < min_z:
                z = sgn * min_z
        pts.append(Vector((x, y, z)))
    return pts


def wake_swirls(name, center, r, length, wide, mat, count=7, seed=4, parent=None):
    """Coiled helical ribbons representing a low-pressure swirling wake behind a sphere (+y)."""
    rnd = R.rng(seed)
    curves = []
    cx, cy, cz = center
    for i in range(count):
        ang0 = i * math.tau / count + rnd.uniform(-0.2, 0.2)
        rad = wide * rnd.uniform(0.32, 0.88)
        freq = rnd.uniform(1.8, 3.1)
        pts = []
        for u in np.linspace(0.0, 1.0, 38):
            y = cy + r * 0.65 + u * length
            rr = rad * (0.45 + 0.55 * math.sin(u * math.pi * 0.85))
            a = ang0 + u * freq * math.tau
            pts.append(Vector((cx + rr * math.cos(a) * 0.65, y, cz + rr * math.sin(a))))
        curves.append(pts)
    return ribbon_sheet(name, curves, width=r * 0.14, mat=mat, normal=(1, 0, 0), parent=parent)


def spring_scale(name="spring_scale", mat_body=None, mat_coil=None):
    """Horizontal tension spring along +y: scale y of .coil to visually stretch."""
    root = Q.empty(name)
    body_m = mat_body or Q.col("scale_body", (0.20, 0.22, 0.25), rough=0.35, metal=0.85)
    coil_m = mat_coil or Q.col("scale_coil", (0.95, 0.36, 0.14), rough=0.25, metal=0.45)
    k = Q.Kit()
    pts = [(0.024 * math.cos(a), u * 0.30, 0.024 * math.sin(a)) for u, a in zip(np.linspace(0, 1, 108), np.linspace(0, 11 * math.tau, 108))]
    k.tube(pts, 0.005, coil_m, n=8)
    coil = k.ob(f"{name}_coil", root)
    k2 = Q.Kit()
    k2.box((0.06, 0.04, 0.06), (0, -0.02, 0), body_m, 0.008)
    cap = k2.ob(f"{name}_front", root)
    return {"root": root, "coil": coil, "cap": cap}


# ================================================================ pond duck
def pond_duck(name="duck"):
    """Cute stylized mallard duck floating on the golf course pond."""
    root = Q.empty(name)
    body_m = Q.col("duck_body", (0.36, 0.32, 0.27), rough=0.65)
    head_m = Q.col("duck_head", (0.04, 0.22, 0.11), rough=0.42, coat=0.3)
    beak_m = Q.col("duck_beak", (0.85, 0.58, 0.08), rough=0.38)
    k = Q.Kit()
    k.ball((0, 0, 0.08), 0.12, body_m, 18, (0.88, 1.55, 0.72))
    k.ball((0, -0.17, 0.16), 0.068, body_m, 14, (0.75, 0.85, 1.0))
    k.ball((0, -0.20, 0.24), 0.062, head_m, 16, (0.92, 1.05, 0.95))
    k.box((0.048, 0.095, 0.024), (0, -0.275, 0.225), beak_m, 0.010)
    k.ob(f"{name}_body", root)
    return root


# ================================================================ modern airliner wing + VG fins
def airliner_wing(name="wing"):
    """Swept modern aluminum-composite wing with neat row of vortex generator fins."""
    root = Q.empty(name)
    skin = Q.grain("wing_skin", (0.64, 0.67, 0.70), (0.76, 0.79, 0.82), scale=3, bump=0.05, rough=0.22, metal=0.65, coat=0.6)
    lead = Q.col("wing_lead", (0.58, 0.61, 0.64), rough=0.14, metal=0.95)
    fin_m = Q.col("vg_fin", (0.52, 0.54, 0.56), rough=0.26, metal=0.95)
    accent = Q.col("wing_tip", (0.12, 0.34, 0.56), rough=0.25, coat=0.8)
    k = Q.Kit()
    xs = np.linspace(0.0, 12.0, 14)
    us = np.linspace(0.0, math.tau, 32, endpoint=False)
    rows = []
    for x in xs:
        f = x / 12.0
        chord = mixf(4.6, 1.5, f)
        thick = mixf(0.46, 0.14, f)
        sweep = f * 2.8
        dihed = f * 0.55
        row = []
        for u in us:
            y = -0.5 * chord * math.cos(u) + sweep
            # NACA-like camber
            yt = 0.5 * (1.0 - math.cos(u))
            z = 0.5 * thick * math.sin(u) * (1.15 - 0.55 * yt) + (0.09 * math.sin(yt * math.pi) if math.sin(u) > 0 else 0.0) + dihed
            row.append((x, y, z))
        rows.append(row)
    k.grid(rows, lambda c, _i, j: lead if (j < 4 or j > 28) else skin, wrap=True)
    # Winglet
    k.box((0.12, 0.9, 1.35), (12.05, 3.05, 1.12), accent, 0.04, (-0.18, 0.22, 0.0))
    def skin_z(f, t):                                                              # mặt trên cánh ở vị trí t (0 = mép trước, 1 = mép sau)
        chord, thick = mixf(4.6, 1.5, f), mixf(0.46, 0.14, f)
        u = math.acos(max(-1.0, min(1.0, 1 - 2 * t)))
        return -0.5 * chord * math.cos(u) + f * 2.8, 0.5 * thick * math.sin(u) * (1.15 - 0.55 * t) + 0.09 * math.sin(t * math.pi) + f * 0.55

    seam, rivet = Q.col("wing_seam", (0.20, 0.21, 0.225), rough=0.5), Q.col("wing_rivet", (0.46, 0.48, 0.50), rough=0.35, metal=0.9)
    fs = np.linspace(0.02, 0.95, 60)
    for t in (0.13, 0.46, 0.72):                                                   # đường nối dọc sải cánh và hàng đinh tán hai bên
        k.tube([(f * 12.0, *(lambda q: (q[0], q[1] + 0.0004))(skin_z(f, t))) for f in fs], 0.0032, seam, n=5)
        for f in np.linspace(0.10, 0.55, 118):
            for d in (-0.010, 0.010):
                y, z = skin_z(f, t + d)
                k.ball((f * 12.0, y, z), 0.0042, rivet, 6)
    for f in np.linspace(0.08, 0.92, 15):                                          # đường nối dọc theo chiều gió
        k.tube([(f * 12.0, *skin_z(f, t)) for t in np.linspace(0.13, 0.72, 14)], 0.0026, seam, n=5)
    fins = []                                                                      # hàng vây tạo xoáy: tấm nhôm hình thang vát, đế bắt đinh, xoay từng cặp
    for i in range(22):
        fx, x_ = 1.6 + i * 0.31, 1 if i % 2 else -1
        f = fx / 12.0
        y, z = skin_z(f, 0.24)
        y2, z2 = skin_z(f, 0.28)
        tilt = math.atan2(z2 - z, y2 - y)
        mx = Matrix.Translation((fx, y, z)) @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(0.27 * x_, 4, "Z")
        side = [(-0.080, 0.0), (0.075, 0.0), (0.075, 0.062), (0.030, 0.066)]
        vs = [mx @ Vector((s_ * 0.0016, a, b)) for s_ in (-1, 1) for a, b in side]
        k.add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), *[(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)]], fin_m, False)
        k.add([mx @ Vector((a, b, 0.0022)) for a, b in ((-0.016, -0.088), (0.016, -0.088), (0.016, 0.083), (-0.016, 0.083))], [(0, 1, 2, 3)], fin_m, False)
        for b in (-0.06, 0.0, 0.055):
            k.ball(mx @ Vector((0.010, b, 0.003)), 0.0034, rivet, 6).ball(mx @ Vector((-0.010, b, 0.003)), 0.0034, rivet, 6)
        fins.append(Vector((fx, y, z + 0.03)))
    k.ob(f"{name}_body", root)
    return root, fins


# ================================================================ golf_course wrapper
def ball_flight(p0, v0, f0, *, g=G_EARTH, drag=0.0, lift=0.0, f_end=None):
    """Simple analytic flight trajectory (with optional lift/drag for side-by-side comparison)."""
    p0, v0 = Vector(p0), Vector(v0)

    def at(f):
        t = max(0.0, (f - f0) / FPS)
        if f_end is not None:
            t = min(t, max(0.0, (f_end - f0) / FPS))
        decay = (1.0 - math.exp(-drag * t)) / drag if drag > 1e-4 else t
        x = p0.x + v0.x * decay
        y = p0.y + v0.y * decay
        z = p0.z + v0.z * decay + 0.5 * (lift - g) * t * t
        return Vector((x, y, z))
    return at


def water_rings(S, name, center, f_hit, color=(0.82, 0.88, 0.92), max_r=4.2):
    """Expanding concentric splash rings on the pond surface."""
    m = Q.col(f"{name}_m", tuple(0.62 * c for c in color), rough=0.08, alpha=0.34, coat=1.0)
    objs = []
    cx, cy, cz = center
    for i in range(4):
        k = Q.Kit()
        angs = np.linspace(0, math.tau, 49)
        rows = [[(math.cos(a), math.sin(a), 0.0), (math.cos(a) * 1.014, math.sin(a) * 1.014, 0.005), (math.cos(a) * 1.030, math.sin(a) * 1.030, 0.0)] for a in angs]
        k.grid(rows, m, wrap=False)
        ob = k.ob(f"{name}_{i}")
        delay = i * 5.0
        S.move(ob, lambda g, d=delay: Matrix.Translation((cx, cy, cz)) @ Matrix.Scale(
            max(0.001, max_r * ramp((g - f_hit - d) / 48.0)) if g >= f_hit + d else 0.0001, 4), scale=True)
        objs.append(ob)
    return objs


def splash_crown(S, name, center, f_hit, count=90):
    """Bóng rơi xuống nước: vành nước mỏng hất lên, giọt toé theo đường ném xiên, rồi cột nước dựng lên giữa và sụp xuống."""
    m = Q.mat(f"{name}_m", lambda n: R.solid(n, (0.80, 0.88, 0.93), rough=0.10, coat=1.0))
    p = m.node_tree.nodes["Principled BSDF"].inputs
    p["Transmission Weight"].default_value, p["IOR"].default_value = 0.45, 1.33
    at, rnd = Vector(center), R.rng(61)
    t_of = lambda g: (g - f_hit) / FPS   # noqa: E731
    n = 96
    wave = [1.0 + 0.16 * math.sin(7 * a) + 0.12 * math.sin(13 * a + 1.0) + 0.08 * math.sin(23 * a) for a in np.linspace(0, math.tau, n, endpoint=False)]
    rows = [[(math.cos(math.tau * i / n) * (0.10 + 0.15 * u ** 1.6 + w), math.sin(math.tau * i / n) * (0.10 + 0.15 * u ** 1.6 + w), 0.30 * u * wave[i]) for i in range(n)]
            for u, w in ((0, 0.012), (0.3, 0.008), (0.6, 0.005), (0.85, 0.003), (1.0, 0.0), (0.85, -0.003), (0.6, -0.005), (0.3, -0.008), (0, -0.012))]
    crown = Q.Kit().grid(rows, m, wrap=True).ob(f"{name}_crown")

    def rim(g):
        u = t_of(g) / 0.36
        if not 0 < u < 1:
            return Matrix.Translation(at) @ Matrix.Scale(0.0001, 4)
        return Matrix.Translation(at) @ Matrix.Diagonal((0.5 + 1.5 * u ** 0.6, 0.5 + 1.5 * u ** 0.6, max(0.01, math.sin(math.pi * u ** 0.7)), 1.0))
    S.move(crown, rim, scale=True)
    zs = np.linspace(0, 1, 26)
    jet = Q.Kit().tube([(0.012 * math.sin(5 * z), 0.010 * math.cos(4 * z), z) for z in zs], 1.0, m, n=16,
                       radii=[0.075 * (1 - z) ** 1.7 + 0.018 + 0.007 * math.sin(26 * z) * z for z in zs]).ball((0.0, 0.0, 1.03), 0.030, m, 14).ob(f"{name}_jet")

    def column(g):
        u = (t_of(g) - 0.16) / 0.62
        return Matrix.Translation(at) @ (Matrix.Diagonal((1.0, 1.0, max(0.01, 0.78 * math.sin(math.pi * u)), 1.0)) if 0 < u < 1 else Matrix.Scale(0.0001, 4))
    S.move(jet, column, scale=True)
    for i in range(count):
        mid = i % 5 == 0
        a, (v, up) = i * 2.399 + rnd.uniform(-0.2, 0.2), (rnd.uniform(0.05, 0.4), rnd.uniform(3.2, 4.6)) if mid else (rnd.uniform(0.7, 2.2), rnd.uniform(1.6, 3.4))
        ob = R.ball((0, 0, 0), rnd.uniform(0.005, 0.010) if i % 3 else rnd.uniform(0.010, 0.020), m, seg=10)
        ob.name, ob.visible_shadow = f"{name}_{i}", False

        def fly(g, a=a, v=v, up=up):
            t = t_of(g)
            z = up * t - 4.9 * t * t
            if t < 0 or z < 0:
                return Matrix.Translation(at) @ Matrix.Scale(0.0001, 4)
            way = Vector((math.cos(a) * v, math.sin(a) * v, up - 9.8 * t))          # giọt đang bay kéo dài theo hướng bay
            return Matrix.Translation(at + Vector((math.cos(a) * (0.10 + v * t), math.sin(a) * (0.10 + v * t), z))) @ Vector((0, 0, 1)).rotation_difference(way).to_matrix().to_4x4() @ Matrix.Diagonal((0.9, 0.9, 1.0 + 0.25 * way.length, 1.0))
        S.move(ob, fly, scale=True)


def old_hammer(name="old_hammer"):
    """Búa thợ thế kỷ 19: cán gỗ tần bì bầu ở tay nắm, đầu sắt rèn một mặt tròn, một mặt dẹt. Gốc và hướng như Q.hammer (đầu ở +z, mặt đập hướng −x)."""
    ash = Q.grain("ash_handle", (0.20, 0.115, 0.055), (0.36, 0.225, 0.115), scale=34, axis=(3, 3, 0.25), bump=0.25, dist=0.0008, rough=0.58)
    iron = Q.grain("old_iron", (0.075, 0.072, 0.070), (0.19, 0.18, 0.175), scale=60, bump=0.4, dist=0.0007, rough=0.46, metal=1.0)
    zs = np.linspace(-0.115, 0.232, 34)
    wide = np.interp(zs, [-0.115, -0.105, -0.06, 0.0, 0.07, 0.15, 0.232], [0.013, 0.0165, 0.0155, 0.0170, 0.0125, 0.0105, 0.0120])
    k = Q.Kit().grid([[(w * 1.15 * math.cos(a), w * 0.80 * math.sin(a), z) for a in np.linspace(0, math.tau, 20, endpoint=False)] for z, w in zip(zs, wide, strict=True)], ash, wrap=True)
    k.ball((0, 0, -0.115), 0.0135, ash, 14, (1.1, 0.78, 0.35)).ball((0, 0, 0.232), 0.0122, ash, 12, (1.1, 0.78, 0.2))
    h = 0.212
    k.box((0.036, 0.030, 0.032), (0, 0, h), iron, 0.005)
    k.lathe([(0, -0.062), (0.0150, -0.062), (0.0165, -0.060), (0.0160, -0.048), (0.0115, -0.036), (0.0120, -0.016)], iron, (0, 0, h), "X", 28)
    sec = lambda x, a, b: [(x, -a, h - b), (x, a, h - b), (x, a, h + b), (x, -a, h + b)]   # noqa: E731
    k.grid([sec(0.016, 0.0140, 0.0145), sec(0.040, 0.0150, 0.0090), sec(0.062, 0.0155, 0.0022)], iron, smooth=False, wrap=True)
    return k.ob(name)


def tracer(S, name, fn, f0, f1, mat, r=0.02, step=2):
    """Vệt đường bay mảnh kiểu truyền hình: chỉ hiện tới chỗ bóng đã bay qua."""
    fs = list(range(int(f0), int(f1) + 1, step))
    for i in range(len(fs) - 1):
        ob = Q.Kit().tube([fn(fs[i]), fn((fs[i] + fs[i + 1]) / 2), fn(fs[i + 1])], r, mat, n=6).ob(f"{name}_{i}")
        ob.visible_shadow = False
        S.move(ob, lambda g, f=fs[i + 1]: Matrix.Scale(1.0 if g >= f else 0.0001, 4), scale=True)
