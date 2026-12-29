"""Các sân khấu bên trong cơ thể (`cramp_inside`): C08gate, C09, C10*, C11, C14vein, C14throat."""
import math

import moves
import numpy as np
import places
import props as Q
import rig as R
from cramp_kit import MARCUS_LAB, pulse_wave, ramp01
from mathutils import Euler, Matrix, Vector


def _dark_bio_world(S, tint=(0.018, 0.010, 0.014), exposure=0.25):
    places.begin(S, far=100.0, exposure=exposure)
    S.sky(tint, 0.6)


def _bio_mats():
    return {
        "nerve": Q.col("bio_nerve", (0.76, 0.70, 0.56), rough=0.38, coat=0.45),
        "bone": Q.col("bio_bone", (0.64, 0.58, 0.48), rough=0.58),
        "red_sig": Q.col("bio_red", (1.0, 0.14, 0.02), glow=4.5),
        "blue_sig": Q.col("bio_blue", (0.04, 0.50, 1.0), glow=4.5),
        "calm_cell": Q.col("bio_cell", (0.28, 0.38, 0.62), rough=0.28, coat=0.55, glow=0.55),
        "muscle": Q.grain("bio_muscle", (0.28, 0.032, 0.022), (0.52, 0.09, 0.06), scale=18, bump=0.48, dist=0.008, rough=0.38, coat=0.35),
        "dull_muscle": Q.grain("bio_dull", (0.18, 0.05, 0.045), (0.30, 0.10, 0.08), scale=18, bump=0.55, dist=0.010, rough=0.62),
        "tendon": Q.grain("bio_tendon", (0.62, 0.60, 0.56), (0.84, 0.82, 0.78), scale=28, bump=0.38, dist=0.005, rough=0.28, coat=0.45),
        "tissue": Q.col("bio_tissue", (0.14, 0.028, 0.032), rough=0.55),
    }


def _star_neuron(name, pos, mat, scale=1.0):
    k = Q.Kit()
    k.ball((0, 0, 0), 0.13 * scale, mat, 22, (1.0, 0.88, 1.08))
    # Star-shaped branching dendrites & main descending axon
    dirs = [(-0.8, -0.1, 0.6), (0.85, -0.1, 0.55), (-0.65, 0.25, -0.55), (0.72, 0.2, -0.50), (0.0, 0.35, 0.92), (-0.35, -0.35, 0.85), (0.4, -0.3, 0.78)]
    for dx, dy, dz in dirs:
        d = Vector((dx, dy, dz)).normalized() * scale
        k.tube([d * 0.08, d * 0.32, d * 0.54 + Vector((0.03 * math.sin(dx * 5), 0.02, 0.04))], 0.024 * scale, mat, n=10)
        k.tube([d * 0.32, d * 0.48 + Vector((0.08 * scale, 0.05 * scale, 0.10 * scale))], 0.011 * scale, mat, n=7)
    # Main axon down -Z
    k.tube([(0, 0, -0.10 * scale), (0.02 * scale, -0.02 * scale, -0.55 * scale), (0.0, 0.0, -1.05 * scale)], 0.030 * scale, mat, n=12)
    ob = k.ob(name)
    ob.location = Vector(pos)
    return ob


def c08gate(S):
    """Inside leg behind knee: clear drop spreads around nerve, cold blue gate ring blocks rising red pulses."""
    f0, block_f = S.f("C08", 0), S.f("C08", "blocked")
    if S.ghost:
        return
    _dark_bio_world(S, (0.014, 0.018, 0.028), 0.28)
    M = _bio_mats()
    k = Q.Kit()
    # Nerve trunk horizontal/angled gently along X? No, along Z so rising signals move upward from foot!
    k.tube([(0.0, 0.0, -1.4), (0.02, 0.01, -0.5), (-0.01, 0.0, 0.5), (0.0, 0.0, 1.4)], 0.082, M["nerve"], n=22)
    # Outer fascicle wraps & surrounding dark soft tissue wall
    for a in np.linspace(0, math.tau, 8, endpoint=False):
        k.tube([(0.42 * math.cos(a), 0.42 * math.sin(a) + 0.16, -1.6), (0.46 * math.cos(a), 0.46 * math.sin(a) + 0.16, 1.6)], 0.055, M["tissue"], n=10)
    k.ob("nerve_corridor_c08")

    # Shimmering clear drop envelope spreading around the nerve
    drop_m = Q.col("block_drop", (0.52, 0.84, 1.0), rough=0.04, coat=1.0, alpha=0.38, glow=0.7)
    drop_ob = Q.Kit().ball((0, 0, 0), 0.16, drop_m, 22, (1.15, 1.15, 0.72)).ob("block_drop")
    S.move(drop_ob, lambda g: Matrix.Scale(0.25 + 1.15 * ramp01((g - f0 - 2) / 14.0), 4), scale=True)

    # Cold blue gate ring closing across the nerve
    gate_m = Q.col("block_gate", (0.08, 0.56, 1.0), glow=6.5)
    gate_ob = Q.Kit().tube([(0.24 * math.cos(a), 0.24 * math.sin(a), 0.0) for a in np.linspace(0, math.tau, 32)], 0.018, gate_m, n=10).ob("blue_gate")
    S.move(gate_ob, lambda g: Matrix.Scale(1.65 - 0.90 * ramp01((g - block_f + 3) / 10.0), 4), scale=True)
    S.value(Q.glow(gate_m), "default_value", lambda g: 2.5 + 6.5 * ramp01((g - block_f + 3) / 8.0))

    # Red flashes rising from bottom (-1.1) and stopping dead at gate (z = -0.04)
    for i in range(6):
        orb = Q.Kit().ball((0, 0, 0), 0.036, M["red_sig"], 14).ob(f"blocked_red_{i}")
        def rpos(g, i=i):
            u = ((g - f0 + i * 7) % 28) / 28.0
            z = -1.05 + u * 1.01
            stop = ramp01((g - block_f + 2) / 8.0)
            z = min(z, -0.05) if stop > 0.3 else -1.05 + u * 2.0
            s = 0.01 if (stop > 0.3 and z > -0.09) else 1.0
            return Matrix.Translation((0.0, -0.085, z)) @ Matrix.Scale(s, 4)
        S.move(orb, rpos, scale=True)

    places.soft((0.7, -1.1, 0.6), (0, 0, 0), 45, (0.65, 0.85, 1.0), 1.4)
    places.soft((-0.6, -0.8, -0.5), (0, 0, 0), 32, (1.0, 0.48, 0.28), 1.1)


def c09(S):
    """Ride up nerve into bony spinal canal with star-shaped motor neuron -> fires pulse down -> muscle fibers squeeze."""
    _f0, tell_f, sq_f = S.f("C09", 0), S.f("C09", "tell"), S.f("C09", "squeeze")
    S.track("neuron9", lambda _g: Vector((0.0, 0.0, 0.28)))
    S.track("fiber9", lambda _g: Vector((0.0, 0.0, -0.95)))
    if S.ghost:
        return
    _dark_bio_world(S, (0.015, 0.014, 0.022), 0.28)
    M = _bio_mats()

    # Bony spinal vertebrae rings around top section
    kb = Q.Kit()
    for zz in (0.05, 0.34, 0.62, -0.25):
        kb.tube([(0.56 * math.cos(a), 0.52 * math.sin(a) + 0.14, zz) for a in np.linspace(-0.2, math.pi + 0.2, 20)], 0.095, M["bone"], n=12)
    kb.ob("spinal_canal")

    # Star-shaped hero motor neuron
    soma_m = Q.col("soma_c09", (0.24, 0.46, 0.94), rough=0.24, glow=1.1)
    _star_neuron("motor_neuron_c09", (0.0, 0.0, 0.28), soma_m, scale=1.05)
    S.value(Q.glow(soma_m), "default_value", lambda g: 1.0 + 4.8 * pulse_wave(g - tell_f, 9.0))

    # Neighboring smaller neurons in background
    for i, (nx, ny, nz) in enumerate(((-0.46, 0.36, 0.44), (0.48, 0.38, 0.18), (-0.38, 0.42, -0.05))):
        _star_neuron(f"nb_neuron_{i}", (nx, ny, nz), M["calm_cell"], scale=0.45)

    # Descending pulse racing down axon twigs toward fibers
    p_orb = Q.Kit().ball((0, 0, 0), 0.048, M["red_sig"], 16).ob("desc_pulse")
    S.move(p_orb, lambda g: Matrix.Translation((0.0, -0.04, 0.24 - 1.15 * ramp01((g - tell_f) / max(1.0, sq_f - tell_f)))))

    # Lower muscle fiber bundle sliding together like interlocking fingers on "squeeze"
    kf_l, kf_r = Q.Kit(), Q.Kit()
    thin_m = Q.col("actin_thin", (0.94, 0.62, 0.38), rough=0.32, glow=0.8)
    thick_m = Q.col("myosin_thick", (0.72, 0.08, 0.06), rough=0.30, coat=0.4)
    for row in range(-2, 3):
        yy = row * 0.075
        for col in range(-1, 2):
            xx = col * 0.095
            kf_l.tube([(xx - 0.56, yy, -0.95), (xx - 0.04, yy, -0.95)], 0.020, thin_m, n=10)
            kf_r.tube([(xx + 0.04, yy, -0.95), (xx + 0.56, yy, -0.95)], 0.024, thick_m, n=10)
    fl = kf_l.ob("filaments_L")
    fr = kf_r.ob("filaments_R")
    S.move(fl, lambda g: Matrix.Translation((0.18 * ramp01((g - sq_f + 4) / 14.0), 0.0, 0.0)))
    S.move(fr, lambda g: Matrix.Translation((-0.18 * ramp01((g - sq_f + 4) / 14.0), 0.0, 0.0)))

    places.soft((0.8, -1.3, 0.6), (0, 0, 0.1), 42, (1.0, 0.85, 0.68), 1.6)
    places.soft((-0.8, -1.1, -0.8), (0, 0, -0.8), 34, (0.55, 0.74, 1.0), 1.4)


def c10spindle(S):
    """Muscle spindle: spring-shaped coil wrapped round a red fibre stretching & sending red 'go' sparks."""
    f0 = S.f("C10", 0)
    if S.ghost:
        return
    _dark_bio_world(S, (0.022, 0.010, 0.010), 0.28)
    M = _bio_mats()
    k = Q.Kit()
    k.tube([(0.0, 0.0, -0.9), (0.0, 0.0, 0.9)], 0.056, M["muscle"], n=18)
    for ox, oy in ((-0.24, 0.20), (0.25, 0.22), (-0.18, -0.24), (0.22, -0.26)):
        k.tube([(ox, oy, -1.2), (ox, oy, 1.2)], 0.048, M["muscle"], n=12)
    k.ob("spindle_core")

    coil_m = Q.col("spindle_coil", (1.0, 0.24, 0.04), rough=0.24, glow=1.9)
    pts = [(0.088 * math.cos(t), 0.088 * math.sin(t), -0.34 + 0.68 * (t / (6.5 * math.tau))) for t in np.linspace(0, 6.5 * math.tau, 130)]
    coil = Q.Kit().tube(pts, 0.012, coil_m, n=8).ob("spindle_spring")
    S.move(coil, lambda g: Matrix.Diagonal((1.0, 1.0, 1.0 + 0.22 * math.sin((g - f0) * 0.18), 1.0)), scale=True)

    for i in range(8):
        orb = Q.Kit().ball((0, 0, 0), 0.020, M["red_sig"], 12).ob(f"go_spark_{i}")
        S.move(orb, lambda g, i=i: Matrix.Translation((0.095 * math.cos(i * 0.9), -0.095, -0.28 + (((g - f0 + i * 5) % 30) / 30.0) * 0.95)))
    places.soft((0.7, -1.1, 0.4), (0, 0, 0), 40, (1.0, 0.65, 0.42), 1.4)
    places.soft((-0.6, -0.9, -0.3), (0, 0, 0), 22, (0.55, 0.72, 1.0), 1.2)


def c10tendon(S):
    """Achilles white tendon cord woven with fine blue nerve twigs sending cool blue 'stop' sparks."""
    f0 = S.f("C10", "and")
    if S.ghost:
        return
    _dark_bio_world(S, (0.012, 0.018, 0.028), 0.28)
    M = _bio_mats()
    k = Q.Kit()
    # Glossy twisted white tendon strands merging from red muscle top
    for i in range(7):
        a = i * math.tau / 7.0
        pts = [(0.068 * math.cos(a + 0.4 * z), 0.068 * math.sin(a + 0.4 * z), z) for z in np.linspace(-0.9, 0.9, 28)]
        k.tube(pts, 0.028, M["tendon"] if i % 2 == 0 else M["muscle"], n=10)
    k.ob("tendon_strands")

    twig_m = Q.col("golgi_twig", (0.04, 0.54, 1.0), glow=1.9)
    kt = Q.Kit()
    for i in range(4):
        a = i * math.tau / 4.0 + 0.3
        kt.tube([(0.095 * math.cos(a), 0.095 * math.sin(a), -0.35), (0.095 * math.cos(a + 0.8), 0.095 * math.sin(a + 0.8), 0.0), (0.095 * math.cos(a + 0.3), 0.095 * math.sin(a + 0.3), 0.42)], 0.010, twig_m, n=8)
    kt.ob("golgi_twigs")

    for i in range(8):
        orb = Q.Kit().ball((0, 0, 0), 0.020, M["blue_sig"], 12).ob(f"stop_spark_{i}")
        S.move(orb, lambda g, i=i: Matrix.Translation((0.08 * math.sin(i * 1.4), -0.105, -0.35 + (((g - f0 + i * 5) % 28) / 28.0) * 1.0)))
    places.soft((0.7, -1.1, 0.4), (0, 0, 0), 40, (0.68, 0.86, 1.0), 1.4)


def c10cell(S):
    """Spinal motor neuron humming calmly as alternating RED (go) and BLUE (stop) sparks arrive."""
    f0 = S.f("C10", "say", nth=2)
    if S.ghost:
        return
    _dark_bio_world(S, (0.014, 0.014, 0.024), 0.28)
    M = _bio_mats()
    _star_neuron("neuron_c10", (0.0, 0.0, 0.0), M["calm_cell"], scale=1.0)
    for i in range(6):
        is_red = i % 2 == 0
        m = M["red_sig"] if is_red else M["blue_sig"]
        orb = Q.Kit().ball((0, 0, 0), 0.024, m, 12).ob(f"arr_orb_{i}")
        sx = -0.62 if is_red else 0.62
        S.move(orb, lambda g, i=i, sx=sx: Matrix.Translation((sx * (1.0 - (((g - f0 + i * 6) % 24) / 24.0)), -0.05, 0.14 * math.sin(i * 1.8))))
    places.soft((0.7, -1.1, 0.5), (0, 0, 0), 38, (0.95, 0.90, 0.88), 1.4)


def c11(S):
    """Fatigue: trembling dull fibers -> screaming red spindle storm -> red-flooded shaking motor neuron."""
    f0, go_f, stop_f = S.f("C11", 0), S.f("C11", "go"), S.f("C11", "stop")
    S.track("neuron11", lambda _g: Vector((0.0, 0.0, 0.85)))
    if S.ghost:
        return
    _dark_bio_world(S, (0.024, 0.008, 0.008), 0.30)
    M = _bio_mats()
    # Lower trembling dull fibers
    kf = Q.Kit()
    for i in range(6):
        ox = -0.25 + i * 0.10
        kf.tube([(ox, 0.12 * (i % 2), -0.95), (ox, 0.12 * (i % 2), -0.05)], 0.036, M["dull_muscle"], n=10)
    fib = kf.ob("tired_fibers")
    S.move(fib, lambda g: Matrix.Translation((0.014 * math.sin((g - f0) * 1.9), 0.0, 0.0)))

    # Mid screaming coiled spindle
    coil_m = Q.col("coil_hot_11", (1.0, 0.14, 0.02), glow=3.2)
    pts = [(0.088 * math.cos(t), 0.088 * math.sin(t), -0.26 + 0.52 * (t / (6.5 * math.tau))) for t in np.linspace(0, 6.5 * math.tau, 120)]
    Q.Kit().tube(pts, 0.013, coil_m, n=8).ob("scream_coil")
    for i in range(14):
        orb = Q.Kit().ball((0, 0, 0), 0.022, M["red_sig"], 10).ob(f"storm_red_{i}")
        S.move(orb, lambda g, i=i: Matrix.Translation((0.095 * math.sin(i * 2.1), -0.09, -0.22 + (((g - go_f + i * 2.3) % 16) / 16.0) * 1.15)))

    # Sparse dying blue spark
    b_orb = Q.Kit().ball((0, 0, 0), 0.016, M["blue_sig"], 10).ob("fading_blue")
    S.move(b_orb, lambda g: Matrix.Translation((0.36 * (1.0 - (((g - f0) % 42) / 42.0)), -0.05, 0.85)))
    S.value(Q.glow(M["blue_sig"]), "default_value", lambda g: max(0.8, 5.5 * (1.0 - ramp01((g - stop_f) / 36.0))))

    # Upper motor neuron turning hot crimson and visibly vibrating!
    hot_m = Q.col("soma_hot_11", (1.0, 0.10, 0.02), glow=2.6)
    nr = _star_neuron("neuron_c11", (0.0, 0.0, 0.85), hot_m, scale=0.95)
    S.move(nr, lambda g: Matrix.Translation((0.016 * math.sin(g * 2.7) * ramp01((g - stop_f + 12) / 16.0), 0.0, 0.85 + 0.012 * math.cos(g * 3.1) * ramp01((g - stop_f + 12) / 16.0))))
    places.soft((0.7, -1.1, 0.7), (0, 0, 0.4), 40, (1.0, 0.42, 0.22), 1.5)


def c14vein(S):
    """Inside blood vein: glossy red blood cells flowing smoothly with sparse unchanged white salt crystals."""
    f0 = S.f("C14", 0)
    if S.ghost:
        return
    _dark_bio_world(S, (0.045, 0.006, 0.008), 0.30)
    wall_m = Q.grain("vein_wall", (0.18, 0.016, 0.018), (0.34, 0.036, 0.034), scale=8, bump=0.4, rough=0.35, coat=0.6)
    rbc_m = Q.col("rbc_red", (0.64, 0.032, 0.025), rough=0.20, coat=0.8)
    crys_m = Q.col("vein_salt", (0.95, 0.97, 1.0), rough=0.12, glow=3.2)

    # Vessel tube along Y
    k = Q.Kit()
    ys = np.linspace(-2.4, 4.4, 22)
    angs = np.linspace(0, math.tau, 24)
    k.grid([[(0.72 * math.cos(a), y, 0.72 * math.sin(a)) for a in angs] for y in ys], wall_m)
    k.ob("vein_tunnel")

    rn = R.rng(14)
    for i in range(26):
        rx, rz = rn.uniform(-0.46, 0.46), rn.uniform(-0.42, 0.42)
        y0 = rn.uniform(-1.6, 3.8)
        ob = Q.Kit().ball((0, 0, 0), 0.088, rbc_m, 16, (1.0, 0.34, 1.0)).ob(f"rbc_{i}")
        def rbc_pos(g, rx=rx, rz=rz, y0=y0, i=i):
            yy = ((y0 + (g - f0) * 0.045 + 1.6) % 5.4) - 1.6
            return Matrix.Translation((rx, yy, rz)) @ Euler((g * 0.03 + i, g * 0.02, 0.4 * i), "XYZ").to_matrix().to_4x4()
        S.move(ob, rbc_pos)

    for i in range(18):
        cx, cz = rn.uniform(-0.42, 0.42), rn.uniform(-0.36, 0.36)
        y0 = rn.uniform(-1.4, 3.6)
        cr = Q.Kit().box((0.024, 0.024, 0.024), (0, 0, 0), crys_m, 0.002).ob(f"salt_crys_{i}")
        S.move(cr, lambda g, cx=cx, cz=cz, y0=y0, i=i: Matrix.Translation((cx, ((y0 + (g - f0) * 0.042 + 1.4) % 5.0) - 1.4, cz)) @ Euler((g * 0.05 + i, g * 0.04, 0), "XYZ").to_matrix().to_4x4())
    places.soft((0.0, -1.6, 0.2), (0, 1.0, 0), 130, (1.0, 0.65, 0.55), 1.6)


def c14throat(S):
    """Side cutaway of Marcus's head & neck: sour green juice touches throat, blue reflex races to spine & calms red cell."""
    f0, calm_f = S.f("C14", "so"), S.f("C14", "calmed")
    mv = moves.stand("relaxed", seed=7, at=(0.0, 0.0, 0.0), yaw=0.0, face="surprise", look=(0.0, -1.5, 1.42))
    look = {
        **MARCUS_LAB,
        "xray": {
            "at": ["head", "neck"],
            "r": 0.15,
            "amount": [(S.l("C14", "so"), 0.88), (S.l("C14", 1), 0.88)],
            "show": ["bone", "nerve"],
            "glass": 0.52,
        },
    }
    S.person("hero", look=look, seed=7, keys=[
        (f0, moves.mood("pain", 0.6), 5),
        (calm_f, {**moves.mood("relief", 0.95), "brow": 0.10, "smile": 0.35}, 8),
    ], **mv)
    if S.ghost:
        return
    _dark_bio_world(S, (0.014, 0.018, 0.028), 0.24)
    M = _bio_mats()
    # Sour green drop touching back of throat (shifted slightly +x toward side camera for clear cutaway read)
    gr_m = Q.col("throat_green", (0.44, 0.92, 0.12), glow=4.5)
    gr = Q.Kit().ball((0, 0, 0), 0.026, gr_m, 16).ob("sour_drop")
    S.move(gr, lambda g: Matrix.Translation((0.082, -0.02 - 0.05 * (1 - ramp01((g - f0) / 14.0)), 1.49 - 0.04 * ramp01((g - f0) / 14.0))))

    # Luminous blue reflex arc racing from throat down cervical spine to red neuron
    pts = [Vector((0.082, -0.01, 1.45)), Vector((0.085, 0.055, 1.42)), Vector((0.088, 0.09, 1.33)), Vector((0.088, 0.09, 1.21))]
    Q.Kit().tube(pts, 0.0085, M["blue_sig"], n=10).ob("reflex_path")
    for i in range(5):
        orb = Q.Kit().ball((0, 0, 0), 0.016, M["blue_sig"], 12).ob(f"calming_orb_{i}")
        def bpos(g, i=i):
            u = ramp01(((g - f0 - 6 - i * 4) % 24) / 24.0)
            p = pts[0].lerp(pts[2], min(1.0, u * 1.4)) if u < 0.7 else pts[2].lerp(pts[3], (u - 0.7) / 0.3)
            return Matrix.Translation(p)
        S.move(orb, bpos)

    # Shouting spinal cell calming from hot red to serene blue-white
    nr_m = Q.col("neck_cell_c14", (1.0, 0.16, 0.04), glow=4.2)
    Q.Kit().ball((0.088, 0.09, 1.21), 0.036, nr_m, 18).ob("neck_neuron")
    S.value(Q.glow(nr_m), "default_value", lambda g: 4.8 - 2.6 * ramp01((g - calm_f) / 14.0))
    S.value(nr_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"], "default_value", lambda g: 1.0 - 0.8 * ramp01((g - calm_f) / 14.0), index=0)
    S.value(nr_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"], "default_value", lambda g: 0.22 + 0.56 * ramp01((g - calm_f) / 14.0), index=1)
    S.value(nr_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"], "default_value", lambda g: 0.08 + 0.90 * ramp01((g - calm_f) / 14.0), index=2)
    places.soft((1.4, -0.8, 1.6), (0, 0, 1.4), 115, (0.76, 0.88, 1.0), 1.4)
    places.soft((-0.6, -1.2, 1.5), (0, 0, 1.4), 80, (1.0, 0.88, 0.72), 1.2)
