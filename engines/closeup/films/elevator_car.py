"""Modern office elevator stages: C01, C03, C04, C05, C14, C20, C21."""
import math

import bpy
import elevator_kit as K
import moves
import places
import props
import rig as R
from mathutils import Matrix, Vector
from props import Kit, col, glow, grain


def _office_car(S, *, front=False, side_glass=False, flicker_at=None, drop_fn=None, alarm_on=None, floor=15):
    """Build office elevator with warm readable face fill and optional clear-glass cutout."""
    pl = places.elevator(S, view="office", floor=floor, front=front, time="day")
    S.exposure = -0.35
    if side_glass:
        # Hide solid car shell & replace with brushed frame + clear_glass side walls
        for ob in list(bpy.data.objects):
            if ob.name.startswith("lift_car"):
                ob.hide_render = True
                ob.hide_viewport = True
        S.sky((0.03, 0.035, 0.045), 1.0)
        w, d, h = 2.0, 1.8, 2.45
        st = col("cg_steel", (0.36, 0.37, 0.39), rough=0.36, metal=0.65)
        rail = grain("cg_rail", (0.24, 0.13, 0.065), (0.42, 0.26, 0.14), scale=12, rough=0.35)
        fl = grain("cg_floor", (0.04, 0.042, 0.048), (0.11, 0.115, 0.12), scale=220, bump=0.08, dist=0.0005, rough=0.36, coat=0.3)
        gl = props.clear_glass("cg_glass", (0.94, 0.96, 0.97))
        k = Kit()
        k.box((w + 0.08, d + 0.08, 0.05), (0, 0, -0.025), fl, 0.004)
        k.box((w + 0.08, d + 0.08, 0.06), (0, 0, h + 0.03), col("cg_ceil", (0.10, 0.10, 0.11), rough=0.4, metal=0.6))
        for sx in (-1, 1):
            k.box((0.055, 0.055, h), (sx * w / 2, d / 2, h / 2), st, 0.004)
        for sx in (-1, 1):
            k.box((0.06, d, 0.10), (sx * w / 2, 0, 0.05), st, 0.003)
            k.box((0.06, d, 0.10), (sx * w / 2, 0, h - 0.05), st, 0.003)
            k.tube([(sx * (w / 2 - 0.06), -d / 2 + 0.12, 0.92), (sx * (w / 2 - 0.06), d / 2 - 0.12, 0.92)], 0.020, rail, n=14)
        k.box((w, 0.06, 0.10), (0, d / 2, 0.05), st, 0.003)
        k.box((w, 0.06, 0.10), (0, d / 2, h - 0.05), st, 0.003)
        k.tube([(-w / 2 + 0.12, d / 2 - 0.06, 0.92), (w / 2 - 0.12, d / 2 - 0.06, 0.92)], 0.020, rail, n=14)
        # Clear flat glass on left, right, and back walls (NO Q.glass mirror bug!)
        k.add([(-w / 2, -d / 2, 0.10), (-w / 2, d / 2, 0.10), (-w / 2, d / 2, h - 0.10), (-w / 2, -d / 2, h - 0.10)], [(0, 1, 2, 3)], gl, False)
        k.add([(w / 2, d / 2, 0.10), (w / 2, -d / 2, 0.10), (w / 2, -d / 2, h - 0.10), (w / 2, d / 2, h - 0.10)], [(0, 1, 2, 3)], gl, False)
        k.add([(w / 2, d / 2, 0.10), (-w / 2, d / 2, 0.10), (-w / 2, d / 2, h - 0.10), (w / 2, d / 2, h - 0.10)], [(0, 1, 2, 3)], gl, False)
        led = col("cg_led", (1.0, 0.92, 0.78), glow=5.5)
        for sx in (-0.5, 0.5):
            k.box((0.10, d - 0.3, 0.012), (sx, 0, h - 0.008), led, 0.002)
        k.ob("glass_car_body", pl.shell)

    if flicker_at is not None:
        for li in pl.lamps:
            def efn(g, f0=flicker_at):
                t = g - f0
                if t < 0:
                    return 28.0
                if 0 <= t < 4:
                    return 8.0
                if 4 <= t < 7:
                    return 26.0
                if 7 <= t < 11:
                    return 12.0
                return 24.0 + 3.0 * math.sin(g * 0.45)
            S.value(li.data, "energy", efn)
    else:
        for li in pl.lamps:
            li.data.energy = 26.0
    if drop_fn is not None:
        S.move(pl.shell, drop_fn)

    # Gentle warm key fill toward hero face so phone screens read clearly without blowout
    face_li = R.area((0.25, -1.08, 1.82), (0.05, 0.15, 1.48), 9.0, (1.0, 0.90, 0.78), 0.85)
    face_li.visible_camera = face_li.visible_glossy = False
    face_li.parent = pl.shell
    return pl


# ================================================================ C01
def car_hook(S):
    f_fall = S.f("C01", "falling")
    f_jump = S.f("C01", "jump")

    # Dan holds coffee cup in right hand, knees bend smoothly on "jump" (NO floor sinking!)
    m_stand = moves.stand("waiting", seed=7, at=(0.18, 0.10, 0.0), yaw=8.0)
    m_crouch = moves.stand("waiting", seed=7, pose="CROUCH", at=(0.18, 0.10, 0.0), yaw=8.0)
    m_dan = moves.blend(m_stand, m_crouch, f_jump - 4, f_jump + 14)
    m_dan = moves.carry(m_dan, "cup", "R")
    m_dan = m_dan.plus(moves.jolt(f_fall, 0.9))

    keys_dan = [
        (S.f("C01", 0), {**moves.mood("curious", 0.55), "look": (-0.25, -1.6, 1.50)}, 6),
        (f_fall, {**moves.mood("surprise", 0.85), "look": (0.10, -1.5, 2.05)}, 5),
        (f_jump, {**moves.mood("fear", 0.90), "look": (0.05, -1.4, 0.90)}, 6),
    ]
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=keys_dan, look=K.DAN, seed=7)

    # Rosa beside him calmly reading a work order (subtle expression — woman rig rule)
    m_rosa = moves.stand("relaxed", seed=13, at=(-0.34, 0.22, 0.0), yaw=-18.0)
    m_rosa = moves.carry(m_rosa, "phone", "L")
    keys_rosa = [
        (S.f("C01", 0), {**moves.mood("calm"), "look": (-0.28, -0.35, 1.18)}, 6),
        (f_fall, {**moves.mood("curious", 0.30), "look": (0.10, 0.05, 1.55)}, 8),
    ]
    S.person("rosa", base=m_rosa["base"], drive=m_rosa["drive"], root=m_rosa["root"], keys=keys_rosa, look=K.ROSA, seed=13)

    if S.ghost:
        return

    pl = _office_car(S, front=False, flicker_at=f_fall, drop_fn=lambda g: K.shake(g, 0.008 * math.exp(-max(0, g - f_fall) / 14.0), 28.0) if g >= f_fall else Vector((0, 0, 0)))
    # Paper cup locked cleanly to Dan's right hand via moves.carry held()
    cup = props.paper_cup(S, name="dan_cup")
    S.move(cup.root, m_dan.held)
    K.badge_lanyard(S, "hero")
    # Tool bag on floor beside Rosa + clipboard
    K.tool_bag(S, "rosa", at=(-0.68, 0.38, 0.0))
    board = props.book(color=(0.30, 0.22, 0.14), name="work_order")
    S.move(board.root, m_rosa.held)
    # Overhead LED floor readout showing 15
    K.floor_display(S, pos=(0.0, 0.84, 2.22), yaw=math.pi, fn=lambda _g: 15, name="disp_c01")
    # Subtle sill gap strip visibly opening at front edge y = -0.82
    gap = Kit().box((2.0, 0.14, 0.025), (0, -0.86, 0.006), col("sill_gap", (0.004, 0.004, 0.006), rough=0.95)).ob("sill_gap")
    gap.parent = pl.shell


# ================================================================ C03
def car_crouch(S):
    f0 = S.f("C03", 0)
    f_jump = S.f("C03", "jump")
    f_crash = S.f("C03", "crash")

    m_stand = moves.stand("waiting", seed=9, at=(0.0, 0.08, 0.0), yaw=6.0)
    m_crouch = moves.stand("waiting", seed=9, pose="CROUCH", at=(0.0, 0.08, 0.0), yaw=6.0)
    m_dan = moves.blend(m_stand, m_crouch, f_jump - 6, f_jump + 14)
    m_dan = moves.carry(m_dan, "cup", "R")

    keys_dan = [
        (f0, {**moves.mood("focus", 0.9), "look": (0.0, -1.2, 2.05)}, 6),
        (f_jump, {**moves.mood("strain", 0.8), "look": (0.0, -1.8, 1.35)}, 6),
        (f_crash, {**moves.mood("focus", 1.0), "look": (0.0, -1.6, 1.25)}, 6),
    ]
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=keys_dan, look=K.DAN, seed=9)

    if S.ghost:
        return

    pl = _office_car(S, front=False, flicker_at=f0, drop_fn=lambda g: K.shake(g, 0.007, 26.0, seed=3))
    cup = props.paper_cup(S, name="dan_cup_c03")
    S.move(cup.root, m_dan.held)
    K.badge_lanyard(S, "hero")
    # Overhead LED racing downward from 12 down toward 1
    K.floor_display(S, pos=(0.0, 0.84, 2.18), yaw=math.pi, fn=lambda g: max(1, 12 - int((g - f0) / 9)), name="disp_c03_back")
    K.floor_display(S, pos=(0.68, -0.45, 2.10), yaw=-math.pi / 2, fn=lambda g: max(1, 12 - int((g - f0) / 9)), name="disp_c03_side")
    _ = pl


# ================================================================ C04
def car_float(S):
    f0 = S.f("C04", 0)
    f_fast = S.f("C04", "fast")
    f_float = S.f("C04", "float")

    m_dan = moves.elevator(f0 + 4, rise=0.14, at=(0.0, 0.05, 0.0), yaw=10.0, face="surprise", seed=5)
    keys_dan = [
        (f0, {**moves.mood("focus", 0.7), "look": (0.0, -1.6, 1.45)}, 6),
        (f_fast, {**moves.mood("surprise", 0.9), "look": (-0.6, -1.1, 1.55)}, 7),
        (f_float, {**moves.mood("doubt", 0.85), "look": (0.15, -1.4, 1.38)}, 8),
    ]
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=keys_dan, look=K.DAN, seed=5)

    if S.ghost:
        return

    _office_car(S, front=False, side_glass=True, drop_fn=lambda g: K.shake(g, 0.005, 24.0, seed=4))
    # Concrete shaft & glowing door cracks racing upward outside clear glass
    K.shaft_walls_moving(S, lambda g: K.fall_y(g, f0 - 60, accel=9.81, vmax=32.0), name="shaft_c04")
    K.air_streaks(S, center=(0, 0, 0.6), spread=(3.6, 2.8, 5.5), count=32, speed=22.0, alpha=0.20, name="air_c04")
    K.badge_lanyard(S, "hero", float_fn=lambda g: m_dan.loose(g) * 0.45, name="badge_c04")


# ================================================================ C05
def car_coffee(S):
    f0 = S.f("C05", 0)
    f_cof = S.f("C05", "coffee")
    f_feet = S.f("C05", "feet")

    m_dan = moves.elevator(f0 - 16, rise=0.12, at=(0.0, 0.05, 0.0), yaw=6.0, face="surprise", seed=11)

    def blob_pos(g):
        u = K.sm((g - f_cof + 2) / 30.0)
        t = (g - f0) / K.FPS
        hand = S.joint("hero", "handR", g)
        eyes = S.joint("hero", "eyes", g)
        target = eyes + Vector((0.20, -0.28, -0.09 + 0.025 * math.sin(t * 2.3)))
        return hand.lerp(target, u)

    def blob2_pos(g):
        u = K.sm((g - f_cof - 10) / 28.0)
        t = (g - f0) / K.FPS
        p1 = blob_pos(g)
        return p1 + Vector((-0.055 * u, -0.04 * u, -0.065 * u + 0.018 * math.sin(t * 3.1)))

    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("surprise", 0.9), "look": (0.14, -0.45, 1.48)}, 6),
        (f_feet, {**moves.mood("fear", 0.8), "look": (0.0, -0.6, 0.25)}, 7),
    ], look=K.DAN, seed=11)
    S.track("blob", blob_pos)

    if S.ghost:
        return

    _office_car(S, front=False, drop_fn=lambda g: K.shake(g, 0.005, 22.0, seed=5))
    cup = props.paper_cup(S, lid=False, name="dan_cup_c05")
    K.attach_bone(S, cup.root, "hero", "handR", Matrix.Translation((0.02, -0.04, -0.03)) @ Matrix.Rotation(math.radians(78), 4, "X"))
    K.coffee_blob(S, blob_pos, scale_fn=lambda g: 0.038 + 0.005 * K.sm((g - f_cof) / 20.0), name="cof_blob_1")
    K.coffee_blob(S, blob2_pos, scale_fn=lambda g: 0.024 * K.sm((g - f_cof - 8) / 14.0) + 0.003, name="cof_blob_2")
    K.badge_lanyard(S, "hero", float_fn=lambda g: m_dan.loose(g) * 0.35, name="badge_c05")
    # Dark rubber floor mat so stretched shoe tips read clearly
    Kit().box((1.35, 1.15, 0.014), (0, 0.05, 0.007), grain("floor_mat", (0.03, 0.032, 0.036), (0.07, 0.072, 0.078), scale=160, bump=0.35, dist=0.002, rough=0.85), 0.004).ob("rubber_mat")


# ================================================================ C14
def car_jump(S):
    f0 = S.f("C14", 0)
    f_push = S.f("C14", "push")
    f_only = S.f("C14", "only")

    m_stand = moves.stand("waiting", seed=14, pose="CROUCH", at=(0.0, 0.06, 0.0), yaw=8.0)
    m_hop = moves.jump(f_push - 2, height=0.22, g=6.0, at=(0.0, 0.06, 0.0), yaw=8.0)
    m_dan = moves.blend(m_stand, m_hop, f_push - 10, f_push - 2)

    # X-ray cutaway on right thigh/calf showing muscle bundles shortening during crouch/push!
    xray_cfg = {
        "at": ["hipR", "kneeR", "ankleR"],
        "r": 0.145,
        "amount": [
            (S.l("C14", 0), 0.92),
            (S.l("C14", "only") - 2, 0.95),
            (S.l("C14", "only") + 10, 0.0),
        ],
        "show": ["bone", "muscle", "vessel"],
        "fire": {
            "at": ["hipR", "kneeR", "ankleR"],
            "r": 0.10,
            "amount": [
                (S.l("C14", 0), 0.25),
                (S.l("C14", "push"), 1.0),
                (S.l("C14", "only"), 0.35),
            ],
            "power": 2.0,
            "color": "#ff6a22",
        },
    }
    look_dan = {**K.DAN, "xray": xray_cfg}
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("strain", 0.85), "look": (0.0, -1.5, 1.35)}, 6),
        (f_only, {**moves.mood("doubt", 0.90), "look": (-0.8, -1.2, 1.55)}, 8),
        (S.f("C14", "seven"), {**moves.mood("tired", 0.75), "look": (-0.6, -1.4, 1.42)}, 8),
    ], look=look_dan, seed=14)

    if S.ghost:
        return

    _office_car(S, front=False, side_glass=True, drop_fn=lambda g: K.shake(g, 0.005, 22.0, seed=14))
    K.shaft_walls_moving(S, lambda g: K.fall_y(g, f0 - 80, accel=9.81, vmax=32.0), name="shaft_c14")
    K.air_streaks(S, center=(0, 0, 0.6), spread=(3.6, 2.8, 5.5), count=30, speed=24.0, alpha=0.22, name="air_c14")

    # Paper plane gliding gently upward outside glass (7 mph contrast vs racing concrete!)
    def plane_fn(g):
        t = (g - f_only) / K.FPS
        return Matrix.Translation((-1.32, -0.35, 1.05 + 0.35 * t)) @ Matrix.Rotation(math.radians(-62), 4, "X") @ Matrix.Rotation(math.radians(15), 4, "Z")

    K.paper_plane(S, plane_fn, name="plane_c14")


# ================================================================ C20
def car_alarm(S):
    f0 = S.f("C20", 0)
    f_stay = S.f("C20", "stay")
    f_press = S.f("C20", "press")
    f_alarm = S.f("C20", "alarm")

    alarm_pos = Vector((0.97, -0.55, 1.18))
    S.track("alarm", lambda _g: alarm_pos)

    m_dan = moves.stand("waiting", seed=20, at=(0.14, -0.05, 0.0), yaw=24.0)
    m_dan = m_dan.but("R", **moves.hand_on(lambda g: Vector((0.46, -0.62, 1.24)).lerp(alarm_pos + Vector((-0.04, 0.0, 0.0)), K.sm((g - f_stay) / 28.0)), "R", root=m_dan["root"], body=m_dan.pose))
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("fear", 0.55), "look": (0.85, -0.55, 1.25)}, 7),
        (f_stay, {**moves.mood("curious", 0.5), "look": (-0.35, 0.15, 1.50)}, 8),
        (f_alarm, {**moves.mood("relief", 0.85), "look": (0.92, -0.55, 1.18)}, 10),
    ], look=K.DAN, seed=20)

    # Rosa gently guides toward panel (subtle expression — woman rig rule)
    m_rosa = moves.stand("relaxed", seed=21, at=(-0.44, 0.14, 0.0), yaw=-26.0)
    m_rosa = moves.gesture(m_rosa, "point", f_stay, 42, "R")
    S.person("rosa", base=m_rosa["base"], drive=m_rosa["drive"], root=m_rosa["root"], keys=[
        (f0, {**moves.mood("calm"), "look": (0.14, -0.05, 1.54)}, 8),
        (f_press, {**moves.mood("curious", 0.25), "look": (0.95, -0.55, 1.18)}, 8),
    ], look=K.ROSA, seed=21)

    if S.ghost:
        return

    pl = _office_car(S, front=False)
    K.badge_lanyard(S, "hero", name="badge_c20")
    K.tool_bag(S, "rosa", at=(-0.72, 0.36, 0.0), name="bag_c20")
    # Glowing bell alarm button facing -x toward camera on right side panel
    ring_m = col("alarm_ring", (1.0, 0.65, 0.12), glow=2.0)
    btn_m = col("alarm_btn", (0.85, 0.22, 0.08), rough=0.35, glow=0.5)
    k = Kit()
    k.lathe([(0.028, 0.0), (0.028, -0.010), (0.022, -0.010), (0.022, 0.0)], ring_m, (0, 0, 0), "X", 28)
    k.lathe([(0.020, -0.004), (0.018, -0.014), (0, -0.015)], btn_m, (0, 0, 0), "X", 28)
    k.lathe([(0.008, 0.0), (0.008, -0.008), (0, -0.008)], col("intercom_led", (0.15, 0.95, 0.45), glow=6.0), (0, 0.0, 0.10), "X", 16)
    ob = k.ob("alarm_panel_btn", pl.shell, alarm_pos)
    S.value(glow(ring_m), "default_value", lambda g: 12.0 if g >= f_alarm - 4 else 1.5)
    S.value(glow(btn_m), "default_value", lambda g: 5.5 if g >= f_alarm - 4 else 0.3)
    _ = ob, f_press


# ================================================================ C21
def car_end(S):
    f0 = S.f("C21", 0)
    f_need = S.f("C21", "need")

    m_dan = moves.stand("relaxed", seed=7, at=(0.14, 0.10, 0.0), yaw=8.0)
    m_dan = moves.carry(m_dan, "cup", "R")
    m_dan = m_dan.plus(moves.jolt(f0 + 2, 0.6))
    S.person("hero", base=m_dan["base"], drive=m_dan["drive"], root=m_dan["root"], keys=[
        (f0, {**moves.mood("surprise", 0.5), "look": (0.0, -1.6, 1.50)}, 5),
        (f_need, {**moves.mood("joy", 0.75), "look": (-0.25, -1.4, 1.52)}, 8),
    ], look=K.DAN, seed=7)

    # Rosa beside him (calm subtle expression — woman rig rule)
    m_rosa = moves.stand("relaxed", seed=13, at=(-0.48, 0.28, 0.0), yaw=-18.0)
    S.person("rosa", base=m_rosa["base"], drive=m_rosa["drive"], root=m_rosa["root"], keys=[
        (f0, {**moves.mood("curious", 0.25), "look": (0.14, 0.10, 1.55)}, 8),
    ], look=K.ROSA, seed=13)

    # Nervous new colleague woman standing outside 15th floor lobby holding desk box
    m_new = moves.stand("waiting", seed=25, at=(-0.10, -1.85, 0.0), yaw=172.0)
    m_new = moves.carry(m_new, "box", "R")
    S.person("newhire", base=m_new["base"], drive=m_new["drive"], root=m_new["root"], keys=[
        (f0, {**moves.mood("curious", 0.35), "look": (0.14, 0.10, 1.52)}, 8),
    ], look=K.NEW_HIRE, seed=25)

    if S.ghost:
        return

    pl = _office_car(S, front=False, drop_fn=lambda g: K.shake(g, 0.004 * math.exp(-max(0, g - f0) / 10.0), 22.0))
    cup = props.paper_cup(S, name="dan_cup_c21")
    S.move(cup.root, m_dan.held)
    K.badge_lanyard(S, "hero", name="badge_c21")
    K.tool_bag(S, "rosa", at=(-0.72, 0.42, 0.0), name="bag_c21")
    box = K.card_box("newhire_box")
    S.move(box, m_new.held)
    # Bright 15th-floor lobby behind doorway (matching loop end sill gap)
    lob_m = col("lobby_wall", (0.76, 0.72, 0.66), rough=0.7)
    lob_fl = grain("lobby_fl", (0.52, 0.49, 0.45), (0.66, 0.62, 0.56), scale=20, rough=0.32, coat=0.4)
    Kit().box((6.0, 4.0, 0.06), (0, -2.9, -0.03), lob_fl).box((6.0, 0.15, 3.0), (0, -4.8, 1.5), lob_m).ob("lobby_15f")
    R.area((0, -2.8, 2.5), (0, -1.2, 1.0), 120.0, (1.0, 0.94, 0.85), 2.4).visible_camera = False
    Kit().box((2.0, 0.24, 0.04), (0, -0.96, -0.04), col("sill_gap_end", (0.01, 0.01, 0.012), rough=0.8)).ob("sill_gap_end").parent = pl.shell
