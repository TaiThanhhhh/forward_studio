"""Shared cast, materials, props, and physics helpers for the `elevator` film."""
import math
from types import SimpleNamespace as NS

import bpy
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, empty, fabric, glow, grain

FPS = 30.0
G = 9.81

# ================================================================ cast looks
DAN = {
    "build": "man",
    "skin": "#d6a482",
    "hair": "#2a1b12",
    "hairdo": "short",
    "top": "shirt:#b8c8d8",
    "tie": "#96242c",
    "bottom": "trousers:#232832",
    "shoes": "sneakers:#242428:#eae8e2",
    "belt": "#2b1c12",
    "watch": "#202226",
}
DAN_NASA = {**DAN, "hat": "hardhat:#e6b822"}
ROSA = {
    "build": "woman",
    "skin": "#b6805c",
    "hair": "#3e3632",
    "hairdo": "bun",
    "top": "overshirt:#2c3f52",
    "bottom": "trousers:#1f2328",
    "shoes": "boots:#1c1a18",
}
NEW_HIRE = {
    "build": "woman",
    "skin": "#dfb092",
    "hair": "#3a2518",
    "hairdo": "bob",
    "top": "sweater:#c96c48",
    "bottom": "jeans:#2d3d52",
    "shoes": "runners:#e4e4e0:#48607a",
}
BETTY_BACK = {
    "build": "woman",
    "skin": "#d9aa8a",
    "hair": "#3a2318",
    "hairdo": "bun",
    "top": "blazer:#253447",
    "bottom": "trousers:#1e2632",
    "shoes": "boots:#1a1816",
    "hat": "cap:#253447",
}
RESCUER_1945 = {
    "build": "man",
    "skin": "#c99674",
    "hair": "#2b1e16",
    "hairdo": "short",
    "top": "jacket:#3b3e36",
    "bottom": "trousers:#2c2d28",
    "shoes": "boots:#1e1915",
    "hat": "hardhat:#484c42",
    "gloves": "#382a1e",
}
OTIS_BACK = {
    "build": "man",
    "skin": "#d4a482",
    "hair": "#2c221b",
    "hairdo": "short",
    "top": "coat:#18181b",
    "bottom": "trousers:#1b1a1c",
    "shoes": "boots:#141212",
    "hat": "tophat:#141416",
}
HELPER_1854 = {
    "build": "man",
    "skin": "#c79674",
    "hair": "#3a2c20",
    "hairdo": "short",
    "top": "shirt_rolled:#b9b2a4",
    "bottom": "trousers:#2d261e",
    "shoes": "boots:#1c1612",
    "hat": "flatcap:#4e463a",
}

OFFICE_EXTRAS = [
    {"build": "man", "skin": "#b6805c", "hair": "#1c1410", "hairdo": "short", "top": "shirt:#cdd6df", "bottom": "trousers:#2b303a", "shoes": "sneakers:#242428"},
    {"build": "woman", "skin": "#e0b496", "hair": "#4a3020", "hairdo": "ponytail", "top": "blazer:#3e4c5c", "bottom": "trousers:#20242a", "shoes": "boots:#1d1918"},
    {"build": "man", "skin": "#8a5a3c", "hair": "#16110e", "hairdo": "buzz", "top": "polo:#36586e", "bottom": "jeans:#283446", "shoes": "runners:#dcdcd8"},
]


# ================================================================ timing & easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def sm(u):
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def sm5(u):
    u = clamp(u)
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def fall_y(g, g0, accel=9.81, vmax=32.2):
    """Distance fallen (m, >=0) with smooth transition toward terminal speed vmax."""
    t = max(0.0, (g - g0) / FPS)
    if t <= 0.0:
        return 0.0
    v_lin = accel * t
    if v_lin < vmax * 0.85:
        return 0.5 * accel * t * t
    tau = vmax / accel
    return vmax * (t - tau * (1.0 - math.exp(-t / tau)))


def shake(g, amp=0.008, freq=22.0, seed=1):
    """Buồng thang lắc nhẹ. Nhịp hạ còn ~1 giây một lần lắc: nhanh hơn thì ở 30 khung/giây nhìn ra giật hình, không ra rung."""
    t = g / FPS * 0.32
    return Vector((
        amp * math.sin(t * freq * 1.13 + seed),
        amp * 0.7 * math.sin(t * freq * 0.91 + seed * 2.3),
        amp * math.sin(t * freq * 1.37 + seed * 4.1),
    ))


# ================================================================ modern elevator details
def attach_bone(S, ob, person, bone, offset=None, *, local=True):
    """Move an object to track a person's solved bone matrix on every frame."""
    off = offset if offset is not None else Matrix()

    def fn(g):
        return S.bone(person, bone, g) @ off
    return S.move(ob, fn)


def badge_lanyard(S, person="hero", float_fn=None, name="visitor_badge"):
    """Modern visitor ID badge + clip + lanyard hanging on chest (floats when float_fn > 0)."""
    cord = col("lanyard", (0.10, 0.22, 0.44), rough=0.75)
    card = col("badge_card", (0.88, 0.90, 0.92), rough=0.35, coat=0.4)
    stripe = col("badge_stripe", (0.86, 0.24, 0.10), rough=0.45)
    clip = col("badge_clip", (0.62, 0.64, 0.66), rough=0.25, metal=1.0)
    k = Kit()
    k.box((0.062, 0.003, 0.092), (0, 0, -0.046), card, 0.0012)
    k.box((0.060, 0.0035, 0.020), (0, -0.0004, -0.012), stripe, 0.0006)
    k.box((0.022, 0.004, 0.022), (-0.014, -0.0018, -0.048), col("badge_photo", (0.36, 0.44, 0.56), rough=0.5))
    k.box((0.020, 0.004, 0.004), (0.013, -0.0018, -0.040), col("badge_line", (0.16, 0.20, 0.26), rough=0.6))
    k.box((0.016, 0.004, 0.004), (0.011, -0.0018, -0.050), col("badge_line", (0.16, 0.20, 0.26), rough=0.6))
    k.box((0.018, 0.008, 0.016), (0, 0, 0.006), clip, 0.001)
    k.tube([(-0.008, 0.002, 0.012), (-0.05, 0.02, 0.13), (-0.075, 0.07, 0.21)], 0.0045, cord, n=8)
    k.tube([(0.008, 0.002, 0.012), (0.05, 0.02, 0.13), (0.075, 0.07, 0.21)], 0.0045, cord, n=8)
    ob = k.ob(name)

    def fn(g):
        ch = S.joint(person, "chest", g)
        fl = float_fn(g) if float_fn else 0.0
        t = g / FPS
        rot = Matrix.Rotation(math.radians(-4 - 18 * fl + 6 * fl * math.sin(t * 2.1)), 4, "X") @ Matrix.Rotation(math.radians(5 * fl * math.sin(t * 1.5)), 4, "Z")
        pos = ch + Vector((0.015, -0.145 - 0.045 * fl, -0.12 + 0.045 * fl + 0.012 * fl * math.sin(t * 2.6)))
        return Matrix.Translation(pos) @ rot

    return S.move(ob, fn)


def tool_bag(S, person="rosa", at=None, name="tool_bag"):
    """Modern canvas mechanic tool bag with handles, side pockets, steel wrenches poking out."""
    bag = fabric("tool_canvas", (0.14, 0.18, 0.24), 520)
    trim = col("tool_trim", (0.68, 0.34, 0.06), rough=0.65)
    st = col("tool_steel", (0.60, 0.62, 0.64), rough=0.26, metal=1.0)
    red = col("tool_grip", (0.62, 0.10, 0.06), rough=0.45)
    k = Kit()
    k.box((0.36, 0.19, 0.22), (0, 0, 0.11), bag, 0.022)
    k.box((0.37, 0.025, 0.11), (0, -0.098, 0.08), trim, 0.008)
    k.box((0.37, 0.025, 0.11), (0, 0.098, 0.08), trim, 0.008)
    for y in (-0.07, 0.07):
        k.tube([(-0.10, y, 0.20), (-0.09, y, 0.30), (0.0, y, 0.32), (0.09, y, 0.30), (0.10, y, 0.20)], 0.012, col("strap_blk", (0.04, 0.04, 0.045), rough=0.8), n=10)
    k.box((0.022, 0.008, 0.18), (-0.08, -0.03, 0.24), st, 0.002, (0.15, 0.2, 0))
    k.tube([(0.05, 0.02, 0.18), (0.07, 0.02, 0.29)], 0.014, red, n=10)
    k.tube([(0.07, 0.02, 0.29), (0.08, 0.02, 0.34)], 0.006, st, n=8)
    ob = k.ob(name)
    if at is not None:
        ob.location = Vector(at)
    return ob


def floor_display(S, pos=(0.0, -0.84, 2.18), yaw=0.0, fn=None, name="floor_display"):
    """Modern overhead elevator floor LED readout (no letters — crisp 7-segment bars + arrow)."""
    housing = col("disp_case", (0.06, 0.065, 0.072), rough=0.28, metal=0.9)
    glass = col("disp_glass", (0.008, 0.010, 0.014), rough=0.04, coat=1.0)
    amber = col("disp_led", (1.0, 0.44, 0.08), glow=11.0)
    dim = col("disp_dim", (0.16, 0.07, 0.02), glow=0.4)
    root = empty(name, pos)
    root.rotation_mode = "XYZ"
    root.rotation_euler = (0, 0, yaw)
    k = Kit()
    k.box((0.36, 0.035, 0.14), (0, 0, 0), housing, 0.008)
    k.box((0.31, 0.006, 0.105), (0, 0.018, 0), glass, 0.002)
    # Down arrow chevron (glowing)
    k.tube([(-0.105, 0.024, 0.018), (-0.082, 0.024, -0.026), (-0.059, 0.024, 0.018)], 0.0055, amber, n=6)
    ob_base = k.ob(f"{name}_body", root)

    # Bar digits driven by floor number via emission visibility (simple sliding bar strip behind mask)
    segs = []
    for i in range(15):
        z = -0.03 + (i % 5) * 0.015
        x = -0.015 + (i // 5) * 0.038
        m = col(f"{name}_seg_{i}", (1.0, 0.44, 0.08), glow=8.0)
        b = Kit().box((0.024, 0.004, 0.008), (x, 0.023, z), m).ob(f"{name}_s{i}", root)
        segs.append((i, m, b))
    if fn:
        for i, m, _b in segs:
            S.value(glow(m), "default_value", lambda g, i=i: 11.0 if ((int(fn(g)) + i) % 3 != 0) else 0.35)
    _ = dim, ob_base
    return root


def coffee_blob(S, pos_fn, scale_fn=None, name="coffee_blob"):
    """Glossy wobbling dark coffee sphere/blob for zero-g scenes."""
    m = col(f"{name}_mat", (0.048, 0.018, 0.006), rough=0.05, coat=1.0)
    ob = Kit().ball((0, 0, 0), 1.0, m, 28).ob(name)

    def fn(g):
        t = g / FPS
        p = pos_fn(g)
        r = scale_fn(g) if scale_fn else 0.032
        sx = r * (1.0 + 0.14 * math.sin(t * 7.2))
        sy = r * (1.0 + 0.12 * math.sin(t * 6.4 + 1.8))
        sz = r * (1.0 - 0.14 * math.sin(t * 7.2 + 0.9))
        return Matrix.Translation(p) @ Matrix.Diagonal((sx, sy, sz, 1.0))

    return S.move(ob, fn, scale=True)


def water_blob(S, pos_fn, r=0.048, name="water_blob"):
    """Crystal-clear refractive water sphere for NASA drop tower experiment box."""
    m = Q.glass(f"{name}_mat", (0.86, 0.96, 1.0), ior=1.33)
    ob = Kit().ball((0, 0, 0), 1.0, m, 32).ob(name)

    def fn(g):
        t = g / FPS
        p = pos_fn(g)
        sx = r * (1.0 + 0.04 * math.sin(t * 5.0))
        sy = r * (1.0 - 0.03 * math.sin(t * 5.0 + 1.1))
        sz = r * (1.0 + 0.03 * math.sin(t * 4.4 + 2.1))
        return Matrix.Translation(p) @ Matrix.Diagonal((sx, sy, sz, 1.0))

    return S.move(ob, fn, scale=True)


def air_streaks(S, center=(0, 0, 0), spread=(2.4, 2.2, 6.0), count=36, speed=18.0, color=(0.82, 0.88, 0.96), alpha=0.22, name="air_streaks"):
    """Translucent vertical air-flow ribbons (never white snow dots!)."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs[0].default_value = (*color, 1.0)
        em.inputs[1].default_value = 1.4
        uv = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv.outputs["Generated"], sep.inputs[0])
        sub = nt.nodes.new("ShaderNodeMath")
        sub.operation, sub.inputs[0].default_value = "SUBTRACT", 1.0
        nt.links.new(sep.outputs["Z"], sub.inputs[1])
        mul = nt.nodes.new("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        nt.links.new(sep.outputs["Z"], mul.inputs[0])
        nt.links.new(sub.outputs[0], mul.inputs[1])
        amp = nt.nodes.new("ShaderNodeMath")
        amp.operation, amp.inputs[1].default_value = "MULTIPLY", alpha * 4.0
        nt.links.new(mul.outputs[0], amp.inputs[0])
        nt.links.new(amp.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m

    m = Q.mat(name, make)
    rnd = R.rng(42)
    root = empty(name, center)
    objs = []
    for i in range(count):
        x = rnd.uniform(-spread[0] / 2, spread[0] / 2)
        y = rnd.uniform(-spread[1] / 2, spread[1] / 2)
        if abs(x) < 0.72 and abs(y) < 0.65:
            x += math.copysign(0.85, x if x != 0 else 1.0)
        ln = rnd.uniform(0.7, 1.9)
        z0 = rnd.uniform(-spread[2] / 2, spread[2] / 2)
        ob = Kit().box((0.008, 0.008, ln), (0, 0, 0), m).ob(f"{name}_{i}", root)
        ob.visible_shadow = ob.visible_diffuse = False
        objs.append((ob, x, y, z0, rnd.uniform(0.8, 1.25)))

    for ob, x, y, z0, k in objs:
        def fn(g, x=x, y=y, z0=z0, k=k):
            t = g / FPS
            h = spread[2]
            z = ((z0 + t * speed * k + h / 2) % h) - h / 2
            return Vector((x, y, z))
        S.move(ob, fn)
    return root


def paper_plane(S, pos_fn, name="paper_plane"):
    """Crisp folded white paper plane for speed contrast in C14."""
    w = col("pplane", (0.90, 0.89, 0.85), rough=0.65)
    k = Kit()
    nose = (0, -0.14, 0.0)
    k.add([nose, (-0.09, 0.11, 0.025), (-0.014, 0.11, 0.004)], [(0, 1, 2)], w, False)
    k.add([nose, (0.014, 0.11, 0.004), (0.09, 0.11, 0.025)], [(0, 1, 2)], w, False)
    k.add([nose, (-0.014, 0.11, 0.004), (0, 0.11, -0.028)], [(0, 1, 2)], w, False)
    k.add([nose, (0, 0.11, -0.028), (0.014, 0.11, 0.004)], [(0, 1, 2)], w, False)
    ob = k.ob(name)
    return S.move(ob, pos_fn)


def cutout_elevator(S, floor=15):
    """Office elevator with removable side/front glass for C04/C14 shaft contrast."""
    import places
    pl = places.elevator(S, view="office", floor=floor, front=False, time="day")
    return pl


def shaft_walls_moving(S, speed_fn, name="moving_shaft"):
    """Endless dark concrete shaft wall + glowing floor-crack strips flying upward outside glass."""
    conc = grain("mv_conc", (0.045, 0.048, 0.056), (0.11, 0.112, 0.125), scale=1.8, axis=(1, 1, 0.45), bump=0.45, dist=0.01, rough=0.90)
    steel = col("mv_rail", (0.34, 0.36, 0.40), rough=0.28, metal=1.0)
    warm = col("mv_crack", (1.0, 0.66, 0.28), glow=1.6)
    dark = col("mv_dark", (0.060, 0.062, 0.070), rough=0.85)
    H = 3.3
    root = empty(name)
    k, lit = Kit(), Kit()
    for i in range(-9, 5):                                                         # đủ dài cho cả cảnh: lặp vòng thì vân bê tông nhảy
        z = i * H
        k.box((0.25, 4.6, H), (1.42, 0.0, z), conc)
        k.box((4.4, 0.25, H), (0.0, 1.95, z), conc)
        k.box((0.08, 0.12, H), (1.22, 0.0, z), steel)
        k.box((0.08, 0.12, H), (-1.22, 0.0, z), steel)
        lit.box((1.45, 0.06, 0.08), (0.0, 1.81, z - 0.5), warm)
        k.box((2.8, 0.16, 0.18), (0.0, 1.78, z - 1.1), dark)
    ob, seams = k.ob(f"{name}_tiles", root), lit.ob(f"{name}_seams", root)
    seams.visible_glossy = False                                                   # khe sáng soi vào kính chỉ ra đốm nhiễu

    def fn(g):
        return Vector((0, 0, speed_fn(g)))

    S.move(ob, fn)
    S.move(seams, fn)
    return NS(root=root, ob=ob)


def card_box(name="desk_box"):
    """Modern cardboard moving box filled with desk mug, notebook, small plant."""
    cb = grain("cardboard", (0.34, 0.24, 0.14), (0.50, 0.37, 0.22), scale=28, bump=0.25, dist=0.002, rough=0.88)
    leaf = col("box_leaf", (0.14, 0.38, 0.12), rough=0.55)
    pot = col("box_pot", (0.58, 0.26, 0.14), rough=0.65)
    book = col("box_book", (0.14, 0.28, 0.52), rough=0.5)
    k = Kit()
    k.box((0.36, 0.28, 0.24), (0, 0, 0.12), cb, 0.005)
    k.box((0.36, 0.10, 0.012), (0, -0.17, 0.26), cb, 0.002, (0.55, 0, 0))
    k.box((0.36, 0.10, 0.012), (0, 0.17, 0.26), cb, 0.002, (-0.55, 0, 0))
    k.lathe([(0, 0.18), (0.052, 0.18), (0.065, 0.29), (0.058, 0.29)], pot, (-0.08, 0.0, 0), n=20)
    for i in range(6):
        a = i * math.tau / 6
        k.box((0.035, 0.09, 0.006), (-0.08 + 0.04 * math.cos(a), 0.04 * math.sin(a), 0.33), leaf, 0.002, (0.6, 0.2, a))
    k.box((0.15, 0.03, 0.21), (0.09, 0.02, 0.24), book, 0.003, (0.08, 0.18, 0.15))
    root = empty(name)
    k.ob(f"{name}_body", root)
    return root


def spark_burst(S, center, f_start, f_end, count=28, name="sparks"):
    """Hot steel brake sparks spraying downward when wedges clamp the rail."""
    m = col(f"{name}_glow", (1.0, 0.62, 0.14), glow=24.0)
    rnd = R.rng(19)
    items = []
    for i in range(count):
        vx = rnd.uniform(-0.85, 0.85)
        vy = rnd.uniform(-0.85, 0.45)
        vz = rnd.uniform(-2.8, -0.4)
        phase = rnd.uniform(0.0, 1.0)
        ob = Kit().box((0.006, 0.006, 0.065), (0, 0, 0), m).ob(f"{name}_{i}")
        ob.visible_shadow = False
        items.append((ob, vx, vy, vz, phase))

    for ob, vx, vy, vz, ph in items:
        def fn(g, vx=vx, vy=vy, vz=vz, ph=ph):
            if g < f_start or g > f_end + 12:
                return Matrix.Translation((0, 0, -50)) @ Matrix.Diagonal((0.001, 0.001, 0.001, 1.0))
            life = 0.45
            t = ((g - f_start) / FPS + ph * life) % life
            u = t / life
            if g > f_end and t < (g - f_end) / FPS:
                return Matrix.Translation((0, 0, -50)) @ Matrix.Diagonal((0.001, 0.001, 0.001, 1.0))
            p = Vector(center) + Vector((vx * t, vy * t, vz * t - 2.5 * t * t))
            s = max(0.05, 1.0 - u)
            return Matrix.Translation(p) @ Matrix.Rotation(math.atan2(vx, -vz), 4, "Y") @ Matrix.Diagonal((s, s, s * 1.6, 1.0))
        S.move(ob, fn, scale=True)
    return items
