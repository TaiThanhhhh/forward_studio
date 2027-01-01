"""Các sân khấu công viên tuyết và quầy ca cao của phim phone: park_hook, park_thermo, park_tap, cocoa_warm, cocoa_no, park_end."""
import math

import moves
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector
from phone_kit import (
    EXTRAS_WINTER,
    IVY,
    IVY_SIZE,
    MARCUS,
    SELLER,
    breath_cloud,
    camera_phone,
    carrot_prop,
    hand_matrix,
    marsh_bowl,
    park_tree_trunk,
    ramp,
    s5,
    snowman,
    thermometer,
    usb_cable_plug,
)


def _crouch_marcus(f0, look_at, at=(0.0, 0.0, 0.0), yaw=180.0, face="joy", keys=()):
    """Marcus ngồi xổm thấp chụp ảnh Ivy (cả hai chân chạm tuyết chắc chắn)."""
    base = {**moves.bases()["CROUCH"], "pel": (0.0, 0.04, 0.56), "pelr": (16, 0, 0), "sp": (10, 0, 0), "ch": (6, 0, 0),
            "headr": (-12, 0, 0), "ftR": (-0.15, -0.04, 0.022), "ftL": (0.15, 0.08, 0.022), "look": look_at, **moves.mood(face)}
    m = moves.stand("curious", seed=11, at=at, yaw=yaw, look=look_at, pose=base, arms=False)
    return moves.carry(m, "snap", side="R", look=False)


def _ivy_snowman_scene(S, time="golden", carrot_on=False, scarf_on=False, park_people=True):
    p = places.snowy_park(S, time=time, stall=True, people=park_people, falling=True)
    # Người tuyết đặt ở phía trước Marcus (y ≈ 1.85) để hậu cảnh có cây, quầy ca cao & đèn dây
    sm_z = p.z(0.18, 2.05) - 0.03
    snowman((0.18, 2.05, sm_z), yaw=-12.0, carrot=carrot_on, scarf=scarf_on, name="snowman")
    return p


def _warm_face_fill(at, target, power=18.0, color=(1.0, 0.78, 0.56)):
    li = R.area(at, target, power, color, 0.85)
    li.visible_camera = False
    li.visible_glossy = False
    return li


# ================================================================ C01: Hook — chụp ảnh Ivy, màn hình tắt đen
def park_hook(S):
    f0, _f_cold, f_kill = S.f("C01", 0), S.f("C01", "cold"), S.f("C01", "kill")
    mz, iz = 0.0, 0.0
    m_marcus = _crouch_marcus(f0, (0.0, 1.95, 0.92), at=(-0.10, -0.05, mz), yaw=182.0, face="joy")
    S.person("marcus", look=MARCUS, seed=11,
             keys=[
                 (f0, {**moves.mood("joy", 0.9), "look": m_marcus.own(m_marcus.held(f0).translation)}, 4),
                 (f_kill - 2, {**moves.mood("surprise", 1.0), "brow": 0.65, "jaw": 0.32, "headr": (-4, 0, 0)}, 4),
             ], **m_marcus)
    # Ivy (size=0.68) đứng bên cạnh người tuyết giơ củ cà rốt cười tươi
    ivy_m = moves.stand("curious", seed=17, at=(-0.44, 1.88, iz), yaw=-28.0, size=IVY_SIZE, look=(0.35, -2.45, 1.50), face="joy")
    ivy_m = moves.gesture(ivy_m, "point", f0, 75, side="R", up=6, back=10)
    S.person("ivy", look=IVY, size=IVY_SIZE, seed=17,
             keys=[(f0, {**moves.mood("joy", 1.0), "smile": 0.9}, 5)], **ivy_m)
    S.track("over", lambda g: m_marcus.held(g) @ Vector((0.0, -0.238, 0.030)))
    S.track("screen", lambda g: m_marcus.held(g).translation)
    S.track("ivy", lambda g: Vector((-0.26, 1.92, 0.82)))
    if S.ghost:
        return
    p = _ivy_snowman_scene(S, time="golden", carrot_on=False, scarf_on=False, park_people=True)
    # Căn z thật theo mặt tuyết bằng cách thêm ánh ấm dịu lên mặt Marcus và Ivy
    ph = camera_phone("c01_phone", frosty=0.35, mode="ivy",
                      screen_fn=lambda g: 1.0 - s5((g - f_kill) / 5.0), S=S)
    S.move(ph.root, m_marcus.held)
    car = carrot_prop("c01_carrot")
    S.move(car.root, lambda g: hand_matrix(S, "ivy", "R", g, (0.0, -0.02, 0.02), (0.4, 0.2, 0.8)))
    breath_cloud(S, "marcus", "c01_breath", f0=f0, period=52, strength=0.45)
    _warm_face_fill((-0.55, 0.55, 1.25), (-0.10, -0.05, 1.02), 20.0)
    _warm_face_fill((0.35, 1.15, 1.40), (-0.44, 1.88, 0.85), 14.0)
    del p


# ================================================================ C02: Nhiệt kế 32°F + bấm nút nguồn bất lực
def park_thermo(S):
    f0, f_sw = S.f("C02", 0), S.f("C02", "switch")
    m_marcus = _crouch_marcus(f0, (-0.10, 0.35, 0.90), at=(-0.05, 0.15, 0.0), yaw=180.0, face="doubt")
    S.person("marcus", look=MARCUS, seed=11,
             keys=[
                 (f0, {**moves.mood("focus", 0.7), "look": m_marcus.own(m_marcus.held(f0).translation)}, 5),
                 (f_sw, {**moves.mood("strain", 0.85), "brow": 0.45, "jaw": 0.18}, 6),
             ], **m_marcus)
    ivy_m = moves.stand("waiting", seed=17, at=(-0.48, 2.05, 0.0), yaw=-26.0, size=IVY_SIZE, look=(0.35, -2.45, 1.50), face="curious")
    ivy_m = moves.gesture(ivy_m, "hip", f_sw - 12, 60, side="L")
    S.person("ivy", look=IVY, size=IVY_SIZE, seed=17,
             keys=[(f0, moves.mood("curious", 0.7), 6), (f_sw, moves.mood("doubt", 0.8), 6)], **ivy_m)
    S.track("thermo", lambda g: Vector((-0.62, -0.78, 1.235)))
    S.track("phone", lambda g: m_marcus.held(g).translation)
    if S.ghost:
        return
    _ivy_snowman_scene(S, time="golden", carrot_on=False, scarf_on=False, park_people=True)
    park_tree_trunk(at=(-0.62, -0.54, 0.0), r=0.22, h=3.4, name="c02_tree")
    thermometer(at=(-0.62, -0.76, 1.24), yaw=-8.0, frost=1.0, name="c02_thermo")
    ph = camera_phone("c02_phone", frosty=0.55, mode="black", S=S)
    S.move(ph.root, lambda g: m_marcus.held(g) @ Matrix.Translation((0.0, 0.0, 0.003 * math.sin((g - f_sw) * 1.1) * ramp((g - f_sw) / 4.0))))
    breath_cloud(S, "marcus", "c02_breath", f0=f0, period=55, strength=0.40)
    _warm_face_fill((-1.15, -1.25, 1.50), (-0.62, -0.76, 1.24), 16.0, (1.0, 0.84, 0.64))
    _warm_face_fill((-0.55, 0.85, 1.20), (-0.05, 0.15, 0.95), 18.0)


# ================================================================ C11 (Setup 1): Bấm nút chụp trên màn hình sáng
def park_tap(S):
    f0, f_tap = S.f("C11", 0), S.f("C11", "tap")
    m_marcus = _crouch_marcus(f0, (-0.10, 0.35, 0.95), at=(-0.10, -0.05, 0.0), yaw=180.0, face="joy")
    held = m_marcus.held

    def touch(g):                                                                  # cổ tay trái sao cho đầu ngón trỏ tới nút chụp, chạm rồi nhấc
        u = s5((g - f_tap + 13) / 11) * (1 - s5((g - f_tap - 7) / 12))
        spot = held(g) @ Vector((0.0, -0.006 - 0.075 * (1 - u), -0.0535 - 0.10 * (1 - u)))
        return spot - (m_marcus["root"](g).to_3x3() @ Vector((-0.42, -0.62, 0.66)).normalized()) * 0.186
    m_marcus = m_marcus.but("L", **moves.hand_on(touch, "L", root=m_marcus["root"], had=(-0.42, -0.62, 0.66), hap=(-0.30, -0.62, -0.72), curl=0.10, down=(0.3, -0.5, -0.8), out=0.5, body=m_marcus.pose, hold=False))
    m_marcus.held = held
    S.person("marcus", look=MARCUS, seed=11,
             keys=[(f0, {**moves.mood("joy", 0.85), "look": m_marcus.own(held(f0).translation)}, 4)], **m_marcus)
    ivy_m = moves.stand("curious", seed=17, at=(-0.44, 1.88, 0.0), yaw=-28.0, size=IVY_SIZE, look=(0.35, -2.45, 1.50), face="joy")
    ivy_m = moves.gesture(ivy_m, "wave", f0, 60, side="R")
    S.person("ivy", look=IVY, size=IVY_SIZE, seed=17,
             keys=[(f0, {**moves.mood("joy", 1.0), "smile": 1.0}, 5)], **ivy_m)
    S.track("over", lambda g: m_marcus.held(g) @ Vector((0.0, -0.238, 0.030)))
    S.track("screen", lambda g: m_marcus.held(g).translation)
    if S.ghost:
        return
    _ivy_snowman_scene(S, time="golden", carrot_on=False, scarf_on=False, park_people=True)
    ph = camera_phone("c11_phone", frosty=0.42, mode="ivy", screen_fn=lambda g: 1.0 + 0.35 * ramp((g - f_tap) / 5.0), S=S)
    S.move(ph.root, m_marcus.held)
    _warm_face_fill((-0.55, 0.55, 1.25), (-0.10, -0.05, 1.0), 18.0)


# ================================================================ C13: Quầy ca cao — sưởi điện thoại trong túi áo, màn hình sáng lại
def cocoa_warm(S):
    f0, f_pock, f_back = S.f("C13", 0), S.f("C13", "pocket"), S.f("C13", "comes")
    sx, sy = -3.4, 5.35
    # Marcus đút điện thoại vào túi áo ủ ấm, tới chữ "comes" thì rút ra xem: màn hình sáng lại
    m_base = moves.stand("relaxed", seed=11, at=(sx + 0.32, sy - 0.92, 0.0), yaw=-18.0, face="relief")
    m_phone = moves.carry(m_base, "phone", side="R", look=False)
    m_pock = moves.carry(m_base, "pocket", look=False)
    m_act = moves.blend(moves.blend(m_phone, m_pock, f_pock - 16, f_pock + 2), m_phone, f_back - 16, f_back + 2)
    ivy_m = moves.stand("curious", seed=17, at=(sx - 0.30, sy - 0.95, 0.0), yaw=28.0, size=IVY_SIZE, face="joy")
    ivy_m = moves.carry(ivy_m, "cup", side="R")
    screen, ivy_face, his_face = m_phone.held(f0).translation, (sx - 0.26, sy - 1.02, 1.03), (sx + 0.29, sy - 1.02, 1.54)
    S.person("marcus", look=MARCUS, seed=11,
             keys=[
                 (f0, {**moves.mood("relief", 0.65), "look": m_base.own(screen)}, 6),
                 (f_pock, {**moves.mood("calm", 0.9), "smile": 0.55, "look": m_base.own(ivy_face)}, 9),
                 (f_back - 6, {**moves.mood("joy", 1.0), "smile": 0.95, "look": m_base.own(screen)}, 8),
             ], **m_act)

    # Ivy đứng sát bên phải Marcus, ôm cốc ca cao nóng và cười
    S.person("ivy", look=IVY, size=IVY_SIZE, seed=17,
             keys=[
                 (f0, {**moves.mood("curious", 0.85), "look": ivy_m.own(his_face)}, 6),
                 (f_back + 2, {**moves.mood("joy", 1.0), "smile": 1.0, "look": ivy_m.own(screen)}, 5),
             ], **ivy_m)

    # Người nền xa bên phải không che khung
    for i, (ex, ey, eyaw) in enumerate(((sx + 1.95, sy - 0.45, -125.0), (sx - 2.15, sy - 0.35, 130.0))):
        em = moves.stand("waiting", seed=20 + i, at=(ex, ey, 0.0), yaw=eyaw)
        S.person(f"bg{i}", extra=True, look=EXTRAS_WINTER[i], seed=20 + i, **em)

    S.track("pocket", lambda g: Vector((sx + 0.24, sy - 1.16, 1.24)))
    S.track("pair", lambda g: Vector((sx + 0.05, sy - 0.95, 1.28)))
    if S.ghost:
        return
    places.snowy_park(S, time="dusk", stall=True, people=False, falling=True)
    ph = camera_phone("c13_phone", frosty=0.0, mode="warm",
                      screen_fn=lambda g: s5((g - f_back + 4) / 8.0), S=S)
    grip = S.bone("marcus", "handR", f0).inverted() @ m_phone.held(f0)                # máy nằm yên trong lòng bàn tay suốt đường vào túi, ra túi
    S.move(ph.root, lambda g: S.bone("marcus", "handR", g) @ grip @ Matrix.Scale(1e-4 if f_pock + 2 < g < f_back - 17 else 1.0, 4))
    mug = Q.cup(S, (0.64, 0.18, 0.10), hot=True, name="ivy_cocoa")
    S.move(mug.root, ivy_m.held)
    marsh_bowl((sx - 0.12, sy - 0.05, 1.075), name="c13_marsh")
    # Ánh màn hình ấm hắt dịu lên mặt hai bố con (không bị cháy sáng)
    glow_fill = R.area((sx + 0.15, sy - 1.38, 1.24), (sx + 0.05, sy - 0.92, 1.32), 0.0, (1.0, 0.78, 0.48), 0.45)
    glow_fill.visible_camera = False
    S.value(glow_fill.data, "energy", lambda g: 1.8 * s5((g - f_back + 2) / 8.0))
    _warm_face_fill((sx + 0.85, sy - 2.25, 1.75), (sx + 0.05, sy - 0.92, 1.30), 16.0, (1.0, 0.74, 0.46))


# ================================================================ C14 (Setup 1): Người bán ca cao đưa cáp sạc, Marcus xua tay từ chối
def cocoa_no(S):
    f0, f_dont = S.f("C14", 0), S.f("C14", "don't")
    sx, sy = -3.4, 5.35
    # Người bán hàng sau quầy vươn tay cầm đầu cáp sạc USB-C về phía trước (y <= -0.24)
    sel_m = moves.stand("relaxed", seed=31, at=(sx + 0.10, sy + 0.42, 0.0), yaw=0.0, look=(0.24, -1.25, 1.52), face="calm")
    sel_reach = sel_m.but("R", **moves.hand_on(
        lambda g: Vector((sx + 0.02, sy - 0.14, 1.22)),
        "R", root=sel_m["root"], had=(0.0, -0.96, 0.15), hap=(-0.2, 0.0, -0.95),
        curl=0.45, down=(0.2, -0.85, -0.45), out=0.4, body=sel_m.pose,
    ))
    S.person("seller", look=SELLER, seed=31,
             keys=[(f0, {**moves.mood("joy", 0.65), "smile": 0.55}, 6)], **sel_reach)

    # Marcus đứng trước quầy xua tay phải nhẹ nhàng từ chối, tay trái cầm máy còn sương giá
    m_base = moves.stand("relaxed", seed=11, at=(sx + 0.36, sy - 0.82, 0.0), yaw=158.0, face="doubt")
    m_ph = moves.carry(m_base, "phone", side="L", look=False)
    m_no = moves.gesture(m_ph, "wave", f_dont, 48, side="R", up=7, back=12)
    S.person("marcus", look=MARCUS, seed=11,
             keys=[
                 (f0, {**moves.mood("curious", 0.7), "look": m_base.own((sx + 0.02, sy - 0.14, 1.22))}, 5),
                 (f_dont, {**moves.mood("doubt", 0.85), "brow": 0.30, "look": m_base.own((sx + 0.10, sy + 0.34, 1.55)), "headr": (0, 6, 0)}, 6),
             ], **m_no)

    S.track("counter", lambda g: Vector((sx + 0.18, sy - 0.25, 1.32)))
    if S.ghost:
        return
    places.snowy_park(S, time="dusk", stall=True, people=False, falling=True)
    cab = usb_cable_plug("c14_cable")
    S.move(cab.root, lambda g: Matrix.Translation(S.bone("seller", "handR", g) @ (moves.J["haR"] + Vector((0.0, -0.028, 0.0)))))
    ph = camera_phone("c14_phone", frosty=0.65, mode="black", S=S)
    S.move(ph.root, m_ph.held)
    marsh_bowl((sx - 0.35, sy - 0.08, 1.075), name="c14_marsh")
    _warm_face_fill((sx - 0.35, sy - 1.45, 1.95), (sx + 0.18, sy - 0.15, 1.35), 34.0, (1.0, 0.78, 0.50))
    _warm_face_fill((sx + 0.95, sy + 0.15, 1.85), (sx + 0.36, sy - 0.82, 1.35), 18.0, (0.68, 0.82, 1.0))


# ================================================================ C15: Kết vòng lặp — hoàng hôn xanh, cà rốt trên mũi người tuyết, ảnh sáng đèn flash
def park_end(S):
    f0, f_cold = S.f("C15", 0), S.f("C15", "cold")
    m_marcus = _crouch_marcus(f0, (0.0, 1.95, 0.94), at=(-0.10, -0.05, 0.0), yaw=182.0, face="joy")
    S.person("marcus", look=MARCUS, seed=11,
             keys=[
                 (f0, {**moves.mood("joy", 0.95), "smile": 0.9}, 5),
                 (f_cold, {**moves.mood("relief", 1.0), "smile": 1.0}, 6),
             ], **m_marcus)
    ivy_m = moves.stand("curious", seed=17, at=(-0.44, 1.88, 0.0), yaw=-28.0, size=IVY_SIZE, look=(0.35, -2.45, 1.50), face="joy")
    ivy_m = moves.gesture(ivy_m, "cheer", f0 + 4, 55, side="R")
    S.person("ivy", look=IVY, size=IVY_SIZE, seed=17,
             keys=[(f0, {**moves.mood("joy", 1.0), "smile": 1.0}, 5)], **ivy_m)
    S.track("over", lambda g: m_marcus.held(g) @ Vector((0.0, -0.238, 0.030)))
    S.track("screen", lambda g: m_marcus.held(g).translation)
    S.track("ivy", lambda g: Vector((-0.26, 1.92, 0.82)))
    if S.ghost:
        return
    _ivy_snowman_scene(S, time="dusk", carrot_on=True, scarf_on=True, park_people=True)
    ph = camera_phone(
        "c15_phone", frosty=0.0, mode="warm",
        screen_fn=lambda g: 1.05 + 0.55 * math.exp(-((g - (f0 + 18)) / 3.0) ** 2),
        flash_fn=lambda g: 45.0 * math.exp(-((g - (f0 + 18)) / 2.6) ** 2),
        S=S,
    )
    S.move(ph.root, m_marcus.held)
    _warm_face_fill((-1.15, 1.05, 1.55), (-0.10, -0.05, 1.02), 15.0, (1.0, 0.78, 0.52))
    _warm_face_fill((0.35, 1.15, 1.40), (-0.44, 1.88, 0.85), 16.0, (1.0, 0.82, 0.58))
