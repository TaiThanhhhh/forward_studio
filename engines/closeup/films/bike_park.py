"""Các sân khấu công viên của phim bike (D-057)."""
import math

import bike_kit as K
import moves
import numpy as np
import rig as R
from mathutils import Matrix, Vector


# ================================================================ C01: Ruby chao đảo trên xe đỏ nhỏ, 3 bạn tuổi teen thả tay lướt qua
def park_hook(S):
    f0, stay = S.f("C01", 0), S.f("C01", "stay")
    dist = lambda g: 1.55 * max(0.0, (g - f0) / K.FPS) * (1.0 - 0.85 * K.sstep((g - stay + 10) / 16))
    roll_fn = lambda g: -16.0 * K.sstep((g - f0 - 6) / 16) + 6.0 * math.sin((g - f0) * 0.25) * (1.0 - K.sstep((g - stay) / 12))
    steer_fn = lambda g: -12.0 * math.sin((g - f0) * 0.22) * (1.0 - K.sstep((g - stay) / 12))
    ruby_m = moves.cycle(
        dist=dist,
        steer=steer_fn,
        roll=roll_fn,
        shaky=0.65,
        start=f0,
        at=(0.0, 0.6, 0.0),
        size=K.RUBY_SIZE,
        look=(-0.6, -5.0, 1.0),
        face="focus",
        seed=4,
    )
    S.person(
        "ruby",
        look=K.RUBY,
        size=K.RUBY_SIZE,
        seed=4,
        keys=[
            (stay - 6, {**moves.mood("strain", 0.55), "look": (0.2, -3.0, 0.7)}, 6),
            (stay + 4, {**moves.mood("surprise", 0.9), "look": (1.8, -5.5, 1.15)}, 5),
        ],
        **ruby_m,
    )
    # Ông đứng phía sau xa hơn một chút để không chắn cận cảnh Ruby
    gp_m = moves.walk(1.15, frm=(0.82, 2.35, 0.0), to=(0.75, 1.35, 0.0), start=f0 - 4, stop=stay + 14, seed=9, look=(-0.2, -4.0, 1.0), face="joy")
    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp_m)
    # 3 bạn tuổi teen thả tay đi ngang phía bên phải lối đi (+x)
    for i in range(3):
        t_dist = lambda g, i=i: 3.6 * (g - f0 + 18) / K.FPS - i * 1.45
        tm = moves.cycle(
            dist=t_dist,
            hands=False,
            at=(1.22 + 0.32 * (i % 2), 2.8 - i * 0.5, 0.0),
            look=(-0.4, -5.0, 1.3),
            face="joy",
            seed=30 + i,
        )
        S.person(f"teen{i}", extra=True, look=K.TEEN_LOOKS[i], seed=30 + i, **tm)
    S.track("ruby", lambda g: ruby_m.bike(g).translation)
    if S.ghost:
        return
    K.park_set(S, "morning")
    # KHÔNG truyền scale=K.RUBY_SIZE vì ruby_m.bike(g) đã có sẵn Matrix.Scale(RUBY_SIZE)
    K.place_bike(S, K.RED_BIKE, dist, steer_fn, ruby_m.bike, name="ruby_bike", scale=1.0, gear=1.9)
    for i in range(3):
        t_dist = lambda g, i=i: 3.6 * (g - f0 + 18) / K.FPS - i * 1.45
        K.place_bike(
            S,
            ((0.12, 0.42, 0.46), (0.62, 0.34, 0.08), (0.28, 0.24, 0.52))[i],
            t_dist,
            lambda _g: 0.0,
            lambda g, i=i, td=t_dist: Matrix.Translation((1.22 + 0.32 * (i % 2), 2.8 - i * 0.5 - td(g), 0.0)),
            name=f"teen_bike{i}",
        )
    # Bánh phụ đặt hẳn ra mép cỏ bên trái lối đi
    K.training_wheels((-2.25, -0.35, -0.01))


# ================================================================ C02: Ông đẩy chiếc xe xanh không người lái, xe tự cân bằng
def park_push(S):
    f0, push_end, empty = S.f("C02", 0), S.f("C02", "an"), S.f("C02", "empty")
    dist = lambda g: 4.9 * max(0.0, (g - f0) / K.FPS)
    roll_fn = lambda g: -7.5 * K.pulse((g - empty) / 36.0, 0.35, 0.35) + 4.5 * K.pulse((g - empty) / 36.0, 0.78, 0.28)
    steer_fn = lambda g: -8.2 * K.pulse((g - empty - 3) / 36.0, 0.35, 0.35) + 5.2 * K.pulse((g - empty - 3) / 36.0, 0.78, 0.28)
    sample, _ = K.steer_path(dist, steer_fn, f0 - 5, S.film[-1] + 5, start=(0.45, 2.2))
    b_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g))

    # Ông chạy cạnh xe xanh, tay phải đặt lên yên tới push_end rồi buông
    gp_run = moves.run(4.6, frm=(-0.12, 2.35, 0.0), to=(-0.18, -1.8, 0.0), start=f0 - 6, stop=push_end + 16, seed=10, face="focus")

    def gp_push(m):
        sad_pt = lambda g: b_root(g) @ Vector((0.0, 0.20, 0.96))
        hold = m.but("R", **moves.hand_on(sad_pt, "R", root=m["root"], had=(0.35, -0.82, -0.35), hap=(0.0, 0.25, -0.96), curl=0.72, body=m.pose, down=(0.15, -0.65, -0.65), out=0.4))
        return moves.blend(hold, m, push_end - 2, push_end + 8)

    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=10, **gp_push(gp_run))
    # Ruby chạy theo sau ngạc nhiên (moves.run không nhận size=, world.py tự nhân size= ở S.person)
    rb_run = moves.run(3.7, frm=(0.12, 4.4, 0.0), to=(0.08, -7.0, 0.0), start=f0 + 4, seed=4, face="surprise")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, **rb_run)
    S.track("bike", lambda g: b_root(g).translation)
    if S.ghost:
        return
    p = K.park_set(S, "morning")
    K.place_bike(S, K.BLUE_BIKE, dist, steer_fn, b_root, name="blue_bike", gear=2.6)
    # Người ngồi ghế công viên ngạc nhiên nhìn xe không người lái
    S.person(
        "reader",
        extra=True,
        look={"build": "man", "skin": "#a87452", "hair": "#2c2420", "top": "blazer:#3e4552", "bottom": "trousers:#34363a", "shoes": "boots"},
        seed=44,
        keys=[(empty + 6, {"look": (0.8, 1.5, 1.0)}, 6)],
        **moves.stand("seated", pose=moves.seat_pose(0.45), at=(p.bench[0].x + 0.06, p.bench[0].y, 0.0), yaw=p.bench[1]),
    )


# ================================================================ C03: Chậm lại, nan hoa đếm được, rồi ngã nghiêng xuống cỏ
def park_slow(S):
    f0, slow, tips = S.f("C03", 0), S.f("C03", "slow"), S.f("C03", "tips")
    vel = lambda g: 2.2 * (1.0 - 0.85 * K.sstep((g - f0) / max(1, tips - f0 + 18)))
    # Tích phân quãng đường đơn giản
    fs = np.linspace(f0 - 4, S.film[-1] + 4, 240)
    ds = np.cumsum([0.0, *(0.5 * (vel(float(fs[i])) + vel(float(fs[i - 1]))) * (fs[i] - fs[i - 1]) / K.FPS for i in range(1, len(fs)))])
    dist = lambda g: float(np.interp(g, fs, ds))
    fall_u = lambda g: K.sstep((g - tips) / 22.0)
    roll_fn = lambda g: 14.0 * math.sin((g - f0) * 0.22) * (1.0 - fall_u(g)) - 83.0 * (fall_u(g) ** 1.65)
    # Khi xe ngã nghiêng sang phải (-83°), bánh trước hướng hơi ngược lên (+10°) để KHÔNG cắm xuyên xuống nền đá
    steer_fn = lambda g: -16.0 * math.sin((g - f0) * 0.22 + 0.35) * (1.0 - fall_u(g)) + 10.0 * fall_u(g)
    b_root = lambda g: K.bike_matrix(0.18 * math.sin((g - f0) * 0.16) * (1.0 - fall_u(g)), 1.2 - dist(g), -0.05 * fall_u(g), roll_fn(g), z=0.065 * (fall_u(g) ** 3.2))

    rb_m = moves.walk(1.45, frm=(0.85, 2.8, 0.0), to=(0.72, -0.35, 0.0), start=f0, stop=tips + 14, seed=4, face="curious")
    rb_m = moves.gesture(rb_m, "head", tips + 10, 34, side="R")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(slow, moves.mood("focus", 0.7), 6), (tips + 8, moves.mood("surprise", 0.9), 6)], **rb_m)
    S.track("bike", lambda g: b_root(g).translation)
    S.track("wheel", lambda g: b_root(g) @ Vector((0.0, -0.625, 0.0)))
    if S.ghost:
        return
    K.park_set(S, "morning")
    K.place_bike(S, K.BLUE_BIKE, dist, steer_fn, b_root, name="blue_bike", gear=2.6)


# ================================================================ C09: Ông nghiêng xe bằng yên, bánh trước tự quay theo
def park_tilt(S):
    f0, steer_w = S.f("C09", 0), S.f("C09", "steering")
    roll_fn = lambda g: -13.0 * K.sstep((g - f0 - 6) / 16) + 26.0 * K.sstep((g - steer_w + 4) / 22) - 13.0 * K.sstep((g - steer_w - 22) / 18)
    steer_fn = lambda g: 1.45 * roll_fn(g)
    b_root = lambda g: K.bike_matrix(0.0, 0.0, 0.0, roll_fn(g))

    # Ông đứng ngay sau yên (y = 0.66, yaw = 0°), tay phải với thoải mái bám chặt yên suốt động tác nghiêng phải -> trái
    gp_base = moves.stand("relaxed", at=(0.08, 0.66, 0.0), yaw=0.0, seed=9, look=(0.0, -2.5, 0.85), face="focus")

    def gp_hold(m):
        sad_pt = lambda g: b_root(g) @ Vector((0.0, 0.21, 0.96))
        return m.but("R", **moves.hand_on(sad_pt, "R", root=m["root"], had=(-0.05, -0.94, -0.32), hap=(0.0, 0.22, -0.97), curl=0.82, body=m.pose, down=(0.15, -0.78, -0.45), out=0.32))

    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp_hold(gp_base))
    rb_base = moves.stand("curious", pose="CROUCH", at=(-0.62, -1.42, 0.0), yaw=150.0, size=K.RUBY_SIZE, seed=4, face="curious")
    S.person(
        "ruby",
        look=K.RUBY,
        size=K.RUBY_SIZE,
        seed=4,
        keys=[
            (f0 + 10, {"look": (0.3, 0.8, 0.72), "headr": (0, 0, -10)}, 8),
            (steer_w + 6, {"look": (-0.2, 0.8, 0.72), "headr": (0, 0, 12), **moves.mood("surprise", 0.7)}, 8),
        ],
        **rb_base,
    )
    S.track("head", lambda g: b_root(g) @ Vector((0.0, -0.43, 0.79)))
    if S.ghost:
        return
    K.park_set(S, "morning")
    K.place_bike(S, K.BLUE_BIKE, lambda _g: 0.0, steer_fn, b_root, name="blue_bike")


# ================================================================ C10: Slow-motion nghiêng phải kèm quả cầu trọng tâm & vệt lốp cong phải
def park_lean(S):
    f0, leans, turns = S.f("C10", 0), S.f("C10", "leans"), S.f("C10", "turns")
    dist = lambda g: 3.1 * max(0.0, (g - f0) / K.FPS)
    roll_fn = lambda g: -18.0 * K.sstep((g - leans + 4) / 22) + 8.0 * K.sstep((g - turns - 14) / 28)
    steer_fn = lambda g: -12.5 * K.sstep((g - turns + 8) / 20)
    sample, (_, xs, ys, _) = K.steer_path(dist, steer_fn, f0 - 4, S.film[-1] + 6, start=(0.55, 2.0))
    b_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g))
    S.track("bike", lambda g: b_root(g).translation)
    if S.ghost:
        return
    K.park_set(S, "morning")
    K.place_bike(S, K.BLUE_BIKE, dist, steer_fn, b_root, name="blue_bike", gear=2.6)
    ball = K.weight_ball("com_ball", 0.11)
    S.move(ball, lambda g: b_root(g) @ Matrix.Translation((0.0, 0.0, 0.94)))
    plumb = K.plumb_line("plumb_line")
    S.move(plumb, lambda g: Matrix.Translation(((b_root(g) @ Vector((0, 0, 0.94))).x, (b_root(g) @ Vector((0, 0, 0.94))).y, 0.0)) @ Matrix.Diagonal((1, 1, max(0.05, (b_root(g) @ Vector((0, 0, 0.94))).z), 1)), scale=True)
    pts = [(float(xs[i]), float(ys[i])) for i in range(len(xs))]
    K.tire_track(pts, width=0.052, z=0.006, color=(0.98, 0.56, 0.10), glow=2.4, name="lean_track")


# ================================================================ C12: Từ phía sau, hai lốp lăn cong chui trở lại dưới quả cầu trọng tâm
def park_under(S):
    f0, under = S.f("C12", 0), S.f("C12", "under")
    dist = lambda g: 2.9 * max(0.0, (g - f0) / K.FPS)
    # Bắt đầu lệch trái lối đi (x = 0.95) và rẽ phải nhẹ (-10.5°) để luôn nằm trọn trên mặt đường sáng
    roll_fn = lambda g: -15.0 * (1.0 - K.sstep((g - under + 10) / 28))
    steer_fn = lambda g: -10.5 * K.sstep((g - f0 - 6) / 14) * (1.0 - K.sstep((g - under + 4) / 24))
    sample, (_, xs, ys, _) = K.steer_path(dist, steer_fn, f0 - 4, S.film[-1] + 6, start=(0.95, 2.2))
    b_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g))
    rb_base = moves.stand("curious", pose="CROUCH", at=(1.35, -0.5, 0.0), yaw=-110.0, size=K.RUBY_SIZE, seed=4, face="curious")
    rb_m = moves.gesture(rb_base, "cheer", under + 2, 28, side="R")
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(under, moves.mood("joy", 0.95), 5)], **rb_m)
    S.track("bike", lambda g: b_root(g).translation)
    if S.ghost:
        return
    K.park_set(S, "morning")
    K.place_bike(S, K.BLUE_BIKE, dist, steer_fn, b_root, name="blue_bike", gear=2.6)
    ball = K.weight_ball("com_ball", 0.11)
    S.move(ball, lambda g: b_root(g) @ Matrix.Translation((0.0, 0.0, 0.94)))
    plumb = K.plumb_line("plumb_line")
    S.move(plumb, lambda g: Matrix.Translation(((b_root(g) @ Vector((0, 0, 0.94))).x, (b_root(g) @ Vector((0, 0, 0.94))).y, 0.0)) @ Matrix.Diagonal((1, 1, max(0.05, (b_root(g) @ Vector((0, 0, 0.94))).z), 1)), scale=True)
    pts = [(float(xs[i]), float(ys[i])) for i in range(len(xs))]
    K.tire_track(pts, width=0.052, z=0.006, color=(0.20, 0.85, 1.0), glow=2.4, name="under_track")


# ================================================================ C13: Ruby giữ cây chổi ngược trên lòng bàn tay phải
def park_broom(S):
    f0 = S.f("C13", 0)
    dx_fn = lambda g: 0.22 * math.sin((g - f0) * 0.11)
    dy_fn = lambda g: 0.05 * math.sin((g - f0) * 0.08 + 0.5)
    tilt_x = lambda g: 13.0 * math.sin((g - f0) * 0.11 + 0.45)
    tilt_y = lambda g: 6.0 * math.cos((g - f0) * 0.08)

    # Dùng chung một hàm vị trí lòng bàn tay cho cả tay phải Ruby lẫn cán chổi
    palm_pt = lambda g: Vector((-0.14 + dx_fn(g) * 0.85, -0.34 + dy_fn(g), 0.90 + 0.03 * math.sin((g - f0) * 0.18)))

    rb_m = moves.stand("relaxed", at=(0.0, 0.0, 0.0), yaw=0.0, size=K.RUBY_SIZE, seed=4, look=(0.0, -0.45, 1.45), face="joy")

    def hold_broom(m):
        # Tay phải luôn ở trước ngực y <= -0.24, x <= 0 (KHÔNG xuyên qua ngực)
        h_r = m.but("R", **moves.hand_on(palm_pt, "R", root=m["root"], had=(-0.08, -0.95, 0.22), hap=(0.0, 0.22, 0.97), curl=0.04, body=m.pose, down=(0.2, -0.85, -0.45), out=0.25))
        return h_r

    rb_m = hold_broom(rb_m)
    S.person("ruby", look=K.RUBY, size=K.RUBY_SIZE, seed=4, keys=[(f0 + 18, {**moves.mood("joy", 0.95), "look": (0.0, -0.35, 1.55)}, 8)], **rb_m)
    # Người quét công viên đứng gần mỉm cười (không bị cắt mép trái)
    kp_m = moves.stand("waiting", at=(-0.86, 0.95, 0.0), yaw=-24.0, seed=51, look=(0.7, -0.7, 1.15), face="relief")
    S.person("keeper", look=K.KEEPER, size=1.0, seed=51, **kp_m)
    S.track("ruby", lambda g: Vector((dx_fn(g) * 0.35, 0.0, 0.0)))
    S.track("palm", palm_pt)
    if S.ghost:
        return
    K.park_set(S, "morning")
    br = K.broom_prop("broom", 1.28)
    S.move(br, lambda g: Matrix.Translation(palm_pt(g)) @ Matrix.Rotation(math.radians(tilt_x(g)), 4, "Y") @ Matrix.Rotation(math.radians(tilt_y(g)), 4, "X"))


# ================================================================ C15: Ruby tự đạp, loạng choạng rồi nhấn ga đánh lái về phía ngã
def park_ride(S):
    f0, wobble, speed, steer_w = S.f("C15", 0), S.f("C15", "wobble"), S.f("C15", "speed"), S.f("C15", "steer")
    vel = lambda g: 2.3 + 2.1 * K.sstep((g - speed) / 18)
    fs = np.linspace(f0 - 4, S.film[-1] + 6, 200)
    ds = np.cumsum([0.0, *(0.5 * (vel(float(fs[i])) + vel(float(fs[i - 1]))) * (fs[i] - fs[i - 1]) / K.FPS for i in range(1, len(fs)))])
    dist = lambda g: float(np.interp(g, fs, ds))
    roll_fn = lambda g: -15.5 * K.pulse((g - wobble) / 56.0, 0.42, 0.48)
    steer_fn = lambda g: -14.0 * K.pulse((g - steer_w + 4) / 42.0, 0.45, 0.45)
    ruby_m = moves.cycle(dist=dist, steer=steer_fn, roll=roll_fn, start=f0, at=(0.0, 2.0, 0.0), size=K.RUBY_SIZE, look=(0.0, -6.0, 1.0), face="focus", seed=4)
    S.person(
        "ruby",
        look=K.RUBY,
        size=K.RUBY_SIZE,
        seed=4,
        keys=[
            (wobble, moves.mood("fear", 0.6), 5),
            (speed + 2, moves.mood("focus", 0.9), 6),
            (steer_w + 10, moves.mood("joy", 0.95), 7),
        ],
        **ruby_m,
    )
    # Ông chạy chậm dần và tụt lại phía sau bên cạnh Ruby khi cô bé tăng tốc
    gp_run = moves.run(2.0, frm=(-0.82, 2.2, 0.0), to=(-0.92, -1.8, 0.0), start=f0 - 4, stop=steer_w + 26, seed=9, face="joy")
    S.person("grandpa", look=K.GRANDPA, size=K.GRANDPA_SIZE, seed=9, **gp_run)
    S.track("ruby", lambda g: ruby_m.bike(g).translation)
    if S.ghost:
        return
    K.park_set(S, "morning")
    # KHÔNG truyền scale=K.RUBY_SIZE vì ruby_m.bike(g) đã mang sẵn tỉ lệ RUBY_SIZE
    K.place_bike(S, K.RED_BIKE, dist, steer_fn, ruby_m.bike, name="ruby_bike", scale=1.0, gear=1.9)


# ================================================================ C16: Mọi xe đều để lại đường lượn sóng nhỏ — hạ máy nối về C01
def park_loop(S):
    f0, catch = S.f("C16", 0), S.f("C16", "catching")
    dist = lambda g: 3.1 * max(0.0, (g - f0) / K.FPS)
    steer_fn = lambda g: 9.5 * math.sin((g - f0) * 0.24)
    roll_fn = lambda g: 6.5 * math.sin((g - f0) * 0.24 + 0.35)
    sample, (_, xs, ys, _) = K.steer_path(dist, steer_fn, f0 - 6, S.film[-1] + 6, start=(0.0, 2.8))
    b_root = lambda g: K.bike_matrix(*sample(g), roll_fn(g))
    # Bám đúng đường uốn sóng để lốp Ruby luôn nằm khít trên vệt sóng
    ruby_m = moves.cycle(
        dist=lambda _g: 0.0,
        turn=lambda g: dist(g) / (K.BIKE_R * 1.9),
        steer=steer_fn,
        roll=lambda _g: 0.0,
        start=f0,
        at=(0.0, 0.0, 0.0),
        size=K.RUBY_SIZE,
        look=(0.0, -6.0, 1.1),
        face="joy",
        seed=4,
    )
    ruby_ridden = ruby_m.ride(b_root)
    S.person(
        "ruby",
        look=K.RUBY,
        size=K.RUBY_SIZE,
        seed=4,
        keys=[(catch + 14, {**moves.mood("joy", 0.9), "look": (0.2, -4.0, 1.0)}, 8)],
        **ruby_ridden,
    )
    # 2 người đi xe nền có vệt sóng tương tự (tách khỏi sau đầu Ruby ở khung thấp)
    bg_data = []
    for i, (x0, y0) in enumerate(((-1.35, 4.2), (1.35, 6.4))):
        td = lambda g, i=i: 2.8 * (g - f0 + 12) / K.FPS + i * 0.6
        ts = lambda g, i=i: 8.5 * math.sin((g - f0) * 0.22 + i * 1.4)
        bsamp, (_, bxs, bys, _) = K.steer_path(td, ts, f0 - 6, S.film[-1] + 6, start=(x0, y0))
        br_fn = lambda g, bsamp=bsamp, i=i: K.bike_matrix(*bsamp(g), 4.0 * math.sin((g - f0) * 0.22 + i * 1.4))
        tm = moves.cycle(dist=lambda _g: 0.0, turn=lambda g, td=td: td(g) / (K.BIKE_R * 2.6), steer=ts, roll=lambda _g: 0.0, at=(0, 0, 0), face="calm", seed=40 + i).ride(br_fn)
        S.person(f"bg_cyc{i}", extra=True, look=K.TEEN_LOOKS[i], seed=40 + i, **tm)
        bg_data.append((td, ts, br_fn, bxs, bys))
    S.track("ruby", lambda g: b_root(g).translation)
    if S.ghost:
        return
    K.park_set(S, "morning")
    K.place_bike(S, K.RED_BIKE, dist, steer_fn, b_root, name="ruby_bike", scale=K.RUBY_SIZE, gear=1.9)
    pts = [(float(xs[i]), float(ys[i])) for i in range(len(xs))]
    K.tire_track(pts, width=0.044, z=0.006, color=(0.95, 0.72, 0.22), glow=1.6, name="ruby_wave")
    for i, (td, ts, br_fn, bxs, bys) in enumerate(bg_data):
        K.place_bike(S, ((0.18, 0.42, 0.56), (0.62, 0.38, 0.12))[i], td, ts, br_fn, name=f"bg_bike{i}")
        K.tire_track([(float(bxs[j]), float(bys[j])) for j in range(len(bxs))], width=0.036, z=0.005, color=(0.35, 0.78, 0.96), glow=1.2, name=f"bg_wave{i}")
    R.area((0.0, 0.0, 3.8), (0.0, -1.0, 0.3), 18.0, (1.0, 0.90, 0.76), 2.2).visible_camera = False
