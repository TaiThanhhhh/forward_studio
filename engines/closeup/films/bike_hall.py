"""Các sân khấu nhà thể thao, ga-ra và phố cổ của phim bike (D-057)."""
import math

import bike_kit as K
import moves
import props as Q
import rig as R
from mathutils import Matrix, Vector


# ================================================================ C04: Mô hình khung dây — xe chậm đổ, xe 12 mph tự đứng thẳng
def hall_models(S):
    f0, twelve = S.f("C04", 0), S.f("C04", "twelve")
    d_fast = lambda g: 3.4 * max(0.0, (g - f0) / K.FPS)
    d_slow = lambda g: 1.2 * max(0.0, (g - f0) / K.FPS)
    roll_fast = lambda g: -11.5 * K.pulse((g - twelve) / 38.0, 0.28, 0.32) + 4.0 * K.pulse((g - twelve) / 38.0, 0.74, 0.26)
    roll_slow = lambda g: -78.0 * (K.sstep((g - f0 - 18) / 36.0) ** 1.6)
    # Bắt đầu sâu trong nhà (y = 8.2 -> -4.0) để máy quay KHÔNG bao giờ xuyên tường nam (y = -12)
    fast_root = lambda g: K.bike_matrix(0.0, 8.2 - d_fast(g), 0.0, roll_fast(g))
    slow_root = lambda g: K.bike_matrix(-1.18, 6.2 - d_slow(g), 0.0, roll_slow(g), z=0.065 * (K.sstep((g - f0 - 18) / 36.0) ** 3.2))

    # Ruby và ông ngồi quan sát ở ghế cạnh sân (quay mặt về -x)
    rb = moves.stand("curious", pose=moves.seat_pose(0.44), at=(2.75, 4.2, 0.0), yaw=-90.0, size=K.RUBY_SIZE, seed=4, face="curious")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(twelve, moves.mood("surprise", 0.85), 6)], **rb)
    gp = moves.stand("seated", pose=moves.seat_pose(0.44), at=(2.75, 5.0, 0.0), yaw=-90.0, size=K.GRANDPA_SIZE, seed=9, face="relief")
    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp)
    S.track("fast", lambda g: fast_root(g).translation)
    S.track("mid", lambda g: fast_root(g).translation.lerp(slow_root(g).translation, 0.4))
    if S.ghost:
        return
    K.hall_set(S, students=True)
    Q.bench("watch_bench").root.matrix_basis = Matrix.Translation((2.85, 4.6, 0.0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    # Xe thật xanh đi cùng mô hình khung dây phát sáng
    K.place_bike(S, K.BLUE_BIKE, d_fast, lambda g: roll_fast(g) * 1.1, fast_root, name="real_fast")
    wf = K.wire_bike("wire_fast", (0.14, 0.88, 1.0), glow=7.5)
    S.move(wf.root, lambda g: fast_root(g) @ Matrix.Translation((0.78, 0.0, 0.0)))
    wf.ride(S, d_fast)
    ws = K.wire_bike("wire_slow", (1.0, 0.36, 0.16), glow=5.5)
    S.move(ws.root, slow_root)
    ws.ride(S, d_slow)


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
    S.track("hub", hub_pt)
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

    # Nhà nghiên cứu quay lưng về phía máy quay (yaw = +165°), tay trái vươn thẳng phía trước quay bánh xe (KHÔNG xoắn tay, KHÔNG thấy mặt)
    res = moves.stand("relaxed", at=(0.24, -0.88, 0.0), yaw=165.0, seed=61, face="calm")
    res_hand = res.but("L", **moves.hand_on(lambda g: Vector((0.06, -0.44, 0.54 + 0.04 * math.sin((g - f0) * 0.14))), "L", root=res["root"], had=(-0.15, -0.92, -0.25), hap=(0.0, 0.1, -0.98), curl=0.35, body=res.pose, down=(-0.2, -0.85, -0.45), out=0.30))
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
    # Hai mũi tên ngược chiều phát sáng rồi mờ dần ở "cancel"
    a_low = K.curved_arrow((-0.09, -0.44, 0.165), 0.21, -0.6, 1.35, color=(0.15, 0.86, 1.0), name="arr_low")
    a_hi = K.curved_arrow((-0.09, -0.44, 0.495), 0.21, 1.35, -0.6, color=(1.0, 0.56, 0.12), name="arr_hi")
    fade = lambda g: 1.0 - K.sstep((g - to - 10) / 14)
    for a_ob, z0 in ((a_low, 0.0), (a_hi, 0.0)):
        S.move(a_ob, lambda g, z0=z0: Matrix.Translation((0.0, 0.0, z0)) @ Matrix.Scale(max(0.01, fade(g)), 4), scale=True)


# ================================================================ C07: Đẩy đi về phía cửa sổ lớn và sinh viên (+y), gõ hông xe vẫn tự đứng thẳng
def hall_still(S):
    f0, still = S.f("C07", 0), S.f("C07", "still")
    dist = lambda g: 3.1 * max(0.0, (g - f0) / K.FPS)
    roll_fn = lambda g: -13.0 * K.pulse((g - still) / 30.0, 0.30, 0.34) + 5.0 * K.pulse((g - still) / 30.0, 0.72, 0.28)
    steer_fn = lambda g: -15.0 * K.pulse((g - still - 2) / 30.0, 0.30, 0.34) + 6.0 * K.pulse((g - still - 2) / 30.0, 0.72, 0.28)
    sample, _ = K.steer_path(dist, steer_fn, f0 - 4, S.film[-1] + 4, start=(0.0, -2.2), yaw0=180.0)
    tb_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g))

    # Nhà nghiên cứu đi dọc theo hướng +y ở bên trái xe (+x sau khi quay 180°), vung tay gõ hông đúng "still"
    res = moves.walk(2.1, frm=(-0.68, -2.6, 0.0), to=(-0.68, 4.2, 0.0), start=f0 - 4, seed=62, face="focus")

    def tap(m):
        pt = lambda g: tb_root(g) @ Vector((0.09, 0.14, 0.56))
        t = m.but("L", **moves.hand_on(pt, "L", root=m["root"], had=(-0.75, -0.55, -0.25), hap=(0.0, 0.0, -1.0), curl=0.18, body=m.pose, down=(-0.2, -0.85, -0.45), out=0.35))
        return moves.blend(m, moves.blend(t, m, still + 5, still + 14), still - 8, still - 1)

    S.person("researcher", look=K.RESEARCHER, size=1.0, seed=62, **tap(res))
    rb = moves.jump(still + 14, height=0.22, at=(1.65, 2.2, 0.0), yaw=-45.0, size=K.RUBY_SIZE, face="joy")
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
    dist = lambda g: 1.9 * max(0.0, (g - falls + 4) / K.FPS) if g > falls - 4 else 0.0
    fall_u = lambda g: K.sstep((g - falls - 2) / 28.0)
    roll_both = lambda g: -83.0 * (fall_u(g) ** 1.75)

    lock_root = lambda g: K.bike_matrix(-0.52, 1.55 - dist(g), 0.0, roll_both(g), z=0.07 + 0.065 * (fall_u(g) ** 3.2))
    park_root = lambda g: K.bike_matrix(0.72, -0.45, 0.0, roll_both(g), z=0.07 + 0.065 * (fall_u(g) ** 3.2))

    S.track("strap", lambda g: lock_root(g) @ Vector((0.0, -0.36, 0.90)))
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
    tb = K.test_bike("tbike", transparent=False, glow_front=True, glow_back=True)
    S.move(tb.root, tb_root)
    tb.drive(S, lambda _g: 0.0, steer_fn)
    # Vòng sáng nhẹ bật quanh trục cổ lái đúng "swung"
    ring = K.curved_arrow((0.0, -0.22, 0.53), 0.14, 0.2, 2.8, color=(1.0, 0.85, 0.25), name="joint_ring", plane="XY")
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
    pts = [(float(xs[i]), float(ys[i])) for i in range(len(xs))]
    # Dải 3D nổi nhẹ trên mặt nhựa đường để chắc chắn thấy rõ khấc bẻ phải rồi cong trái từ trên cao
    K.tire_track(pts, width=0.10, z=road_z + 0.008, color=(0.05, 0.82, 1.0), glow=3.8, name="wet_kink_track", thick=0.016)
