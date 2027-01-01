"""Góc máy, bìa, tiếng động của `mouse` ("Could a Mouse Survive Any Fall?"). Nhà sinh học (Haldane) là người thật: chỉ thấy sau vai và bàn tay."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: giữa giếng mỏ, máy từ trên cao (lòng giếng tối hun hút bên dưới) lượn xuống ngang mặt chuột
    cam("shaft", ("C01", 0, (0.095, -0.135, 0.140), (0, -0.002, 0.0), 28, {"fstop": 11}), ("C01", "dont", (0.070, -0.160, 0.095), (0, -0.004, 0.008), 31, {"fstop": 11}), ("C01", 1, (0.045, -0.170, 0.045), ("@face", 0, 0.012, -0.002), 37, {"fstop": 11})),
    # C02: rơi cùng nó, nhìn xuống đáy giếng có ngọn đèn đang ập tới -> sát đất: chạm, nảy, rũ bụi, bỏ đi
    cam("landing", ("C02", 0, ("@mouse", 0.09, -0.12, 0.20), ("@mouse", -0.01, 0.02, 0.0), 25, {"fstop": 11}), ("C02", "feet", ("@mouse", 0.13, -0.13, 0.15), ("@mouse", -0.01, 0.02, 0.0), 26, {"fstop": 11}), chip=[0.5, 0.16]),
    cam("landing", ("C02", "feet", (0.17, -0.27, 0.075), ("@trail", 0, 0, 0.0), 34, {"fstop": 9}), ("C02", "itll", (0.12, -0.25, 0.052), ("@trail", 0, 0, 0.002), 36, {"fstop": 9}), ("C02", 1, (0.17, -0.30, 0.050), ("@trail", 0, 0, 0.0), 34, {"fstop": 9})),
    # C03: qua vai nhà sinh học -> trang giấy, bút đỏ gạch chéo hình người
    cam("desk", ("C03", 0, (0.52, 1.22, 1.50), (1.02, 0.02, 0.86), 30, {"fstop": 5}), ("C03", "wrote", (0.62, 1.12, 1.48), (1.02, 0.0, 0.84), 32, {"fstop": 5})),
    cam("desk", ("C03", "wrote", (1.02, 0.21, 1.20), (0.995, -0.07, 0.78), 32, {"fstop": 8}), ("C03", 1, (0.985, 0.13, 1.09), (0.965, -0.055, 0.78), 34, {"fstop": 8})),
    # C04: từ trên lưng nhìn xuống đất -> từ dưới nhìn lên, dòng khí dồn vào người
    cam("jump", ("C04", 0, (1.15, 1.55, 1.75), (0.0, -0.15, -0.10), 27, {"fstop": 9}), ("C04", "until", (0.75, 1.30, 1.95), (0.0, -0.15, -0.10), 27, {"fstop": 9})),
    cam("jump", ("C04", "until", (1.55, -2.10, -0.75), (0, -0.15, -0.02), 27, {"fstop": 9}), ("C04", 1, (0.95, -2.45, -0.45), (0, -0.20, 0.02), 29, {"fstop": 9})),
    # C05: mặt trong gió -> đồng hồ dừng ở 120
    cam("terminal", ("C05", 0, (0.42, -1.55, -0.12), (0.0, -0.55, 0.0), 36, {"fstop": 6}), ("C05", "hundred", (0.36, -1.40, -0.10), (0.02, -0.50, -0.02), 36, {"fstop": 6})),
    cam("terminal", ("C05", "hundred", ("@eye", 0, 0, 0), ("@dial", 0, 0, 0), 38, {"fstop": 7}), ("C05", 1, ("@near", 0, 0, 0), ("@dial", 0, 0, 0), 30, {"fstop": 7}), chip=[0.5, 0.15]),
    # C06: bên dưới con sóc xoè người -> nằm trong lá khô chờ nó đáp
    cam("leap", ("C06", 0, ("@sq", 0.46, -0.50, 0.10), ("@sq", 0, 0.05, 0.02), 29, {"fstop": 9}), ("C06", 0.625, ("@sq", 0.30, -0.62, 0.05), ("@sq", 0, 0.05, 0.02), 31, {"fstop": 8}), chip=[0.5, 0.16]),
    cam("leap", ("C06", 0.625, (0.62, -1.72, 0.15), ("@chase", 0, 0, 0.20), 40, {"fstop": 7}), ("C06", "to", (0.58, -1.70, 0.15), ("@chase", 0, 0, 0.02), 42, {"fstop": 7}), ("C06", 1, (0.62, -2.30, 0.17), ("@chase", 0.13, 0, 0.0), 38, {"fstop": 7}), chip=[0.5, 0.16]),
    # C07: người thật co lại trên bàn thợ cạnh thước đứng
    cam("bench", ("C07", 0, (0.85, -4.05, 0.62), (0.05, 0.1, 0.62), 25, {"fstop": 8}), ("C07", "to", (0.60, -3.50, 0.42), (0.08, 0.1, 0.48), 26, {"fstop": 8, "nth": 2})),
    cam("bench", ("C07", "to", (0.36, -0.84, 0.17), (0.12, 0.03, 0.12), 33, {"fstop": 8, "nth": 2}), ("C07", 1, (0.24, -0.76, 0.12), (0.085, 0.02, 0.105), 35, {"fstop": 8})),
    # C08: một ô vải -> cả tấm 100 ô
    cam("cloth", ("C08", 0, (0.02, -1.08, 0.18), (-0.20, -0.45, 0.06), 38, {"fstop": 8}), ("C08", "times", (-0.04, -1.02, 0.26), (-0.22, -0.45, 0.05), 38, {"fstop": 8}), chip=[0.5, 0.15]),
    cam("cloth", ("C08", "times", (0.10, -1.30, 1.10), (-0.05, -0.08, 0), 25, {"fstop": 9}), ("C08", 1, (0.06, -1.32, 1.52), (0, 0.0, 0), 26, {"fstop": 9}), chip=[0.5, 0.15]),
    # C09: một người tí hon không nhấc nổi cân -> một nghìn người thì cân bằng
    cam("scales", ("C09", 0, (3.25, -1.95, 2.95), (0.70, 0, 1.75), 25, {"fstop": 11}), ("C09", "thousand", (3.35, -2.05, 2.75), (0.62, 0, 1.62), 25, {"fstop": 11})),
    cam("scales_full", ("C09", "thousand", (3.55, -2.20, 2.45), (0.50, 0, 1.45), 24, {"fstop": 11}), ("C09", 1, (3.80, -2.90, 2.60), (0.25, 0, 1.55), 24, {"fstop": 11}), chip=[0.5, 0.15]),
    # C10: người lớn chìm, người bé nổi lên -> sát người bé
    cam("tunnel", ("C10", 0, (0.44, -2.06, 0.02), (-0.07, 0.1, -0.22), 22, {"fstop": 9}), ("C10", "has", (0.32, -2.02, -0.05), (-0.05, 0.1, -0.25), 22, {"fstop": 9})),
    cam("tunnel", ("C10", "has", ("@tiny", 0.16, -0.46, -0.12), ("@tiny", 0.0, 0, 0.0), 38, {"fstop": 9}), ("C10", 1, ("@tiny", 0.05, -0.42, -0.02), ("@tiny", 0.0, 0, 0.0), 38, {"fstop": 9})),
    # C11: khí tối rẽ quanh con chuột như một chiếc dù
    cam("drift", ("C11", 0, (0.17, -0.30, 0.02), (0, 0, 0.030), 36, {"fstop": 9}), ("C11", 1, (0.05, -0.34, -0.03), (0, 0, 0.026), 41, {"fstop": 9})),
    # C12: bàn tay ấn thử đất mềm -> chuột tới ngửi ngón tay rồi quay đi
    cam("soil", ("C12", 0, (0.44, -0.52, 0.27), (0.0, 0.0, 0.08), 32, {"fstop": 7}), ("C12", "so", (0.26, -0.50, 0.14), (0.02, -0.01, 0.03), 34, {"fstop": 7})),
    cam("soil", ("C12", "so", (0.40, -0.42, 0.085), (0.14, 0.0, 0.03), 32, {"fstop": 8}), ("C12", 1, (0.30, -0.42, 0.060), (0.175, -0.01, 0.022), 34, {"fstop": 8})),
    # C13: mép bồn tắm, mặt nước như gương
    cam("rim", ("C13", 0, (0.34, -0.42, 0.78), (0.0, 0.26, 0.59), 34, {"fstop": 8}), ("C13", "tiny", (0.24, -0.14, 0.70), (0.0, 0.20, 0.61), 38, {"fstop": 8})),
    cam("rim", ("C13", "tiny", (-0.16, 0.60, 0.566), (0.0, 0.200, 0.578), 54, {"fstop": 10}), ("C13", 1, (-0.09, 0.61, 0.556), (0.0, 0.205, 0.573), 56, {"fstop": 10})),
    # C14: chân ướt bước ra -> chậu nước trên cân lên đúng 1 pound
    cam("stepout", ("C14", 0, (0.95, -2.05, 0.42), (0.10, -0.05, 0.38), 28, {"fstop": 6}), ("C14", "carry", (0.55, -1.95, 0.40), (-0.05, -0.15, 0.36), 28, {"fstop": 6})),
    cam("stepout", ("C14", "carry", (-0.72, -1.55, 0.92), (-0.39, -0.52, 0.76), 36, {"fstop": 8}), ("C14", 1, (-0.50, -1.42, 0.80), (-0.40, -0.52, 0.73), 36, {"fstop": 8}), chip=[0.33, 0.44]),
    # C15: chuột ướt sũng lê đi
    cam("wet", ("C15", 0, (0.02, -0.68, 0.050), ("@mouse", 0, 0, 0.0), 42, {"fstop": 9}), ("C15", 1, (-0.17, -0.70, 0.045), ("@mouse", 0, 0, 0.0), 42, {"fstop": 9}), soft=16),
    # C16: ruồi dính trong cốc nước
    cam("glass", ("C16", 0, (-10, -58, 31), (8.6, -13, 0), 56, {"fstop": 10}), ("C16", "has", (-2, -50, 23), (9.4, -13, 0.6), 62, {"fstop": 10})),
    cam("glass", ("C16", "has", (27, -27, 13), (10, -12.5, 0.4), 50, {"fstop": 11}), ("C16", 1, (22, -31, 11), (9.6, -12.8, 0.6), 50, {"fstop": 11})),
    # C17: siêu cận, mặt nước bị kéo cong theo bàn chân ruồi
    cam("ankle", ("C17", 0, (9.5, -13.5, 4.6), (0.9, -2.6, 1.2), 44, {"fstop": 11}), ("C17", "surface", (6.8, -11.6, 2.2), (1.7, -3.5, 0.75), 50, {"fstop": 11}), ("C17", 1, (4.6, -11.8, 1.7), (1.8, -3.6, 0.65), 54, {"fstop": 11})),
    # C18: con ngựa lùi khỏi vực -> con ruồi lùi khỏi giọt sương
    cam("cliff", ("C18", 0, (4.3, -2.6, 1.25), (0.0, -0.45, 0.95), 26, {"fstop": 9}), ("C18", "small", (4.0, -3.1, 1.35), (0.0, -0.05, 1.00), 26, {"fstop": 9})),
    cam("dew", ("C18", "small", (13, -19, 4.6), (0.9, -0.6, 1.5), 42, {"fstop": 11}), ("C18", 1, (9.5, -21, 3.8), (1.0, 1.6, 1.6), 40, {"fstop": 11})),
    # C19: từ trong hầm nhìn ra trời sau mưa
    cam("mouth", ("C19", 0, (0.17, 0.40, 0.075), ("@mouse", 0, -0.02, 0.012), 30, {"fstop": 7}), ("C19", 1, (0.05, 0.12, 0.085), ("@mouse", 0, -0.03, 0.025), 29, {"fstop": 8})),
]

COVERS = [("C01", 0.55, 1.0), ("C02", 0.85, 1.0), ("C16", 0.62, 1.0)]
FOLEY = [
    sound("C01", 0, "rush", -11),
    sound("C01", "but", "whoosh", -15),
    sound("C02", 0, "rush", -14),
    sound("C02", "deep", "thud", -7),
    sound("C02", "itll", "shiver", -14),
    rhythm(("C02", "walk"), ("C02", 1), "step_snow", 0.13, -24),
    sound("C03", "wrote", "clothes", -16),
    sound("C03", "said", "squeeze", -20),
    sound("C03", "wouldnt", "squeeze", -20),
    sound("C04", 0, "rush", -11),
    sound("C04", "until", "whoosh", -10),
    sound("C05", 0, "clothes", -13),
    sound("C05", "hundred", "ding", -15),
    sound("C06", 0, "whoosh", -10),
    sound("C06", "to", "step_snow", -7),
    rhythm(("C06", "forty"), ("C06", 1), "step_snow", 0.20, -13),
    sound("C07", "shrink", "power_down", -11),
    sound("C08", "times", "clothes", -11),
    sound("C09", 0, "clank", -14),
    sound("C09", "thousand", "clank", -8),
    sound("C10", 0, "rush", -12),
    sound("C10", "has", "whoosh", -13),
    sound("C11", 0, "rush", -15),
    sound("C12", "ground", "step_snow", -13),
    sound("C12", "soft", "squeeze", -15),
    sound("C12", "test", "step_snow", -18),
    sound("C13", 0, "drip", -10),
    sound("C13", "comes", "drip", -12),
    sound("C14", 0, "splash", -10),
    rhythm(("C14", "of"), ("C14", "carry"), "step_wet", 0.50, -11),
    rhythm(("C14", "carry"), ("C14", 1), "drip", 0.37, -13),
    rhythm(("C15", 0), ("C15", 1), "step_wet", 0.26, -20),
    sound("C15", "own", "drip", -13),
    rhythm(("C16", "a", 1), ("C16", 1), "drip", 0.75, -17),
    sound("C16", "lift", "squeeze", -14),
    sound("C17", "surface", "squeeze", -11),
    sound("C17", "weight", "drip", -10),
    sound("C18", "big", "step_road", -10),
    rhythm(("C18", "fear"), ("C18", "and"), "step_road", 0.42, -11),
    sound("C18", "puddle", "drip", -9),
    sound("C19", "shakes", "shiver", -11),
    rhythm(("C19", "walks"), ("C19", 1), "step_wet", 0.13, -23),
]
SOUNDS = {"shaft": "lift_shaft", "landing": "lift_shaft", "drift": "lift_shaft", "soil": "lift_shaft", "desk": "museum", "jump": "skyfall", "terminal": "skyfall", "leap": "trail", "bench": "home", "cloth": "home", "scales": "atrium", "scales_full": "atrium",
          "tunnel": "tunnel", "rim": "home", "stepout": "home", "wet": "home", "glass": "home", "ankle": "body", "cliff": "trail", "dew": "trail", "mouth": "park"}
