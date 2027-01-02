"""Góc máy, bìa, tiếng động của `icefall` ("What Should You Do If You Fall Through Ice?"). Khung cuối (C21) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, rhythm, sound

REAL = {}
OPEN = ((0.75, -2.90, 1.35), (0.0, -0.05, 0.05), 32, {"fstop": 6})
FACE = ((0.13, -1.06, 0.35), (0.0, -0.20, 0.22), 34, {"fstop": 5})
LIP = ((-0.62, 0.50, 0.13), (0.06, 1.28, 0.0), 30, {"fstop": 8})

CAMS = [
    # C01: vừa rơi xuống, nước bắn, mũ trôi -> máy ở trong hố chìm xuống dưới mặt nước
    cam("broke", ("C01", 0, *OPEN), ("C01", "wont", (0.52, -2.35, 1.02), (0.0, -0.10, 0.10), 32, {"fstop": 6})),
    cam("broke", ("C01", "wont", (0.70, 0.10, 0.34), (0.0, -0.24, 0.16), 30, {"fstop": 6}), ("C01", 1, (0.52, 0.16, -0.03), (0.0, -0.22, 0.02), 30, {"fstop": 6})),
    # C02: dưới nước nhìn lên, ủng đạp -> theo bọt khí lên miệng hố sáng
    cam("boots", ("C02", 0, (0.80, -1.25, -1.55), (0.0, -0.05, -0.72), 26, {"fstop": 8}), ("C02", "before", (0.58, -0.98, -1.95), (0.0, 0.02, -0.70), 26, {"fstop": 8}), ("C02", 1, (0.34, 0.28, -0.75), (0.10, 0.42, 0.0), 26, {"fstop": 8})),
    # C03: từ miệng hố nhìn vào bờ theo hàng dấu chân -> chó kéo dây sủa -> sau lưng chó nhìn ra hố
    cam("shore", ("C03", 0, (0.75, 1.70, 0.42), (-0.55, 10.2, 0.45), 40, {"fstop": 8}), ("C03", "people", (0.55, 2.60, 0.60), (-0.62, 10.2, 0.45), 40, {"fstop": 8})),
    cam("shore", ("C03", "people", (0.25, 8.65, 0.42), ("@dog", 0, 0.12, -0.06), 34, {"fstop": 5}), ("C03", "die", (0.02, 8.80, 0.40), ("@dog", 0, 0.12, -0.04), 34, {"fstop": 5}), soft=14),
    cam("shore", ("C03", "die", (-1.95, 12.05, 1.10), (-0.35, 4.0, 0.12), 32, {"fstop": 8}), ("C03", 1, (-1.70, 11.70, 1.02), (-0.28, 4.0, 0.10), 32, {"fstop": 8})),
    # C04: cận mặt, cú hít mạnh -> lao vào ngực
    cam("gasp", ("C04", 0, ("@dive", 0, 0, 0), ("@face", 0, 0, 0), 34, {"fstop": 5}), ("C04", "stop", ("@dive", 0, 0, 0), ("@door", 0, 0, 0.05), 34, {"fstop": 7}), ("C05", 0, ("@dive", 0, 0, 0), ("@door", 0, 0, 0), 34, {"fstop": 14})),
    # C05: hai lá phổi bung theo cơ hoành -> trong khí quản, chỗ chia hai
    cam("lungs", ("C05", 0, ("@dive", 0, 0, 0), (0, 0, -0.15), 34, {"fstop": 11}), ("C05", "grab", ("@dive", 0.25, 0, 0.10), (0, 0, -0.35), 34, {"fstop": 11})),
    cam("airway", ("C05", "grab", ("@fly", 0, 0, 0), ("@fork", 0, 0, 0), 26, {"fstop": 11}), ("C05", 1, ("@fly", 0, 0, 0), ("@fork", 0, 0, 0), 26, {"fstop": 11})),
    # C06: ngang mặt nước, nước liếm cằm rồi môi
    cam("chin", ("C06", 0, (0.30, -0.32, 0.055), ("@lips", 0, 0.03, 0.02), 32, {"fstop": 6}), ("C06", 1, (0.08, -0.24, 0.015), ("@lips", 0, 0.03, 0.02), 34, {"fstop": 6}), soft=12),
    # C07: chỉ thở
    cam("calm", ("C07", 0, (0.34, -1.50, 0.46), (0.0, -0.20, 0.20), 34, {"fstop": 5}), ("C08", 0, *FACE)),
    # C08: mở mắt, máy vòng quanh -> theo cánh tay, lao vào cẳng tay
    cam("calm", ("C08", 0, *FACE), ("C08", "now", ("@dive", 0, 0, 0), (-0.06, -0.36, 0.16), 34, {"fstop": 6}), ("C08", "good", ("@dive", 0, 0, 0), ("@door", 0, 0, 0.0), 34, {"fstop": 8}), ("C09", 0, ("@dive", 0, 0, 0), ("@door", 0, 0, 0), 34, {"fstop": 14})),
    # C09: bắp cơ co chậm dần -> ngoài: ngón găng ướt không khép nổi
    cam("forearm", ("C09", 0, ("@dive", 0, 0, 0), (0, 0, 0.05), 34, {"fstop": 11}), ("C09", "listening", ("@dive", 0.35, 0, 0.15), (0, 0, 0.05), 34, {"fstop": 11})),
    cam("turn", ("C09", "listening", (-0.52, -1.28, 0.20), (-0.24, -0.77, 0.047), 42, {"fstop": 7}), ("C10", 0, (-0.58, -1.36, 0.27), (-0.22, -0.75, 0.067), 40, {"fstop": 7})),
    # C10: xoay người trong hố -> nhìn qua vai: dấu chân về bờ -> mép băng dày
    cam("turn", ("C10", 0, (-0.58, -1.36, 0.27), (-0.20, -0.72, 0.08), 40, {"fstop": 7}), ("C10", "because", (-0.78, -1.48, 0.62), (-0.08, -0.26, 0.10), 36, {"fstop": 7})),
    cam("turn", ("C10", "because", (-1.30, -1.25, 1.30), (0.15, 2.00, 0.05), 28, {"fstop": 8}), ("C10", "held", (-1.05, -0.85, 1.12), (0.12, 2.00, 0.05), 28, {"fstop": 8})),
    cam("turn", ("C10", "held", (-0.70, 0.36, 0.20), (0.04, 1.26, 0.02), 30, {"fstop": 8}), ("C10", 1, *LIP)),
    # C11: chống tay leo thẳng -> mép vỡ, rơi lại, mảng băng lật úp
    cam("climb", ("C11", 0, *LIP), ("C11", "climb", (-0.74, 0.44, 0.24), (0.03, 1.22, 0.14), 28, {"fstop": 8})),
    cam("climb", ("C11", "climb", (1.15, 2.75, 0.72), (0.0, 1.05, 0.14), 32, {"fstop": 6}), ("C11", 1, (0.98, 2.55, 0.62), (0.0, 0.98, 0.10), 32, {"fstop": 6})),
    # C12: dưới nước nhìn ngang, chân buông thẳng -> nằm ngang
    cam("kick", ("C12", 0, (2.15, 0.62, -0.95), (0.0, 0.70, -0.62), 26, {"fstop": 8}), ("C12", "lying", (1.90, 0.40, -0.62), (0.0, 0.48, -0.38), 26, {"fstop": 8})),
    cam("kick", ("C12", "lying", (1.15, -0.95, -0.66), ("@feet", 0, 0.30, 0.0), 26, {"fstop": 8}), ("C12", 1, (0.66, -0.16, -0.16), (0.0, 0.50, -0.10), 26, {"fstop": 8}), soft=24),
    # C13: ngang mặt băng, trườn sấp lên -> cùng khung: hải cẩu
    cam("slide", ("C13", 0, ("@glide", 1.55, 1.05, 0.20), ("@glide", 0, -0.12, 0.04), 30, {"fstop": 7}), ("C13", "like", ("@glide", 1.45, 0.95, 0.16), ("@glide", 0, 0.05, 0.02), 30, {"fstop": 7})),
    cam("seal", ("C13", "like", (-1.75, -0.95, 0.30), ("@seal", 0, -0.10, 0.02), 30, {"fstop": 7}), ("C13", 1, (-1.55, -1.35, 0.30), ("@seal", 0, -0.10, 0.02), 30, {"fstop": 7}), soft=16),
    # C14: nằm thở dốc -> nhổm gối, vết nứt chạy dưới gối
    cam("prone", ("C14", 0, (0.50, 4.55, 0.26), ("@head", 0, -0.10, -0.03), 34, {"fstop": 5}), ("C14", "dont", (0.34, 4.35, 0.24), ("@head", 0, -0.10, -0.02), 34, {"fstop": 5}), soft=24),
    cam("prone", ("C14", "dont", (1.50, 3.05, 0.42), ("@knee", -0.12, 0.10, 0.04), 30, {"fstop": 8}), ("C14", 1, (1.28, 2.80, 0.46), ("@knee", -0.10, 0.06, 0.02), 30, {"fstop": 8})),
    # C15: nhìn từ dưới băng trong: hai đế ủng, nứt toả -> cả người nằm trải, nứt đứng yên
    cam("soles", ("C15", 0, (0.22, -0.95, -1.15), (0.0, -0.04, 0.0), 30, {"fstop": 9}), ("C15", "weight", (0.16, -0.72, -0.98), (0.0, -0.04, 0.0), 30, {"fstop": 9})),
    cam("spread", ("C15", "weight", (0.30, -0.35, -2.55), (0.0, 0.30, 0.0), 26, {"fstop": 9}), ("C15", "small", (0.20, -0.10, -2.25), (0.0, 0.30, 0.0), 26, {"fstop": 9}), ("C15", 1, (0.10, 0.02, -0.55), (0.0, 0.25, 0.0), 26, {"fstop": 9})),
    # C16: từ trên cao: lăn ra xa hố -> bò về theo dấu chân
    cam("roll", ("C16", 0, (1.30, 0.70, 3.30), (-0.02, 2.65, 0.05), 28, {"fstop": 8}), ("C16", "crawl", (1.05, 1.20, 3.05), (-0.02, 3.25, 0.05), 28, {"fstop": 8})),
    cam("crawl", ("C16", "crawl", (-1.45, 6.10, 1.15), ("@man", 0, 0.10, -0.06), 32, {"fstop": 6}), ("C16", 1, (-1.10, 6.05, 0.92), ("@man", 0, 0.10, -0.04), 32, {"fstop": 6}), soft=16),
    # C17: hoàng hôn, hai tay dài trên băng, má tựa tay áo -> lại gần tay áo
    cam("hold", ("C17", 0, (1.05, 3.85, 1.02), ("@man", 0, 0, 0.02), 32, {"fstop": 6}), ("C17", "ice", (0.70, 3.25, 0.66), ("@man", 0, 0.06, 0.02), 34, {"fstop": 6})),
    cam("hold", ("C17", "ice", (-0.78, 2.72, 0.40), ("@head", 0, 0.05, -0.02), 36, {"fstop": 5}), ("C18", 0, ("@cuff", -0.13, 0.30, 0.13), ("@cuff", 0, 0, 0), 38, {"fstop": 8}), soft=8),
    # C18: cận sợi vải, kim băng mọc nối tay áo với mặt băng
    cam("sleeve", ("C18", 0, ("@seam", 0.60, -4.10, 1.90), ("@seam", 0, 0.20, 0.25), 40, {"fstop": 9}), ("C18", 1, ("@seam", 0.10, -2.60, 1.05), ("@seam", 0, 0.05, 0.12), 42, {"fstop": 9})),
    # C19: đêm, chó sủa -> người hàng xóm chạy tới, đèn pin quét -> quét qua ống kính
    cam("night", ("C19", 0, (0.35, 8.55, 0.44), ("@dog", 0, 0.12, -0.04), 32, {"fstop": 5}), ("C19", "another", (0.10, 8.45, 0.46), ("@dog", 0, 0.12, 0.0), 32, {"fstop": 5}), soft=14),
    cam("night", ("C19", "another", (-0.70, 8.35, 0.86), ("@mara", 0, 0, -0.38), 30, {"fstop": 6}), ("C19", 1, (-0.25, 8.75, 0.90), ("@mara", -0.10, 0, -0.22), 32, {"fstop": 6}), soft=14),
    # C20: nhà gỗ: lửa, người quấn chăn -> đồng hồ -> đầu chó trên bàn chân
    cam("cabin", ("C20", 0, (-1.35, -2.30, 1.28), (0.42, 0.15, 0.82), 27, {"fstop": 7}), ("C20", "ten", (-1.12, -2.08, 1.22), (0.40, 0.15, 0.82), 27, {"fstop": 7})),
    cam("cabin", ("C20", "ten", (0.62, -1.42, 1.28), ("@man", -0.10, 0, 0.10), 32, {"fstop": 5}), ("C20", "one", (0.48, -1.34, 1.30), ("@man", -0.10, 0, 0.10), 32, {"fstop": 5, "nth": 2}), soft=24),
    cam("cabin", ("C20", "one", (0.95, -1.95, 0.42), ("@feet", -0.05, -0.10, 0.10), 32, {"fstop": 6, "nth": 2}), ("C20", 1, ("@cup", 0.30, -0.62, 0.12), ("@cup", 0, 0, 0.06), 34, {"fstop": 6})),
    # C21: sáng hôm sau, mặt hồ phẳng lại, người khác bước ra -> trở về góc đầu, băng nứt
    cam("morning", ("C21", 0, (-0.55, -1.30, 1.95), (0.0, 4.2, 0.40), 30, {"fstop": 8}), ("C21", "looks", (0.30, -2.20, 1.55), (0.0, 1.6, 0.25), 31, {"fstop": 8}), ("C21", 1, *OPEN)),
]

COVERS = [("C01", 0.35, 1.0, "YOU HAVE 1 HOUR"), ("C12", 0.45, 1.0, "DON'T CLIMB"), ("C15", 0.75, 1.0, "DON'T STAND UP")]
FOLEY = [
    sound("C01", 0.0, "splash", -5),
    sound("C01", 0.08, "gasp", -9),
    sound("C01", "broke", "snap", -7),
    sound("C01", 0.94, "whoosh", -14),
    sound("C02", 0.02, "bubbles", -9),
    sound("C02", "before", "bubbles", -13),
    rhythm(("C03", 0.1), ("C03", 1), "step_snow", 0.45, -21),
    sound("C04", 0.02, "splash", -9),
    sound("C04", "gasp", "gasp", -5),
    sound("C05", "lungs", "breath_in", -7),
    rhythm(("C05", 0), ("C05", 1), "heart", 0.45, -14),
    sound("C05", "their", "breath_out", -10),
    sound("C06", "face", "drip", -13),
    sound("C06", "under", "splash", -16),
    sound("C07", "first", "breath_in", -12),
    sound("C07", "breathe", "breath_out", -9),
    sound("C08", "passes", "breath_out", -12),
    sound("C09", "cold", "squeeze", -11),
    sound("C09", "stop", "shiver", -11),
    sound("C10", "around", "splash", -14),
    sound("C10", "behind", "clothes", -13),
    sound("C11", "climb", "squeeze", -11),
    sound("C11", "straight", "snap", -4),
    sound("C11", "up", "splash", -6),
    rhythm(("C12", "legs"), ("C12", "flat"), "bubbles", 0.5, -12),
    sound("C12", "lying", "splash", -11),
    sound("C13", "pull", "splash", -6),
    sound("C13", "slide", "clothes", -9),
    sound("C13", "like", "splash", -10),
    sound("C14", 0.05, "breath_out", -11),
    sound("C14", "stand", "snap", -5),
    sound("C15", "feet", "snap", -9),
    sound("C15", "weight", "clothes", -14),
    sound("C16", "roll", "step_snow", -9),
    rhythm(("C16", "crawl"), ("C16", 1), "step_snow", 0.62, -12),
    sound("C17", "lay", "clothes", -11),
    sound("C17", "keep", "breath_out", -13),
    sound("C18", "freeze", "squeeze", -12),
    sound("C18", "hold", "snap", -18),
    rhythm(("C19", 0.1), ("C19", "hear"), "step_snow", 0.36, -13),
    rhythm(("C20", 0), ("C20", 1), "clank", 1.0, -27),
    sound("C21", 0.05, "rush", -19),
    rhythm(("C21", "the"), ("C21", "again"), "step_snow", 0.75, -14),
    sound("C21", "again", "snap", -6),
]
SOUNDS = {**dict.fromkeys(("broke", "gasp", "chin", "calm", "turn", "climb", "slide", "prone", "roll", "crawl", "hold", "shore", "night", "morning"), "street_snow"),
          **dict.fromkeys(("boots", "kick", "soles", "spread", "seal"), "riverside"), **dict.fromkeys(("lungs", "airway", "forearm", "sleeve"), "body"), "cabin": "home"}
