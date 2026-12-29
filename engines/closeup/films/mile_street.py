"""Các sân khấu trên phố nhà gạch liền kề (`mile_street`): C01, C02, C04_face, C05_xray, C06_watch, C15, C16_xray, C17."""
import moves
import places
import props as Q
from mathutils import Matrix, Vector
from mile_kit import (
    BAKER,
    DOG_WALKER,
    FPS,
    NEW_RUNNER,
    NINA,
    bakery_rack,
    breath_puffs,
    bulldog,
    finish_photo,
    leash_rope,
    mix_v,
    thigh_xray,
    torso_leg_xray,
    wet_leaves,
)


def _rowhouse_street(S, time="dawn", *, leaves=True, photo=True, baker=True, walker=True, dog_look_f=None, dog_y0=-0.6, dog_v=0.85):
    ns = places.city_street(S, weather="dry", time=time, on="sidewalk", style="rowhouse", people=0, cars=False)
    if leaves:
        wet_leaves("wet_leaves")
    if photo:
        finish_photo("door_photo", at=(-2.56, 2.75, 1.98))
    if baker:
        bakery_rack("bakery_rack", at=(-1.96, 5.45, 0.0))
    # Always add a soft warm fill so Nina's face reads cleanly on a phone in dawn backlight
    places.soft((1.4, -4.2, 1.85), (-0.4, 0.4, 1.35), 55, (1.0, 0.86, 0.72), 1.8)
    places.soft((-1.2, 3.8, 2.6), (-0.4, 0.0, 1.3), 45, (0.72, 0.84, 1.0), 1.2)
    if walker:
        f_ref = S.film[0]
        def d_root(g):
            return Matrix.Translation((1.48, dog_y0 + dog_v * (g - f_ref) / FPS, 0.0))
        bulldog(S, "bulldog", d_root, look_back_f=dog_look_f)
        leash_rope(
            S,
            "leash",
            lambda g: S.joint("dog_walker", "handR", g),
            lambda g: d_root(g).translation + Vector((0.0, 0.16, 0.31)),
        )
    return ns


def _add_baker_and_walker(S, f_start, *, dog_y0=-0.6, dog_v=0.85, walker_nod_f=None):
    baker_mv = moves.stand("waiting", seed=21, at=(-1.35, 5.55, 0.0), yaw=-105.0, face="calm", look=(-1.95, 5.45, 0.95))
    moves.gesture(baker_mv, "wave", f_start + 12, 30, "R")
    S.person("baker", look=BAKER, seed=21, extra=False, **baker_mv)

    # Dog walker walks along curb side (+x = 1.48) toward +y (away/beside Nina, zero collision)
    walker_mv = moves.walk(dog_v, frm=(1.48, dog_y0 - 0.85), to=(1.48, dog_y0 - 0.85 + dog_v * 6.0), start=f_start - 10, seed=31, face="calm")
    keys = []
    if walker_nod_f is not None:
        keys = [
            (walker_nod_f - 4, {"look": (-0.3, walker_mv["root"](walker_nod_f).translation.y, 1.48), **moves.mood("joy", 0.55)}, 6),
            (walker_nod_f + 4, {"headr": (14, 0, -10)}, 5),
            (walker_nod_f + 12, {"headr": (0, 0, 0)}, 6),
        ]
    S.person("dog_walker", look=DOG_WALKER, seed=31, extra=False, keys=keys, **walker_mv)


def c01(S):
    """Hook: Nina taps finish-line photo at front step, hops off and sprints down dawn rowhouse street; smile slips on 'hardest'."""
    f0, mile_f, hard_f = S.f("C01", 0), S.f("C01", "mile"), S.f("C01", "hardest")
    # Nina starts on sidewalk just off her stoop facing door briefly, turns and sprints toward -y
    run_mv = moves.run(3.25, frm=(-0.42, 2.35), to=(-0.42, -5.6), start=f0 + 4, seed=7, face="joy", effort=0.25)
    # Subtle tap gesture at photo at start of shot while moving off
    keys = [
        (f0, {**moves.mood("joy", 0.85), "look": (-1.8, 2.6, 1.65)}, 4),
        (f0 + 10, {**moves.mood("focus", 0.75), "look": (-0.42, -4.0, 1.45)}, 6),
        (mile_f, {**moves.mood("joy", 0.65), "jaw": 0.14}, 6),
        (hard_f - 2, {**moves.mood("strain", 0.92), "jaw": 0.44, "brow": 0.65}, 5),
    ]
    S.person("hero", look=NINA, seed=7, keys=keys, **run_mv)
    _add_baker_and_walker(S, f0, dog_y0=-0.6, dog_v=0.80)
    S.track("nina_feet", lambda g: Vector((run_mv["root"](g).translation.x, run_mv["root"](g).translation.y, 0.14)))
    if S.ghost:
        return
    _rowhouse_street(S, "dawn", dog_y0=-0.6, dog_v=0.80)
    breath_puffs(S, "c01_breath", lambda g: S.joint("hero", "eyes", g) + Vector((0.0, -0.04, -0.07)), hard_f - 4, period=18, alpha=0.055)
    places.haze(S)


def c02(S):
    """'Your legs feel heavy, and you can't catch your breath.' Slowing heavy strides -> stops hands on knees, bulldog trots past & looks back."""
    f0, heavy_f, catch_f = S.f("C02", 0), S.f("C02", "heavy"), S.f("C02", "catch")
    slow_mv = moves.run(2.15, frm=(-0.45, 2.15), to=(-0.45, -1.35), start=f0 - 20, stop=catch_f - 4, seed=7, face="strain", effort=0.95)
    pant_mv = moves.pant(catch_f - 4, dur=95, bend=18, rest=False, **slow_mv.end, face="tired")
    hero_mv = moves.chain(slow_mv, (catch_f - 4, pant_mv, 8))
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, {**moves.mood("strain", 0.85), "jaw": 0.36}, 6),
        (heavy_f, {**moves.mood("pain", 0.65), "jaw": 0.42}, 6),
        (catch_f, {**moves.mood("tired", 1.0), "jaw": 0.56, "brow": 0.72}, 6),
    ], **hero_mv)
    _add_baker_and_walker(S, f0, dog_y0=-2.6, dog_v=0.92)
    S.track("nina_feet", lambda g: Vector((hero_mv["root"](g).translation.x, hero_mv["root"](g).translation.y, 0.14)))
    if S.ghost:
        return
    _rowhouse_street(S, "dawn", dog_y0=-2.6, dog_v=0.92, dog_look_f=catch_f + 12)
    breath_puffs(S, "c02_breath", lambda g: S.joint("hero", "eyes", g) + Vector((0.0, -0.04, -0.07)), catch_f - 2, period=16, alpha=0.07)
    places.haze(S)


def c04_face(S):
    """Quick cut-out at end of C04: Nina passing bulldog at corner, still smiling."""
    f0 = S.f("C04", "seconds") - 4
    run_mv = moves.run(2.85, frm=(-0.45, 0.85), to=(-0.45, -2.5), start=f0 - 18, seed=7, face="joy", effort=0.25)
    S.person("hero", look=NINA, seed=7, keys=[(f0, {**moves.mood("joy", 0.88), "look": (1.1, -0.6, 0.45)}, 5)], **run_mv)
    _add_baker_and_walker(S, f0, dog_y0=-0.6, dog_v=0.72)
    if S.ghost:
        return
    _rowhouse_street(S, "dawn", dog_y0=-0.6, dog_v=0.72)
    places.haze(S)


def c05_xray(S):
    """See-through Nina running down dawn street: lungs/heart -> slow oxygen trail lagging behind working thighs."""
    f0, oxy_f = S.f("C05", 0), S.f("C05", "oxygen")
    run_mv = moves.run(2.85, frm=(-0.45, 2.2), to=(-0.45, -4.0), start=f0 - 16, seed=7, face="strain", effort=0.55)
    look = {**NINA, "xray": torso_leg_xray([(S.l("C05", 0), 0.92), (S.l("C05", 1), 0.95)])}
    S.person("hero", look=look, seed=7, keys=[(f0, {**moves.mood("strain", 0.65), "jaw": 0.25}, 6)], **run_mv)
    _add_baker_and_walker(S, f0, dog_y0=1.2, dog_v=0.75)
    S.track("nina_mid", lambda g: S.joint("hero", "belly", g))
    if S.ghost:
        return
    _rowhouse_street(S, "dawn", dog_y0=1.2, dog_v=0.75)
    # Slow glowing oxygen beads lagging down her right leg artery from lungs -> heart -> hip
    bead_m = Q.col("o2_bead_xr", (0.28, 0.88, 1.0), glow=6.0)
    for i in range(6):
        b = Q.Kit().ball((0, 0, 0), 0.028, bead_m, 12).ob(f"o2_xr_{i}")
        def bpos(g, i=i):
            u = max(0.0, min(1.0, (g - oxy_f + 16 - i * 4.5) / 58.0))
            chest = S.joint("hero", "chest", g)
            pel = S.joint("hero", "belly", g)
            knee = S.joint("hero", "kneeR", g)
            if u < 0.55:
                p = mix_v(chest + Vector((0.02, 0.02, 0.04)), pel + Vector((-0.07, 0.04, -0.06)), u / 0.55)
            else:
                p = mix_v(pel + Vector((-0.07, 0.04, -0.06)), knee + Vector((-0.02, -0.02, 0.06)), (u - 0.55) / 0.45)
            sc = 0.01 if g < oxy_f - 16 + i * 4 else 1.0
            return Matrix.Translation(p) @ Matrix.Scale(sc, 4)
        S.move(b, bpos, scale=True)
    places.haze(S)


def c06_watch(S):
    """Brief street dive: sun glints off Nina's watch glass then camera dives into her glowing thigh."""
    f0, two_f = S.f("C06", 0), S.f("C06", "two")
    run_mv = moves.run(2.75, frm=(-0.45, 1.4), to=(-0.45, -2.5), start=f0 - 16, seed=7, face="strain", effort=0.65)
    look = {
        **NINA,
        "xray": thigh_xray(
            ["hipR", "kneeR"],
            [(S.l("C06", 0), 0.0), (S.l("C06", "two") - 2, 0.15), (S.l("C06", "minutes"), 0.92), (S.l("C06", 1), 0.95)],
            [(S.l("C06", 0), 0.15), (S.l("C06", "minutes"), 0.85)],
            color="#ff5a22",
        ),
    }
    S.person("hero", look=look, seed=7, keys=[(f0, {**moves.mood("strain", 0.78), "jaw": 0.34}, 5)], **run_mv)
    S.track("nina_watch", lambda g: S.joint("hero", "handL", g) + Vector((0, 0, 0.04)))
    if S.ghost:
        return
    _rowhouse_street(S, "dawn", walker=False)
    # Subtle morning sunlight flash star tight at watch glass on "two"
    flash_m = Q.col("watch_glint", (1.0, 0.96, 0.84), glow=9.5)
    glint = Q.Kit().ball((0, 0, 0), 0.012, flash_m, 10).ob("watch_glint")
    def gpos(g):
        sc = 0.001 + 1.6 * max(0.0, 1.0 - abs(g - two_f) / 5.0)
        return Matrix.Translation(S.joint("hero", "handL", g) + Vector((0.0, -0.01, 0.01))) @ Matrix.Scale(sc, 4)
    S.move(glint, gpos, scale=True)
    places.haze(S)


def c15(S):
    """Next morning, bright sun: Nina steps calmly off her stoop, brisk walk past smiling dog walker -> easy jog."""
    f0, walk_f, jog_f = S.f("C15", 0), S.f("C15", "walk"), S.f("C15", "jog")
    walk_mv = moves.walk(1.48, frm=(-0.42, 2.35), to=(-0.42, 0.15), start=f0 + 2, stop=jog_f - 4, seed=7, face="joy")
    jog_mv = moves.run(2.45, frm=walk_mv.end["at"], to=(-0.42, -3.2), start=jog_f - 8, seed=7, face="relief", effort=0.10)
    hero_mv = moves.chain(walk_mv, (jog_f - 6, jog_mv, 12))
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, {**moves.mood("calm", 0.85), "look": (-1.5, 2.5, 1.55)}, 6),
        (walk_f, {**moves.mood("joy", 0.72), "look": (1.2, 0.5, 1.50)}, 6),
        (jog_f, {**moves.mood("relief", 0.90), "jaw": 0.05}, 8),
    ], **hero_mv)
    _add_baker_and_walker(S, f0, dog_y0=-0.8, dog_v=0.72, walker_nod_f=walk_f + 4)
    S.track("nina_feet", lambda g: Vector((hero_mv["root"](g).translation.x, hero_mv["root"](g).translation.y, 0.14)))
    if S.ghost:
        return
    _rowhouse_street(S, "morning", dog_y0=-0.8, dog_v=0.72)
    places.haze(S)


def c16_xray(S):
    """See-through Nina calmly jogging past baker on bright morning street: pipes glowing open early."""
    f0 = S.f("C16", 0)
    run_mv = moves.run(2.45, frm=(-0.42, 4.2), to=(-0.42, 0.2), start=f0 - 16, seed=7, face="relief", effort=0.08)
    look = {**NINA, "xray": torso_leg_xray([(S.l("C16", 0), 0.90), (S.l("C16", 1), 0.95)], color="#3ce8ff")}
    S.person("hero", look=look, seed=7, keys=[(f0, {**moves.mood("relief", 0.9), "jaw": 0.04}, 6)], **run_mv)
    _add_baker_and_walker(S, f0, dog_y0=-1.6, dog_v=0.65)
    S.track("nina_mid", lambda g: S.joint("hero", "belly", g))
    if S.ghost:
        return
    _rowhouse_street(S, "morning", dog_y0=-1.6, dog_v=0.65)
    # Full glowing open stream already flowing smoothly all the way down her leg
    bead_m = Q.col("o2_open_xr", (0.28, 0.94, 1.0), glow=6.5)
    for i in range(10):
        b = Q.Kit().ball((0, 0, 0), 0.025, bead_m, 10).ob(f"o2_open_{i}")
        def bpos(g, i=i):
            u = ((g - f0 + i * 3.8) % 38.0) / 38.0
            chest = S.joint("hero", "chest", g)
            pel = S.joint("hero", "belly", g)
            knee = S.joint("hero", "kneeR", g)
            p = mix_v(chest + Vector((0.0, 0.02, 0.04)), pel + Vector((-0.07, 0.04, -0.06)), u * 2.0) if u < 0.5 else mix_v(pel + Vector((-0.07, 0.04, -0.06)), knee + Vector((-0.02, -0.02, 0.04)), (u - 0.5) * 2.0)
            return Matrix.Translation(p)
        S.move(b, bpos)
    places.haze(S)


def c17(S):
    """Loop ending: new runner panting at corner, Nina slows, shakes head kindly, waves him along, both jog off down street."""
    f0, you_f, start_f = S.f("C17", 0), S.f("C17", "you"), S.f("C17", "start")
    # New runner bent over panting on left side of sidewalk
    new_pant = moves.pant(f0 - 20, dur=int(start_f - f0 + 18), bend=1, back=14, at=(0.55, 0.0, 0.0), yaw=0.0, face="tired", rest=True)
    new_jog = moves.run(2.35, frm=(0.55, 0.0), to=(0.55, -5.0), start=start_f - 4, seed=15, face="relief", effort=0.15)
    new_mv = moves.chain(new_pant, (start_f - 6, new_jog, 10))
    S.person("newbie", look=NEW_RUNNER, seed=15, keys=[
        (f0, {**moves.mood("tired", 0.9), "jaw": 0.48}, 6),
        (you_f + 4, {**moves.mood("surprise", 0.72), "look": (-0.65, 0.1, 1.48)}, 5),
        (start_f, {**moves.mood("relief", 0.85), "jaw": 0.10}, 6),
    ], **new_mv)

    # Nina jogs in gently beside him, waves him along, then both jog off together
    nina_jog_in = moves.run(2.2, frm=(-0.55, 2.2), to=(-0.55, 0.25), start=f0 - 20, stop=f0 + 4, seed=7, face="joy", effort=0.08)
    nina_wait = moves.stand("relaxed", seed=7, at=(-0.55, 0.25, 0.0), yaw=-28.0, face="joy", look=(0.55, 0.0, 1.25))
    moves.gesture(nina_wait, "wave", you_f - 6, 22, "L")
    nina_off = moves.run(2.35, frm=(-0.55, 0.25), to=(-0.55, -5.0), start=start_f - 4, seed=7, face="joy", effort=0.08)
    nina_mv = moves.chain(nina_jog_in, (f0 + 4, nina_wait, 8), (start_f - 6, nina_off, 10))
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, {**moves.mood("joy", 0.85), "look": (0.55, 0.0, 1.2)}, 6),
        (you_f, {"headr": (0, 0, -14)}, 5),
        (you_f + 8, {"headr": (0, 0, 14)}, 5),
        (you_f + 16, {"headr": (0, 0, 0)}, 6),
    ], **nina_mv)
    S.track("both_mid", lambda g: mix_v(nina_mv["root"](g).translation, new_mv["root"](g).translation, 0.5) + Vector((0, 0, 1.0)))
    if S.ghost:
        return
    _rowhouse_street(S, "morning", walker=False, baker=False)
    places.haze(S)
