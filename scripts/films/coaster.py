"""Góc máy, bìa, tiếng động của `coaster` ("Why Does Your Stomach Drop on a Roller Coaster?"). Tàu lao về −y; Nina ngồi bên +x, máy đi theo tàu ở phía +x để không chạm ray, trụ."""
from scripts.films.kit import cam, rhythm, sound

AT = (0, 0, 0)
RIDE = {"fstop": 5}
CREST0 = (("@mid", 1.95, -2.55, 0.62), ("@mid", 0.12, -0.10, 0.02), 34, RIDE)          # khung đầu C01 = khung cuối C20

CAMS = [
    # C01: đỉnh dốc, rồi khoảng hở dưới đùi
    cam("crest", ("C01", 0, *CREST0), ("C01", "weigh", ("@mid", 1.70, -2.20, 0.42), ("@mid", 0.14, -0.10, 0.02), 34, RIDE)),
    cam("crest", ("C01", "weigh", ("@side_at", 0.22, -0.14, 0.05), ("@side_to", *AT), 36, RIDE), ("C01", 1, ("@side_at", *AT), ("@side_to", *AT), 36, RIDE)),
    # C02: cái cân dưới đùi, rồi mặt số
    cam("scale", ("C02", 0, ("@low_at", 0.10, -0.06, 0.05), ("@low_to", *AT), 38, RIDE), ("C02", "would", ("@low_at", -0.10, 0.03, 0.0), ("@low_to", *AT), 38, RIDE)),
    cam("scale", ("C02", "would", ("@dial", 0.50, -0.05, 0.25), ("@dial", 0, 0, 0.02), 44, {"fstop": 7}), ("C02", 1, ("@dial", 0.38, -0.03, 0.19), ("@dial", 0, 0, 0.02), 44, {"fstop": 7}), chip=[0.5, 0.14]),
    # C03: dưới đất nhìn tàu lao xuống, rồi bám theo tàu
    cam("dive", ("C03", 0, (9.0, -227.0, 1.7), ("@mid", 0, 0, -27), 21, {"fstop": 9}), ("C03", "so", (8.6, -225.5, 1.75), ("@mid", 0, 0, -20), 21, {"fstop": 9})),
    cam("dive", ("C03", "so", ("@front_at", 0.35, -0.1, 0.0), ("@front_to", *AT), 32, RIDE), ("C03", 1, ("@front_at", *AT), ("@front_to", *AT), 32, RIDE)),
    # C04: ghế ở nhà, rồi đùi ép vào nệm
    cam("chair", ("C04", 0, (-1.15, -1.95, 1.12), (0.0, -0.05, 0.68), 34, {"fstop": 4}), ("C04", "its", (-0.95, -1.65, 1.02), (0.0, -0.05, 0.68), 34, {"fstop": 4})),
    cam("chair", ("C04", "its", (-1.12, -0.12, 0.53), (0.0, -0.06, 0.49), 38, {"fstop": 5}), ("C04", 1, (-0.95, -0.06, 0.55), (0.0, -0.07, 0.49), 38, {"fstop": 5})),
    # C05: bụng bị đẩy từ dưới lên
    cam("squeezed", ("C05", 0, (0.9, -5.6, -0.3), (0.0, 0, -0.55), 38, {"fstop": 9}), ("C05", "from", (0.3, -4.9, -0.7), (0.0, 0, -0.60), 38, {"fstop": 9})),
    cam("squeezed", ("C05", "from", (-0.9, -3.3, -2.0), (0.05, 0, -1.0), 38, {"fstop": 9}), ("C05", 1, (-0.5, -3.5, -1.1), (0.10, 0, -0.45), 38, {"fstop": 9})),
    # C06: chiếc ghế ngày bé, rồi bây giờ
    cam("child", ("C06", 0, (0.75, -1.75, 0.90), (0.0, -0.05, 0.66), 36, {"fstop": 4}), ("C06", "life", (0.60, -1.60, 0.88), (0.0, -0.05, 0.66), 36, {"fstop": 4})),
    cam("life", ("C06", "life", (0.95, -1.80, 1.05), (0.0, 0.0, 0.76), 36, {"fstop": 4}), ("C06", 1, (0.75, -1.60, 1.02), (0.0, 0.0, 0.78), 36, {"fstop": 4})),
    # C07: mắt người ngồi hàng đầu
    cam("edge", ("C07", 0, ("@pov_at", *AT), ("@pov_to", *AT), 24, {"fstop": 9}), ("C07", 1, ("@pov_at", *AT), ("@pov_to", *AT), 24, {"fstop": 9})),
    # C08: cùng rơi, rồi bánh mì trước mặt
    cam("fall", ("C08", 0, ("@front_at", 0.25, -0.1, 0.0), ("@front_to", *AT), 32, RIDE), ("C08", "lunch", ("@front_at", -0.1, 0.0, 0.0), ("@front_to", *AT), 32, RIDE)),
    cam("fall", ("C08", "lunch", ("@bite_at", *AT), ("@bite_to", *AT), 38, RIDE), ("C08", 1, ("@bite_at", 0.22, -0.05, -0.12), ("@bite_to", *AT), 38, RIDE)),
    # C09: vành tai, rồi mê đạo
    cam("lobe", ("C09", 0, ("@ear", -0.62, -0.42, 0.05), ("@ear", 0.02, 0, 0), 48, {"fstop": 5}), ("C09", "deep", ("@ear", -0.24, -0.09, 0.01), ("@ear", 0.02, 0, 0), 52, {"fstop": 6})),
    cam("maze", ("C09", "deep", (-0.9, -5.3, 1.1), (0.15, -0.1, 0.02), 40, {"fstop": 9}), ("C09", 1, (0.3, -4.0, 0.6), (0.18, -0.1, 0.0), 40, {"fstop": 9})),
    # C10: tinh thể đè, lông nghiêng
    cam("crystals", ("C10", 0, (-0.6, -3.4, 2.05), (0.0, 0.5, 0.80), 40, {"fstop": 9}), ("C10", "bed", (0.2, -2.9, 1.65), (0.1, 0.3, 0.70), 40, {"fstop": 9})),
    cam("crystals", ("C10", "bed", (1.7, -2.4, 0.75), (0.1, 0.0, 0.48), 42, {"fstop": 9}), ("C10", 1, (1.2, -2.1, 0.62), (0.0, 0.0, 0.46), 42, {"fstop": 9})),
    # C11: hết đè, lông dựng thẳng
    cam("unload", ("C11", 0, (1.5, -2.8, 0.85), (0.0, 0.0, 0.50), 42, {"fstop": 9}), ("C11", "stop", (0.7, -2.5, 0.72), (0.0, 0.0, 0.50), 42, {"fstop": 9})),
    cam("unload", ("C11", "stop", (-0.5, -4.6, 0.30), (0.0, 0.1, 0.00), 40, {"fstop": 9}), ("C11", 1, (0.1, -4.2, 0.35), (0.0, 0.1, 0.02), 40, {"fstop": 9})),
    # C12: dạ dày nhấc khỏi ruột, rồi bên trong
    cam("floating", ("C12", 0, (1.4, -4.9, 0.5), (0.25, 0, -0.10), 38, {"fstop": 9}), ("C12", "starting", (0.7, -3.9, 0.15), (0.35, 0, -0.05), 38, {"fstop": 9})),
    cam("inside", ("C12", "starting", ("@pool", 0.45, -2.3, 0.35), ("@pool", 0, 0, 0), 38, {"fstop": 9}), ("C12", 1, ("@pool", 0.1, -1.9, 0.18), ("@pool", 0, 0, 0.02), 38, {"fstop": 9})),
    # C13: gan treo sát hoành, ruột trôi
    cam("loose", ("C13", 0, (-1.3, -4.2, 0.9), (0.0, 0, 0.10), 38, {"fstop": 9}), ("C13", "than", (-0.6, -4.0, 0.4), (0.0, 0, -0.15), 38, {"fstop": 9})),
    cam("loose", ("C13", "than", (0.9, -3.7, -1.0), (0.0, 0, -1.10), 38, {"fstop": 9}), ("C13", 1, (0.3, -4.3, -0.9), (0.0, 0, -0.75), 38, {"fstop": 9})),
    # C14: thần kinh trên dạ dày, xung chạy lên
    cam("nerve", ("C14", 0, (1.1, -3.5, 0.2), (0.45, 0, 0.15), 40, {"fstop": 9}), ("C14", "shift", (0.7, -2.9, 0.25), (0.45, 0, 0.20), 40, {"fstop": 9})),
    cam("nerve", ("C14", "shift", ("@vagus", 0.9, -2.9, -0.9), ("@vagus", 0.1, 0, -0.85), 38, {"fstop": 9}), ("C14", 1, ("@vagus", 0.5, -2.7, -0.5), ("@vagus", 0.05, 0, -0.35), 38, {"fstop": 9})),
    # C15: bác sĩ xem phim, nhún vai
    cam("clinic", ("C15", 0, (-0.20, -1.95, 1.50), (0.22, 0.7, 1.43), 31, {"fstop": 4}), ("C15", "why", (-0.12, -1.72, 1.50), (0.27, 0.6, 1.42), 31, {"fstop": 4})),
    cam("clinic", ("C15", "why", (0.10, -1.25, 1.48), (0.55, 0.18, 1.36), 38, {"fstop": 4}), ("C15", 1, (0.20, -1.10, 1.48), (0.56, 0.18, 1.40), 38, {"fstop": 4})),
    # C16: đồi thấp, thanh giữ, đồng hồ G
    cam("hop", ("C16", 0, ("@mid", 4.6, -4.4, 0.9), ("@mid", 0, 0.8, -0.2), 32, {"fstop": 7}), ("C16", "past", ("@mid", 3.6, -3.4, 0.6), ("@mid", 0, 0.5, -0.1), 32, {"fstop": 7})),
    cam("hop", ("C16", "past", ("@bar", 1.40, -0.95, 0.25), ("@bar", 0, 0.02, 0.0), 34, RIDE), ("C16", "minus", ("@bar", 1.20, -0.85, 0.18), ("@bar", 0, 0.02, 0.02), 34, RIDE)),
    cam("hop", ("C16", "minus", ("@dash_at", *AT), ("@dash_to", *AT), 38, {"fstop": 9}), ("C16", 1, ("@dash_at", 0, -0.08, -0.02), ("@dash_to", *AT), 38, {"fstop": 9}), chip=[0.5, 0.14]),
    # C17: khoảng hở, hai tay, mặt
    cam("hold", ("C17", 0, ("@side_at", 0.18, -0.10, 0.06), ("@side_to", *AT), 36, RIDE), ("C17", "you", ("@side_at", *AT), ("@side_to", *AT), 36, RIDE)),
    cam("hold", ("C17", "you", ("@mid", 1.7, -2.3, 0.7), ("@mid", 0.08, -0.05, 0.05), 34, RIDE), ("C17", "the", ("@mid", 1.5, -2.0, 0.55), ("@mid", 0.08, -0.05, 0.05), 34, RIDE)),
    cam("hold", ("C17", "the", ("@bar", 0.62, -0.92, 0.42), ("@bar", 0.0, 0.0, 0.02), 38, RIDE), ("C17", 1, ("@bar", 0.52, -0.78, 0.34), ("@bar", 0.0, 0.0, 0.02), 38, RIDE)),
    # C18: chạy về hai đầu tàu, rồi lướt dọc tàu còn trống
    cam("station", ("C18", 0, ("@mid18", 0.75, -4.3, 1.30), ("@mid18", 0.10, 0, 0.98), 32, {"fstop": 7}), ("C18", "sit", ("@mid18", 0.80, -4.7, 1.35), ("@mid18", 0.05, 0, 0.98), 32, {"fstop": 7})),
    cam("pick", ("C18", "sit", ("@front", 1.6, -2.1, 0.55), ("@front", 0, 0, 0.0), 32, RIDE), ("C18", "or", ("@front", 1.9, -1.2, 0.60), ("@front", 0, 0.7, -0.05), 32, RIDE), ("C18", 1, ("@rear", 1.8, -1.7, 0.50), ("@rear", 0, 0, 0.0), 32, RIDE)),
    # C19: đáy dốc, má xệ, rồi dạ dày rơi xuống ruột
    cam("bottom", ("C19", 0, ("@face", 0.75, -1.45, 0.05), ("@face", -0.05, 0, -0.10), 40, RIDE), ("C19", "shoves", ("@face", 0.50, -1.10, 0.0), ("@face", -0.02, -0.05, -0.12), 40, RIDE)),
    cam("land", ("C19", "shoves", (0.9, -4.6, 0.3), (0.2, 0, -0.30), 38, {"fstop": 9}), ("C19", 1, (0.2, -3.9, -0.3), (0.2, 0, -0.45), 38, {"fstop": 9})),
    # C20: bánh mì nhấc khỏi đùi, rồi đúng khung đầu phim
    cam("again", ("C20", 0, ("@lunch", 0.95, -1.05, 0.35), ("@lunch", -0.05, 0.10, 0.02), 38, RIDE), ("C20", "was", ("@lunch", 0.85, -0.90, 0.28), ("@lunch", -0.05, 0.10, 0.04), 38, RIDE)),
    cam("again", ("C20", "was", ("@mid", 2.25, -3.0, 0.95), ("@mid", 0.10, -0.10, 0.04), 34, RIDE), ("C20", 1, *CREST0)),
]
COVERS = [("C02", 0.75, 1.0), ("C12", 0.75, 1.0), ("C18", 0.75, 1.0)]
FOLEY = [
    sound("C01", 0, "gasp", -9),
    sound("C01", "weigh", "whoosh", -12),
    sound("C02", "seat", "clothes", -11),
    sound("C02", "zero", "ding", -13),
    sound("C03", "gravitys", "rush", -10),
    sound("C03", "drop", "whoosh", -9),
    sound("C04", "chair", "clothes", -10),
    sound("C04", "pushing", "squeeze", -12),
    sound("C05", "squeezes", "squeeze", -9),
    sound("C06", "felt", "breath_out", -10),
    sound("C06", "notice", "breath_in", -11),
    rhythm(("C07", 0), ("C07", "drops"), "clank", 0.24, -12),
    sound("C07", "drops", "rush", -8),
    sound("C08", "lunch", "whoosh", -13),
    sound("C09", "deep", "whoosh", -14),
    sound("C10", "crystals", "snap", -14),
    sound("C10", "sit", "squeeze", -13),
    sound("C11", "stop", "power_down", -14),
    sound("C12", "stomach", "squeeze", -10),
    sound("C12", "float", "bubbles", -11),
    sound("C13", "loosely", "squeeze", -12),
    rhythm(("C14", "feel"), ("C14", 1), "heart", 0.59, -11),
    sound("C15", "sure", "clothes", -10),
    sound("C15", "why", "breath_out", -11),
    sound("C16", "hills", "rush", -9),
    sound("C16", "minus", "clank", -11),
    sound("C17", "dives", "whoosh", -10),
    sound("C17", "bar", "clank", -9),
    rhythm(("C18", 0), ("C18", "sit"), "step_road", 0.42, -10),
    sound("C18", "sit", "clank", -10),
    sound("C19", 0, "rush", -8),
    sound("C19", "shoves", "thud", -8),
    sound("C19", "lands", "squeeze", -9),
    rhythm(("C20", 0), ("C20", "was"), "clank", 0.24, -13),
    sound("C20", "astronaut", "gasp", -9),
]
SOUNDS = {"crest": "skyfall", "again": "skyfall", "scale": "skyfall", "dive": "park", "edge": "skyfall", "fall": "skyfall", "lobe": "skyfall", "hop": "skyfall", "hold": "skyfall", "bottom": "skyfall",
          "chair": "home", "child": "home", "life": "home", "clinic": "sportlab", "station": "park", "pick": "park",
          "squeezed": "body", "floating": "body", "inside": "body", "loose": "body", "nerve": "body", "land": "body", "maze": "body", "crystals": "body", "unload": "body"}
