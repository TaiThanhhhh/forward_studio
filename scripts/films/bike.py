"""Góc máy của phim "How Do Bikes Stay Up Without a Rider?" (D-057). Người, xe, chuyển động: engines/closeup/films/bike.py."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: Ruby chao đảo trên xe đỏ nhỏ, đặt chân xuống, ngước nhìn 3 bạn tuổi teen thả tay đi ngang
    cam("park_hook",
        ("C01", 0, ("@ruby", -2.55, -0.55, 0.44), ("@ruby", 0.0, -0.15, 0.56), 32, {"fstop": 3.5}),
        ("C01", "stay", ("@ruby", -2.25, -0.95, 0.48), ("@ruby", 0.0, -0.10, 0.58), 32, {"fstop": 3.5})),
    cam("park_hook",
        ("C01", "stay", ("@ruby", -0.68, -1.78, 0.92), ("ruby.eyes", 0.0, 0.0, -0.03), 46, {"fstop": 2.8}),
        ("C01", 1, ("@ruby", -0.52, -1.58, 0.94), ("ruby.eyes", 0.02, 0.0, -0.02), 48, {"fstop": 2.8})),

    # C02: Ông đẩy chiếc xe xanh không người lái · xe tự lắc nhẹ rồi đứng thẳng, Ruby chạy theo sau
    cam("park_push",
        ("C02", 0, ("@bike", -3.45, -0.75, 0.95), ("@bike", 0.0, 0.22, 0.86), 27, {"fstop": 4.0}),
        ("C02", "and", ("@bike", -3.15, -0.55, 0.92), ("@bike", 0.0, 0.18, 0.80), 27, {"fstop": 4.0})),
    cam("park_push",
        ("C02", "and", ("@bike", -1.75, -3.35, 0.58), ("@bike", 0.0, 0.30, 0.70), 32, {"fstop": 4.0}),
        ("C02", 1, ("@bike", -1.45, -2.85, 0.62), ("@bike", 0.0, 0.25, 0.72), 34, {"fstop": 4.0})),

    # C03: Xe chậm lại, nan hoa đếm được, tay lái đảo lớn · ngã nghiêng xuống cỏ
    cam("park_slow",
        ("C03", 0, ("@wheel", -1.45, -0.65, 0.36), ("@wheel", 0.0, 0.0, 0.34), 48, {"fstop": 3.2}),
        ("C03", "tips", ("@wheel", -1.25, -0.55, 0.38), ("@wheel", 0.0, 0.0, 0.34), 50, {"fstop": 3.2})),
    cam("park_slow",
        ("C03", "tips", ("@bike", -1.65, -2.95, 0.34), ("@bike", -0.15, 0.15, 0.46), 28, {"fstop": 4.0}),
        ("C03", 1, ("@bike", -1.35, -2.55, 0.44), ("@bike", -0.25, 0.10, 0.38), 30, {"fstop": 4.0})),

    # C04: Mô hình khung dây phát sáng trong nhà thể thao — xe chậm ngã, xe 12 mph đứng thẳng
    cam("hall_models",
        ("C04", 0, ("@slow", -3.10, -1.30, 0.85), ("@slow", 0.0, 0.0, 0.48), 28, {"fstop": 4.0}),
        ("C04", "twelve", ("@slow", -2.80, -1.10, 0.80), ("@slow", 0.05, 0.0, 0.36), 29, {"fstop": 4.0})),
    cam("hall_models",
        ("C04", "twelve", ("@fast", -1.75, -3.30, 1.10), ("@fast", 0.20, 0.0, 0.58), 27, {"fstop": 4.5}),
        ("C04", 1, ("@fast", -1.45, -2.90, 1.00), ("@fast", 0.15, 0.0, 0.58), 28, {"fstop": 4.0}),
        chip=[0.5, 0.18]),

    # C05: Ga-ra ông — bánh xe quay tít thành đĩa bạc · Ruby nghiêng thử cảm nhận lực đẩy ngược
    cam("garage_wheel",
        ("C05", 0, ("@hub", -0.68, -1.32, 0.16), ("@hub", 0.02, 0.0, 0.10), 42, {"fstop": 3.2}),
        ("C05", "spinning", ("@hub", -0.48, -1.05, 0.12), ("@hub", 0.02, 0.0, 0.08), 46, {"fstop": 3.0})),
    cam("garage_wheel",
        ("C05", "spinning", ("@hub", 0.34, -1.28, 0.24), ("@hub", 0.07, 0.34, 0.19), 42, {"fstop": 2.8}),
        ("C05", 1, ("@hub", 0.22, -1.16, 0.22), ("@hub", 0.05, 0.34, 0.20), 42, {"fstop": 2.8})),

    # C06: Xe thử nghiệm bánh quay ngược (chỉ thấy tay/lưng nhà nghiên cứu) · mũi tên triệt tiêu + Ruby nghiêng đầu
    cam("hall_cancel",
        ("C06", 0, (-1.95, -1.70, 0.95), ("@tbike", 0.10, -0.10, 0.10), 30, {"fstop": 4.0}),
        ("C06", "spin", (-1.45, -1.40, 0.84), ("@frontpair", 0.12, 0.0, 0.10), 34, {"fstop": 3.5})),
    cam("hall_cancel",
        ("C06", "spin", ("@frontpair", -1.05, -0.42, 0.06), ("@frontpair", 0.0, 0.0, 0.0), 46, {"fstop": 3.2}),
        ("C06", "to", ("@frontpair", -0.98, -0.30, 0.04), ("@frontpair", 0.0, 0.0, 0.0), 47, {"fstop": 3.2})),
    cam("hall_cancel",
        ("C06", "to", (0.42, -0.22, 1.00), ("@ruby_watch", 0.0, 0.0, -0.04), 36, {"fstop": 3.2}),
        ("C06", 1, (0.52, -0.02, 1.00), ("ruby.eyes", 0.0, 0.0, -0.02), 46, {"fstop": 2.8})),

    # C07: Một cú máy bám sát phía sau hướng +y về cửa sổ lớn & sinh viên: đẩy đi, gõ nhẹ hông, xe tự lấy lại thẳng băng
    cam("hall_still",
        ("C07", 0, ("@tbike", 1.15, -2.55, 0.95), ("@tbike", -0.22, 0.4, 0.66), 27, {"fstop": 4.5}),
        ("C07", "still", ("@tbike", 1.05, -2.35, 0.90), ("@tbike", -0.18, 0.4, 0.62), 28, {"fstop": 4.5}),
        ("C07", 1, ("@tbike", 0.85, -2.30, 0.80), ("@tbike", 0.05, 0.6, 0.55), 28, {"fstop": 4.5})),

    # C08: Khoá cứng tay lái bằng dây cam · hai xe (đang chạy vs đứng yên) cùng ngã một nhịp lên nệm
    cam("hall_locked",
        ("C08", 0, ("@strap", -0.78, -0.68, 0.12), ("@strap", 0.0, 0.0, -0.02), 52, {"fstop": 3.2}),
        ("C08", "it", ("@strap", -0.62, -0.52, 0.08), ("@strap", 0.0, 0.0, -0.02), 56, {"fstop": 3.2})),
    cam("hall_locked",
        ("C08", "it", ("@pair", -0.20, -4.45, 1.45), ("@pair", -0.02, 0.10, 0.36), 30, {"fstop": 5.6}),
        ("C08", 1, ("@pair", -0.10, -4.25, 1.60), ("@pair", -0.22, -0.10, 0.10), 30, {"fstop": 5.0})),

    # C09: Ông nghiêng xe bằng yên, bánh trước tự quay sang bên nghiêng · cận khớp cổ lái
    cam("park_tilt",
        ("C09", 0, (-0.75, -3.45, 1.00), ("@head", -0.28, 0.25, 0.02), 29, {"fstop": 4.0}),
        ("C09", "in", (-0.60, -3.15, 1.00), ("@head", -0.26, 0.20, 0.0), 30, {"fstop": 3.8})),
    cam("park_tilt",
        ("C09", "in", (-0.70, -1.45, 1.62), ("@head", 0.0, -0.10, -0.20), 38, {"fstop": 3.2}),
        ("C09", 1, (-0.50, -1.35, 1.66), ("@head", 0.0, -0.10, -0.20), 40, {"fstop": 3.0})),

    # C10: Slow-motion xe nghiêng phải kèm quả cầu trọng tâm · từ trên cao thấy vệt lốp cong theo hướng ngã
    cam("park_lean",
        ("C10", 0, ("@bike", -0.35, -3.20, 0.34), ("@bike", -0.06, 0.10, 0.62), 34, {"fstop": 4.0}),
        ("C10", "turns", ("@bike", -0.45, -2.85, 0.36), ("@bike", -0.10, 0.10, 0.60), 36, {"fstop": 4.0})),
    cam("park_lean",
        ("C10", "turns", ("@bike", -0.95, 2.05, 3.10), ("@bike", -0.12, -0.05, 0.25), 28, {"fstop": 5.6}),
        ("C10", 1, ("@bike", -1.05, 1.90, 3.30), ("@bike", -0.15, -0.10, 0.25), 28, {"fstop": 5.6})),

    # C11 (>5.2s, cắt ở "swung"): phần đầu cam nặng thấp rơi trước phần sau xanh · cận khớp cổ lái bật sáng xoay sang trái
    cam("hall_front",
        ("C11", 0, ("@tbike", 1.75, -1.95, 0.68), ("@tbike", 0.0, -0.15, 0.42), 36, {"fstop": 4.0}),
        ("C11", "swung", ("@tbike", 1.48, -1.65, 0.56), ("@tbike", 0.04, -0.18, 0.38), 40, {"fstop": 3.5})),
    cam("hall_front",
        ("C11", "swung", ("@joint", 0.96, -0.88, 0.36), ("@joint", 0.0, 0.0, 0.0), 48, {"fstop": 3.2}),
        ("C11", 1, ("@joint", 0.80, -0.72, 0.30), ("@joint", 0.0, 0.0, -0.02), 52, {"fstop": 3.0})),

    # C12: Từ phía sau — quả cầu trọng tâm trên cao, hai lốp lăn cong sang phải chui lại dưới trọng tâm
    cam("park_under",
        ("C12", 0, ("@bike", -0.12, 3.15, 0.46), ("@bike", -0.10, -0.20, 0.62), 34, {"fstop": 4.5}),
        ("C12", "under", ("@bike", -0.28, 2.85, 0.48), ("@bike", -0.14, -0.20, 0.62), 36, {"fstop": 4.2})),
    cam("park_under",
        ("C12", "under", ("@bike", -0.85, 3.15, 2.65), ("@bike", -0.12, -0.25, 0.30), 30, {"fstop": 5.0}),
        ("C12", 1, ("@bike", -1.15, 2.75, 2.85), ("@bike", -0.10, -0.20, 0.30), 32, {"fstop": 5.0})),

    # C13: Ruby thăng bằng cây chổi ngược trên lòng bàn tay phải · góc cao qua chổi nhìn tay đuổi theo cán
    cam("park_broom",
        ("C13", 0, ("@ruby", -0.45, -3.55, 0.92), ("@ruby", 0.0, -0.15, 0.96), 28, {"fstop": 4.0}),
        ("C13", "up", ("@ruby", -0.28, -3.25, 0.96), ("@ruby", 0.0, -0.15, 0.98), 29, {"fstop": 4.0})),
    cam("park_broom",
        ("C13", "up", ("@palm", 0.62, -0.95, 1.55), ("@palm", 0.0, 0.0, 0.02), 34, {"fstop": 4.0}),
        ("C13", 1, ("@palm", 0.48, -0.78, 1.48), ("@palm", 0.0, 0.0, 0.04), 36, {"fstop": 4.0})),

    # C14 (>5.2s, cắt ở "to"): cận tay lái bẻ PHẢI nhẹ trước khi nghiêng trái · từ trên cao thấy vệt nước bẻ ngoặt phải rồi cong trái
    cam("town_counter",
        ("C14", 0, ("@bar", -1.18, -1.78, 0.56), ("@bar", 0.0, 0.0, -0.08), 36, {"fstop": 3.5}),
        ("C14", "to", ("@bar", -0.96, -1.52, 0.48), ("@bar", 0.0, 0.0, -0.08), 38, {"fstop": 3.2})),
    cam("town_counter",
        ("C14", "to", ("@turn_mid", 0.65, 4.60, 5.40), ("@turn_mid", 0.0, -0.35, 0.0), 26, {"fstop": 5.6}),
        ("C14", 1, ("@turn_mid", 0.90, 4.10, 5.80), ("@turn_mid", 0.35, -0.95, 0.0), 26, {"fstop": 5.6})),

    # C15: Ruby đạp xe — loạng choạng rồi nhấn ga nhẹ, đánh lái về phía ngã · ông tụt lại phía sau cười
    cam("park_ride",
        ("C15", 0, ("@ruby", -0.45, 2.05, 1.04), ("@ruby", -0.02, -0.35, 0.66), 34, {"fstop": 3.5}),
        ("C15", "and", ("@ruby", -0.25, 1.80, 0.98), ("@ruby", -0.04, -0.35, 0.64), 36, {"fstop": 3.5})),
    cam("park_ride",
        ("C15", "and", ("@ruby", -2.85, -0.85, 0.80), ("@ruby", 0.0, 0.02, 0.62), 31, {"fstop": 4.0}),
        ("C15", 1, ("@ruby", -2.75, -1.25, 0.82), ("@ruby", 0.0, 0.0, 0.62), 31, {"fstop": 4.0})),

    # C16: Cảnh cao thấy các vệt sóng đều trên lối công viên · hạ dần xuống ngang bánh cạnh Ruby nối về C01
    cam("park_loop",
        ("C16", 0, ("@ruby", -1.95, 3.45, 4.85), ("@ruby", 0.0, -0.75, 0.25), 28, {"fstop": 5.6}),
        ("C16", "catching", ("@ruby", -1.65, 2.85, 3.95), ("@ruby", 0.0, -0.55, 0.35), 28, {"fstop": 5.0})),
    cam("park_loop",
        ("C16", "catching", ("@ruby", -2.65, -0.65, 1.15), ("@ruby", 0.0, -0.15, 0.58), 32, {"fstop": 3.8}),
        ("C16", 1, ("@ruby", -2.35, -0.55, 0.42), ("@ruby", 0.0, -0.15, 0.56), 34, {"fstop": 3.5})),
]

COVERS = [("C02", 0.58, 1.0), ("C08", 0.72, 1.0), ("C14", 0.62, 1.0)]

FOLEY = [
    sound("C01", "bikes", "clothes", -14),
    sound("C01", "up", "whoosh", -14),
    sound("C02", "Push", "whoosh", -11),
    sound("C02", "steady", "ding", -18),
    sound("C03", "slow", "power_down", -14),
    sound("C03", "tips", "clank", -7),
    sound("C04", "models", "power_up", -15),
    sound("C04", "twelve", "ding", -12),
    sound("C05", "credit", "whoosh", -12),
    sound("C05", "spinning", "rush", -14),
    sound("C06", "spin", "power_up", -14),
    sound("C06", "cancel", "snap", -14),
    sound("C07", "bike", "whoosh", -13),
    sound("C07", "still", "clank", -14),
    sound("C07", "up", "cheer", -20),
    sound("C08", "Lock", "squeeze", -11),
    sound("C08", "falls", "whoosh", -13),
    sound("C08", "bike", "clank", -6),
    sound("C09", "steering", "clothes", -15),
    sound("C10", "leans", "whoosh", -16),
    sound("C10", "turns", "ding", -18),
    sound("C11", "faster", "power_down", -15),
    sound("C11", "swung", "snap", -12),
    sound("C12", "under", "ding", -14),
    sound("C12", "weight", "clothes", -14),
    rhythm(("C13", 0), ("C13", 1), "step_road", 0.52, -16),
    sound("C13", "broom", "whoosh", -15),
    sound("C14", "first", "snap", -15),
    sound("C14", "right", "rush", -14),
    rhythm(("C15", "speed"), ("C15", 1), "step_road", 0.42, -17),
    sound("C15", "wobble", "gasp", -16),
    sound("C15", "steer", "ding", -16),
    sound("C16", "catching", "whoosh", -15),
]

SOUNDS = {
    "park_hook": "park",
    "park_push": "park",
    "park_slow": "park",
    "hall_models": "atrium",
    "garage_wheel": "home",
    "hall_cancel": "atrium",
    "hall_still": "atrium",
    "hall_locked": "atrium",
    "park_tilt": "park",
    "park_lean": "park",
    "hall_front": "atrium",
    "park_under": "park",
    "park_broom": "park",
    "town_counter": "park",
    "park_ride": "park",
    "park_loop": "park",
}
