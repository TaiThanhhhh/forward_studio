"""Góc máy, bìa, tiếng động của `tongue` ("Why Does Your Tongue Stick to a Frozen Pole?"). Lan can chạy dọc x, bé quay mặt về −y, máy đứng phía −y."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: ba phần tư mặt, tay vịn chạy ngang nửa dưới khung
    cam("dare", ("C01", 0, ("@lick", 0.235, -0.215, 0.120), ("@lick", 0.004, 0.012, 0.012), 46, {"fstop": 7}), ("C01", 1, ("@lick", 0.165, -0.165, 0.085), ("@lick", 0.004, 0.008, 0.006), 48, {"fstop": 8})),
    # C02: chính diện, hai tay găng chống vào lan can
    cam("stuck", ("C02", 0, ("@lick", -0.26, -0.50, 0.24), ("@lick", 0.004, 0, 0.034), 44, {"fstop": 6}), ("C02", 1, ("@lick", -0.17, -0.40, 0.19), ("@lick", 0.004, 0, 0.028), 44, {"fstop": 5})),
    # C03: qua vai lật báo -> đặt lên chồng báo
    cam("press", ("C03", 0, (0.26, -0.04, 1.56), (0.0, 0.14, 0.79), 32, {"fstop": 6}), ("C03", "hundred", (0.18, 0.00, 1.46), (0.0, 0.14, 0.79), 32, {"fstop": 6})),
    cam("press", ("C03", "hundred", (-1.18, 0.86, 1.18), (-0.30, -0.10, 1.10), 30, {"fstop": 5}), ("C03", 1, (-1.02, 0.80, 1.16), (-0.32, -0.08, 1.08), 30, {"fstop": 5}), chip=[0.5, 0.14]),
    # C04: bảng ghim
    cam("board", ("C04", 0, (-0.42, -1.55, 1.42), (0.04, 0, 1.40), 32, {"fstop": 6}), ("C04", "and", (-0.30, -1.30, 1.42), (0.03, 0, 1.41), 32, {"fstop": 6})),
    cam("board", ("C04", "and", (-0.30, -0.62, 1.42), (0.0, 0, 1.425), 34, {"fstop": 6}), ("C04", 1, (-0.20, -0.72, 1.41), (-0.01, 0, 1.425), 34, {"fstop": 6})),
    # C05: găng tay lướt từ gỗ sang thép
    cam("glove", ("C05", 0, (-0.02, -0.66, 1.21), (-0.08, 0.02, 0.975), 38, {"fstop": 6}), ("C05", 1, (0.36, -0.54, 1.15), (0.22, 0.02, 0.985), 40, {"fstop": 5})),
    # C06: bay thấp qua rừng gai lưỡi
    cam("wet", ("C06", 0, (-0.75, -2.3, 2.35), (0.05, 0.85, 0.15), 38, {"fstop": 8}), ("C06", 1, (0.30, -1.6, 1.55), (0.0, 0.90, 0.20), 38, {"fstop": 8})),
    # C07: bàn thí nghiệm -> máy ảnh nhiệt
    cam("bars", ("C07", 0, (0.16, -0.62, 1.04), (0.0, 0, 0.935), 38, {"fstop": 5}), ("C07", "heat", (0.07, -0.52, 1.00), (0.0, 0, 0.930), 38, {"fstop": 5})),
    cam("thermal", ("C07", "heat", (0.012, -0.565, 0.935), (0.012, 0, 0.935), 50, {"fstop": 16}), ("C07", 1, (0.012, -0.540, 0.935), (0.012, 0, 0.935), 50, {"fstop": 16}), chip=[0.5, 0.14]),
    # C08: mao mạch
    cam("flow", ("C08", 0, (0.45, -4.7, -0.55), (0, 0, -0.25), 36, {"fstop": 9}), ("C08", 1, (-0.20, -3.7, 0.60), (0, 0, 0.55), 36, {"fstop": 9})),
    # C09: băng lan xuống giữa gai
    cam("freeze", ("C09", 0, (0.75, -2.55, 1.55), (0, 1.10, 0.30), 36, {"fstop": 9}), ("C09", 1, (-0.20, -1.95, 1.00), (0, 0.60, 0.26), 36, {"fstop": 9})),
    # C10: mặt cắt băng cài hai bên
    cam("grip", ("C10", 0, (0.55, -4.6, 0.30), (0, 0, 0.0), 36, {"fstop": 9}), ("C10", 1, (-0.30, -3.4, 0.05), (0, 0, -0.05), 36, {"fstop": 9})),
    # C11: mẹ giữ vai
    cam("pull", ("C11", 0, (0.52, -1.28, 1.10), (-0.17, 0.02, 0.90), 32, {"fstop": 5}), ("C11", 1, (0.38, -1.02, 1.05), (-0.17, 0.02, 0.89), 32, {"fstop": 5})),
    # C12: cả hai -> dòng nước
    cam("pour", ("C12", 0, (0.46, -1.02, 1.06), (-0.12, -0.02, 0.90), 32, {"fstop": 5}), ("C12", "someone", (0.36, -0.86, 1.03), (-0.10, -0.04, 0.90), 32, {"fstop": 5})),
    cam("pour", ("C12", "someone", ("@lick", 0.22, -0.34, 0.150), ("@lick", -0.012, 0, 0.034), 42, {"fstop": 7}), ("C12", 1, ("@lick", 0.13, -0.28, 0.105), ("@lick", -0.010, 0, 0.026), 42, {"fstop": 7})),
    # C13: khum tay
    cam("cupped", ("C13", 0, ("@lick", 0.30, -0.52, 0.20), ("@lick", 0, 0, 0.03), 38, {"fstop": 5}), ("C13", 1, ("@lick", 0.12, -0.40, 0.16), ("@lick", 0, 0, 0.032), 38, {"fstop": 5})),
    # C14: siêu cận băng tan
    cam("melt", ("C14", 0, ("@lick", 0.120, -0.120, 0.125), ("@lick", 0.002, 0.000, 0.002), 50, {"fstop": 10}), ("C14", 1, ("@lick", 0.125, -0.165, 0.070), ("@lick", 0.002, 0.000, -0.002), 48, {"fstop": 10})),
    # C15: đúng góc khung đầu
    cam("again", ("C15", 0, ("@lick", 0.190, -0.260, 0.110), ("@lick", -0.020, 0.080, 0.055), 34, {"fstop": 8}), ("C15", 1, ("@lick", 0.270, -0.480, 0.170), ("@lick", -0.045, 0.100, 0.085), 32, {"fstop": 7})),
]
COVERS = [("C01", 0.85, 1.0), ("C03", 0.75, 1.0), ("C09", 0.75, 1.0)]
FOLEY = [
    sound("C01", 0, "breath_out", -9),
    sound("C01", "second", "shiver", -12),
    sound("C02", "late", "snap", -10),
    sound("C02", "stuck", "gasp", -7),
    sound("C02", "stuck", "clothes", -10),
    sound("C03", "dug", "clothes", -9),
    sound("C03", "real", "thud", -13),
    sound("C03", "newspapers", "thud", -11),
    sound("C04", "railings", "snap", -10),
    sound("C05", 0, "clothes", -10),
    sound("C05", "grab", "squeeze", -10),
    sound("C06", "wet", "drip", -9),
    sound("C07", "pulls", "clank", -14),
    sound("C07", "hundreds", "power_up", -13),
    rhythm(("C08", 0), ("C08", 1), "heart", 0.62, -9),
    sound("C09", "freezes", "snap", -11),
    sound("C09", "down", "shiver", -11),
    sound("C10", "holding", "squeeze", -10),
    sound("C11", "pull", "gasp", -9),
    sound("C11", "you", "clothes", -9, nth=2),
    sound("C12", "pour", "bubbles", -11),
    sound("C12", "water", "drip", -8),
    sound("C13", "cup", "clothes", -10),
    sound("C13", "breathe", "breath_out", -6),
    sound("C14", "melts", "drip", -8),
    sound("C14", "go", "drip", -5),
    rhythm(("C15", 0), ("C15", "never"), "step_snow", 0.42, -9),
    sound("C15", "lost", "clothes", -7),
]
SOUNDS = {"dare": "street_snow", "stuck": "street_snow", "glove": "street_snow", "pull": "street_snow", "pour": "street_snow", "cupped": "street_snow", "melt": "street_snow", "again": "street_snow",
          "press": "museum", "board": "museum", "bars": "sportlab", "thermal": "sportlab", "wet": "body", "flow": "body", "freeze": "body", "grip": "body"}
