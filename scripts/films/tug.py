"""Góc máy, bìa, âm thanh cho phim Blender 'tug' (Can the Stronger Team Lose at Tug of War?)."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01 (3.1s): Hook — lướt dọc dây từ Priya trên thảm cao su qua ruy băng đỏ tới bố, rồi cắt thấp ngang băng thấy giày trượt & bố giật mình
    cam("c01",
        ("C01", 0, (-3.05, -2.12, 1.12), ("@mid", -0.22, 0.0, -0.10), 24, {"fstop": 5.0}),
        ("C01", "team", (-2.80, -2.05, 1.04), ("@mid", -0.10, 0.0, -0.08), 24, {"fstop": 5.0})),
    cam("c01",
        ("C01", "team", (0.65, -2.95, 0.38), ("@dad_feet", -0.05, 0.0, 0.56), 28, {"fstop": 4.0}),
        ("C01", 1, (0.30, -2.65, 0.34), ("@dad_feet", -0.10, 0.0, 0.50), 30, {"fstop": 4.0})),

    # C02 (3.1s): 3 VS 3 — tua lại trước khi kéo, lướt qua 3 ông bố tự tin rồi cắt sang 3 đứa trẻ (kết ở Priya)
    cam("c02",
        ("C02", 0, (-0.55, -2.35, 1.40), ("@dad_row", 0.0, 0.0, -0.10), 28, {"fstop": 4.2}),
        ("C02", "three", (-0.20, -2.35, 1.42), ("@dad_row", 0.0, 0.0, -0.06), 28, {"fstop": 4.2, "nth": 2})),
    cam("c02",
        ("C02", "three", (0.40, -2.05, 1.02), ("@kid_row", 0.0, 0.0, -0.10), 30, {"fstop": 3.8, "nth": 2}),
        ("C02", 1, (0.10, -1.65, 0.96), ("priya.eyes", 0.0, 0.0, -0.16), 34, {"fstop": 3.5})),

    # C03 (4.8s): Dây không quyết định được — macro sợi dây căng ở ruy băng đỏ, rồi kéo xa cân xứng thấy 2 mũi tên bằng nhau
    cam("c03",
        ("C03", 0, (0.0, -0.78, 0.72), ("@ribbon", 0.0, 0.0, 0.0), 50, {"fstop": 2.8}),
        ("C03", "pulls", (0.0, -1.05, 0.76), ("@ribbon", 0.0, 0.0, 0.02), 46, {"fstop": 3.2})),
    cam("c03",
        ("C03", "pulls", (0.0, -4.70, 0.98), ("@ribbon", 0.0, 0.0, 0.04), 30, {"fstop": 4.5}),
        ("C03", 1, (0.0, -5.25, 1.02), ("@ribbon", 0.0, 0.0, 0.02), 30, {"fstop": 5.0})),

    # C04 (2.4s): Không phải do tay — cận tay bố gồng nhưng vẫn trôi, rồi cắt sang mắt Priya nhìn xuống chân
    cam("c04",
        ("C04", 0, (0.55, -2.25, 1.18), ("dad.eyes", 0.0, 0.0, -0.12), 45, {"fstop": 2.8}),
        ("C04", "what", (0.28, -1.85, 1.15), ("dad.eyes", 0.0, 0.0, -0.10), 48, {"fstop": 2.8})),
    cam("c04",
        ("C04", "what", (-0.42, -1.45, 0.92), ("priya.eyes", 0.0, 0.0, -0.04), 48, {"fstop": 2.8}),
        ("C04", 1, (-0.30, -1.30, 0.88), ("priya.eyes", 0.0, 0.0, -0.03), 50, {"fstop": 2.8})),

    # C05 (6.2s > 5.2s -> 3 góc!): Olympic 1908 — lịch sử thật, CHỈ quay từ sau lưng/xa/bàn tay & giày!
    cam("c05",
        ("C05", 0, (-5.8, -5.2, 1.95), ("@mid", 0.0, 0.0, 0.05), 28, {"fstop": 5.6}),
        ("C05", "Liverpool", (-4.8, -4.4, 1.65), ("@mid", 0.0, 0.0, 0.05), 30, {"fstop": 5.6})),
    cam("c05",
        ("C05", "Liverpool", (-5.4, -2.1, 0.82), ("@pol_line", 0.5, 0.0, -0.15), 32, {"fstop": 4.5}),
        ("C05", "pulled", (-4.8, -1.9, 0.72), ("@pol_line", 0.8, 0.0, -0.25), 34, {"fstop": 4.5})),
    cam("c05",
        ("C05", "pulled", (-1.5, -8.8, 3.10), ("@mid", 0.0, 0.0, 0.05), 26, {"fstop": 6.3}),
        ("C05", 1, (-2.8, -9.2, 3.40), ("@mid", -0.5, 0.0, 0.05), 26, {"fstop": 6.3})),

    # C06 (4.8s): Đội Mỹ chỉ vào đôi giày cảnh sát (từ sau vai, rồi macro vành sắt quanh gót)
    cam("c06",
        ("C06", 0, (0.95, -2.30, 1.52), (0.02, 0.33, 0.92), 28, {"fstop": 3.5}),
        ("C06", "policemen's", (0.80, -2.00, 1.40), (0.10, 0.36, 0.82), 28, {"fstop": 3.5})),
    cam("c06",
        ("C06", "policemen's", (0.98, -0.02, 0.24), ("@heels", 0.0, 0.0, 0.02), 40, {"fstop": 4.0}),
        ("C06", 1, (0.80, 0.26, 0.13), ("@heels", 0.0, 0.0, -0.03), 42, {"fstop": 4.0})),

    # C07 (4.2s): Trọng tài gõ bút chì kiểm tra đế giày, rồi chúi xuống khe hở đế–mặt xỉ
    cam("c07",
        ("C07", 0, (-0.30, -1.06, 1.16), ("@boot_hand", 0.0, 0.0, 0.04), 38, {"fstop": 4.5}),
        ("C07", "but", (-0.16, -0.86, 1.08), ("@boot_hand", 0.0, 0.0, 0.03), 40, {"fstop": 4.5})),
    cam("c07_dig",
        ("C07", "but", (-0.62, -0.74, 0.20), ("@heel", 0.05, 0.0, 0.05), 34, {"fstop": 5.0}),
        ("C07", 1, (-0.46, -0.50, 0.11), ("@heel", 0.05, 0.0, 0.0), 36, {"fstop": 5.0})),

    # C08 (5.8s > 5.2s -> 3 góc!): Vi mô băng — mạng tinh thể trật tự, lớp trên lỏng lẻo, đế giày da trượt ngang
    cam("c08_feet",
        ("C08", 0, (1.10, -1.20, 0.20), ("@shoe", 0.0, 0.0, 0.03), 36, {"fstop": 4.0}),
        ("C08", "top", (0.92, -0.92, 0.12), ("@shoe", 0.0, 0.0, 0.0), 38, {"fstop": 4.0})),
    cam("c08",
        ("C08", "top", (-0.25, -2.75, 0.95), ("@ice_top", 0.0, 0.0, 0.02), 32, {"fstop": 9.0}),
        ("C08", "so", (0.05, -2.35, 0.55), ("@ice_top", 0.0, 0.0, 0.06), 32, {"fstop": 9.0})),
    cam("c08",
        ("C08", "so", (0.30, -2.05, 0.30), ("@ice_top", 0.0, 0.0, 0.08), 32, {"fstop": 9.0}),
        ("C08", 1, (0.10, -1.85, 0.26), ("@ice_top", 0.0, 0.0, 0.06), 32, {"fstop": 9.0})),

    # C09 (4.2s): Vi mô cao su — lún vào từng đỉnh nhám và bám chặt phát sáng ấm
    cam("c09",
        ("C09", 0, (-0.30, -3.15, 0.86), ("@peaks", 0.0, 0.0, 0.16), 30, {"fstop": 9.0}),
        ("C09", "tiny", (-0.12, -2.55, 0.50), ("@peaks", 0.0, 0.0, 0.04), 32, {"fstop": 9.0})),
    cam("c09",
        ("C09", "tiny", (0.24, -1.55, 0.30), ("@peaks", 0.18, 0.0, -0.02), 34, {"fstop": 8.0}),
        ("C09", 1, (0.10, -1.35, 0.27), ("@peaks", 0.12, 0.0, -0.02), 34, {"fstop": 8.0})),

    # C10 (4.5s): Bố trượt dài trên băng về phía trẻ con đang bước lùi vững vàng trên cao su
    cam("c10",
        ("C10", 0, (-1.65, -1.85, 0.92), ("@dads_slide", 0.0, 0.0, 0.08), 32, {"fstop": 4.0}),
        ("C10", "toward", (-1.10, -2.10, 0.88), ("@dads_slide", -0.15, 0.0, 0.06), 34, {"fstop": 4.0})),
    cam("c10",
        ("C10", "toward", (0.25, -2.15, 0.86), ("priya.eyes", 0.0, 0.0, -0.06), 40, {"fstop": 3.2}),
        ("C10", 1, (-0.45, -1.95, 0.88), ("priya.eyes", 0.0, 0.0, -0.05), 42, {"fstop": 3.2})),

    # C11 (3.0s): Tái đấu trên cỏ — dây vụt về phía bố, rồi cận Priya ngơ ngác trên cỏ
    cam("c11",
        ("C11", 0, (-3.05, -2.30, 1.20), ("@ribbon", -0.05, 0.0, -0.02), 24, {"fstop": 5.0}),
        ("C11", "on", (-2.85, -2.35, 1.12), ("@ribbon", 0.0, 0.0, 0.0), 24, {"fstop": 5.0})),
    cam("c11",
        ("C11", "on", (0.75, -1.55, 0.82), ("priya.eyes", 0.0, 0.0, -0.05), 45, {"fstop": 2.8}),
        ("C11", 1, (0.65, -1.35, 0.78), ("priya.eyes", 0.0, 0.0, -0.04), 48, {"fstop": 2.8})),

    # C12 (4.9s): Nặng hơn -> nhiều điểm tiếp xúc thực dưới đế giày hơn
    cam("c12",
        ("C12", 0, (0.10, -4.30, 1.02), (0.05, 0.0, 0.90), 32, {"fstop": 4.2}),
        ("C12", "presses", (0.02, -3.70, 0.98), (0.05, 0.0, 0.86), 32, {"fstop": 4.2})),
    cam("c12_micro",
        ("C12", "presses", (0.20, -2.75, 0.62), ("@peaks", 0.0, 0.0, 0.06), 32, {"fstop": 9.0}),
        ("C12", 1, (-0.10, -2.25, 0.42), ("@peaks", 0.0, 0.0, 0.0), 32, {"fstop": 9.0})),

    # C13 (3.9s): Giải vô địch — cân đội rồi kéo đồng bộ trên thảm dài (chip WEIGH-IN)
    cam("c13",
        ("C13", 0, (-1.30, -5.95, 1.16), ("@scale_spot", 0.0, 0.0, 0.34), 34, {"fstop": 3.5}),
        ("C13", "before", (-1.25, -5.55, 1.18), ("@scale_spot", 0.0, 0.0, 0.34), 34, {"fstop": 3.5})),
    cam("c13",
        ("C13", "before", (3.75, -3.30, 1.80), ("@match_mid", -0.35, 0.0, 0.0), 26, {"fstop": 5.6}),
        ("C13", 1, (3.40, -3.40, 1.66), ("@match_mid", -0.35, 0.0, 0.0), 26, {"fstop": 5.6})),

    # C14 (3.4s): Priya đấu anh trai trên cùng bãi cỏ, rồi cận mắt lóe ý tưởng
    cam("c14",
        ("C14", 0, (0.30, -4.40, 1.08), (0.10, 0.0, 0.80), 28, {"fstop": 4.0}),
        ("C14", "same", (0.15, -4.05, 1.02), (0.05, 0.0, 0.80), 28, {"fstop": 4.0})),
    cam("c14",
        ("C14", "same", (0.25, -1.25, 0.88), ("priya.eyes", 0.0, 0.0, -0.02), 50, {"fstop": 2.4}),
        ("C14", 1, (0.12, -1.02, 0.86), ("priya.eyes", 0.0, 0.0, -0.02), 54, {"fstop": 2.4})),

    # C15 (4.7s): Phòng toán Oxford — CHỈ quay lưng, vai và bàn tay, KHÔNG lộ mặt nhà nghiên cứu!
    cam("c15",
        ("C15", 0, (0.14, -2.20, 1.46), ("@puppets", 0.0, 0.0, 0.08), 28, {"fstop": 4.5}),
        ("C15", "found", (0.10, -1.85, 1.38), ("@puppets", 0.0, 0.0, 0.05), 30, {"fstop": 4.5})),
    cam("c15",
        ("C15", "found", (0.0, -1.65, 1.12), ("@puppets", 0.0, 0.0, -0.02), 30, {"fstop": 3.8}),
        ("C15", 1, (-0.04, -1.48, 1.10), ("@puppets", 0.0, 0.0, -0.02), 32, {"fstop": 3.8})),

    # C16 (5.8s > 5.2s -> 3 góc!): Match cut từ rối gỗ -> Priya nới dây -> chân anh trai bung trượt
    cam("c16_puppets",
        ("C16", 0, (0.0, -1.65, 1.12), ("@puppets", 0.0, 0.0, -0.02), 30, {"fstop": 3.8}),
        ("C16", "eases", (0.0, -1.52, 1.10), ("@puppets", 0.0, 0.0, -0.02), 32, {"fstop": 3.8})),
    cam("c16_green",
        ("C16", "eases", (0.0, -4.55, 0.98), ("@pair", 0.0, 0.0, 0.02), 28, {"fstop": 4.2}),
        ("C16", "slips", (0.20, -4.25, 0.90), ("@pair", 0.0, 0.0, 0.0), 28, {"fstop": 4.2})),
    cam("c16_green",
        ("C16", "slips", (0.40, -2.75, 0.50), ("@bro_feet", 0.05, 0.0, 0.34), 32, {"fstop": 3.5}),
        ("C16", 1, (0.15, -2.60, 0.46), ("@bro_feet", 0.05, 0.0, 0.32), 32, {"fstop": 3.5})),

    # C17 (3.8s): Canh sai nhịp — góc rộng hài hước Priya trượt trước, rồi cận hai anh em cười
    cam("c17",
        ("C17", 0, (0.0, -4.35, 1.05), ("@mid", 0.0, 0.0, 0.05), 30, {"fstop": 4.5}),
        ("C17", "slip", (0.20, -4.05, 0.95), ("@mid", 0.0, 0.0, 0.02), 32, {"fstop": 4.5})),
    cam("c17",
        ("C17", "slip", (-0.15, -2.55, 0.92), ("priya.eyes", 0.15, 0.0, 0.06), 36, {"fstop": 3.5}),
        ("C17", 1, (0.10, -2.25, 0.90), ("priya.eyes", 0.18, 0.0, 0.06), 38, {"fstop": 3.5})),

    # C18 (4.4s): ĐÁP ÁN — Priya chợt hiểu, rồi góc thấp ngang chân với hai mũi tên lực đạp đất & phản lực
    cam("c18",
        ("C18", 0, (0.15, -1.45, 0.88), ("priya.eyes", 0.0, 0.0, -0.02), 46, {"fstop": 2.6}),
        ("C18", "pushing", (0.05, -1.25, 0.86), ("priya.eyes", 0.0, 0.0, -0.02), 50, {"fstop": 2.6})),
    cam("c18",
        ("C18", "pushing", (-0.95, -2.65, 0.56), ("@priya", 0.0, 0.0, -0.18), 32, {"fstop": 4.0}),
        ("C18", 1, (-1.15, -2.45, 0.50), ("@priya", 0.05, 0.0, -0.22), 34, {"fstop": 4.0})),

    # C19 (2.8s): Đài Loan 1997 — toàn cảnh ven sông THOÁNG (tránh hàng cây x=-4.6) + bay sát dây giữa hai hàng giày
    cam("c19",
        ("C19", 0, (-15.0, -10.5, 6.6), (3.0, 0.4, 0.8), 28, {"fstop": 8.0}),
        ("C19", "huge", (-10.5, -8.5, 5.0), (5.0, 0.4, 0.8), 28, {"fstop": 8.0})),
    cam("c19",
        ("C19", "huge", (-0.9, -2.35, 0.95), (4.2, 0.0, 0.82), 30, {"fstop": 5.0}),
        ("C19", 1, (0.5, -2.20, 0.90), (5.8, 0.0, 0.82), 30, {"fstop": 5.0})),

    # C20 (6.2s > 5.2s -> 3 góc!): 1.600 người làm đứt dây nylon 2 inch (KHÔNG máu/thương tích, góc thoáng tránh cây)
    cam("c20",
        ("C20", 0, (17.0, -14.0, 9.5), (-4.0, 0.4, 0.6), 28, {"fstop": 8.0}),
        ("C20", "Taiwan", (12.0, -11.0, 7.4), (-3.0, 0.4, 0.6), 28, {"fstop": 8.0})),
    cam("c20_snap",
        ("C20", "Taiwan", (0.10, -0.80, 0.86), ("@snap_mid", 0.0, 0.0, 0.0), 40, {"fstop": 3.5}),
        ("C20", "a", (0.02, -0.66, 0.80), ("@snap_mid", 0.0, 0.0, 0.0), 40, {"fstop": 3.5})),
    cam("c20",
        ("C20", "a", (0.6, -6.2, 2.7), ("@snap_mid", 0.0, 0.0, -0.05), 28, {"fstop": 6.0}),
        ("C20", 1, (0.2, -7.4, 3.3), ("@snap_mid", 0.0, 0.0, -0.05), 28, {"fstop": 6.0})),

    # C21 (2.9s): Không bao giờ quấn dây quanh tay — bố gỡ vòng dây giúp bạn nhỏ rồi macro bàn tay bám S.joint thật
    cam("c21",
        ("C21", 0, (0.0, -2.55, 1.02), ("@hands", 0.0, 0.0, 0.14), 30, {"fstop": 3.8}),
        ("C21", "around", (0.0, -2.15, 0.96), ("@hands", 0.0, 0.0, 0.10), 32, {"fstop": 3.5})),
    cam("c21",
        ("C21", "around", (-0.30, -1.35, 0.96), ("@hands", 0.0, 0.0, 0.02), 38, {"fstop": 3.0}),
        ("C21", 1, (-0.22, -1.18, 0.92), ("@hands", 0.0, 0.0, 0.02), 42, {"fstop": 3.0})),

    # C22 (4.2s -> 3 góc!): Kiểm tra đế -> ngả người thẳng tắp -> đạp chân thắng!
    cam("c22_sole",
        ("C22", 0, (-1.42, -0.92, 0.52), ("@sole", 0.06, 0.0, 0.07), 46, {"fstop": 4.0}),
        ("C22", "lean", (-1.28, -0.84, 0.47), ("@sole", 0.05, 0.0, 0.05), 48, {"fstop": 4.0})),
    cam("c22",
        ("C22", "lean", (-1.55, -3.95, 0.88), ("@kids_line", 0.2, 0.0, 0.05), 32, {"fstop": 4.2}),
        ("C22", "push", (-1.85, -3.75, 0.82), ("@kids_line", 0.1, 0.0, 0.04), 34, {"fstop": 4.2})),
    cam("c22",
        ("C22", "push", (-0.65, -2.55, 0.36), ("@priya_boot", 0.0, 0.0, 0.16), 34, {"fstop": 3.8}),
        ("C22", 1, (-1.15, -2.45, 0.38), ("@priya_boot", 0.0, 0.0, 0.18), 36, {"fstop": 3.8})),

    # C23 (3.3s): Bố gồng tay rồi bước ra băng -> trượt máy dọc dây khớp đúng góc đầu C01 để lặp vòng!
    cam("c23",
        ("C23", 0, (0.05, -2.30, 1.34), ("dad.eyes", 0.0, 0.0, -0.22), 32, {"fstop": 3.2}),
        ("C23", "but", (-0.10, -2.05, 1.28), ("dad.eyes", 0.0, 0.0, -0.20), 32, {"fstop": 3.2})),
    cam("c23",
        ("C23", "but", (-1.60, -3.30, 1.00), (0.05, 0.0, 0.66), 24, {"fstop": 3.8}),
        ("C23", 1, (-3.05, -2.12, 1.12), (-0.22, 0.0, 0.62), 24, {"fstop": 5.0})),
]

COVERS = [
    ("C03", 0.96, 1.0),
    ("C06", 0.70, 1.0),
    ("C16", 0.62, 1.0),
]

FOLEY = [
    sound("C01", 0, "clothes", -14),
    sound("C01", "lose", "brake", -10),
    sound("C02", "Three", "whoosh", -14),
    sound("C02", "kids", "clothes", -16),
    sound("C03", "rope", "squeeze", -12),
    sound("C03", "equally", "ding", -14),
    sound("C04", "arms", "breath_out", -14),
    sound("C05", 0, "whoosh", -12),
    sound("C05", "pulled", "rush", -10),
    sound("C05", "once", "cheer", -14),
    sound("C06", "blamed", "step_road", -12),
    sound("C06", "boots", "clank", -14),
    sound("C07", "allowed", "ding", -16),
    sound("C07", "point", "whoosh", -12),
    sound("C08", "ice", "rush", -14),
    sound("C08", "grab", "brake", -14),
    sound("C09", "rubber", "squeeze", -10),
    sound("C09", "holds", "clank", -16),
    sound("C10", "slide", "rush", -10),
    sound("C10", "rubber", "cheer", -12),
    sound("C11", "adults", "whoosh", -12),
    sound("C11", "grass", "step_track", -10),
    sound("C12", "presses", "squeeze", -12),
    sound("C12", "contact", "ding", -14),
    sound("C13", "weighed", "clank", -14),
    sound("C13", "pull", "clothes", -14),
    sound("C14", "grass", "step_track", -14),
    sound("C15", "model", "clank", -16),
    sound("C15", "trick", "ding", -14),
    sound("C16", "eases", "whoosh", -12),
    sound("C16", "slips", "brake", -10),
    sound("C17", "slip", "step_wet", -10),
    sound("C18", "pushing", "power_up", -12),
    sound("C19", "huge", "rush", -10),
    sound("C20", "snapped", "snap", -4),
    sound("C20", "thick", "gasp", -10),
    sound("C21", "wrap", "squeeze", -12),
    sound("C22", "soles", "step_road", -12),
    rhythm(("C22", "push"), ("C22", 1), "step_track", 0.42, -14),
    sound("C23", "arms", "clothes", -15),
    sound("C23", "shoes", "ding", -14),
]

SOUNDS = {
    "c01": "rink",
    "c02": "rink",
    "c03": "rink",
    "c04": "rink",
    "c05": "stadium",
    "c06": "stadium",
    "c07": "stadium",
    "c07_dig": "stadium",
    "c08_feet": "rink",
    "c08": "body",
    "c09": "body",
    "c10": "rink",
    "c11": "park",
    "c12": "park",
    "c12_micro": "body",
    "c13": "gym",
    "c14": "park",
    "c15": "home",
    "c16_puppets": "home",
    "c16_green": "park",
    "c17": "park",
    "c18": "park",
    "c19": "riverside",
    "c20": "riverside",
    "c20_snap": "riverside",
    "c21": "park",
    "c22": "park",
    "c23": "rink",
}
