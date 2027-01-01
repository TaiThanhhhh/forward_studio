"""Góc máy của phim "Should You Run in the Rain, or Walk?" (D-057). Người, đồ, chuyển động: engines/closeup/films/rain.py."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01 (0–58, 1.9s): June ôm hộp bánh nhìn mưa dưới mái bạt → sát mặt đường, cô lao thẳng qua vũng nước về phía máy
    cam("c01",
        ("C01", 0, (-0.70, 0.10, 1.34), ("@june_eyes", 0.02, 0.0, -0.20), 34, {"fstop": 2.8}),
        ("C01", "run", (-0.78, 0.28, 1.36), ("@june_eyes", 0.02, 0.0, -0.18), 35, {"fstop": 2.8})),
    cam("c01",
        ("C01", "run", ("@june", 0.62, -2.35, 0.34), ("@june", 0.0, 0.0, 0.86), 27, {"fstop": 4.0}),
        ("C01", 1, ("@june", 0.50, -2.70, 0.46), ("@june", 0.0, 0.0, 0.92), 27, {"fstop": 4.0})),

    # C02 (58–184, 4.2s): Trước mặt June, mưa xiên dần → ngang má cô: từng vệt mưa quất thẳng vào mặt
    cam("c02",
        ("C02", 0, ("@june", 0.24, -1.35, 1.48), ("@june_eyes", 0.0, 0.0, -0.04), 28, {"fstop": 3.2}),
        ("C02", "slant", ("@june", 0.14, -1.00, 1.50), ("@june_eyes", 0.0, 0.0, -0.02), 26, {"fstop": 2.8})),
    cam("c02",
        ("C02", "slant", ("@june", -1.55, -0.95, 1.52), ("@june_eyes", 0.0, -0.10, -0.04), 36, {"fstop": 3.2}),
        ("C02", 1, ("@june", -1.20, -0.75, 1.50), ("@june_eyes", 0.0, -0.08, -0.02), 36, {"fstop": 3.2})),

    # C03 (184–318, 4.5s): Rơi cùng giọt mưa to từ mây xuống → ngước từ vỉa hè lên các vệt mưa thẳng đứng
    cam("c03",
        ("C03", 0, ("@drop3", -0.34, -0.62, 0.08), ("@drop3", 0.0, 0.0, -0.02), 45, {"fstop": 2.8}),
        ("C03", "straight", ("@drop3", -0.28, -0.52, 0.05), ("@drop3", 0.0, 0.0, -0.02), 42, {"fstop": 2.8})),
    cam("c03",
        ("C03", "straight", (1.85, -3.20, 0.58), (0.35, 1.20, 2.40), 26, {"fstop": 4.0}),
        ("C03", 1, (1.55, -2.65, 0.72), (0.35, 1.20, 1.65), 28, {"fstop": 4.0})),

    # C04 (318–431, 3.8s): Chạy ngang với June rồi đứng lại để mưa dựng thẳng → cận má June chạm giọt mưa từ bên cạnh
    cam("c04",
        ("C04", 0, ("@cam4", 0, 0, 0), ("@june", 0.0, 0.0, 1.18), 30, {"fstop": 3.5}),
        ("C04", "sideways", ("@cam4", 0, 0, 0), ("@june", 0.0, 0.0, 1.20), 30, {"fstop": 3.5})),
    cam("c04",
        ("C04", "sideways", ("@june", -0.58, -0.82, 1.50), ("@june_eyes", -0.02, 0.0, -0.04), 52, {"fstop": 2.4}),
        ("C04", 1, ("@june", -0.46, -0.68, 1.50), ("@june_eyes", -0.01, 0.0, -0.03), 55, {"fstop": 2.4})),

    # C05 (431–575, 4.8s): Trái Đất lao ngang qua ánh sao rơi thẳng → đồi đêm, ống kính đồng nghiêng theo
    cam("c05",
        ("C05", 0, ("@earth", 0.6, -6.6, 1.2), ("@earth", 0.3, 0.0, 0.25), 28, {"fstop": 11.0}),
        ("C05", "stars", ("@earth", 1.9, -5.4, 0.7), ("@earth", 0.45, 0.0, 0.25), 28, {"fstop": 11.0})),
    cam("c05_scope",
        ("C05", "stars", (0.70, -2.15, 0.95), ("@scope", 0.05, 0.0, 0.25), 28, {"fstop": 5.6}),
        ("C05", 1, (0.35, -1.90, 0.85), ("@scope", 0.08, 0.0, 0.30), 28, {"fstop": 5.6})),

    # C06 (575–727, 5.1s): Sau lưng Bradley (không lộ mặt!) nhìn lên cờ đỉnh cột buồm xoay → thấp sát mặt sông thấy sao vẽ vòng
    cam("c06",
        ("C06", 0, (-3.05, -6.10, 1.75), (0.0, 0.60, 2.15), 27, {"fstop": 5.6}),
        ("C06", "Earth", (-2.35, -5.10, 1.70), (0.05, 0.60, 2.45), 27, {"fstop": 5.6})),
    cam("c06_orbit",
        ("C06", "Earth", (1.2, -11.0, 3.8), (1.7, -0.6, 0.0), 28, {"fstop": 11.0}),
        ("C06", 1, (3.2, -10.2, 3.0), (2.1, -0.6, 0.0), 29, {"fstop": 11.0})),

    # C07 (727–796, 2.3s): June lúng túng dưới cây nhỏ giọt → macro giọt mưa thấm lên nắp hộp bánh
    cam("c07",
        ("C07", 0, (-0.42, 3.05, 1.38), ("@june_eyes", 0.05, 0.0, -0.14), 36, {"fstop": 3.5}),
        ("C07", "wetter", (-0.28, 3.35, 1.36), ("@june_eyes", 0.02, 0.0, -0.12), 38, {"fstop": 3.5})),
    cam("c07",
        ("C07", "wetter", ("@box", 0.26, -0.68, 0.44), ("@box", 0.0, 0.0, 0.05), 48, {"fstop": 2.8}),
        ("C07", 1, ("@box", 0.20, -0.56, 0.38), ("@box", 0.0, 0.0, 0.05), 50, {"fstop": 2.8})),

    # C08 (796–957, 5.4s > 5.2s → 3 góc!): Dàn phun nước xưởng thử → cửa cuốn mở ra mưa thật → cận cân treo & bảng kẹp
    cam("c08",
        ("C08", 0, (-3.6, -4.8, 3.8), (0.0, 3.2, 1.4), 26, {"fstop": 5.6}),
        ("C08", "real", (-2.6, -3.4, 2.2), (0.0, 2.6, 1.2), 28, {"fstop": 4.5})),
    cam("c08_rain",
        ("C08", "real", ("@tester", 0.75, -2.70, 1.25), ("@tester", 0.0, 0.0, 1.05), 28, {"fstop": 4.0}),
        ("C08", "changed", ("@tester", 0.45, -3.10, 1.35), ("@tester", 0.0, 0.0, 1.05), 28, {"fstop": 4.0})),
    cam("c08",
        ("C08", "changed", ("@scale", -0.55, -2.95, 0.10), ("@scale", 0.0, 0.0, 0.02), 32, {"fstop": 4.5}),
        ("C08", 1, ("@scale", -0.15, -2.55, 0.05), ("@scale", 0.0, 0.0, 0.02), 32, {"fstop": 4.5})),

    # C09 (957–1107, 5.0s): Sau lưng hai nhà khí tượng (trùm mũ, không lộ mặt) → toàn cảnh đường chạy, một người lao đi
    cam("c09",
        ("C09", 0, (-0.15, -3.60, 1.52), (0.0, 0.40, 1.28), 32, {"fstop": 4.0}),
        ("C09", "one", (0.25, -3.20, 1.50), (0.0, 1.20, 1.25), 32, {"fstop": 4.0})),
    cam("c09",
        ("C09", "one", (1.25, -4.8, 2.25), (-0.2, 10.0, 1.05), 26, {"fstop": 5.6}),
        ("C09", 1, (1.45, -3.5, 2.35), (-0.1, 14.0, 1.00), 26, {"fstop": 5.6})),

    # C10 (1107–1241, 4.5s): Hai áo nỉ ướt sũng nhỏ nước xuống hai ống đong → cận hai mực nước chênh nhau 40%
    cam("c10",
        ("C10", 0, (-0.55, -2.35, 1.62), ("@jars", 0.0, 0.0, 0.42), 32, {"fstop": 5.6}),
        ("C10", "soaked", (-0.25, -2.05, 1.45), ("@jars", 0.0, 0.0, 0.30), 32, {"fstop": 5.6})),
    cam("c10",
        ("C10", "soaked", (0.20, -1.52, 1.20), ("@jars", 0.0, 0.0, 0.10), 31, {"fstop": 5.6}),
        ("C10", 1, (0.03, -1.32, 1.14), ("@jars", 0.0, 0.0, 0.07), 31, {"fstop": 5.6})),

    # C11 (1241–1334, 3.1s): Từ trên nhìn xuống tóc & vai sẫm ướt → từ trước ngực thấy mặt trước áo thấm nước
    cam("c11",
        ("C11", 0, ("@june", 0.55, -0.85, 2.75), ("@june_eyes", 0.0, 0.08, -0.18), 32, {"fstop": 4.0}),
        ("C11", "two", ("@june", 0.42, -0.68, 2.52), ("@june_eyes", 0.0, 0.06, -0.16), 34, {"fstop": 4.0})),
    cam("c11",
        ("C11", "two", ("@june", -0.42, -1.85, 1.38), ("@june_chest", 0.0, 0.0, 0.14), 34, {"fstop": 3.2}),
        ("C11", 1, ("@june", -0.32, -1.62, 1.42), ("@june_chest", 0.0, 0.0, 0.15), 36, {"fstop": 3.2})),

    # C12 (1334–1458, 4.1s): Rơi cùng giọt mưa xuống đỉnh đầu June chờ đèn đỏ → macro vai áo hứng mưa nhịp đều
    cam("c12",
        ("C12", 0, ("@drop12", -0.28, -0.46, 0.24), ("@june_eyes", 0.0, 0.0, 0.12), 34, {"fstop": 3.5}),
        ("C12", "every", ("@june", -0.36, -0.92, 2.28), ("@june_eyes", 0.0, 0.0, 0.04), 34, {"fstop": 3.5})),
    cam("c12",
        ("C12", "every", ("@june", -0.58, -1.08, 1.66), ("@june_eyes", -0.04, 0.0, -0.14), 38, {"fstop": 2.8}),
        ("C12", 1, ("@june", -0.48, -0.96, 1.62), ("@june_eyes", -0.03, 0.0, -0.12), 40, {"fstop": 2.8})),

    # C13 (1458–1561, 3.4s): Luồn giữa ngàn giọt mưa đứng yên → macro ngón tay June chạm một giọt treo
    cam("c13",
        ("C13", 0, (1.15, -2.55, 1.48), ("@june_eyes", 0.0, 0.0, -0.08), 30, {"fstop": 2.8}),
        ("C13", "frozen", (0.52, -1.95, 1.44), ("@june_eyes", 0.0, 0.0, -0.04), 30, {"fstop": 2.4})),
    cam("c13",
        ("C13", "frozen", ("@touch", -1.20, -0.34, 0.08), ("@touch", 0.10, 0.20, 0.04), 32, {"fstop": 3.5, "focus": ("@touch", 0.0, -0.03, 0.0)}),
        ("C13", 1, ("@touch", -1.02, -0.28, 0.07), ("@touch", 0.08, 0.17, 0.03), 33, {"fstop": 3.5, "focus": ("@touch", 0.0, -0.03, 0.0)})),

    # C14 (1561–1666, 3.5s): Lùi trước mặt June bước xuyên bức màn mưa → từ trong đường hầm rỗng nhìn dọc bóng người
    cam("c14",
        ("C14", 0, ("@june", 0.34, -2.10, 1.38), ("@june_eyes", 0.0, 0.0, -0.14), 30, {"fstop": 8.0}),
        ("C14", "tunnel", ("@june", 0.28, -1.85, 1.42), ("@june_eyes", 0.0, 0.0, -0.12), 30, {"fstop": 8.0})),
    cam("c14",
        ("C14", "tunnel", (0.16, 20.55, 1.28), (0.02, 16.0, 0.95), 34, {"fstop": 8.0}),
        ("C14", 1, (0.05, 20.05, 1.24), (0.02, 16.0, 0.96), 34, {"fstop": 8.0})),

    # C15 (1666–1761, 3.2s): Lao theo các giọt bóng ma phía trước đập vào ngực áo → qua vai nhìn cửa vàng sau màn mưa
    cam("c15",
        ("C15", 0, (0.68, 12.15, 1.40), ("@june_chest", 0.0, 0.0, 0.08), 32, {"fstop": 11.0}),
        ("C15", "your", (0.60, 12.95, 1.38), ("@june_chest", 0.0, 0.0, 0.08), 34, {"fstop": 11.0})),
    cam("c15",
        ("C15", "your", (0.58, 15.92, 1.56), (-2.15, 11.80, 1.28), 30, {"fstop": 3.5}),
        ("C15", 1, (0.48, 15.65, 1.52), (-2.25, 11.80, 1.26), 32, {"fstop": 3.5})),

    # C16 (1761–1914, 5.1s): Quét ngang 3 làn đi/chạy bộ/nước rút → lướt ngang 3 ngực áo ướt như nhau trước cửa vàng
    cam("c16",
        ("C16", 0, ("@cam16", 0, 0, 0), ("@mid16", 0.0, 0.0, 1.00), 19, {"fstop": 4.5}),
        ("C16", "same", ("@cam16", 0, 0, 0), ("@mid16", 0.0, 0.0, 1.00), 19, {"fstop": 4.5})),
    cam("c16",
        ("C16", "same", (-0.28, 1.75, 1.42), (-0.03, -3.0, 0.92), 21, {"fstop": 8.0}),
        ("C16", 1, (0.24, 1.55, 1.40), (0.03, -3.0, 0.92), 21, {"fstop": 8.0})),

    # C17 (1914–2021, 3.6s): Lướt qua cột đèn chia 2 June (đi vs chạy) → nhìn từ trên xuống hai mái đầu
    cam("c17",
        ("C17", 0, (-1.25, -4.45, 1.52), (-0.25, 0.80, 1.24), 26, {"fstop": 4.0}),
        ("C17", "saves", (0.55, -4.85, 1.50), (-0.35, -0.80, 1.26), 26, {"fstop": 4.0})),
    cam("c17",
        ("C17", "saves", (-0.35, -1.60, 5.40), (-0.45, -1.40, 1.25), 24, {"fstop": 5.6}),
        ("C17", 1, (-0.35, -1.90, 5.10), (-0.45, -1.80, 1.25), 24, {"fstop": 5.6})),

    # C18 (2021–2149, 4.3s): Gió bão ven biển, cờ căng ngang → bám sát June chạy ngang tốc độ gió cùng túi giấy
    cam("c18",
        ("C18", 0, ("@june", -2.95, -2.35, 1.28), ("@june_eyes", 0.4, 0.0, -0.18), 26, {"fstop": 4.0}),
        ("C18", "match", ("@june", -1.95, -2.45, 1.32), ("@june_eyes", 0.2, 0.0, -0.16), 28, {"fstop": 4.0})),
    cam("c18",
        ("C18", "match", ("@june", 0.0, -2.85, 1.38), ("@june_eyes", 0.0, 0.0, -0.14), 30, {"fstop": 3.5}),
        ("C18", 1, ("@june", 0.0, -2.45, 1.42), ("@june_eyes", 0.0, 0.0, -0.10), 32, {"fstop": 3.5})),

    # C19 (2149–2272, 4.1s): Nhìn ngang thấy June nghiêng người từ cổ chân → sát mặt đường khi giày lao qua vũng nước
    cam("c19",
        ("C19", 0, ("@june", 1.42, -0.66, 1.08), ("@june_chest", 0.0, 0.0, -0.12), 21, {"fstop": 3.5}),
        ("C19", "go", ("@june", 1.36, -0.84, 1.02), ("@june_chest", 0.0, 0.0, -0.14), 21, {"fstop": 3.5})),
    cam("c19",
        ("C19", "go", ("@june", 0.95, -1.70, 0.24), ("@june", -0.02, 0.10, 0.34), 52, {"fstop": 4.0}),
        ("C19", 1, ("@june", 0.80, -1.95, 0.22), ("@june", -0.02, 0.08, 0.34), 52, {"fstop": 4.0})),

    # C20 (2272–2400, 4.3s): Nhìn thẳng từ trên so sánh bóng lưng ông cúi người vs người đi thẳng → cận nước chảy vào cổ áo
    cam("c20",
        ("C20", 0, ("@bent", 0.65, -0.45, 4.40), ("@bent", 0.65, 0.0, 1.15), 28, {"fstop": 5.6}),
        ("C20", "bigger", ("@bent", 0.65, -0.35, 3.85), ("@bent", 0.65, 0.0, 1.15), 28, {"fstop": 5.6})),
    cam("c20",
        ("C20", "bigger", ("@bent", -0.82, 0.72, 1.72), ("@bent", 0.0, -0.22, 1.24), 38, {"fstop": 3.2}),
        ("C20", 1, ("@bent", -0.72, 0.62, 1.66), ("@bent", 0.0, -0.20, 1.22), 40, {"fstop": 3.2})),

    # C21 (2400–2476, 2.5s): Trong hành lang ấm, kéo từ chiếc bánh sinh nhật mở nắp xuống thấp qua nụ cười June ra cửa mưa lặp về C01
    cam("c21",
        ("C21", 0, (-0.14, -1.55, 1.66), ("@cake", 0.0, 0.0, 0.18), 32, {"fstop": 3.5}),
        ("C21", "just", (-0.28, -1.68, 1.62), ("@june_eyes", 0.04, 0.0, -0.10), 32, {"fstop": 3.5})),
    cam("c21",
        ("C21", "just", (-0.16, -2.60, 1.52), (0.06, 0.30, 1.32), 26, {"fstop": 4.0}),
        ("C21", 1, (-0.10, -2.90, 1.52), (0.06, 0.30, 1.32), 26, {"fstop": 4.0})),
]

COVERS = [("C14", 0.40, 1.0), ("C12", 0.88, 1.0), ("C11", 0.60, 1.0)]

FOLEY = [
    sound("C01", 0, "clothes", -14),
    sound("C01", "run", "step_wet", -5),
    rhythm(("C01", "run"), ("C01", 1), "step_wet", 0.30, -9),
    rhythm(("C02", 0), ("C02", "slant"), "step_wet", 0.32, -10),
    sound("C02", "slant", "whoosh", -11),
    sound("C03", 0, "whoosh", -13),
    sound("C03", "down", "drip", -10),
    sound("C04", "running", "whoosh", -12),
    rhythm(("C04", 0), ("C04", "sideways"), "step_wet", 0.32, -11),
    sound("C04", "sideways", "drip", -10),
    sound("C05", "starlight", "power_up", -14),
    sound("C05", "lean", "whoosh", -12),
    sound("C06", "lean", "clothes", -14),
    sound("C06", "circles", "drip", -14),
    sound("C07", 0, "drip", -10),
    sound("C07", "wetter", "breath_out", -13),
    sound("C08", "first", "rush", -14),
    sound("C08", "real", "clank", -10),
    sound("C08", "changed", "snap", -11),
    rhythm(("C09", "ran"), ("C09", 1), "step_wet", 0.32, -10),
    sound("C10", 0, "squeeze", -9),
    rhythm(("C10", 0), ("C10", "forty"), "drip", 0.36, -12),
    sound("C10", "forty", "ding", -12),
    rhythm(("C11", 0), ("C11", 1), "step_wet", 0.32, -10),
    sound("C11", "two", "clothes", -13),
    sound("C12", "head", "drip", -9),
    rhythm(("C12", "every"), ("C12", 1), "drip", 0.30, -11),
    sound("C13", "frozen", "power_down", -9),
    sound("C13", "midair", "drip", -14),
    rhythm(("C14", "walk"), ("C14", 1), "step_road", 0.55, -13),
    sound("C14", "tunnel", "snap", -15),
    sound("C15", "every", "whoosh", -12),
    rhythm(("C15", "ends"), ("C15", 1), "drip", 0.24, -13),
    rhythm(("C16", "walk"), ("C16", "same"), "step_road", 0.32, -12),
    sound("C17", 0, "rush", -8),
    sound("C17", "saves", "breath_out", -11),
    sound("C18", "strong", "rush", -7),
    rhythm(("C18", "match"), ("C18", 1), "step_wet", 0.34, -11),
    sound("C18", "speed", "power_down", -14),
    sound("C19", "lean", "clothes", -13),
    rhythm(("C19", "go"), ("C19", 1), "step_wet", 0.28, -9),
    sound("C20", "bigger", "drip", -11),
    sound("C20", "target", "shiver", -11),
    sound("C21", 0, "squeeze", -11),
    sound("C21", "just", "cheer", -18),
]

SOUNDS = {
    "c01": "street_rain",
    "c02": "street_rain",
    "c03": "street_rain",
    "c04": "street_rain",
    "c05": "skyfall",
    "c06": "riverside",
    "c07": "street_rain",
    "c08": "rain_rig",
    "c09": "street_rain",
    "c10": "home",
    "c11": "street_rain",
    "c12": "street_rain",
    "c13": "default",
    "c14": "default",
    "c15": "default",
    "c16": "default",
    "c17": "street_rain",
    "c18": "street_rain",
    "c19": "street_rain",
    "c20": "street_rain",
    "c21": "home",
    "c05_scope": "park", "c06_orbit": "moon", "c08_rain": "street_rain",
}
