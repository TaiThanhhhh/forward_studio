"""Các sân khấu bên trong cơ thể (`mile_inside`): C03_fiber, C04_pc, C05_artery, C06_cap, C07_pantry, C08_in, C11_valve, C12_heart, C13_in, C16_in."""
import math

import numpy as np
import places
import props as Q
from mathutils import Matrix, Vector
from mile_kit import TAU, bio_world, mito_mesh, pulse01, ramp01, rbc_mesh


def _tunnel_shell(name="fiber_wall", *, r=0.92, length=6.8, color=(0.24, 0.030, 0.025), light=(0.46, 0.08, 0.055), seed=5):
    m = Q.grain(name, color, light, scale=14, bump=0.45, dist=0.012, rough=0.42, coat=0.48)
    k = Q.Kit()
    # Surrounded ribbed muscle-wall strands running along Y (depth into frame)
    for i in range(14):
        a = TAU * i / 14.0
        pts = []
        for s in range(9):
            y = -length * 0.45 + s * (length / 8.0)
            rr = r + 0.05 * math.sin(y * 1.4 + i * 1.1 + seed)
            pts.append((rr * math.cos(a), y, rr * math.sin(a)))
        k.tube(pts, 0.145, m, n=12)
    return k.ob(name)


def _bio_lights(warm=(1.0, 0.72, 0.48), cool=(0.45, 0.72, 1.0), key_p=46, rim_p=36):
    places.soft((1.4, -2.2, 1.3), (0, 1.2, 0), key_p, warm, 1.4)
    places.soft((-1.5, 2.2, 0.9), (0, 0.8, 0), rim_p, cool, 1.6)


def _filament_row(S, name, *, z=0.0, y0=-1.6, y1=4.2, n_arms=9, row_color=(0.72, 0.18, 0.12), arm_phase=0.0, pull_speed=0.22):
    thick_m = Q.col(f"{name}_thick", row_color, rough=0.35, coat=0.55)
    thin_m = Q.col(f"{name}_thin", (0.86, 0.56, 0.42), rough=0.38, coat=0.40)
    k = Q.Kit()
    k.tube([(0.0, y0, z - 0.14), (0.0, y1, z - 0.14)], 0.068, thick_m, n=14)
    k.tube([(-0.18, y0, z + 0.16), (-0.18, y1, z + 0.16)], 0.028, thin_m, n=10)
    k.tube([(0.18, y0, z + 0.16), (0.18, y1, z + 0.16)], 0.028, thin_m, n=10)
    base = k.ob(name)
    # Hooked rowing cross-bridge arms that swing forward/back along Y
    arm_m = Q.col(f"{name}_arm", (0.86, 0.34, 0.18), rough=0.28, coat=0.65, glow=0.25)
    arm_mesh = Q.Kit().tube([(0, 0, 0), (0, 0.05, 0.13), (0, 0.09, 0.22)], 0.024, arm_m, n=10).ball((0, 0.09, 0.24), 0.032, arm_m, 10).mesh(f"{name}_arm_m")
    for i in range(n_arms):
        yy = y0 + 0.5 + i * ((y1 - y0 - 1.0) / max(1, n_arms - 1))
        for side in (-1, 1):
            ob = Q.put(f"{name}_cb_{i}_{side}", arm_mesh)
            def move_arm(g, yy=yy, side=side, i=i):
                ang = 0.45 * math.sin(g * pull_speed + i * 0.75 + arm_phase)
                return Matrix.Translation((side * 0.06, yy, z - 0.10)) @ Matrix.Rotation(side * 0.32, 4, "Y") @ Matrix.Rotation(ang, 4, "X")
            S.move(ob, move_arm)
    return base


def c03_fiber(S):
    """ATP ready energy: hooked rowing arms grab bright glowing beads, flash, pull, drop dark beads; cloud thins out on 'seconds'."""
    _f0, ready_f, sec_f = S.f("C03", 0), S.f("C03", "ready"), S.f("C03", "seconds")
    S.track("rowing", lambda _g: Vector((0.0, 0.45, 0.05)))
    if S.ghost:
        return
    bio_world(S, (0.045, 0.012, 0.012), exposure=0.45)
    _tunnel_shell("c03_wall")
    _filament_row(S, "c03_low", z=-0.06, y0=-1.6, y1=4.4, n_arms=10)
    _filament_row(S, "c03_top", z=0.42, y0=-1.6, y1=4.4, n_arms=8, row_color=(0.64, 0.14, 0.10), arm_phase=1.8)

    bright_m = Q.col("atp_gold", (1.0, 0.84, 0.22), glow=7.5)
    dark_m = Q.col("adp_dark", (0.14, 0.13, 0.16), rough=0.45)
    S.value(Q.glow(bright_m), "default_value", lambda g: 8.5 - 3.0 * ramp01((g - sec_f) / 36.0))
    for i in range(28):
        col_x = ((i * 7) % 11 - 5) * 0.11
        col_y = -0.8 + (i % 7) * 0.65
        col_z = 0.06 + ((i * 3) % 5 - 2) * 0.09
        die_f = sec_f - 10 + (i * 1.45)
        ob_b = Q.Kit().ball((0, 0, 0), 0.042, bright_m, 12).ob(f"atp_b_{i}")
        ob_d = Q.Kit().ball((0, 0, 0), 0.036, dark_m, 10).ob(f"adp_d_{i}")

        def p_b(g, x=col_x, y=col_y, z=col_z, df=die_f, i=i):
            dead = g > df
            bob = 0.03 * math.sin(g * 0.22 + i)
            flash = 1.38 if (ready_f - 4 <= g <= df and abs(g - df + 3) < 4) else 1.0
            sc = 0.001 if dead else flash
            return Matrix.Translation((x, y, z + bob)) @ Matrix.Scale(sc, 4)

        def p_d(g, x=col_x, y=col_y, z=col_z, df=die_f):
            if g <= df:
                return Matrix.Translation((x, y, -5.0)) @ Matrix.Scale(0.001, 4)
            u = ramp01((g - df) / 22.0)
            return Matrix.Translation((x, y + 0.18 * u, z - 0.34 * u))

        S.move(ob_b, p_b, scale=True)
        S.move(ob_d, p_d, scale=True)
    _bio_lights()


def c04_pc(S):
    """Backup fuel: green creatine-phosphate capsules parked along strands relight dark beads, then dim row by row."""
    _f0, fuel_f, fif_f = S.f("C04", 0), S.f("C04", "fuel"), S.f("C04", "fifteen")
    S.track("cap_macro", lambda _g: Vector((0.0, 0.05, 0.08)))
    if S.ghost:
        return
    bio_world(S, (0.018, 0.032, 0.024), exposure=0.45)
    _tunnel_shell("c04_wall", color=(0.20, 0.045, 0.035), light=(0.36, 0.10, 0.07))
    _filament_row(S, "c04_row", z=-0.10, y0=-1.6, y1=4.8, n_arms=10)

    # Row by row green capsules dimming front-to-back on "fifteen seconds"
    pale_m = Q.col("pc_pale", (0.18, 0.24, 0.22), rough=0.52)
    gold_m = Q.col("re_atp", (1.0, 0.82, 0.18), glow=3.2)
    dark_m = Q.col("re_adp", (0.16, 0.16, 0.20), rough=0.55)
    for row in range(6):
        y = -0.35 + row * 0.72
        dim_f = fif_f + row * 5.0
        glow_m = Q.col(f"pc_green_{row}", (0.06, 0.86, 0.30), glow=1.9)
        S.value(Q.glow(glow_m), "default_value", lambda g, df=dim_f: 2.0 * (1.0 - ramp01((g - df) / 8.0)) + 0.12)
        for sx in (-0.34, 0.34):
            Q.Kit().tube([(sx, y - 0.11, 0.14), (sx, y + 0.11, 0.14)], 0.064, glow_m, n=14).ob(f"pc_cap_{row}_{sx}")
            # Transfer orb moving from green capsule to bead right beside it
            bead = Q.Kit().ball((0, 0, 0), 0.046, gold_m if row < 3 else dark_m, 12).ob(f"pc_bead_{row}_{sx}")
            def move_bead(g, sx=sx, y=y, df=dim_f, row=row):
                u = ramp01((g - fuel_f - row * 2.0) / 14.0)
                if g < fuel_f:
                    return Matrix.Translation((sx * 0.48, y, 0.14))
                # Relight bounce toward filament arm then settle
                bx = sx * (0.48 + 0.25 * math.sin(u * math.pi))
                sc = 1.25 - 0.25 * ramp01((g - df) / 8.0)
                return Matrix.Translation((bx, y, 0.14 + 0.05 * math.sin(u * math.pi))) @ Matrix.Scale(sc, 4)
            S.move(bead, move_bead, scale=True)
            # Subtle pale shell flash when drained
            shell = Q.Kit().ball((sx, y, 0.14), 0.068, pale_m, 10).ob(f"pc_pale_{row}_{sx}")
            S.move(shell, lambda g, df=dim_f: Matrix.Scale(0.01 if g < df else 1.0, 4), scale=True)
    _bio_lights(warm=(0.75, 1.0, 0.72), cool=(0.45, 0.85, 1.0))


def c05_artery(S):
    """Ride with slow bright blue-white oxygen beads down big curved femoral artery tunnel."""
    f0, show_f = S.f("C05", "oxygen") - 6, S.f("C05", "shows")
    S.track("lead_o2", lambda g: Vector((0.0, -0.4 + 3.2 * ramp01((g - f0) / 60.0), 0.02)))
    if S.ghost:
        return
    bio_world(S, (0.048, 0.008, 0.008), exposure=0.45)
    _tunnel_shell("c05_art", r=0.72, length=8.0, color=(0.34, 0.028, 0.026), light=(0.62, 0.09, 0.075), seed=9)
    rbc_msh, _ = rbc_mesh("c05_rbc", 0.105)
    o2_m = Q.col("c05_o2", (0.22, 0.86, 1.0), glow=3.2)
    for i in range(10):
        rbc = Q.put(f"c05_r_{i}", rbc_msh)
        bead = Q.Kit().ball((0, 0, 0), 0.044, o2_m, 12).ob(f"c05_o_{i}")
        ang = i * 1.4
        rx, rz = 0.24 * math.cos(ang), 0.20 * math.sin(ang)
        def mr(g, i=i, rx=rx, rz=rz):
            y = -1.6 + ((g - f0) * 0.048 + i * 0.78) % 7.2
            return Matrix.Translation((rx, y, rz)) @ Matrix.Rotation(g * 0.06 + i, 4, "Y")
        def mo(g, i=i, rx=rx, rz=rz):
            y = -1.2 + ((g - show_f + 22) * 0.052 + i * 0.65) % 6.8
            return Matrix.Translation((rx * 0.85, y, rz + 0.08))
        S.move(rbc, mr)
        S.move(bead, mo)
    _bio_lights(warm=(1.0, 0.56, 0.42), cool=(0.32, 0.84, 1.0))


def c06_cap(S):
    """Nearly empty muscle capillary between hungry red fibers: single sparse red cells release a few oxygen beads."""
    f0, short_f = S.f("C06", "minutes") - 4, S.f("C06", "short")
    if S.ghost:
        return
    bio_world(S, (0.048, 0.014, 0.016), exposure=0.56)
    # Surrounding hungry dark-red muscle fibers pressing close along both sides
    fib_m = Q.grain("c06_fib", (0.26, 0.036, 0.030), (0.48, 0.095, 0.072), scale=16, bump=0.48, dist=0.01, rough=0.42, coat=0.35)
    kf = Q.Kit()
    for side in (-1, 1):
        for iz in (-0.36, 0.0, 0.36):
            kf.tube([(side * 0.58, -1.8, iz), (side * 0.54, 4.8, iz)], 0.17, fib_m, n=14)
    kf.ob("hungry_fibers")
    # Translucent capillary tube down the center
    cap_m = Q.col("c06_cap_wall", (0.62, 0.16, 0.16), rough=0.14, coat=0.9, alpha=0.22)
    Q.Kit().tube([(0, -1.8, 0), (0, 4.8, 0)], 0.24, cap_m, n=24).ob("cap_tube")

    rbc_msh, _ = rbc_mesh("c06_rbc", 0.125)
    o2_m = Q.col("c06_o2", (0.22, 0.86, 1.0), glow=3.4)
    # Only 3 sparse red cells with HUGE empty gaps between them!
    for i in range(3):
        rbc = Q.put(f"c06_r_{i}", rbc_msh)
        def move_r(g, i=i):
            y = -0.8 + ((g - f0) * 0.058 + i * 2.55) % 7.5
            return Matrix.Translation((0.0, y, 0.0)) @ Matrix.Rotation(0.35 + g * 0.04, 4, "X")
        S.move(rbc, move_r)
        for j in (-1, 1):
            bead = Q.Kit().ball((0, 0, 0), 0.036, o2_m, 10).ob(f"c06_o_{i}_{j}")
            def move_o(g, i=i, j=j):
                y = -0.8 + ((g - f0) * 0.058 + i * 2.55) % 7.5
                snap = ramp01((g - short_f + 12) / 14.0) * 0.42
                return Matrix.Translation((j * (0.08 + snap), y + 0.06, 0.08 * j))
            S.move(bead, move_o)
    _bio_lights(warm=(1.0, 0.56, 0.42), cool=(0.38, 0.84, 1.0), key_p=72, rim_p=55)


def c07_pantry(S):
    """Golden stored sugar clusters split & flash; mitochondria sit dark & idle; dark debt beads pile up on tunnel floor."""
    _f0, sugar_f, debt_f = S.f("C07", 0), S.f("C07", "sugar"), S.f("C07", "debt")
    if S.ghost:
        return
    bio_world(S, (0.038, 0.022, 0.010), exposure=0.45)
    _tunnel_shell("c07_wall", color=(0.22, 0.035, 0.024), light=(0.40, 0.08, 0.05))
    # Dark idle mitochondria parked beside pantry
    dark_mito_m = Q.col("mito_idle", (0.14, 0.09, 0.11), rough=0.58)
    mm = mito_mesh("c07_mito_m", 0.48, 0.14, mat=dark_mito_m)
    for i, (mx, my, mz) in enumerate(((-0.56, 0.65, 0.25), (0.58, 1.55, 0.28), (-0.54, 2.35, 0.22))):
        Q.put(f"idle_mito_{i}", mm, None, (mx, my, mz), (0.0, 0.2, 1.57))

    # Golden sugar (glycogen) pantry clusters along right/left walls that flash and split
    sugar_m = Q.col("sugar_gold", (1.0, 0.72, 0.14), glow=4.2)
    debt_m = Q.col("debt_dark", (0.12, 0.10, 0.16), rough=0.35, coat=0.72)
    for i in range(14):
        sx = -0.46 if i % 2 == 0 else 0.46
        sy = -0.3 + i * 0.28
        sz = 0.02 + (i % 3) * 0.14
        split_f = sugar_f - 10 + i * 2.2
        g_ob = Q.Kit().ball((0, 0, 0), 0.068, sugar_m, 12).ob(f"sugar_{i}")
        d_ob = Q.Kit().ball((0, 0, 0), 0.056, debt_m, 12).ob(f"debt_{i}")
        def pg(g, sx=sx, sy=sy, sz=sz, sf=split_f):
            u = ramp01((g - sf) / 10.0)
            sc = 1.0 + 0.35 * pulse01(g - sf, 5.0) - 0.55 * u
            return Matrix.Translation((sx * (1.0 - 0.18 * u), sy, sz)) @ Matrix.Scale(max(0.15, sc), 4)
        def pd(g, sx=sx, sy=sy, sz=sz, sf=split_f, i=i):
            if g < sf:
                return Matrix.Translation((0, 0, -5.0)) @ Matrix.Scale(0.001, 4)
            u = ramp01((g - sf) / 22.0)
            px = (i % 5 - 2) * 0.11
            py = 0.25 + (i // 5) * 0.14
            pz = -0.42 + (i % 3) * 0.07
            return Matrix.Translation((sx * (1 - u) + px * u, sy * (1 - u) + py * u, sz * (1 - u) + pz * u))
        S.move(g_ob, pg, scale=True)
        S.move(d_ob, pd, scale=True)
    # Extra growing dark base pile rising on "debt"
    pile_m = Q.col("debt_pile", (0.10, 0.08, 0.13), rough=0.4)
    pile = Q.Kit().ball((0, 0.35, -0.46), 0.26, pile_m, 16, (1.45, 1.35, 0.55)).ob("debt_base_pile")
    S.move(pile, lambda g: Matrix.Scale(0.25 + 0.95 * ramp01((g - debt_f + 16) / 26.0), 4), scale=True)
    _bio_lights(warm=(1.0, 0.68, 0.26), cool=(0.45, 0.55, 0.90))


def c08_in(S):
    """After stopping: crowds of bright oxygen beads pick up dark debt beads from the pile and carry them away."""
    f0 = S.f("C08", "puffing")
    if S.ghost:
        return
    bio_world(S, (0.022, 0.028, 0.042), exposure=0.46)
    _tunnel_shell("c08_wall", color=(0.24, 0.04, 0.036), light=(0.46, 0.09, 0.075))
    o2_m = Q.col("c08_o2", (0.30, 0.92, 1.0), glow=7.2)
    debt_m = Q.col("c08_debt", (0.13, 0.11, 0.18), rough=0.38, coat=0.65)
    for i in range(16):
        px = (i % 4 - 1.5) * 0.15
        py = 0.2 + (i // 4) * 0.18
        pz = -0.36 + (i % 2) * 0.07
        pick_f = f0 - 6 + i * 2.5
        ob_o = Q.Kit().ball((0, 0, 0), 0.044, o2_m, 12).ob(f"clr_o_{i}")
        ob_d = Q.Kit().ball((0, 0, 0), 0.048, debt_m, 10).ob(f"clr_d_{i}")
        def po(g, px=px, py=py, pz=pz, pf=pick_f):
            if g < pf:
                u = ramp01((g - (pf - 12)) / 12.0)
                return Matrix.Translation((px * 1.4, py - 0.5 + 0.5 * u, 0.45 * (1 - u) + pz * u))
            u = ramp01((g - pf) / 18.0)
            return Matrix.Translation((px + 0.2 * u, py + 0.6 * u, pz + 0.95 * u))
        def pd(g, px=px, py=py, pz=pz, pf=pick_f):
            if g < pf:
                return Matrix.Translation((px, py, pz))
            u = ramp01((g - pf) / 18.0)
            return Matrix.Translation((px + 0.2 * u, py + 0.6 * u, pz + 0.95 * u + 0.06))
        S.move(ob_o, po)
        S.move(ob_d, pd)
    _bio_lights(warm=(0.90, 0.72, 0.56), cool=(0.30, 0.88, 1.0))


def c11_valve(S):
    """Y-fork of small leg arteries: muscular sphincter rings relax wide open and whole capillary net floods with red."""
    f0, vessels_f, open_f = S.f("C11", 0), S.f("C11", "vessels"), S.f("C11", "open")
    if S.ghost:
        return
    bio_world(S, (0.048, 0.012, 0.010), exposure=0.46)
    wall_m = Q.grain("c11_wall", (0.28, 0.036, 0.032), (0.58, 0.11, 0.088), scale=14, bump=0.42, dist=0.01, rough=0.38, coat=0.5)
    ring_m = Q.col("c11_ring", (0.86, 0.40, 0.24), rough=0.34, coat=0.60, glow=0.35)
    k = Q.Kit()
    # Main trunk approaching fork + two wide curving side branches
    k.tube([(0.0, -2.0, 0.0), (0.0, 0.2, 0.0)], 0.48, wall_m, n=24)
    k.tube([(0.0, 0.2, 0.0), (-0.52, 1.6, 0.08), (-0.95, 3.6, 0.16)], 0.36, wall_m, n=20)
    k.tube([(0.0, 0.2, 0.0), (0.52, 1.6, -0.06), (0.95, 3.6, -0.12)], 0.36, wall_m, n=20)
    k.ob("artery_fork")

    # Smooth-muscle sphincter rings opening wide on "slowly" -> "open wide"
    for side, (rx, ry, rz, yaw) in enumerate(((-0.28, 0.72, 0.04, 0.32), (0.28, 0.72, -0.03, -0.32))):
        ring = Q.Kit().tube([(0.30 * math.cos(a), 0.0, 0.30 * math.sin(a)) for a in np.linspace(0, TAU, 28)], 0.048, ring_m, n=10).ob(f"sphincter_{side}")
        def rmx(g, rx=rx, ry=ry, rz=rz, yaw=yaw, side=side):
            u = ramp01((g - vessels_f + side * 6) / 28.0)
            sc = 0.62 + 0.78 * u
            return Matrix.Translation((rx, ry, rz)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(sc, 4)
        S.move(ring, rmx, scale=True)

    # Red cells rushing through once rings open
    rbc_msh, _ = rbc_mesh("c11_rbc", 0.072)
    for i in range(18):
        rbc = Q.put(f"c11_r_{i}", rbc_msh)
        branch = -1 if i % 2 == 0 else 1
        def mr(g, i=i, branch=branch):
            open_u = ramp01((g - open_f + 18) / 20.0)
            spd = 0.018 + 0.085 * open_u
            y = 0.05 + ((g - f0) * spd + i * 0.24) % 3.6
            x = 0.0 if y < 0.2 else branch * min(0.9, (y - 0.2) * 0.32)
            return Matrix.Translation((x + 0.06 * math.sin(i * 2.1), y, 0.06 * math.cos(i * 1.7))) @ Matrix.Rotation(g * 0.08 + i, 4, "Y")
        S.move(rbc, mr)
    _bio_lights(warm=(1.0, 0.60, 0.44), cool=(0.48, 0.80, 1.0), key_p=72, rim_p=55)
    li = places.soft((-1.25, 0.65, 1.35), (-0.35, 1.2, 0.05), 28, (1.0, 0.62, 0.44), 1.0)
    if li is not None:
        li.visible_camera = False


def c12_heart(S):
    """Beating anatomical heart squeezing bottom-up -> roaring river fork: thin stream to stomach, huge 10x river to legs."""
    f0, ten_f = S.f("C12", 0), S.f("C12", "ten")
    if S.ghost:
        return
    bio_world(S, (0.048, 0.010, 0.010), exposure=0.48)
    heart_m = Q.grain("c12_heart_m", (0.36, 0.028, 0.024), (0.68, 0.11, 0.085), scale=12, bump=0.42, dist=0.012, rough=0.30, coat=0.72)
    kh = Q.Kit()
    # Multi-lobed organic beating heart positioned at (-0.15, 0.0, 0.38)
    kh.ball((-0.05, 0.0, -0.06), 0.34, heart_m, 26, (0.92, 0.85, 1.18))
    kh.ball((0.18, -0.08, 0.16), 0.22, heart_m, 20, (0.95, 0.85, 0.92))
    kh.ball((-0.20, -0.04, 0.20), 0.19, heart_m, 18, (0.85, 0.85, 0.92))
    # Big arched aorta dropping down into the leg river fork
    kh.tube([(-0.02, -0.02, 0.24), (0.02, 0.0, 0.56), (0.28, 0.04, 0.52), (0.36, 0.04, -0.25), (0.36, 0.04, -1.65)], 0.13, heart_m, n=20)
    heart = kh.ob("beating_heart")
    def beat_mx(g):
        # Accelerating heartbeat from bottom up
        phase = (g - f0) * (0.22 + 0.10 * ramp01((g - f0) / 80.0))
        s = 1.0 + 0.12 * math.sin(phase) ** 4
        return Matrix.Translation((-0.22, 0.0, 0.42)) @ Matrix.Diagonal((s, s, 1.0 / math.sqrt(s), 1.0))
    S.move(heart, beat_mx, scale=True)

    # Fork below heart: thin narrow vessel to stomach (+x), HUGE bulging vessel to legs (down -z / +y)
    wall_m = Q.col("c12_wall", (0.64, 0.14, 0.11), rough=0.18, coat=0.82, alpha=0.26)
    kv = Q.Kit()
    kv.tube([(0.14, 0.0, -0.65), (0.14, 0.0, -2.5)], 0.34, wall_m, n=24)  # HUGE leg river
    kv.tube([(0.14, 0.0, -0.78), (0.95, 0.0, -0.95)], 0.075, wall_m, n=14)  # thin stomach trickle
    kv.ob("c12_fork_tubes")

    rbc_msh, _ = rbc_mesh("c12_rbc", 0.068)
    # 30 crowded red cells roaring down leg artery!
    for i in range(30):
        rbc = Q.put(f"leg_rbc_{i}", rbc_msh)
        ang = i * 2.399
        rad = 0.06 + (i % 4) * 0.055
        def lr(g, i=i, ang=ang, rad=rad):
            surge = 0.045 + 0.075 * ramp01((g - ten_f + 16) / 18.0)
            z = -0.35 - ((g - f0) * surge + i * 0.12) % 2.1
            return Matrix.Translation((0.14 + rad * math.cos(ang), rad * math.sin(ang), z)) @ Matrix.Rotation(g * 0.1 + i, 4, "Z")
        S.move(rbc, lr)
    # Only 3 tiny red cells drifting to stomach side
    for i in range(3):
        rbc = Q.put(f"stom_rbc_{i}", rbc_msh)
        S.move(rbc, lambda g, i=i: Matrix.Translation((0.20 + ((g - f0) * 0.015 + i * 0.28) % 0.85, 0.0, -0.82 - 0.12 * i * 0.2)) @ Matrix.Scale(0.65, 4), scale=True)
    _bio_lights(warm=(1.0, 0.50, 0.36), cool=(0.45, 0.72, 1.0), key_p=58)


def c13_in(S):
    """Turning point inside thigh: bright oxygen beads flood bean-shaped mitochondria, lighting them up row by row; clean floor."""
    f0, catch_f = S.f("C13", 0), S.f("C13", "catches")
    if S.ghost:
        return
    bio_world(S, (0.042, 0.028, 0.016), exposure=0.48)
    _tunnel_shell("c13_wall", color=(0.30, 0.048, 0.036), light=(0.60, 0.14, 0.095))
    o2_m = Q.col("c13_o2", (0.32, 0.94, 1.0), glow=7.5)
    for i in range(6):
        side = -1 if i % 2 == 0 else 1
        y = -0.2 + i * 0.62
        light_f = catch_f - 8 + i * 5.0
        mt_m = Q.col(f"mito_lit_{i}", (1.0, 0.62, 0.18), glow=4.5)
        S.value(Q.glow(mt_m), "default_value", lambda g, lf=light_f: 0.2 + 5.8 * ramp01((g - lf) / 10.0))
        mm_i = mito_mesh(f"c13_mito_m_{i}", 0.46, 0.135, mat=mt_m)
        Q.put(f"lit_mito_{i}", mm_i, None, (side * 0.48, y, 0.10), (0, 0, 1.57))
    for i in range(18):
        ob = Q.Kit().ball((0, 0, 0), 0.038, o2_m, 10).ob(f"c13_b_{i}")
        def po(g, i=i):
            y = -1.2 + ((g - f0) * 0.09 + i * 0.28) % 4.8
            return Matrix.Translation((0.28 * math.sin(i * 1.9), y, 0.08 + 0.18 * math.cos(i * 1.3)))
        S.move(ob, po)
    _bio_lights(warm=(1.0, 0.78, 0.42), cool=(0.35, 0.90, 1.0), key_p=55)


def c16_in(S):
    """Warmed-up muscle tunnel: bright beads already waiting, mitochondria lit, golden pantry full, clean floor."""
    f0 = S.f("C16", "before") - 6
    if S.ghost:
        return
    bio_world(S, (0.044, 0.032, 0.018), exposure=0.48)
    _tunnel_shell("c16_wall", color=(0.30, 0.052, 0.040), light=(0.62, 0.14, 0.10))
    _filament_row(S, "c16_row", z=-0.10, y0=-1.6, y1=4.4, n_arms=9)
    lit_m = Q.col("c16_mito_lit", (1.0, 0.68, 0.22), glow=4.6)
    mm = mito_mesh("c16_mito_m", 0.44, 0.13, mat=lit_m)
    sugar_m = Q.col("c16_sugar", (1.0, 0.78, 0.18), glow=3.8)
    o2_m = Q.col("c16_o2", (0.32, 0.94, 1.0), glow=7.2)
    for i in range(5):
        side = -1 if i % 2 == 0 else 1
        y = -0.1 + i * 0.72
        Q.put(f"c16_mito_{i}", mm, None, (side * 0.50, y, 0.20), (0, 0, 1.57))
        Q.Kit().ball((-side * 0.48, y + 0.18, 0.24), 0.075, sugar_m, 10).ob(f"c16_sug_{i}")
    for i in range(16):
        ob = Q.Kit().ball((0, 0, 0), 0.036, o2_m, 10).ob(f"c16_o_{i}")
        def po(g, i=i):
            y = -1.0 + ((g - f0) * 0.08 + i * 0.30) % 4.5
            return Matrix.Translation((0.26 * math.sin(i * 1.7), y, 0.14 + 0.12 * math.cos(i * 2.1)))
        S.move(ob, po)
    _bio_lights(warm=(1.0, 0.80, 0.44), cool=(0.34, 0.92, 1.0), key_p=54)
