"""Ice rink stages for `skater`:
c01, c02 (stadium silhouette), c03 (Nina dizzy), c05, c06, c07 (blade friction macro),
c08 (arms wide), c09 (top-down smaller circle), c10 (hard work + ghost arm),
c11 (glow flows arm->waist + Nina copying), c12 (faster burst + Nina laughs), c16 (loop)."""
import math

import bpy
import moves
import places
import rig as R
from mathutils import Matrix, Vector
from props_kit import Kit, col, empty, put
from skater_kit import (
    FPS,
    KID2,
    MAYA_ICE,
    NINA_ICE,
    SKATE_SOLE,
    add_ambient_rink_lights,
    arrow_mesh,
    ease,
    ease5,
    ghost_mat,
    glow_mat,
    glow_ring,
    ice_grooves,
    ice_sit_pose,
    ice_spray,
    lerp,
    ribbon_trail,
    seal_aid,
    soft_energy_alpha,
    wrist_ribbon,
)


def _rink_extras(S, seed_off=0):
    """Alive neighborhood background skaters/watchers well behind the hero zone."""
    p1 = moves.stand("waiting", seed=10 + seed_off, at=(-4.8, 7.6, 0.0), yaw=-28.0, size=1.0, sole=SKATE_SOLE)
    S.person(
        "bg1",
        base=p1["base"],
        drive=p1["drive"],
        root=p1["root"],
        look={"build": "man", "skin": "#d09b79", "hair": "#3a281d", "hairdo": "short", "top": "jacket:#243850", "bottom": "trousers:#222630", "shoes": "skates:#252a33:#9aa2b0", "hat": "beanie:#b0452e"},
        extra=True,
        seed=10 + seed_off,
    )
    p2 = moves.stand("cold", seed=11 + seed_off, at=(4.4, 8.2, 0.0), yaw=24.0, size=0.92, sole=SKATE_SOLE)
    S.person(
        "bg2",
        base=p2["base"],
        drive=p2["drive"],
        root=p2["root"],
        look={"build": "teen", "skin": "#926043", "hair": "#18100d", "hairdo": "curly", "top": "puffer:#2b6c64", "bottom": "joggers:#20242e", "shoes": "skates:#eceae6:#b9b6b2", "scarf": "#e2c898"},
        extra=True,
        size=0.92,
        seed=11 + seed_off,
    )


def _barrier_nina_pose(arms_mode="watch"):
    """Nina standing beside the rink center watching Maya (arms down, wide, or hugging chest)."""
    p = moves.bases(SKATE_SOLE)["STAND_RELAXED"]
    p = dict(p)
    if arms_mode == "wide":
        p["haR"] = (-0.58, -0.10, 1.18)
        p["haL"] = (0.58, -0.10, 1.18)
    elif arms_mode == "hug":
        p["haR"] = (-0.08, -0.22, 1.10)
        p["haL"] = (0.08, -0.22, 1.10)
        p["hadR"] = (0.5, -0.8, 0.1)
        p["hadL"] = (-0.5, -0.8, 0.1)
        p["curlR"] = 0.7
        p["curlL"] = 0.7
    return p


def _energy_stream(S, name, p_from_fn, p_to_fn, n=12, color=(1.0, 0.66, 0.18), strength=6.0, speed=1.4, r=0.022):
    """Flowing warm honey-like energy orbs traveling from p_from to p_to."""
    m = glow_mat(name, color, strength=strength, alpha=0.92)
    root = empty(name)
    for i in range(n):
        ob = Kit().ball((0, 0, 0), r, m, 10).ob(f"{name}_{i}", root)
        ob.visible_shadow = False

        def fn(g, i=i):
            u = ((g / FPS) * speed + i / n) % 1.0
            a = p_from_fn(g)
            b = p_to_fn(g)
            mid = a.lerp(b, 0.5) + Vector((0.0, -0.08 * math.sin(u * math.pi), 0.0))
            pos = ((1 - u) ** 2) * a + 2 * (1 - u) * u * mid + (u ** 2) * b
            sc = 0.55 + 0.55 * math.sin(u * math.pi)
            return Matrix.Translation(pos) @ Matrix.Scale(sc, 4)

        S.move(ob, fn, scale=True)
    return root


# ---------------------------------------------------------------- C01: HOOK
def c01(S):
    """Neighborhood rink: Maya spins tightly on one foot at center; Nina stands foreground watching in awe."""
    f0 = S.f("C01", 0.0)
    spin_m = moves.spin(f0 - 45, tight=(f0 - 30, f0 - 10), slow=1.4, ratio=2.7, at=(0.0, 0.85, 0.0), yaw=12.0, size=0.93, sole=SKATE_SOLE, face="focus")
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)

    nina_m = moves.stand("curious", seed=7, at=(-0.78, -1.55, 0.0), yaw=138.0, size=0.68, sole=SKATE_SOLE, face="surprise")
    S.person(
        "nina",
        base=nina_m["base"],
        drive=nina_m["drive"],
        root=nina_m["root"],
        look=NINA_ICE,
        size=0.68,
        keys=[(f0, {**moves.mood("surprise", 0.85), "look": (0.0, 0.85, 1.35)}, 4)],
        seed=7,
    )
    _rink_extras(S, 1)
    S.track("blade", lambda _g: Vector((0.0, 0.76, 0.04)))
    S.track("maya_mid", lambda _g: Vector((0.0, 0.85, 1.05)))
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.6, 1.15), warm_pos=(2.0, -3.4, 2.2), cool_pos=(-2.6, 3.2, 2.6), warm_p=165, cool_p=150)

    # Ring of fine snow thrown outward from Maya's single blade
    sp = ice_spray(S, "c01_spray", n=38, r0=0.04, r1=0.44, z_max=0.20, speed=1.6, seed=1)
    sp.location = (0.0, 0.75, 0.0)
    gr = ice_grooves("c01_grooves", loops=6, r0=0.02, dr=0.015)
    gr.location = (0.0, 0.75, 0.0)

    # Subtle thin swirling speed arcs echoing C16 loop (much cleaner than a waist hula hoop)
    for ri, (rr, zz, col_r, arc_len, sp_mul) in enumerate((
        (0.36, 0.94, (1.0, 0.62, 0.36), 0.38, 6.2),
        (0.30, 1.22, (0.55, 0.88, 1.0), 0.32, 7.4),
    )):
        ob_r, _ = glow_ring(f"c01_arc_{ri}", r=rr, thick=0.0045, z=zz, color=col_r, strength=3.6, alpha=0.58, arc=arc_len)
        S.move(ob_r, lambda g, sp_mul=sp_mul, ri=ri: Matrix.Translation((0.0, 0.85, 0.0)) @ Matrix.Rotation((g / FPS) * sp_mul + ri * 2.1, 4, "Z"))


# ---------------------------------------------------------------- C02: STADIUM RECORD (342 rpm, NO FACE!)
def c02(S):
    """Huge dark stadium rink, one bright pool of light. Real record holder: dark backlit silhouette only, NEVER a face."""
    f0 = S.f("C02", 0.0)
    f_more = S.f("C02", "more")

    # Fast spin until 'more', then slows visually so bun outline passes light 5 times across ice
    spin_m = moves.spin(f0 - 40, tight=(f0 - 30, f0 - 12), slow=1.9, ratio=3.0, at=(0.0, 0.0, 0.0), yaw=180.0, size=0.93, sole=SKATE_SOLE)

    # Custom root to give crisp dramatic 5-per-second slow-mo sweep after 'more'
    def rec_root(g):
        if g < f_more:
            ang = ((g - f0) / FPS) * math.tau * 5.7
        else:
            t0 = (f_more - f0) / FPS * 5.7
            ang = (t0 + ((g - f_more) / FPS) * 2.2) * math.tau
        return Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(0.93, 4)

    S.person("record", base=spin_m["base"], drive=spin_m["drive"], root=rec_root, look=MAYA_ICE, size=0.93, seed=9)
    S.track("rec_mid", lambda _g: Vector((0.0, 0.0, 1.05)))
    S.track("rec_blade", lambda _g: Vector((0.0, 0.0, 0.08)))
    if S.ghost:
        return

    places.ice_rink(S, style="stadium", people=0)

    # Turn record-holder figure into a pure dark silhouette (no recognizable face ever!)
    sil_m = col("record_silhouette", (0.012, 0.014, 0.018), rough=0.35, coat=0.5)
    for ob in bpy.data.objects:
        if ob.name.startswith("record:") and ob.type == "MESH":
            ob.data.materials.clear()
            ob.data.materials.append(sil_m)

    # Fine swirling speed streaks & luminous ice dust ring (no opaque lampshade cone!)
    for ri, (rr, zz, arc_l, spd) in enumerate((
        (0.34, 1.18, 0.42, 12.0),
        (0.38, 0.82, 0.36, 10.5),
        (0.30, 1.46, 0.32, 14.0),
        (0.44, 0.46, 0.46, 9.0),
    )):
        ob_a, ma = glow_ring(f"c02_arc_{ri}", r=rr, thick=0.005, z=zz, color=(0.82, 0.92, 1.0), strength=4.2, alpha=0.52, arc=arc_l)
        soft_energy_alpha(ma, lambda g: lerp(0.55, 0.14, ease((g - f_more) / 14.0)), S)
        S.move(ob_a, lambda g, spd=spd, ri=ri: Matrix.Rotation(((g - f0) / FPS) * spd + ri * 1.55, 4, "Z"))

    ice_spray(S, "c02_spray", n=48, r0=0.05, r1=0.68, z_max=0.32, speed=2.4, seed=2)
    ice_grooves("c02_grooves", loops=8, r0=0.03, dr=0.018, color=(0.82, 0.92, 1.0))

    # Dramatic cool rim spotlight behind her casting a long sweeping shadow forward over the lens
    rim = bpy.data.lights.new("stad_rim", "SPOT")
    rim.energy, rim.color, rim.spot_size, rim.spot_blend = 8500.0, (0.72, 0.88, 1.0), 0.55, 0.35
    ob_rim = put("stad_rim", rim, None, (0.0, 6.2, 3.2))
    R.aim(ob_rim, (0.0, 0.0, 0.9))


# ---------------------------------------------------------------- C03: NINA GETS DIZZY
def c03(S):
    """Setup 1: Nina tries spinning with arms out, stops dizzy, wobbles and sits down on the ice."""
    f0 = S.f("C03", 0.0)
    f_diz = S.f("C03", "dizzy")

    p_wide = moves.bases(SKATE_SOLE)["SKATE_WIDE"]
    p_wide = dict(p_wide)
    p_wide["ftR"] = (-0.18, -0.14, SKATE_SOLE)
    p_wide["ftrR"] = (0, 10, 0)
    p_sit = ice_sit_pose(SKATE_SOLE)

    def nina_root(g):
        if g < f_diz:
            u = (g - f0) / max(1.0, f_diz - f0)
            ang = math.tau * 2.2 * ease(u * 0.95)
            wob = 0.06 * math.sin(u * 14.0)
            return Matrix.Translation((wob, 0.0, 0.0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(0.68, 4)
        u2 = ease5((g - f_diz) / 22.0)
        ang = math.tau * 2.2 * 0.95 + 0.35 * math.sin(u2 * 4.5) * (1.0 - u2)
        return Matrix.Translation((0.0, 0.0, 0.0)) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Scale(0.68, 4)

    def _lerp_ch(k, g):
        u = ease5((g - f_diz) / 20.0)
        val = tuple(lerp(a, b, u) for a, b in zip(p_wide[k], p_sit[k], strict=True))
        return (1.0, val)

    nina_drive = {k: (lambda g, k=k: _lerp_ch(k, g)) for k in ("pel", "pelr", "sp", "ch", "ftR", "ftL", "ftrR", "ftrL", "haR", "haL")}

    S.person(
        "nina",
        base=p_wide,
        drive=nina_drive,
        root=nina_root,
        look=NINA_ICE,
        size=0.68,
        keys=[
            (f0, moves.mood("focus", 0.65), 4),
            (f_diz - 2, {**moves.mood("surprise", 0.9), "look": (0.8, -2.5, 1.0)}, 4),
            (f_diz + 10, {**moves.mood("pain", 0.65), "look": (-0.9, -2.0, 0.8)}, 5),
        ],
        seed=7,
    )
    _rink_extras(S, 3)
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 0.85), warm_pos=(1.8, -2.8, 2.0), cool_pos=(-2.2, 2.6, 2.4), warm_p=150, cool_p=130)
    # Dizzy glowing spiral arc right around seated Nina's head (not floating high like a halo)
    ob_d, m_d = glow_ring("dizzy_ring", r=0.22, thick=0.0065, z=0.72, color=(1.0, 0.78, 0.28), strength=4.2, alpha=0.0, arc=0.72)
    soft_energy_alpha(m_d, lambda g: 0.78 * ease((g - f_diz) / 8.0), S)
    S.move(ob_d, lambda g: Matrix.Rotation((g - f_diz) / FPS * 5.2, 4, "Z") @ Matrix.Rotation(math.radians(10), 4, "X"))


# ---------------------------------------------------------------- C05: WHERE DOES THE SPEED COME FROM?
def c05(S):
    """Nina sits on the ice scratching her toe pick while watching Maya spin bright behind her; kid pushes seal aid."""
    f0 = S.f("C05", 0.0)
    f_come = S.f("C05", "come")

    p_sit = ice_sit_pose(SKATE_SOLE)
    nina_base = dict(p_sit)
    nina_base["look"] = (0.0, 2.8, 1.1)

    S.person(
        "nina",
        base=nina_base,
        look=NINA_ICE,
        at=(-0.38, -1.65, 0.0),
        yaw=-38.0,
        size=0.68,
        keys=[
            (f0, {**moves.mood("curious", 0.85), "look": (0.25, 2.6, 1.1), "headr": (0, 14, 0)}, 6),
            (f_come, {**moves.mood("doubt", 0.92), "look": (-0.15, -1.1, 0.12), "headr": (16, -6, 0)}, 8),
        ],
        seed=7,
    )

    spin_m = moves.spin(f0 - 25, tight=(f0 + 8, f0 + 26), slow=1.2, ratio=2.8, at=(0.25, 2.6, 0.0), yaw=0.0, size=0.93, sole=SKATE_SOLE)
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)

    # Kid pushing a bright blue plastic seal trainer gliding behind Nina!
    def kid_root(g):
        u = (g - f0) / FPS
        x = -2.2 + 0.85 * u
        y = 1.6 + 0.22 * math.sin(u * 0.9)
        return Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(math.radians(-78), 4, "Z") @ Matrix.Scale(0.58, 4)

    kp = moves.bases(SKATE_SOLE)["STAND"]
    kp = dict(kp)
    kp["haR"] = (-0.16, -0.34, 0.92)
    kp["haL"] = (0.16, -0.34, 0.92)
    S.person("kid_seal", base=kp, root=kid_root, look=KID2, extra=True, size=0.58, seed=19)
    S.track("nina_eyes", lambda g: S.joint("nina", "eyes", g))
    S.track("maya_mid", lambda _g: Vector((0.25, 2.6, 1.05)))
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=5)
    add_ambient_rink_lights(S, face_target=(-0.32, -1.65, 0.65), warm_pos=(1.6, -3.2, 2.1), cool_pos=(-2.0, 2.8, 2.5), warm_p=150, cool_p=130)

    seal = seal_aid("blue_seal")
    S.move(seal, lambda g: kid_root(g) @ Matrix.Translation((0.0, -0.62, 0.0)) @ Matrix.Scale(1.0 / 0.58, 4), scale=True)


# ---------------------------------------------------------------- C06: NOBODY PUSHES
def c06(S):
    """Lone skater turning on empty clean ice: free right foot lifts high off the ice on 'nobody', zero help."""
    f0 = S.f("C06", 0.0)
    f_no = S.f("C06", "nobody")

    spin_m = moves.spin(f0 - 15, tight=(f0 + 48, f0 + 72), slow=1.35, ratio=2.4, at=(0.0, 0.0, 0.0), yaw=8.0, size=0.93, sole=SKATE_SOLE, face="focus")
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)
    S.track("single_blade", lambda _g: Vector((0.0, -0.09, 0.05)))
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=4)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.15), warm_pos=(2.2, -3.6, 2.4), cool_pos=(-2.6, 3.4, 2.6), warm_p=175, cool_p=155)

    # Soft clean ring on the ice highlighting the completely empty circle around her single blade
    _, mr = glow_ring("empty_ice_ring", r=1.05, thick=0.010, z=0.008, color=(0.30, 0.85, 1.0), strength=3.4, alpha=0.0)
    soft_energy_alpha(mr, lambda g: 0.62 * ease((g - f_no + 6) / 14.0), S)
    ice_grooves("c06_grooves", loops=5, r0=0.025, dr=0.014)
    ice_spray(S, "c06_spray", n=28, r0=0.04, r1=0.36, z_max=0.16, speed=1.3, seed=6)


# ---------------------------------------------------------------- C07: BLADE BARELY RUBS THE ICE (MACRO)
def c07(S):
    """Macro at steel blade contact point: gleaming wet groove, crystals of snow, tiny short friction arrow close to axis."""
    f0 = S.f("C07", 0.0)
    f_so = S.f("C07", "so")
    f_slow = S.f("C07", "slows")

    spin_m = moves.spin(f0 - 40, tight=(f0 - 20, f0 - 4), slow=1.6, ratio=2.6, at=(0.0, 0.0, 0.0), yaw=0.0, size=0.93, sole=SKATE_SOLE, face="focus")
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)
    S.track("blade", lambda _g: Vector((0.0, -0.09, 0.055)))
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=5)
    add_ambient_rink_lights(S, face_target=(0.0, -0.09, 0.12), warm_pos=(1.6, -2.0, 0.8), cool_pos=(-1.8, 1.6, 1.2), warm_p=160, cool_p=150)

    ice_grooves("c07_grooves", loops=9, r0=0.018, dr=0.010, z=0.002, color=(0.86, 0.96, 1.0))
    # Wet gleaming film oval directly under the blade contact spot
    wet_m = col("wet_gleam", (0.72, 0.88, 1.0), rough=0.03, coat=1.0, glow=0.35)
    Kit().lathe([(0.0, 0.0015), (0.065, 0.0015)], wet_m, (0.0, -0.09, 0.0), n=28).ob("wet_spot").visible_shadow = False
    ice_spray(S, "c07_spray", n=36, r0=0.025, r1=0.28, z_max=0.14, speed=1.4, seed=7)

    # Vertical glowing axis rod right through the contact spot + tiny stubby orange friction arrow beside it
    axis_m = glow_mat("spin_axis", (0.35, 0.88, 1.0), strength=4.2, alpha=0.0)
    soft_energy_alpha(axis_m, lambda g: 0.72 * ease((g - f_so + 4) / 10.0), S)
    Kit().tube([(0.0, -0.09, 0.01), (0.0, -0.09, 1.75)], 0.007, axis_m, n=10).ob("axis_line").visible_shadow = False

    fr_ob, fr_m = arrow_mesh("friction_arrow", length=0.22, r=0.018, color=(1.0, 0.34, 0.08), strength=8.0, alpha=0.0)
    soft_energy_alpha(fr_m, lambda g: 0.96 * ease((g - f_so + 2) / 8.0) * (1.0 - 0.72 * ease((g - f_slow) / 14.0)), S)
    S.move(fr_ob, lambda g: Matrix.Translation((0.05, -0.09, 0.09)) @ Matrix.Rotation(math.radians(-18) - 0.5 * ease((g - f_slow) / 16.0), 4, "Z"))


# ---------------------------------------------------------------- C08: ARMS STRETCHED OUT WIDE
def c08(S):
    """Maya turns slowly (~1 rev/s), face clear; arms stretch wide leaving twin glowing fingertip circle trails."""
    f0 = S.f("C08", 0.0)
    f_arms = S.f("C08", "arms")

    spin_m = moves.spin(f0 - 20, tight=(f0 + 400, f0 + 420), slow=0.88, ratio=2.8, at=(0.0, 0.0, 0.0), yaw=-28.0, size=0.93, sole=SKATE_SOLE, face="calm")
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)

    # Nina at barrier copying wide arms pose without noticing
    n_m = moves.stand("curious", seed=7, at=(1.85, 1.55, 0.0), yaw=42.0, size=0.68, sole=SKATE_SOLE, arms=False, pose=_barrier_nina_pose("wide"))
    S.person("nina", base=n_m["base"], drive=n_m["drive"], root=n_m["root"], look=NINA_ICE, size=0.68, keys=[(f0, moves.mood("curious", 0.8), 6)], seed=7)
    _rink_extras(S, 8)
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.25), warm_pos=(2.2, -3.5, 2.3), cool_pos=(-2.4, 3.2, 2.6), warm_p=165, cool_p=145)

    # Glowing fingertip trails tracing a huge smooth circle in the air
    ribbon_trail(S, "trail_r", lambda g: S.joint("maya", "handR", g), span=22, step=0.65, thick=0.013, color=(0.24, 0.86, 1.0), strength=5.0, alpha=0.82)
    ribbon_trail(S, "trail_l", lambda g: S.joint("maya", "handL", g), span=22, step=0.65, thick=0.013, color=(1.0, 0.66, 0.24), strength=5.0, alpha=0.82)

    _, mr = glow_ring("wide_circle", r=0.68, thick=0.011, z=1.22, color=(0.24, 0.86, 1.0), strength=4.2, alpha=0.0)
    soft_energy_alpha(mr, lambda g: 0.72 * ease((g - f_arms + 4) / 14.0), S)


# ---------------------------------------------------------------- C09: SMALLER CIRCLE (TOP-DOWN)
def c09(S):
    """Straight down top view: Maya pulls arms in, glowing ring shrinks inside the faint outer wide reference ring."""
    f0 = S.f("C09", 0.0)
    f_pull = S.f("C09", "pull")
    f_small = S.f("C09", "smaller")

    spin_m = moves.spin(f0 - 40, tight=(f_pull, f_small - 4), slow=0.95, ratio=2.9, at=(0.0, 0.0, 0.0), yaw=-15.0, size=0.93, sole=SKATE_SOLE, face="focus")
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.2), warm_pos=(2.0, -3.2, 3.0), cool_pos=(-2.0, 3.0, 3.2), warm_p=170, cool_p=150)

    # Outer wide reference ring (stays faint for crisp comparison!)
    _, m_wide = glow_ring("c09_wide", r=0.68, thick=0.013, z=1.22, color=(0.24, 0.84, 1.0), strength=3.6, alpha=0.78)
    soft_energy_alpha(m_wide, lambda g: lerp(0.82, 0.28, ease5((g - f_pull) / max(1.0, f_small - f_pull))), S)

    # Inner small glowing ring blooming brightly as arms cross at chest
    _, m_small = glow_ring("c09_small", r=0.25, thick=0.013, z=1.18, color=(1.0, 0.68, 0.22), strength=5.6, alpha=0.0)
    soft_energy_alpha(m_small, lambda g: 0.90 * ease5((g - f_pull + 2) / max(1.0, f_small - f_pull)), S)

    ribbon_trail(S, "c09_tr", lambda g: S.joint("maya", "handR", g), span=14, step=1, thick=0.014, color=(1.0, 0.72, 0.26), strength=5.0, alpha=0.80)
    ribbon_trail(S, "c09_tl", lambda g: S.joint("maya", "handL", g), span=14, step=1, thick=0.014, color=(0.30, 0.88, 1.0), strength=5.0, alpha=0.80)


# ---------------------------------------------------------------- C10: HARD WORK + FLY OUTWARD
def c10(S):
    """Camera turns WITH Maya: jaw set, glowing shoulder/arm xray, silk wrist ribbon flying straight out, ghost arm shoots tangentially."""
    f0 = S.f("C10", 0.0)
    f_want = S.f("C10", "want")
    f_fly = S.f("C10", "fly")

    spin_m = moves.spin(f0 - 40, tight=(f0 - 8, f0 + 38), slow=1.25, ratio=2.4, at=(0.0, 0.0, 0.0), yaw=0.0, size=0.93, sole=SKATE_SOLE, face="strain")
    look_xray = {
        **MAYA_ICE,
        "xray": {
            "at": ["shR", "elR", "shL", "elL"],
            "r": 0.12,
            "amount": [(0, 0.0), (10, 0.85), (120, 0.85)],
            "show": ["muscle", "bone"],
            "fire": {"at": ["shR", "elR"], "r": 0.11, "amount": [(0, 0.3), (20, 1.0)], "power": 2.1, "color": "#ff8828"},
        },
    }
    S.person(
        "maya",
        base=spin_m["base"],
        drive=spin_m["drive"],
        root=spin_m["root"],
        look=look_xray,
        size=0.93,
        keys=[(f0, moves.mood("strain", 0.85), 6)],
        seed=5,
    )
    def maya_face_cam(g):
        return spin_m["root"](g) @ Vector((0.18, -1.35, 1.38))

    def maya_wide_cam(g):
        return spin_m["root"](g) @ Vector((0.68, -2.05, 1.45))

    S.track("maya_cam", maya_face_cam)
    S.track("maya_wide_cam", maya_wide_cam)
    S.track("maya_face", lambda g: S.joint("maya", "head", g))
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.25), warm_pos=(2.0, -3.2, 2.2), cool_pos=(-2.2, 2.8, 2.4), warm_p=180, cool_p=145)

    # Loose silk ribbon streaming straight outward from Maya's right wrist
    wrist_ribbon(S, "c10_ribbon", "maya", side="R", length=0.34, color=(1.0, 0.72, 0.22))

    # Translucent ghost arm shooting off tangentially outward on 'fly outward'
    gh_m = ghost_mat("ghost_arm_mat", (1.0, 0.56, 0.22), strength=4.2)
    gh_arm = Kit().tube([(0, 0, 0), (0.30, 0, 0), (0.56, 0, 0)], 0.042, gh_m, n=12, radii=[1.1, 0.9, 0.65]).ob("ghost_arm")
    gh_arm.visible_shadow = False

    def gh_mx(g):
        u = ease((g - f_fly + 4) / 20.0)
        p_sh = S.joint("maya", "handR", g)
        out = Vector((p_sh.x, p_sh.y, 0.0))
        out = out.normalized() if out.length > 0.02 else Vector((1, 0, 0))
        tan = Vector((-out.y, out.x, 0.0))
        dir_v = (out * 0.45 + tan * 0.89).normalized()
        pos = p_sh + dir_v * (u * 0.65)
        sc = 0.02 if g < f_fly - 6 else (1.0 - 0.5 * u)
        return Matrix.Translation(pos) @ dir_v.to_track_quat("X", "Z").to_matrix().to_4x4() @ Matrix.Scale(sc, 4)

    S.move(gh_arm, gh_mx, scale=True)

    # Tangential arrow showing straight-line outward tendency
    arr_ob, arr_m = arrow_mesh("out_arrow", length=0.42, r=0.015, color=(1.0, 0.42, 0.16), strength=6.5, alpha=0.0)
    soft_energy_alpha(arr_m, lambda g: 0.90 * ease((g - f_want) / 10.0), S)
    S.move(arr_ob, lambda g: gh_mx(g))


# ---------------------------------------------------------------- C11: WORK CAN'T DISAPPEAR
def c11(S):
    """Warm golden glow runs from Maya's arms down to her waist/core; Nina at barrier hugs arms straining."""
    f0 = S.f("C11", 0.0)
    f_dis = S.f("C11", "disappear")

    spin_m = moves.spin(f0 - 40, tight=(f0 - 20, f0 - 6), slow=1.2, ratio=2.4, at=(0.0, 0.0, 0.0), yaw=-12.0, size=0.93, sole=SKATE_SOLE, face="focus")
    look_core = {
        **MAYA_ICE,
        "xray": {
            "at": ["shR", "shL", "chest", "belly"],
            "r": 0.14,
            "amount": [(0, 0.85), (90, 0.85)],
            "show": ["muscle", "bone"],
            "fire": {"at": ["belly", "chest"], "r": 0.13, "amount": [(0, 0.4), (32, 1.2)], "power": 2.4, "color": "#ffaa2e"},
        },
    }
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=look_core, size=0.93, seed=5)

    n_m = moves.stand("curious", seed=7, at=(1.65, -1.35, 0.0), yaw=-32.0, size=0.68, sole=SKATE_SOLE, arms=False)
    n_m = moves.gesture(n_m, "hug", f0, 75, "R")
    S.person(
        "nina",
        base=n_m["base"],
        drive=n_m["drive"],
        root=n_m["root"],
        look=NINA_ICE,
        size=0.68,
        keys=[(f_dis - 4, moves.mood("strain", 0.88), 6)],
        seed=7,
    )
    S.track("maya_core", lambda g: S.joint("maya", "belly", g))
    _rink_extras(S, 11)
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.15), warm_pos=(2.2, -3.5, 2.3), cool_pos=(-2.2, 2.8, 2.5), warm_p=165, cool_p=145)

    # Honey-like golden glow orbs streaming from both shoulders/arms down into waist core!
    _energy_stream(S, "flow_r", lambda g: S.joint("maya", "handR", g), lambda g: S.joint("maya", "belly", g), n=12, color=(1.0, 0.72, 0.20), strength=6.5, r=0.018)
    _energy_stream(S, "flow_l", lambda g: S.joint("maya", "handL", g), lambda g: S.joint("maya", "belly", g), n=12, color=(1.0, 0.72, 0.20), strength=6.5, r=0.018)

    # Soft warm golden energy aura gathering at Maya's waist (ghost fresnel, not a solid white ball)
    core_m = ghost_mat("waist_core", (1.0, 0.68, 0.18), strength=3.4)
    c_ob = Kit().ball((0, 0, 0), 0.105, core_m, 18).ob("waist_core")
    c_ob.visible_shadow = False
    S.move(c_ob, lambda g: Matrix.Translation(S.joint("maya", "belly", g)) @ Matrix.Scale(lerp(0.75, 1.18, ease((g - f0) / max(1.0, f_dis - f0))), 4), scale=True)


# ---------------------------------------------------------------- C12: GOES INTO THE SPIN -> FASTER!
def c12(S):
    """Core energy bursts into spinning light ring; Maya turns into a wine-red blur; Nina laughs joyfully!"""
    f0 = S.f("C12", 0.0)
    f_spin = S.f("C12", "spin")
    f_fast = S.f("C12", "faster")

    spin_m = moves.spin(f0 - 40, tight=(f_spin, f_fast - 6), slow=1.4, ratio=3.4, at=(0.0, 0.0, 0.0), yaw=-8.0, size=0.93, sole=SKATE_SOLE, face="joy")
    S.person("maya", base=spin_m["base"], drive=spin_m["drive"], root=spin_m["root"], look=MAYA_ICE, size=0.93, seed=5)

    n_m = moves.stand("curious", seed=7, at=(-1.15, -1.85, 0.0), yaw=142.0, size=0.68, sole=SKATE_SOLE, face="surprise")
    S.person(
        "nina",
        base=n_m["base"],
        drive=n_m["drive"],
        root=n_m["root"],
        look=NINA_ICE,
        size=0.68,
        keys=[
            (f0, moves.mood("surprise", 0.85), 5),
            (f_fast - 4, moves.mood("joy", 0.95), 7),
        ],
        seed=7,
    )
    _rink_extras(S, 12)
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.0, 1.15), warm_pos=(2.2, -3.5, 2.3), cool_pos=(-2.2, 2.8, 2.5), warm_p=175, cool_p=150)

    # Bursting golden-crimson thin speed arcs around Maya (no chunky hula hoop)
    ob_r, mr = glow_ring("c12_burst", r=0.38, thick=0.008, z=1.02, color=(1.0, 0.56, 0.24), strength=6.2, alpha=0.82, arc=0.62)
    soft_energy_alpha(mr, lambda g: lerp(0.35, 0.92, ease((g - f_spin) / 14.0)), S)
    S.move(ob_r, lambda g: Matrix.Rotation((g - f0) / FPS * 9.5, 4, "Z") @ Matrix.Scale(lerp(0.70, 1.15, ease((g - f_spin) / 18.0)), 4))

    # Fast crisp speed arcs replacing the solid red cone
    for ri, (rr, zz, col_a, arc_l, spd) in enumerate((
        (0.36, 1.08, (1.0, 0.45, 0.24), 0.44, 12.0),
        (0.42, 0.78, (1.0, 0.24, 0.34), 0.40, 10.0),
        (0.30, 1.38, (1.0, 0.76, 0.32), 0.38, 13.5),
    )):
        ob_a, ma = glow_ring(f"c12_arc_{ri}", r=rr, thick=0.006, z=zz, color=col_a, strength=5.2, alpha=0.0, arc=arc_l)
        soft_energy_alpha(ma, lambda g: lerp(0.0, 0.78, ease((g - f_fast + 12) / 14.0)), S)
        S.move(ob_a, lambda g, spd=spd, ri=ri: Matrix.Rotation(((g - f0) / FPS) * spd + ri * 2.0, 4, "Z"))

    ice_spray(S, "c12_spray", n=48, r0=0.04, r1=0.62, z_max=0.30, speed=2.2, seed=12)
    ice_grooves("c12_grooves", loops=8, r0=0.025, dr=0.016)


# ---------------------------------------------------------------- C16: LOOP BACK TO C01
def c16(S):
    """Next Saturday: Nina glides in, toe off ice, pulls arms in for her first clean fast spin!
    Maya watches smiling, smaller kid stares up in awe — matching C01 framing for seamless loop."""
    f0 = S.f("C16", 0.0)
    f_just = S.f("C16", "just")

    spin_n = moves.spin(f0 - 10, tight=(f_just, f_just + 20), slow=1.1, ratio=2.9, at=(0.0, 0.85, 0.0), yaw=-14.0, size=0.68, sole=SKATE_SOLE, face="joy")
    S.person(
        "nina",
        base=spin_n["base"],
        drive=spin_n["drive"],
        root=spin_n["root"],
        look=NINA_ICE,
        size=0.68,
        keys=[
            (f0, moves.mood("focus", 0.7), 6),
            (f_just + 6, moves.mood("joy", 0.95), 7),
        ],
        seed=7,
    )

    # Maya watching proudly in background with relaxed smile
    m_pose = moves.stand("relaxed", seed=5, at=(-1.15, 2.15, 0.0), yaw=-28.0, size=0.93, sole=SKATE_SOLE, face="joy")
    S.person("maya", base=m_pose["base"], drive=m_pose["drive"], root=m_pose["root"], look=MAYA_ICE, size=0.93, keys=[(f0, moves.mood("joy", 0.75), 6)], seed=5)

    # Smaller kid framing left foreground edge (not blocking Nina!), echoing C01 composition
    k_pose = moves.stand("curious", seed=19, at=(-0.92, -1.38, 0.0), yaw=128.0, size=0.58, sole=SKATE_SOLE, face="surprise")
    S.person("kid", base=k_pose["base"], drive=k_pose["drive"], root=k_pose["root"], look=KID2, size=0.58, keys=[(f0, moves.mood("surprise", 0.85), 6)], seed=19)
    _rink_extras(S, 16)
    if S.ghost:
        return

    places.ice_rink(S, style="neighborhood", people=6)
    add_ambient_rink_lights(S, face_target=(0.0, 0.65, 0.95), warm_pos=(2.0, -3.4, 2.2), cool_pos=(-2.6, 3.2, 2.6), warm_p=165, cool_p=150)

    sp = ice_spray(S, "c16_spray", n=32, r0=0.03, r1=0.36, z_max=0.16, speed=1.5, seed=16)
    sp.location = (0.0, 0.75, 0.0)
    # Thin swirling violet-white arc echoing C01 loop cleanly
    for ri, (rr, zz, arc_l, spd) in enumerate((
        (0.26, 0.78, 0.40, 7.2),
        (0.30, 0.56, 0.36, 6.0),
    )):
        ob_r, mr = glow_ring(f"c16_arc_{ri}", r=rr, thick=0.0045, z=zz, color=(0.74, 0.48, 1.0), strength=4.2, alpha=0.0, arc=arc_l)
        soft_energy_alpha(mr, lambda g: 0.72 * ease((g - f_just) / 10.0), S)
        S.move(ob_r, lambda g, spd=spd, ri=ri: Matrix.Translation((0.0, 0.85, 0.0)) @ Matrix.Rotation(((g - f0) / FPS) * spd + ri * 2.4, 4, "Z"))
