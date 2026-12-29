"""Góc máy của phim "Why does running downhill hurt days later?" (D-057). Người, đồ, chuyển động: engines/closeup/films/downhill*.py."""
from scripts.films.kit import cam, rhythm, sound

DIP = 0.27                                                                         # độ dốc của đường mòn (downhill_kit.STEEP)


def by(dx, dy, h, who="ben", dip=DIP):
    """Điểm cách chân người (dx, dy) mét, cao `h` mét trên mặt dốc tại chính chỗ đó: máy không bao giờ chui xuống đất."""
    return (f"@{who}", dx, dy, round(dy * dip + h, 3))


F4, F28, F56 = {"fstop": 4}, {"fstop": 2.8}, {"fstop": 5.6}
CHASE = (by(0.30, 1.50, 0.20), by(0.02, -1.0, 0.44), 24, F4)

CAMS = [
    # C01: đuổi sát gót giày · nụ cười lao về phía mình · một thoáng tương lai: đứng hình trên cầu thang
    cam("c01", ("C01", 0, *CHASE), ("C01", "downhill", by(0.44, 1.10, 0.30), by(0.02, -1.0, 0.62), 25, F4)),
    cam("c01", ("C01", "downhill", by(-0.75, -3.1, 0.62), ("ben.eyes", 0, 0, -0.30), 38, F4), ("C01", "later", by(-0.45, -1.75, 1.0), ("ben.eyes", 0, 0, -0.12), 40, F4)),
    cam("c01s", ("C01", "later", (-0.50, -0.95, 1.55), ("ben.eyes", -0.03, 0, -0.42), 30, F4), ("C01", 1, (-0.40, -0.55, 1.75), ("ben.eyes", -0.03, 0, -0.32), 32, F4)),
    # C02: cả con dốc, Ben bé tí lao xuống · sát sỏi: gót chạm, đế bẹp, vòng bụi lớn cạnh vòng bụi nhỏ của đất phẳng
    cam("c02", ("C02", 0, by(-4.6, -5.6, 1.1), by(0.0, 0.0, 0.95), 40, F56), ("C02", "landings", by(-3.4, -4.2, 0.9), by(0.0, 0.0, 0.95), 42, F56)),
    cam("c02", ("C02", "landings", ("@hit", -0.70, -0.74, -0.06), ("@hit", -0.12, -0.02, 0.120), 40, F56), ("C02", 1, ("@hit", -0.42, -0.84, -0.05), ("@hit", -0.12, 0.00, 0.100), 42, F56), chip=[0.5, 0.14]),
    # C03: cẳng chân kính, vòng sáng trắng chạy lên gối · ghế nghỉ: Ben sờ xương bánh chè, bà Ruth lắc đầu
    cam("c03r", ("C03", 0, by(-1.25, -0.75, 0.42), by(-0.02, -0.08, 0.40), 38, F4), ("C03", "on", by(-0.98, -0.62, 0.50), by(-0.02, -0.08, 0.44), 42, F4)),
    cam("c03b", ("C03", "on", ("@ben", -0.75, -2.85, 0.86), ("@ben", 0.44, 0, 0.90), 35, F4), ("C03", 1, ("@ben", -0.45, -2.60, 0.94), ("@ben", 0.44, 0, 0.94), 35, F4)),
    # C04: ngón tay chỉ cao hơn một gang · đùi trước sáng cam theo từng cú chạm
    cam("c03b", ("C04", 0, ("@ben", -0.72, -1.55, 0.86), ("@ben", -0.02, -0.28, 0.68), 40, F28), ("C04", "your", ("@ben", -0.48, -1.38, 0.96), ("@ben", 0.02, -0.18, 0.84), 40, F28)),
    cam("c04r", ("C04", "your", by(-0.95, -0.95, 0.50), by(-0.05, -0.12, 0.54), 46, F4), ("C04", 1, by(-0.80, -0.94, 0.66), by(-0.05, -0.12, 0.62), 46, F4)),
    # C05: ném mũ trúng móc, ăn mì, nắng quét qua tường hai ngày trong một đường lướt ngang · sáng ngày thứ hai: đứng dậy không nổi
    cam("c05h", ("C05", 0, (-0.75, -2.25, 1.42), (-0.12, 0.6, 1.42), 30, F4), ("C05", "takes", (-0.35, -2.15, 1.42), (0.02, 0.6, 1.40), 30, F4), ("C05", "peaks", (0.35, -2.05, 1.38), (0.10, 0.6, 1.36), 32, F4)),
    cam("c05b", ("C05", "peaks", (-0.30, -2.25, 0.95), (-0.98, 0.10, 0.98), 36, F28), ("C05", "two", (-0.55, -1.95, 1.05), (-1.0, 0.05, 1.08), 38, F28), ("C05", 1, (-0.72, -1.55, 1.12), (-1.0, 0.10, 1.10), 40, F28), chip=[0.5, 0.15]),
    # C06: từ chân cầu thang nhìn lên, dài hun hút · qua song lan can: đùi chân trên sáng lúc gối gập · mặt nhăn, bà hàng xóm vỗ vai
    cam("c06", ("C06", 0, (-0.10, -1.35, 0.55), (0.05, 2.2, 2.10), 24, F56), ("C06", "stairs", (0.0, -0.85, 0.85), (0.05, 2.2, 2.25), 25, F56)),
    cam("c06", ("C06", "stairs", ("@ben", 1.35, -0.95, 0.30), ("@ben", -0.02, 0.08, 0.62), 40, F4), ("C06", "mean", ("@ben", 1.25, -0.80, 0.45), ("@ben", -0.02, 0.08, 0.66), 42, F4)),
    cam("c06", ("C06", "mean", ("@ben", 1.35, -1.15, 1.42), ("ben.eyes", -0.08, 0.0, -0.12), 38, F28), ("C06", 1, ("@ben", 1.12, -0.95, 1.50), ("ben.eyes", -0.09, 0.0, -0.09), 40, F28)),
    # C07: sát tờ lịch, chiếc giày nhỏ · nắng quét từng tuần, lá ngoài cửa sổ hoá vàng · hai bậc một, ngoái lại ngơ ngác
    cam("c07h", ("C07", 0, (-1.00, -0.08, 1.50), (0.04, 0.62, 1.50), 28, F4), ("C07", "protect", (-0.84, -0.02, 1.52), (0.05, 0.60, 1.49), 29, F4)),
    cam("c07h", ("C07", "protect", (-0.30, -0.76, 1.56), (-0.02, 0.92, 1.56), 24, F56), ("C07", "up", (-0.12, -0.72, 1.56), (0.12, 0.92, 1.56), 25, F56)),
    cam("c07s", ("C07", "up", (1.75, 1.35, 1.95), ("@ben", 0.0, 0, 0.95), 26, F4), ("C07", 1, (1.15, -1.95, 1.15), ("@ben", 0.0, 0, 1.18), 32, F4), chip=[0.5, 0.15]),
    # C08: thời gian chạy ngược: giật lùi lên cầu thang · dốc núi khựng lại giữa sải chân
    cam("c08s", ("C08", 0, (1.10, -1.75, 1.10), ("@ben", 0.0, 0, 1.0), 30, F4), ("C08", "on", (0.95, -1.35, 1.30), ("@ben", 0.0, 0, 1.0), 30, F4)),
    cam("c08h", ("C08", "on", by(-2.3, -1.9, 0.75), by(0, 0, 0.85), 32, F4), ("C08", "hill", by(-1.7, -1.75, 0.60), by(0, -0.05, 0.75), 33, F4), ("C08", 1, by(-0.95, -1.35, 0.30), by(-0.06, -0.30, 0.42), 36, F4)),
    # C09: bám ngang sườn dốc, xe đạp vượt qua · đùi kính lúc chạm đất · đĩa phanh đỏ rực
    cam("c09", ("C09", 0, by(-2.5, -1.4, 0.80), by(0.15, 0.0, 0.90), 32, F4), ("C09", "thighs", by(-2.1, -2.0, 0.66), by(0.15, -0.1, 0.86), 32, F4)),
    cam("c09", ("C09", "thighs", by(-0.72, -0.92, 0.62), by(-0.05, -0.12, 0.60), 46, F4), ("C09", "brakes", by(-0.64, -0.82, 0.60), by(-0.05, -0.12, 0.60), 48, F4)),
    cam("c09", ("C09", "brakes", ("@disc", -0.36, -0.10, 0.05), ("@disc", 0, 0.012, 0.010), 50, F56), ("C09", 1, ("@disc", -0.28, -0.05, 0.03), ("@disc", 0, 0.012, 0.012), 50, F56)),
    # C10: lướt dọc băng chúc xuống · gót chạm, tên lực phanh đẩy ngược · tên cam dài gấp 1,73 lần tên nhạt
    cam("c10", ("C10", 0, (-2.05, -2.15, 0.75), (0.05, -0.15, 1.02), 28, F4), ("C10", "braking", (-1.75, -0.75, 1.05), (0.05, -0.05, 1.05), 28, F4)),
    cam("c10", ("C10", "braking", ("@foot", -1.05, -0.62, 0.10), ("@foot", -0.05, 0.10, 0.10), 34, F4), ("C10", "seventy-three", ("@foot", -1.00, -0.30, 0.16), ("@foot", -0.05, 0.16, 0.10), 34, F4)),
    cam("c10", ("C10", "seventy-three", ("@foot", -1.55, 0.05, 0.42), ("@foot", 0.05, 0.22, 0.32), 32, F4), ("C10", 1, ("@foot", -1.40, -0.30, 0.30), ("@foot", 0.05, 0.20, 0.28), 32, F4), chip=[0.5, 0.14]),
    # C11: bay giữa các thớ cơ như dây chão · nhìn ngang: đang ghì mà vẫn bị kéo dài
    cam("c11a", ("C11", 0, (0.02, -0.01, 1.35), (0.030, 0.045, 0.55), 17, {"fstop": 5.6, "roll": -10}), ("C11", "while", (-0.02, 0.01, 0.25), (-0.035, 0.050, -0.55), 18, {"fstop": 5.6, "roll": 14}), lamp=0.65),
    cam("c11b", ("C11", "while", (0.50, -1.50, 0.25), (0.0, 0.05, 0.06), 34, F56), ("C11", 1, (-0.22, -1.62, -0.12), (0.0, 0.05, -0.10), 32, F56), lamp=0.6),
    # C12: trượt dọc chuỗi mắt xích · một mắt tuột hẳn · chuỗi võng, cả sợi rùng mình
    cam("c12", ("C12", 0, (0.30, -0.62, 1.28), (0.0, 0.0, 1.02), 32, F56), ("C12", "pulled", (-0.12, -0.52, 0.62), (0.0, 0.0, 0.48), 34, F56), lamp=0.55),
    cam("c12", ("C12", "pulled", ("@weak", -0.30, -0.46, 0.10), ("@weak", 0.0, 0.0, 0.0), 34, F56), ("C12", "and", ("@weak", 0.10, -0.48, 0.02), ("@weak", 0.0, 0.0, 0.0), 32, F56), lamp=0.55),
    cam("c12", ("C12", "and", ("@weak", 0.42, -0.62, -0.42), ("@weak", 0.03, 0.02, 0.02), 32, F56), ("C12", 1, ("@weak", 0.22, -1.02, -0.18), ("@weak", 0.02, 0.02, 0.02), 32, F56), lamp=0.6),
    # C13: đêm, một chân gác ngoài chăn · (trong cơ) · một mắt mở ra: "ow"
    cam("c13n", ("C13", 0, (0.62, -0.55, 1.75), (-0.92, 1.22, 0.64), 30, F4), ("C13", "muscle", (0.25, -0.25, 1.50), (-0.94, 1.26, 0.66), 31, F4)),
    cam("c13i", ("C13", "muscle", ("@lead", 0.10, -0.62, 0.10), ("@lead", -0.06, 0, 0.0), 30, F56), ("C13", "signals", ("@lead", -0.05, -0.52, 0.03), ("@lead", 0.0, 0, 0.0), 32, F56), ("C13", "touchy", ("@lead", -0.16, -0.40, 0.02), ("@lead", 0.03, 0.02, 0.03), 34, F56), lamp=0.6),
    cam("c13f", ("C13", "touchy", (-0.42, 1.18, 1.12), ("ben.eyes", 0, -0.02, -0.02), 42, F28), ("C13", 1, (-0.52, 1.24, 1.06), ("ben.eyes", 0, -0.02, 0), 44, F28)),
    # C14: mảnh hỏng trôi đi, mắt mới khoá vào · chuột bạch tung tăng xuống dốc · hai chuỗi cạnh nhau, mắt mới khoá dần từ dưới lên
    cam("c14a", ("C14", 0, (0.34, -0.62, -0.30), (0.0, 0.0, -0.02), 32, F56), ("C14", "rats", (-0.14, -0.55, 0.10), (0.0, 0.0, 0.02), 34, F56), lamp=0.55),
    cam("c14r", ("C14", "rats", (0.30, -0.36, 1.150), ("@rat", -0.005, 0.028, -0.010), 44, F56), ("C14", "grew", (0.17, -0.40, 1.090), ("@rat", -0.005, 0.022, -0.008), 46, F56)),
    cam("c14c", ("C14", "grew", ("@grow", 0.42, -0.86, 0.02), ("@grow", 0.03, 0, 0.12), 32, F28), ("C14", "of", ("@both", 0.30, -1.45, -0.42), ("@both", 0.0, 0, -0.18), 32, F28), ("C14", 1, ("@both", 0.06, -1.85, -0.18), ("@both", 0.0, 0, -0.10), 32, F28), lamp=0.55),
    cam("c15a", ("C15", 0, (0.22, -0.62, -0.35), (0.0, 0.0, -0.05), 32, F56), ("C15", "next", (-0.16, -1.05, 0.12), (0.0, 0.0, 0.0), 32, F56), lamp=0.55),
    # C15: dốc mùa thu, sờ đùi chờ đau mà không thấy gì
    cam("c15h", ("C15", "next", by(-0.95, -2.75, 1.05), by(0.24, 0, 1.12), 34, F4), ("C15", 1, by(-0.45, -2.10, 1.34), by(0.27, 0, 1.36), 36, F4)),
    # C16: ngước nhìn núi rồi quay xuống đồi cỏ · lướt ngang bên hai người chạy bước ngắn
    cam("c16a", ("C16", 0, ("@ben", -1.35, -2.70, 0.70), ("@ben", 0.32, 0, 1.40), 32, F56), ("C16", "short", ("@ben", -0.55, -2.35, 1.05), ("@ben", 0.32, 0, 1.34), 34, F56)),
    cam("c16b", ("C16", "short", ("@ben", -2.55, -1.95, 0.72), ("@ben", 0.30, -0.30, 1.00), 32, F56), ("C16", 1, ("@ben", -1.75, -2.75, 0.92), ("@ben", 0.36, -0.30, 1.12), 34, F56)),
    # C17: thở êm bằng mũi · đùi sáng theo cú chạm · sát gót giày, khung cuối nối về khung đầu
    cam("c17", ("C17", 0, by(-0.55, -1.45, 1.28), ("ben.eyes", 0, 0, -0.17), 58, F28), ("C17", 0.42, by(-0.34, -1.32, 1.34), ("ben.eyes", 0, 0, -0.15), 60, F28)),
    cam("c17", ("C17", 0.42, by(-0.92, -0.98, 0.62), by(-0.05, -0.12, 0.56), 44, F4), ("C17", "the", by(-0.72, -0.92, 0.56), by(-0.05, -0.12, 0.54), 44, F4)),
    cam("c17", ("C17", "the", by(0.52, 1.25, 0.40), by(0.02, -1.0, 0.56), 25, F4), ("C17", 1, *CHASE)),
]
COVERS = [("C06", 0.90, 1.0), ("C09", 0.50, 1.0), ("C01", 0.50, 1.0)]
FOLEY = [
    rhythm(("C01", 0), ("C01", "later"), "step_road", 0.37, -9), sound("C01", 0, "rush", -14), sound("C01", "later", "snap", -13), sound("C01", "later", "breath_in", -14),
    rhythm(("C02", 0), ("C02", "landings"), "step_road", 0.37, -15), sound("C02", "landings", "power_down", -15), sound("C02", "hit", "step_road", -4), sound("C02", "hit", "whoosh", -14), sound("C02", "harder", "drip", -22),
    sound("C03", 0, "whoosh", -16), sound("C03", "pounding", "step_road", -9), sound("C03", "joints", "clothes", -15), sound("C04", "sore", "clothes", -17), sound("C04", "thighs", "step_road", -9), sound("C04", "thighs", "power_up", -18),
    sound("C05", 0, "whoosh", -14), sound("C05", "the", "clothes", -15), sound("C05", "time", "whoosh", -17), sound("C05", "two", "clothes", -14), sound("C05", "days", "breath_out", -11),
    sound("C06", "day", "step_belt", -17), sound("C06", "stairs", "step_belt", -14), sound("C06", "feel", "squeeze", -15), sound("C06", "mean", "breath_in", -10), sound("C06", "mean", "clothes", -16),
    sound("C07", "one", "snap", -17), sound("C07", "protect", "whoosh", -15), sound("C07", "you", "whoosh", -19), rhythm(("C07", "up"), ("C07", 1), "step_belt", 0.36, -12),
    sound("C08", 0, "rush", -10), sound("C08", "on", "whoosh", -12), sound("C08", "hill", "power_down", -11),
    sound("C09", 0, "rush", -11), rhythm(("C09", 0), ("C09", "brakes"), "step_road", 0.37, -12), sound("C09", "thighs", "power_up", -16), sound("C09", "brakes", "brake", -6),
    rhythm(("C10", 0), ("C10", "braking"), "step_belt", 0.36, -10), sound("C10", "braking", "power_down", -17), sound("C10", "force", "step_belt", -6), sound("C10", "jumped", "whoosh", -13), sound("C10", "seventy-three", "power_up", -14),
    sound("C11", "step", "step_road", -13), sound("C11", "pull", "squeeze", -9), sound("C11", "stretched", "squeeze", -10),
    sound("C12", "links", "squeeze", -15), sound("C12", "too", "squeeze", -10), sound("C12", "far", "snap", -6), sound("C12", "leaves", "shiver", -14),
    sound("C13", 0, "clothes", -21), sound("C13", "muscle", "heart", -15), sound("C13", "signals", "drip", -14), sound("C13", "make", "drip", -17), sound("C13", "nerves", "power_up", -18), sound("C13", "touchy", "breath_in", -11),
    sound("C14", "rebuilds", "snap", -13), rhythm(("C14", "rats"), ("C14", "grew"), "step_belt", 0.22, -22), rhythm(("C14", "grew"), ("C14", "links"), "snap", 0.17, -17), sound("C14", "links", "ding", -17),
    sound("C15", "the", "squeeze", -17), rhythm(("C15", "next"), ("C15", 1), "step_road", 0.36, -14), sound("C15", "hurts", "clothes", -16), sound("C15", "less", "breath_out", -12),
    sound("C16", "one", "clothes", -18), rhythm(("C16", "short"), ("C16", 1), "step_road", 0.33, -15), sound("C16", "gentle", "ding", -21),
    sound("C17", "easy", "breath_in", -13), sound("C17", "lungs", "breath_out", -12), rhythm(("C17", "hard"), ("C17", 1), "step_road", 0.37, -9), sound("C17", "brakes", "rush", -14),
]
SOUNDS = {"c01": "trail", "c01s": "home", "c02": "trail", "c03r": "trail", "c03b": "trail", "c04r": "trail", "c05h": "home", "c05b": "home", "c06": "home", "c07h": "home", "c07s": "home", "c08s": "home", "c08h": "trail", "c09": "trail",
          "c10": "sportlab", "c11a": "body", "c11b": "body", "c12": "body", "c13n": "home", "c13i": "body", "c13f": "home", "c14a": "body", "c14r": "sportlab", "c14c": "body", "c15a": "body", "c15h": "trail", "c16a": "park", "c16b": "park", "c17": "trail"}
