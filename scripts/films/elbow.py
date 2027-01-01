"""Góc máy, bìa, tiếng động của `elbow` ("Why Does Hitting Your Funny Bone Hurt?"). Khung cuối C15 trùng khung đầu C01 (phim lặp)."""
from scripts.films.kit import cam, rhythm, sound

START = ((-0.44, -1.06, 0.98), (-0.225, -0.10, 0.92), 37, {"fstop": 5})

CAMS = [
    # C01: thấp ngang mặt bàn, cùi chỏ đập đúng góc gỗ -> tay co lên, năm ngón xoè cứng, mặt nhăn
    cam("kitchen", ("C01", 0, *START), ("C01", "but", (-0.34, -1.10, 1.00), (-0.20, -0.10, 1.00), 36, {"fstop": 5}), soft=4),
    cam("kitchen", ("C01", "but", (-0.12, -1.28, 1.16), (-0.13, -0.12, 1.12), 38, {"fstop": 5}), ("C01", 1, (-0.22, -1.06, 1.18), (-0.15, -0.14, 1.16), 38, {"fstop": 5})),
    # C02: sát ngón út giật, cùi chỏ mờ phía sau
    cam("kitchen", ("C02", 0, ("@little", -0.03, -0.26, 0.12), ("@little", 0.0, 0.0, -0.016), 58, {"fstop": 4}), ("C02", 1, ("@little", 0.02, -0.22, 0.09), ("@little", 0.0, 0.0, -0.012), 58, {"fstop": 4})),
    # C03: lao qua da vào trong khuỷu
    cam("dive", ("C03", 0, (0.10, -2.15, 0.22), (0, 0, 0.03), 40, {"fstop": 11}), ("C03", 1, (-0.14, -1.02, 0.18), ("@nerve", -0.02, 0, 0.02), 42, {"fstop": 11}), soft=6),
    # C04: lướt dọc dây thần kinh, thấy từng bó sợi và mạch nuôi
    cam("glide", ("C04", 0, ("@ride", -0.10, -0.62, 0.16), ("@ride", 0.02, 0, 0.0), 45, {"fstop": 11}), ("C04", 1, ("@ride", -0.04, -0.40, 0.08), ("@ride", 0, 0, -0.02), 46, {"fstop": 11})),
    # C05: từ cổ, qua nách -> cẳng tay, bàn tay
    cam("run", ("C05", 0, (2.05, -2.6, 5.05), (0.97, 0, 2.88), 36, {"fstop": 11}), ("C05", "your", (1.55, -2.8, 4.10), (0.79, 0, 2.32), 36, {"fstop": 11}), ("C05", "all", (0.88, -3.4, 1.15), (-0.18, 0, 0.05), 34, {"fstop": 11})),
    cam("run", ("C05", "all", ("@pulse", 1.25, -1.9, 0.75), ("@ahead", 0, 0, -0.1), 36, {"fstop": 11}), ("C05", "hand", ("@pulse", 0.55, -2.3, 0.35), ("@pulse", -0.12, 0, -0.10), 36, {"fstop": 11}), ("C05", 1, ("@pulse", 0.30, -2.1, 0.10), ("@pulse", -0.14, 0, 0.05), 36, {"fstop": 11})),
    # C06: khuỷu gập -> dây trượt căng quanh mấu xương
    cam("bend", ("C06", 0, (0.45, -1.85, 0.32), (0.04, 0, -0.10), 38, {"fstop": 11}), ("C06", "bends", (0.10, -1.22, 0.30), (0.0, 0, 0.17), 38, {"fstop": 11})),
    cam("bend", ("C06", "bends", (-0.62, -1.30, -0.10), ("@bump", 0.10, 0, -0.03), 44, {"fstop": 11}), ("C06", 1, (-0.42, -1.05, 0.10), ("@bump", 0.10, 0, 0.0), 46, {"fstop": 11})),
    # C07: mặt cắt: da mỏng, mỡ mỏng, rồi tới dây
    cam("slice", ("C07", 0, (0.50, -3.2, 1.20), (0, 0, 0.04), 44, {"fstop": 11}), ("C07", 1, (0.10, -1.8, 0.40), (0, 0, 0.02), 46, {"fstop": 11})),
    # C08: góc bàn ập xuống -> dây bẹp vào xương rồi bật lại
    cam("crush", ("C08", 0, (0.50, -4.0, 0.75), (0, 0, 0.32), 40, {"fstop": 11}), ("C08", "crush", (0.30, -3.3, 0.45), (0, 0, 0.15), 40, {"fstop": 11})),
    cam("crush", ("C08", "crush", (-0.42, -2.0, 0.24), ("@n", 0, 0, 0.12), 44, {"fstop": 11}), ("C08", 1, (0.02, -1.75, 0.12), ("@n", 0, 0, 0.12), 44, {"fstop": 11})),
    # C09: xung nhảy từ eo này sang eo khác -> chạy cùng nó về phía cổ
    cam("axon", ("C09", 0, ("@start", -0.95, -2.1, 0.75), ("@start", 0.02, 1.2, 0), 34, {"fstop": 11}), ("C09", "over", ("@start", -0.75, -1.2, 0.55), ("@start", 0.05, 2.0, 0.02), 34, {"fstop": 11})),
    cam("axon", ("C09", "over", ("@ride", -1.15, -1.15, 0.52), ("@ride", 0, 0.28, 0), 40, {"fstop": 11}), ("C09", 1, ("@ride", -1.50, -0.55, 0.52), ("@ride", 0, 0.15, 0), 42, {"fstop": 11}), chip=[0.5, 0.16]),
    # C10: cả bán cầu não -> dải cảm giác: vùng bàn tay sáng, vùng khuỷu bên cạnh gần như im
    cam("cortex", ("C10", 0, (3.6, -3.1, 4.2), (-0.45, -0.1, -0.15), 38, {"fstop": 11}), ("C10", "address", (3.0, -2.6, 3.5), (-0.10, 0, 0.05), 40, {"fstop": 11})),
    cam("cortex", ("C10", "address", ("@both", 1.15, -1.75, 1.75), ("@both", 0, 0, 0), 40, {"fstop": 11}), ("C10", 1, ("@both", 0.75, -1.35, 1.55), ("@both", 0.05, 0, 0), 42, {"fstop": 11})),
    # C11: đầu ngón út và các ngọn dây thần kinh -> ngón út thật, không một vết
    cam("tip", ("C11", 0, ("@tip", -0.35, -2.1, 0.10), ("@tip", 0.04, 0, -0.32), 42, {"fstop": 11}), ("C11", "so", ("@mid", 0.10, -3.2, 0.30), ("@mid", 0.12, 0, 0.10), 40, {"fstop": 11})),
    cam("kitchen", ("C11", "so", ("@pinky", 0.20, -0.62, 0.16), ("@pinky", 0.03, 0.05, 0.07), 38, {"fstop": 6}), ("C11", 1, ("@pinky", 0.13, -0.52, 0.10), ("@pinky", 0.02, 0.03, 0.05), 38, {"fstop": 6})),
    # C12: xoay bàn tay xem ngón áp út -> ranh giới chạy dọc giữa ngón
    cam("kitchen", ("C12", 0, ("@ring", 0.06, -0.50, 0.04), ("@ring", 0.015, 0, -0.045), 42, {"fstop": 6}), ("C12", "because", ("@ring", 0.02, -0.38, 0.02), ("@ring", 0.010, 0, -0.035), 44, {"fstop": 6})),
    cam("ring", ("C12", "because", ("@ring", 0.25, -4.1, 0.25), ("@ring", 0.0, 0, 0.0), 40, {"fstop": 11}), ("C12", 1, ("@ring", 0.0, -3.1, 0.15), ("@ring", 0.0, 0, 0.12), 40, {"fstop": 11})),
    # C13: ngủ gập tay dưới gối -> tỉnh dậy vẩy bàn tay tê
    cam("bed", ("C13", 0, (-1.98, 0.80, 1.52), (-1.46, 1.56, 0.58), 40, {"fstop": 6}), ("C13", "and", (-1.92, 0.90, 1.38), (-1.47, 1.58, 0.58), 42, {"fstop": 6})),
    cam("bed", ("C13", "and", (-0.66, 0.92, 1.60), (-1.44, 1.52, 0.72), 34, {"fstop": 6}), ("C13", 1, (-0.78, 0.84, 1.48), (-1.44, 1.50, 0.80), 34, {"fstop": 6})),
    # C14: bác sĩ gõ mặt trong cùi chỏ, ngón út giật -> cả hai người
    cam("clinic", ("C14", 0, (0.24, -1.02, 1.12), ("@elbow", 0.02, -0.05, 0.13), 38, {"fstop": 6}), ("C14", "get", (0.14, -0.92, 1.06), ("@elbow", 0.01, -0.05, 0.13), 38, {"fstop": 6})),
    cam("clinic", ("C14", "get", (-1.22, -1.12, 1.54), (-0.27, -0.12, 1.10), 40, {"fstop": 6}), ("C14", 1, (-1.12, -1.06, 1.52), (-0.25, -0.12, 1.13), 42, {"fstop": 6})),
    # C15: vẩy tay, vỗ nhẹ góc bàn -> trở về đúng khung mở đầu
    cam("kitchen", ("C15", 0, (0.12, -1.42, 1.22), (-0.14, -0.10, 1.10), 38, {"fstop": 5}), ("C15", "and", (0.02, -1.30, 1.18), (-0.16, -0.10, 1.08), 38, {"fstop": 5})),
    cam("kitchen", ("C15", "and", (-0.70, -1.12, 1.10), (-0.32, -0.14, 0.86), 38, {"fstop": 5}), ("C15", 1, *START), soft=8),
]

COVERS = [("C04", 0.7, 1.0), ("C02", 0.6, 1.0), ("C09", 0.75, 1.0)]
FOLEY = [
    sound("C01", "hit", "thud", -5),
    sound("C01", "your", "clank", -13),
    sound("C01", "elbow", "gasp", -13),
    sound("C01", "screams", "shiver", -17),
    sound("C02", "finger", "shiver", -18),
    sound("C02", "touched", "shiver", -20),
    sound("C03", 0, "whoosh", -10),
    sound("C03", "hit", "squeeze", -16),
    sound("C04", 0, "rush", -20),
    sound("C05", "neck", "whoosh", -14),
    sound("C05", "all", "rush", -14),
    sound("C06", "bends", "squeeze", -11),
    sound("C07", "nothing", "squeeze", -19),
    sound("C08", "bump", "thud", -7),
    sound("C08", "crush", "squeeze", -9),
    sound("C08", "bone", "splash", -20),
    rhythm(("C09", "signal"), ("C09", 1), "snap", 0.14, -21),
    sound("C09", "over", "whoosh", -13),
    sound("C10", "address", "power_up", -15),
    sound("C11", "little", "heart", -18),
    sound("C12", "your", "clothes", -19),
    sound("C13", "sleep", "breath_out", -15),
    sound("C13", "wake", "clothes", -14),
    rhythm(("C13", "to"), ("C13", 1), "shiver", 0.45, -19),
    sound("C14", "coming", "clothes", -20),
    sound("C15", "shake", "clothes", -13),
    sound("C15", "forgive", "thud", -19),
]
SOUNDS = {"kitchen": "home", "bed": "home", "clinic": "default", "dive": "body", "glide": "body", "run": "body", "bend": "body", "slice": "body", "crush": "body", "axon": "circuit", "cortex": "circuit", "tip": "body", "ring": "body"}
