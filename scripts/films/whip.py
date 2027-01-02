"""Góc máy, bìa, tiếng động của `whip` ("Why Does a Whip Crack?"). Khung cuối (C14) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, sound

REAL = {}
OPEN = ((1.05, -2.95, 0.78), (-0.02, 0.20, 1.34), 30, {"fstop": 6})
MIRROR = ((0.17, -0.60, 1.215), (0.17, 0.0, 1.205), 42, {"fstop": 11})

CAMS = [
    # C01: cú vung, vòng roi lao tới trước ống kính, nổ -> bụi, chim bật khỏi rào
    cam("swing_open", ("C01", 0, *OPEN), ("C01", "sound", (0.88, -2.72, 0.74), (0.04, 0.20, 1.32), 30, {"fstop": 6})),
    cam("swing_open", ("C01", "sound", (-0.95, -2.35, 0.55), (0.45, 2.2, 1.42), 30, {"fstop": 6}), ("C01", 1, (-0.70, -2.05, 0.62), (0.45, 2.2, 1.62), 30, {"fstop": 6})),
    # C02: siêu cận đầu roi: vòng nhỏ tới, tua sợi bung ra
    cam("tuft", ("C02", 0, ("@rest", -0.13, -0.46, 0.05), ("@rest", -0.10, 0, 0.020), 42, {"fstop": 5}), ("C02", "come", ("@rest", -0.05, -0.40, 0.03), ("@rest", -0.045, 0, 0.012), 42, {"fstop": 5})),
    cam("tuft", ("C02", "come", ("@rest", 0.09, -0.29, 0.045), ("@rest", -0.008, 0, 0.004), 45, {"fstop": 7}), ("C02", 1, ("@rest", 0.05, -0.24, 0.02), ("@rest", 0.0, 0, 0.0), 45, {"fstop": 7})),
    # C03: cô bé bịt tai, ngựa vểnh đầu -> bàn tay cầm cán, liền một máy sang C04
    cam("fence", ("C03", 0, (1.15, 0.95, 1.50), ("@girl", -0.22, 0.20, 0.06), 32, {"fstop": 5}), ("C03", "crack", (0.90, 1.18, 1.52), ("@girl", -0.18, 0.20, 0.08), 32, {"fstop": 5})),
    cam("wrist", ("C03", "crack", ("@fist", -0.42, -0.78, 0.06), ("@fist", 0.10, 0, 0.02), 38, {"fstop": 5}), ("C04", "a", ("@fist", -0.34, -0.66, 0.05), ("@fist", 0.12, 0, 0.03), 38, {"fstop": 5}), soft=16),
    # C04: vòng hình thành trên cán rồi lăn đi dọc thân roi
    cam("wrist", ("C04", "a", (-0.95, -2.65, 1.52), (0.28, -0.30, 1.38), 30, {"fstop": 6}), ("C04", 1, (-0.45, -2.75, 1.44), (0.62, -0.55, 1.32), 30, {"fstop": 6})),
    # C05: người thợ già siết sợi -> sát hai bàn tay -> lướt xuống chiếc roi đã xong (một máy liền sang C06)
    cam("braid", ("C05", 0, (0.72, -1.60, 1.46), (0.02, 0.0, 1.27), 34, {"fstop": 5}), ("C05", "a", (0.56, -1.38, 1.42), (0.02, 0.0, 1.27), 34, {"fstop": 5})),
    cam("braid", ("C05", "a", (0.02, -0.80, 1.30), ("@work", 0.02, 0, 0.0), 40, {"fstop": 6}), ("C05", "heavy", ("@p0", -0.02, -0.48, 0.28), ("@p0", 0.04, 0, 0.0), 40, {"fstop": 6}), ("C06", "it", ("@p1", -0.06, -0.34, 0.24), ("@p1", 0.02, 0, 0.0), 40, {"fstop": 7}),
        ("C06", "thinner", ("@p2", -0.06, -0.30, 0.21), ("@p2", 0.02, 0, 0.0), 40, {"fstop": 7}), ("C06", "all", ("@p3", -0.05, -0.24, 0.17), ("@p3", 0.02, 0, 0.0), 40, {"fstop": 8}), ("C06", "down", ("@p5", -0.07, -0.18, 0.12), ("@p5", -0.01, 0, 0.0), 42, {"fstop": 9}), ("C06", 1, ("@p5", -0.03, -0.15, 0.10), ("@p5", 0.0, 0, 0.0), 42, {"fstop": 9})),
    # C07: bám theo vòng roi đang lăn
    cam("follow", ("C07", 0, ("@loop", 0.02, -1.05, 0.10), ("@loop", -0.06, 0, 0.02), 34, {"fstop": 5}), ("C07", "and", ("@loop", 0.10, -0.85, 0.06), ("@loop", -0.06, 0, 0.02), 34, {"fstop": 5}), soft=10),
    cam("follow", ("C07", "and", ("@loop", 0.34, -0.66, -0.06), ("@loop", -0.06, 0, 0.02), 34, {"fstop": 5}), ("C07", 1, ("@loop", 0.26, -0.56, -0.02), ("@loop", -0.06, 0, 0.02), 34, {"fstop": 5}), soft=10, chip=[0.5, 0.29]),
    # C08: vòng bung ở cuối dây -> bóng của nó lao trên đất
    cam("unroll", ("C08", 0, ("@loop", 0.16, -0.62, 0.08), ("@loop", -0.02, 0, 0.0), 36, {"fstop": 6}), ("C08", "faster", ("@loop", 0.10, -0.50, 0.06), ("@loop", -0.03, 0, 0.0), 36, {"fstop": 6}), soft=10, chip=[0.5, 0.29]),
    cam("unroll", ("C08", "faster", ("@shade", 0.03, -0.30, 0.50), ("@shade", -0.02, 0.02, 0), 38, {"fstop": 8}), ("C08", 1, ("@shade", 0.0, -0.24, 0.46), ("@shade", -0.02, 0.02, 0), 38, {"fstop": 8}), soft=10, chip=[0.5, 0.29]),
    # C09: ảnh bóng: các lớp không khí dồn sát mép vòng
    cam("shadowgraph", ("C09", 0, (-0.16, -0.66, 1.215), (-0.16, 0, 1.205), 42, {"fstop": 11}), ("C09", "air", (-0.05, -0.60, 1.215), (-0.05, 0, 1.205), 42, {"fstop": 11})),
    cam("shadowgraph", ("C09", "air", (-0.02, -0.42, 1.215), (-0.02, 0, 1.205), 42, {"fstop": 11}), ("C09", 1, (0.16, -0.46, 1.215), (0.16, 0, 1.205), 42, {"fstop": 11})),
    # C10: lùi ra thấy tấm gương trong phòng tối -> bức tường lan tới nến -> lửa rạp, tắt
    cam("lab_dark", ("C10", 0, *MIRROR), ("C10", "wall", (0.34, -1.75, 1.20), (0.25, 0, 1.13), 34, {"fstop": 8})),
    cam("lab_dark", ("C10", "wall", (0.44, -0.92, 1.20), (0.47, 0, 1.19), 40, {"fstop": 9}), ("C10", "is", (0.50, -0.80, 1.19), (0.51, 0, 1.18), 40, {"fstop": 9})),
    cam("lab_dark", ("C10", "is", ("@wick", -0.05, -0.42, 0.05), ("@wick", -0.02, 0, 0.015), 42, {"fstop": 7}), ("C10", 1, ("@wick", 0.0, -0.36, 0.05), ("@wick", -0.005, 0, 0.03), 42, {"fstop": 7})),
    # C11: đèn chớp tia lửa -> người ngửa khay -> ảnh hiện dần
    cam("darkroom", ("C11", 0, ("@gap", 0.34, -0.80, 0.10), ("@gap", 0.16, 0, 0.07), 34, {"fstop": 6}), ("C11", "caught", ("@gap", 0.38, -0.72, 0.10), ("@gap", 0.17, 0, 0.07), 34, {"fstop": 6})),
    cam("darkroom", ("C11", "caught", (0.50, -1.30, 1.62), (0.0, -0.02, 1.22), 34, {"fstop": 5}), ("C11", "nineteen", (0.42, -1.16, 1.64), (0.0, -0.04, 1.20), 34, {"fstop": 5})),
    cam("darkroom", ("C11", "nineteen", (0.03, -0.66, 1.46), ("@tray", 0, 0.01, 0), 40, {"fstop": 8}), ("C11", 1, (0.01, -0.56, 1.40), ("@tray", 0, 0.01, 0), 40, {"fstop": 8}), chip=[0.5, 0.29]),
    # C12: đo bằng thước, cau mày -> bút chì khoanh đầu roi
    cam("measure", ("C12", 0, (1.40, -1.35, 1.50), (1.00, 0.0, 1.14), 34, {"fstop": 5}), ("C12", "tip", (1.25, -1.20, 1.48), (1.00, 0.0, 1.12), 34, {"fstop": 5})),
    cam("measure", ("C12", "tip", (1.02, -0.66, 1.26), ("@photo", 0, 0.01, 0), 38, {"fstop": 7}), ("C12", "twice", (1.03, -0.58, 1.18), ("@photo", 0.02, 0.01, 0), 38, {"fstop": 7})),
    cam("measure", ("C12", "twice", ("@spot", 0.05, -0.22, 0.20), ("@spot", 0, 0.01, 0), 42, {"fstop": 9}), ("C12", 1, ("@spot", 0.02, -0.17, 0.17), ("@spot", 0, 0.0, 0), 42, {"fstop": 9}), chip=[0.5, 0.29]),
    # C13: đầu phấn đi hết vòng -> hai người trước bảng -> gõ vào vòng roi -> chiếc roi thật trên bàn
    cam("study", ("C13", 0, ("@bend", 0.16, -0.56, 0.02), ("@bend", -0.06, 0, -0.02), 40, {"fstop": 7}), ("C13", "mathematicians", ("@bend", 0.24, -0.64, 0.04), ("@bend", -0.06, 0, -0.02), 40, {"fstop": 7})),
    cam("study", ("C13", "mathematicians", (1.15, -0.95, 1.52), (0.10, 1.5, 1.42), 32, {"fstop": 6}), ("C13", "loop", (0.95, -0.72, 1.52), (0.12, 1.5, 1.42), 32, {"fstop": 6})),
    cam("study", ("C13", "loop", ("@bend", 0.42, -0.88, 0.06), ("@bend", -0.01, 0, -0.01), 38, {"fstop": 6}), ("C13", "speed", ("@bend", 0.34, -0.76, 0.05), ("@bend", 0.02, 0, -0.01), 38, {"fstop": 6})),
    cam("study", ("C13", "speed", (1.20, -0.42, 1.16), ("@table", -0.04, 0.02, 0.05), 36, {"fstop": 6}), ("C13", 1, ("@hilt", -0.03, -0.34, 0.20), ("@hilt", 0.05, 0.01, 0), 38, {"fstop": 6})),
    # C14: roi trong tay cô bé -> cú vung nhỏ -> cả hai cười -> vòng roi lăn kín ống kính, mở ra góc đầu phim
    cam("sunset", ("C14", 0, ("@fist", -0.02, -0.42, 0.16), ("@fist", 0.05, 0, 0), 36, {"fstop": 5}), ("C14", "hear", ("@fist", 0.06, -0.62, 0.16), ("@fist", 0.05, 0, 0.05), 36, {"fstop": 5}), soft=12),
    cam("sunset", ("C14", "hear", (1.00, -2.75, 0.95), (0.08, 0.6, 1.02), 32, {"fstop": 6}), ("C14", "boom", (0.85, -2.50, 0.90), (0.06, 0.6, 1.02), 32, {"fstop": 6})),
    cam("sunset", ("C14", "boom", (0.42, -1.55, 1.18), (-0.18, 0.9, 1.26), 32, {"fstop": 5}), ("C14", "hand", (0.30, -1.35, 1.18), (-0.16, 0.9, 1.26), 32, {"fstop": 5})),
    cam("again", ("C14", "hand", (1.16, -3.08, 0.80), (-0.02, 0.20, 1.34), 30, {"fstop": 6}), ("C14", 1, *OPEN)),
]

COVERS = [("C01", 0.28, 1.0, "FASTER THAN SOUND"), ("C02", 0.72, 1.0, "NOT THE TIP?"), ("C08", 0.35, 1.0, "30 TIMES FASTER")]
FOLEY = [
    sound("C01", 0.04, "whoosh", -6),
    sound("C01", "broke", "snap", 0),
    sound("C01", "barrier", "rush", -10),
    sound("C02", 0.05, "whoosh", -16),
    sound("C02", "tip", "snap", -10),
    sound("C02", 0.94, "whoosh", -12),
    sound("C03", "makes", "breath_out", -16),
    sound("C04", "wrist", "whoosh", -8),
    sound("C04", "rolling", "rush", -14),
    sound("C05", 0.12, "squeeze", -10),
    sound("C05", "near", "clothes", -16),
    sound("C05", "thick", "squeeze", -7),
    sound("C05", "heavy", "squeeze", -9),
    sound("C07", 0.02, "whoosh", -14),
    sound("C07", "faster", "rush", -10),
    sound("C08", "thirty", "whoosh", -8),
    sound("C08", 0.93, "snap", -9),
    sound("C09", "air", "rush", -12),
    sound("C10", "wall", "power_up", -15),
    sound("C10", "bang", "snap", -1),
    sound("C10", 0.88, "breath_out", -12),
    sound("C11", "photos", "snap", -8),
    sound("C11", "nineteen", "drip", -14),
    sound("C12", "tip", "clothes", -18),
    sound("C12", "already", "squeeze", -19),
    sound("C13", "loop", "thud", -14),
    sound("C14", "may", "whoosh", -11),
    sound("C14", "sonic", "snap", -7),
    sound("C14", "made", "cheer", -19),
    sound("C14", 0.84, "whoosh", -8),
]
SOUNDS = {**dict.fromkeys(("swing_open", "again", "fence", "wrist", "tuft", "sunset", "unroll"), "trail"), "follow": "park", **dict.fromkeys(("braid", "measure", "study"), "museum"), **dict.fromkeys(("shadowgraph", "lab_dark", "darkroom"), "sportlab")}
