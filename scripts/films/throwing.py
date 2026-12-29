"""D-057 — phim "góc ném tốt nhất không phải 45°": góc máy, bìa, tiếng động. Sân khấu: engines/closeup/films/throwing*.py."""

from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01 bay ngay sau quả tạ · nó rơi trước lá cờ, Kayla ở xa · mặt cô xịu xuống
    cam("c01", ("C01", 0, ("@ball", 0.30, 1.75, -0.32), ("@ball", -0.10, -0.6, 0.10), 30, {"fstop": 5.6}), ("C01", "angle", ("@ball", 0.30, 1.30, 0.75), ("@ball", 0.0, -1.2, -0.25), 32, {"fstop": 5.6})),
    cam("c01", ("C01", "angle", ("@land", 0.55, -2.30, 0.42), ("@land", 0.02, 1.2, 0.72), 40, {"fstop": 4, "focus": ("@land", 0, 0, 0)}), ("C01", 0.78, ("@land", 0.42, -1.95, 0.32), ("@land", 0.0, 0.8, 0.38), 40, {"fstop": 4, "focus": ("@land", 0, 0, 0)})),
    cam("c01", ("C01", 0.78, (0.55, -2.55, 1.42), ("kay.eyes", 0, 0, -0.03), 58, {"fstop": 2.8}), ("C01", 1, (0.48, -2.30, 1.44), ("kay.eyes", 0, 0, -0.03), 58, {"fstop": 2.8})),
    # C02 lướt theo viên phấn trên bảng · viên giấy bay đúng theo đường cong · Kayla chép, gạch chân, gật đầu
    cam("c02draw", ("C02", 0, ("@tip", 0.62, -0.62, -0.10), ("@tip", -0.10, 0, -0.02), 36, {"fstop": 4, "focus": ("@tip", 0, 0, 0)}), ("C02", "class", ("@tip", 0.55, -1.05, -0.02), ("@tip", -0.16, 0, -0.04), 34, {"fstop": 4, "focus": ("@tip", 0, 0, 0)})),
    cam("c02toss", ("C02", "class", (-0.35, -5.35, 1.62), (-1.00, 1.8, 1.22), 26, {"fstop": 5.6, "focus": ("@ball", 0, 0, 0)}), ("C02", "forty-five", (-0.55, -3.9, 1.66), (-1.05, 1.8, 1.24), 27, {"fstop": 5.6, "focus": ("@ball", 0, 0, 0)}), ("C02", 0.71, (-0.45, -2.5, 1.60), (-0.72, 1.8, 1.12), 27, {"fstop": 5.6, "focus": ("@ball", 0, 0, 0)}), chip=[0.5, 0.16]),
    cam("c02note", ("C02", 0.71, (0.80, -3.40, 1.18), (0.25, -4.34, 0.96), 36, {"fstop": 4, "focus": ("@page", 0, 0, 0)}), ("C02", 1, (0.62, -3.36, 1.20), (0.26, -4.42, 1.03), 38, {"fstop": 4, "focus": ("kay.eyes", 0, 0, 0)}), chip=[0.5, 0.16]),
    # C03 một đường lướt qua ba người ném nối nhau · Kayla đo góc bằng hai ngón tay
    cam("c03a", ("C03", 0, (-1.90, 2.10, 1.18), (0.0, -0.55, 1.42), 30, {"fstop": 4}), ("C03", "shot", (-1.15, 2.25, 1.24), (0.0, -0.95, 1.72), 30, {"fstop": 4})),
    cam("c03b", ("C03", "shot", (-1.15, 2.25, 1.24), (0.0, -0.55, 1.45), 30, {"fstop": 4}), ("C03", "putters", (-0.45, 2.35, 1.30), (0.0, -0.95, 1.78), 30, {"fstop": 4})),
    cam("c03c", ("C03", "putters", (-0.45, 2.35, 1.30), (0.0, -0.55, 1.48), 30, {"fstop": 4}), ("C03", "at", (0.65, 2.45, 1.40), (0.0, -1.7, 2.35), 30, {"fstop": 4})),
    cam("c03seat", ("C03", "at", (9.05, -2.05, 1.52), (0, -4.6, 2.60), 27, {"fstop": 5.6, "focus": ("@hand", 0, 0, 0)}), ("C03", 1, (8.75, -2.15, 1.50), (0, -4.5, 2.55), 28, {"fstop": 5.6, "focus": ("@hand", 0, 0, 0)}), chip=[0.5, 0.12]),
    # C04 sương sớm, lướt sau lưng · phấn trên cổ, quả tạ trên tay như quả táo · nét bút vẽ dốc hơn · thước mở 20 inch
    cam("c04", ("C04", 0, (1.55, 2.60, 1.35), (0.10, -1.0, 1.22), 32, {"fstop": 4}), ("C04", "told", (0.80, 2.15, 1.55), (0.05, -1.0, 1.28), 32, {"fstop": 4})),
    cam("c04", ("C04", "told", (-1.15, 0.72, 1.62), ("@ball", 0.12, 0.12, 0.16), 42, {"fstop": 2.8, "focus": ("@ball", 0, 0, 0)}), ("C04", "aim", (-1.02, 0.42, 1.52), ("@ball", 0.08, 0.08, 0.12), 44, {"fstop": 2.8, "focus": ("@ball", 0, 0, 0)})),
    cam("c04", ("C04", "aim", (-0.55, -0.62, 1.22), ("@pen", 0.10, 0, 0.02), 50, {"fstop": 4, "focus": ("@pen", 0, 0, 0)}), ("C04", "gain", (-0.20, -0.72, 1.20), (-0.40, -1.86, 1.00), 46, {"fstop": 4, "focus": ("@pen", 0, 0, 0)})),
    cam("c04", ("C04", "gain", (-0.62, 0.55, 1.42), ("@tape", 0.02, 0.10, 0.0), 40, {"fstop": 4, "focus": ("@tape", 0, 0, 0)}), ("C04", 1, (-0.48, 0.34, 1.38), ("@tape", 0.0, 0.10, 0.0), 40, {"fstop": 4, "focus": ("@ball", 0, 0, 0)})),
    # C05 hai bóng người trước mặt trời · đầu bút gạch rồi vẽ cánh tay · bàn tay trên vai, lắc đầu
    cam("c05", ("C05", 0, (-1.30, -3.30, 0.92), (0.05, 0, 0.98), 36, {"fstop": 4}), ("C05", "future", (-0.45, -2.90, 1.08), (0.05, 0, 1.00), 36, {"fstop": 4})),
    cam("c05", ("C05", "future", (-0.56, 0.02, 1.16), ("@page", 0, 0, 0), 38, {"fstop": 5.6, "focus": ("@tip", 0, 0, 0)}), ("C05", "told", (-0.50, 0.10, 1.05), ("@tip", 0, 0, 0), 42, {"fstop": 5.6, "focus": ("@tip", 0, 0, 0)})),
    cam("c05", ("C05", "told", (0.62, -1.95, 1.42), (0.06, 0, 1.18), 38, {"fstop": 4}), ("C05", 1, (0.35, -2.30, 1.36), (0.06, 0, 1.14), 38, {"fstop": 4})),
    # C06 quả tạ lăn tới chạm giày, sách trên gối · mắt cô nhìn bên này bên kia
    cam("c06", ("C06", 0, ("@shoe", -0.75, -1.05, 0.26), ("@shoe", 0.08, 0.10, 0.14), 40, {"fstop": 4, "focus": ("@shoe", 0, 0, 0)}), ("C06", "right", ("@shoe", -0.55, -1.00, 0.38), ("@shoe", 0.10, 0.10, 0.19), 40, {"fstop": 4, "focus": ("@shoe", 0, 0, 0)})),
    cam("c06", ("C06", "right", (2.32, 0.10, 1.02), ("kay.eyes", 0, 0, -0.05), 46, {"fstop": 2.8}), ("C06", 1, (2.16, 0.02, 1.00), ("kay.eyes", 0, 0, -0.05), 48, {"fstop": 2.8})),
    # C07 từ mũi giày lên quả tạ · nhìn xuống bảy nấc sáng · hai đường cong · hai chỗ chạm đất cách nhau 9 cm · gấp lại
    cam("c07", ("C07", 0, (1.15, -2.05, 0.28), (0.02, -0.55, 0.35), 34, {"fstop": 4}), ("C07", "leaves", (1.35, -2.45, 0.95), (0.0, -0.62, 1.15), 32, {"fstop": 4}), ("C07", "seven", (0.95, -2.25, 1.75), ("@ball", 0, 0.12, -0.12), 34, {"fstop": 4})),
    cam("c07", ("C07", "seven", (0.62, -1.75, 3.35), ("@ball", -0.02, 0.05, -0.75), 30, {"fstop": 5.6}), ("C07", "which", (0.42, -1.62, 3.60), ("@ball", -0.02, 0.05, -0.80), 30, {"fstop": 5.6})),
    cam("c07", ("C07", "which", (15.4, 3.9, 1.5), (0.0, -8.0, 3.7), 23, {"fstop": 8}), ("C07", "it", (15.0, 3.5, 1.7), (0.0, -8.2, 3.7), 23, {"fstop": 8})),
    cam("c07", ("C07", "it", ("@land", 1.05, -0.25, 0.30), ("@land", 0, 0.05, 0.10), 45, {"fstop": 5.6}), ("C07", "forty-two", ("@land", 0.95, -0.15, 0.26), ("@land", 0, 0.05, 0.09), 45, {"fstop": 5.6})),
    cam("c07", ("C07", "forty-two", (10.0, 5.0, 1.5), (0.0, -6.3, 3.6), 24, {"fstop": 8}), ("C07", 1, (9.3, 5.2, 1.35), (0.0, -6.2, 3.6), 24, {"fstop": 8})),
    # C08 bàn tay phấn trước hai đường sáng còn hở · vai và ngực hoá kính, cơ giật như vừa tỉnh
    cam("c08", ("C08", 0, (0.42, 0.62, 1.60), ("@palm", 0.02, -0.4, 0.02), 34, {"fstop": 4, "focus": ("@palm", 0, 0, 0)}), ("C08", "your", (0.26, 0.42, 1.56), ("@palm", 0.02, -0.4, 0.03), 36, {"fstop": 4, "focus": ("@palm", 0, 0, 0)})),
    cam("c08", ("C08", "your", (-0.62, -1.18, 1.34), (-0.24, -0.16, 1.32), 40, {"fstop": 4}), ("C08", 1, (-0.66, -0.88, 1.42), (-0.17, -0.10, 1.29), 42, {"fstop": 4})),
    # C09 cánh tay song song nòng pháo · khói, viên bi · nòng ngẩng từng nấc, viên giữa đi xa nhất
    cam("c09", ("C09", 0, (0.62, -0.62, 1.16), ("@fist", -0.12, 0, 0.0), 40, {"fstop": 5.6, "focus": ("@fist", 0, 0, 0)}), ("C09", "cannon", (1.22, -0.22, 0.96), ("@gun", -0.10, 0, 0.0), 42, {"fstop": 5.6, "focus": ("@gun", 0, 0, 0)})),
    cam("c09", ("C09", "cannon", ("@gun", 0.24, -0.40, 0.045), ("@gun", 0.03, 0, 0.0), 44, {"fstop": 6.3, "focus": ("@gun", 0, 0, 0)}), ("C09", "just", ("@gun", 0.16, -0.36, 0.060), ("@gun", 0.03, 0, 0.0), 44, {"fstop": 6.3, "focus": ("@gun", 0, 0, 0)})),
    cam("c09", ("C09", "just", (1.95, -0.72, 1.02), (1.80, 0.62, 0.90), 34, {"fstop": 8, "focus": ("@mid", 0, 0, 0)}), ("C09", 1, (1.72, -0.60, 1.06), (1.80, 0.62, 0.92), 34, {"fstop": 8, "focus": ("@mid", 0, 0, 0)})),
    # C10 từ bàn chân sau lên tới tay · mũi tên dài phía trước · đẩy lên: mũi tên ngắn, người loạng choạng
    cam("c10a", ("C10", 0, (-1.45, 0.75, 0.34), ("kay.ankleR", 0, -0.10, 0.18), 34, {"fstop": 5.6}), ("C10", "pushes", (-1.75, 0.0, 0.95), ("kay.chest", 0, 0.05, -0.18), 34, {"fstop": 5.6}), ("C10", "harder", (-1.75, -0.75, 1.36), ("@ball", 0, 0.16, -0.05), 36, {"fstop": 5.6})),
    cam("c10a", ("C10", "harder", (-2.75, -1.75, 1.30), ("@ball", 0.0, -0.10, -0.18), 32, {"fstop": 5.6}), ("C10", "than", (-2.45, -1.95, 1.34), ("@ball", 0.0, -0.18, -0.16), 32, {"fstop": 5.6})),
    cam("c10b", ("C10", "than", (-0.95, -2.75, 1.10), (-0.08, -0.05, 1.62), 34, {"fstop": 5.6}), ("C10", 1, (-0.70, -2.55, 1.18), (-0.08, -0.05, 1.70), 35, {"fstop": 5.6})),
    # C11 dọc ghế, bốn bánh tạ · ngực và tay trong như kính · qua đầu: hai bánh, thanh run
    cam("c11bench", ("C11", 0, (0.10, -1.70, 0.62), (1.50, 0.35, 0.78), 34, {"fstop": 4}), ("C11", "bench", (0.42, -1.40, 0.88), (1.52, 0.30, 0.76), 34, {"fstop": 4})),
    cam("c11bench", ("C11", "bench", (0.98, -0.62, 1.32), (1.52, 0.42, 0.62), 36, {"fstop": 5.6}), ("C11", "than", (1.05, -0.42, 1.38), (1.53, 0.42, 0.64), 38, {"fstop": 5.6})),
    cam("c11press", ("C11", "than", (-0.55, -2.35, 0.55), (0.10, -0.2, 1.42), 32, {"fstop": 4}), ("C11", 1, (-0.25, -2.55, 0.72), (0.10, -0.2, 1.40), 32, {"fstop": 4})),
    # C12 ba cú, mỗi cú dốc hơn, sát bàn tay · ba vệt dài ngắn cùng lúc · quả dốc nhất gần như treo trên đầu ngón
    cam("c12a", ("C12", 0, ("@hand", -0.92, -0.42, -0.10), ("@hand", 0, -0.05, 0.0), 40, {"fstop": 4}), ("C12", 0.14, ("@hand", -0.88, -0.46, -0.06), ("@hand", 0, -0.12, 0.03), 40, {"fstop": 4})),
    cam("c12b", ("C12", 0.14, ("@hand", -0.88, -0.46, -0.16), ("@hand", 0, -0.08, 0.02), 40, {"fstop": 4}), ("C12", 0.29, ("@hand", -0.84, -0.50, -0.14), ("@hand", 0, -0.10, 0.08), 40, {"fstop": 4})),
    cam("c12c", ("C12", 0.29, ("@hand", -0.84, -0.50, -0.26), ("@hand", 0, -0.05, 0.05), 40, {"fstop": 4}), ("C12", "slower", ("@hand", -0.80, -0.54, -0.26), ("@hand", 0, -0.05, 0.12), 40, {"fstop": 4})),
    cam("c12fly", ("C12", "slower", (-8.4, -1.6, 1.5), (0, -2.9, 2.7), 32, {"fstop": 8}), ("C12", "your", (-8.8, -2.0, 1.7), (0, -3.5, 2.9), 32, {"fstop": 8})),
    cam("c12hang", ("C12", "your", (-0.72, -1.50, 1.42), ("@hand", 0.04, 0.10, -0.02), 34, {"fstop": 4, "focus": ("@hand", 0, 0, 0)}), ("C12", 1, (-0.62, -1.36, 1.46), ("@hand", 0.04, 0.10, 0.0), 35, {"fstop": 4, "focus": ("@hand", 0, 0, 0)})),
    # C13 hạ tay ngắm · giày xoay nghiến trong vòng · cú đẩy · bay sau bóng, bóng ma của cú đầu ở phía trên
    cam("c13aim", ("C13", 0, (0.95, -2.15, 1.42), ("kay.eyes", 0.05, -0.10, 0.02), 42, {"fstop": 3.2, "focus": ("kay.eyes", 0, 0, 0)}), ("C13", "lower", (0.80, -1.95, 1.40), ("kay.eyes", 0.05, -0.10, 0.0), 43, {"fstop": 3.2, "focus": ("kay.eyes", 0, 0, 0)})),
    cam("c13", ("C13", "lower", ("@shoe", -0.72, -0.85, 0.16), ("@shoe", 0, 0, 0.05), 38, {"fstop": 4}), ("C13", "and", ("@shoe", -0.58, -0.78, 0.14), ("@shoe", 0, -0.02, 0.04), 40, {"fstop": 4})),
    cam("c13", ("C13", "and", (-1.35, -2.70, 1.05), (0.0, -0.25, 1.38), 32, {"fstop": 4}), ("C13", "speed", (-1.15, -2.55, 1.30), (0.0, -0.70, 1.85), 32, {"fstop": 4})),
    cam("c13", ("C13", "speed", ("@ball", -0.55, 1.90, 0.10), ("@ball", 0.05, -1.4, 0.42), 28, {"fstop": 5.6}), ("C13", 0.80, ("@ball", -0.45, 1.75, 0.55), ("@ball", 0.05, -1.0, 0.28), 28, {"fstop": 5.6}), ("C13", 1, ("@land", -0.62, 2.10, 0.72), ("@land", 0, 0.2, 0.10), 30, {"fstop": 5.6})),
    # C14 vòng quanh người ném biên · bay cùng bóng qua đầu hậu vệ · ván giậm · bay phẳng, cát bắn
    cam("c14a", ("C14", 0, (2.45, 1.35, 1.15), (0, 0, 1.36), 33, {"fstop": 4}), ("C14", "near", (1.35, -2.75, 1.20), (0, -0.05, 1.45), 33, {"fstop": 4})),
    cam("c14a", ("C14", "near", ("@ball", 0.62, 2.05, 0.10), ("@ball", 0, -2.0, -0.05), 30, {"fstop": 5.6}), ("C14", "long", ("@ball", 0.42, 1.55, 0.35), ("@ball", 0, -1.6, -0.12), 30, {"fstop": 5.6})),
    cam("c14b", ("C14", "long", ("@board", -1.25, -2.05, 0.28), ("@board", 0, 0.35, 0.72), 28, {"fstop": 4}), ("C14", "even", ("@board", -1.75, -2.75, 0.34), ("@body", 0, 0.25, -0.05), 28, {"fstop": 4})),
    cam("c14b", ("C14", "even", ("@pit", -2.6, -2.6, 0.42), ("@body", 0, 0.1, -0.10), 32, {"fstop": 4}), ("C14", 1, ("@pit", -1.95, -2.75, 0.36), ("@body", 0, -0.1, -0.22), 32, {"fstop": 4})),
    # C15 cậu bé loạng choạng · gõ khuỷu tay · đẩy bằng cả người
    cam("c15", ("C15", 0, (0.55, -2.75, 0.66), (-0.22, 0, 0.82), 34, {"fstop": 4}), ("C15", "aim", (0.38, -2.45, 0.62), (-0.24, 0, 0.84), 34, {"fstop": 4})),
    cam("c15", ("C15", "aim", (-0.10, -1.35, 0.74), ("@elbow", 0.05, 0, 0.12), 38, {"fstop": 3.2, "focus": ("@elbow", 0, 0, 0)}), ("C15", "push", (-0.22, -1.22, 0.68), ("@elbow", 0.05, 0, 0.13), 40, {"fstop": 3.2, "focus": ("@elbow", 0, 0, 0)})),
    cam("c15", ("C15", "push", (0.62, -3.15, 0.34), (-0.15, 0, 0.66), 33, {"fstop": 4}), ("C15", 1, (0.45, -2.75, 0.30), (-0.12, 0.1, 0.60), 34, {"fstop": 4})),
    # C16 khẩu pháo 45° · Kayla ẩy nó sang bên, cười · khung cuối khớp khung đầu
    cam("c16", ("C16", 0, (1.75, -2.10, 0.42), (0, -0.25, 0.72), 34, {"fstop": 4}), ("C16", "if", (1.35, -2.45, 0.62), (0, -0.20, 0.74), 34, {"fstop": 4})),
    cam("c16", ("C16", "if", (0.35, -3.35, 1.10), (-0.12, 0, 1.02), 36, {"fstop": 4}), ("C16", "human", (0.22, -2.45, 1.38), ("kay.eyes", 0.04, 0, -0.18), 40, {"fstop": 4, "focus": ("kay.eyes", 0, 0, 0)}), ("C16", 0.86, (0.18, -2.05, 1.44), ("kay.eyes", 0.02, 0, -0.10), 42, {"fstop": 4, "focus": ("kay.eyes", 0, 0, 0)})),
    cam("c16end", ("C16", 0.86, (0.95, 1.75, 1.62), (0.0, -0.45, 1.42), 30, {"fstop": 5.6}), ("C16", 1, ("@ball", 0.30, 1.75, -0.32), ("@ball", -0.10, -0.6, 0.10), 30, {"fstop": 5.6})),
]
COVERS = [("C03", 0.6, 1.0), ("C04", 0.6, 1.0), ("C09", 0.5, 1.0)]
FOLEY = [
    sound("C01", 0, "whoosh", -10), sound("C01", "angle", "step_road", -8), sound("C01", "throw", "breath_out", -14),
    sound("C02", 0, "clothes", -18), sound("C02", "class", "whoosh", -15), sound("C02", "forty-five", "snap", -14),
    sound("C03", "shot", "breath_in", -13), sound("C03", "release", "whoosh", -9), sound("C03", "thirty-eight", "step_road", -11),
    sound("C04", "told", "clothes", -16), sound("C04", "aim", "squeeze", -14), sound("C04", "twenty", "ding", -18),
    sound("C05", "partner", "clothes", -17), sound("C05", "not", "snap", -15),
    sound("C06", 0, "clank", -14), sound("C06", "right", "breath_out", -14),
    sound("C07", "leaves", "whoosh", -12), sound("C07", "seven", "power_up", -18), sound("C07", "forty-two", "step_road", -10),
    sound("C08", "rest", "clothes", -16), sound("C08", "body", "heart", -15),
    sound("C09", "cannon", "clank", -12), sound("C09", "strong", "whoosh", -8), sound("C09", "angle", "step_road", -13),
    sound("C10", "pushes", "squeeze", -12), sound("C10", "harder", "breath_out", -11), sound("C10", "up", "clothes", -15),
    sound("C11", "bench", "clank", -13), sound("C11", "more", "squeeze", -14), sound("C11", "overhead", "breath_out", -11),
    sound("C12", "steeper", "whoosh", -13), sound("C12", "slower", "power_down", -16), sound("C12", "leaves", "clothes", -15),
    sound("C13", "lower", "breath_in", -13), sound("C13", "extra", "whoosh", -9), sound("C13", "wins", "step_road", -10),
    sound("C14", "throw-ins", "whoosh", -11), rhythm(("C14", "long"), ("C14", "even"), "step_track", 0.30, -14), sound("C14", "lower", "step_snow", -10),
    sound("C15", "heavy", "squeeze", -14), sound("C15", "lower", "breath_out", -12), sound("C15", "hard", "whoosh", -9),
    sound("C16", "perfect", "ding", -19), sound("C16", "human", "breath_out", -13),
]
SOUNDS = {
    **dict.fromkeys(("c01", "c03a", "c03b", "c03c", "c03seat", "c04", "c05", "c06", "c07", "c10a", "c10b", "c12a", "c12b", "c12c", "c12fly", "c12hang", "c13aim", "c13", "c14a", "c14b", "c15", "c16end"), "stadium"),
    **dict.fromkeys(("c02draw", "c02toss", "c02note"), "museum"),
    **dict.fromkeys(("c08",), "body"),
    **dict.fromkeys(("c09", "c16"), "fort"),
    **dict.fromkeys(("c11bench", "c11press"), "gym"),
}
