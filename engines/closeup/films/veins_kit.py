"""Shared constants, looks, bone-attached props, bio materials, and forearm macro rig for `veins`."""
import math

import bpy
import figure as F
import moves
import numpy as np
import places
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector

FPS = 30
TAU = math.tau
J = F.J

# Consistent cast across the entire film
LEO = {
    "build": "man",
    "skin": "#d6a07d",
    "hair": "#20140e",
    "hairdo": "short",
    "top": "tee:#38576b",
    "bottom": "shorts:#22262c",
    "shoes": "runners:#e6e2da:#d45b28",
}
ANA = {
    "build": "woman",
    "skin": "#bd8968",
    "hair": "#74767a",
    "hairdo": "bun",
    "age": "old",
    "top": "polo:#7a312b",
    "bottom": "joggers:#24272d",
    "shoes": "runners:#dbd7cf:#3a5c73",
}
LIFTER80 = {
    "build": "man",
    "skin": "#c99270",
    "hair": "#332016",
    "hairdo": "short",
    "top": "tee:#b5442b",
    "bottom": "shorts:#262a30",
    "shoes": "sneakers:#dedad2:#2b3a4a",
}
DOC_A = {
    "build": "man",
    "skin": "#d2a284",
    "hair": "#4d453f",
    "hairdo": "short",
    "suit": "lab",
    "bottom": "trousers:#34383f",
    "shoes": "sneakers:#242529:#44464b",
}
DOC_B = {
    "build": "woman",
    "skin": "#aa7452",
    "hair": "#1b1412",
    "hairdo": "ponytail",
    "suit": "lab",
    "bottom": "trousers:#2d323b",
    "shoes": "sneakers:#2a2c30:#60646b",
}
VOL_A = {
    "build": "man",
    "skin": "#c28c68",
    "hair": "#261a14",
    "hairdo": "buzz",
    "top": "tee:#5a6c5e",
    "bottom": "shorts:#1f2328",
    "shoes": "runners:#dad6ce:#2f556e",
}
VOL_B = {
    "build": "woman",
    "skin": "#dfad8a",
    "hair": "#5a3824",
    "hairdo": "ponytail",
    "top": "tee:#6f4852",
    "bottom": "shorts:#22262c",
    "shoes": "runners:#e4e0d8:#c45032",
}


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else hi if x > hi else x


def st(x):
    """Smoothstep 0..1 (clamped)."""
    u = clamp(x)
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def bell_curve(u):
    """0 -> 1 -> 0 arch on u in [0, 1]."""
    x = clamp(u)
    return math.sin(math.pi * x)


def pulse_bump(t, center, width=6.0):
    d = (t - center) / max(1e-4, width)
    return math.exp(-d * d)


def face_mood(name, k=1.0, **more):
    """Natural clamped facial mood."""
    m = moves.mood(name, k)
    m.update(
        grin=min(0.72, m["grin"]),
        lift=min(0.65, m["lift"]),
        jaw=min(0.55, m["jaw"]),
        squint=min(0.28, m["squint"]),
        skew=max(-0.45, min(0.45, m["skew"])),
    )
    return {**m, **more}


def hand_frame(S, who, q, g, reach=0.088, palm=0.030):
    """Exact world Matrix aligned inside the curled hand from S.bone (never m.state)."""
    bm = S.bone(who, f"hand{q}", g)
    r = bm.to_3x3().normalized()
    hd = (r @ (J[f"ha{q}"] - J[f"wr{q}"])).normalized()
    hp = r @ Vector((0.0, -1.0, 0.0))
    hp = (hp - hd * hp.dot(hd)).normalized()
    ax = hd.cross(hp).normalized()
    wr = bm @ J[f"wr{q}"]
    return Matrix.Translation(wr + hd * reach + hp * palm) @ Matrix((ax, hd, ax.cross(hd))).transposed().to_4x4()


def attach_dumbbell(S, who, q="R", kg=7, name="bell", move=None):
    """Attach a hex dumbbell cleanly inside `who`'s hand (prefers move.dumbbell for supinated curls)."""
    d = Q.dumbbell(kg, name)
    S.move(d.root, (lambda g: move.dumbbell(q, g)) if move is not None else (lambda g: hand_frame(S, who, q, g)))
    return d


def attach_barbell(S, who, plates=(20, 10), name="bar"):
    """Attach a barbell between `who`'s left and right S.bone hand frames."""
    b = Q.barbell(plates, name)

    def at(g):
        p_r = hand_frame(S, who, "R", g).translation
        p_l = hand_frame(S, who, "L", g).translation
        mid = (p_r + p_l) * 0.5
        ax = (p_l - p_r).normalized()
        up = Vector((0.0, 0.0, 1.0))
        fwd = ax.cross(up).normalized()
        up = fwd.cross(ax).normalized()
        return Matrix.Translation(mid) @ Matrix((ax, fwd, up)).transposed().to_4x4()

    S.move(b.root, at)
    return b


def attach_bottle(S, who, q="R", name="bottle", color=(0.08, 0.28, 0.38)):
    bt = Q.bottle(color=color, name=name, style="sport")
    hold = Matrix.Translation((0.0, -0.02, -0.10)) @ Matrix.Rotation(math.radians(8), 4, "X")
    S.move(bt.root, lambda g: hand_frame(S, who, q, g, reach=0.082, palm=0.026) @ hold)
    return bt


def bio_mats(tag):
    """Consistent biological shader palette tagged per stage."""
    Q.tag(tag)
    return {
        "artery": Q.grain(
            f"art_wall_{tag}",
            (0.32, 0.032, 0.028),
            (0.58, 0.11, 0.085),
            scale=12,
            bump=0.45,
            dist=0.008,
            rough=0.32,
            coat=0.65,
        ),
        "artery_in": Q.grain(
            f"art_in_{tag}",
            (0.30, 0.022, 0.020),
            (0.56, 0.085, 0.065),
            scale=7,
            bump=0.52,
            dist=0.015,
            rough=0.28,
            coat=0.75,
        ),
        "vein": Q.grain(
            f"vein_wall_{tag}",
            (0.08, 0.16, 0.34),
            (0.18, 0.30, 0.56),
            scale=10,
            bump=0.32,
            dist=0.006,
            rough=0.30,
            coat=0.68,
        ),
        "vein_in": Q.grain(
            f"vein_in_{tag}",
            (0.07, 0.12, 0.28),
            (0.16, 0.25, 0.48),
            scale=8,
            bump=0.38,
            dist=0.012,
            rough=0.26,
            coat=0.75,
        ),
        "muscle": Q.grain(
            f"mus_{tag}",
            (0.28, 0.026, 0.022),
            (0.56, 0.095, 0.065),
            scale=24,
            axis=(1.0, 6.0, 6.0),
            bump=0.55,
            dist=0.008,
            rough=0.38,
            coat=0.42,
        ),
        "rbc": Q.col(f"rbc_{tag}", (0.64, 0.028, 0.024), rough=0.22, coat=0.82),
        "rbc_dark": Q.col(f"rbc_dark_{tag}", (0.34, 0.016, 0.030), rough=0.24, coat=0.78),
        "fluid": Q.col(f"fluid_{tag}", (0.98, 0.88, 0.50), rough=0.05, coat=1.0, alpha=0.68, glow=0.75),
        "fat": Q.grain(
            f"fat_{tag}",
            (0.72, 0.58, 0.22),
            (0.92, 0.78, 0.38),
            scale=18,
            bump=0.48,
            dist=0.008,
            rough=0.44,
            coat=0.38,
        ),
        "valve": Q.col(f"valve_{tag}", (0.62, 0.74, 0.90), rough=0.18, coat=0.55, alpha=0.44, glow=0.04),
        "cap_wall": Q.col(f"cap_wall_{tag}", (0.76, 0.42, 0.36), rough=0.24, coat=0.65, alpha=0.42, glow=0.18),
        "skin_under": Q.grain(
            f"skin_under_{tag}",
            (0.54, 0.30, 0.22),
            (0.74, 0.48, 0.36),
            scale=32,
            bump=0.28,
            dist=0.004,
            rough=0.52,
        ),
        "bone": Q.col(f"bone_{tag}", (0.72, 0.66, 0.56), rough=0.55),
    }


def make_rbc_mesh(name, mat):
    """Biconcave disc red blood cell mesh (oriented with axis along Z, radius 1.0)."""
    prof = [(0.0, 0.11), (0.28, 0.12), (0.55, 0.20), (0.78, 0.28), (0.93, 0.22), (1.0, 0.0)]
    prof = prof + [(r, -z) for r, z in prof[-2::-1]]
    n, v, f = 20, [], []
    for r, z in prof:
        v += [(r * math.cos(TAU * k / n), r * math.sin(TAU * k / n), z) for k in range(n)]
    for i in range(len(prof) - 1):
        f += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
    ob = R.mesh_from(name, v, f, mat)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    me = ob.data
    bpy.data.objects.remove(ob)
    return me


def spawn_rbc_instances(name_prefix, count, mesh):
    objs = []
    for i in range(count):
        ob = bpy.data.objects.new(f"{name_prefix}_{i}", mesh)
        bpy.context.collection.objects.link(ob)
        objs.append(ob)
    return objs


def macro_skin_mat(name, skin_hex="#c68e6b", vein_col=(0.03, 0.14, 0.24), wet=0.22):
    """Realistic macro forearm skin driven by vertex attribute 'vein_col' (blue-green tint under raised cords)."""
    base_c = R.hexlin(skin_hex)

    def make(n):
        m, nt, p = R._nodes(n)
        attr = nt.nodes.new("ShaderNodeAttribute")
        attr.attribute_name = "vein_col"
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs["A"].default_value = (*base_c, 1.0)
        mx.inputs["B"].default_value = (
            base_c[0] * 0.28 + vein_col[0] * 0.72,
            base_c[1] * 0.30 + vein_col[1] * 0.70,
            base_c[2] * 0.28 + vein_col[2] * 0.72,
            1.0,
        )
        nt.links.new(attr.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs["Result"], p.inputs["Base Color"])
        p.inputs["Subsurface Weight"].default_value = 0.42
        p.inputs["Subsurface Scale"].default_value = 0.010
        p.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.20)
        p.inputs["Roughness"].default_value = 0.44 - 0.14 * wet
        p.inputs["Coat Weight"].default_value = wet
        p.inputs["Coat Roughness"].default_value = 0.26
        vec = R._coords(nt, (1.0, 1.0, 1.0), "Object")
        pores = R._noise(nt, vec, 280.0, 4.0, 0.65)
        lines = R._noise(nt, R._coords(nt, (1.2, 4.5, 4.5), "Object"), 90.0, 3.0, 0.55)
        mix_h = nt.nodes.new("ShaderNodeMath")
        mix_h.operation = "MULTIPLY_ADD"
        mix_h.inputs[1].default_value = 0.65
        nt.links.new(pores, mix_h.inputs[0])
        nt.links.new(lines, mix_h.inputs[2])
        R._bump(nt, p, mix_h.outputs[0], 0.28, 0.00055)
        return m

    return Q.mat(name, make)


def _vein_profile(u, th, th_c, w=0.14, u0=0.05, u1=0.95):
    """Gaussian ridge across angle `th`, faded gently at wrist and elbow ends."""
    d = math.atan2(math.sin(th - th_c), math.cos(th - th_c))
    end = st((u - u0) / 0.08) * st((u1 - u) / 0.08)
    return math.exp(-(d / w) ** 2) * end


def build_forearm_macro(
    S,
    tag,
    *,
    skin_hex="#d6a07d",
    muscle_fn=None,
    vein_fn=None,
    wipe_fn=None,
    hairs=True,
    wet=0.22,
    length=0.34,
    at=(0.0, 0.0, 0.0),
    rot_xyz=(0.0, 0.0, 0.0),
):
    """High-res sculpted forearm along +X (x=0 wrist, x=length elbow), inner vein surface facing -Y/+Z.

    Shape keys driven smoothly:
      - muscle: flexor muscle belly rounds up underneath
      - veins:  two branching blue-green cords lift against the skin
      - wiped:  lowers the middle section (u=0.22..0.62) flat while upper cord remains full (for C10/C12!)
    Returns NS-like dict: root, ob, vein_path_main(u), vein_path_side(u).
    """
    Q.tag(tag)
    nx, nt = 96, 64
    xs = np.linspace(0.0, length, nx)
    ths = np.linspace(0.0, TAU, nt, endpoint=False)

    def radius(u):
        # Realistic tapered human forearm: slender oval wrist -> thick flexor belly -> elbow joint
        rx = lerp(0.029, 0.053, st(u / 0.72) ** 0.85) - 0.004 * st((u - 0.82) / 0.18)
        rz = lerp(0.021, 0.044, st(u / 0.68) ** 0.80) - 0.003 * st((u - 0.82) / 0.18)
        return rx, rz

    def main_th(u):
        # Inner forearm faces -Y (theta around pi) tilted slightly up toward +Z camera
        return math.pi - 0.14 + 0.15 * math.sin(u * 4.2 + 0.3)

    def side_th(u):
        return math.pi + 0.28 - 0.14 * math.sin(u * 3.8 - 0.5)

    base_v, mus_v, vein_v, wipe_v, vcol = [], [], [], [], []
    hair_pts = []
    rnd = R.rng(42)

    for i, x in enumerate(xs):
        u = float(x / length)
        ry, rz = radius(u)
        m_env = math.sin(math.pi * clamp((u - 0.10) / 0.82)) ** 1.15
        for j, th in enumerate(ths):
            cy, sz = math.cos(th), math.sin(th)
            # Slight anatomical flattening on inner forearm (-Y)
            p = Vector((x, ry * cy, rz * sz))
            n = Vector((0.0, cy / ry, sz / rz)).normalized()
            base_v.append(p)

            # Muscle belly bulge centered on inner forearm (-Y, cos(th) < 0)
            m_ang = max(0.0, -math.cos(th)) ** 1.6
            mus_v.append(p + n * (0.0135 * m_env * m_ang))

            # Two branching blue-green cords along inner forearm
            v1 = _vein_profile(u, th, main_th(u), w=0.095, u0=0.04, u1=0.96)
            v2 = _vein_profile(u, th, side_th(u), w=0.082, u0=0.10, u1=0.88)
            # Small connecting fork between main and side veins
            br_th = lerp(main_th(0.45), side_th(0.45), clamp((u - 0.34) / 0.24))
            v3 = _vein_profile(u, th, br_th, w=0.065, u0=0.33, u1=0.58) * 0.72
            vh = max(v1, v2 * 0.88, v3)
            vein_v.append(p + n * (0.0058 * vh))

            # Wiped state: flatten the middle section of the main vein between fingertip & thumb (u in 0.20..0.60)
            mid_flat = st((u - 0.18) / 0.06) * (1.0 - st((u - 0.56) / 0.07))
            wipe_v.append(p - n * (0.0058 * max(v1, v3) * mid_flat))
            vcol.append(clamp(vh * 1.25))

            if hairs and 0.06 < u < 0.94 and j % 3 == 0 and i % 3 == 0 and cy < 0.55 and rnd.random() < 0.58:
                ln = rnd.uniform(0.0055, 0.0105)
                d = Vector((0.75, cy * 0.28 + rnd.uniform(-0.1, 0.1), sz * 0.35 + rnd.uniform(-0.08, 0.08))).normalized()
                hair_pts.append((p + n * 0.0002, p + n * 0.0018 + d * ln))

    faces = [
        (i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j)
        for i in range(nx - 1)
        for j in range(nt)
    ]
    skin_m = macro_skin_mat(f"macro_skin_{tag}", skin_hex, wet=wet)
    ob = R.mesh_from(f"forearm_{tag}", [tuple(p) for p in base_v], faces, skin_m)
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    attr = ob.data.attributes.new("vein_col", "FLOAT", "POINT")
    attr.data.foreach_set("value", np.array(vcol, dtype=np.float32))

    # Add palm/wrist stump and bicep start so edges never look chopped off
    root = Q.empty(f"arm_root_{tag}", at)
    root.rotation_euler = Euler(rot_xyz, "XYZ")
    ob.parent = root

    k_cap = Q.Kit()
    k_cap.ball((-0.032, 0.0, -0.002), 0.036, skin_m, 16, (1.45, 0.88, 0.62))
    k_cap.ball((length + 0.018, 0.0, 0.002), 0.056, skin_m, 16, (1.30, 0.96, 0.82))
    k_cap.ob(f"arm_caps_{tag}", root)

    # Shape keys
    ob.shape_key_add(name="Basis")
    sk_m = ob.shape_key_add(name="muscle")
    sk_v = ob.shape_key_add(name="veins")
    sk_w = ob.shape_key_add(name="wiped")
    sk_m.data.foreach_set("co", np.array([c for p in mus_v for c in p], dtype=np.float32))
    sk_v.data.foreach_set("co", np.array([c for p in vein_v for c in p], dtype=np.float32))
    sk_w.data.foreach_set("co", np.array([c for p in wipe_v for c in p], dtype=np.float32))

    if muscle_fn:
        S.value(sk_m, "value", muscle_fn)
    if vein_fn:
        S.value(sk_v, "value", vein_fn)
    if wipe_fn:
        S.value(sk_w, "value", wipe_fn)

    # Tiny arm hairs
    if hairs and hair_pts:
        kh = Q.Kit()
        hm = Q.col(f"arm_hair_{tag}", (0.045, 0.030, 0.020), rough=0.55)
        for p0, p1 in hair_pts:
            mid = p0.lerp(p1, 0.55) + Vector((0.0, 0.0, 0.0005))
            kh.tube([p0, mid, p1], 0.00028, hm, n=3, radii=[1.0, 0.72, 0.25])
        h_ob = kh.ob(f"arm_hairs_{tag}", root)
        h_ob.visible_shadow = False

    def surface_pt(u, th_fn, lift=0.0):
        ry, rz = radius(u)
        th = th_fn(u)
        cy, sz = math.cos(th), math.sin(th)
        p = Vector((u * length, ry * cy, rz * sz))
        n = Vector((0.0, cy / ry, sz / rz)).normalized()
        return root.matrix_world @ (p + n * lift)

    return {
        "root": root,
        "ob": ob,
        "main_pt": lambda u, lift=0.0: surface_pt(u, main_th, lift),
        "side_pt": lambda u, lift=0.0: surface_pt(u, side_th, lift),
        "length": length,
    }


def finger_mesh(name, skin_hex="#bd8968", nail_hex="#e6cfc2", lace_cuff=False):
    """Sculpted realistic pressing/wiping hand finger + subtle nail (tip at origin pointing -Z -> press along +Z)."""
    skin_m = Q.col(f"f_skin_{name}", R.hexlin(skin_hex), rough=0.40, coat=0.14)
    nail_m = Q.col(f"f_nail_{name}", R.hexlin(nail_hex), rough=0.18, coat=0.72)
    k = Q.Kit()
    k.tube(
        [(0.0, 0.0, 0.008), (0.0, 0.002, 0.032), (0.0, 0.008, 0.068), (0.0, 0.014, 0.115)],
        0.0088,
        skin_m,
        n=14,
        radii=[0.85, 1.0, 1.06, 1.18],
    )
    k.ball((0.0, 0.0, 0.008), 0.0082, skin_m, 12, (0.95, 0.88, 1.08))
    k.box((0.010, 0.0028, 0.012), (0.0, 0.0076, 0.013), nail_m, 0.0018)
    if lace_cuff:
        lace_m = Q.col(f"lace_{name}", (0.86, 0.83, 0.76), rough=0.82)
        wool_m = Q.col(f"wool_{name}", (0.04, 0.035, 0.045), rough=0.88)
        k.lathe(
            [(0.022, 0.088), (0.044, 0.095), (0.046, 0.112), (0.026, 0.118)],
            lace_m,
            (0.0, 0.012, 0.0),
            "Z",
            24,
        )
        k.lathe(
            [(0.038, 0.115), (0.052, 0.155), (0.058, 0.240)],
            wool_m,
            (0.0, 0.012, 0.0),
            "Z",
            24,
        )
    return k.ob(name)


def gym_backdrop_people(S):
    """Alive, non-overlapping background gym members far from camera center."""
    # Treadmill runner is already spawned by places.gym(people=True) at (3.3, -1.75)
    # Add a rower/lifter far right-back and a seated stretcher far left-back
    m1 = moves.curl(S.film[0], reps=6, sides="RL", alternate=True, tempo=(28, 22), effort=0.4, at=(2.0, 2.55, 0.0), yaw=-145, size=0.95)
    S.person(
        "bg_lifter",
        extra=True,
        look={"build": "woman", "skin": "#8a5a3c", "hair": "#16100d", "hairdo": "ponytail", "top": "tee:#4d6b5e", "bottom": "leggings:#1e2024", "shoes": "runners:#e0ddd5"},
        seed=19,
        size=0.95,
        **m1,
    )
    m2 = moves.stand("waiting", seed=23, at=(-2.15, 2.50, 0.0), yaw=155, size=1.0)
    S.person(
        "bg_member",
        extra=True,
        look={"build": "man", "skin": "#cf9a76", "hair": "#3b2c22", "top": "hoodie:#3c434d", "bottom": "joggers:#202328", "shoes": "sneakers:#dedad2"},
        seed=23,
        size=1.0,
        **m2,
    )
    return m1, m2


def setup_macro_lighting(S, center=(0.17, 0.0, 0.0), key_warm=5.2, rim_cool=4.2):
    """Clean macro studio-style gym key/rim lighting with grazing angle to sculpt vein ridges."""
    cx, cy, cz = center
    # Grazing warm key from upper-left to cast crisp soft shadows behind bulging cords
    places.soft((cx - 0.16, cy - 0.55, cz + 0.36), center, key_warm, (1.0, 0.85, 0.66), 0.30)
    places.soft((cx + 0.24, cy + 0.42, cz + 0.20), center, rim_cool, (0.48, 0.72, 1.0), 0.28)
    places.soft((cx - 0.26, cy - 0.20, cz - 0.22), center, key_warm * 0.28, (1.0, 0.84, 0.66), 0.42)
