"""Deep space stages for `skater`:
- c13: giant star with real granulation and limb darkening; the core falls in while the outer layers blow off as torn gas.
- c14city: city-sized neutron star above a coastal city at night, for scale.
- c14pulsar: the Crab pulsar in slow motion inside its gas filaments: tilted magnetic axis, two soft beams, field lines.
  The real 30 turns a second would strobe on a 30 fps screen, so the label carries the number and the star turns slowly."""
import math

import bpy
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, mat, put
from skater_kit import (
    FPS,
    ease,
    ease5,
    ghost_mat,
    glow_mat,
    lerp,
)


def _space_world(S, exp=0.20, far=400.0):
    S.world = (0.002, 0.003, 0.008)
    S.sky((0.002, 0.003, 0.008), 1.0)
    S.exposure = exp
    S.far = far
    S.near = 0.02


def _starfield(name="stars", count=260, r_min=45.0, r_max=95.0, seed=13):
    rnd = R.rng(seed)
    k = Kit()
    palette = [
        glow_mat(f"{name}_w", (0.94, 0.96, 1.0), strength=4.2),
        glow_mat(f"{name}_b", (0.62, 0.80, 1.0), strength=4.8),
        glow_mat(f"{name}_y", (1.0, 0.84, 0.58), strength=3.8),
    ]
    for i in range(count):
        th = rnd.uniform(0, math.tau)
        ph = math.acos(rnd.uniform(-0.92, 0.92))
        rad = rnd.uniform(r_min, r_max)
        p = (rad * math.sin(ph) * math.cos(th), rad * math.sin(ph) * math.sin(th), rad * math.cos(ph))
        sz = rnd.uniform(0.06, 0.22) * (rad / 65.0)
        k.ball(p, sz, palette[i % 3], 6)
    ob = k.ob(name)
    ob.visible_shadow = False
    return ob


def _noise_mat(name, stops, *, strength=1.2, scale=3.0, detail=9.0, ridged=False, limb=0.0, alpha=None, squash=(1, 1, 1)):
    """Emission driven by noise in object space. limb = darkening at the rim; alpha = (from, to) noise range that turns opaque."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        new, link = nt.nodes.new, nt.links.new
        out, em = new("ShaderNodeOutputMaterial"), new("ShaderNodeEmission")
        tc, mp, ns, ramp = new("ShaderNodeTexCoord"), new("ShaderNodeMapping"), new("ShaderNodeTexNoise"), new("ShaderNodeValToRGB")
        mp.inputs["Scale"].default_value = squash
        for k, v in (("Scale", scale), ("Detail", detail), ("Roughness", 0.6), ("Distortion", 0.5)):
            ns.inputs[k].default_value = v
        cr = ramp.color_ramp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (at, c) in zip(cr.elements, stops, strict=True):
            e.position, e.color = at, (*c, 1.0)
        link(tc.outputs["Object"], mp.inputs[0])
        link(mp.outputs[0], ns.inputs["Vector"])
        fac = ns.outputs["Fac"]
        if ridged:                                                   # threads run where the noise crosses 0.5; a broad noise makes them patchy
            sub, ab, thin, patch, pr, mm = (new(x) for x in ("ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMapRange", "ShaderNodeTexNoise", "ShaderNodeMapRange", "ShaderNodeMath"))
            sub.operation, ab.operation, mm.operation = "SUBTRACT", "ABSOLUTE", "MULTIPLY"
            sub.inputs[1].default_value = 0.5
            thin.inputs["From Min"].default_value, thin.inputs["From Max"].default_value = 0.0, 0.075
            thin.inputs["To Min"].default_value, thin.inputs["To Max"].default_value = 1.0, 0.0
            patch.inputs["Scale"].default_value, patch.inputs["Detail"].default_value = scale * 0.45, 3.0
            pr.inputs["From Min"].default_value, pr.inputs["From Max"].default_value = 0.36, 0.62
            link(fac, sub.inputs[0])
            link(sub.outputs[0], ab.inputs[0])
            link(ab.outputs[0], thin.inputs[0])
            link(mp.outputs[0], patch.inputs["Vector"])
            link(patch.outputs["Fac"], pr.inputs[0])
            link(thin.outputs[0], mm.inputs[0])
            link(pr.outputs[0], mm.inputs[1])
            fac = mm.outputs[0]
        link(fac, ramp.inputs[0])
        link(ramp.outputs[0], em.inputs[0])
        em.inputs[1].default_value = strength
        if limb:
            lw, mr = new("ShaderNodeLayerWeight"), new("ShaderNodeMapRange")
            lw.inputs["Blend"].default_value = 0.5
            mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.15, 1.0
            mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = strength, strength * (1.0 - limb)
            link(lw.outputs["Facing"], mr.inputs[0])
            link(mr.outputs[0], em.inputs[1])
        last = em
        if alpha:
            tr, mix, ar, mul = new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader"), new("ShaderNodeMapRange"), new("ShaderNodeMath")
            ar.interpolation_type = "SMOOTHSTEP"
            ar.inputs["From Min"].default_value, ar.inputs["From Max"].default_value = alpha
            mul.operation, mul.name = "MULTIPLY", "fade"
            mul.inputs[1].default_value = 1.0
            link(fac, ar.inputs[0])
            link(ar.outputs[0], mul.inputs[0])
            link(mul.outputs[0], mix.inputs[0])
            link(tr.outputs[0], mix.inputs[1])
            link(em.outputs[0], mix.inputs[2])
            last = mix
        link(last.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return mat(name, make)


def _beam_mat(name, color, strength, reach_m):
    """Soft light cone: brightest at the star, gone before its far end, no hard edge at the sides."""
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        new, link = nt.nodes.new, nt.links.new
        out, em, tr, mix = new("ShaderNodeOutputMaterial"), new("ShaderNodeEmission"), new("ShaderNodeBsdfTransparent"), new("ShaderNodeMixShader")
        tc, sep, far, lw, mul = new("ShaderNodeTexCoord"), new("ShaderNodeSeparateXYZ"), new("ShaderNodeMapRange"), new("ShaderNodeLayerWeight"), new("ShaderNodeMath")
        em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1.0), strength
        far.interpolation_type = "SMOOTHSTEP"
        far.inputs["From Min"].default_value, far.inputs["From Max"].default_value = 0.4, reach_m
        far.inputs["To Min"].default_value, far.inputs["To Max"].default_value = 0.42, 0.0
        lw.inputs["Blend"].default_value = 0.5
        inv = new("ShaderNodeMath")
        inv.operation, mul.operation = "SUBTRACT", "MULTIPLY"
        inv.inputs[0].default_value = 1.0
        link(tc.outputs["Object"], sep.inputs[0])
        link(sep.outputs["Z"], far.inputs[0])
        link(lw.outputs["Facing"], inv.inputs[1])
        link(far.outputs[0], mul.inputs[0])
        link(inv.outputs[0], mul.inputs[1])
        link(mul.outputs[0], mix.inputs[0])
        link(tr.outputs[0], mix.inputs[1])
        link(em.outputs[0], mix.inputs[2])
        link(mix.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return mat(name, make)


SUN = ((0.30, (0.16, 0.012, 0.001)), (0.48, (0.62, 0.075, 0.004)), (0.62, (1.0, 0.24, 0.018)), (0.80, (1.0, 0.55, 0.12)))
BLUE = ((0.30, (0.06, 0.17, 0.52)), (0.50, (0.20, 0.46, 0.95)), (0.72, (0.70, 0.88, 1.0)))
CRAB = ((0.25, (0.20, 0.02, 0.012)), (0.50, (0.75, 0.13, 0.03)), (0.70, (0.95, 0.42, 0.14)), (0.90, (0.40, 0.62, 0.60)))


def c13(S):
    """Giant star, then its core falls in while the outer layers tear away as gas."""
    f0, f_same, f_end = S.f("C13", 0.0), S.f("C13", "same"), S.f("C13", 1.0)
    S.track("star", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    Q.tag(S.name)
    _space_world(S, exp=-0.10, far=320.0)
    _starfield("stars_c13", 300, 42.0, 95.0, seed=13)
    fall = lambda g: ease5((g - f_same + 6) / max(1.0, f_end - f_same + 6))  # noqa: E731

    star_ob = Kit().ball((0, 0, 0), 3.4, _noise_mat("giant_star", SUN, strength=1.35, scale=1.5, limb=0.72), 96).ob("giant_star")
    star_ob.visible_shadow = False
    S.move(star_ob, lambda g: Matrix.Rotation(0.10 * (g - f0) / FPS + 1.1 * fall(g) ** 2, 4, "Z") @ Matrix.Scale(lerp(1.0, 0.15, fall(g)), 4), scale=True)
    # the small hot core that stays: same place, blue-white, shows once the star has shrunk onto it
    core_ob = Kit().ball((0, 0, 0), 0.60, _noise_mat("collapse_core", BLUE, strength=2.2, scale=2.6, limb=0.45), 64).ob("core_c13")
    core_ob.visible_shadow = False
    S.move(core_ob, lambda g: Matrix.Scale(lerp(0.2, 1.0, fall(g)), 4), scale=True)

    for i, (r1, a0, sc) in enumerate(((6.0, 0.05, 2.6), (8.0, 0.10, 3.4))):           # two torn gas shells flying outward
        gas = _noise_mat(f"nova_gas{i}", CRAB, strength=1.0, scale=sc, detail=10.0, ridged=True, alpha=(a0, a0 + 0.70))
        ob = Kit().ball((0, 0, 0), 1.0, gas, 80).ob(f"nova_gas{i}")
        ob.visible_shadow = False
        S.value(gas.node_tree.nodes["fade"].inputs[1], "default_value", lambda g: 0.70 * ease((g - f_same) / 10.0) * (1.0 - 0.60 * ease((g - f_same - 12) / 24.0)))
        S.move(ob, lambda g, r1=r1, i=i: Matrix.Rotation(0.4 * i + 0.05 * (g - f0) / FPS, 4, "X") @ Matrix.Scale(lerp(0.6, r1, ease((g - f_same) / max(1.0, f_end - f_same + 4))), 4), scale=True)


def c14city(S):
    """Setup 1: Pearl-white city-sized neutron star hovering over a glowing night coastal city for scale."""
    S.track("city_core", lambda _g: Vector((0.0, -1.8, 3.6)))
    if S.ghost:
        return
    Q.tag(S.name)
    _space_world(S, exp=0.18, far=400.0)
    _starfield("stars_city", 240, 50.0, 110.0, seed=141)

    f0 = S.f("C14", 0.0)
    f_city = S.f("C14", "city")
    f_and = S.f("C14", "and")

    # Curved dark ocean + glowing coastal night city grid below
    sea_m = col("night_sea", (0.008, 0.016, 0.032), rough=0.14, coat=0.75)
    land_m = col("night_land", (0.016, 0.018, 0.022), rough=0.85)
    k = Kit()
    # Flat sea disk + crescent coastal landmass
    k.box((90, 90, 0.2), (0, 0, -0.3), sea_m)
    k.box((52, 46, 0.35), (0, -8, -0.15), land_m, 0.1)

    # Hundreds of modern glowing night-city blocks + avenues (zero empty black void!)
    rnd = R.rng(140)
    win_warm = glow_mat("city_warm", (1.0, 0.72, 0.36), strength=3.4)
    win_cool = glow_mat("city_cool", (0.58, 0.80, 1.0), strength=3.0)
    road_m = glow_mat("city_road", (1.0, 0.56, 0.20), strength=2.2)

    for ix in range(-9, 10):
        for iy in range(-8, 4):
            cx = ix * 1.45 + rnd.uniform(-0.18, 0.18)
            cy = iy * 1.40 + rnd.uniform(-0.18, 0.18)
            # Coastline curve
            if cy > 2.2 - 0.12 * cx * cx:
                continue
            bw = rnd.uniform(0.55, 0.95)
            bd = rnd.uniform(0.55, 0.95)
            dist = math.hypot(cx, cy + 2.5)
            bh = max(0.18, rnd.uniform(0.35, 1.45) * math.exp(-dist * dist / 95.0))
            k.box((bw, bd, bh), (cx, cy, bh * 0.5), land_m, 0.02)
            # Glowing roof/window accents
            if rnd.random() < 0.88:
                cm = win_warm if rnd.random() < 0.72 else win_cool
                k.box((bw * 0.82, bd * 0.82, 0.03), (cx, cy, bh + 0.02), cm)
    # Coastal highway ribbons
    for ry in (-6.5, -2.5, 0.5):
        k.box((28, 0.09, 0.02), (0, ry, 0.05), road_m)
    for rx in (-6.0, 0.0, 6.0):
        k.box((0.09, 16, 0.02), (rx, -4.5, 0.05), road_m)
    k.ob("coastal_city")

    # Neutron star over downtown: a hot textured surface with a rim you can see, not a white lamp
    halo_m = ghost_mat("pearl_halo", (0.30, 0.60, 1.0), strength=0.55)
    p_root = empty("neutron_lid")
    Kit().ball((0, 0, 0), 2.05, _noise_mat("neutron_skin", BLUE, strength=1.7, scale=1.7, limb=0.55), 96).ob("pearl_ball", p_root).visible_shadow = False
    Kit().ball((0, 0, 0), 2.22, halo_m, 64).ob("pearl_halo", p_root).visible_shadow = False

    def core_mx(g):
        u_in = ease5((g - f0) / max(1.0, f_city - f0 + 10))
        u_out = ease5((g - f_city - 16) / max(1.0, f_and - f_city - 16))
        z = lerp(8.5, 4.2, u_in) + lerp(0.0, 2.2, u_out)
        ang = 0.9 * ((g - f0) / FPS)
        return Matrix.Translation((0.0, -1.8, z)) @ Matrix.Rotation(ang, 4, "Z")

    S.move(p_root, core_mx)

    li = bpy.data.lights.new("city_star_li", "POINT")
    li.energy, li.color, li.shadow_soft_size = 900.0, (0.68, 0.86, 1.0), 1.8
    ob_li = put("city_star_li", li, None, (0, -1.8, 4.4))
    S.move(ob_li, lambda g: Matrix.Translation((0, -1.8, core_mx(g).translation.z)))


def c14pulsar(S):
    """The Crab pulsar in slow motion: spin axis up, magnetic axis tilted, so the two beams go round like a lighthouse."""
    f_and = S.f("C14", "and")
    S.track("pulsar", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return
    Q.tag(S.name)
    _space_world(S, exp=0.10, far=260.0)
    _starfield("stars_neb", 260, 38.0, 90.0, seed=142)
    for i, (r, a0, sc) in enumerate(((30.0, 0.05, 4.2), (20.0, 0.12, 3.2))):          # the Crab's gas filaments, far behind and around
        gas = _noise_mat(f"crab_gas{i}", CRAB, strength=0.42 - 0.12 * i, scale=sc, detail=11.0, ridged=True, alpha=(a0, a0 + 0.75), squash=(1.0, 1.0, 1.5))
        ob = Kit().ball((0, 0, 0), 1.0, gas, 80).ob(f"crab_gas{i}")
        ob.visible_shadow = False
        S.move(ob, lambda g, r=r, i=i: Matrix.Rotation(0.02 * (g - f_and) / FPS + i, 4, "Z") @ Matrix.Scale(r, 4), scale=True)

    root = empty("pulsar")
    Kit().ball((0, 0, 0), 0.80, _noise_mat("pulsar_skin", BLUE, strength=1.7, scale=2.4, limb=0.55), 96).ob("pulsar_ball", root).visible_shadow = False
    tilt = Matrix.Rotation(math.radians(38), 4, "X")
    beam_m = _beam_mat("pulsar_beam", (0.45, 0.72, 1.0), 2.4, 9.0)
    line_m = glow_mat("field_line", (0.42, 0.66, 1.0), strength=0.9, alpha=0.32)
    spot_m = glow_mat("polar_cap", (0.86, 0.94, 1.0), strength=2.6)
    for flip in (0, 1):
        turn = tilt @ Matrix.Rotation(math.pi * flip, 4, "X")
        b = Kit().lathe([(0.05, 0.70), (0.16, 2.0), (0.42, 5.0), (0.78, 9.0)], beam_m, axis="Z", n=48).ob(f"beam_{flip}", root)
        c = Kit().lathe([(0.0, 0.803), (0.10, 0.795), (0.17, 0.782)], spot_m, axis="Z", n=40).ob(f"cap_{flip}", root)
        for ob in (b, c):
            ob.matrix_local, ob.visible_shadow = turn, False
    k = Kit()
    for j in range(8):                                                                # dipole field: r = L sin^2(theta)
        a = math.tau * j / 8
        for big in (1.7, 2.6):
            t0 = math.asin(math.sqrt(0.78 / big))
            k.tube([(big * math.sin(t) ** 3 * math.cos(a), big * math.sin(t) ** 3 * math.sin(a), big * math.sin(t) ** 2 * math.cos(t)) for t in np.linspace(t0, math.pi - t0, 40)], 0.006, line_m, n=6)
    lines = k.ob("field_lines", root)
    lines.matrix_local, lines.visible_shadow = tilt, False
    S.move(root, lambda g: Matrix.Rotation(math.tau * 0.45 * (g - f_and) / FPS, 4, "Z"))
