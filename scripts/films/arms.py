"""Góc máy, bìa, tiếng động của phim "Why Do We Swing Our Arms When We Walk?" (arms, D-057)."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: đám đông vung tay ngược chiều, Theo đút túi · cận mặt Theo liếc trái phải
    cam("street_open",
        ("C01", 0, (-0.35, -3.55, 1.02), ("@theo", 0.0, 0.2, -0.04), 34, {"fstop": 3.5}),
        ("C01", "our", (-0.18, -3.00, 1.05), ("@theo", 0.0, 0.0, -0.02), 36, {"fstop": 3.5})),
    cam("street_open",
        ("C01", "our", ("@theo_eye", 0.42, -1.35, 0.04), ("@theo_eye", 0.0, 0.0, -0.02), 54, {"fstop": 2.4}),
        ("C01", 1, ("@theo_eye", 0.28, -1.12, 0.02), ("@theo_eye", 0.0, 0.0, -0.02), 56, {"fstop": 2.4})),

    # C02: bé Mila bước lạch bạch giơ tay cao ("high guard") · cận mặt tự hào giữa 2 nắm tay
    cam("baby_home",
        ("C02", 0, (-0.82, -1.95, 0.44), ("@mila", 0.14, 0.0, -0.02), 28, {"fstop": 3.5}),
        ("C02", "they", (-0.52, -1.52, 0.48), ("@mila", 0.08, 0.0, -0.01), 32, {"fstop": 3.5, "nth": 2})),
    cam("baby_home",
        ("C02", "they", (-0.34, -1.26, 0.62), ("mila.eyes", 0.0, 0.0, -0.03), 46, {"fstop": 2.8, "nth": 2}),
        ("C02", 1, (-0.28, -1.04, 0.60), ("mila.eyes", 0.0, 0.0, -0.02), 48, {"fstop": 2.8})),

    # C03: hành lang đổi mùa theo từng bước Mila · tay hạ dần và bắt đầu vung
    cam("baby_hall",
        ("C03", 0, (-1.85, 2.35, 0.72), ("@mila", 0.0, 0.0, 0.02), 32, {"fstop": 3.5}),
        ("C03", "year", (-1.85, 0.45, 0.68), ("@mila", 0.0, 0.0, 0.0), 34, {"fstop": 3.5})),
    cam("baby_hall",
        ("C03", "year", (-1.42, -1.35, 0.64), ("@mila", 0.0, 0.0, 0.0), 36, {"fstop": 3.2}),
        ("C03", 1, (-1.22, -2.10, 0.62), ("@mila", 0.0, 0.0, 0.02), 38, {"fstop": 3.2})),

    # C04: phòng lab, tay bó cứng trên máy chạy + 2 cột (+12%) · cận mặt nạ thở
    cam("lab_still",
        ("C04", 0, (1.85, -2.55, 1.18), ("@theo", 0.24, 0.0, 0.0), 30, {"fstop": 3.8}),
        ("C04", "twelve", (1.58, -2.35, 1.15), ("@theo", 0.30, 0.0, 0.0), 32, {"fstop": 3.8})),
    cam("lab_still",
        ("C04", "twelve", (1.42, -2.58, 1.24), ("@theo", 0.38, 0.0, -0.02), 32, {"fstop": 3.2}),
        ("C04", 1, (1.28, -2.32, 1.26), ("@theo", 0.38, 0.0, 0.0), 34, {"fstop": 3.2}),
        chip=[0.5, 0.16]),

    # C05: vung tay cùng bên (chân trái tay trái) · góc hông/vai khối cứng
    cam("lab_wrong",
        ("C05", 0, (1.28, -2.38, 1.22), ("@theo", 0.0, 0.0, -0.08), 32, {"fstop": 4.0}),
        ("C05", "left", (1.12, -2.15, 1.18), ("@theo", 0.0, 0.0, -0.06), 34, {"fstop": 4.0})),
    cam("lab_wrong",
        ("C05", "left", (-1.85, -1.55, 1.16), ("@theo", 0.0, 0.0, -0.04), 34, {"fstop": 3.5}),
        ("C05", 1, (-1.62, -1.32, 1.18), ("@theo", 0.0, 0.0, -0.04), 36, {"fstop": 3.5})),

    # C06: 3 cột năng lượng (+26%) · cận đế giày xoắn trên băng chạy
    cam("lab_cost26",
        ("C06", 0, (1.92, -2.85, 1.16), ("@theo", 0.36, 0.0, -0.04), 28, {"fstop": 3.6}),
        ("C06", "percent", (1.72, -2.65, 1.16), ("@theo", 0.38, 0.0, -0.02), 30, {"fstop": 3.6}),
        chip=[0.5, 0.16]),
    cam("lab_cost26",
        ("C06", "percent", (0.72, -1.05, 0.34), ("@shoe", 0.0, 0.0, 0.0), 42, {"fstop": 3.2}),
        ("C06", 1, (0.60, -0.88, 0.30), ("@shoe", 0.0, 0.0, 0.0), 44, {"fstop": 3.2})),

    # C07: chạy tay trên đầu trong công viên · góc sau thấy vai lắc như cánh cổng
    cam("park_headrun",
        ("C07", 0, (-0.25, -4.65, 1.38), ("@theo", 0.0, 0.0, 0.12), 34, {"fstop": 3.5}),
        ("C07", "costs", (-0.18, -1.65, 1.42), ("@theo", 0.0, 0.0, 0.10), 34, {"fstop": 3.5})),
    cam("park_headrun",
        ("C07", "costs", (0.35, 9.85, 1.45), ("@theo", 0.15, 0.0, 0.05), 32, {"fstop": 3.5}),
        ("C07", 1, (0.45, 13.5, 1.48), ("@theo", 0.15, 0.0, 0.05), 34, {"fstop": 3.5}),
        chip=[0.5, 0.16]),

    # C08: ngã tư, Theo đứng yên giữa dòng người · cúi máy từ mắt xuống hông
    cam("street_cross",
        ("C08", 0, (0.45, -4.15, 1.36), ("@theo", 0.0, 0.0, 0.08), 52, {"fstop": 3.2}),
        ("C08", "why", (0.32, -3.55, 1.32), ("@theo", 0.0, 0.0, 0.05), 54, {"fstop": 3.2})),
    cam("street_cross",
        ("C08", "why", (-0.38, -2.85, 1.48), ("theo.eyes", 0.0, 0.0, -0.02), 42, {"fstop": 2.8}),
        ("C08", 1, (-0.34, -2.55, 1.06), ("@theo_hip", 0.0, 0.0, 0.0), 40, {"fstop": 3.2})),

    # C09: nhìn xuyên hông xoay như vô-lăng · góc từ trên xuống
    cam("hip_twist",
        ("C09", 0, (0.28, -2.05, 1.08), ("@hip", 0.0, 0.0, 0.04), 38, {"fstop": 3.2}),
        ("C09", "your", (0.22, -0.55, 1.08), ("@hip", 0.0, 0.0, 0.04), 38, {"fstop": 3.2})),
    cam("hip_twist",
        ("C09", "your", (0.18, 0.85, 2.75), ("@hip", 0.0, 0.0, 0.0), 34, {"fstop": 4.0}),
        ("C09", 1, (0.18, 2.35, 2.65), ("@hip", 0.0, 0.0, 0.0), 34, {"fstop": 4.0})),

    # C10: lướt xuống cẳng chân X-quang · sát mặt đất quanh đế giày xoắn
    cam("foot_fight",
        ("C10", 0, (-1.15, -1.35, 0.85), ("@leg", 0.0, 0.0, 0.12), 40, {"fstop": 3.2}),
        ("C10", "feet", (-0.98, 0.45, 0.34), ("@foot", 0.0, 0.0, 0.06), 40, {"fstop": 3.2})),
    cam("foot_fight",
        ("C10", "feet", (-0.68, 0.82, 0.22), ("@foot", 0.0, 0.0, 0.08), 46, {"fstop": 2.8}),
        ("C10", 1, (-0.58, 2.15, 0.20), ("@foot", 0.0, 0.0, 0.08), 46, {"fstop": 2.8})),

    # C11: TỪ DƯỚI MẶT KÍNH nhìn lên hai đế giày cạnh nhau (+63%!) · cận gai cao su xoắn
    cam("under_glass",
        ("C11", 0, (0.0, -0.58, -1.42), ("@mid_soles", 0.0, 0.0, 0.0), 28, {"fstop": 4.5}),
        ("C11", "grew", (0.0, -1.18, -1.32), ("@mid_soles", 0.0, 0.0, 0.0), 28, {"fstop": 4.5})),
    cam("under_glass",
        ("C11", "grew", (-0.28, -1.42, -1.04), ("@theo_sole", 0.0, 0.0, 0.0), 34, {"fstop": 3.5}),
        ("C11", 1, (-0.26, -2.02, -0.96), ("@theo_sole", 0.0, 0.0, 0.0), 36, {"fstop": 3.5}),
        chip=[0.5, 0.16]),

    # C12: góc cao thấy vai và hông quay ngược chiều · góc trước Theo bước nhẹ nhàng
    cam("cancel_twist",
        ("C12", 0, (0.68, -1.55, 2.75), ("@theo_hip", 0.0, 0.0, 0.12), 34, {"fstop": 4.0}),
        ("C12", "and", (0.62, -2.55, 2.65), ("@theo_hip", 0.0, 0.0, 0.12), 34, {"fstop": 4.0})),
    cam("cancel_twist",
        ("C12", "and", (-0.42, -3.75, 1.15), ("@theo", 0.0, 0.0, 0.0), 34, {"fstop": 3.5}),
        ("C12", 1, (-0.34, -4.85, 1.18), ("@theo", 0.0, 0.0, 0.02), 36, {"fstop": 3.5})),

    # C13 (>5.2s → 3 góc cắt!): khớp vai X-quang · mô hình đi bộ thụ động trên dốc · mặt Theo cười phía sau mô hình
    cam("shoulder_free",
        ("C13", 0, (-1.12, -1.25, 1.38), ("@shR", 0.0, 0.0, 0.0), 48, {"fstop": 2.8}),
        ("C13", "in", (-0.98, -1.08, 1.40), ("@shR", 0.0, 0.0, 0.0), 50, {"fstop": 2.8})),
    cam("passive_ramp",
        ("C13", "in", (-1.52, -0.32, 0.98), ("@walker", 0.0, 0.0, 0.02), 32, {"fstop": 3.5}),
        ("C13", "the", (-1.50, -1.18, 0.94), ("@walker", 0.0, 0.0, 0.02), 34, {"fstop": 3.5})),
    cam("passive_ramp",
        ("C13", "the", (-1.18, -2.35, 1.02), ("@walker", 0.28, 0.12, 0.14), 32, {"fstop": 3.4}),
        ("C13", 1, (-1.02, -2.10, 1.05), ("@walker", 0.30, 0.12, 0.16), 34, {"fstop": 3.4})),

    # C14: phố chiều tối, cận tay rời túi áo · lướt ngang hông cùng đám đông ấm áp
    cam("street_evening",
        ("C14", 0, (-0.82, -0.45, 0.94), ("@pocket", 0.04, 0.0, 0.02), 38, {"fstop": 2.8}),
        ("C14", "and", (-0.86, -2.65, 0.98), ("@pocket", 0.04, 0.0, 0.04), 38, {"fstop": 2.8})),
    cam("street_evening",
        ("C14", "and", (-1.45, -2.65, 1.08), ("@theo", 0.0, 0.0, -0.02), 34, {"fstop": 3.2}),
        ("C14", 1, (-1.28, -4.45, 1.12), ("@theo", 0.0, 0.0, 0.0), 36, {"fstop": 3.2})),

    # C15: chiều vàng công viên, Theo và Mila cùng vung tay · nâng máy hoà vào dòng người
    cam("park_loop",
        ("C15", 0, (0.28, -2.95, 1.18), ("@theo", 0.28, 0.0, -0.10), 34, {"fstop": 3.5}),
        ("C15", "helping", (0.22, -1.35, 1.12), ("@theo", 0.30, 0.0, -0.12), 34, {"fstop": 3.5})),
    cam("park_loop",
        ("C15", "helping", (-0.25, -0.85, 1.28), ("@theo", 0.25, 0.0, -0.08), 32, {"fstop": 3.8}),
        ("C15", 1, (-0.12, 0.15, 1.88), ("@theo", 0.18, 0.0, 0.04), 30, {"fstop": 4.2})),
]

COVERS = [("C02", 0.55, 1.0), ("C05", 0.52, 1.0), ("C11", 0.62, 1.0)]

FOLEY = [
    rhythm(("C01", 0), ("C01", 1), "step_road", 0.52, -18),
    sound("C01", "arms", "clothes", -14),
    rhythm(("C02", "first"), ("C02", "high"), "step_road", 0.44, -22),
    sound("C02", "high", "cheer", -22),
    rhythm(("C03", 0), ("C03", 1), "step_road", 0.48, -20),
    sound("C03", "swing", "whoosh", -18),
    rhythm(("C04", 0), ("C04", 1), "step_belt", 0.50, -16),
    sound("C04", "twelve", "ding", -14),
    rhythm(("C05", 0), ("C05", 1), "step_belt", 0.50, -15),
    sound("C05", "wrong", "clothes", -14),
    sound("C05", "leg", "gasp", -18),
    rhythm(("C06", 0), ("C06", 1), "step_belt", 0.48, -14),
    sound("C06", "twenty-six", "ding", -12),
    rhythm(("C07", 0), ("C07", 1), "step_track", 0.34, -14),
    sound("C07", "thirteen", "ding", -14),
    sound("C07", "head", "breath_out", -14),
    sound("C08", "matters", "whoosh", -16),
    sound("C08", "why", "clothes", -18),
    rhythm(("C09", 0), ("C09", 1), "step_road", 0.52, -18),
    sound("C09", "twists", "whoosh", -16),
    rhythm(("C10", 0), ("C10", 1), "step_road", 0.52, -17),
    sound("C10", "fight", "squeeze", -14),
    sound("C11", "twist", "squeeze", -12),
    sound("C11", "sixty-three", "power_up", -12),
    sound("C12", "other", "clothes", -14),
    sound("C12", "cancel", "breath_out", -14),
    sound("C13", "free", "power_down", -18),
    rhythm(("C13", "in"), ("C13", 1), "clank", 0.55, -20),
    sound("C14", "out", "clothes", -12),
    rhythm(("C14", "and"), ("C14", 1), "step_road", 0.52, -18),
    rhythm(("C15", 0), ("C15", 1), "step_track", 0.52, -18),
    sound("C15", "helping", "gasp", -22),
]

SOUNDS = {
    "street_open": "default",
    "baby_home": "home",
    "baby_hall": "home",
    "lab_still": "sportlab",
    "lab_wrong": "sportlab",
    "lab_cost26": "sportlab",
    "park_headrun": "park",
    "street_cross": "default",
    "hip_twist": "default",
    "foot_fight": "default",
    "under_glass": "default",
    "cancel_twist": "default",
    "shoulder_free": "body",
    "passive_ramp": "sportlab",
    "street_evening": "default",
    "park_loop": "park",
}
