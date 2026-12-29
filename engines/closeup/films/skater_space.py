"""Deep space stages for `skater`:
- c13: Dying giant orange star collapsing inward into a dense white core, shedding luminous outer shells.
- c14city: City-scale neutron star hovering above a dark coastal night city grid for scale.
- c14pulsar: Crab Nebula filaments + fast-spinning pulsar (30 turns/s) sweeping relativistic beams,
  with the skater's spinning silhouette inside the core."""
import math

import bpy
import moves
import numpy as np
import props as Q
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, mat, put
from skater_kit import (
    FPS,
    MAYA_ICE,
    SKATE_SOLE,
    ease,
    ease5,
    ghost_mat,
    glow_mat,
    lerp,
    soft_emission,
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


def _nebula_filaments(S, name="crab_filaments", radius=11.5, seed=14):
    """Silky curved Crab Nebula filament threads (Catmull-Rom smoothed, layered cosmic tones)."""
    rnd = R.rng(seed)
    mats = [
        glow_mat(f"{name}_teal", (0.10, 0.78, 0.78), strength=1.1, alpha=0.22),
        glow_mat(f"{name}_mag", (0.86, 0.18, 0.48), strength=1.2, alpha=0.20),
        glow_mat(f"{name}_gold", (1.0, 0.48, 0.16), strength=1.0, alpha=0.18),
        glow_mat(f"{name}_blue", (0.20, 0.42, 0.95), strength=0.95, alpha=0.18),
    ]
    root = empty(name)
    for i in range(30):
        th = rnd.uniform(0, math.tau)
        ph = rnd.uniform(-1.05, 1.05)
        pts = []
        r_base = radius * rnd.uniform(0.70, 1.30)
        for j in range(10):
            t = j / 9.0
            a = th + (t - 0.5) * rnd.uniform(0.85, 1.65)
            p_ang = ph + 0.42 * math.sin(t * math.pi * 2.0 + i)
            rr = r_base * (0.80 + 0.30 * math.sin(t * math.pi + i * 0.7))
            pts.append((rr * math.cos(p_ang) * math.cos(a), rr * math.cos(p_ang) * math.sin(a), rr * math.sin(p_ang)))
        m = mats[i % len(mats)]
        rads = [0.22 + 0.85 * math.sin(t * math.pi) for t in np.linspace(0, 1, 10)]
        ob = Kit().tube(pts, rnd.uniform(0.09, 0.28), m, n=10, radii=rads, res=4).ob(f"{name}_{i}", root)
        ob.visible_shadow = False
    S.move(root, lambda g: Matrix.Rotation(0.03 * (g / FPS), 4, "Z"))
    return root


def _star_surface_mat(name="giant_star_mat"):
    def make(n):
        m = bpy.data.materials.new(n)
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        ns = nt.nodes.new("ShaderNodeTexNoise")
        ns.inputs["Scale"].default_value = 3.2
        ns.inputs["Detail"].default_value = 7.0
        ns.inputs["Roughness"].default_value = 0.62
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.28
        ramp.color_ramp.elements[0].color = (0.75, 0.14, 0.02, 1.0)
        e1 = ramp.color_ramp.elements.new(0.56)
        e1.color = (1.0, 0.44, 0.08, 1.0)
        ramp.color_ramp.elements[2].position = 0.84
        ramp.color_ramp.elements[2].color = (1.0, 0.86, 0.42, 1.0)
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Strength"].default_value = 2.0
        nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
        nt.links.new(ns.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs[0], out.inputs[0])
        m.cycles.emission_sampling = "NONE"
        return m
    return mat(name, make)


def c13(S):
    """Dying giant star collapses inward all at once while blowing off a silent expanding ring of light."""
    f0 = S.f("C13", 0.0)
    f_dying = S.f("C13", "stars")
    f_same = S.f("C13", "same")
    f_end = S.f("C13", 1.0)

    # Opening bridge: fading spinning wine-red skater silhouette centered identically to C12
    spin_m = moves.spin(f0 - 40, tight=(f0 - 20, f0 - 4), slow=2.2, ratio=2.8, at=(0, 0, -1.0), size=0.93, sole=SKATE_SOLE)
    S.person("skater", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)
    S.track("star", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return

    Q.tag(S.name)
    _space_world(S, exp=-0.45, far=320.0)
    _starfield("stars_c13", 300, 42.0, 95.0, seed=13)

    # Giant boiling orange star
    star_m = _star_surface_mat("giant_star")
    star_ob = Kit().ball((0, 0, 0), 3.4, star_m, 36).ob("giant_star")
    star_ob.visible_shadow = False

    def star_mx(g):
        # Holds giant early, shivers around 'stars', collapses rapidly on 'same'
        u_col = ease5((g - f_same + 6) / max(1.0, f_end - f_same + 6))
        shiv = 0.05 * math.sin((g - f0) / FPS * 26.0) * ease((g - f_dying) / 10.0) * (1.0 - u_col)
        sc = lerp(1.0, 0.14, u_col) + shiv
        ang = 0.25 * ((g - f0) / FPS) + 6.0 * (u_col ** 2.2)
        return Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(max(0.08, sc), 4)

    S.move(star_ob, star_mx, scale=True)

    # Bright white core emerging inside during collapse
    core_m = glow_mat("collapse_core", (0.85, 0.94, 1.0), strength=14.0, alpha=0.95)
    core_ob = Kit().ball((0, 0, 0), 0.42, core_m, 24).ob("core_c13")
    core_ob.visible_shadow = False
    S.move(
        core_ob,
        lambda g: Matrix.Scale(lerp(0.1, 1.25, ease5((g - f_same + 4) / max(1.0, f_end - f_same + 4))), 4),
        scale=True,
    )

    # Expanding luminous shockwave ring blowing outer layers away (rich amber, translucent)
    ring_m = ghost_mat("nova_shell", (1.0, 0.42, 0.14), strength=1.5)
    shell_ob = Kit().ball((0, 0, 0), 1.0, ring_m, 32).ob("nova_shell")
    shell_ob.visible_shadow = False
    S.move(
        shell_ob,
        lambda g: Matrix.Scale(lerp(0.6, 8.2, ease((g - f_same + 2) / max(1.0, f_end - f_same + 2))), 4),
        scale=True,
    )
    ring_pts = [(math.cos(a), math.sin(a), 0.0) for a in np.linspace(0, math.tau, 72, endpoint=False)]
    eq_m = glow_mat("eq_ring", (1.0, 0.54, 0.18), strength=2.4, alpha=0.55)
    eq_ob = Kit().tube(ring_pts, 0.045, eq_m, n=8, close=True).ob("eq_ring")
    eq_ob.visible_shadow = False
    S.move(
        eq_ob,
        lambda g: Matrix.Rotation(math.radians(16), 4, "X") @ Matrix.Scale(lerp(1.2, 9.6, ease((g - f_same + 2) / max(1.0, f_end - f_same + 2))), 4),
        scale=True,
    )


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

    # Compact pearl-white neutron star hovering over downtown for clear city-size scale
    star_m = ghost_mat("pearl_core", (0.82, 0.94, 1.0), strength=4.2)
    halo_m = ghost_mat("pearl_halo", (0.40, 0.76, 1.0), strength=1.8)
    core_in_m = glow_mat("pearl_inner", (0.76, 0.90, 1.0), strength=2.4)
    p_root = empty("neutron_lid")
    Kit().ball((0, 0, 0), 2.05, core_in_m, 36).ob("pearl_inner", p_root).visible_shadow = False
    Kit().ball((0, 0, 0), 2.12, star_m, 36).ob("pearl_ball", p_root).visible_shadow = False
    Kit().ball((0, 0, 0), 2.65, halo_m, 32).ob("pearl_halo", p_root).visible_shadow = False

    def core_mx(g):
        u_in = ease5((g - f0) / max(1.0, f_city - f0 + 10))
        u_out = ease5((g - f_city - 16) / max(1.0, f_and - f_city - 16))
        z = lerp(8.5, 4.2, u_in) + lerp(0.0, 2.2, u_out)
        ang = 4.0 * ((g - f0) / FPS)
        return Matrix.Translation((0.0, -1.8, z)) @ Matrix.Rotation(ang, 4, "Z")

    S.move(p_root, core_mx)

    li = bpy.data.lights.new("city_star_li", "POINT")
    li.energy, li.color, li.shadow_soft_size = 900.0, (0.68, 0.86, 1.0), 1.8
    ob_li = put("city_star_li", li, None, (0, -1.8, 4.4))
    S.move(ob_li, lambda g: Matrix.Translation((0, -1.8, core_mx(g).translation.z)))


def c14pulsar(S):
    """Setup 2: Crab Nebula pulsar spinning 30 times/s with two sweeping relativistic beams + skater silhouette inside."""
    f_and = S.f("C14", "and")
    f_thirty = S.f("C14", "thirty")

    # Skater silhouette spinning tight inside the pulsar pearl
    spin_m = moves.spin(f_and - 30, tight=(f_and - 20, f_and - 5), slow=3.0, ratio=3.0, at=(0, 0, -0.92), size=0.93, sole=SKATE_SOLE)
    S.person("skater", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)
    S.track("pulsar", lambda _g: Vector((0, 0, 0)))
    if S.ghost:
        return

    Q.tag(S.name)
    _space_world(S, exp=0.14, far=260.0)
    _starfield("stars_neb", 260, 38.0, 90.0, seed=142)
    _nebula_filaments(S, "crab_filaments", radius=11.0, seed=14)

    # Make skater a crisp rose-crimson glowing silhouette standing clearly inside the translucent pearl core!
    sil_m = ghost_mat("skater_sil", (1.0, 0.28, 0.42), strength=3.8)
    for ob in bpy.data.objects:
        if ob.name.startswith("skater:") and ob.type == "MESH":
            ob.data.materials.clear()
            ob.data.materials.append(sil_m)
            ob.visible_shadow = False

    # Translucent trembling pearl core + slim relativistic twin jets tilted ~24° so they sweep past the camera!
    core_m = ghost_mat("pulsar_pearl", (0.58, 0.88, 1.0), strength=1.8)
    beam_m = glow_mat("pulsar_beam", (0.44, 0.84, 1.0), strength=9.5, alpha=0.45)
    soft_emission(beam_m, lambda g: lerp(5.5, 12.5, ease((g - f_thirty + 4) / 10.0)), S)

    p_root = empty("pulsar")
    Kit().ball((0, 0, 0), 1.38, core_m, 36).ob("pulsar_shell", p_root).visible_shadow = False
    for sgn in (-1, 1):
        # Conical sweeping light beam
        bk = Kit()
        bk.lathe([(0.06, 0.95), (0.18, 3.2), (0.52, 9.5), (0.82, 16.0), (0.0, 16.0)], beam_m, axis="Z", n=28)
        b_ob = bk.ob(f"beam_{sgn}", p_root)
        b_ob.rotation_euler = (math.radians(90 * sgn - 18), 0, 0) if sgn > 0 else (math.radians(-108), 0, 0)
        b_ob.visible_shadow = False

    # Fast spin! (30 Hz visual beat = rapid rhythmic flicker synced cleanly per frame without strobing solid off)
    def pulsar_mx(g):
        # Stepped fast angular speed (visual ~5-6 revolutions/sec with subtle phase offset so every frame sees sweeping beams)
        t = (g - f_and) / FPS
        ang = t * math.tau * lerp(2.2, 7.6, ease((g - f_thirty + 8) / 18.0))
        return Matrix.Rotation(ang, 4, "Z") @ Matrix.Rotation(math.radians(24), 4, "X")

    S.move(p_root, pulsar_mx)

    li = bpy.data.lights.new("pulsar_li", "POINT")
    li.energy, li.color, li.shadow_soft_size = 240.0, (0.52, 0.85, 1.0), 0.8
    put("pulsar_li", li, None, (0, -2.5, 0.5))
