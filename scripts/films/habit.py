"""D-057 — phim "thói quen mất bao lâu": góc máy, bìa, tiếng động. Sân khấu: engines/closeup/films/habit*.py."""

from scripts.films.kit import cam, rhythm, sound

CAL = (2.69, -2.03, 1.49)                                                          # ô 20 trên tờ lịch
CAMS = [
    # C01 sáng mùa đông, nửa đường của một lần ngồi xuống · vạch dấu ×
    cam("k_squat", ("C01", 0, (0.10, -2.62, 0.21), (-0.22, -1.0, 0.44), 27, {"fstop": 2.8, "focus": ("mia.chest", 0, 0, 0)}), ("C01", "habit", (0.02, -2.50, 0.25), (-0.28, -0.9, 0.52), 27, {"focus": ("mia.chest", 0, 0, 0)})),
    cam("k_cal", ("C01", "habit", (1.62, -1.36, 1.66), (2.66, -2.00, 1.50), 38, {"fstop": 2.8, "focus": CAL}), ("C01", 1, (1.86, -1.52, 1.62), CAL, 44, {"focus": CAL})),
    # C02 lướt dọc hàng dấu, dừng ở vòng tròn đỏ · mặt chị đầy hy vọng
    cam("k_cal", ("C02", 0, (2.585, -1.76, 1.515), (2.69, -1.85, 1.490), 32, {"fstop": 4.0}), ("C02", "twenty-one", (2.560, -1.95, 1.512), (2.69, -2.045, 1.488), 30, {"fstop": 4.0}), ("C02", 0.56, (2.552, -1.965, 1.514), (2.69, -2.050, 1.488), 30, {"fstop": 4.0})),
    cam("k_cal", ("C02", 0.56, (2.40, -2.95, 1.50), (2.42, -1.95, 1.47), 36, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C02", 1, (2.38, -2.80, 1.49), (2.41, -1.95, 1.47), 38, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    # C03 qua vai bác sĩ · bệnh nhân nâng gương · gương mặt mới trong gương
    cam("office", ("C03", 0, (0.78, 1.72, 1.62), (0.08, -0.55, 1.10), 34, {"fstop": 2.8, "focus": ("pat.eyes", 0, 0, 0)}), ("C03", "watching", (0.62, 1.50, 1.50), (0.10, -0.70, 1.12), 38, {"fstop": 2.8, "focus": ("pat.eyes", 0, 0, 0)})),
    cam("office", ("C03", "watching", (-1.30, -0.62, 1.24), (0.12, -0.84, 1.13), 42, {"fstop": 2.8, "focus": ("pat.eyes", 0, 0, 0)}), ("C03", "used", (-1.10, -0.70, 1.23), (0.12, -0.86, 1.155), 44, {"fstop": 2.8, "focus": ("pat.eyes", 0, 0, 0)})),
    cam("office", ("C03", "used", ("@mirror", -0.440, -0.955, 0.120), ("@mirror", 0, 0, -0.01), 50, {"fstop": 4, "focus": ("@mirror", 0.1, 0.30, 0)}), ("C03", 1, ("@mirror", -0.375, -0.815, 0.106), ("@mirror", 0, 0, -0.005), 52, {"fstop": 4, "focus": ("@mirror", 0.1, 0.30, 0)})),
    # C04 toà nhà lúc chạng vạng · lướt qua hai căn phòng, vòng đỏ cùng loé · lùi ra, đèn yếu dần
    cam("block", ("C04", 0, (2.6, -23.0, 4.2), (0.3, 0, 7.2), 35), ("C04", "really", (1.2, -18.0, 5.0), (0.2, 0, 7.2), 35)),
    cam("block", ("C04", "really", (-3.3, -4.6, 5.15), (-2.9, 1.5, 4.70), 32, {"fstop": 5.6}), ("C04", "twenty-one", (-0.95, -4.3, 5.08), (-0.10, 1.5, 4.62), 32, {"fstop": 5.6}), ("C04", "days", (-0.45, -3.9, 5.02), (0.35, 1.5, 4.56), 33, {"fstop": 5.6})),
    cam("block", ("C04", "days", (-2.6, -15.5, 9.6), (-0.4, 0, 7.6), 33), ("C04", 1, (-1.8, -19.5, 8.8), (-0.1, 0, 7.4), 33)),
    # C05 cùng góc đó ở ngày 22, vai chùng · lần ngồi xuống chậm nhất · chó đặt cằm lên gối
    cam("k_low", ("C05", 0, (2.34, -3.45, 1.22), (2.36, -1.95, 1.30), 34, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C05", "still", (2.36, -3.25, 1.25), (2.36, -1.95, 1.32), 34, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    cam("k_hard", ("C05", "still", (0.20, -3.75, 0.95), ("mia.eyes", 0.08, 0, -0.22), 40, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C05", "you're", (0.28, -3.30, 0.85), ("mia.eyes", 0.04, 0, -0.12), 44, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    cam("k_dog", ("C05", "you're", (0.10, -2.75, 0.92), (-0.12, -1.05, 0.88), 40, {"fstop": 2.8}), ("C05", 1, (0.02, -2.40, 0.86), (-0.16, -1.05, 0.88), 42, {"fstop": 2.8})),
    # C06 chui vào trán
    cam("k_mind", ("C06", 0, ("mia.eyes", 0.85, -0.42, 0.06), ("mia.eyes", 0, 0, 0.0), 42, {"fstop": 2.8}), ("C06", "learning", ("mia.eyes", 0.20, -0.05, 0.055), ("mia.eyes", -0.08, 0, 0.040), 38, {"fstop": 4})),
    # C06 theo một đốm sáng dò đường · lõi kéo mọi đốm về rồi cho đi thành hàng
    cam("brain", ("C06", "learning", ("@lead", 0.30, -2.1, 0.60), ("@lead", -0.05, 0.6, 0.12), 32), ("C06", "on", ("@lead", -0.35, -1.9, 0.55), ("@lead", 0.05, 0.8, 0.15), 32)),
    cam("brain", ("C06", "on", (-3.3, 2.6, 3.0), (0.25, 8.6, 1.55), 34), ("C06", 1, (-2.4, 3.4, 2.7), (0.45, 8.4, 1.55), 34)),
    # C07 chú chuột tới bên cần · đầu trong như kính · bàn chân nhấn, lõi loé
    cam("lab", ("C07", 0, (0.30, -0.36, 1.005), ("@rat", 0.01, 0, -0.004), 36, {"fstop": 4, "focus": ("@rat", 0, 0, 0)}), ("C07", "cells", (0.20, -0.27, 0.985), ("@rat", 0.0, 0, -0.006), 40, {"fstop": 4, "focus": ("@rat", 0, 0, 0)})),
    cam("lab", ("C07", "cells", ("@rat", 0.075, -0.155, 0.045), ("@rat", 0.004, 0, 0.0), 40, {"fstop": 8}), ("C07", "fire", ("@rat", 0.045, -0.088, 0.028), ("@rat", 0.002, 0, 0.002), 42, {"fstop": 8})),
    cam("lab", ("C07", "fire", ("@rat", 0.130, -0.215, 0.012), ("@rat", 0.006, 0, -0.012), 44, {"fstop": 5.6, "focus": ("@rat", 0, 0, 0)}), ("C07", 1, ("@rat", 0.175, -0.270, 0.035), ("@rat", 0.012, 0, -0.010), 40, {"fstop": 5.6, "focus": ("@rat", 0, 0, 0)})),
    # C08 lướt ngang ba cần, lõi tắt · giọt sữa, lõi loé lần hai · vệt sáng gấp thành một gói
    cam("lab_run", ("C08", 0, ("@rat", 0.045, -0.330, 0.050), ("@rat", 0.0, 0, 0.0), 36, {"fstop": 5.6, "focus": ("@rat", 0, 0, 0)}), ("C08", "it", ("@rat", 0.060, -0.300, 0.030), ("@rat", 0.0, 0, 0.0), 37, {"fstop": 5.6, "focus": ("@rat", 0, 0, 0)})),
    cam("lab_run", ("C08", "it", ("@rat", 0.105, -0.135, 0.020), ("@rat", 0.008, 0, -0.008), 46, {"fstop": 6.3, "focus": ("@rat", 0, 0, 0)}), ("C08", "like", ("@rat", 0.092, -0.120, 0.034), ("@rat", 0.008, 0, -0.006), 46, {"fstop": 6.3, "focus": ("@rat", 0, 0, 0)})),
    cam("lab_run", ("C08", "like", (0.40, -0.52, 1.085), (0.215, 0.0, 1.000), 34, {"fstop": 5.6, "focus": ("@pack", 0, 0, 0)}), ("C08", "move", ("@pack", 0.10, -0.30, 0.010), ("@pack", -0.02, 0, -0.032), 38, {"fstop": 5.6, "focus": ("@pack", 0, 0, 0)}), ("C08", 1, ("@pack", 0.12, -0.25, 0.006), ("@pack", -0.02, 0, -0.030), 38, {"fstop": 5.6, "focus": ("@pack", 0, 0, 0)})),
    # C09 cả rạp cùng nhịp bốc · ngang tầm xô bắp · cận xô bắp cũ · mặt Mia, tay tự đưa lên
    cam("cinema", ("C09", 0, (0.75, -3.35, 1.55), (-0.05, 0.5, 1.12), 36, {"fstop": 4, "focus": ("mia.eyes", 0, 0, 0)}), ("C09", "popcorn", (0.25, -2.45, 1.42), (-0.05, 0.3, 1.10), 36, {"fstop": 4, "focus": ("mia.eyes", 0, 0, 0)})),
    cam("cinema", ("C09", "popcorn", (1.25, -1.05, 0.98), (0.10, -0.12, 0.93), 36, {"fstop": 3.2, "focus": ("@tub", 0, 0, 0)}), ("C09", "stale", (0.62, -1.18, 1.02), (-0.06, -0.15, 0.93), 36, {"fstop": 3.2, "focus": ("@tub", 0, 0, 0)})),
    cam("cinema", ("C09", "stale", ("@tub", 0.16, -0.31, 0.24), ("@tub", 0, 0, 0.015), 44, {"fstop": 4}), ("C09", "like", ("@tub", 0.12, -0.24, 0.19), ("@tub", 0, 0, 0.02), 46, {"fstop": 4})),
    cam("cinema", ("C09", "like", (0.48, -1.10, 1.22), ("mia.eyes", 0, 0, -0.05), 48, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C09", 1, (0.36, -0.98, 1.20), ("mia.eyes", 0, 0, -0.04), 50, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    # C10 tay trái vụng về, bắp rơi · nếm ra vị cũ rồi bật cười với bạn
    cam("cinema2", ("C10", 0, (0.58, -0.94, 1.20), ("@tub", 0.02, 0.05, 0.17), 35, {"fstop": 4}), ("C10", "switched", (0.45, -1.02, 1.16), ("@tub", 0.0, 0.06, 0.19), 35, {"fstop": 4})),
    cam("cinema2", ("C10", "switched", (0.16, -1.30, 1.27), (-0.16, 0, 1.10), 40, {"fstop": 3.2, "focus": ("mia.eyes", 0, 0, 0)}), ("C10", 1, (0.10, -1.72, 1.27), (-0.31, 0, 1.10), 37, {"fstop": 3.2, "focus": ("mia.eyes", 0, 0, 0)})),
    # C11 cốc nước ngày 18 · vụt lên qua bốn mùa · anh gập bụng tầng trên cùng
    cam("block2", ("C11", 0, (-4.55, -1.55, 2.02), ("@stu", 0.0, 0, -0.16), 38, {"fstop": 4, "focus": ("@stu", 0, 0, 0)}), ("C11", "days", (-4.20, -0.62, 1.90), ("@stu", -0.02, 0, -0.06), 42, {"fstop": 4, "focus": ("@stu", 0, 0, 0)})),
    cam("block2", ("C11", "days", (1.6, -8.0, 2.1), (0.2, 1.0, 1.9), 30), ("C11", "two", (0.6, -7.0, 13.9), (0.3, 1.0, 13.4), 30)),
    cam("block2", ("C11", "two", ("@top", -1.35, -1.55, 0.16), ("@top", 0.0, 0, -0.13), 40, {"fstop": 4, "focus": ("hero.eyes", 0, 0, 0)}), ("C11", 1, ("@top", -1.10, -1.20, 0.12), ("@top", -0.02, 0, -0.10), 42, {"fstop": 4, "focus": ("hero.eyes", 0, 0, 0)})),
    # C12 gió lật ba tháng dấu gạch · đứng dậy rồi mới nhận ra
    cam("k_pages", ("C12", 0, (1.50, -2.78, 1.66), (2.52, -1.98, 1.60), 44, {"fstop": 4}), ("C12", "took", (1.72, -2.52, 1.62), (2.56, -1.98, 1.58), 44, {"fstop": 4})),
    cam("k_easy", ("C12", "took", (0.55, -3.05, 1.18), ("mia.eyes", 0.02, 0, -0.26), 34, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C12", 1, (0.34, -2.12, 1.43), ("mia.eyes", 0.02, 0, -0.08), 43, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    # C13 ngón tay bấm nút · qua làn hơi, giọt rơi cùng nhịp · toàn cảnh, chó già vươn vai
    cam("k_press", ("C13", 0, (-1.62, 1.86, 1.36), (-1.25, 2.14, 1.255), 42, {"fstop": 3.2}), ("C13", "something", (-1.56, 1.90, 1.16), (-1.27, 2.21, 1.10), 42, {"fstop": 3.2})),
    cam("k_drip", ("C13", "something", (-1.62, 2.31, 1.105), (-1.13, 2.13, 1.060), 36, {"fstop": 2.8, "focus": (-1.28, 2.225, 1.03)}), ("C13", "like", (-1.57, 2.30, 1.095), (-1.09, 2.12, 1.055), 37, {"fstop": 2.8, "focus": (-1.28, 2.225, 1.03)})),
    cam("k_wide", ("C13", "like", (-0.35, -3.75, 0.72), (-0.16, -0.7, 0.72), 30, {"fstop": 4}), ("C13", 1, (-0.25, -3.35, 0.78), (-0.12, -0.7, 0.80), 30, {"fstop": 4})),
    # C14 theo tia ấm từ nút bấm lên mặt · lõi loé, gối chùng, chị bật cười
    cam("k_spark", ("C14", 0, (-0.44, 2.10, 1.50), ("@spark", 0, 0, 0), 40, {"fstop": 5.6, "focus": ("@spark", 0, 0, 0)}), ("C14", "your", (-0.42, 2.18, 1.56), ("@spark", 0, 0, 0), 40, {"fstop": 5.6, "focus": ("@spark", 0, 0, 0)}), ("C14", "start", (-0.44, 2.28, 1.55), ("@spark", 0, -0.02, -0.05), 42, {"fstop": 5.6, "focus": ("@spark", 0, 0, 0)})),
    cam("k_spark", ("C14", "start", (-0.60, 2.16, 1.32), ("mia.eyes", 0, 0, -0.03), 32, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C14", 1, (-0.66, 2.10, 1.26), ("mia.eyes", 0, 0, -0.02), 34, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    # C15 ô trống có chiếc va li · dấu × kế tiếp · khung sàn nhà như lúc đầu, giờ nhẹ tênh
    cam("k_gap", ("C15", 0, (2.52, -1.76, 1.50), (2.69, -1.90, 1.452), 34, {"fstop": 4}), ("C15", "day", (2.55, -1.80, 1.485), (2.69, -1.905, 1.450), 34, {"fstop": 4})),
    cam("k_gap", ("C15", "day", (2.36, -3.00, 1.50), (2.40, -1.93, 1.45), 38, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)}), ("C15", "you're", (2.40, -2.80, 1.50), (2.42, -1.93, 1.45), 38, {"fstop": 2.8, "focus": ("mia.eyes", 0, 0, 0)})),
    cam("k_end", ("C15", "you're", (0.04, -2.56, 0.27), (-0.26, -0.9, 0.62), 27, {"fstop": 2.8, "focus": ("mia.chest", 0, 0, 0)}), ("C15", 1, (0.10, -2.62, 0.21), (-0.22, -1.0, 0.44), 27, {"fstop": 2.8, "focus": ("mia.chest", 0, 0, 0)})),
]
COVERS = [("C02", 0.90, 1.0), ("C05", 0.52, 1.0), ("C12", 0.92, 1.0)]
FOLEY = [
    sound("C01", 0, "breath_in", -10), sound("C01", "habit", "clothes", -12), sound("C01", "take", "snap", -16),
    sound("C02", "twenty-one", "snap", -12), sound("C02", "days", "breath_out", -14),
    sound("C03", "watching", "clothes", -14), sound("C03", "used", "breath_in", -14),
    sound("C04", "really", "whoosh", -16), sound("C04", "twenty-one", "power_up", -12), sound("C04", "wasn't", "power_down", -9),
    sound("C05", "still", "clothes", -14), sound("C05", "hard", "breath_out", -8), sound("C05", "lazy", "clothes", -14),
    sound("C06", "is", "whoosh", -12), sound("C06", "on", "power_up", -9),
    rhythm(("C07", 0), ("C07", "cells"), "step_track", 0.22, -24), sound("C07", "fire", "snap", -9), sound("C07", "fire", "ding", -16),
    rhythm(("C08", 0), ("C08", "it"), "step_track", 0.20, -24), sound("C08", "ends", "ding", -14), sound("C08", "packed", "squeeze", -16), sound("C08", "move", "ding", -16),
    rhythm(("C09", 0), ("C09", 1), "clothes", 1.53, -20), sound("C09", "ate", "squeeze", -18), sound("C09", "stale", "squeeze", -14),
    sound("C10", "hand", "clothes", -14), sound("C10", "switched", "breath_in", -14), sound("C10", "off", "breath_out", -14),
    sound("C11", "eighteen", "drip", -14), sound("C11", "days", "rush", -12), sound("C11", "two", "breath_out", -10),
    sound("C12", 0, "whoosh", -16), sound("C12", "took", "clothes", -14), sound("C12", "sixty-six", "breath_out", -14),
    sound("C13", "tie", "snap", -10), rhythm(("C13", "something"), ("C13", "like"), "drip", 0.30, -14), sound("C13", "morning", "clothes", -16),
    sound("C14", "that", "power_up", -16), sound("C14", "signal", "ding", -16),
    sound("C15", "miss", "clothes", -18), sound("C15", "keep", "snap", -16), sound("C15", "not", "clothes", -14), sound("C15", "one", "breath_out", -14),
]
SOUNDS = {**dict.fromkeys(("k_squat", "k_cal", "k_low", "k_hard", "k_dog", "k_mind", "k_pages", "k_easy", "k_press", "k_drip", "k_wide", "k_spark", "k_gap", "k_end"), "home"),
          "office": "museum", "block": "default", "block2": "default", "brain": "body", "lab": "sportlab", "lab_run": "sportlab", "cinema": "atrium", "cinema2": "atrium"}
