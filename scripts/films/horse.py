"""Góc máy, bìa, tiếng động của `horse` ("Can a Human Outrun a Horse?"). Khung cuối (C20) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, rhythm, sound

REAL = {}
OPEN = (("@pair", 0.35, -5.1, -0.05), ("@pair", 0, 0, 0.42), 34, {"fstop": 6})
MAN = (("@run", -0.95, -2.60, 1.42), ("@run", 0.16, 0, 1.28), 36, {"fstop": 5})      # khung nối C01 → C02: người chạy
GLASS = (("@thermo", -0.20, -0.80, 0.05), ("@thermo", 0.06, 0, 0.0), 40, {"fstop": 5})   # khung nối C13 → C14: nhiệt kế
HOOF = (("@hoof", 1.05, -3.65, 0.38), ("@hoof", 0.10, 0.10, 1.05), 30, {"fstop": 6})
ALONG = ((2.30, 2.30, 1.60), (3.69, 0.95, 1.58), 30, {"fstop": 6})                   # khung nối C17 → C18 trên cùng đường lướt

CAMS = [
    # C01: trước mặt cả hai -> người chạy ngang vai ngựa
    cam("pass", ("C01", 0, *OPEN), ("C01", "beat", ("@pair", 0.15, -4.1, -0.15), ("@pair", 0, 0, 0.25), 34, {"fstop": 6}), soft=14),
    cam("pass", ("C01", "beat", ("@run", -1.15, -3.0, 1.30), ("@run", 0.35, 0, 1.28), 34, {"fstop": 5}), ("C01", 1, *MAN), soft=14),
    # C02: người chạy vào làng -> lao qua băng -> con ngựa còn trên đồi
    cam("first", ("C02", 0, *MAN), ("C02", "before", ("@run", -0.80, -3.1, 1.40), ("@run", 0.10, 0, 1.30), 34, {"fstop": 5}), soft=14),
    cam("first", ("C02", "before", ("@run", 0.95, -3.7, 1.05), ("@run", 0, 0, 1.30), 32, {"fstop": 6}), ("C02", "did", ("@run", 0.75, -3.2, 1.15), ("@run", 0, 0, 1.32), 32, {"fstop": 6}), soft=14),
    cam("first", ("C02", "did", (1.15, -11.6, 1.55), (0.1, 6, 2.0), 42, {"fstop": 8}), ("C02", 1, (0.95, -11.0, 1.50), (0.1, 6, 2.0), 42, {"fstop": 8}), chip=[0.5, 0.29]),
    # C03: trên cao nhìn xuống sườn đồi
    cam("far", ("C03", 0, ("@pair", -6.0, -11.5, 6.0), ("@pair", 0.3, 0, 0), 32, {"fstop": 11}), ("C03", 1, ("@pair", -10.5, -17.0, 12.0), ("@pair", 0.3, 0, 0), 32, {"fstop": 11}), soft=20),
    # C04: quầy rượu, hai người hai bên -> qua vai người bạn
    cam("argue", ("C04", 0, (0.10, -2.70, 1.50), (-0.02, 0.5, 1.30), 28, {"fstop": 4}), ("C04", "argument", (0.02, -2.25, 1.48), (-0.02, 0.5, 1.34), 28, {"fstop": 4})),
    cam("argue", ("C04", "argument", (-1.05, -0.95, 1.62), (0.46, 0.24, 1.46), 32, {"fstop": 3.5}), ("C04", 1, (-0.90, -0.98, 1.56), (0.46, 0.34, 1.40), 32, {"fstop": 3.5})),
    # C05: bàn tay đập quầy -> ông ta nói, cả quán cười -> lướt ra cửa sổ
    cam("proud", ("C05", 0, (-0.20, -0.72, 1.38), ("@slap", -0.08, 0, 0.10), 30, {"fstop": 5}), ("C05", "over", (-0.28, -0.82, 1.40), ("@slap", -0.05, 0, 0.16), 30, {"fstop": 5})),
    cam("proud", ("C05", "over", (-0.45, -2.35, 1.50), (0.10, 0.4, 1.34), 28, {"fstop": 4}), ("C05", "horses", (-0.10, -2.20, 1.50), (0.30, 0.4, 1.36), 28, {"fstop": 4})),
    cam("proud", ("C05", "horses", (1.70, -1.55, 1.52), ("@out", 0, 0, -0.10), 30, {"fstop": 6}), ("C05", 1, (4.55, -1.88, 1.46), ("@out", 0, 0, -0.10), 30, {"fstop": 6})),
    # C06: ba năm, ba thời tiết, cùng một góc vó ngựa qua vạch
    cam("y1", ("C06", 0, *HOOF), ("C06", 0.35, ("@hoof", 0.90, -3.35, 0.35), ("@hoof", 0.10, 0.10, 1.05), 30, {"fstop": 6}), soft=10),
    cam("y2", ("C06", 0.35, ("@hoof", -1.45, -3.95, 0.85), ("@hoof", 0.05, 0.10, 1.35), 30, {"fstop": 6}), ("C06", 0.67, ("@hoof", -1.25, -3.65, 0.80), ("@hoof", 0.05, 0.10, 1.38), 30, {"fstop": 6}), soft=10),
    cam("y3", ("C06", 0.67, ("@hoof", 1.20, -4.15, 0.55), ("@hoof", 0.0, 0.10, 1.30), 30, {"fstop": 6}), ("C06", 1, *HOOF), soft=10),
    # C07: vó vọt khỏi cửa xuất phát -> người chạy trong bụi
    cam("dash", ("C07", 0, ("@gatehoof", 0.85, -2.70, 0.27), ("@gatehoof", 0.10, 0.10, 0.60), 30, {"fstop": 6}), ("C07", "its", ("@gatehoof", 1.25, -4.1, 0.52), ("@gatehoof", -0.15, 0.30, 0.85), 28, {"fstop": 6}), soft=14),
    cam("dash", ("C07", "its", ("@run", 0.60, -3.5, 1.15), ("@run", 0.08, 0, 1.25), 32, {"fstop": 5}), ("C07", 1, ("@run", 0.42, -3.1, 1.20), ("@run", 0.05, 0, 1.28), 32, {"fstop": 5}), soft=14),
    # C08: cận đầu ngựa ướt đẫm -> vó đổi nhịp -> lỗ mũi phập phồng
    cam("spent", ("C08", 0, ("@horse_head", -0.95, -1.75, -0.05), ("@horse_head", 0.02, 0.15, 0.0), 36, {"fstop": 5}), ("C08", "cant", ("@horse_head", -0.75, -1.40, -0.02), ("@horse_head", 0.02, 0.10, -0.02), 36, {"fstop": 5}), soft=10, chip=[0.5, 0.29]),
    cam("fade", ("C08", "cant", ("@feet", -1.70, -2.60, 0.30), ("@feet", 0.0, 0.10, 0.45), 30, {"fstop": 6}), ("C08", "gallop", ("@feet", -1.55, -2.35, 0.26), ("@feet", 0.0, 0.10, 0.48), 30, {"fstop": 6}), soft=12),
    cam("fade", ("C08", "gallop", ("@nose", -0.62, -1.25, 0.10), ("@nose", 0.02, 0.10, 0.10), 38, {"fstop": 5}), ("C08", 1, ("@nose", -0.50, -1.05, 0.08), ("@nose", 0.02, 0.10, 0.08), 38, {"fstop": 5}), soft=12),
    # C09: mặt người thở dốc -> đùi trong suốt rồi lao vào -> bó cơ và mạch máu
    cam("legs", ("C09", 0, ("@run", -0.50, -1.10, 1.64), ("@run", 0.02, 0, 1.60), 38, {"fstop": 5}), ("C09", "heat", ("@run", -0.55, -1.25, 1.55), ("@run", 0.02, 0, 1.52), 38, {"fstop": 5}), soft=14),
    cam("legs", ("C09", "heat", ("@dive", 0, 0, 0), ("@door", 0, 0, 0), 34, {"fstop": 8}), ("C09", "heat", ("@dive", 0, 0, 0), ("@door", 0, 0, 0), 34, {"fstop": 8, "nth": 2}), hand=0.0),
    cam("thigh", ("C09", "heat", ("@dive", 0, 0, 0), (0, 0, 0), 34, {"fstop": 8, "nth": 2}), ("C09", 1, ("@dive", 0, 0, 0), (0, 0, 0), 34, {"fstop": 8})),
    # C10: con ngựa to như cỗ máy -> vai và cổ bốc hơi, bàn tay vỗ cổ
    cam("beside", ("C10", 0, ("@horse", 1.75, -3.6, 0.10), ("@horse", -0.45, 0, 0.28), 32, {"fstop": 6}), ("C10", "doesnt", ("@horse", 1.45, -3.1, 0.20), ("@horse", -0.40, 0, 0.30), 32, {"fstop": 6}), soft=14),
    cam("beside", ("C10", "doesnt", ("@withers", -1.25, -2.35, 0.85), ("@withers", -0.02, -0.15, 0.47), 34, {"fstop": 6}), ("C10", 1, ("@withers", -1.05, -2.10, 0.85), ("@withers", -0.02, -0.10, 0.52), 34, {"fstop": 6}), soft=14),
    # C11: cẳng tay lông tơ -> gáy, rồi áp vào da
    cam("bare", ("C11", 0, ("@fore", 0.42, -0.50, 0.14), ("@fore", 0, 0.03, 0.02), 40, {"fstop": 8}), ("C11", "almost", ("@fore", 0.34, -0.42, 0.12), ("@fore", 0, 0.02, 0.01), 40, {"fstop": 8}), soft=10),
    cam("bare", ("C11", "almost", ("@nape", 0.34, 0.62, 0.20), ("@nape", 0, 0, 0.05), 38, {"fstop": 8}), ("C11", 1, ("@nape", 0.06, 0.16, 0.04), ("@nape", 0, 0, 0.0), 38, {"fstop": 8}), soft=10),
    # C12: lỗ mồ hôi -> bay lên theo hơi nước
    cam("pore", ("C12", 0, (3.0, -7.5, 3.2), ("@drop", 0, 0.3, 0), 40, {"fstop": 11}), ("C12", "dries", (2.2, -6.4, 3.6), ("@drop", 0, 0.5, 0), 40, {"fstop": 11})),
    cam("pore", ("C12", "dries", ("@vapour", 4.5, -13.0, 4.5), ("@vapour", 0, 2.0, 0.5), 34, {"fstop": 11}), ("C12", 1, ("@vapour", 2.5, -12.0, 3.0), ("@vapour", 0, 2.0, 2.0), 34, {"fstop": 11})),
    # C13: cốc trà và chồng giấy -> ngón tay dò hàng -> nhiệt kế
    cam("desk", ("C13", 0, (-0.62, -0.95, 1.08), (-0.22, -0.02, 0.86), 30, {"fstop": 5}), ("C13", "hundreds", (-0.48, -0.90, 1.14), (-0.12, 0.05, 0.86), 30, {"fstop": 5})),
    cam("desk", ("C13", "hundreds", (0.16, 0.20, 1.10), (-0.03, 0.00, 0.755), 36, {"fstop": 7}), ("C13", "times", (0.14, 0.18, 1.04), (-0.03, 0.02, 0.755), 36, {"fstop": 7})),
    cam("desk", ("C13", "times", ("@thermo", -0.34, -0.92, 0.16), ("@thermo", 0.04, 0, -0.02), 38, {"fstop": 5}), ("C13", 1, *GLASS)),
    # C14: nhiệt kế nhích lên -> người và ngựa chậm lại
    cam("heat", ("C14", 0, *GLASS), ("C14", "slowed", ("@thermo", -0.10, -0.84, 0.05), ("@thermo", 0.12, 0, 0.02), 36, {"fstop": 8})),
    cam("heat", ("C14", "slowed", ("@run", -0.55, -3.6, 1.20), ("@run", 0.55, 0, 1.20), 32, {"fstop": 6}), ("C14", "horses", ("@run", -0.30, -3.4, 1.25), ("@run", 0.50, 0, 1.22), 32, {"fstop": 6}), soft=14),
    cam("heat", ("C14", "horses", ("@horse", -1.10, -3.7, 0.25), ("@horse", -0.05, -0.2, 0.25), 32, {"fstop": 6}), ("C14", 1, ("@horse", -0.95, -3.4, 0.28), ("@horse", -0.05, -0.2, 0.25), 32, {"fstop": 6}), soft=14),
    # C15: khán giả quạt mũ rơm -> dội nước lên đầu
    cam("hotday", ("C15", 0, (-1.25, -4.9, 1.45), (1.30, -0.9, 1.35), 32, {"fstop": 5}), ("C15", "winning", (-1.10, -4.7, 1.45), (1.10, -0.7, 1.36), 32, {"fstop": 5})),
    cam("hotday", ("C15", "winning", ("@run", 0.70, -2.3, 1.45), ("@run", 0, 0, 1.58), 34, {"fstop": 5}), ("C15", 1, ("@run", 0.50, -1.9, 1.50), ("@run", 0, 0, 1.60), 34, {"fstop": 5}), soft=14),
    # C16: chống gối thở -> đồng hồ và con dốc trống -> khung ảnh người thắng
    cam("win", ("C16", 0, ("@win", 0.85, -2.3, 0.05), ("@win", 0, 0.1, 0.05), 32, {"fstop": 5}), ("C16", "two", ("@win", 0.65, -2.2, 0.08), ("@win", 0, 0.1, 0.10), 32, {"fstop": 5})),
    cam("win", ("C16", "two", ("@clock", -0.55, -2.5, 0.05), ("@clock", -0.20, 0, -0.06), 32, {"fstop": 7}), ("C16", "minutes", ("@clock", -0.48, -2.3, 0.05), ("@clock", -0.20, 0, -0.06), 32, {"fstop": 7}), chip=[0.5, 0.29]),
    cam("win", ("C16", "minutes", (-0.05, -6.9, 1.40), (-0.12, 0, 1.32), 34, {"fstop": 8}), ("C16", 1, (-0.05, -6.6, 1.38), (-0.12, 0, 1.32), 34, {"fstop": 8})),
    # C17: tấm ảnh trên tường -> lùi ra thấy chủ quán đóng đinh
    cam("wall", ("C17", 0, ("@photo", -0.52, 0, 0), ("@photo", 0, 0, 0), 40, {"fstop": 11}), ("C17", 1, *ALONG)),
    # C18: lướt dọc hàng ảnh ngựa -> con ngựa thò đầu -> chui qua cửa sổ
    cam("wall", ("C18", 0, *ALONG), ("C18", 0.55, (2.15, -0.25, 1.54), (4.80, -1.10, 1.48), 30, {"fstop": 6}), ("C18", 1, (3.70, -1.90, 1.46), (7.5, -2.0, 1.30), 30, {"fstop": 6})),
    # C19: thủ thế -> ngựa vọt -> đứng ngẩn
    cam("ready", ("C19", 0, (0.55, -3.3, 0.90), ("@duo", 0, 0, 0.0), 32, {"fstop": 5}), ("C19", "race", (0.35, -3.0, 0.85), ("@duo", 0, 0, 0.0), 32, {"fstop": 5})),
    cam("bolt", ("C19", "race", (-1.35, -3.5, 0.75), ("@duo", 0, 0, 0.0), 30, {"fstop": 6}), ("C19", "horse", (-1.25, -3.3, 0.78), ("@duo", -0.1, -0.4, 0.02), 30, {"fstop": 6})),
    cam("bolt", ("C19", "horse", (-1.15, 2.3, 1.28), (0.15, -9.0, 0.60), 32, {"fstop": 8}), ("C19", "corner", (-1.10, 2.0, 1.24), (0.15, -9.0, 0.60), 32, {"fstop": 8})),
    cam("bolt", ("C19", "corner", ("@boy", 0.40, -1.55, 0.22), ("@boy", 0, 0, 0.16), 34, {"fstop": 5}), ("C19", 1, ("@boy", 0.32, -1.40, 0.20), ("@boy", 0, 0, 0.16), 34, {"fstop": 5})),
    # C20: máng nước lúc hoàng hôn -> nhìn con đường dài -> trở lại khung đầu
    cam("trough", ("C20", 0, ("@run", 0.35, -4.5, 1.30), ("@run", 0.70, 0, 1.15), 32, {"fstop": 6}), ("C20", "hottest", ("@run", 0.20, -4.1, 1.35), ("@run", 0.65, 0, 1.20), 32, {"fstop": 6})),
    cam("trough", ("C20", "hottest", ("@run", 0.10, 3.6, 2.05), ("@run", 0.50, -8.0, 0.60), 30, {"fstop": 8}), ("C20", "pack", ("@run", 0.15, 3.3, 2.00), ("@run", 0.45, -8.0, 0.60), 30, {"fstop": 8})),
    cam("again", ("C20", "pack", ("@pair", 0.50, -5.4, 0.0), ("@pair", 0, 0, 0.25), 34, {"fstop": 6}), ("C20", 1, *OPEN), soft=14),
]

COVERS = [("C01", 0.85, 1.0, "HE BEATS IT"), ("C02", 0.72, 1.0, "25 YEARS"), ("C14", 0.55, 1.0, "HEAT WINS")]
FOLEY = [
    rhythm(("C01", 0), ("C01", 1), "step_track", 0.35, -12),
    sound("C01", "beat", "whoosh", -13),
    rhythm(("C02", 0), ("C02", "anyone"), "step_road", 0.35, -14),
    sound("C02", "anyone", "snap", -9),
    sound("C02", "did", "cheer", -9),
    sound("C02", 0.93, "whoosh", -10),
    sound("C03", 0.1, "rush", -14),
    sound("C04", "pub", "clank", -19),
    sound("C05", 0.012, "thud", -5),
    sound("C05", "good", "cheer", -16),
    rhythm(("C06", 0), ("C06", 0.35), "splash", 0.29, -18),
    rhythm(("C06", 0), ("C06", 1), "step_track", 0.19, -10),
    sound("C07", 0.0, "clank", -6),
    rhythm(("C07", 0), ("C07", "its"), "step_track", 0.12, -8),
    rhythm(("C07", "its"), ("C07", 1), "step_track", 0.26, -14),
    sound("C07", 0.88, "rush", -9),
    rhythm(("C08", 0), ("C08", "cant"), "step_track", 0.17, -10),
    rhythm(("C08", "cant"), ("C08", 1), "step_track", 0.33, -11),
    rhythm(("C08", 0), ("C08", 1), "breath_out", 0.45, -9),
    rhythm(("C09", 0), ("C09", "heat"), "breath_out", 0.8, -9),
    sound("C09", "and", "rush", -9),
    rhythm(("C09", 0.55), ("C09", 1), "heart", 0.7, -8),
    rhythm(("C10", 0), ("C10", 1), "step_track", 0.36, -12),
    sound("C10", "shed", "clothes", -10),
    rhythm(("C11", 0), ("C11", 1), "step_track", 0.78, -18),
    sound("C12", "pours", "drip", -7),
    sound("C12", "carries", "rush", -15),
    sound("C13", "checked", "clothes", -17),
    sound("C13", "hundreds", "clothes", -18),
    rhythm(("C14", "slowed"), ("C14", 1), "step_track", 0.42, -13),
    sound("C14", "horses", "breath_out", -10),
    sound("C15", "day", "splash", -8),
    sound("C15", "day", "gasp", -13),
    rhythm(("C16", 0), ("C16", 1), "breath_out", 1.1, -11),
    sound("C16", "two", "cheer", -14),
    sound("C17", "won", "thud", -12),
    sound("C17", "four", "thud", -11),
    sound("C17", "times", "thud", -11),
    sound("C18", "almost", "breath_out", -11),
    sound("C18", 0.9, "clothes", -11),
    rhythm(("C19", "horse"), ("C19", 1), "step_track", 0.2, -12),
    sound("C19", 0.9, "rush", -10),
    sound("C20", 0.08, "drip", -12),
    rhythm(("C20", "pack"), ("C20", 1), "step_track", 0.35, -13),
]
SOUNDS = {**dict.fromkeys(("pass", "again", "far", "beside", "bare", "heat", "trough"), "trail"), **dict.fromkeys(("first", "y2", "y3", "hotday", "win", "ready", "bolt"), "park"), "y1": "street_rain",
          **dict.fromkeys(("argue", "proud", "wall", "desk"), "home"), **dict.fromkeys(("dash", "spent", "fade"), "test_track"), "legs": "trail", **dict.fromkeys(("thigh", "pore"), "body")}
