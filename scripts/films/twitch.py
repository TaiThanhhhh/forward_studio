"""Góc máy, bìa, tiếng động của `twitch` ("Why Do You Twitch as You Fall Asleep?"). Khung cuối (C15) khớp khung đầu (C01)."""
from scripts.films.kit import cam, rhythm, sound

TOP = ((0.5, -1.5, 3.0), (0, -0.1, 0), 26, {"fstop": 6})

CAMS = [
    # C01: từ trên nhìn xuống người ngủ -> sàn sụp -> ngang tầm, người rơi giữa giếng phòng ngủ
    cam("void", ("C01", 0, *TOP), ("C01", "but", (0.42, -1.25, 2.7), (0, -0.05, 0), 26, {"fstop": 6}), ("C01", "falling", (0.40, -1.1, 2.6), (0, -0.05, -0.2), 26, {"fstop": 6})),
    cam("void", ("C01", "falling", (1.75, 0.95, 0.60), (0.0, 0.05, 0.12), 26, {"fstop": 6, "roll": -4}), ("C01", 1, (1.60, 0.55, 0.85), (0.0, 0.10, 0.14), 26, {"fstop": 6, "roll": 4})),
    # C02: chân đá -> mắt mở trên giường
    cam("kick", ("C02", 0, (-0.35, -0.75, 2.05), (-1.42, 0.78, 0.50), 27, {"fstop": 6}), ("C02", "but", (-0.45, -0.62, 1.85), (-1.42, 0.76, 0.54), 27, {"fstop": 6})),
    cam("kick", ("C02", "but", (-0.35, 0.80, 1.42), ("noa.head", 0.02, -0.06, 0.02), 40, {"fstop": 3.5}), ("C02", 1, (-0.50, 0.95, 1.32), ("noa.head", 0.02, -0.04, 0.02), 40, {"fstop": 3.5})),
    # C03: mười cửa sổ -> sát hai ô vừa sáng
    cam("facade", ("C03", 0, (-1.4, -17.5, 7.0), (0, 0, 7.9), 40, {"fstop": 8}), ("C03", "people", (-0.7, -14.2, 7.6), (0, 0, 8.1), 40, {"fstop": 8}), chip=[0.5, 0.15]),
    cam("facade", ("C03", "people", (1.0, -4.6, 8.75), (1.35, 0.8, 7.75), 34, {"fstop": 6}), ("C03", 1, (1.15, -3.7, 8.6), (1.40, 0.8, 7.70), 34, {"fstop": 6})),
    # C04: phòng đo giấc ngủ -> kim quật trên giấy -> chân giật
    cam("lab", ("C04", 0, (-0.45, 0.35, 1.62), (1.42, 0.36, 0.84), 30, {"fstop": 4}), ("C04", "jerk", (-0.20, 0.42, 1.50), (1.42, 0.40, 0.84), 30, {"fstop": 4})),
    cam("lab", ("C04", "jerk", (0.30, -1.22, 1.32), (0.50, -0.66, 0.89), 40, {"fstop": 5}), ("C04", "nobody", (0.40, -1.10, 1.22), (0.50, -0.65, 0.89), 40, {"fstop": 5})),
    cam("lab", ("C04", "nobody", (0.35, -1.95, 1.35), (1.35, -0.45, 0.80), 34, {"fstop": 4}), ("C04", 1, (0.62, -1.75, 1.18), (1.38, -0.50, 0.80), 34, {"fstop": 4})),
    # C05: bó cơ buông lỏng
    cam("loose", ("C05", 0, (-0.55, -3.0, 0.45), (0.0, 0, 0.10), 40, {"fstop": 8}), ("C05", 1, (0.45, -2.6, 0.05), (0.05, 0, 0.0), 40, {"fstop": 8})),
    # C06: thân não -> mạng neuron
    cam("stem", ("C06", 0, (-1.0, -2.3, 0.35), (-0.05, 0, 0.02), 40, {"fstop": 8}), ("C06", "nerves", (-0.55, -1.75, 0.12), (0.02, 0, -0.02), 40, {"fstop": 8})),
    cam("net", ("C06", "nerves", (-0.45, -3.0, 0.45), (0, 0.2, 0.05), 36, {"fstop": 6}), ("C06", 1, (0.25, -2.7, 0.20), (0, 0.2, 0.0), 36, {"fstop": 6})),
    # C07: neuron bắn lệch
    cam("misfire", ("C07", 0, (0.55, -2.4, 0.35), (0.05, 0.1, 0.02), 38, {"fstop": 5}), ("C07", "misfire", (0.20, -1.85, 0.15), (0.0, 0.05, 0.0), 38, {"fstop": 5}), ("C07", 1, (-0.25, -2.5, 0.10), (0, 0.15, 0.0), 36, {"fstop": 6})),
    # C08: bám theo xung dọc cột sống -> chân đá
    cam("spine", ("C08", 0, (-2.1, 0.10, 0.75), (0, 0.02, 0.45), 40, {"fstop": 6}), ("C08", "shoots", (-2.1, 0.20, 0.60), (0, 0.02, 0.35), 40, {"fstop": 6}), ("C08", "and", (-2.0, 0.50, -0.30), (0, 0.02, -0.50), 40, {"fstop": 6})),
    cam("kick2", ("C08", "and", (-0.20, -1.05, 1.55), (-1.30, 0.55, 0.55), 30, {"fstop": 5}), ("C08", 1, (-0.35, -0.92, 1.38), (-1.30, 0.55, 0.60), 30, {"fstop": 5})),
    # C09: ngồi mép giường, dưới chân là vực
    cam("edge", ("C09", 0, (2.0, -1.55, 0.85), (0.70, -0.15, 0.55), 38, {"fstop": 4}), ("C09", "guess", (1.95, -1.40, 0.95), (0.72, -0.15, 0.50), 38, {"fstop": 4})),
    cam("edge", ("C09", "guess", (1.22, 0.92, 1.85), (1.33, -0.60, -4.5), 20, {"fstop": 9}), ("C09", 1, (1.28, 0.70, 2.05), (1.33, -0.55, -4.5), 20, {"fstop": 9})),
    # C10: đầu ngoẹo, cơ mềm -> rơi chậm
    cam("slowfall", ("C10", 0, (0.95, 0.05, 0.80), (0.05, 0.42, 0.12), 42, {"fstop": 3.5}), ("C10", "muscles", (0.80, 0.12, 0.70), (0.05, 0.44, 0.13), 42, {"fstop": 3.5})),
    cam("slowfall", ("C10", "muscles", (1.6, -1.95, 1.25), (0.0, -0.10, 0.05), 27, {"fstop": 6}), ("C10", "falling", (1.55, -1.75, 0.95), (0.05, -0.05, 0.10), 27, {"fstop": 6, "roll": -3})),
    cam("slowfall", ("C10", "falling", (1.10, -0.35, 0.80), ("noa.head", -0.05, -0.12, 0.02), 34, {"fstop": 4, "roll": 3}), ("C10", 1, (1.00, -0.15, 0.95), ("noa.head", -0.05, -0.10, 0.02), 34, {"fstop": 4, "roll": 6})),
    # C11: rừng đêm -> bàn tay trượt khỏi cành
    cam("branch", ("C11", 0, (-1.6, -5.2, 1.0), (0.1, 0, 0.25), 32, {"fstop": 6}), ("C11", "ancestors", (-1.35, -4.3, 0.85), (0.05, 0, 0.20), 32, {"fstop": 6})),
    cam("branch", ("C11", "ancestors", (-1.95, -1.75, 0.75), (-0.10, -0.15, 0.15), 34, {"fstop": 4}), ("C11", 1, (-1.55, -1.95, 0.35), (-0.05, -0.30, 0.0), 34, {"fstop": 4})),
    # C12: chộp cành -> lá rơi vào khoảng tối
    cam("snatch", ("C12", 0, (-1.6, -2.1, 0.10), (-0.20, -0.30, 0.15), 36, {"fstop": 4}), ("C12", "last", (-1.35, -1.75, 0.12), (-0.32, -0.35, 0.32), 36, {"fstop": 4})),
    cam("snatch", ("C12", "last", (-0.95, -1.05, 1.08), (-0.38, -0.42, 0.18), 40, {"fstop": 6}), ("C12", 1, (-0.93, -1.02, 1.26), (-0.36, -0.42, 0.06), 36, {"fstop": 6})),
    # C13: cà phê -> điện thoại -> giày ướt -> mệt lúc nửa đêm
    cam("kitchen", ("C13", 0, (0.92, -1.55, 1.18), (1.40, -0.98, 0.985), 48, {"fstop": 3.2}), ("C13", "stress", (0.98, -1.42, 1.12), (1.40, -0.98, 0.985), 48, {"fstop": 3.2})),
    cam("kitchen", ("C13", "stress", (2.25, -1.45, 1.62), ("noa.head", 0.12, 0, -0.06), 40, {"fstop": 3.5}), ("C13", "late", (2.10, -1.35, 1.60), ("noa.head", 0.12, 0, -0.06), 40, {"fstop": 3.5})),
    cam("kitchen", ("C13", "late", (0.85, -2.25, 0.42), (0.36, -1.45, 0.05), 42, {"fstop": 4}), ("C13", "lost", (0.75, -2.10, 0.36), (0.36, -1.45, 0.05), 42, {"fstop": 4})),
    cam("kitchen", ("C13", "lost", (2.05, -1.75, 1.72), ("noa.head", 0.05, 0.05, -0.10), 34, {"fstop": 4}), ("C13", 1, (1.90, -1.65, 1.70), ("noa.head", 0.05, 0.05, -0.08), 34, {"fstop": 4}), soft=20),
    # C14: thở chậm lại
    cam("calm", ("C14", 0, (0.05, -0.05, 1.45), (-1.28, 1.45, 0.66), 42, {"fstop": 4}), ("C14", "slow", (-0.10, 0.15, 1.30), (-1.28, 1.50, 0.66), 42, {"fstop": 4}), ("C14", 1, (-0.20, 0.30, 1.20), (-1.28, 1.55, 0.66), 42, {"fstop": 4})),
    # C15: tay nắm chặt ga -> về đúng góc khung đầu
    cam("catch", ("C15", 0, (0.98, -0.45, 0.80), (0.33, 0.25, 0.08), 46, {"fstop": 3.5}), ("C15", "catch", (0.85, -0.30, 0.78), (0.33, 0.28, 0.08), 46, {"fstop": 3.5})),
    cam("catch", ("C15", "catch", (0.35, -1.05, 2.45), (0, -0.05, 0), 26, {"fstop": 6}), ("C15", 1, *TOP)),
]

COVERS = [("C01", 0.51, 1.0), ("C03", 0.10, 1.0), ("C12", 0.29, 1.0)]
FOLEY = [
    sound("C01", 0, "breath_out", -14),
    sound("C01", "but", "snap", -8),
    sound("C01", "now", "rush", -7),
    sound("C01", "falling", "gasp", -8),
    sound("C02", "kicks", "clothes", -4),
    sound("C02", "but", "gasp", -9),
    sound("C03", "seven", "clothes", -14),
    sound("C03", "ten", "ding", -14),
    sound("C03", "people", "clothes", -11),
    sound("C04", "jerk", "squeeze", -9),
    sound("C04", "causes", "clothes", -9),
    sound("C05", "muscles", "breath_out", -11),
    sound("C06", "nerves", "power_down", -14),
    sound("C07", "some", "snap", -10),
    sound("C07", "misfire", "power_up", -12),
    sound("C08", "shoots", "whoosh", -8),
    sound("C08", "kick", "clothes", -4),
    sound("C09", "guess", "rush", -13),
    sound("C10", "loose", "breath_out", -11),
    sound("C10", "falling", "rush", -7),
    sound("C11", "slept", "squeeze", -13),
    sound("C12", "grab", "snap", -4),
    sound("C12", "last", "whoosh", -11),
    sound("C13", "late", "drip", -9),
    sound("C13", "lost", "breath_out", -10),
    rhythm(("C14", "let"), ("C14", 1), "heart", 0.95, -9),
    sound("C14", "slow", "breath_out", -9),
    sound("C15", "made", "squeeze", -9),
    sound("C15", "bed", "breath_out", -12),
]
SOUNDS = {"void": "home", "edge": "home", "slowfall": "home", "catch": "home", "kick": "home", "kick2": "home", "calm": "home", "kitchen": "home", "lab": "sportlab", "facade": "default",
          "loose": "body", "stem": "body", "net": "body", "misfire": "body", "spine": "body", "branch": "trail", "snatch": "trail"}
