"""Góc máy, bìa, tiếng động của `belly` ("Why Does a Belly Flop Hurt?"). Anh nhảy tháp là người thật: mọi góc đều từ sau lưng, từ trên hoặc rất xa."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: bên cạnh tháp, cao hơn đầu, nhìn dốc xuống bể bé xíu
    cam("tower", ("C01", 0, (2.75, 5.15, 13.75), (0.66, 2.72, 10.95), 23, {"fstop": 11}), ("C01", 1, (2.25, 4.75, 13.85), (0.50, 2.42, 10.75), 23, {"fstop": 11})),
    # C02: từ dưới đất nhìn hết chiều cao -> qua lưng xuống bể -> sát thước đo
    cam("leap", ("C02", 0, (4.2, -7.4, 1.5), (0.2, 1.6, 6.4), 21, {"fstop": 8}), ("C02", "up", (3.7, -6.8, 1.3), (0.2, 1.4, 5.9), 21, {"fstop": 8}), chip=[0.5, 0.16]),
    cam("leap", ("C02", "up", ("@ace", 0.95, 1.45, 1.55), ("@ace", 0.0, -0.55, -0.9), 24, {"fstop": 9}), ("C02", "one", ("@ace", 0.55, 1.20, 1.75), ("@ace", 0.0, -0.45, -0.9), 24, {"fstop": 9})),
    cam("ruler", ("C02", "one", (2.40, -1.15, 0.56), (0.42, -0.12, 0.78), 27, {"fstop": 9, "focus": ("@ruler", 0, 0, 0)}), ("C02", 1, (1.60, -0.88, 0.40), (0.42, -0.18, 0.50), 27, {"fstop": 9, "focus": ("@ruler", 0, 0, 0)})),
    # C03: Max trượt chân -> dừng hình sát mặt nước
    cam("slip", ("C03", 0, (2.3, -3.5, 0.80), (0.0, -0.20, 0.82), 26, {"fstop": 5}), ("C03", "side", (2.0, -3.4, 0.45), (0.0, -0.75, 0.42), 27, {"fstop": 5})),
    cam("slip", ("C03", "side", (1.25, -3.25, 0.06), (0.0, -1.45, 0.14), 28, {"fstop": 4}), ("C03", 1, (0.85, -3.05, 0.03), (0.0, -1.55, 0.10), 30, {"fstop": 4})),
    # C04: bàn tay ấn từ từ
    cam("palm", ("C04", 0, (0.28, -1.22, 0.16), (-0.20, -0.54, -0.080), 38, {"fstop": 4}), ("C04", 1, (0.10, -1.05, 0.05), (-0.20, -0.54, -0.100), 42, {"fstop": 4})),
    # C05-C06: dưới nước, chui vào từng chút một
    cam("clean", ("C05", 0, (0.40, -1.15, -0.72), ("@entry", -0.10, 0, 0.06), 34, {"fstop": 5}), ("C05", "then", (0.50, -1.15, -0.80), ("@entry", -0.06, 0, 0.0), 34, {"fstop": 5})),
    cam("clean", ("C05", "then", (1.35, -1.75, -1.15), ("@entry", -0.02, 0, -0.06), 34, {"fstop": 6}), ("C05", 1, (1.25, -1.75, -1.25), ("@entry", 0.08, 0, -0.26), 34, {"fstop": 6})),
    cam("clean", ("C06", 0, (0.10, -2.90, -1.55), ("@entry", 0.55, 0, -0.75), 25, {"fstop": 7}), ("C06", 1, (0.55, -3.30, -1.95), ("@entry", 0.85, 0, -1.25), 25, {"fstop": 7})),
    # C07: từ đáy nhìn lên, bóng người phủ kín
    cam("shade", ("C07", 0, (0.10, -0.55, -2.35), (0, 0.05, 0), 21, {"fstop": 8}), ("C07", 1, (0.02, -0.20, -1.25), (0, 0.08, 0), 21, {"fstop": 8, "roll": 3})),
    # C08: một lít không khí, một lít nước
    cam("weigh", ("C08", 0, (0.42, -1.30, 1.36), ("@pair", 0, 0.05, 0.12), 34, {"fstop": 5}), ("C08", "eight", (0.20, -1.12, 1.18), ("@pair", 0, 0, 0.02), 34, {"fstop": 5}), chip=[0.5, 0.16]),
    cam("weigh", ("C08", "eight", (0.40, -0.52, 1.12), (0.08, 0.12, 0.84), 30, {"fstop": 5}), ("C08", 1, (0.03, -0.66, 1.10), (0.0, 0.12, 0.83), 29, {"fstop": 5}), chip=[0.5, 0.16]),
    # C09: nước lõm xuống (dưới) -> đánh trả (trên)
    cam("dent", ("C09", 0, (0.75, -0.95, -2.05), (0, 0.08, 0), 25, {"fstop": 8}), ("C09", "so", (0.60, -0.70, -1.45), (0, 0.10, -0.05), 25, {"fstop": 8})),
    cam("slap", ("C09", "so", (2.35, -3.75, 0.42), (0, -1.62, 0.12), 28, {"fstop": 6}), ("C09", 1, (2.05, -3.65, 0.30), (0, -1.65, 0.16), 28, {"fstop": 6})),
    # C10: khối da bụng
    cam("skin", ("C10", 0, (0.5, -7.0, -0.35), (0, 0, 0.35), 34, {"fstop": 8}), ("C10", "in", (0.1, -5.4, -0.15), (0, 0, 0.45), 34, {"fstop": 8})),
    cam("skin", ("C10", "in", (-0.9, -2.9, 0.05), (-0.1, 0, 0.42), 34, {"fstop": 6}), ("C10", 1, (0.5, -2.7, 0.10), (0.1, 0, 0.45), 34, {"fstop": 6})),
    # C11: búp bê vải
    cam("floppy", ("C11", 0, (0.62, -1.75, 1.38), ("max.chest", 0.0, 0, 0.10), 32, {"fstop": 3.5}), ("C11", 1, (0.45, -1.45, 1.42), ("max.chest", 0.0, 0, 0.16), 32, {"fstop": 3.5}), soft=12),
    # C12: thả ống trụ
    cam("droplab", ("C12", 0, (0.95, -2.45, 1.45), (-0.10, 0.4, 1.32), 28, {"fstop": 5}), ("C12", "with", (0.75, -2.10, 1.42), (-0.05, 0.4, 1.32), 28, {"fstop": 5})),
    cam("droplab", ("C12", "with", ("@nose", 0.20, -0.44, -0.06), ("@nose", 0, 0, 0.02), 36, {"fstop": 6}), ("C12", "into", ("@nose", 0.10, -0.46, 0.06), ("@nose", 0, 0, 0.0), 36, {"fstop": 6})),
    cam("droplab", ("C12", "into", (0.55, -0.62, 1.20), (0, 0.4, 1.08), 32, {"fstop": 6}), ("C12", 1, (0.38, -0.52, 1.10), (0, 0.4, 1.04), 32, {"fstop": 6})),
    # C13: hai ống, hai đồng hồ
    cam("pair", ("C13", 0, (0.35, -1.55, 1.40), (0, 0.4, 1.42), 28, {"fstop": 6}), ("C13", "harder", (0.12, -1.30, 1.42), (0, 0.4, 1.44), 28, {"fstop": 6})),
    cam("pair", ("C13", "harder", (0.30, -0.62, 1.72), (0.02, 0.45, 1.68), 27, {"fstop": 7}), ("C13", 1, (0.06, -0.66, 1.76), (0.0, 0.45, 1.70), 27, {"fstop": 7})),
    # C14: lò xo nén, bật
    cam("spring", ("C14", 0, (0.26, -0.18, 1.185), ("@nose", 0, 0, 0.0), 44, {"fstop": 7}), ("C14", 1, (0.10, -0.12, 1.150), ("@nose", 0, 0, 0.015), 44, {"fstop": 7})),
    # C15: trở lại giữa trời, lượn sau lưng anh
    cam("hover", ("C15", 0, ("@ace", 1.9, 1.6, 0.9), ("@ace", 0, -0.3, -0.35), 25, {"fstop": 8}), ("C15", "strange", ("@ace", 0.2, 1.72, 1.55), ("@ace", 0, -0.4, -0.5), 24, {"fstop": 8}), ("C15", 1, ("@ace", -0.8, 1.55, 1.6), ("@ace", 0, -0.4, -0.5), 24, {"fstop": 8})),
    # C16-C17: mặt cắt bể nhìn ngang
    cam("ghost", ("C16", 0, (5.0, -0.9, 1.10), (0, 0.05, 1.45), 30, {"fstop": 8}), ("C16", "hit", (4.1, -0.70, 0.66), (0, 0.05, 1.05), 30, {"fstop": 8}), ("C16", 1, (3.5, -0.55, 0.48), (0, 0.05, 0.86), 30, {"fstop": 8})),
    cam("brake", ("C17", 0, (3.5, -1.0, 0.62), (0, 0.10, 0.74), 27, {"fstop": 8}), ("C17", "water", (3.0, -0.75, 0.52), (0, 0.10, 0.62), 27, {"fstop": 8}), ("C17", 1, (4.0, -1.2, 0.86), (0, 0.05, 0.90), 26, {"fstop": 8})),
    # C18-C19: sau lưng anh, khán giả bật dậy
    cam("rise", ("C18", 0, (1.5, 3.4, 1.05), (0, 0.0, 0.50), 28, {"fstop": 6}), ("C18", 1, (1.0, 2.7, 1.25), (0, -0.2, 0.85), 28, {"fstop": 6})),
    cam("after", ("C19", 0, (1.35, 1.85, 1.30), ("ace.chest", -0.22, 0, 0.02), 31, {"fstop": 4}), ("C19", 1, (1.00, 1.45, 1.22), ("ace.chest", -0.26, 0, 0.06), 31, {"fstop": 4}), soft=12),
    # C20: vạch 12 FT -> chắp tay
    cam("deepfeet", ("C20", 0, (-0.55, -0.95, 0.52), (0.14, 0.42, 0.10), 28, {"fstop": 5}), ("C20", "and", (-0.30, -0.80, 0.48), (0.16, 0.36, 0.08), 28, {"fstop": 5})),
    cam("deepend", ("C20", "and", (1.05, -2.9, 0.75), (0, 0, 1.25), 28, {"fstop": 5}), ("C20", 1, (0.70, -2.7, 0.62), (0, 0, 1.30), 28, {"fstop": 5})),
    # C21: vào nước gọn, lướt qua ống kính
    cam("cleanmax", ("C21", 0, (1.25, -1.55, -1.35), ("@entry", 0.3, -0.2, -0.45), 24, {"fstop": 7}), ("C21", "let", (1.30, -1.60, -1.55), ("@entry", 0.8, -0.9, -0.95), 24, {"fstop": 7}), ("C21", 1, (1.35, -1.65, -1.80), ("@entry", 1.7, -2.2, -2.0), 24, {"fstop": 7})),
    # C22: một đầu ngón tay, gợn tròn khớp bể tròn của khung đầu
    cam("finger", ("C22", 0, (0.32, -1.28, 0.22), ("@tip", 0, 0, 0.03), 38, {"fstop": 4}), ("C22", "water", (0.22, -1.25, 0.70), ("@tip", 0, 0, 0), 34, {"fstop": 5}), ("C22", 1, (0.02, -0.98, 1.25), ("@tip", 0, 0, 0), 32, {"fstop": 6})),
]

COVERS = [("C02", 0.42, 1.0), ("C09", 0.45, 1.0), ("C01", 0.93, 1.0)]
FOLEY = [
    sound("C01", 0, "rush", -16),
    sound("C01", "purpose", "clothes", -12),
    sound("C02", 0, "whoosh", -10),
    sound("C02", "one", "drip", -10),
    sound("C03", "yours", "step_road", -8),
    sound("C03", "hurt", "whoosh", -11),
    sound("C04", "soft", "drip", -8),
    sound("C05", "fingertips", "drip", -8),
    sound("C05", "then", "bubbles", -13),
    sound("C06", "opens", "bubbles", -8),
    sound("C07", "belly", "whoosh", -13),
    sound("C08", "almost", "thud", -5),
    sound("C09", "jump", "splash", -6),
    sound("C09", "shoves", "splash", -4),
    sound("C10", "slapped", "thud", -4),
    rhythm(("C11", "go"), ("C11", 1), "clothes", 0.24, -13),
    sound("C12", "dropped", "snap", -8),
    sound("C12", "into", "splash", -12),
    sound("C13", "took", "thud", -8),
    sound("C13", "harder", "clank", -14),
    sound("C14", "nose", "squeeze", -10),
    sound("C14", "bounce", "snap", -11),
    sound("C15", 0, "rush", -12),
    sound("C16", "hit", "whoosh", -10),
    sound("C17", "he", "splash", -1),
    sound("C17", "brake", "splash", -7),
    sound("C18", 0, "splash", -12),
    sound("C18", "saves", "cheer", -9),
    rhythm(("C20", 0), ("C20", "and"), "step_road", 0.55, -14),
    sound("C21", 0, "splash", -10),
    sound("C21", "open", "bubbles", -7),
    sound("C22", "one", "drip", -5),
]
SOUNDS = {"tower": "park", "leap": "park", "ruler": "park", "hover": "park", "ghost": "park", "brake": "park", "rise": "park", "after": "park", "slip": "park", "palm": "park", "slap": "park", "floppy": "park", "deepfeet": "park", "deepend": "park", "finger": "park",
          "clean": "body", "cleanmax": "body", "shade": "body", "dent": "body", "weigh": "sportlab", "droplab": "sportlab", "pair": "sportlab", "spring": "sportlab", "skin": "body"}
