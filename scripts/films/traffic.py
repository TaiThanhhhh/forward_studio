"""Góc máy của phim "Why do phantom traffic jams happen?" (D-057). Người, xe, chuyển động: engines/closeup/films/traffic.py."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: lướt sát đường về phía bức tường đèn đỏ · trong xe: hộp bánh lao tới, bàn tay chụp lấy
    cam("c01", ("C01", 0, ("@ahead", -0.62, -2.62, 0.90), ("@ahead", -0.55, 0.0, 0.88), 50, {"fstop": 5.6}), ("C01", "does", ("@ahead", -1.6, -10.5, 0.74), ("@ahead", -0.3, 10.0, 0.92), 50, {"fstop": 5.6}), ("C01", "stop", ("@ahead", -1.6, -11.0, 0.62), ("@ahead", 0.0, 12.0, 0.9), 50, {"fstop": 5.6}),
        ("C01", "no", ("@ahead", -1.45, -8.6, 0.55), ("@ahead", 0.0, 10.0, 0.9), 50, {"fstop": 5.6})),
    cam("c01", ("C01", "no", ("@cab", 0.62, 0.72, 1.27), ("@cab", -0.08, -0.06, 1.05), 18, {"fstop": 4}), ("C01", 1, ("@cab", 0.60, 0.68, 1.22), ("@cab", -0.06, -0.06, 1.03), 19, {"fstop": 4})),
    # C02: Daniel nhoài ra cửa sổ · bay qua mấy xe đầu hàng tới con đường trống
    cam("c02", ("C02", 0, ("@dan", -1.55, 3.1, 1.42), ("dan.eyes", 0.05, 0, -0.10), 42, {"fstop": 2.8}), ("C02", "but", ("@dan", -1.35, 2.6, 1.38), ("dan.eyes", 0.05, 0, -0.08), 44, {"fstop": 2.8})),
    cam("c02", ("C02", "but", ("@dan", -0.6, 1.5, 2.35), ("@dan", -0.3, 30.0, 0.3), 28, {"fstop": 5.6}), ("C02", 1, ("@dan", -0.2, 16.5, 2.9), ("@dan", 0.2, 60.0, 0.2), 28, {"fstop": 5.6})),
    # C03: nhìn từ trên, 22 xe cuộn vào vòng · hạ xuống sát hông xe
    cam("c03", ("C03", 0, (-27.0, -13.0, 7.0), (-4.0, 6.0, 0.0), 24, {"fstop": 8}), ("C03", "twenty-two", (-26.0, -24.0, 27.0), (0, 24.0, 0), 24, {"fstop": 11}), ("C03", "empty", (-16.0, -34.0, 42.0), (0, 31.0, 0), 26, {"fstop": 11})),
    cam("c03", ("C03", "empty", ("@eye3", 0, 0, 0.1), ("@aim3", 0.0, -0.9, 0), 26, {"fstop": 4}), ("C03", 1, ("@eye3", 0, 0, -0.1), ("@aim3", 0.0, -0.7, 0.05), 28, {"fstop": 4})),
    # C04: kim đồng hồ đứng yên · vệt kẹt hiện ra, người thí nghiệm gãi đầu
    cam("c04", ("C04", 0, ("@eye4", 0, 0, 0), ("@aim4", 0, 0, 0), 24, {"fstop": 5.6}), ("C04", "but", ("@eye4", 0, 0, -0.03), ("@aim4", 0, 0, 0.02), 27, {"fstop": 5.6})),
    cam("c04", ("C04", "but", (-19.0, -4.0, 3.5), (-3.2, 4.6, 0.9), 31, {"fstop": 5.6}), ("C04", 1, (-16.2, -2.3, 2.7), (-4.3, 4.9, 1.1), 34, {"fstop": 5.6})),
    # C05: sát bàn đạp · ra ngoài: đèn phanh nháy một cái
    cam("c05", ("C05", 0, ("@cab", 0.24, 0.80, 0.66), ("@cab", -0.22, 0.83, 0.565), 30, {"fstop": 4}), ("C05", "of", ("@cab", 0.19, 0.80, 0.61), ("@cab", -0.24, 0.84, 0.555), 32, {"fstop": 4})),
    cam("c05", ("C05", "of", ("@c0", -2.1, -5.2, 0.75), ("@c0", -0.2, 0, 0.95), 42, {"fstop": 4}), ("C05", 1, ("@c0", -1.7, -4.3, 0.85), ("@c0", -0.3, 0, 0.95), 42, {"fstop": 4})),
    # C06: mắt người lái sau · (dây thần kinh) · bàn chân mới nhúc nhích
    cam("c06eye", ("C06", 0, ("@eye", 0.20, 0.78, 0.030), ("@eye", 0.030, 0, -0.020), 40, {"fstop": 3.5}), ("C06", "needs", ("@eye", 0.09, 0.42, 0.010), ("@eye", 0.012, 0, -0.012), 43, {"fstop": 3.5})),
    cam("c06nerve", ("C06", "about", (0.10, -0.6, 0.16), ("@spark", 0, 0.6, -0.10), 24, {"fstop": 5.6, "roll": -8}), ("C06", "to", (-0.08, 6.0, 0.10), ("@spark", 0, 0.6, -0.06), 25, {"fstop": 5.6, "roll": 10})),
    cam("c06foot", ("C06", "to", ("@cab", 0.24, 0.82, 0.68), ("@cab", -0.25, 0.74, 0.64), 25, {"fstop": 4}), ("C06", 1, ("@cab", 0.19, 0.82, 0.64), ("@cab", -0.25, 0.79, 0.60), 28, {"fstop": 4})),
    # C07: khoảng cách co lại · cà phê trèo lên thành ly, chị giật mình
    cam("c07", ("C07", 0, ("@c1", -2.0, 0.5, 0.62), ("@c1", 0.0, 9.0, 0.80), 30, {"fstop": 5.6}), ("C07", "so", ("@c1", -1.75, 0.9, 0.55), ("@c1", 0.0, 9.0, 0.80), 30, {"fstop": 5.6})),
    cam("c07", ("C07", "so", ("@cab", 0.27, 0.66, 0.99), ("@cab", -0.17, 0.05, 1.10), 24, {"fstop": 2.8, "focus": ("@cab", 0.0, 0.28, 0.82)}), ("C07", 1, ("@cab", 0.24, 0.62, 1.02), ("@cab", -0.18, 0.05, 1.12), 26, {"fstop": 2.8, "focus": ("lena.eyes", 0, 0, 0)})),
    # C08: mũi xe chúi · đèn đỏ hơn, gần hơn · bánh xe Daniel đứng lại
    cam("c08", ("C08", 0, ("@c3", -2.3, 3.4, 0.42), ("@c3", -0.6, 1.3, 0.50), 32, {"fstop": 4}), ("C08", "harder", ("@c3", -2.2, 3.0, 0.40), ("@c3", -0.6, 1.3, 0.48), 34, {"fstop": 4})),
    cam("c08", ("C08", "harder", ("@c6", -1.9, -6.2, 1.05), ("@c6", -0.2, 6.0, 0.85), 55, {"fstop": 4}), ("C08", "until", ("@c6", -1.8, -5.2, 0.95), ("@c6", -0.2, 6.0, 0.85), 55, {"fstop": 4})),
    cam("c08", ("C08", "until", ("@dan", -2.2, 2.7, 0.36), ("@dan", -0.95, 1.35, 0.42), 30, {"fstop": 3.5}), ("C08", "stops", ("@dan", -2.2, 2.0, 0.75), ("@dan", -0.8, 0.7, 0.90), 31, {"fstop": 3.5}),
        ("C08", 1, ("@dan", -1.95, 1.55, 1.16), ("dan.eyes", 0, 0, -0.07), 42, {"fstop": 3.5})),
    # C09: bà cháu trong xe bên cạnh · Daniel và tấm ảnh
    cam("c09", ("C09", 0, ("@fam", -2.75, 0.55, 1.45), ("@fam", -0.30, 0.50, 1.22), 27, {"fstop": 4}), ("C09", "anything", ("@fam", -2.55, 0.95, 1.47), ("@fam", -0.20, 0.25, 1.24), 28, {"fstop": 4})),
    cam("c09", ("C09", "anything", ("@cab", 0.42, 0.10, 1.40), ("@cab", -0.26, 0.10, 1.27), 28, {"fstop": 2.8}), ("C09", 1, ("@cab", 0.34, 0.12, 1.38), ("@cab", -0.28, 0.10, 1.28), 30, {"fstop": 2.8})),
    # C10: xe vàng thoát ra · xe mới mắc vào đuôi
    cam("c10", ("C10", 0, (-21.0, -10.5, 7.6), (1.0, 2.0, 0.6), 34, {"fstop": 8}), ("C10", "but", (-17.0, -9.0, 5.4), ("@yellow", -3.0, 0, 0.5), 38, {"fstop": 8})),
    cam("c10", ("C10", "but", ("@tail", -9.0, -3.6, 3.6), ("@tail", 6.0, 2.0, 0.3), 32, {"fstop": 5.6}), ("C10", 1, ("@tail", -11.0, -4.6, 5.2), ("@tail", 5.0, 2.0, 0.3), 32, {"fstop": 5.6})),
    # C11: nhìn từ trên lúc chạng vạng · người đạp xe đi cùng vệt đỏ
    cam("c11", ("C11", 0, ("@mid", -3.0, -62.0, 17.0), ("@mid", 0.0, 12.0, 0.0), 40, {"fstop": 8}), ("C11", "about", ("@mid", -1.0, -52.0, 13.5), ("@mid", 0.0, 12.0, 0.0), 40, {"fstop": 8})),
    cam("c11", ("C11", "about", ("@rider", 0.9, -5.4, 1.15), ("@rider", -0.75, 0.6, 0.98), 32, {"fstop": 4}), ("C11", 1, ("@rider", 0.6, -4.9, 1.20), ("@rider", -0.7, 0.6, 1.02), 33, {"fstop": 4})),
    # C12: ba xa lộ, cùng máy, cùng vệt đỏ
    cam("c12snow", ("C12", 0, ("@mid", -9.0, -40.0, 7.6), ("@mid", 1.5, 6.0, 0.6), 34, {"fstop": 8}), ("C12", "roll", ("@mid", -8.4, -37.0, 7.2), ("@mid", 1.5, 6.0, 0.6), 34, {"fstop": 8})),
    cam("c12coast", ("C12", "roll", ("@mid", -8.4, -37.0, 7.2), ("@mid", 1.5, 6.0, 0.6), 34, {"fstop": 8}), ("C12", "same", ("@mid", -7.8, -34.0, 6.8), ("@mid", 1.5, 6.0, 0.6), 34, {"fstop": 8})),
    cam("c12night", ("C12", "same", ("@mid", -7.8, -34.0, 6.8), ("@mid", 1.5, 6.0, 0.6), 34, {"fstop": 8}), ("C12", 1, ("@mid", -7.2, -30.5, 6.4), ("@mid", 1.5, 6.0, 0.6), 34, {"fstop": 8})),
    # C13: Daniel hiểu ra · con đường gợn như sợi dây
    cam("c13", ("C13", 0, ("@cab", 0.30, 3.3, 1.62), ("dan.eyes", 0.12, 0, -0.10), 60, {"fstop": 2.8}), ("C13", "it's", ("@cab", 0.16, 2.7, 1.56), ("dan.eyes", 0.08, 0, -0.06), 62, {"fstop": 2.8})),
    cam("c13", ("C13", "it's", ("@dan", -7.0, -16.0, 6.0), ("@dan", 0.0, 10.0, 1.0), 28, {"fstop": 8}), ("C13", 1, ("@dan", -21.0, -34.0, 17.0), ("@dan", 0.0, 22.0, 0.0), 30, {"fstop": 8})),
    # C14: ngang tầm kiến · một con nhường khoảng cách
    cam("c14", ("C14", 0, ("@flow", 0.30, -3.0, 0.72), ("@flow", -0.02, 0.4, 0.05), 32, {"fstop": 2}), ("C14", "by", ("@flow", 0.26, -2.5, 0.52), ("@flow", -0.02, 0.6, 0.08), 34, {"fstop": 2})),
    cam("c14", ("C14", "by", ("@her", -0.46, -0.98, 0.34), ("@her", 0.03, 0.05, 0.13), 38, {"fstop": 2.8}), ("C14", 1, ("@her", -0.58, -0.80, 0.27), ("@her", 0.02, 0.03, 0.14), 40, {"fstop": 2.8})),
    # C15: người lái đều tay · đèn đỏ tắt dần quanh vòng · tiếng vỗ tay
    cam("c15", ("C15", 0, ("@hood", 0, 0, 0.05), ("@face", 0, 0, 0), 34, {"fstop": 3.5}), ("C15", "cut", ("@hood", 0, 0, 0), ("@face", 0, 0, 0.03), 38, {"fstop": 3.5})),
    cam("c15", ("C15", "cut", ("@cab", -7.0, -9.0, 9.0), ("@mast", 0, -14.0, 0), 24, {"fstop": 11}), ("C15", "three", (-20.0, -36.0, 46.0), ("@mast", 0, -6.0, 0), 24, {"fstop": 11}), ("C15", "in", (-8.0, -40.0, 56.0), ("@mast", 0, -4.0, 0), 24, {"fstop": 11})),
    cam("c15", ("C15", "in", (-4.9, 3.2, 1.70), (-2.4, 8.8, 1.32), 36, {"fstop": 4}), ("C15", 1, (-4.5, 4.4, 1.62), (-2.4, 8.8, 1.38), 38, {"fstop": 4})),
    # C16: lướt ngang khoảng trống · trong xe: đèn trước nháy, hộp bánh nằm yên
    cam("c16", ("C16", 0, ("@dan", -5.2, 6.8, 1.25), ("@dan", -0.3, 6.0, 0.7), 24, {"fstop": 4}), ("C16", "and", ("@dan", -1.2, 9.4, 1.0), ("@dan", 0.0, 1.8, 0.95), 26, {"fstop": 4})),
    cam("c16", ("C16", "and", ("@cab", 0.08, -0.62, 1.47), ("@cab", 0.08, 1.2, 0.98), 21, {"fstop": 5.6}), ("C16", "fade", ("@cab", 0.07, -0.36, 1.49), ("@cab", 0.13, 0.9, 0.98), 20, {"fstop": 5.6}), ("C16", 1, ("@cab", 0.05, -0.29, 1.50), ("@cab", 0.17, 0.9, 0.80), 20, {"fstop": 5.6})),
    # C17: ô cửa sáng đèn qua kính lái · mũi giày chạm nhẹ · đèn phanh đỏ ngập khung, nối về cảnh đầu
    cam("c17", ("C17", 0, ("@cab", 0.06, -0.80, 1.36), (0.30, 10.7, 1.70), 62, {"fstop": 4}), ("C17", "just", ("@cab", 0.06, -0.62, 1.38), (0.35, 10.7, 1.74), 80, {"fstop": 4})),
    cam("c17", ("C17", "just", ("@cab", 0.24, 0.80, 0.66), ("@cab", -0.20, 0.80, 0.575), 30, {"fstop": 4}), ("C17", "of", ("@cab", 0.19, 0.80, 0.62), ("@cab", -0.22, 0.81, 0.565), 32, {"fstop": 4})),
    cam("c17", ("C17", "of", ("@lamp", 1.1, -2.5, 0.35), ("@lamp", 0.2, 0, -0.05), 34, {"fstop": 4}), ("C17", 1, ("@lamp", 0.02, -0.40, 0.03), ("@lamp", 0.05, 0, -0.01), 52, {"fstop": 4})),
]
COVERS = [("C02", 0.27, 1.0), ("C05", 0.76, 1.0), ("C11", 0.30, 1.0)]
FOLEY = [
    sound("C01", 0, "brake", -10), sound("C01", "no", "clothes", -15), sound("C02", "look", "clothes", -16), sound("C02", "none", "breath_out", -12),
    sound("C03", 0, "whoosh", -14), sound("C03", "empty", "rush", -10), sound("C04", "one", "rush", -22), sound("C04", "jam", "brake", -10), sound("C04", "appeared", "gasp", -16),
    sound("C05", "one", "clothes", -16), sound("C05", "tap", "step_belt", -13), sound("C05", "of", "brake", -11),
    sound("C06", "driver", "heart", -10), sound("C06", "about", "power_up", -9), sound("C06", "second", "snap", -16), sound("C06", "react", "step_belt", -13),
    sound("C07", "the", "rush", -16), sound("C07", "brakes", "brake", -6), sound("C07", "brakes", "gasp", -10), sound("C07", "harder", "drip", -14),
    sound("C08", "next", "brake", -10), sound("C08", "harder", "brake", -7), sound("C08", "someone", "brake", -5), sound("C08", "stops", "power_down", -16),
    sound("C09", "anything", "clothes", -16), sound("C09", "wrong", "ding", -15), sound("C09", "wrong", "breath_out", -13),
    sound("C10", "escape", "power_up", -13), sound("C10", "new", "brake", -9), sound("C10", "stuck", "brake", -7),
    sound("C11", 0, "whoosh", -15), sound("C11", "backward", "rush", -12), rhythm(("C11", "about"), ("C11", 1), "drip", 0.42, -26),
    sound("C12", 0, "whoosh", -14), sound("C12", "roll", "whoosh", -14), sound("C12", "same", "whoosh", -14),
    sound("C13", "reason", "breath_in", -12), sound("C13", "wave", "whoosh", -8), sound("C14", "packed", "clothes", -22), sound("C14", "pacing", "ding", -22),
    sound("C15", "steady", "rush", -19), sound("C15", "braking", "power_down", -13), sound("C15", "test", "cheer", -19),
    sound("C16", 0, "rush", -13), sound("C16", "tap", "step_belt", -17), sound("C16", "fade", "breath_out", -12),
    sound("C17", 0, "cheer", -24), sound("C17", "tap", "step_belt", -14), sound("C17", "the", "brake", -14),
]
SOUNDS = {"c01": "highway", "c02": "highway", "c03": "test_track", "c04": "test_track", "c05": "highway", "c06eye": "highway", "c06nerve": "body", "c06foot": "highway", "c07": "highway", "c08": "highway",
          "c09": "highway", "c10": "test_track", "c11": "highway", "c12snow": "highway", "c12coast": "highway", "c12night": "highway", "c13": "highway", "c14": "trail", "c15": "test_track", "c16": "highway", "c17": "home"}
