"""Góc máy, bìa, tiếng động của `coals` ("How Can People Walk on Hot Coals?"). Khung cuối (C20) khớp khung đầu (C01)."""
from scripts.films.kit import cam, rhythm, sound

LOW = ((0.64, 0.02, 0.17), (0.0, 1.45, 0.15), 38, {"fstop": 4})

CAMS = [
    # C01: sát mặt than, bàn chân trần tiến tới -> đi ngang theo hai bàn chân
    cam("step", ("C01", 0, *LOW), ("C01", "those", (0.70, -0.16, 0.19), (0.0, 0.85, 0.12), 38, {"fstop": 4})),
    cam("step", ("C01", "those", ("bux.belly", 1.05, -0.75, -0.66), ("bux.belly", 0, -0.12, -0.80), 38, {"fstop": 5}), ("C01", 1, ("bux.belly", 0.88, -0.95, -0.72), ("bux.belly", 0, -0.12, -0.78), 38, {"fstop": 5}), soft=12),
    # C02: kính lúp soi gan bàn chân -> hai người trước hố than
    cam("sole", ("C02", 0, (0.46, -5.36, 0.82), ("@sole", 0.02, 0, 0.0), 50, {"fstop": 5}), ("C02", "and", (0.36, -5.26, 0.74), ("@sole", 0.02, 0, 0.0), 55, {"fstop": 5})),
    cam("sole", ("C02", "and", (1.05, -6.55, 0.95), (-0.02, -4.60, 0.46), 34, {"fstop": 5}), ("C02", 1, (0.80, -6.30, 0.85), (-0.02, -4.60, 0.50), 34, {"fstop": 5})),
    # C03: người đi qua giữa đám đông 1935 -> nhà khoa học quan sát -> người tin vào ý chí
    cam("crowd", ("C03", 0, (0.72, -3.55, 1.35), (-0.25, 0.1, 0.85), 30, {"fstop": 6}), ("C03", "nineteen", (0.60, -3.25, 1.30), (-0.30, 0.1, 0.88), 30, {"fstop": 6})),
    cam("crowd", ("C03", "nineteen", (-0.36, -0.74, 1.47), ("doc.head", 0.05, 0, -0.10), 40, {"fstop": 4}), ("C03", "some", (-0.42, -0.60, 1.47), ("doc.head", 0.05, 0, -0.08), 40, {"fstop": 4})),
    cam("crowd", ("C03", "some", (-0.60, -1.78, 1.42), ("faith.head", 0, 0, -0.13), 33, {"fstop": 4}), ("C03", 1, (-0.66, -1.58, 1.42), ("faith.head", 0, 0, -0.11), 33, {"fstop": 4})),
    # C04: gắp cục than khỏi khay -> than ngang tầm mắt
    cam("lab", ("C04", 0, (0.42, -0.95, 1.22), (-0.14, 0.02, 0.95), 47, {"fstop": 4}), ("C04", "studies", (0.34, -0.85, 1.20), (-0.15, 0.02, 0.97), 47, {"fstop": 4})),
    cam("lab", ("C04", "studies", (0.50, -1.70, 1.38), (0.0, 0.25, 1.24), 38, {"fstop": 4}), ("C04", "nothing", (0.36, -1.50, 1.42), (-0.01, 0.25, 1.28), 38, {"fstop": 4})),
    cam("lab", ("C04", "nothing", (0.10, -1.05, 1.44), ("@coal", 0.040, 0.25, 0.05), 38, {"fstop": 5}), ("C04", 1, (0.02, -0.96, 1.45), ("@coal", 0.035, 0.25, 0.05), 38, {"fstop": 5})),
    # C05: lướt vào cửa lò
    cam("oven", ("C05", 0, (1.05, 0.40, 1.15), (2.20, 0.62, 0.62), 32, {"fstop": 5}), ("C05", 1, (1.62, 0.56, 0.84), (2.36, 0.62, 0.62), 36, {"fstop": 5})),
    # C06: hai nhiệt kế
    cam("probes", ("C06", 0, (1.24, -1.70, 1.26), (1.50, -0.80, 1.04), 40, {"fstop": 7}), ("C06", "pan", (1.38, -1.62, 1.24), (1.50, -0.80, 1.05), 40, {"fstop": 7})),
    cam("probes", ("C06", "pan", (1.60, -1.50, 1.24), (1.505, -0.82, 1.09), 40, {"fstop": 7}), ("C06", 1, (1.50, -1.44, 1.22), (1.505, -0.82, 1.10), 40, {"fstop": 7})),
    # C07: chạm bánh -> rụt tay trước khuôn
    cam("tap", ("C07", 0, (2.02, -1.00, 1.24), (1.42, -0.80, 1.04), 40, {"fstop": 5}), ("C07", "but", (1.92, -1.04, 1.18), (1.42, -0.80, 1.04), 40, {"fstop": 5})),
    cam("tap", ("C07", "but", (2.25, -1.15, 1.40), (1.12, -0.78, 1.16), 34, {"fstop": 5}), ("C07", 1, (2.10, -1.12, 1.34), (1.14, -0.78, 1.16), 34, {"fstop": 5})),
    # C08: nhiệt dồn từ thép vào da
    cam("slam", ("C08", 0, (0.85, -3.3, 0.60), (0.05, 0.1, 0.06), 44, {"fstop": 9}), ("C08", 1, (0.40, -2.7, 0.42), (0.0, 0.1, 0.16), 44, {"fstop": 9})),
    # C09: ổ bánh nhả hơi chậm -> tổ ong than
    cam("probes", ("C09", 0, (1.20, -1.28, 1.16), (1.45, -0.80, 1.02), 50, {"fstop": 5}), ("C09", "and", (1.30, -1.20, 1.14), (1.45, -0.80, 1.02), 50, {"fstop": 5})),
    cam("comb", ("C09", "and", (-0.75, -2.5, 0.10), (-0.05, 0.1, -0.35), 44, {"fstop": 8}), ("C09", 1, (-0.25, -1.95, -0.20), (0.0, 0.1, -0.50), 44, {"fstop": 8})),
    # C10: than và da đua nhau
    cam("race", ("C10", 0, (0.35, -3.9, 0.45), (0, 0.1, -0.12), 42, {"fstop": 9}), ("C10", 1, (-0.25, -3.5, 0.10), (0, 0.1, -0.20), 42, {"fstop": 9}), chip=[0.5, 0.15]),
    # C11: chân nhấc lên, dấu chân sẫm -> đỏ lại
    cam("dims", ("C11", 0, (0.62, -1.10, 0.34), ("@print", 0, 0, 0.06), 38, {"fstop": 5}), ("C11", "the", (0.55, -1.00, 0.38), ("@print", 0, 0, 0.04), 38, {"fstop": 5})),
    cam("dims", ("C11", "the", ("@print", 0.22, -0.52, 0.52), ("@print", 0, 0, 0), 42, {"fstop": 5}), ("C11", 1, ("@print", 0.12, -0.44, 0.46), ("@print", 0, 0, 0), 42, {"fstop": 5})),
    # C12: lõi đỏ bò ra
    cam("core", ("C12", 0, (1.10, -4.3, 1.45), (0, 0.05, 0.02), 42, {"fstop": 9, "roll": 48}), ("C12", 1, (0.45, -3.5, 0.85), (0, 0.05, 0.02), 42, {"fstop": 9, "roll": 56})),
    # C13: hai bàn chân bước đều -> đồng hồ bấm giờ
    cam("pace", ("C13", 0, ("bux.belly", -1.15, -0.95, -0.62), ("bux.belly", 0, -0.12, -0.74), 36, {"fstop": 5}), ("C13", "half", ("bux.belly", -1.05, -1.10, -0.66), ("bux.belly", 0, -0.12, -0.74), 36, {"fstop": 5}), soft=12),
    cam("pace", ("C13", "half", ("@watch", 0.16, 0.42, 0.24), ("@watch", 0, 0, -0.01), 46, {"fstop": 5}), ("C13", 1, ("@watch", 0.14, 0.34, 0.20), ("@watch", 0, 0, 0), 46, {"fstop": 5}), chip=[0.5, 0.15]),
    # C14: từ trên cao, chuỗi dấu chân
    cam("above", ("C14", 0, (0.9, -4.7, 2.6), (0, -0.2, 0.2), 30, {"fstop": 7}), ("C14", "each", (0.5, -4.2, 3.6), (0, -0.4, 0.0), 30, {"fstop": 7})),
    cam("above", ("C14", "each", (0.10, -3.9, 4.3), (0, -0.95, 0), 29, {"fstop": 7}), ("C14", 1, (0.05, -3.4, 4.9), (0, -1.00, 0), 29, {"fstop": 7}), chip=[0.5, 0.15]),
    # C15: ngâm chân
    cam("dip", ("C15", 0, (0.85, -5.75, 0.85), (0, -4.25, 0.48), 38, {"fstop": 5}), ("C15", 1, (0.62, -5.55, 0.78), (0, -4.22, 0.50), 38, {"fstop": 5})),
    # C16: vòm chân -> kẽ ngón -> nốt phồng
    cam("blister", ("C16", 0, (-0.42, -5.34, 0.52), ("@sole", 0, 0, 0), 60, {"fstop": 5}), ("C16", "and", (-0.34, -5.24, 0.48), ("@sole", 0, 0, 0), 60, {"fstop": 5})),
    cam("blister", ("C16", "and", ("@toes", 0.10, -0.32, 0.12), ("@toes", 0, 0, 0), 62, {"fstop": 6}), ("C16", "tend", ("@toes", 0.06, -0.27, 0.09), ("@toes", 0, 0, 0), 62, {"fstop": 6})),
    cam("blister", ("C16", "tend", ("@arch", -0.16, -0.30, 0.05), ("@arch", 0, 0, 0), 62, {"fstop": 6}), ("C16", 1, ("@arch", -0.10, -0.24, 0.03), ("@arch", 0, 0, 0), 62, {"fstop": 6})),
    # C17: khựng lại -> khói quanh gót -> bị kéo ra
    cam("stall", ("C17", 0, (0.55, -2.75, 0.38), (0.05, -0.35, 0.42), 36, {"fstop": 5}), ("C17", "and", (0.42, -1.75, 0.30), (0.03, -0.38, 0.16), 36, {"fstop": 5})),
    cam("stall", ("C17", "and", (-0.60, -2.35, 1.12), (0.20, -0.32, 1.10), 36, {"fstop": 5}), ("C17", 1, (-0.45, -2.05, 1.12), (0.22, -0.32, 1.18), 36, {"fstop": 5})),
    # C18: cào than, lộ đinh đỏ -> gắp lên
    cam("nail", ("C18", 0, (-0.45, -1.42, 0.62), (0.14, -0.55, 0.03), 40, {"fstop": 5}), ("C18", "would", (-0.28, -1.20, 0.48), (0.14, -0.55, 0.02), 42, {"fstop": 5})),
    cam("nail", ("C18", "would", (-0.95, -2.25, 1.15), (0.85, -0.60, 0.95), 34, {"fstop": 5}), ("C18", "metal", (-0.80, -2.10, 1.15), (0.85, -0.60, 0.98), 34, {"fstop": 5})),
    cam("nail", ("C18", "metal", ("@nail", -0.30, -0.62, 0.22), ("@nail", 0, 0, 0), 46, {"fstop": 5}), ("C18", 1, ("@nail", -0.20, -0.50, 0.14), ("@nail", 0, 0, 0), 46, {"fstop": 5})),
    # C19: găng cầm khuôn, tay trần bẻ bánh
    cam("share", ("C19", 0, (2.20, -1.45, 1.42), (1.25, -0.78, 1.10), 36, {"fstop": 5}), ("C19", "remember", (2.05, -1.40, 1.34), (1.28, -0.78, 1.08), 36, {"fstop": 5})),
    cam("share", ("C19", "remember", (1.78, -1.28, 1.16), (1.40, -0.72, 1.02), 40, {"fstop": 5}), ("C19", 1, (1.86, -1.40, 1.20), (1.34, -0.74, 1.08), 40, {"fstop": 5})),
    # C20: hố than về đêm, dấu chân đỏ lại -> về đúng góc khung đầu
    cam("last", ("C20", 0, (0.55, -2.35, 1.05), (0.0, -0.35, 0.0), 34, {"fstop": 6}), ("C20", "and", (0.60, -1.55, 0.62), (0.0, 0.0, 0.02), 34, {"fstop": 6})),
    cam("last", ("C20", "and", (0.60, -0.55, 0.32), (0.0, 1.2, 0.08), 36, {"fstop": 4}), ("C20", 1, *LOW)),
]

COVERS = [("C01", 0.5, 1.0, "BAREFOOT"), ("C02", 0.35, 1.0, "800°F UNBURNED"), ("C07", 0.12, 1.0, "CAKE VS. PAN")]
FOLEY = [
    rhythm(("C01", 0), ("C01", 1), "step_track", 0.5, -13),
    sound("C01", "coals", "rush", -13),
    sound("C02", "walks", "breath_out", -12),
    sound("C03", "some", "cheer", -14),
    sound("C04", "studies", "clank", -13),
    sound("C05", 0.1, "whoosh", -13),
    sound("C05", "oven", "ding", -10),
    sound("C06", "cake", "squeeze", -14),
    sound("C06", "pan", "clank", -14),
    sound("C07", "tap", "squeeze", -10),
    sound("C07", "never", "whoosh", -14),
    sound("C08", "hands", "rush", -9),
    sound("C09", "slowly", "breath_out", -12),
    sound("C10", "moves", "power_up", -15),
    sound("C11", "lands", "step_track", -8),
    sound("C11", "goes", "power_down", -14),
    sound("C12", "needs", "power_up", -14),
    rhythm(("C13", 0), ("C13", 1), "step_track", 0.5, -12),
    sound("C14", 0.05, "whoosh", -14),
    sound("C14", "touches", "cheer", -15),
    sound("C15", 0.12, "splash", -9),
    sound("C15", "burned", "breath_in", -9),
    sound("C16", "blister", "squeeze", -13),
    sound("C17", "walking", "step_track", -9),
    sound("C17", "heat", "gasp", -9),
    sound("C18", "nail", "clank", -8),
    sound("C18", "metal", "clank", -11),
    sound("C19", "remember", "squeeze", -10),
    sound("C20", "fire", "breath_out", -15),
    rhythm(("C20", "second"), ("C20", 1), "step_track", 0.5, -12),
]
SOUNDS = {**dict.fromkeys(("step", "crowd", "dims", "pace", "above", "stall", "nail", "last", "sole", "dip", "blister"), "trail"), **dict.fromkeys(("oven", "probes", "tap", "share"), "home"),
          "lab": "sportlab", **dict.fromkeys(("slam", "comb", "race", "core"), "body")}
