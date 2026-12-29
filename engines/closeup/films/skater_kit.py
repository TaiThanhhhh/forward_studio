"""Shared characters, helpers, glowing trails, and custom 2020s props for film `skater` (D-057)."""
import math

import bpy
import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, fabric, mat, put

FPS = 30.0
SKATE_SOLE = 0.078
SHOE_SOLE = 0.022
SOCK_SOLE = 0.002

# ---------------------------------------------------------------- characters
# Note: avoid build="woman" (known lip-slide bug when turning head sharply); use "teen" / "kid" / "man".
NINA_ICE = {
    "build": "kid",
    "skin": "#d9a787",
    "hair": "#281912",
    "hairdo": "ponytail",
    "top": "sweater:#623d96:#e3d6f5",
    "bottom": "leggings:#202331",
    "shoes": "skates:#343b47:#8e98aa",
}

NINA_HOME = {
    **NINA_ICE,
    "shoes": "socks:#e8e2f0",
}

MAYA_ICE = {
    "build": "teen",
    "skin": "#dcab8b",
    "hair": "#1f140f",
    "hairdo": "bun",
    "top": "dress_skate:#74162b:#d6b08a",
    "bottom": "leggings:#cfa88d",
    "shoes": "skates:#ebe8e4:#bab6b0",
}

MAYA_LAB = {
    "build": "teen",
    "skin": "#dcab8b",
    "hair": "#1f140f",
    "hairdo": "bun",
    "top": "hoodie:#74162b:#f2ece6",
    "bottom": "joggers:#242834",
    "shoes": "sneakers:#dedcd8:#74162b",
}

CONTROL_GIRL = {
    "build": "teen",
    "skin": "#c5906e",
    "hair": "#4d3320",
    "hairdo": "bob",
    "top": "tee:#2d6a7a",
    "bottom": "jeans:#2b3d54",
    "shoes": "runners:#2a2e38:#d8dde6",
}

RESEARCHER = {
    "build": "man",
    "skin": "#a87352",
    "hair": "#1b1614",
    "hairdo": "short",
    "beard": "stubble",
    "suit": "lab",
    "top": "shirt:#d7e1ea",
    "bottom": "trousers:#242934",
    "shoes": "sneakers:#202329",
    "glasses": True,
}

BROTHER = {
    "build": "teen",
    "skin": "#d9a787",
    "hair": "#281912",
    "hairdo": "short",
    "top": "tee:#2c5d4c",
    "bottom": "jeans:#2d3b52",
    "shoes": "socks:#313640",
}

KID2 = {
    "build": "kid",
    "skin": "#b88260",
    "hair": "#1c120d",
    "hairdo": "curly",
    "top": "puffer:#d46a2c:#253042",
    "bottom": "joggers:#232836",
    "shoes": "skates:#2e3542:#7f8a9d",
}

EXTRAS_RINK = [
    {"build": "man", "skin": "#d09b79", "hair": "#3a281d", "hairdo": "short", "top": "jacket:#243850", "bottom": "trousers:#222630", "shoes": "skates:#252a33:#9aa2b0", "hat": "beanie:#b0452e"},
    {"build": "teen", "skin": "#926043", "hair": "#18100d", "hairdo": "curly", "top": "puffer:#2b6c64", "bottom": "joggers:#20242e", "shoes": "skates:#eceae6:#b9b6b2", "scarf": "#e2c898"},
    {"build": "kid", "skin": "#dca988", "hair": "#5c3b22", "hairdo": "bob", "top": "sweater:#c98f2b", "bottom": "leggings:#282c3a", "shoes": "skates:#343b47:#8e98aa", "hat": "beanie:#274463"},
    {"build": "man", "skin": "#e0b394", "hair": "#4b4036", "hairdo": "buzz", "top": "hoodie:#393e4a", "bottom": "jeans:#263448", "shoes": "skates:#252a33:#9aa2b0"},
]


# ---------------------------------------------------------------- math / easing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, float(x)))


def ease(u):
    u = clamp(u)
    return u * u * (3.0 - 2.0 * u)


def ease5(u):
    u = clamp(u)
    return u * u * u * (u * (u * 6.0 - 15.0) + 10.0)


def lerp(a, b, u):
    return a + (b - a) * u


def glow_mat(name, color, strength=5.0, alpha=1.0):
    """Emissive translucent/opaque shader (no light sampling so Cycles stays fast)."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = strength
        if alpha < 0.999:
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mix = nt.nodes.new("ShaderNodeMixShader")
            mix.inputs["Fac"].default_value = alpha
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(em.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs[0])
        else:
            nt.links.new(em.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return mat(name, make)


def ghost_mat(name, color=(1.0, 0.72, 0.35), strength=3.2):
    """Fresnel glowing hologram/ghost material (nice for ghost arm, star envelope, energy shell)."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color, 1.0)
        em.inputs["Strength"].default_value = strength
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (0.14, 0.14, 0.14, 1.0)
        ramp.color_ramp.elements[1].position = 0.85
        ramp.color_ramp.elements[1].color = (0.92, 0.92, 0.92, 1.0)
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return mat(name, make)


def soft_energy_alpha(m, fac_fn, S):
    """Animate MixShader fac if material has a MixShader node."""
    nt = m.node_tree
    mix = next((nd for nd in nt.nodes if nd.type == "MIX_SHADER"), None)
    if mix:
        S.value(mix.inputs["Fac"], "default_value", fac_fn)


def soft_emission(m, strength_fn, S):
    nt = m.node_tree
    em = next((nd for nd in nt.nodes if nd.type == "EMISSION"), None)
    if em:
        S.value(em.inputs["Strength"], "default_value", strength_fn)


def warm_key(S, at, look, power=140, color=(1.0, 0.90, 0.78), size=1.4):
    """Warm soft key light to keep faces clearly readable on phones."""
    li = bpy.data.lights.new("key_warm", "AREA")
    li.energy, li.color, li.size = power, color, size
    ob = put("key_warm", li, None, at)
    R.aim(ob, look)
    return ob


def cool_rim(S, at, look, power=110, color=(0.55, 0.76, 1.0), size=1.2):
    li = bpy.data.lights.new("rim_cool", "AREA")
    li.energy, li.color, li.size = power, color, size
    ob = put("rim_cool", li, None, at)
    R.aim(ob, look)
    return ob


def glow_ring(name, r=0.72, thick=0.012, z=1.1, color=(0.25, 0.85, 1.0), strength=5.0, alpha=0.85, n=72, arc=1.0):
    """Smooth circular glowing trail ring centered on origin."""
    m = glow_mat(name, color, strength, alpha)
    pts = [(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, math.tau * arc, n + (1 if arc < 0.999 else 0))]
    ob = Kit().tube(pts, thick, m, n=10, close=(arc >= 0.999)).ob(name)
    ob.visible_shadow = False
    return ob, m


def arrow_mesh(name, length=0.28, r=0.016, color=(1.0, 0.36, 0.14), strength=6.0, alpha=0.92):
    """3D arrow along +x from x=0 to x=length."""
    m = glow_mat(name, color, strength, alpha)
    head_l = min(0.11, length * 0.42)
    shaft_l = max(0.02, length - head_l)
    k = Kit()
    k.lathe(
        [(0.0, 0.0), (r, 0.0), (r, shaft_l), (r * 2.5, shaft_l), (0.0, length)],
        m,
        axis="X",
        n=20,
    )
    ob = k.ob(name)
    ob.visible_shadow = False
    return ob, m


def ice_spray(S, name="ice_spray", n=36, r0=0.04, r1=0.42, z_max=0.22, speed=1.4, seed=7, color=(0.88, 0.94, 1.0)):
    """Fine crystalline snow spray thrown outward in a spiral near the spinning skate blade."""
    rnd = R.rng(seed)
    m = mat(f"{name}_mat", lambda nm: R.solid(nm, color, rough=0.18, coat=0.6, glow=0.45))
    m.cycles.emission_sampling = "NONE"
    root = empty(name)
    for i in range(n):
        a0 = rnd.uniform(0, math.tau)
        ph = rnd.uniform(0, 1.0)
        sz = rnd.uniform(0.004, 0.012)
        h_mul = rnd.uniform(0.55, 1.25)
        ob = Kit().ball((0, 0, 0), sz, m, 8, (1.2, 0.9, 0.7)).ob(f"{name}_{i}", root)
        ob.visible_shadow = False

        def fn(g, a0=a0, ph=ph, h_mul=h_mul):
            t = ((g / FPS) * speed + ph) % 1.0
            rad = r0 + (r1 - r0) * (t ** 0.72)
            ang = a0 + t * 2.2
            z = max(0.003, z_max * h_mul * 4.0 * t * (1.0 - t))
            sc = max(0.05, math.sin(t * math.pi))
            return Matrix.Translation((rad * math.cos(ang), rad * math.sin(ang), z)) @ Matrix.Scale(sc, 4)

        S.move(ob, fn, scale=True)
    return root


def ice_grooves(name="ice_grooves", loops=6, r0=0.025, dr=0.012, z=0.0018, color=(0.76, 0.88, 0.98)):
    """Crisp etched blade loops drawn in the ice surface under the spinning skate."""
    m = glow_mat(f"{name}_mat", color, strength=0.85, alpha=0.55)
    k = Kit()
    for i in range(loops):
        r = r0 + i * dr
        cx = 0.006 * math.sin(i * 1.9)
        cy = 0.006 * math.cos(i * 2.3)
        pts = [(cx + r * math.cos(a), cy + r * math.sin(a), z) for a in np.linspace(0, math.tau, 48, endpoint=False)]
        k.tube(pts, 0.0018, m, n=6, close=True)
    ob = k.ob(name)
    ob.visible_shadow = False
    return ob


def ribbon_trail(S, name, fn, span=14, step=1, thick=0.010, color=(0.35, 0.88, 1.0), strength=5.0, alpha=0.75):
    """Animated smooth glowing trail using overlapping elongated beads."""
    m = glow_mat(name, color, strength, alpha)
    root = empty(name)
    for i in range(span):
        u = 1.0 - i / max(1, span - 1)
        sc = 0.35 + 0.65 * u
        ob = Kit().ball((0, 0, 0), thick * sc, m, 8, (2.4, 0.9, 0.9)).ob(f"{name}_{i}", root)
        ob.visible_shadow = False

        def _mx(g, i=i):
            p = fn(g - i * step)
            p_prev = fn(g - (i + 1) * step)
            d = p - p_prev
            if d.length > 1e-4:
                return Matrix.Translation(p) @ d.normalized().to_track_quat("X", "Z").to_matrix().to_4x4()
            return Matrix.Translation(p)

        S.move(ob, _mx)
    return root


def attach_to_bone(S, ob, person_name, bone_name, local_mx=None):
    """Bake an object to follow a person's solved bone matrix on every stage frame."""
    off = local_mx if local_mx is not None else Matrix.Identity(4)
    S.move(ob, lambda g: S.bone(person_name, bone_name, g) @ off, scale=True)


def sit_pose(seat_h=0.47, feet_up=True, legs_spread=0.14):
    """Clean seated pose in local space (person facing -y, hips centered on seat_h)."""
    b = moves.bases(SOCK_SOLE)["STAND"]
    p = dict(b)
    p["pel"] = (0.0, 0.04, seat_h + 0.055)
    p["pelr"] = (-4.0, 0.0, 0.0)
    p["sp"] = (4.0, 0.0, 0.0)
    p["ch"] = (4.0, 0.0, 0.0)
    fz = 0.23 if feet_up else 0.08
    fy = -0.44 if feet_up else -0.36
    p["ftR"] = (-legs_spread, fy, fz)
    p["ftL"] = (legs_spread, fy, fz)
    p["ftrR"] = (18.0 if feet_up else 0.0, 6.0, 0.0)
    p["ftrL"] = (18.0 if feet_up else 0.0, -6.0, 0.0)
    p["mtpR"] = 0.0
    p["mtpL"] = 0.0
    return p


def ice_sit_pose(sole=SKATE_SOLE):
    """Nina sitting directly on the ice (legs forward, knees slightly bent, skates resting)."""
    b = moves.bases(sole)["STAND"]
    p = dict(b)
    p["pel"] = (0.0, 0.0, 0.135)
    p["pelr"] = (-16.0, 0.0, 0.0)
    p["sp"] = (18.0, 0.0, 0.0)
    p["ch"] = (10.0, 0.0, 0.0)
    p["ftR"] = (-0.13, -0.56, sole + 0.025)
    p["ftL"] = (0.14, -0.52, sole + 0.025)
    p["ftrR"] = (-30.0, 14.0, 0.0)
    p["ftrL"] = (-28.0, -16.0, 0.0)
    p["mtpR"] = 0.0
    p["mtpL"] = 0.0
    # hands leaning lightly on knees
    p["haR"] = (-0.14, -0.29, 0.29)
    p["haL"] = (0.14, -0.29, 0.29)
    p["curlR"] = 0.45
    p["curlL"] = 0.45
    p["look"] = (0.0, -3.0, 0.9)
    return p


def goggles(name="eye_goggles"):
    """Modern 2020s slim matte eye-tracking lab goggles with glowing cyan IR sensors (local origin between eyes, front -y)."""
    shell_m = col(f"{name}_shell", (0.04, 0.044, 0.052), rough=0.32, coat=0.45)
    rim_m = col(f"{name}_rim", (0.28, 0.30, 0.34), rough=0.28, metal=0.85)
    lens_m = Q.clear_glass(f"{name}_lens", (0.80, 0.92, 0.96))
    led_m = glow_mat(f"{name}_led", (0.18, 0.88, 1.0), strength=4.2)
    k = Kit()
    # Bridge + left/right sleek frames
    k.box((0.026, 0.018, 0.012), (0, -0.020, 0), shell_m, 0.004)
    for s in (-1, 1):
        cx = s * 0.036
        k.box((0.056, 0.028, 0.036), (cx, -0.016, 0), shell_m, 0.009)
        k.box((0.052, 0.006, 0.032), (cx, -0.031, 0), lens_m, 0.005)
        k.box((0.058, 0.004, 0.004), (cx, -0.029, 0.017), rim_m, 0.001)
        # tiny IR eye-tracker emitter dots
        k.ball((cx - s * 0.014, -0.025, -0.012), 0.0032, led_m, 8)
        k.ball((cx + s * 0.014, -0.025, -0.012), 0.0032, led_m, 8)
        # slim elastic strap wrapping back around head
        pts = [(s * 0.064, -0.006, 0.0), (s * 0.088, 0.045, 0.005), (s * 0.082, 0.115, 0.008), (0.0, 0.145, 0.008)]
        k.tube(pts, 0.007, fabric(f"{name}_strap", (0.05, 0.055, 0.065), 700), n=8)
    root = empty(name)
    k.ob(f"{name}_body", root)
    return root


def seal_aid(name="seal_aid"):
    """Cute modern blue molded-plastic penguin/seal skate trainer pushed by a little kid on the ice (origin z=0 on ice)."""
    body_m = col(f"{name}_body", (0.07, 0.42, 0.72), rough=0.22, coat=0.65)
    belly_m = col(f"{name}_belly", (0.86, 0.89, 0.93), rough=0.28, coat=0.5)
    bar_m = col(f"{name}_bar", (0.88, 0.56, 0.09), rough=0.35, coat=0.4)
    k = Kit()
    # Two curved sled runners resting flush on z=0
    for s in (-1, 1):
        k.tube([(s * 0.16, -0.26, 0.022), (s * 0.16, 0.0, 0.020), (s * 0.16, 0.24, 0.022), (s * 0.16, 0.30, 0.055)], 0.020, body_m, n=10)
    # Rounded seal torso
    k.ball((0, -0.02, 0.24), 0.16, body_m, 18, (0.95, 1.45, 0.98))
    k.ball((0, -0.10, 0.21), 0.115, belly_m, 16, (0.90, 1.25, 0.88))
    # Head and snout looking forward (-y)
    k.ball((0, -0.20, 0.40), 0.105, body_m, 16, (0.98, 1.08, 0.92))
    k.ball((0, -0.29, 0.38), 0.042, belly_m, 12, (1.1, 0.9, 0.75))
    # Two push handle uprights + bar at +y
    for s in (-1, 1):
        k.tube([(s * 0.13, 0.12, 0.28), (s * 0.15, 0.20, 0.48), (s * 0.16, 0.25, 0.62)], 0.017, bar_m, n=10)
    k.tube([(-0.16, 0.25, 0.62), (0.16, 0.25, 0.62)], 0.019, bar_m, n=10)
    root = empty(name)
    k.ob(f"{name}_mesh", root)
    return root


def wrist_ribbon(S, name, person_name, side="R", length=0.30, color=(0.94, 0.74, 0.24), outward_fn=None):
    """Loose silk ribbon tied to skater's wrist that streams straight outward during spinning."""
    m = fabric(f"{name}_mat", color, 500)
    root = empty(name)
    k = Kit()
    pts = [(i * length / 6.0, 0.0, 0.0) for i in range(7)]
    k.tube(pts, 0.008, m, n=6, radii=[0.9, 1.0, 1.05, 1.0, 0.92, 0.8, 0.6])
    ob = k.ob(f"{name}_strip", root)
    ob.visible_shadow = False

    def mx(g):
        p = S.joint(person_name, f"hand{side}", g)
        if outward_fn is not None:
            d = outward_fn(g).normalized()
        else:
            d = Vector((p.x, p.y, 0.0))
            d = d.normalized() if d.length > 0.02 else Vector((1.0, 0.0, 0.0))
        d.z += 0.05 * math.sin(g / FPS * 14.0)
        d.normalize()
        q = d.to_track_quat("X", "Z").to_matrix().to_4x4()
        return Matrix.Translation(p) @ q

    S.move(ob, mx)
    return root


def add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.25), warm_pos=(2.2, -3.6, 2.3), cool_pos=(-2.6, 3.0, 2.7), warm_p=150, cool_p=140):
    warm_key(S, warm_pos, face_target, power=warm_p, color=(1.0, 0.91, 0.80), size=1.8)
    cool_rim(S, cool_pos, face_target, power=cool_p, color=(0.56, 0.78, 1.0), size=1.6)
