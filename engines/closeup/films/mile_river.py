"""Các sân khấu bên đường chạy ven sông (`mile_river`): C08_bench, C09_lace, C10_start, C10_thigh, C10_faces, C13_out, C14_click."""
import math

import act
import moves
import places
import props as Q
from mathutils import Matrix, Vector
from mile_kit import (
    CLUB_LEADER,
    CLUB_SKINS,
    COACH,
    DAD_STROLLER,
    NINA,
    OLD_RUNNER_M,
    OLDER_WOMAN,
    STUDENT_A,
    STUDENT_B,
    breath_puffs,
    chalk_line,
    mix_v,
    ramp01,
    scull_boat,
    stroller_prop,
    thigh_xray,
)


def _river_setup(S, time="morning", *, bench=True, boats=True):
    ns = places.river_path(S, time=time, bench=bench, people=False)
    if boats:
        scull_boat(S, "scull_1", 24.0, 18.0, 2.2)
        scull_boat(S, "scull_2", 38.0, 42.0, -1.9)
    # Soft warm key fill so faces pop cleanly on mobile
    places.soft((1.8, -3.6, 2.1), (-0.4, 0.5, 1.25), 60, (1.0, 0.88, 0.74), 2.2)
    places.soft((-1.4, 3.8, 2.8), (0.0, 0.5, 1.3), 50, (0.72, 0.86, 1.0), 1.4)
    return ns


def c08_bench(S):
    """Nina dropped onto river bench facing river (+x), body still, only shoulders/chest pumping."""
    f0, puff_f = S.f("C08", 0), S.f("C08", "puffing")
    base = moves.seat_pose(seat=0.46, lean=16.0, look=(1.5, 0.55, 0.85), hands="thighs")
    mv = moves.stand("tired", seed=7, at=(-1.74, 0.55, 0.0), yaw=90.0, face="tired")
    def heave(f):
        b = math.sin((f - f0) * 0.42)
        return {
            "ch": (6.0 + 4.5 * b, 0.0, 0.0),
            "sp": (10.0 + 2.5 * b, 0.0, 0.0),
            "headr": (14.0 - 3.5 * b, 0.0, 0.0),
        }
    sit_mv = moves.Move(base, moves.drives(heave, ["ch", "sp", "headr"]), root=mv["root"])
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, {**moves.mood("tired", 1.0), "jaw": 0.52, "brow": 0.68}, 6),
        (puff_f, {**moves.mood("tired", 1.0), "jaw": 0.58}, 4),
    ], **sit_mv)
    # Distant living jogger along far side of river path (safe from lens)
    bg_run = moves.run(2.6, frm=(1.35, 22.0), to=(1.35, 8.0), start=f0 - 30, seed=42, face="calm", effort=0.15)
    S.person("bg_jogger", look=STUDENT_B, seed=42, extra=True, **bg_run)
    S.track("bench_face", lambda g: S.joint("hero", "head", g))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=True, boats=True)
    breath_puffs(S, "c08_breath", lambda g: S.joint("hero", "eyes", g) + Vector((0.02, 0.0, -0.06)), f0 + 2, period=16, dir_vec=(1.0, 0.0, 0.14), alpha=0.26)
    places.haze(S)


def c09_lace(S):
    """Nina sad pulling lace at bench -> older woman runner slows, shakes head kindly, holds out hand, Nina looks up smiling."""
    f0, mean_f, unfit_f = S.f("C09", 0), S.f("C09", "mean"), S.f("C09", "unfit")
    base = moves.seat_pose(seat=0.46, lean=32.0, look=(1.1, 0.55, 0.25), hands="hang")
    mv_root = moves.stand("tired", seed=7, at=(-1.74, 0.55, 0.0), yaw=90.0)["root"]
    def reach_lace(f):
        up = ramp01((f - unfit_f + 4) / 10.0)
        return {
            "pelr": (-4.0 * (1.0 - up), 0.0, 0.0),
            "sp": (20.0 * (1.0 - up) + 4.0 * up, 0.0, 0.0),
            "ch": (14.0 * (1.0 - up), 0.0, 0.0),
            "haR": Vector((-0.14, -0.34, 0.20 + 0.56 * up)),
            "hadR": (0.08, -0.88, -0.45 * (1.0 - up)),
            "hapR": (0.0, 0.0, -1.0),
            "curlR": 0.65 * (1.0 - up) + 0.20 * up,
            "haL": Vector((0.14, -0.32, 0.22 + 0.44 * up)),
            "hadL": (-0.08, -0.85, -0.5 * (1.0 - up)),
            "hapL": (0.0, 0.0, -1.0),
            "curlL": 0.60 * (1.0 - up) + 0.25 * up,
        }
    nina_mv = moves.Move(base, moves.drives(reach_lace, ["pelr", "sp", "ch", "haR", "hadR", "hapR", "curlR", "haL", "hadL", "hapL", "curlL"]), root=mv_root)
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, {**moves.mood("doubt", 0.90), "look": (-1.2, 0.55, 0.10)}, 6),
        (unfit_f - 4, {**moves.mood("surprise", 0.85), "look": (-0.25, 0.65, 1.48)}, 5),
        (unfit_f + 12, {**moves.mood("joy", 0.78), "look": (-0.25, 0.65, 1.48)}, 6),
    ], **nina_mv)

    # Older woman runner slows right in front/side of Nina (x=-0.35, y=0.95) facing Nina
    ow_in = moves.run(2.1, frm=(-0.25, 3.1), to=(-0.25, 0.88), start=f0 - 18, stop=mean_f - 2, seed=55, face="joy", effort=0.10)
    ow_stand = moves.stand("relaxed", seed=55, at=(-0.25, 0.88, 0.0), yaw=-105.0, face="joy", look=(-1.74, 0.55, 1.05))
    # Kind outstretched right hand toward Nina (widened natural clearance, no chest clip)
    offer = moves.hand_on(lambda g: Vector((-0.92, 0.72, 1.02)), "R", root=ow_stand["root"], had=(-0.75, -0.45, -0.15), hap=(0, 0, 1), curl=0.18, down=(0.0, 0.0, -1.0), out=0.35, body=ow_stand.pose)
    ow_stand = moves.blend(ow_stand, ow_stand.but("R", **offer), mean_f, mean_f + 10)
    ow_mv = moves.chain(ow_in, (mean_f - 2, ow_stand, 8))
    S.person("older_woman", look=OLDER_WOMAN, seed=55, keys=[
        (f0, moves.mood("joy", 0.82), 6),
        (mean_f, {"headr": (0, 0, -15)}, 4),
        (mean_f + 8, {"headr": (0, 0, 15)}, 4),
        (mean_f + 16, {"headr": (0, 0, 0)}, 6),
    ], **ow_mv)
    S.track("nina_lace", lambda g: S.joint("hero", "ballR", g) + Vector((0.0, 0.0, 0.04)))
    S.track("two_faces", lambda g: mix_v(S.joint("hero", "eyes", g), S.joint("older_woman", "eyes", g), 0.5))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=True, boats=True)
    places.haze(S)


def c10_start(S):
    """Club team of 6 lean runners explodes off chalk line on river path; coach stands beside holding stopwatch; Nina & older woman tag on behind."""
    f0, behind_f = S.f("C10", 0), S.f("C10", "behind")
    # Six club runners in two crisp staggered rows starting at y = 1.6..2.8 heading toward -y
    spots = [
        ("club_0", -0.85, 1.55, 3.35),
        ("club_1", 0.0, 1.55, 3.45),
        ("club_2", 0.85, 1.55, 3.30),
        ("club_3", -1.15, 2.75, 3.25),
        ("club_4", -0.25, 2.75, 3.32),
        ("club_5", 0.65, 2.75, 3.28),
    ]
    for i, (nm, x, y, spd) in enumerate(spots):
        look = {
            "build": "man" if i % 2 == 0 else "woman",
            "skin": CLUB_SKINS[i],
            "hair": "#1f1510" if i % 3 else "#4c3522",
            "hairdo": "buzz" if i % 2 == 0 else "ponytail",
            "top": "tee:#1d3b6b",
            "bottom": "shorts:#161b24",
            "shoes": "runners:#f0f2f6:#e8b92a",
        }
        mv = moves.run(spd, frm=(x, y), to=(x, y - 9.0), start=f0 + 4, seed=60 + i, face="strain", effort=0.72)
        S.person(nm, look=look, seed=60 + i, extra=(i >= 3), keys=[(behind_f, {**moves.mood("strain", 0.85), "jaw": 0.36}, 6)], **mv)

    # Nina and older woman tag on just behind row 2
    nina_mv = moves.run(2.95, frm=(-0.45, 4.05), to=(-0.45, -4.5), start=f0 + 8, seed=7, face="strain", effort=0.70)
    ow_mv = moves.run(3.05, frm=(0.45, 3.95), to=(0.45, -4.5), start=f0 + 6, seed=55, face="focus", effort=0.45)
    S.person("hero", look=NINA, seed=7, **nina_mv)
    S.person("older_woman", look=OLDER_WOMAN, seed=55, **ow_mv)

    # Coach standing cleanly off the path left side (x=-1.95, y=1.35) holding stopwatch rigidly in handR
    coach_mv = moves.stand("waiting", seed=77, at=(-1.95, 1.35, 0.0), yaw=-82.0, face="focus", look=(0.0, 1.5, 1.2))
    hold_sw = moves.hand_on(lambda g: Vector((-1.52, 1.28, 1.28)), "R", root=coach_mv["root"], had=(0.75, -0.5, 0.1), hap=(0, 0, 1), curl=0.75, down=(0, 0, -1), out=0.35, body=coach_mv.pose)
    coach_mv = coach_mv.but("R", **hold_sw)
    S.person("coach", look=COACH, seed=77, **coach_mv)
    S.track("club_front", lambda g: Vector((0.0, 1.55 - 3.35 * max(0.0, g - f0 - 4) / 30.0, 0.95)))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=False, boats=True)
    chalk_line("chalk_line", y=1.55, x0=-2.1, x1=2.1)
    sw = Q.stopwatch("coach_watch")
    S.move(sw.root, lambda g: S.bone("coach", "handR", g) @ Matrix.Translation(act.J["haR"] + Vector((0.0, -0.01, 0.02))))
    places.haze(S)


def c10_thigh(S):
    """Side-by-side see-through thighs: trained club leader fills fast while Nina's is about half full."""
    f0, gap_f = S.f("C10", "but"), S.f("C10", "sixty")
    leader_mv = moves.run(3.15, frm=(0.55, 2.0), to=(0.55, -5.0), start=f0 - 20, seed=61, face="relief", effort=0.20)
    nina_mv = moves.run(3.15, frm=(-0.45, 2.0), to=(-0.45, -5.0), start=f0 - 20, seed=7, face="strain", effort=0.75)
    S.person("leader", look={**CLUB_LEADER, "xray": thigh_xray(["hipR", "kneeR"], [(S.l("C10", "but") - 4, 0.95), (S.l("C10", 1), 0.95)], [(S.l("C10", "but"), 0.9)], color="#3ce8ff", power=2.8)}, seed=61, **leader_mv)
    S.person("hero", look={**NINA, "xray": thigh_xray(["hipR", "kneeR"], [(S.l("C10", "but") - 4, 0.95), (S.l("C10", 1), 0.95)], [(S.l("C10", "but"), 0.35)], color="#ff722a", power=1.6)}, seed=7, **nina_mv)
    S.track("two_thighs", lambda g: mix_v(S.joint("leader", "thighR", g), S.joint("hero", "thighR", g), 0.5))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=False, boats=True)
    # Dense bright blue-white beads filling leader's thigh rapidly; fewer sparse beads in Nina's thigh
    bm_fast = Q.col("o2_fast_c10", (0.28, 0.94, 1.0), glow=6.5)
    bm_slow = Q.col("o2_slow_c10", (0.28, 0.80, 1.0), glow=4.2)
    for i in range(12):
        ob = Q.Kit().ball((0, 0, 0), 0.022, bm_fast, 10).ob(f"o2_ldr_{i}")
        def p_l(g, i=i):
            u = ((g - f0 + i * 2.5) % 30.0) / 30.0
            a = S.bone("leader", "thighR", g) @ act.J["hipR"] + Vector((0.0, -0.03, 0.0))
            b = S.joint("leader", "kneeR", g) + Vector((0.0, -0.03, 0.04))
            return Matrix.Translation(mix_v(a, b, u))
        S.move(ob, p_l)
    for i in range(4):
        ob = Q.Kit().ball((0, 0, 0), 0.020, bm_slow, 10).ob(f"o2_nina_{i}")
        def p_n(g, i=i):
            u = ((g - f0 + i * 11.0) % 44.0) / 44.0
            a = S.bone("hero", "thighR", g) @ act.J["hipR"] + Vector((0.0, -0.03, 0.0))
            b = S.joint("hero", "kneeR", g) + Vector((0.0, -0.03, 0.04))
            return Matrix.Translation(mix_v(a, b, u * (0.55 + 0.35 * ramp01((g - gap_f) / 20.0))))
        S.move(ob, p_n)
    places.haze(S)


def c10_faces(S):
    """Medium two-shot: trained club leader already chatting easily while Nina still puffs beside him."""
    f0 = S.f("C10", "percent") - 6
    leader_mv = moves.run(3.15, frm=(0.55, 1.5), to=(0.55, -4.5), start=f0 - 20, seed=61, face="joy", effort=0.10)
    nina_mv = moves.run(3.15, frm=(-0.45, 1.5), to=(-0.45, -4.5), start=f0 - 20, seed=7, face="tired", effort=0.78)
    S.person("leader", look=CLUB_LEADER, seed=61, keys=[(f0, {**moves.mood("joy", 0.90), "look": (-0.45, 0.5, 1.48), "jaw": 0.22}, 5)], **leader_mv)
    S.person("hero", look=NINA, seed=7, keys=[(f0, {**moves.mood("tired", 0.92), "jaw": 0.52, "brow": 0.65}, 5)], **nina_mv)
    S.track("two_heads", lambda g: mix_v(S.joint("leader", "eyes", g), S.joint("hero", "eyes", g), 0.5))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=False, boats=True)
    breath_puffs(S, "c10_puff", lambda g: S.joint("hero", "eyes", g) + Vector((0, -0.02, -0.06)), f0, period=16, alpha=0.22)
    places.haze(S)


def c13_out(S):
    """Sunlit turning point: rise from Nina's matching-rhythm feet to her relaxed smiling face against sparkling river."""
    f0, pace_f, easy_f = S.f("C13", "same") - 6, S.f("C13", "pace"), S.f("C13", "easier")
    run_mv = moves.run(2.85, frm=(0.0, 2.5), to=(0.0, -5.5), start=f0 - 20, seed=7, face="relief", effort=0.05)
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, {**moves.mood("calm", 0.85), "jaw": 0.08}, 6),
        (pace_f, {**moves.mood("relief", 0.92), "look": (1.8, -1.0, 1.55)}, 8),
        (easy_f, {**moves.mood("joy", 0.92), "look": (2.0, -1.5, 1.62)}, 8),
    ], **run_mv)
    bg_ow = moves.run(2.85, frm=(-0.95, 5.2), to=(-0.95, -2.5), start=f0 - 20, seed=55, face="joy", effort=0.08)
    S.person("older_woman", look=OLDER_WOMAN, seed=55, extra=True, **bg_ow)
    S.track("nina_feet", lambda g: Vector((run_mv["root"](g).translation.x, run_mv["root"](g).translation.y, 0.14)))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=False, boats=True)
    places.haze(S)


def c14_click(S):
    """Flowing side glide passing dad with stroller, two students, older runner -> landing on Nina laughing at her watch."""
    f0, click_f, ten_f = S.f("C14", 0), S.f("C14", "click"), S.f("C14", "ten")
    # Spread runners cleanly along Y so the camera glides from y=+9 down to y=-1 without overlap
    dad_mv = moves.run(2.2, frm=(-0.5, 9.2), to=(-0.5, 4.5), start=f0 - 16, seed=81, arms="locked", face="relief", effort=0.10)
    dad_hold_r = moves.hand_on(lambda g: Vector((dad_mv["root"](g).translation.x + 0.20, dad_mv["root"](g).translation.y - 0.56, 0.96)), "R", root=dad_mv["root"], had=(0, -1, -0.1), hap=(0, 0, -1), curl=0.75, down=(0, 0, -1), out=0.25, body=dad_mv.pose)
    dad_hold_l = moves.hand_on(lambda g: Vector((dad_mv["root"](g).translation.x - 0.20, dad_mv["root"](g).translation.y - 0.56, 0.96)), "L", root=dad_mv["root"], had=(0, -1, -0.1), hap=(0, 0, -1), curl=0.75, down=(0, 0, -1), out=0.25, body=dad_mv.pose)
    dad_mv = dad_mv.but("R", **dad_hold_r).but("L", **dad_hold_l)
    S.person("dad", look=DAD_STROLLER, seed=81, keys=[(click_f - 10, moves.mood("joy", 0.85), 6)], **dad_mv)

    st_a = moves.run(2.4, frm=(-0.85, 5.2), to=(-0.85, -1.0), start=f0 - 16, seed=82, face="joy", effort=0.10)
    st_b = moves.run(2.4, frm=(0.05, 5.35), to=(0.05, -0.85), start=f0 - 16, seed=83, face="joy", effort=0.10)
    old_m = moves.run(2.25, frm=(0.85, 2.8), to=(0.85, -3.5), start=f0 - 16, seed=84, face="relief", effort=0.08)
    S.person("student_a", look=STUDENT_A, seed=82, **st_a)
    S.person("student_b", look=STUDENT_B, seed=83, extra=True, **st_b)
    S.person("old_runner", look=OLD_RUNNER_M, seed=84, extra=True, **old_m)

    nina_mv = moves.run(2.45, frm=(-0.25, 0.2), to=(-0.25, -5.8), start=f0 - 16, seed=7, face="joy", effort=0.05)
    # On "ten to fifteen", Nina raises left wrist cleanly to glance at her watch and laughs
    moves.gesture(nina_mv, "watch", ten_f - 6, 40, "L")
    S.person("hero", look=NINA, seed=7, keys=[
        (f0, moves.mood("focus", 0.55), 6),
        (click_f, moves.mood("relief", 0.88), 6),
        (ten_f, {**moves.mood("joy", 1.0), "look": (-0.25, -0.6, 1.18), "jaw": 0.26}, 6),
    ], **nina_mv)
    S.track("nina_watch", lambda g: S.joint("hero", "handL", g) + Vector((0, 0, 0.04)))
    S.track("glide_anchor", lambda g: Vector((-0.25, 7.6 - 10.6 * ramp01((g - f0) / max(1.0, ten_f - f0 + 18)), 1.25)))
    if S.ghost:
        return
    _river_setup(S, "morning", bench=False, boats=True)
    stroller_prop(S, "stroller", lambda g: Matrix.Translation(dad_mv["root"](g).translation + Vector((0.0, -1.0, 0.0))))
    places.haze(S)
