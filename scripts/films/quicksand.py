"""Góc máy, bìa, tiếng động của `quicksand` ("Can Quicksand Swallow You?"). Khung cuối (C20) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, rhythm, sound

REAL = {}
OPEN = ((0.55, -3.55, 1.20), (0.0, 0, 0.50), 34, {"fstop": 5})

CAMS = [
    # C01: bãi triều mênh mông, người lún tới đùi -> tụt thêm, máy hạ sát cát
    cam("sink", ("C01", 0, *OPEN), ("C01", "but", (0.42, -2.85, 0.95), (0.0, 0, 0.48), 34, {"fstop": 5})),
    cam("sink", ("C01", "but", (-1.02, -2.00, 0.36), ("@man", 0, 0, -0.12), 31, {"fstop": 5}), ("C01", 1, (-0.90, -1.82, 0.30), ("@man", 0, 0, -0.10), 31, {"fstop": 5})),
    # C02: ngang mặt cát, người dừng lại rồi nhấp nhô
    cam("sink", ("C02", 0, (-0.89, -1.80, 0.295), ("@man", 0, 0, -0.10), 31, {"fstop": 5}), ("C02", "starts", (-0.60, -1.42, 0.20), ("@line", 0, 0, 0.22), 33, {"fstop": 5})),
    cam("sink", ("C02", "starts", (0.50, -2.05, 0.52), ("@man", 0, 0, -0.12), 34, {"fstop": 5}), ("C02", 1, (0.38, -1.85, 0.46), ("@man", 0, 0, -0.10), 34, {"fstop": 5}), soft=12),
    # C03: màn ảnh đen trắng qua vai khán giả -> mặt người xem quên nhai
    cam("cinema", ("C03", 0, (-0.30, 1.85, 1.62), ("@screen", -0.05, 0, -0.35), 31, {"fstop": 9}), ("C03", "swallow", (-0.31, 1.45, 1.58), ("@screen", -0.02, 0, -0.30), 33, {"fstop": 9})),
    cam("cinema", ("C03", "swallow", (0.62, -1.55, 1.28), ("@gal", -0.16, 0, -0.04), 34, {"fstop": 5}), ("C03", 1, (0.48, -1.32, 1.24), ("@gal", -0.14, 0, -0.03), 34, {"fstop": 5})),
    # C04: hồ muối, tay xúc cát -> lọ dưa nâng lên ngang mắt
    cam("lake", ("C04", 0, (0.95, -2.35, 1.10), ("@geo", 0, 0, -0.42), 32, {"fstop": 7}), ("C04", "some", (0.72, -1.62, 0.66), ("@pit", -0.05, 0.05, 0.18), 34, {"fstop": 6})),
    cam("lake", ("C04", "some", (0.08, -1.42, 0.40), (-0.18, -0.44, 0.19), 35, {"fstop": 6}), ("C04", "took", (-0.04, -1.32, 0.35), (-0.21, -0.44, 0.19), 35, {"fstop": 6})),
    cam("lake", ("C04", "took", ("@jar", 0.36, -1.30, 0.10), ("@jar", 0.07, 0.06, 0.15), 36, {"fstop": 5}), ("C04", 1, ("@jar", 0.28, -1.05, 0.07), ("@jar", 0.06, 0.04, 0.13), 36, {"fstop": 5}), soft=14),
    # C05: cát, sét, nước mặn đổ chung -> xoáy thành bùn xám
    cam("mixing", ("C05", 0, (0.34, -0.50, 1.18), ("@bowl", 0, 0, 0.06), 40, {"fstop": 8}), ("C05", "clay", (0.24, -0.38, 1.12), ("@bowl", 0, 0, 0.05), 40, {"fstop": 8})),
    cam("mixing", ("C05", "clay", (-0.24, -0.16, 1.28), ("@bowl", 0, 0, 0.02), 40, {"fstop": 8}), ("C05", 1, (-0.13, -0.02, 1.27), ("@bowl", 0, 0.01, 0.01), 40, {"fstop": 8})),
    # C06: chồng cam ngoài chợ -> chui vào khe giữa hai quả -> khe giữa hai hạt cát
    cam("stall", ("C06", 0, (0.75, -1.70, 1.02), ("@stack", 0, 0, -0.02), 36, {"fstop": 7}), ("C06", "oranges", (0.28, -0.80, 0.78), ("@stack", 0, 0, 0.02), 36, {"fstop": 7})),
    cam("stall", ("C06", "oranges", (0.16, -0.55, 0.72), ("@gap", 0, 0.05, 0), 36, {"fstop": 9}), ("C06", "a", ("@gap", 0.005, -0.10, 0.0), ("@gap", 0, 0.10, 0.0), 34, {"fstop": 11})),
    cam("grains", ("C06", "a", (0.20, -1.55, 0.72), ("@heart", 0, 0, 0.02), 32, {"fstop": 9}), ("C06", 1, (0.28, -1.80, 0.74), ("@heart", 0, 0, 0.0), 32, {"fstop": 9})),
    # C07: chân dậm, chồng cam đổ -> cùng góc, chồng hạt sụp thành bùn
    cam("stall", ("C07", 0, (0.35, -1.60, 0.62), ("@stack", -0.16, 0, -0.14), 34, {"fstop": 7}), ("C07", "stack", (0.26, -1.42, 0.60), ("@stack", -0.04, 0, -0.08), 34, {"fstop": 7})),
    cam("grains", ("C07", "stack", (0.26, -1.80, 0.72), ("@heart", 0, 0, 0.0), 32, {"fstop": 9}), ("C07", 1, (0.10, -1.62, 0.62), ("@heart", 0, 0, -0.10), 32, {"fstop": 9})),
    # C08: quả cân bé xíu đặt thêm -> khối đặc bỗng xoáy, kim vọt
    cam("shear", ("C08", 0, (0.34, -0.36, 1.46), (0.03, 0.42, 1.26), 42, {"fstop": 8}), ("C08", "and", (0.24, -0.28, 1.40), (0.01, 0.42, 1.24), 42, {"fstop": 8})),
    cam("shear", ("C08", "and", (-0.14, -0.20, 1.16), ("@cup", 0.0, 0, 0.0), 42, {"fstop": 8}), ("C08", "million", (-0.06, -0.14, 1.14), ("@cup", 0.0, 0, 0.01), 42, {"fstop": 8})),
    cam("shear", ("C08", "million", (0.10, -0.66, 1.16), (0.15, 0.36, 1.02), 40, {"fstop": 8}), ("C08", 1, (0.14, -0.52, 1.13), (0.16, 0.36, 1.03), 40, {"fstop": 8}), chip=[0.5, 0.26]),
    # C09: mặt cắt bãi cát, chân tụt xuống, chậm lại
    cam("sinking", ("C09", 0, (0.45, -2.10, 0.22), (0, 0, -0.05), 32, {"fstop": 6}), ("C09", "but", (0.34, -1.75, -0.12), (0, 0, -0.34), 32, {"fstop": 6})),
    cam("sinking", ("C09", "but", (-0.36, -1.18, -0.52), ("@shins", 0, 0, -0.06), 34, {"fstop": 6}), ("C09", 1, (-0.28, -1.08, -0.60), ("@shins", 0, 0, -0.04), 34, {"fstop": 6})),
    # C10: cát và người cùng cỡ lên cân -> đĩa cát chìm xuống
    cam("balance", ("C10", 0, (0.26, -0.72, 1.20), ("@beam", 0, 0, 0.0), 40, {"fstop": 8}), ("C10", "twice", (0.14, -0.58, 1.14), ("@beam", 0, 0, 0.0), 40, {"fstop": 8})),
    cam("balance", ("C10", "twice", (-0.36, -0.60, 1.16), ("@beam", 0, 0, -0.01), 38, {"fstop": 8}), ("C10", 1, (-0.24, -0.54, 1.12), ("@beam", 0, 0, -0.01), 38, {"fstop": 8}), chip=[0.5, 0.26]),
    # C11: nút bấc bập bềnh -> người bập bềnh cùng nhịp
    cam("cork", ("C11", 0, (0.16, -0.20, 1.00), ("@cork", 0, 0, 0.0), 44, {"fstop": 9}), ("C11", "and", (0.09, -0.10, 0.96), ("@cork", 0, 0, 0.0), 44, {"fstop": 9})),
    cam("floating", ("C11", "and", (0.60, -1.95, 0.40), ("@man", 0, 0, -0.14), 34, {"fstop": 5}), ("C11", 1, (0.44, -1.70, 0.34), ("@man", 0, 0, -0.12), 34, {"fstop": 5}), soft=30),
    # C12: bàn rung, hạt chìm tới nửa rồi thôi
    cam("shaker", ("C12", 0, (0.34, -0.66, 1.26), (0.02, 0.50, 1.12), 38, {"fstop": 7}), ("C12", "as", (0.24, -0.50, 1.18), (0.02, 0.45, 1.06), 38, {"fstop": 7})),
    cam("shaker", ("C12", "as", (-0.18, -0.34, 1.20), ("@beads", 0.0, 0, -0.02), 42, {"fstop": 9}), ("C12", 1, (-0.08, -0.26, 1.15), ("@beads", 0.0, 0, -0.02), 42, {"fstop": 9}), soft=20),
    # C13: cố rút chân, cát giữ lại
    cam("trap", ("C13", 0, (-0.85, -1.85, 0.62), ("@man", 0, 0, -0.16), 34, {"fstop": 5}), ("C13", 1, (-0.55, -1.40, 0.34), ("@man", 0, 0, -0.16), 34, {"fstop": 5}), soft=10),
    # C14: nước dâng lên, hạt lắng xuống ép khít
    cam("packing", ("C14", 0, (0.40, -1.55, -0.14), ("@shins", 0, 0, 0.18), 34, {"fstop": 6}), ("C14", "and", (0.28, -1.28, -0.36), ("@shins", 0, 0, 0.06), 34, {"fstop": 6})),
    cam("packing", ("C14", "and", (-0.30, -0.98, -0.66), ("@shins", -0.02, 0, -0.06), 38, {"fstop": 7}), ("C14", 1, (-0.20, -0.82, -0.72), ("@shins", -0.04, 0, -0.08), 38, {"fstop": 7})),
    # C15: bàn chân bị giữ chặt -> cầu nâng đưa cả chiếc xe lên
    cam("held", ("C15", 0, (0.38, -1.15, -0.55), ("@shins", 0, 0, -0.06), 36, {"fstop": 7}), ("C15", "take", (0.26, -0.95, -0.66), ("@shins", 0, 0, -0.10), 36, {"fstop": 7})),
    cam("lift_bay", ("C15", "take", (0.95, -4.40, 0.75), ("@car", -0.05, -1.0, -0.05), 21, {"fstop": 8}), ("C15", 1, (0.75, -4.40, 0.95), ("@car", -0.08, -1.0, -0.15), 21, {"fstop": 8}), chip=[0.5, 0.24]),
    # C16: hai người bạn kéo -> mặt người mắc kẹt nhăn lại, tay giơ lên
    cam("drag", ("C16", 0, (-4.70, -3.30, 1.20), (0.25, -1.50, 0.66), 29, {"fstop": 7}), ("C16", "because", (-4.35, -3.00, 1.05), (0.25, -1.45, 0.64), 29, {"fstop": 7})),
    cam("drag", ("C16", "because", (-0.62, -1.80, 0.62), ("@man", 0.02, 0, -0.08), 34, {"fstop": 5}), ("C16", 1, (-0.48, -1.58, 0.55), ("@man", 0.02, 0, -0.08), 34, {"fstop": 5}), soft=14),
    # C17: chân ngọ nguậy, khe hở mở ra, nước rỉ xuống
    cam("wiggle", ("C17", 0, (-0.36, -1.35, -0.30), ("@shins", 0, 0, 0.06), 34, {"fstop": 6}), ("C17", "and", (-0.22, -1.08, -0.46), ("@shins", 0, 0, 0.0), 34, {"fstop": 6}), soft=20),
    cam("wiggle", ("C17", "and", (0.34, -0.92, -0.38), ("@shins", 0.05, 0, 0.14), 38, {"fstop": 7}), ("C17", 1, (0.24, -0.84, -0.56), ("@shins", 0.05, 0, 0.0), 38, {"fstop": 7}), soft=20),
    # C18: ngả lưng, hai chân trồi lên khỏi cát
    cam("lifted", ("C18", 0, (1.55, -1.75, 0.80), (0.0, 0.25, 0.22), 32, {"fstop": 7}), ("C18", 1, (1.25, -2.05, 1.15), (0.0, 0.35, 0.18), 32, {"fstop": 7})),
    # C19: ba người ngồi thở -> lia sang vệt nước bạc đang bò tới
    cam("incoming", ("C19", 0, (0.35, -2.75, 1.15), ("@man", 0, 0, -0.12), 32, {"fstop": 6}), ("C19", "because", (0.25, -2.40, 1.20), ("@man", 0.05, 0.2, -0.10), 32, {"fstop": 6})),
    cam("incoming", ("C19", "because", (1.85, 0.60, 0.55), ("@edge", -0.50, 0.3, 0.02), 30, {"fstop": 8}), ("C19", 1, (1.35, 0.55, 0.26), ("@edge", -0.55, 0.3, 0.04), 30, {"fstop": 8})),
    # C20: nước tràn vào cái hố hình người -> trở về khung đầu
    cam("hole", ("C20", 0, (0.60, 2.15, 1.10), ("@hole", 0, -0.75, 0.30), 30, {"fstop": 8}), ("C20", "tide", (0.42, 1.85, 0.88), ("@hole", 0, -0.60, 0.26), 30, {"fstop": 8})),
    cam("again", ("C20", "tide", (0.66, -3.80, 1.28), (0.0, 0, 0.50), 34, {"fstop": 5}), ("C20", 1, *OPEN)),
]

COVERS = [("C01", 0.9, 1.0, "CAN IT SWALLOW YOU?"), ("C02", 0.85, 1.0, "WHY HE FLOATS"), ("C14", 0.8, 1.0, "THE REAL TRAP")]
FOLEY = [
    sound("C01", "sinking", "squeeze", -7), sound("C01", "quicksand", "squeeze", -8), sound("C01", "but", "gasp", -11), sound("C01", "stop", "squeeze", -9),
    sound("C02", "waist", "squeeze", -9), sound("C02", "float", "breath_out", -10),
    rhythm(("C03", 0), ("C03", "swallow"), "clothes", 0.7, -19), sound("C03", "swallow", "gasp", -10),
    sound("C04", "scooped", "squeeze", -7), sound("C04", "up", "step_wet", -11), sound("C04", "pickle", "clank", -13), sound("C04", "jar", "snap", -14),
    sound("C05", "sand", "rush", -13), sound("C05", "clay", "rush", -15), sound("C05", "salty", "splash", -12), sound("C05", "water", "bubbles", -14),
    sound("C06", "oranges", "whoosh", -12), sound("C06", "a", "bubbles", -14),
    sound("C07", "step", "thud", -5), sound("C07", "and", "rush", -11), sound("C07", "soup", "splash", -7),
    sound("C08", "percent", "clank", -14), sound("C08", "flow", "power_up", -12), sound("C08", "million", "whoosh", -12),
    sound("C09", "down", "squeeze", -7), sound("C09", "but", "bubbles", -13),
    sound("C10", "quicksand", "thud", -11), sound("C10", "twice", "clank", -13),
    sound("C11", "bob", "drip", -12), sound("C11", "cork", "drip", -12), sound("C11", "stop", "breath_out", -12),
    rhythm(("C12", 0), ("C12", 1), "shiver", 0.9, -19),
    sound("C13", "real", "squeeze", -7), sound("C13", "trap", "breath_in", -10),
    sound("C14", "settles", "rush", -14), sound("C14", "packs", "squeeze", -5), sound("C14", "legs", "heart", -12),
    sound("C15", "one", "squeeze", -7), sound("C15", "force", "power_up", -11), sound("C15", "car", "clank", -9),
    sound("C16", "friends", "squeeze", -10), sound("C16", "drag", "breath_in", -9), sound("C16", "hurt", "gasp", -9),
    sound("C17", "wiggle", "squeeze", -12), sound("C17", "water", "drip", -12), sound("C17", "trickle", "bubbles", -12),
    sound("C18", "sand", "squeeze", -9), sound("C18", "go", "breath_out", -9),
    sound("C19", "sea", "rush", -12),
    sound("C20", "swallow", "rush", -12), sound("C20", "tide", "splash", -7),
]
SOUNDS = {**dict.fromkeys(("sink", "floating", "trap", "drag", "lifted", "incoming", "hole", "again", "lake"), "riverside"), **dict.fromkeys(("mixing", "shear", "balance", "shaker", "cork"), "sportlab"),
          **dict.fromkeys(("grains", "sinking", "packing", "held", "wiggle"), "body"), "cinema": "museum", "stall": "park", "lift_bay": "home"}
