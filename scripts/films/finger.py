"""Góc máy, bìa, tiếng động của `finger` ("Why Can't You Lift Your Ring Finger?"). Khung cuối (C14) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, sound

REAL = {}
OPEN = (("@hand", 0.17, -0.44, 0.17), ("@hand", 0.0, 0.03, 0.0), 42, {"fstop": 7})
SKIN = (("@knuckles", 0.005, -0.006, 0.066), ("@knuckles", 0, 0, 0), 40, {"fstop": 11})       # da kín khung: chỗ nối ngoài và trong
SKIN_IN = (("@knuckles", 0.05, -0.06, 0.66), ("@knuckles", 0, 0, 0), 40, {"fstop": 11})

CAMS = [
    # C01: ngón áp út gồng mà không rời mặt gỗ -> mặt Mara ngạc nhiên
    cam("table", ("C01", 0, *OPEN), ("C01", "nothings", ("@hand", 0.10, -0.34, 0.12), ("@hand", -0.01, 0.0, -0.005), 44, {"fstop": 7})),
    cam("table", ("C01", "nothings", ("@hand", 0.34, -0.62, 0.36), ("@face", -0.05, 0, -0.12), 36, {"fstop": 5}), ("C01", 1, ("@hand", 0.28, -0.56, 0.33), ("@face", -0.05, 0, -0.12), 36, {"fstop": 5})),
    # C02: quán cà phê, Theo gập ngón giữa -> đặt tay úp xuống bàn, máy hạ theo
    cam("cafe", ("C02", 0, ("@hand", 0.42, -0.80, 0.42), ("@face", -0.08, 0, -0.20), 34, {"fstop": 5}), ("C02", "middle", ("@hand", 0.30, -0.62, 0.30), ("@hand", 0, 0, 0.06), 36, {"fstop": 5})),
    cam("cafe", ("C02", "middle", ("@hand", 0.22, -0.38, 0.15), ("@hand", 0, 0, 0.0), 42, {"fstop": 7}), ("C02", 1, ("@hand", 0.14, -0.33, 0.075), ("@hand", 0, 0, -0.005), 42, {"fstop": 7})),
    # C03: cái, trỏ, út nhấc lên -> áp út dính cứng
    cam("cafe", ("C03", 0, ("@hand", 0.14, -0.33, 0.075), ("@hand", 0, 0, -0.005), 42, {"fstop": 7}), ("C03", "but", ("@hand", -0.10, -0.36, 0.10), ("@hand", 0, 0, 0.0), 42, {"fstop": 7})),
    cam("cafe", ("C03", "but", ("@ring", -0.05, -0.20, 0.055), ("@ring", 0, 0.01, 0), 50, {"fstop": 8}), ("C03", "wont", ("@ring", -0.03, -0.17, 0.045), ("@ring", 0, 0.01, 0), 50, {"fstop": 8})),
    cam("cafe", ("C03", "wont", ("@hand", -0.36, -0.60, 0.32), ("@face", 0.03, 0, -0.14), 36, {"fstop": 5}), ("C03", 1, ("@hand", -0.30, -0.54, 0.30), ("@face", 0.03, 0, -0.14), 36, {"fstop": 5})),
    # C04: lao xuống mu bàn tay tới khi da kín khung
    cam("table", ("C04", 0, ("@hand", -0.16, -0.34, 0.22), ("@hand", 0, 0.02, 0), 40, {"fstop": 8}), ("C04", "holding", ("@knuckles", -0.05, -0.14, 0.17), ("@knuckles", 0, 0, 0), 40, {"fstop": 9}), ("C04", 1, *SKIN)),
    # C05: da trong dần -> ngón tay chỉ có xương và gân
    cam("inside", ("C05", 0, *SKIN_IN), ("C05", "fingers", ("@knuckles", 0.55, -1.45, 1.15), ("@fingers", 0, 0.25, 0), 40, {"fstop": 9})),
    cam("inside", ("C05", "fingers", ("@fingers", 0.95, -0.85, 0.42), ("@fingers", 0.08, 0.05, 0), 44, {"fstop": 9}), ("C05", 1, ("@fingers", 0.75, -1.00, 0.55), ("@fingers", 0.05, 0.25, 0.02), 44, {"fstop": 9})),
    # C06: bụng cơ trên cẳng tay co lại -> theo sợi gân xuống mu bàn tay
    cam("inside", ("C06", 0, ("@muscle", 0.95, 0.75, 0.95), ("@muscle", 0, 0, 0), 38, {"fstop": 9}), ("C06", "pulling", ("@muscle", 0.75, 0.25, 0.85), ("@muscle", 0, -0.15, 0), 38, {"fstop": 9})),
    cam("inside", ("C06", "pulling", ("@cord", 0.42, 0.62, 0.62), ("@cord", -0.03, -0.25, -0.02), 38, {"fstop": 9}), ("C06", 1, ("@cord", 0.30, 0.42, 0.72), ("@cord", -0.05, -0.20, -0.02), 38, {"fstop": 9})),
    # C07: gân phụ của ngón trỏ -> gân phụ của ngón út
    cam("inside", ("C07", 0, ("@index", 0.52, -0.42, 0.62), ("@index", -0.02, 0.10, 0), 44, {"fstop": 9}), ("C07", "pinky", ("@index", 0.40, -0.45, 0.58), ("@index", -0.03, 0.08, 0), 44, {"fstop": 9})),
    cam("inside", ("C07", "pinky", ("@pinky", -0.55, -0.50, 0.60), ("@pinky", 0.03, 0.08, 0), 44, {"fstop": 9}), ("C07", 1, ("@pinky", -0.30, -0.35, 0.85), ("@pinky", 0.14, 0.12, 0), 42, {"fstop": 9})),
    # C08: ngón áp út chỉ có một sợi -> sát vào chỗ nó phải dùng chung
    cam("inside", ("C08", 0, ("@ring", -0.20, -0.85, 0.52), ("@ring", 0, -0.05, 0), 42, {"fstop": 9}), ("C08", "so", ("@ring", -0.10, -0.62, 0.55), ("@ring", 0, 0.03, 0), 42, {"fstop": 9}), ("C08", 1, ("@band", -0.06, -0.24, 0.42), ("@band", 0, 0, 0), 44, {"fstop": 10})),
    # C09: dải mô căng ra -> lùi lại thấy nó buộc ba sợi gân vào nhau
    cam("inside", ("C09", 0, ("@band", -0.06, -0.24, 0.42), ("@band", 0, 0, 0), 44, {"fstop": 10}), ("C09", "tie", ("@band", 0.16, -0.26, 0.34), ("@band", 0.01, 0, 0), 46, {"fstop": 10})),
    cam("inside", ("C09", "tie", ("@band", -0.42, -0.62, 0.62), ("@band", 0, -0.02, -0.01), 42, {"fstop": 9}), ("C09", 1, ("@band", -0.20, -0.72, 0.78), ("@band", 0, -0.04, -0.01), 42, {"fstop": 9})),
    # C10: ngón giữa gập, dải mô kéo ghì sợi gân áp út -> da đục lại kín khung
    cam("inside", ("C10", 0, ("@fingers", -0.75, -1.15, 0.75), ("@fingers", -0.06, 0.25, 0), 40, {"fstop": 9}), ("C10", "bands", ("@fingers", -0.50, -1.05, 0.85), ("@fingers", -0.06, 0.35, 0), 40, {"fstop": 9})),
    cam("inside", ("C10", "bands", ("@band", -0.30, -0.48, 0.55), ("@band", -0.01, -0.02, 0), 44, {"fstop": 10}), ("C10", "cord", ("@band", -0.10, -0.42, 0.62), ("@band", 0, -0.02, 0), 44, {"fstop": 10}), ("C10", 1, *SKIN_IN)),
    # C11: từ mu bàn tay lùi ra thành tay trên phím đàn -> theo cánh tay lên
    cam("piano", ("C11", 0, *SKIN), ("C11", "only", ("@knuckles", 0.04, -0.05, 0.34), ("@knuckles", -0.01, -0.01, 0), 38, {"fstop": 7})),
    cam("piano", ("C11", "only", ("@hand", -0.42, -0.02, 0.30), ("@hand", 0.0, 0.05, 0.03), 36, {"fstop": 6}), ("C11", 1, ("@elbow", -0.55, -0.30, 0.38), ("@face", 0, 0.02, -0.16), 36, {"fstop": 6})),
    # C12: nhìn xuyên đầu thấy não -> tay gõ, các ngón chạy theo nhau
    cam("piano", ("C12", 0, ("@face", -0.62, -0.34, 0.14), ("@face", 0, 0.02, -0.02), 40, {"fstop": 6}), ("C12", "move", ("@face", -0.46, -0.28, 0.16), ("@face", 0, 0.02, 0.03), 42, {"fstop": 6})),
    cam("piano", ("C12", "move", ("@hand", 0.30, 0.06, 0.20), ("@hand", 0, 0, 0), 42, {"fstop": 7}), ("C12", 1, ("@hand", 0.22, 0.02, 0.16), ("@hand", 0, 0, 0), 42, {"fstop": 7})),
    # C13: thả ngón giữa ra -> áp út nhấc lên được
    cam("table", ("C13", 0, ("@hand", -0.20, -0.40, 0.18), ("@hand", 0, 0, 0), 42, {"fstop": 7}), ("C13", "and", ("@hand", -0.13, -0.35, 0.13), ("@hand", 0, 0, 0), 42, {"fstop": 7})),
    cam("table", ("C13", "and", ("@hand", -0.10, -0.33, 0.06), ("@hand", -0.01, 0, 0.005), 44, {"fstop": 8}), ("C13", 1, ("@hand", -0.06, -0.30, 0.055), ("@hand", -0.01, 0, 0.005), 44, {"fstop": 8})),
    # C14: mặt Mara cười -> trở lại khung đầu, ngón giữa gập xuống lần nữa
    cam("table", ("C14", 0, ("@hand", 0.36, -0.60, 0.38), ("@face", -0.05, 0, -0.12), 36, {"fstop": 5}), ("C14", "was", ("@hand", 0.30, -0.56, 0.35), ("@face", -0.05, 0, -0.12), 36, {"fstop": 5})),
    cam("table", ("C14", "was", ("@hand", 0.21, -0.50, 0.21), ("@hand", 0, 0.03, 0), 42, {"fstop": 7}), ("C14", 1, *OPEN)),
]

COVERS = [("C01", 0.25, 1.0, "TRY LIFTING THIS"), ("C09", 0.85, 1.0, "FINGER ON A LEASH"), ("C03", 0.5, 1.0, "IT WON'T MOVE")]
FOLEY = [
    sound("C01", "stuck", "squeeze", -14), sound("C01", "nothings", "breath_out", -15),
    sound("C02", "fold", "clothes", -15), sound("C02", "flat", "thud", -15),
    sound("C03", "thumb", "drip", -18), sound("C03", "index", "drip", -18), sound("C03", "pinky", "drip", -18), sound("C03", "ring", "squeeze", -12), sound("C03", "budge", "squeeze", -11),
    sound("C04", "holding", "whoosh", -10),
    sound("C05", "lift", "squeeze", -14), sound("C05", "arent", "heart", -14),
    sound("C06", "pulling", "squeeze", -9), sound("C06", "over", "rush", -15),
    sound("C07", "index", "squeeze", -14), sound("C07", "pinky", "squeeze", -14),
    sound("C08", "doesnt", "squeeze", -13), sound("C08", "share", "whoosh", -13),
    sound("C09", "bands", "squeeze", -10), sound("C09", "tie", "snap", -14),
    sound("C10", "middle", "squeeze", -9), sound("C10", "hold", "squeeze", -8), sound("C10", "down", "whoosh", -12),
    sound("C12", "brain", "power_up", -14), sound("C12", 0.95, "whoosh", -14),
    sound("C13", "go", "breath_out", -12), sound("C13", "rises", "whoosh", -14),
    sound("C14", "time", "drip", -17), sound("C14", "hand", "drip", -17), sound("C14", "holding", "squeeze", -14),
]
SOUNDS = {"table": "home", "cafe": "home", "piano": "home", "inside": "body"}
