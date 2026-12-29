"""Anatomical cutaway stages for `skater`: inner ear semicircular canals (C03) & contracting muscle fibers (C10)."""
import math

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, grain, mat, put
from skater_kit import FPS, ease, ease5, glow_mat, lerp, soft_emission


def _inner_world(S, bg=(0.012, 0.018, 0.028), exp=0.25):
    S.world = bg
    S.sky(bg, 1.0)
    S.exposure = exp
    S.far = 40.0
    S.near = 0.005
    S.inside = True


def _ear_light(at, look, power, color, size=0.8):
    li = bpy.data.lights.new("ear_li", "AREA")
    li.energy, li.color, li.size = power, color, size
    ob = put("ear_li", li, None, at)
    R.aim(ob, look)
    return ob


def _canal_mat(name, tint=(0.66, 0.86, 0.96), alpha=0.28):
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        gl = nt.nodes.new("ShaderNodeBsdfPrincipled")
        gl.inputs["Base Color"].default_value = (*tint, 1.0)
        gl.inputs["Roughness"].default_value = 0.08
        gl.inputs["Coat Weight"].default_value = 0.9
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*tint, 1.0)
        em.inputs["Strength"].default_value = 0.55
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.30
        mix1 = nt.nodes.new("ShaderNodeMixShader")
        mix1.inputs["Fac"].default_value = alpha
        mix2 = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(gl.outputs[0], mix1.inputs[1])
        nt.links.new(em.outputs[0], mix1.inputs[2])
        nt.links.new(lw.outputs["Fresnel"], mix2.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix2.inputs[1])
        nt.links.new(mix1.outputs[0], mix2.inputs[2])
        nt.links.new(mix2.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return mat(name, make)


def c03ear(S):
    """Inside the inner ear: three orthogonal translucent semicircular canals, swirling endolymph fluid,
    translucent jelly cupula gate bending fine hair cell cilia, and faint fading neural signal on 'adapt'."""
    if S.ghost:
        S.track("ampulla", lambda _g: Vector((0.20, 0.0, 0.0)))
        S.track("ear_mid", lambda _g: Vector((0.08, 0.0, -0.02)))
        return
    Q.tag(S.name)
    _inner_world(S, bg=(0.015, 0.012, 0.020), exp=0.18)

    f_start = S.f("C03", "inner")
    f_adapt = S.f("C03", "adapt")
    f_end = S.f("C03", 1.0)

    # Warm temporal bone alcove well behind the inner ear (open toward camera at -y!)
    bone_m = grain("temporal_bone", (0.28, 0.21, 0.17), (0.44, 0.34, 0.27), scale=9.0, bump=0.55, dist=0.015, rough=0.68)
    bk = Kit()
    bk.ball((0, 1.85, 0), 1.65, bone_m, 28, (1.6, 0.55, 1.35))
    # Subtle inner cavity rim framing behind canals (all y >= 0.45 so front is 100% clear)
    for i in range(12):
        a = i * math.tau / 12
        bk.ball((1.05 * math.cos(a), 0.72, 0.96 * math.sin(a)), 0.26 + 0.05 * (i % 3), bone_m, 12, (1.15, 0.52, 1.15))
    bk.ob("bone_cavity")

    # Vestibule hub + three orthogonal semicircular canals
    canal_m = _canal_mat("canal_wall", (0.68, 0.90, 1.0), alpha=0.55)
    fluid_m = glow_mat("fluid_mote", (0.22, 0.86, 1.0), strength=4.5, alpha=0.92)
    amp_m = _canal_mat("ampulla_glass", (0.82, 0.94, 1.0), alpha=0.45)

    root = empty("labyrinth")
    k = Kit()
    # Central vestibule chamber
    k.ball((0.0, 0.0, -0.05), 0.17, canal_m, 22, (1.15, 0.95, 1.15))
    # Tiny cochlea spiral hint on bottom-right for instant anatomical readability
    c_pts = []
    for t in np.linspace(0, 1, 56):
        ang = t * math.tau * 2.15
        rad = 0.20 * (1.0 - 0.72 * t)
        c_pts.append((0.26 + rad * math.cos(ang), -0.02 + 0.08 * t, -0.22 + rad * math.sin(ang)))
    k.tube(c_pts, 0.036, canal_m, n=12, radii=[1.0 - 0.68 * t for t in np.linspace(0, 1, 56)])

    # Three semicircular canals in local frames
    canal_defs = [
        ("lat", Matrix.Rotation(math.radians(8), 4, "X"), 0.30, 0.044),                                               # lateral (horizontal)
        ("sup", Matrix.Rotation(math.radians(82), 4, "X") @ Matrix.Rotation(math.radians(32), 4, "Z"), 0.32, 0.042),   # superior (vertical)
        ("pos", Matrix.Rotation(math.radians(84), 4, "X") @ Matrix.Rotation(math.radians(-58), 4, "Z"), 0.30, 0.040),  # posterior
    ]
    canal_paths = []
    for cname, mx, rad, tube_r in canal_defs:
        pts = []
        for a in np.linspace(-0.25, math.pi * 1.15, 36):
            p = mx @ Vector((rad * math.cos(a) - rad * 0.32, rad * math.sin(a) + 0.02, 0.0))
            pts.append(p)
        k.tube(pts, tube_r, canal_m, n=14, close=False)
        # Ampulla bulge right near vestibule on lateral canal (hero focal point!)
        amp_p = pts[3]
        k.ball(amp_p, tube_r * 1.55, amp_m, 16)
        canal_paths.append((cname, pts, rad, mx))
    ob_lab = k.ob("canals", root)
    ob_lab.visible_shadow = False

    # Clear fluid tracer beads swirling through ALL 3 canals + slowing slightly as ear adapts
    for cidx, (cname, pts, _rad, _mx) in enumerate(canal_paths):
        n_pts = len(pts)
        n_beads = 16 if cname == "lat" else 11
        for bi in range(n_beads):
            b = Kit().ball((0, 0, 0), 0.015 if cname == "lat" else 0.012, fluid_m, 10, (1.7, 0.85, 0.85)).ob(f"mote_{cname}_{bi}", root)
            b.visible_shadow = False
            ph0 = bi / n_beads

            def move_mote(g, pts=pts, n_pts=n_pts, ph0=ph0, cidx=cidx, bi=bi):
                u_t = (g - f_start) / max(1.0, f_end - f_start)
                # Fast swirl early, smoothly slows down on 'adapt'
                spd = 0.65 * (1.0 - 0.55 * ease((g - f_adapt) / 18.0))
                s = (ph0 + (g - f_start) / FPS * spd * (0.95 if cidx == 0 else 0.65)) % 1.0
                idx = s * (n_pts - 1)
                i0 = int(idx) % n_pts
                i1 = min(n_pts - 1, i0 + 1)
                p0, p1 = pts[i0], pts[i1]
                pos = p0.lerp(p1, idx - int(idx))
                tan = (p1 - p0).normalized() if (p1 - p0).length > 1e-5 else Vector((1, 0, 0))
                sc = 0.8 + 0.35 * math.sin(u_t * math.pi * 2.0 + bi)
                return Matrix.Translation(pos) @ tan.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Scale(sc, 4)

            S.move(b, move_mote, scale=True)

    # Translucent jelly cupula gate + fine hair cell cilia bending in fluid flow
    cupula_m = glow_mat("cupula_jelly", (1.0, 0.64, 0.30), strength=2.2, alpha=0.58)
    hair_m = glow_mat("hair_cilia", (1.0, 0.86, 0.42), strength=3.4, alpha=0.95)
    base_m = col("crista_base", (0.58, 0.24, 0.22), rough=0.45)

    # Crista mound at base of lateral ampulla
    amp_center = canal_paths[0][1][3]
    cup_root = empty("cupula_rig", parent=root)
    cup_root.location = amp_center
    Kit().ball((0, 0, -0.025), 0.036, base_m, 14, (1.1, 0.9, 0.65)).ob("crista", cup_root)

    # Cupula gate (flexes back toward neutral as signal adapts)
    cup_ob = Kit().ball((0, 0, 0.025), 0.032, cupula_m, 16, (0.42, 0.95, 1.85)).ob("cupula_gate", cup_root)
    cup_ob.visible_shadow = False

    def cup_mx(g):
        # Deflects strongly when swirling starts, settles partially back on 'adapt'
        bent = 0.62 * ease((g - f_start + 5) / 14.0) * (1.0 - 0.45 * ease((g - f_adapt + 4) / 18.0))
        bent += 0.06 * math.sin((g - f_start) / FPS * 7.0)
        return Matrix.Translation(amp_center) @ Matrix.Rotation(bent, 4, "Y")

    S.move(cup_ob, cup_mx)

    # Hair cell cilia inside cupula
    hk = Kit()
    for hi in range(9):
        hx = -0.018 + 0.036 * (hi / 8.0)
        hy = 0.014 * math.sin(hi * 1.7)
        hk.tube([(hx, hy, -0.012), (hx * 0.8, hy, 0.045)], 0.0028, hair_m, n=6)
    h_ob = hk.ob("hair_cells", cup_root)
    h_ob.visible_shadow = False
    S.move(h_ob, cup_mx)

    # Vestibular nerve branch leaving ampulla toward the right, carrying fading pulses on 'adapt'
    nerve_pts = [amp_center + Vector((0.0, 0.01, -0.03)), Vector((0.36, 0.03, -0.10)), Vector((0.68, 0.08, -0.08)), Vector((0.98, 0.14, 0.04))]
    nerve_m = col("nerve_sheath", (0.82, 0.72, 0.56), rough=0.45)
    Kit().tube(nerve_pts, 0.022, nerve_m, n=12, radii=[0.9, 1.0, 1.1, 1.2]).ob("vestibular_nerve", root)

    pulse_m = glow_mat("nerve_pulse", (1.0, 0.82, 0.28), strength=6.0, alpha=0.95)
    soft_emission(pulse_m, lambda g: lerp(7.0, 1.4, ease5((g - f_adapt + 6) / 18.0)), S)
    for pi in range(5):
        p_ob = Kit().ball((0, 0, 0), 0.018, pulse_m, 10, (1.8, 0.9, 0.9)).ob(f"pulse_{pi}", root)
        p_ob.visible_shadow = False

        def pulse_mx(g, pi=pi):
            u = ((g - f_start) / FPS * 1.45 + pi / 5.0) % 1.0
            t = u * (len(nerve_pts) - 1)
            i0 = int(t)
            i1 = min(len(nerve_pts) - 1, i0 + 1)
            pos = nerve_pts[i0].lerp(nerve_pts[i1], t - i0)
            tan = (nerve_pts[i1] - nerve_pts[i0]).normalized()
            sc = lerp(1.15, 0.48, ease5((g - f_adapt + 6) / 18.0))
            return Matrix.Translation(pos) @ tan.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Scale(sc, 4)

        S.move(p_ob, pulse_mx, scale=True)

    # Gentle organic head-tilt drift on entire labyrinth
    S.move(root, lambda g: Matrix.Rotation(0.08 * math.sin((g - f_start) / FPS * 1.8), 4, "Z"))

    _ear_light((-0.8, -1.3, 0.9), (0.08, 0.0, -0.02), 6.5, (1.0, 0.86, 0.68), 0.9)
    _ear_light((1.1, 0.4, 0.7), (0.0, 0.0, 0.0), 4.8, (0.45, 0.82, 1.0), 1.0)
    _ear_light((0.2, -0.9, -0.8), (0.0, 0.0, 0.0), 3.0, (1.0, 0.56, 0.36), 0.7)

    # Track ampulla for macro camera framing
    S.track("ampulla", lambda _g: amp_center)
    S.track("ear_mid", lambda _g: Vector((0.08, 0.0, -0.02)))


def c10muscle(S):
    """Inside Maya's shoulder/arm muscle: striated crimson fibers with warm sarcomere bands contracting inward
    and hauling the arm bone inward against outward centrifugal pull."""
    S.track("muscle_mid", lambda _g: Vector((0.0, 0.0, 0.0)))
    if S.ghost:
        return
    Q.tag(S.name)
    _inner_world(S, bg=(0.022, 0.008, 0.008), exp=0.14)

    f0 = S.f("C10", "because")
    f1 = S.f("C10", "want")

    # Muscle fascia alcove behind bundles
    wall_m = grain("fascia_bg", (0.14, 0.028, 0.024), (0.28, 0.055, 0.045), scale=6.0, bump=0.45, dist=0.02, rough=0.55)
    Kit().box((3.2, 0.25, 3.2), (0, 0.58, 0), wall_m).ob("fascia_back")

    fiber_m = grain("striated_fiber", (0.34, 0.045, 0.036), (0.68, 0.14, 0.08), scale=28.0, axis=(14, 1, 1), bump=0.5, dist=0.008, rough=0.38, coat=0.35)
    band_m = glow_mat("sarcomere_glow", (1.0, 0.56, 0.18), strength=3.6, alpha=0.92)
    tendon_m = grain("tendon_cord", (0.62, 0.57, 0.52), (0.82, 0.77, 0.71), scale=12.0, axis=(1, 4, 4), bump=0.25, dist=0.005, rough=0.42)
    bone_m = grain("arm_bone", (0.68, 0.63, 0.55), (0.84, 0.78, 0.69), scale=8.0, bump=0.3, dist=0.006, rough=0.46)

    soft_emission(band_m, lambda g: lerp(2.2, 7.2, ease((g - f0) / max(1.0, f1 - f0))), S)

    # Bone anchor on left (-x) being pulled inward toward body (-x direction)
    bone_ob = Kit().tube([(-0.92, 0, -0.58), (-0.92, 0, 0.58)], 0.11, bone_m, n=18).ob("humerus_bone")
    S.move(bone_ob, lambda g: Matrix.Translation((lerp(0.18, -0.08, ease5((g - f0) / max(1.0, f1 - f0))), 0, 0)))

    # Parallel contracting fiber bundles along X axis (pulling inward to the left)
    rnd = R.rng(42)
    n_rows = 7
    for i in range(n_rows):
        z = -0.44 + i * (0.88 / (n_rows - 1))
        y = 0.08 * math.sin(i * 1.9)
        r = 0.048 + rnd.uniform(-0.006, 0.008)

        # Left tendon + contracting belly + right sliding myosin/actin filaments
        fb_root = empty(f"bundle_{i}")
        k = Kit()
        k.tube([(-0.82, y, z), (-0.42, y, z)], r * 0.62, tendon_m, n=12, radii=[0.9, 1.0])
        k.tube([(-0.42, y, z), (0.42, y, z)], r * 1.15, fiber_m, n=14, radii=[0.85, 1.25, 1.25, 0.85])
        k.tube([(0.42, y, z), (0.86, y, z)], r * 0.62, tendon_m, n=12, radii=[1.0, 0.9])
        # Glowing sarcomere cross-bands that brighten & compress as fibers shorten
        for bi in range(6):
            bx = -0.34 + bi * 0.136
            k.lathe([(r * 1.22, -0.008), (r * 1.28, 0.0), (r * 1.22, 0.008)], band_m, (bx, y, z), axis="X", n=14)
        ob = k.ob(f"fiber_{i}", fb_root)

        def pull_mx(g, z=z, i=i):
            u = ease5((g - f0) / max(1.0, f1 - f0))
            sx = lerp(1.08, 0.82, u)
            sy = lerp(0.95, 1.16, u)
            vib = 0.008 * math.sin((g - f0) / FPS * 28.0 + i * 1.7) * u
            tx = lerp(0.08, -0.10, u)
            return Matrix.Translation((tx, vib, 0)) @ Matrix.Diagonal((sx, sy, sy, 1.0))

        S.move(ob, pull_mx, scale=True)

    # Small glowing force arrows pulling inward (-x)
    arr_m = glow_mat("pull_arrow", (1.0, 0.78, 0.25), strength=5.5, alpha=0.92)
    for ai, az in enumerate((-0.26, 0.0, 0.26)):
        ak = Kit().lathe([(0, 0), (0.018, 0), (0.018, 0.16), (0.045, 0.16), (0, 0.26)], arr_m, axis="X", n=16)
        a_ob = ak.ob(f"in_arrow_{ai}")
        a_ob.visible_shadow = False
        S.move(
            a_ob,
            lambda g, az=az, ai=ai: Matrix.Translation((0.55 - 0.55 * (((g - f0) / FPS * 1.1 + ai * 0.33) % 1.0), -0.19, az))
            @ Matrix.Rotation(math.pi, 4, "Z"),
        )

    _ear_light((-0.8, -1.5, 0.9), (0, 0, 0), 14.0, (1.0, 0.78, 0.56), 1.3)
    _ear_light((1.2, -0.7, 0.6), (0, 0, 0), 9.0, (0.48, 0.72, 1.0), 1.1)
