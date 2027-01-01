"""Góc máy, bìa, tiếng động của `mosquito` ("Why Do Mosquito Bites Itch? You're the Mosquito") — phim đầu của loạt "Hành tinh Bạn".

Sân khấu mặt da và dưới da đo bằng mm hoặc đơn vị riêng; mốc "@..." do sân khấu tự tính nên máy bám đúng mặt đất cong."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: bay thấp trên một hành tinh lạ -> giật lùi ra: là cánh tay người
    cam("fly", ("C01", 0, ("@fly", 0, 0, 0), ("@ahead", 0, 0, 0), 19, {"fstop": 6}), ("C01", "it's", ("@fly", 0, 0, 0.3), ("@ahead", 0, 0, -0.4), 19, {"fstop": 6})),
    cam("reveal", ("C01", "it's", ("@arm", -0.03, -0.10, 0.05), ("@arm", 0, 0, 0), 24, {"fstop": 4}), ("C01", "arm", ("@arm", -0.17, -0.44, 0.19), ("@arm", 0.03, 0.02, 0.04), 26, {"fstop": 5}), ("C01", 1, ("@arm", -0.62, -1.50, 0.46), ("@arm", 0.16, 0.08, 0.22), 30, {"fstop": 5}), soft=14),
    # C02: mắt muỗi lao về phía cánh tay
    cam("approach", ("C02", 0, ("@arm", -0.75, -2.10, 0.95), ("@arm", 0.10, 0.1, 0.22), 21, {"fstop": 220, "roll": 9}), ("C02", "mosquito", ("@arm", -0.20, -1.35, 0.62), ("@arm", 0.06, 0.05, 0.12), 21, {"fstop": 220, "roll": -8}), ("C02", 1, ("@arm", -0.06, -0.22, 0.12), ("@arm", 0, 0, 0), 21, {"fstop": 160, "roll": 4})),
    # C03: hạ cánh giữa rừng lông
    cam("land", ("C03", 0, ("@eye", 0, 0, 0), ("@spot", 0, 0, 1.2), 19, {"fstop": 6, "roll": 6}), ("C03", "your", ("@eye", 0, 0, 0), ("@spot", 0, 0, 0.6), 19, {"fstop": 6, "roll": -2}), ("C03", 1, ("@eye", 0, 0.5, -0.15), ("@spot", 0, 0, 0), 20, {"fstop": 6})),
    # C04: mắt nhiệt
    cam("heat", ("C04", 0, ("@arm", -1.15, -2.55, 0.75), ("@arm", 0.15, 0.1, 0.30), 26, {"fstop": 8, "roll": 6}), ("C04", "from", ("@arm", -0.45, -1.20, 0.45), ("@arm", 0.12, 0.1, 0.22), 26, {"fstop": 8})),
    cam("heat", ("C04", "from", ("@arm", -0.42, -0.60, 0.26), ("@arm", 0, 0, 0.02), 26, {"fstop": 8}), ("C04", 1, ("@arm", -0.16, -0.26, 0.14), ("@arm", 0, 0, 0), 26, {"fstop": 8, "roll": -4}), chip=[0.5, 0.16]),
    # C05: một vòi hoá sáu kim
    cam("mouth", ("C05", 0, ("@tips", -0.34, -0.95, 0.20), ("@tips", 0, 0.02, 0.16), 42, {"fstop": 3}), ("C05", "it's", ("@tips", -0.10, -0.82, 0.08), ("@tips", 0, 0, 0.08), 44, {"fstop": 3.5})),
    cam("mouth", ("C05", "it's", ("@tips", 0.30, -0.62, -0.06), ("@tips", 0, 0, 0.05), 40, {"fstop": 4}), ("C05", 1, ("@tips", 0.05, -0.66, 0.0), ("@tips", 0, 0, 0.05), 42, {"fstop": 4}), chip=[0.5, 0.16]),
    # C06: hai lưỡi có răng, cưa qua da
    cam("saw", ("C06", 0, ("@teeth", 0.13, -0.30, 0.04), ("@teeth", 0, 0, 0), 60, {"fstop": 5}), ("C06", "and", ("@teeth", 0.05, -0.25, 0.01), ("@teeth", 0, 0, -0.01), 64, {"fstop": 5})),
    cam("saw", ("C06", "and", ("@cut", -0.30, -0.52, 0.22), ("@cut", 0, 0, 0.07), 46, {"fstop": 4}), ("C06", 1, ("@cut", -0.10, -0.42, 0.16), ("@cut", 0, 0, 0.03), 50, {"fstop": 4})),
    # C07: mũi kim dò tìm sông máu
    cam("hunt", ("C07", 0, (0.5, -3.6, 1.9), (0.0, 0.2, 0.9), 26, {"fstop": 3}), ("C07", "feeling", (-1.1, -2.9, 0.5), ("@tip", 0.3, 0, 0.1), 27, {"fstop": 3}), soft=14),
    cam("hunt", ("C07", "feeling", (-1.35, -2.0, 0.35), ("@tip", 0, 0, 0), 28, {"fstop": 2.8}), ("C07", "river", (0.1, -2.4, -0.7), ("@tip", 0, 0, -0.35), 27, {"fstop": 3}), ("C07", 1, (0.75, -2.0, -1.35), ("@river", 0, 0, 0.1), 27, {"fstop": 3}), soft=14),
    # C08: máu dồn cục, rồi nước bọt làm tan
    cam("stream", ("C08", 0, (-0.35, -2.3, -0.30), ("@mouth", 0, 0.2, 0.1), 24, {"fstop": 3.5}), ("C08", "so", (0.02, -1.35, -0.30), ("@mouth", 0, 0, 0.05), 25, {"fstop": 3.5})),
    cam("stream", ("C08", "so", (0.38, -0.80, 0.02), ("@mouth", 0.10, 0, 0.10), 27, {"fstop": 3.5}), ("C08", 1, (0.18, -1.05, -0.08), ("@mouth", 0.05, 0.3, -0.05), 25, {"fstop": 3.5})),
    # C09: hút, rồi nhìn từ ngoài thấy bụng phồng đỏ
    cam("stream", ("C09", 0, (-0.30, -1.15, -0.36), ("@mouth", 0, 0, 0.05), 24, {"fstop": 4}), ("C09", "till", (-0.20, -0.62, -0.34), ("@mouth", 0, 0, 0.22), 24, {"fstop": 4})),
    cam("bug_drink", ("C09", "till", ("@bug", 8.6, -3.8, 1.0), ("@bug", 0, -0.9, 0.0), 40, {"fstop": 5}), ("C09", 1, ("@bug", 6.6, -5.0, 1.4), ("@bug", 0, -1.0, 0.0), 42, {"fstop": 5}), chip=[0.5, 0.16]),
    # C10: bay đi
    cam("takeoff", ("C10", 0, ("@eye", 0, 0, 0), ("@spot", 0, 0, 0.2), 19, {"fstop": 6}), ("C10", "they", ("@eye", 0, 0, 0), ("@spot", 0, 0, 0), 19, {"fstop": 6, "roll": 5})),
    cam("bug_off", ("C10", "they", ("@bug", 6.6, -4.6, -0.6), ("@bug", 0, 0, 0.1), 36, {"fstop": 5}), ("C10", 1, ("@bug", 6.0, -5.6, -1.6), ("@bug", 0, 0, 0.2), 34, {"fstop": 5})),
    # C11: trời tối sầm
    cam("slap", ("C11", 0, ("@arm", -0.055, -0.05, 0.012), ("@palm", 0, 0, 0.05), 20, {"fstop": 8}), ("C11", "dark", ("@arm", -0.045, -0.03, 0.010), ("@palm", 0, 0, 0.0), 20, {"fstop": 8}), ("C11", 1, ("@arm", -0.040, -0.02, 0.008), ("@arm", 0, 0, 0.30), 20, {"fstop": 8})),
    # C12: trống trơn, rồi chui theo lỗ kim xuống vũng nước bọt
    cam("gone", ("C12", 0, ("@eye", 0, 0, 0), ("@hole", 0, 0, 0.2), 24, {"fstop": 6}), ("C12", "but", ("@eye", 0, 0, 0), ("@hole", 0, 0, 0), 24, {"fstop": 6})),
    cam("pool", ("C12", "but", (0.05, -0.9, 2.4), ("@pool", 0, -0.4, 0.4), 24, {"fstop": 3}), ("C12", "still", (0.3, -1.6, 0.3), ("@pool", 0, 0, 0), 26, {"fstop": 3}), ("C12", 1, (-0.25, -1.75, -0.55), ("@pool", 0, 0, 0), 28, {"fstop": 3})),
    # C13: tế bào vây lại, histamine bắn tung
    cam("cells", ("C13", 0, (-1.5, -3.2, 0.9), ("@core", 0, 0, 0), 27, {"fstop": 3}), ("C13", "and", (-0.6, -2.5, 0.45), ("@core", 0, 0, 0), 30, {"fstop": 3})),
    cam("cells", ("C13", "and", (0.9, -1.5, -0.35), ("@core", 0, 0, 0), 28, {"fstop": 3}), ("C13", 1, (1.3, -3.3, -0.1), ("@core", 0, 0, 0.05), 25, {"fstop": 3})),
    # C14: quả núi mọc lên
    cam("hill", ("C14", 0, ("@top", -4.6, -14.5, 2.2), ("@top", 0, 0, -0.5), 28, {"fstop": 8}), ("C14", "and", ("@top", -2.2, -15.5, 1.2), ("@top", 0, 0, -0.8), 28, {"fstop": 8}), ("C14", 1, ("@top", 0.6, -13.2, 2.6), ("@top", 0, 0, -0.7), 30, {"fstop": 8})),
    # C15: cỡ người, gãi
    cam("scratch", ("C15", 0, ("@arm", -0.22, -0.52, 0.20), ("@arm", 0.02, 0, 0.02), 40, {"fstop": 3.5}), ("C15", "it", ("@arm", -0.34, -0.70, 0.26), ("@arm", 0.05, 0, 0.08), 38, {"fstop": 3.5, "nth": 2})),
    cam("scratch", ("C15", "it", ("@arm", -0.62, -1.25, 0.52), ("kai.eyes", 0.02, 0, -0.18), 36, {"fstop": 3.5, "nth": 2}), ("C15", 1, ("@arm", -0.50, -1.02, 0.54), ("kai.eyes", 0.02, 0, -0.16), 38, {"fstop": 3.5})),
    # C16: lại là hành tinh; khung cuối trùng khung đầu
    cam("fly", ("C16", 0, ("@fly", 0, 0, 0), ("@ahead", 0, 0, -1.0), 19, {"fstop": 6, "roll": 5}), ("C16", 1, ("@fly", 0, 0, 0), ("@ahead", 0, 0, 0), 19, {"fstop": 6})),
]

COVERS = [("C09", 0.93, 1.0), ("C05", 0.93, 1.0), ("C11", 0.55, 1.0)]

FOLEY = [
    sound("C01", 0, "rush", -14),
    sound("C01", "it's", "whoosh", -9),
    sound("C02", 0, "whoosh", -13),
    sound("C03", "your", "clothes", -15),
    sound("C04", "heat", "power_up", -13),
    rhythm(("C04", "from"), ("C04", 1), "heart", 0.8, -15),
    sound("C05", "six", "snap", -13),
    rhythm(("C06", "and"), ("C06", 1), "clothes", 0.34, -15),
    sound("C07", "bends", "squeeze", -14),
    sound("C07", "blood", "drip", -9),
    rhythm(("C08", 0), ("C08", 1), "heart", 0.7, -15),
    sound("C08", "clots", "squeeze", -12),
    sound("C08", "spit", "drip", -8),
    sound("C09", "drink", "rush", -11),
    sound("C10", "off", "whoosh", -14),
    sound("C11", "sky", "whoosh", -9),
    sound("C11", 0.86, "clank", -20),
    sound("C12", "but", "rush", -13),
    sound("C13", "attacks", "squeeze", -13),
    sound("C13", "lets", "drip", -9),
    sound("C14", "swells", "squeeze", -9),
    rhythm(("C15", 0), ("C15", 1), "clothes", 0.22, -14),
    sound("C16", 0, "rush", -14),
]

SOUNDS = {"fly": "trail", "reveal": "park", "approach": "park", "land": "trail", "heat": "body", "mouth": "trail", "saw": "trail", "hunt": "body", "stream": "body", "bug_drink": "trail", "takeoff": "trail", "bug_off": "trail", "slap": "park", "gone": "trail", "pool": "body", "cells": "body", "hill": "trail", "scratch": "park"}
