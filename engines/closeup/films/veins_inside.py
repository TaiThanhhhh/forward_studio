"""Inside-body biological stages for `veins`: artery, muscle crush, capillary, fluid leak, vein compare, valves, layers, shove, return."""
import math

import numpy as np
import places
import props as Q
import rig as R
from mathutils import Euler, Matrix, Vector
from veins_kit import TAU, bio_mats, clamp, lerp, make_rbc_mesh, pulse_bump, spawn_rbc_instances, st


def _bio_world(S, tint=(0.032, 0.010, 0.012), exposure=0.28):
    places.begin(S, far=80.0, exposure=exposure)
    S.sky(tint, 0.6)


def _artery_stage(S, tag, *, fast=True, shot="C02", word="blood"):
    """Inside an elastic red artery along +Y. Fast/high-pressure for C02 vs calm/low-pressure for C03."""
    f0 = S.f(shot, 0)
    if S.ghost:
        return
    _bio_world(S, (0.048, 0.008, 0.008) if fast else (0.026, 0.008, 0.010), 0.32)
    M = bio_mats(tag)

    # Smooth elastic artery tunnel along Y
    k = Q.Kit()
    ys = np.linspace(-2.6, 5.2, 28)
    angs = np.linspace(0.0, TAU, 32)
    k.grid([[(0.78 * math.cos(a), y, 0.78 * math.sin(a)) for a in angs] for y in ys], M["artery_in"])
    tube = k.ob(f"artery_{tag}")

    # Outer muscular ring pulse: dramatic straining surge when fast, barely moving at rest
    def wall_scale(g):
        ph = ((g - f0) * (0.28 if fast else 0.11)) % TAU
        beat = math.exp(-((ph - 1.2) / 0.65) ** 2)
        s = (1.0 + 0.16 * beat) if fast else (1.0 + 0.02 * beat)
        return Matrix.Diagonal((s, 1.0, s, 1.0))

    S.move(tube, wall_scale, scale=True)

    # Packed racing red blood cells vs sparse gently drifting cells
    rbc_me = make_rbc_mesh(f"rbc_me_{tag}", M["rbc"])
    count = 68 if fast else 22
    rn = R.rng(102 if fast else 103)
    for i, ob in enumerate(spawn_rbc_instances(f"rbc_{tag}", count, rbc_me)):
        rad = math.sqrt(rn.random()) * (0.56 if fast else 0.52)
        ang = rn.random() * TAU
        rx, rz = rad * math.cos(ang), rad * math.sin(ang)
        y0 = rn.uniform(-2.0, 4.8)
        sc = rn.uniform(0.095, 0.125)
        e0 = (rn.uniform(0, TAU), rn.uniform(0, TAU), rn.uniform(0, TAU))
        speed = (0.145 if fast else 0.032) * (1.15 - 0.55 * (rad / 0.6) ** 2)

        def move_cell(g, rx=rx, rz=rz, y0=y0, sc=sc, e0=e0, speed=speed, i=i):
            yy = ((y0 + (g - f0) * speed + 2.0) % 6.8) - 2.0
            rot = Euler((e0[0] + g * (0.09 if fast else 0.025), e0[1] + g * 0.04, e0[2] + i * 0.2), "XYZ")
            return Matrix.Translation((rx, yy, rz)) @ rot.to_matrix().to_4x4() @ Matrix.Scale(sc, 4)

        S.move(ob, move_cell, scale=True)

    # Warm internal illumination so walls read glossy & dimensional without blowing out RBCs
    for y, pwr, col in ((-0.8, 36, (1.0, 0.68, 0.52)), (1.6, 58, (1.0, 0.38, 0.24)), (3.8, 52, (1.0, 0.24, 0.16))):
        li = R.area((0.0, y, 0.35), (0.0, y + 1.2, 0.0), pwr * (1.12 if fast else 0.85), col, 0.85)
        li.visible_camera = False


def c02_artery(S):
    _artery_stage(S, "c02a", fast=True, shot="C02", word="blood")


def c03_artery(S):
    _artery_stage(S, "c03a", fast=False, shot="C03", word="still")


def c04_crush(S):
    """Two thick red striated muscle bundles close inward, crushing a red artery flat; RBCs pile up upstream."""
    f0 = S.f("C04", 0)
    crush_f = S.f("C04", "crush")
    climb_f = S.f("C04", "climbs")
    if S.ghost:
        return
    _bio_world(S, (0.036, 0.008, 0.010), 0.30)
    M = bio_mats("c04")

    # Left and right thick muscle bundles running along Y, wide gap opening clearly for camera!
    for side, sgn in (("L", -1.0), ("R", 1.0)):
        km = Q.Kit()
        for row in (-1, 0, 1):
            for col_i in (0, 1):
                ox = sgn * (0.64 + 0.16 * col_i + 0.04 * abs(row))
                oz = row * 0.20
                pts = [(ox + 0.02 * math.sin(y * 1.4), y, oz) for y in np.linspace(-2.2, 2.2, 16)]
                km.tube(pts, 0.135, M["muscle"], n=14)
        mb = km.ob(f"muscle_{side}")

        def m_move(g, sgn=sgn):
            squeeze = st((g - crush_f + 10) / 18.0)
            swell = 1.0 + 0.18 * squeeze
            shift = -sgn * 0.20 * squeeze
            return Matrix.Translation((shift, 0.0, 0.0)) @ Matrix.Diagonal((swell, 0.94, swell, 1.0))

        S.move(mb, m_move, scale=True)

    # Elastic red artery running vertically/along Y between them, pinched in the middle (-0.3..+0.3)
    k = Q.Kit()
    ys = np.linspace(-2.0, 2.0, 36)
    angs = np.linspace(0.0, TAU, 28)
    k.grid([[(0.18 * math.cos(a), y, 0.18 * math.sin(a)) for a in angs] for y in ys], M["artery"])
    art = k.ob("pinched_artery")
    art.shape_key_add(name="Basis")
    sk_p = art.shape_key_add(name="pinched")
    co = np.empty(len(art.data.vertices) * 3, dtype=np.float32)
    art.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    pinched = co.copy()
    for i, (x, y, z) in enumerate(co):
        pinch = math.exp(-(y / 0.48) ** 2)
        up_bulge = math.exp(-((y + 0.85) / 0.55) ** 2)
        pinched[i, 0] = x * (1.0 - 0.68 * pinch + 0.34 * up_bulge)
        pinched[i, 2] = z * (1.0 + 0.28 * pinch + 0.26 * up_bulge)
    sk_p.data.foreach_set("co", pinched.ravel().astype(np.float32))
    S.value(sk_p, "value", lambda g: st((g - crush_f + 8) / 18.0) * (1.0 + 0.14 * math.sin((g - climb_f) * 0.45) * st((g - climb_f) / 8.0)))

    # Translucent outer cue + piling red blood cells upstream (y < -0.1)
    rbc_me = make_rbc_mesh("rbc_me_c04", M["rbc"])
    rn = R.rng(44)
    for i, ob in enumerate(spawn_rbc_instances("rbc_c04", 26, rbc_me)):
        rx = rn.uniform(-0.08, 0.08)
        rz = rn.uniform(-0.08, 0.08)
        y0 = rn.uniform(-1.7, 0.9)

        def cell_fn(g, rx=rx, rz=rz, y0=y0, i=i):
            sq = st((g - crush_f + 8) / 18.0)
            # Upstream cells crowd behind y = -0.35 as the pinch narrows
            yy = ((y0 + (g - f0) * 0.042 * (1.0 - 0.72 * sq) + 1.8) % 2.9) - 1.8
            if sq > 0.45 and -0.45 < yy < 0.35:
                yy = -0.48 - 0.04 * (i % 7)
            return Matrix.Translation((rx * (1.0 + 0.4 * sq), yy, rz + 0.03 * math.sin(g * 0.08 + i))) @ Euler((g * 0.04 + i, 0.3 * i, 0.2), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(0.055, 4)

        S.move(ob, cell_fn, scale=True)

    places.soft((0.4, -1.8, 1.4), (0, 0, 0), 95, (1.0, 0.84, 0.68), 1.8)
    places.soft((0.0, -2.4, 0.4), (0, 0.2, 0), 60, (1.0, 0.72, 0.56), 1.6)
    places.soft((-0.8, 1.4, 1.1), (0, 0, 0), 65, (0.56, 0.76, 1.0), 1.5)


def c05_capillary(S):
    """Branching arterial tree narrowing into a translucent single-cell-thick capillary with folding RBCs."""
    f0 = S.f("C05", 0)
    barely = S.f("C05", "barely")
    S.track("cap_cell", lambda g: Vector((0.0, clamp(0.85 + (g - barely) * 0.018, 0.3, 2.5), 0.0)))
    if S.ghost:
        return
    _bio_world(S, (0.042, 0.012, 0.014), 0.32)
    M = bio_mats("c05")

    # Background striated muscle columns placed cleanly behind (+X = 1.15) so camera on -X never clips them
    km = Q.Kit()
    for i in range(6):
        oy = -0.4 + i * 0.72
        km.tube([(1.15, oy, -0.95), (1.15, oy + 0.06, 0.95)], 0.14, M["muscle"], n=12)
    km.ob("bg_muscle_c05")

    # Branching vessel tree (Y from -2.2 trunk -> forks around -0.4 -> narrow capillary y=0.6..3.6)
    kt = Q.Kit()
    ys_w = np.linspace(-2.4, -0.2, 16)
    angs = np.linspace(0.0, TAU, 28)
    kt.grid([[(lerp(0.56, 0.26, st((y + 2.4) / 2.2)) * math.cos(a), y, lerp(0.56, 0.26, st((y + 2.4) / 2.2)) * math.sin(a)) for a in angs] for y in ys_w], M["artery_in"])
    # Side branch peeling off to the right
    kt.tube([(0.12, -0.35, 0.0), (0.48, 0.35, 0.12), (0.85, 1.15, 0.22)], 0.14, M["artery"], n=16)
    kt.ob("tree_trunk_c05")

    # Hero translucent single-cell-wide capillary (radius ~0.185, folded RBCs ~0.105 -> snug fit with zero wall poke-through)
    kc = Q.Kit()
    ys_c = np.linspace(-0.25, 3.8, 30)
    kc.grid([[(lerp(0.26, 0.185, st((y + 0.25) / 0.85)) * math.cos(a), y, lerp(0.26, 0.185, st((y + 0.25) / 0.85)) * math.sin(a)) for a in angs] for y in ys_c], M["cap_wall"])
    kc.ob("narrow_capillary_c05")

    # Single-file red blood cells folding like little discs/parachutes as they squeeze down the capillary
    rbc_me = make_rbc_mesh("rbc_me_c05", M["rbc"])
    for i, ob in enumerate(spawn_rbc_instances("rbc_c05", 16, rbc_me)):
        def move_file(g, i=i):
            yy = ((i * 0.42 + (g - f0) * 0.048) % 6.2) - 2.3
            in_cap = st((yy + 0.15) / 0.7)
            rx = (0.08 * math.sin(i * 2.1)) * (1.0 - in_cap)
            rz = (0.06 * math.cos(i * 1.7)) * (1.0 - in_cap)
            # Fold/elongate slightly along Y inside narrow capillary so rims stay neatly inside the wall
            sc_x = lerp(0.140, 0.105, in_cap)
            sc_y = lerp(0.140, 0.160, in_cap)
            sc_z = lerp(0.140, 0.105, in_cap)
            pitch = lerp(0.6 * math.sin(i), 1.52, in_cap)
            return Matrix.Translation((rx, yy, rz)) @ Euler((pitch, 0.20 * math.sin(g * 0.08 + i), 0.3 * i), "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((sc_x, sc_y, sc_z, 1.0))

        S.move(ob, move_file, scale=True)

    places.soft((0.45, -1.2, 0.4), (0, 0.5, 0), 48, (1.0, 0.80, 0.60), 1.1)
    places.soft((-0.6, 2.4, 0.5), (0, 1.8, 0), 65, (1.0, 0.54, 0.38), 1.4)


def c06_leak(S):
    """Clear straw-yellow plasma droplets squeeze out through capillary wall gaps while red cells stay inside."""
    f0 = S.f("C06", 0)
    forces = S.f("C06", "forces")
    swells = S.f("C06", "and")
    if S.ghost:
        return
    _bio_world(S, (0.032, 0.012, 0.014), 0.32)
    M = bio_mats("c06")

    # Translucent capillary running along X on lower-left half
    kc = Q.Kit()
    xs = np.linspace(-2.2, 2.2, 28)
    angs = np.linspace(0.0, TAU, 28)
    kc.grid([[(x, 0.34 * math.cos(a), 0.34 * math.sin(a)) for a in angs] for x in xs], M["cap_wall"])
    kc.ob("cap_leak_c06")

    # Thin glowing gap rings showing endothelial seams where droplets escape
    kg = Q.Kit()
    seam_m = Q.col("seam_c06", (0.98, 0.88, 0.56), glow=1.6)
    for sx in (-0.95, -0.25, 0.45, 1.15):
        kg.tube([(sx, 0.345 * math.cos(a), 0.345 * math.sin(a)) for a in np.linspace(0, TAU, 28)], 0.008, seam_m, n=6)
    kg.ob("cap_seams_c06")

    # Red blood cells trapped strictly INSIDE the capillary
    rbc_me = make_rbc_mesh("rbc_me_c06", M["rbc"])
    for i, ob in enumerate(spawn_rbc_instances("rbc_c06", 14, rbc_me)):
        def in_cell(g, i=i):
            xx = ((i * 0.38 + (g - f0) * 0.032) % 4.0) - 2.0
            return Matrix.Translation((xx, 0.06 * math.sin(i * 1.9), 0.06 * math.cos(i * 1.3))) @ Euler((1.1, 0.3 * i + g * 0.03, 0.4), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(0.11, 4)

        S.move(ob, in_cell, scale=True)

    # Clear pale-yellow plasma droplets pushing out through the seams and beading outward
    rn = R.rng(66)
    for i in range(28):
        seam_x = (-0.95, -0.25, 0.45, 1.15)[i % 4] + rn.uniform(-0.04, 0.04)
        ang = rn.uniform(-0.55 * math.pi, 0.55 * math.pi)
        dr = Q.Kit().ball((0, 0, 0), 0.032 + 0.014 * rn.random(), M["fluid"], 14).ob(f"drop_{i}")
        delay = (i % 7) * 5.0

        def move_drop(g, sx=seam_x, ang=ang, delay=delay, i=i):
            u = clamp((g - forces - delay) / 34.0)
            dist = 0.33 + 0.56 * st(u)
            sc = 0.15 + 1.05 * st(u * 2.2) * (1.0 - 0.12 * u)
            yy = -math.cos(ang) * dist
            zz = math.sin(ang) * dist
            return Matrix.Translation((sx + 0.08 * math.sin(i + u * 2.0), yy, zz)) @ Matrix.Scale(sc, 4)

        S.move(dr, move_drop, scale=True)

    # Surrounding red muscle fiber bundles that visibly swell outward on "and the muscle swells"
    for i, (by, bz) in enumerate(((0.55, 0.48), (-0.15, 0.88), (0.82, -0.28), (-0.52, 0.72), (0.35, -0.78))):
        kf = Q.Kit()
        kf.tube([(-2.2, by, bz), (0.0, by, bz), (2.2, by, bz)], 0.19, M["muscle"], n=16)
        fib = kf.ob(f"swell_fib_{i}")
        S.move(
            fib,
            lambda g, by=by, bz=bz: Matrix.Translation((0.0, by * 0.04 * st((g - swells) / 18.0), bz * 0.04 * st((g - swells) / 18.0)))
            @ Matrix.Diagonal((1.0, 1.0 + 0.36 * st((g - swells) / 22.0), 1.0 + 0.36 * st((g - swells) / 22.0), 1.0)),
            scale=True,
        )

    places.soft((0.2, -1.6, 0.6), (0, 0, 0), 58, (1.0, 0.88, 0.68), 1.4)
    places.soft((-1.1, 1.2, 0.9), (0, 0, 0), 42, (0.58, 0.78, 1.0), 1.3)


def c09_compare(S):
    """Side-by-side resting (left) vs lifted (right) arm cross-sections: muscle fatter, blue vein EXACT same size! Also vein flow homeward."""
    f0 = S.f("C09", 0)
    home_f = S.f("C09", "they're")
    if S.ghost:
        return
    _bio_world(S, (0.020, 0.022, 0.032), 0.28)
    M = bio_mats("c09")

    # Two side-by-side cross-sections on clean dark studio floor/back at y = 0
    for label, cx, m_scale in (("rest", -0.46, 0.82), ("lift", 0.46, 1.16)):
        k = Q.Kit()
        # Outer thin skin ring
        k.lathe(
            [(0.31 * m_scale, -0.055), (0.31 * m_scale, 0.055), (0.295 * m_scale, 0.055), (0.295 * m_scale, -0.055)],
            M["skin_under"],
            (cx, 0.0, 0.0),
            "Y",
            36,
        )
        # Yellow fat rim
        k.lathe(
            [(0.292 * m_scale, -0.050), (0.292 * m_scale, 0.050), (0.268 * m_scale, 0.050), (0.268 * m_scale, -0.050)],
            M["fat"],
            (cx, 0.0, 0.0),
            "Y",
            36,
        )
        # Red muscle disc
        k.lathe(
            [(0.0, -0.052), (0.266 * m_scale, -0.052), (0.266 * m_scale, 0.052), (0.0, 0.052)],
            M["muscle"],
            (cx, 0.0, 0.0),
            "Y",
            36,
        )
        # Bones (radius/ulna) in center
        for bx in (-0.075, 0.075):
            k.lathe([(0.0, -0.062), (0.042, -0.062), (0.042, 0.062), (0.0, 0.062)], M["bone"], (cx + bx, 0.0, -0.03), "Y", 18)
        # Blue vein sitting on TOP of the muscle — IDENTICAL 0.044 radius in BOTH slices!
        vz = 0.258 * m_scale + (0.022 if label == "lift" else -0.008)
        k.lathe([(0.0, -0.075), (0.046, -0.075), (0.046, 0.075), (0.0, 0.075)], M["vein"], (cx, 0.0, vz), "Y", 24)
        k.ob(f"slice_{label}")

    # Dedicated homeward-flow vein corridor offset at x = 4.0 so cam 19 cuts cleanly!
    kv = Q.Kit()
    ys = np.linspace(-2.2, 3.8, 24)
    angs = np.linspace(0.0, TAU, 28)
    kv.grid([[(4.0 + 0.62 * math.cos(a), y, 0.62 * math.sin(a)) for a in angs] for y in ys], M["vein_in"])
    kv.ob("vein_home_c09")

    rbc_me = make_rbc_mesh("rbc_me_c09", M["rbc_dark"])
    rn = R.rng(99)
    for i, ob in enumerate(spawn_rbc_instances("rbc_c09", 26, rbc_me)):
        rx = 4.0 + rn.uniform(-0.34, 0.34)
        rz = rn.uniform(-0.34, 0.34)
        y0 = rn.uniform(-1.6, 3.2)

        def drift_home(g, rx=rx, rz=rz, y0=y0, i=i):
            yy = ((y0 + (g - max(f0, home_f - 10)) * 0.055 + 1.6) % 4.8) - 1.6
            return Matrix.Translation((rx, yy, rz)) @ Euler((g * 0.03 + i, 0.4 * i, 0.2), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(0.115, 4)

        S.move(ob, drift_home, scale=True)

    places.soft((0.0, -2.2, 0.9), (0, 0, 0), 80, (1.0, 0.90, 0.78), 2.2)
    places.soft((4.0, -1.2, 0.3), (4.0, 1.5, 0.0), 75, (0.68, 0.84, 1.0), 1.2)


def c11_valve(S):
    """Inside a blue vein: two translucent half-moon cusps open for blood going home, then snap shut to block backflow."""
    f0 = S.f("C11", 0)
    wont = S.f("C11", "won't")
    if S.ghost:
        return
    _bio_world(S, (0.018, 0.028, 0.055), 0.32)
    M = bio_mats("c11")

    # Blue vein tunnel along +Y
    kv = Q.Kit()
    ys = np.linspace(-2.4, 4.2, 26)
    angs = np.linspace(0.0, TAU, 32)
    kv.grid([[(0.70 * math.cos(a), y, 0.70 * math.sin(a)) for a in angs] for y in ys], M["vein_in"])
    kv.ob("vein_valve_c11")

    # Two half-moon cusp leaflets hinged at x = ±0.66, y = 0.0
    for side, sgn in (("L", -1.0), ("R", 1.0)):
        kc = Q.Kit()
        rows = []
        for u in np.linspace(0.0, 1.0, 12):
            row = []
            for v in np.linspace(-1.0, 1.0, 14):
                w = math.sqrt(max(0.02, 1.0 - v * v))
                px = -sgn * 0.62 * u * w
                py = 0.42 * u * (1.0 - 0.35 * v * v)
                pz = 0.64 * v
                row.append((px, py, pz))
            rows.append(row)
        kc.grid(rows, M["valve"])
        cusp = kc.ob(f"cusp_{side}")

        def move_cusp(g, sgn=sgn):
            # Open wide downstream (+Y) before "won't", meet cleanly at center after "won't"
            close_k = st((g - wont + 2) / 9.0)
            ang = lerp(-sgn * 0.95, 0.0, close_k)
            return Matrix.Translation((sgn * 0.66, 0.0, 0.0)) @ Matrix.Rotation(ang, 4, "Z")

        S.move(cusp, move_cusp)

    # Dark red blood cells: last wave goes forward (+Y) past y=0 before "won't", then tries sliding back (-Y) and stops cleanly at y > +0.34!
    rbc_me = make_rbc_mesh("rbc_me_c11", M["rbc_dark"])
    rn = R.rng(111)
    for i, ob in enumerate(spawn_rbc_instances("rbc_c11", 24, rbc_me)):
        rx = rn.uniform(-0.34, 0.34)
        rz = rn.uniform(-0.36, 0.36)
        base_y = -0.65 + (i % 8) * 0.24

        def move_valve_cell(g, rx=rx, rz=rz, base_y=base_y, i=i):
            if g < wont:
                u = clamp((g - f0) / max(1.0, wont - f0))
                yy = base_y + 1.45 * u
            else:
                back = st((g - wont) / 22.0)
                top_y = base_y + 1.45
                yy = max(0.36 + 0.06 * (i % 4), top_y - 0.55 * back)
            return Matrix.Translation((rx, yy, rz)) @ Euler((g * 0.03 + i, 0.5 * i, 0.2), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(0.11, 4)

        S.move(ob, move_valve_cell, scale=True)

    places.soft((0.0, -1.6, 0.35), (0, 0.4, 0), 34, (0.68, 0.85, 1.0), 1.4)
    places.soft((0.0, 2.2, 0.25), (0, 0.0, 0), 42, (1.0, 0.62, 0.50), 1.4)


def _forearm_sandwich(S, tag, *, shove=False, shot="C13"):
    """Cutaway corridor of forearm: red muscle floor below, blue vein in middle, fat pads, skin ceiling above."""
    f0 = S.f(shot, 0)
    rise_f = S.f("C14", "swollen") if shove else S.f("C13", "skin")
    shove_f = S.f("C14", "shoves") if shove else S.f("C13", 0.92)
    if S.ghost:
        return
    _bio_world(S, (0.030, 0.014, 0.018), 0.30)
    M = bio_mats(tag)

    # Muscle floor (thick striated red bundle below)
    km = Q.Kit()
    xs = np.linspace(-2.6, 2.6, 24)
    ys = np.linspace(-1.1, 1.1, 16)
    km.grid([[(x, y, -0.34 - 0.04 * math.cos(y * 2.2)) for y in ys] for x in xs], M["muscle"])
    floor = km.ob(f"mus_floor_{tag}")
    floor.shape_key_add(name="Basis")
    sk_mf = floor.shape_key_add(name="bulge")
    co = np.empty(len(floor.data.vertices) * 3, dtype=np.float32)
    floor.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    bulged = co.copy()
    for i, (x, y, z) in enumerate(co):
        dome = math.exp(-(x / 1.35) ** 2) * math.exp(-(y / 0.85) ** 2)
        bulged[i, 2] = z + (0.28 if shove else 0.14) * dome
    sk_mf.data.foreach_set("co", bulged.ravel().astype(np.float32))
    S.value(sk_mf, "value", lambda g: st((g - rise_f) / 22.0) if shove else st((g - shove_f) / 18.0) * 0.55)

    # Thin yellow fat pads on left and right flanking the vein
    kf = Q.Kit()
    for sgn in (-1.0, 1.0):
        kf.box((4.8, 0.42, 0.12), (0.0, sgn * 0.62, 0.22), M["fat"], 0.035)
    kf.ob(f"fat_pads_{tag}")

    # Plump blue vein running along X right between muscle floor and skin ceiling
    kv = Q.Kit()
    angs = np.linspace(0.0, TAU, 28)
    kv.grid([[(x, 0.19 * math.cos(a), 0.15 * math.sin(a)) for a in angs] for x in xs], M["vein"])
    vein = kv.ob(f"mid_vein_{tag}")

    def move_vein(g):
        k = st((g - shove_f + 4) / 16.0) if shove else 0.22 * st((g - shove_f) / 18.0)
        return Matrix.Translation((0.0, 0.0, 0.19 * k)) @ Matrix.Diagonal((1.0, 1.0 + 0.18 * k, 1.0 - 0.22 * k, 1.0))

    S.move(vein, move_vein, scale=True)

    # Dark crimson RBCs drifting slowly inside the blue vein
    rbc_me = make_rbc_mesh(f"rbc_me_{tag}", M["rbc_dark"])
    for i, ob in enumerate(spawn_rbc_instances(f"rbc_{tag}", 12, rbc_me)):
        def v_cell(g, i=i):
            k = st((g - shove_f + 4) / 16.0) if shove else 0.22 * st((g - shove_f) / 18.0)
            xx = ((i * 0.45 + (g - f0) * 0.032) % 4.6) - 2.3
            return Matrix.Translation((xx, 0.05 * math.sin(i * 2.1), 0.19 * k)) @ Euler((0.2 * i, 1.1, g * 0.03), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(0.068, 4)

        S.move(ob, v_cell, scale=True)

    # Skin ceiling above — visibly bends upward into a ridge when shoved!
    ks = Q.Kit()
    ks.grid([[(x, y, 0.34) for y in ys] for x in xs], M["skin_under"])
    ceil = ks.ob(f"skin_ceil_{tag}")
    ceil.shape_key_add(name="Basis")
    sk_c = ceil.shape_key_add(name="ridge")
    co2 = np.empty(len(ceil.data.vertices) * 3, dtype=np.float32)
    ceil.data.vertices.foreach_get("co", co2)
    co2 = co2.reshape(-1, 3)
    ridge = co2.copy()
    for i, (x, y, z) in enumerate(co2):
        r_h = math.exp(-(y / 0.28) ** 2) * math.exp(-(x / 1.8) ** 2)
        ridge[i, 2] = z + (0.20 if shove else 0.04) * r_h
    sk_c.data.foreach_set("co", ridge.ravel().astype(np.float32))
    S.value(sk_c, "value", lambda g: st((g - shove_f + 2) / 15.0))

    # Sweeping light highlight on muscle / skin for C13
    key_m = R.area((0.0, -1.6, -0.18), (0.0, 0.0, -0.25), 55, (1.0, 0.56, 0.42), 2.4)
    key_m.visible_camera = False
    key_s = R.area((0.0, -1.5, 0.28), (0.0, 0.0, 0.35), 48, (1.0, 0.90, 0.76), 2.2)
    key_s.visible_camera = False
    places.soft((0.8, -1.2, 0.06), (0.0, 0.0, 0.04), 38, (0.48, 0.72, 1.0), 1.2)
    if not shove:
        mus_w = S.f("C13", "muscle")
        skin_w = S.f("C13", "skin")
        S.value(key_m.data, "energy", lambda g: 45.0 + 70.0 * pulse_bump(g, mus_w, 10.0))
        S.value(key_s.data, "energy", lambda g: 42.0 + 68.0 * pulse_bump(g, skin_w, 10.0))


def c13_layers(S):
    _forearm_sandwich(S, "c13", shove=False, shot="C13")


def c14_shove(S):
    _forearm_sandwich(S, "c14", shove=True, shot="C14")


def c15_return(S):
    """Reverse of c06: clear pale-yellow droplets slip gently back INTO the capillary while muscle fibers relax/slim."""
    slips_f = S.f("C15", "slips")
    if S.ghost:
        return
    _bio_world(S, (0.022, 0.020, 0.028), 0.30)
    M = bio_mats("c15")

    kc = Q.Kit()
    xs = np.linspace(-2.2, 2.2, 26)
    angs = np.linspace(0.0, TAU, 28)
    kc.grid([[(x, 0.34 * math.cos(a), 0.34 * math.sin(a)) for a in angs] for x in xs], M["cap_wall"])
    kc.ob("cap_ret_c15")

    # Slow calm RBCs inside
    rbc_me = make_rbc_mesh("rbc_me_c15", M["rbc"])
    for i, ob in enumerate(spawn_rbc_instances("rbc_c15", 10, rbc_me)):
        S.move(
            ob,
            lambda g, i=i: Matrix.Translation((((i * 0.48 + (g - slips_f) * 0.022) % 4.0) - 2.0, 0.06 * math.sin(i * 1.9), 0.05 * math.cos(i * 1.3)))
            @ Euler((1.1, 0.3 * i + g * 0.02, 0.4), "XYZ").to_matrix().to_4x4()
            @ Matrix.Scale(0.11, 4),
            scale=True,
        )

    # Clear droplets drifting BACK IN toward the capillary seams
    rn = R.rng(155)
    for i in range(24):
        sx = (-0.95, -0.25, 0.45, 1.15)[i % 4] + rn.uniform(-0.04, 0.04)
        ang = rn.uniform(-0.55 * math.pi, 0.55 * math.pi)
        dr = Q.Kit().ball((0, 0, 0), 0.032 + 0.012 * rn.random(), M["fluid"], 14).ob(f"ret_drop_{i}")
        delay = (i % 6) * 5.0

        def move_in(g, sx=sx, ang=ang, delay=delay):
            u = clamp((g - slips_f + 10 - delay) / 36.0)
            dist = lerp(0.86, 0.16, st(u))
            sc = lerp(1.05, 0.12, st(u * 1.15))
            return Matrix.Translation((sx, -math.cos(ang) * dist, math.sin(ang) * dist)) @ Matrix.Scale(sc, 4)

        S.move(dr, move_in, scale=True)

    # Flanking red fibers slimming down gently as fluid leaves
    for i, (by, bz) in enumerate(((0.62, 0.52), (-0.18, 0.90), (0.85, -0.30), (-0.54, 0.72))):
        kf = Q.Kit()
        kf.tube([(-2.2, by, bz), (2.2, by, bz)], 0.22, M["muscle"], n=14)
        fib = kf.ob(f"relax_fib_{i}")
        S.move(
            fib,
            lambda g: Matrix.Diagonal((1.0, lerp(1.22, 0.90, st((g - slips_f + 6) / 36.0)), lerp(1.22, 0.90, st((g - slips_f + 6) / 36.0)), 1.0)),
            scale=True,
        )

    places.soft((0.2, -1.6, 0.6), (0, 0, 0), 54, (0.95, 0.90, 0.80), 1.4)
    places.soft((-1.1, 1.2, 0.9), (0, 0, 0), 42, (0.55, 0.76, 1.0), 1.3)
