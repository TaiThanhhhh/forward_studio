"""Góc máy, bìa, tiếng động của `penguin` ("Why Should You Walk Like a Penguin on Ice?"). Khung cuối (C14) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, rhythm, sound

REAL = {}
OPEN = ((1.00, -3.30, 0.45), ("@her", 0, 0, -0.10), 34, {"fstop": 5})
LAND = (("@land", 0.42, -0.62, 0.20), ("@land", 0.0, -0.18, 0.05), 38, {"fstop": 6})

CAMS = [
    # C01: cô gái sải bước -> gót chạm băng -> cả người bay lên
    cam("slip_open", ("C01", 0, *OPEN), ("C01", "but", (0.86, -2.85, 0.40), ("@her", 0, 0, -0.16), 34, {"fstop": 5}), soft=10),
    cam("slip_open", ("C01", "but", ("@land", 0.58, -0.98, 0.16), ("@land", 0.02, -0.14, 0.08), 34, {"fstop": 5}), ("C01", "is", ("@land", 0.54, -1.06, 0.18), ("@land", 0.02, -0.18, 0.14), 34, {"fstop": 5})),
    cam("slip_open", ("C01", "is", (1.05, -3.05, 0.42), ("@her", 0, 0, -0.05), 34, {"fstop": 5}), ("C01", 1, (0.80, -2.70, 0.36), ("@her", 0, 0, 0.0), 34, {"fstop": 5}), soft=8),
    # C02: sát mặt băng sau quả cam, chim đi vào -> ngước lên con chim đứng thẳng
    cam("stroll", ("C02", 0, (0.35, -2.05, 0.12), (0.35, 0.2, 0.30), 32, {"fstop": 4}), ("C02", "standing", (0.10, -1.95, 0.16), ("@bird", 0.10, 0.10, 0.0), 32, {"fstop": 4})),
    cam("stroll", ("C02", "standing", ("@bird", -0.50, -0.95, -0.20), ("@bird", 0.02, 0, 0.06), 34, {"fstop": 4}), ("C02", 1, ("@bird", -0.40, -0.90, -0.16), ("@bird", 0.02, 0, 0.08), 34, {"fstop": 4}), soft=14),
    # C03: cả đàn hàng một đi về phía ống kính
    cam("line_up", ("C03", 0, (1.45, -2.6, 1.05), (0.0, 1.8, 0.25), 32, {"fstop": 8}), ("C03", "know", (0.85, -1.9, 0.55), ("@lead", 0, 0.25, -0.05), 34, {"fstop": 7})),
    cam("line_up", ("C03", "know", ("@lead", 0.42, -0.95, -0.06), ("@lead", 0.03, 0, 0.06), 38, {"fstop": 5}), ("C03", 1, ("@lead", 0.34, -0.78, -0.02), ("@lead", 0.03, 0, 0.08), 38, {"fstop": 5}), soft=14),
    # C04: sảnh khô, máy sát sàn, bước chân đi qua -> theo sau gót
    cam("step", ("C04", 0, ("@land", 0.85, -1.55, 0.34), ("@land", -0.05, 0.45, 0.45), 30, {"fstop": 5}), ("C04", "needs", ("@land", 0.72, -1.05, 0.20), ("@land", 0, 0.15, 0.22), 32, {"fstop": 5})),
    cam("step", ("C04", "needs", ("@land", 0.62, -0.72, 0.13), ("@land", 0, 0.0, 0.10), 34, {"fstop": 5}), ("C04", 1, ("@land", 0.50, -0.62, 0.11), ("@land", 0, -0.04, 0.08), 34, {"fstop": 5})),
    # C05: gót chạm thảm, vải dồn ra trước
    cam("heel", ("C05", 0, ("@land", 0.52, -0.80, 0.30), ("@land", 0.0, -0.12, 0.08), 36, {"fstop": 6}), ("C05", 1, *LAND)),
    # C06: cùng góc gót giày trên băng -> giày vọt về phía ống kính
    cam("shoot", ("C06", 0, *LAND), ("C06", "so", ("@land", 0.46, -0.90, 0.19), ("@land", 0.0, -0.26, 0.08), 38, {"fstop": 6})),
    cam("shoot", ("C06", "so", ("@land", 0.26, -1.75, 0.16), ("@land", 0.0, -0.25, 0.16), 34, {"fstop": 6}), ("C06", 1, ("@land", 0.20, -1.55, 0.15), ("@boot", 0.0, 0.10, 0.10), 34, {"fstop": 6}), soft=10),
    # C07: thân ngả ra sau -> bạn chụp khuỷu tay
    cam("caught", ("C07", 0, (-1.15, -2.55, 0.85), ("@her", 0.10, 0, -0.10), 34, {"fstop": 5}), ("C07", "because", (-0.90, -2.35, 0.95), ("@her", 0.20, 0, 0.02), 34, {"fstop": 5}), soft=12),
    cam("caught", ("C07", "because", (1.30, -1.85, 1.25), ("@grab", 0.05, 0.05, 0.05), 36, {"fstop": 5}), ("C07", 1, (1.12, -1.55, 1.22), ("@grab", -0.02, 0.05, 0.08), 36, {"fstop": 5}), soft=12),
    # C08: phòng đo, người đứng trước hai vạch phấn
    cam("ready", ("C08", 0, (0.95, -2.10, 0.42), (-0.05, 0.25, 0.62), 30, {"fstop": 6}), ("C08", 1, (0.80, -1.75, 0.34), ("@sub", -0.02, 0, -0.35), 30, {"fstop": 6}), soft=12),
    # C09: gót chạm vạch vàng -> đường cong trên màn hình vọt cao hơn
    cam("gait", ("C09", 0, (0.92, -1.35, 0.36), ("@line", 0, 0.85, 0.36), 34, {"fstop": 6}), ("C09", "needed", (0.68, -0.98, 0.17), ("@line", 0, 0.02, 0.07), 36, {"fstop": 6})),
    cam("gait", ("C09", "needed", (-0.25, -1.10, 1.24), ("@screen", 0.02, 0.0, 0.0), 36, {"fstop": 6}), ("C09", 1, (-0.42, -0.95, 1.22), ("@screen", 0.02, 0.0, 0.0), 36, {"fstop": 6}), chip=[0.5, 0.29]),
    # C10: phủi tuyết -> bước ngắn tí
    cam("shrink", ("C10", 0, (1.05, -2.35, 1.05), ("@her", 0, 0, 0.10), 34, {"fstop": 5}), ("C10", "step", (0.92, -2.05, 0.90), ("@her", 0, 0, 0.0), 34, {"fstop": 5})),
    cam("shrink", ("C10", "step", (0.62, -1.25, 0.20), ("@feet", 0, 0, 0.05), 36, {"fstop": 5}), ("C10", 1, (0.48, -1.18, 0.15), ("@feet", 0, 0, 0.05), 36, {"fstop": 5}), soft=14),
    # C11: hạ máy xuống dưới bụng chim, chân phẳng
    cam("belly", ("C11", 0, (0.55, -0.95, 0.42), ("@bird", 0, 0, -0.06), 34, {"fstop": 5}), ("C11", "with", ("@belly", 0.34, -0.62, 0.00), ("@belly", 0, 0, 0.06), 34, {"fstop": 5})),
    cam("belly", ("C11", "with", ("@belly", 0.20, -0.52, -0.070), ("@belly", 0, 0, -0.03), 36, {"fstop": 6}), ("C11", 1, ("@belly", 0.05, -0.50, -0.075), ("@belly", 0, 0, -0.02), 36, {"fstop": 6}), soft=14),
    # C12: bàn chân ép tuyết xuống thẳng, vết in nguyên
    cam("press", ("C12", 0, (0.24, -0.46, 0.17), ("@foot", 0, 0, 0.05), 40, {"fstop": 7}), ("C12", "handle", (0.17, -0.34, 0.15), ("@foot", 0, 0, 0.0), 42, {"fstop": 7})),
    cam("prints", ("C12", "handle", (0.30, -0.95, 0.34), ("@print", 0, 0.10, 0), 36, {"fstop": 7}), ("C12", 1, (0.20, -0.86, 0.40), ("@print", 0, 0.16, 0), 36, {"fstop": 7})),
    # C13: người và chim cùng nhịp -> đế giày đặt phẳng -> hai tay rời túi áo
    cam("copy", ("C13", 0, ("@pair", 0.75, -2.75, 0.30), ("@pair", 0.02, 0, 0.14), 30, {"fstop": 6}), ("C13", "flat", ("@pair", 0.55, -2.45, 0.24), ("@pair", 0.02, 0, 0.12), 30, {"fstop": 6}), soft=16),
    cam("copy", ("C13", "flat", ("@feet", 0.55, -0.95, 0.10), ("@feet", -0.10, 0, 0.06), 34, {"fstop": 6}), ("C13", "hands", ("@feet", 0.45, -0.92, 0.10), ("@feet", -0.08, 0, 0.16), 34, {"fstop": 6}), soft=16),
    cam("copy", ("C13", "hands", ("@her", 0.62, -1.78, 0.24), ("@her", 0, 0, 0.36), 32, {"fstop": 5}), ("C13", 1, ("@her", 0.52, -1.86, 0.22), ("@her", 0, 0, 0.36), 32, {"fstop": 5}), soft=16),
    # C14: từ trong nhà ấm nhìn ra -> trở lại góc đầu, người khác sải bước tới vũng băng
    cam("home", ("C14", 0, (-1.82, 0.95, 1.60), (-1.66, -1.2, 1.36), 28, {"fstop": 6}), ("C14", "front", (-1.86, 0.66, 1.56), (-1.82, -1.4, 1.38), 28, {"fstop": 6})),
    cam("again", ("C14", "front", (1.12, -3.60, 0.48), ("@her", 0, 0, -0.08), 34, {"fstop": 5}), ("C14", 1, *OPEN), soft=10),
]

COVERS = [("C01", 0.8, 1.0, "WALK LIKE A PENGUIN"), ("C02", 0.75, 1.0, "IT NEVER SLIPS?"), ("C13", 0.25, 1.0, "COPY THE PENGUIN")]
FOLEY = [
    rhythm(("C01", 0), ("C01", "but"), "step_snow", 0.55, -13),
    sound("C01", "but", "whoosh", -9),
    sound("C01", "is", "gasp", -9),
    sound("C02", 0.05, "squeeze", -16),
    rhythm(("C02", 0.1), ("C02", 1), "step_snow", 0.28, -20),
    sound("C03", 0.02, "rush", -14),
    sound("C04", "shove", "step_track", -8),
    sound("C05", "pushes", "step_track", -6),
    sound("C05", "pushes", "squeeze", -12),
    sound("C06", "so", "whoosh", -7),
    sound("C06", "shoots", "splash", -13),
    sound("C07", 0.06, "gasp", -11),
    sound("C07", "catch", "squeeze", -8),
    sound("C07", "catch", "breath_out", -12),
    rhythm(("C08", "your"), ("C08", 1), "step_track", 0.55, -14),
    sound("C09", "longer", "step_track", -7),
    sound("C09", "quarter", "power_up", -14),
    sound("C10", 0.08, "squeeze", -17),
    sound("C10", "step", "step_snow", -14),
    rhythm(("C11", 0), ("C11", 1), "step_snow", 0.34, -18),
    sound("C12", "down", "squeeze", -9),
    rhythm(("C13", 0), ("C13", 1), "step_snow", 0.5, -14),
    sound("C14", "silly", "cheer", -17),
    rhythm(("C14", "front"), ("C14", 1), "step_snow", 0.5, -14),
]
SOUNDS = {**dict.fromkeys(("slip_open", "stroll", "line_up", "shoot", "caught", "shrink", "belly", "press", "prints", "copy", "again"), "street_snow"), **dict.fromkeys(("step", "heel", "home"), "home"), "ready": "sportlab", "gait": "sportlab"}
