"""Các sân khấu nhà thể thao, ga-ra và phố cổ của phim bike (D-057)."""
import math

import bike_kit as K
import moves
import places
import props as Q
import rig as R
from mathutils import Matrix, Vector


# ================================================================ C04: Mô hình khung dây — xe chậm đổ, xe 12 mph tự đứng thẳng
def hall_models(S):
    f0, twelve = S.f("C04", 0), S.f("C04", "twelve")
    d_fast = lambda g: 3.4 * max(0.0, (g - f0) / K.FPS)
    d_slow = lambda g: 0.9 * (g - f0) / K.FPS
    roll_fast = lambda g: -13.0 * K.pulse((g - twelve - 4) / 40.0, 0.28, 0.32) + 5.0 * K.pulse((g - twelve - 4) / 40.0, 0.74, 0.26)
    fall = lambda g: K.sstep((g - f0 - 4) / max(18.0, twelve - f0 - 8))
    roll_slow = lambda g: 5.0 * math.sin((g - f0) * 0.35) * (1.0 - fall(g)) + 81.0 * fall(g) ** 1.8
    fast_root = lambda g: K.bike_matrix(-0.45, 8.4 - d_fast(g), 0.0, roll_fast(g))
    slow_root = lambda g: K.bike_matrix(0.85, 4.4 - d_slow(g), 0.0, roll_slow(g), z=0.045 * fall(g) ** 3)

    # Ruby và ông đứng cuối sàn máy tính, nhìn hai chiếc xe mô phỏng chạy ra
    rb = moves.stand("curious", at=(0.55, 9.6, 0.0), yaw=0.0, size=K.RUBY_SIZE, seed=4, look=(-0.3, -6.0, 0.4), face="curious")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(twelve, moves.mood("surprise", 0.85), 6)], **rb)
    gp = moves.stand("relaxed", at=(1.25, 9.8, 0.0), yaw=0.0, size=K.GRANDPA_SIZE, seed=9, look=(-0.3, -6.0, 0.4), face="relief")
    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp)
    S.track("fast", lambda g: fast_root(g).translation)
    S.track("slow", lambda g: Vector((0.85, 4.4 - d_slow(g), 0.0)))
    if S.ghost:
        return
    K.hall_set(S, students=True)
    K.led_stage((0.35, 2.6), 4.3, 14.0, 3.6)
    for tag, root, dist, c, gl in (("fast", fast_root, d_fast, (0.14, 0.88, 1.0), 3.2), ("slow", slow_root, d_slow, (1.0, 0.36, 0.10), 3.0)):
        w = K.wire_bike(f"wire_{tag}", c, glow=gl)
        S.move(w.root, root)
        w.ride(S, dist)


# ================================================================ C05: Ga-ra — bánh xe rời quay tít, Ruby thử nghiêng bánh xe
def garage_wheel(S):
    f0, spin = S.f("C05", 0), S.f("C05", "spinning")
    # Giữ bánh xe thấp trước ngực (z = 0.78, y = -0.34, r = 0.22) để mặt Ruby KHÔNG bị bánh xe cắt xuyên!
    hub_pt = lambda g: Vector((-0.14, -0.36, 0.78 + 0.015 * math.sin((g - f0) * 0.12)))
    tilt_fn = lambda g: 14.0 * K.sstep((g - spin) / 14) * math.sin((g - spin) * 0.18)
    wheel_rot = lambda g: 0.45 * max(0.0, g - f0) * K.sstep((g - f0) / 10)
    wheel_m = lambda g: Matrix.Translation(hub_pt(g)) @ Matrix.Rotation(math.radians(tilt_fn(g)), 4, "Y") @ Matrix.Rotation(wheel_rot(g), 4, "X")

    rb_m = moves.stand("curious", at=(-0.14, 0.02, 0.0), yaw=0.0, size=K.RUBY_SIZE, seed=4, face="curious")

    def hold_wheel(m):
        # Ruby giữ 2 đầu trục phía trước ngực (y <= -0.26, tay phải x<0, tay trái x>0)
        hr = m.but("R", **moves.hand_on(lambda g: wheel_m(g) @ Vector((-0.105, 0.0, 0.0)), "R", root=m["root"], had=(0.15, -0.95, 0.10), hap=(1.0, 0.1, 0.0), curl=0.88, body=m.pose, down=(0.2, -0.85, -0.45), out=0.35))
        hl = hr.but("L", **moves.hand_on(lambda g: wheel_m(g) @ Vector((0.105, 0.0, 0.0)), "L", root=m["root"], had=(-0.15, -0.95, 0.10), hap=(-1.0, 0.1, 0.0), curl=0.88, body=m.pose, down=(-0.2, -0.85, -0.45), out=0.35))
        return hl

    rb_m = hold_wheel(rb_m)
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(spin, {**moves.mood("surprise", 0.9), "look": (-0.14, -0.36, 0.80)}, 5)], **rb_m)
    # Ông đứng phía sau bên phải hơi nhướng mày
    gp_m = moves.stand("relaxed", at=(0.56, 0.56, 0.0), yaw=-26.0, seed=9, look=(-0.5, -0.8, 0.95), face="doubt")
    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp_m)
    S.track("hub", lambda _g: Vector((-0.14, -0.36, 0.78)))
    if S.ghost:
        return
    K.garage_set(S)
    lw = K.loose_wheel("loose_wheel", 0.22)
    S.move(lw, wheel_m)


# ================================================================ C06: Xe thử nghiệm hai bánh quay ngược (nhà nghiên cứu chỉ thấy tay/lưng)
def hall_cancel(S):
    f0, spin, to = S.f("C06", 0), S.f("C06", "spin"), S.f("C06", "to")
    tb_root = lambda _g: Matrix.Translation((0.0, 0.0, 0.0))
    spin_fn = lambda g: 0.42 * max(0.0, g - f0) * K.sstep((g - spin + 18) / 14)

    # Nhà nghiên cứu ngồi xổm bên kia xe, tay phải vuốt mặt lốp bánh trên cho nó quay
    res = moves.stand("curious", pose="CROUCH", at=(0.60, -0.46, 0.0), yaw=-90.0, seed=61, face="focus", look=(0.0, -0.60, 0.50))
    stroke = lambda g: Vector((0.015, -0.42 + 0.075 * math.sin((g - f0) * 0.42), 0.675))
    res_hand = res.but("R", **moves.hand_on(stroke, "R", root=res["root"], had=(-0.05, -0.97, -0.15), hap=(0.0, 0.12, -0.99), curl=0.22, body=res.pose, down=(-0.45, 0.2, -0.85), out=0.35, w=lambda g: 1.0 - K.sstep((g - spin - 6) / 10)))
    S.person("researcher", look=K.RESEARCHER, size=1.0, seed=61, **res_hand)

    # Ghế quay về phía trước (-y, hơi nghiêng trái về xe) để máy quay thấy thẳng mặt Ruby không bị lưng ghế che
    rb = moves.stand("curious", pose=moves.seat_pose(0.44), at=(1.05, 1.42, 0.0), yaw=-32.0, size=K.RUBY_SIZE, seed=4, face="doubt")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(to, {**moves.mood("doubt", 0.9), "headr": (0, 0, 14), "look": (-0.6, -1.5, 0.6)}, 8)], **rb)

    S.track("tbike", lambda _g: Vector((0.0, -0.1, 0.4)))
    S.track("frontpair", lambda _g: Vector((0.0, -0.44, 0.33)))
    S.track("ruby_watch", lambda _g: Vector((1.05, 1.42, 0.90)))
    if S.ghost:
        return
    K.hall_set(S, students=True)
    Q.bench("watch_bench").root.matrix_basis = Matrix.Translation((1.12, 1.50, 0.0)) @ Matrix.Rotation(math.radians(-32), 4, "Z")
    tb = K.test_bike("tbike", transparent=False, glow_front=False, glow_back=False)
    S.move(tb.root, tb_root)
    tb.drive(S, lambda _g: 0.0, lambda _g: 0.0, spin_extra=spin_fn)
    # Hai mũi tên ngược chiều ôm quanh trục từng bánh, thu nhỏ rồi mất ở "cancel"
    grow = lambda g: K.sstep((g - spin + 4) / 8) * (1.0 - K.sstep((g - to - 4) / 12))
    for tag, c, a0, a1, rgb in (("low", Vector((-0.088, -0.44, 0.165)), -0.5, 3.7, (0.02, 0.42, 0.85)), ("hi", Vector((-0.088, -0.44, 0.495)), 3.7, -0.5, (0.90, 0.10, 0.03))):
        arr = K.curved_arrow(c, 0.102, a0, a1, color=rgb, name=f"arr_{tag}", thick=0.0085)
        S.move(arr, lambda g, c=c: Matrix.Translation(c) @ Matrix.Scale(max(0.01, grow(g)), 4) @ Matrix.Translation(-c), scale=True)


# ================================================================ C07: Đẩy đi về phía cửa sổ lớn và sinh viên (+y), gõ hông xe vẫn tự đứng thẳng
def hall_still(S):
    f0, still = S.f("C07", 0), S.f("C07", "still")
    dist = lambda g: 3.1 * max(0.0, (g - f0) / K.FPS)
    roll_fn = lambda g: -13.0 * K.pulse((g - still) / 30.0, 0.30, 0.34) + 5.0 * K.pulse((g - still) / 30.0, 0.72, 0.28)
    steer_fn = lambda g: -15.0 * K.pulse((g - still - 2) / 30.0, 0.30, 0.34) + 6.0 * K.pulse((g - still - 2) / 30.0, 0.72, 0.28)
    sample, _ = K.steer_path(dist, steer_fn, f0 - 4, S.film[-1] + 4, start=(0.0, -2.2), yaw0=180.0)
    tb_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g))

    # Nhà nghiên cứu đi dọc theo hướng +y ở bên trái xe (+x sau khi quay 180°), vung tay gõ hông đúng "still"
    res = moves.run(3.1, frm=(-0.62, -2.35, 0.0), yaw=180.0, at_f=f0, seed=62, face="focus", look=(0.6, -4.0, 0.8))   # chạy kèm ngay cạnh xe

    def tap(m):                                                                     # cúi xuống, tay phải (phía xe) vỗ vào hộp trên khung rồi thu về
        w = lambda g: K.sstep((g - still + 12) / 11) * (1.0 - K.sstep((g - still - 4) / 12))
        m = m.plus({"pelr": lambda g: (w(g), (17, 0, 0)), "sp": lambda g: (w(g), (21, 0, -8)), "ch": lambda g: (w(g), (15, 0, -8))})
        hit = tb_root(still)
        pt = lambda g: (tb_root(g) if g < still else Matrix.Translation((0, tb_root(g).translation.y - hit.translation.y, 0)) @ hit) @ Vector((0.075, 0.20, 0.62)) + Vector((-0.10 * (1.0 - K.sstep((g - still + 6) / 6)), 0, 0.02))
        return m.but("R", **moves.hand_on(pt, "R", root=m["root"], had=(0.45, -0.70, -0.55), hap=(0.85, 0.05, -0.45), curl=0.12, body=m.pose, down=(-0.4, 0.3, -0.85), out=0.35, w=w))

    S.person("researcher", look=K.RESEARCHER, size=1.0, seed=62, **tap(res))
    rb = moves.jump(still + 14, height=0.22, at=(1.55, 6.4, 0.0), yaw=-20.0, size=K.RUBY_SIZE, face="joy")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, **rb)
    S.track("tbike", lambda g: tb_root(g).translation)
    if S.ghost:
        return
    K.hall_set(S, students=True)
    tb = K.test_bike("tbike")
    S.move(tb.root, tb_root)
    tb.drive(S, dist, steer_fn)


# ================================================================ C08: Khoá cứng tay lái — hai xe cùng ngã lên nệm đúng một nhịp
def hall_locked(S):
    falls = S.f("C08", "it")
    # Chạy gọn hơn (1.9 m/s, bắt đầu y = 1.6) để CẢ HAI xe chạm nệm gọn trong khung hình ở cuối câu!
    down = falls + 30                                                              # chạm nệm thì trượt thêm một đoạn ngắn rồi nằm yên
    dist = lambda g: 1.9 * max(0.0, min(g, down) - falls + 4) / K.FPS + 0.16 * (1.0 - math.exp(-max(0.0, g - down) / 2.6))
    fall_u = lambda g: K.sstep((g - falls - 2) / 28.0)
    roll_both = lambda g: -83.0 * (fall_u(g) ** 1.75)

    lock_root = lambda g: K.bike_matrix(-0.52, 1.55 - dist(g), 0.0, roll_both(g), z=0.07 + 0.065 * (fall_u(g) ** 3.2))
    park_root = lambda g: K.bike_matrix(0.72, -0.45, 0.0, roll_both(g), z=0.07 + 0.065 * (fall_u(g) ** 3.2))

    S.track("strap", lambda g: lock_root(min(g, falls - 6)) @ Vector((0.0, -0.36, 0.90)))
    S.track("pair", lambda g: Vector((-0.25, -0.45, 0.45)))
    if S.ghost:
        return
    K.hall_set(S, students=True)
    K.gym_mat((0.15, -0.65, 0.035), (4.2, 6.2, 0.07))
    b_lock = K.place_bike(S, K.OLD_BIKE, dist, lambda _g: 0.0, lock_root, name="locked_bike")
    K.orange_straps(b_lock.root)
    K.place_bike(S, K.BLUE_BIKE, lambda _g: 0.0, lambda _g: 0.0, park_root, name="parked_bike")


# ================================================================ C11: Slow-motion phần đầu cam rơi trước, xoay cổ lái sang trái
def hall_front(S):
    f0, swung = S.f("C11", 0), S.f("C11", "swung")
    roll_fn = lambda g: 24.0 * K.sstep((g - f0 - 8) / 48.0)
    steer_fn = lambda g: 28.0 * K.sstep((g - swung + 18) / 36.0)
    tb_root = lambda g: K.bike_matrix(0.0, 0.0, 0.0, roll_fn(g))
    S.track("tbike", lambda g: tb_root(g) @ Vector((0.0, -0.15, 0.40)))
    S.track("joint", lambda g: tb_root(g) @ Vector((0.0, -0.22, 0.53)))
    if S.ghost:
        return
    K.hall_set(S, students=True)
    tb = K.test_bike("tbike", transparent=False, glow_front=False, glow_back=False)
    S.move(tb.root, tb_root)
    tb.drive(S, lambda _g: 0.0, steer_fn)
    # Vòng sáng nhẹ bật quanh trục cổ lái đúng "swung"
    ring = K.curved_arrow((0.0, -0.22, 0.53), 0.14, 0.2, 2.8, color=(0.95, 0.72, 0.16), name="joint_ring", plane="XY")
    S.move(ring, lambda g: tb_root(g) @ Matrix.Scale(max(0.01, K.sstep((g - swung + 6) / 10)), 4), scale=True)
    R.area((1.8, -1.6, 2.2), (0, -0.2, 0.4), 24.0, (1.0, 0.82, 0.62), 1.6).visible_camera = False


# ================================================================ C14: Phố cổ — countersteering: bẻ PHẢI nhẹ trước khi nghiêng và rẽ TRÁI
def town_counter(S):
    f0, to_left, first, right = S.f("C14", 0), S.f("C14", "to"), S.f("C14", "first"), S.f("C14", "right")
    # city_street(..., on="road") đã tự nâng cả phố lên +0.13 m nên mặt đường nhựa đúng z = 0.0!
    road_z = 0.0
    dist = lambda g: 2.9 * max(0.0, (g - f0) / K.FPS)
    # Bẻ PHẢI (-) thoáng qua tạo khấc phải rõ rệt -> nghiêng TRÁI (+) -> bẻ TRÁI (+) ôm cua!
    steer_fn = lambda g: (
        -15.0 * K.pulse((g - f0 - 26) / 38.0, 0.45, 0.45)
        + 17.0 * K.sstep((g - to_left + 2) / 30.0)
        - 8.0 * K.pulse((g - first) / 28.0, 0.35, 0.35)
    )
    roll_fn = lambda g: 18.0 * K.sstep((g - f0 - 30) / 30.0) * (1.0 - 0.15 * K.sstep((g - right) / 22.0))
    # Bắt đầu lệch khỏi vạch trắng giữa đường (x = 1.65) và tính đủ cả đoạn phim
    end_g = max(S.film[-1] + 6, f0 + 165)
    sample, (_, xs, ys, _) = K.steer_path(dist, steer_fn, f0 - 4, end_g, start=(1.65, 2.6))
    b_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g), z=road_z)

    gp_m = moves.cycle(
        dist=lambda _g: 0.0,
        turn=lambda g: dist(g) / (K.BIKE_R * 2.6),
        steer=steer_fn,
        roll=lambda _g: 0.0,
        start=f0,
        at=(0.0, 0.0, 0.0),
        look=(1.2, -5.0, 1.1),
        face="focus",
        seed=9,
    ).ride(b_root)
    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp_m)
    S.track("bar", lambda g: b_root(g) @ Vector((0.0, -0.44, 0.92)))
    S.track("turn_mid", lambda _g: Vector((*sample(f0 + 72)[:2], road_z)))
    if S.ghost:
        return
    K.town_set(S)
    K.place_bike(S, K.BLUE_BIKE, dist, steer_fn, b_root, name="blue_bike", gear=2.6)
    K.puddle_patch((1.65, 2.8, road_z + 0.004), 1.3, 0.85)
    K.tread(S, "chalk_kink", xs, ys, dist, width=0.085, z=road_z + 0.006, color=(0.95, 0.40, 0.04))
    places.soft((3.4, -3.0, 5.2), (1.4, -2.0, 0.3), 420, (1.0, 0.92, 0.80), 3.2)
