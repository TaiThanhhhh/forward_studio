"""Góc máy của phim "How fast can a skydiver fall?" (D-057). Người, trời, chuyển động: engines/closeup/films/skydive*.py."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: sau vai cô ở cửa máy bay, Leo đã là một chấm · từ ngoài cửa: hít một hơi, ngả ra về phía máy
    cam("c01", ("C01", 0, (0.56, 0.66, 1.20), (-0.20, -1.1, -0.18), 22, {"fstop": 5.6}), ("C01", "a", (0.50, 0.50, 1.24), (-0.20, -1.1, -0.30), 22, {"fstop": 5.6})),
    cam("c01", ("C01", "a", (0.55, -2.0, 0.10), ("ava.eyes", 0, 0, -0.05), 34, {"fstop": 4}), ("C01", "fall", (0.42, -1.85, -0.20), ("ava.eyes", 0, 0, -0.03), 33, {"fstop": 4}), ("C01", 1, ("@ava", 0.10, -2.3, -1.7), ("ava.eyes", 0, 0.05, 0.0), 26, {"fstop": 5.6})),
    # C02: ngang tầm mặt, má gợn sóng · chui xuống dưới, mây vọt lên · qua vai, Leo nhỏ xíu bên dưới
    cam("c02", ("C02", 0, ("ava.eyes", 0.30, -1.10, -0.06), ("ava.eyes", 0, 0, -0.02), 48, {"fstop": 3.5}), ("C02", "one", ("ava.eyes", 0.10, -0.80, -0.10), ("ava.eyes", 0, 0, -0.02), 50, {"fstop": 3.5})),
    cam("c02", ("C02", "one", ("@ava", 0.8, -1.3, -2.1), ("@ava", 0, -0.12, 0), 32, {"fstop": 5.6}), ("C02", "miles", ("@ava", 0.3, -0.8, -2.5), ("@ava", 0, -0.12, 0), 32, {"fstop": 5.6})),
    cam("c02", ("C02", "miles", ("@ava", 0.9, 1.7, 1.5), ("@ava", -0.6, -1.3, -2.0), 27, {"fstop": 8}), ("C02", 1, ("@ava", 0.7, 1.4, 1.7), ("@ava", -0.6, -1.3, -2.2), 27, {"fstop": 8})),
    # C03: đồng hồ trước mặt · sát kim: đứng lại · với tay, khoảng cách tới Leo không đổi
    cam("c03", ("C03", 0, ("@eye", 0.02, 0, 0.03), ("@dial", 0, 0, 0), 30, {"fstop": 5.6}), ("C03", "seconds", ("@eye", -0.02, 0, 0), ("@dial", 0, 0, 0), 36, {"fstop": 5.6})),
    cam("c03", ("C03", "seconds", ("@near", 0, 0, 0.01), ("@dial", 0, 0, 0), 38, {"fstop": 8}), ("C03", "speeding", ("@near", 0, 0, -0.01), ("@dial", 0, 0, 0), 42, {"fstop": 8})),
    cam("c03", ("C03", "speeding", ("ava.eyes", 0.05, -0.16, 0.10), ("@leo", 0, 0, 0.5), 26, {"fstop": 8, "focus": ("@palm", 0, 0, 0)}), ("C03", 1, ("ava.eyes", 0.03, -0.18, 0.04), ("@leo", 0, 0, 0), 30, {"fstop": 8, "focus": ("@leo", 0, 0, 0)})),
    # C04: túi khí chạm lòng bàn tay · từ dưới lên: dày gấp đôi · mạnh gấp đôi, ngón tay bật ngược
    cam("c04", ("C04", 0, ("@palm", -0.50, -0.30, -0.20), ("@palm", 0.02, -0.03, 0.01), 38, {"fstop": 4}), ("C04", "you", ("@palm", -0.50, -0.18, -0.15), ("@palm", 0.02, -0.03, 0.01), 40, {"fstop": 4})),
    cam("c04", ("C04", "you", ("@ava", 0.9, -1.0, -2.0), ("@ava", 0, -0.22, 0), 28, {"fstop": 5.6}), ("C04", "twice", ("@ava", 0.4, -0.7, -2.2), ("@ava", 0, -0.22, 0), 28, {"fstop": 5.6, "nth": 3})),
    cam("c04", ("C04", "twice", ("@palm", -0.24, -0.30, -0.30), ("@palm", 0.01, -0.02, 0.01), 36, {"fstop": 4, "nth": 3}), ("C04", 1, ("@palm", -0.16, -0.27, -0.31), ("@palm", 0.01, -0.02, 0.01), 38, {"fstop": 4})),
    # C05: đệm khí thứ nhất · bốn lớp, nhìn chếch từ dưới
    cam("c05", ("C05", 0, (2.5, -1.3, -0.15), (0, -0.25, -0.12), 32, {"fstop": 5.6}), ("C05", "four", (2.2, -1.2, -0.35), (0, -0.25, -0.16), 32, {"fstop": 5.6})),
    cam("c05", ("C05", "four", (1.75, -1.95, -0.62), (0, -0.25, -0.16), 32, {"fstop": 5.6}), ("C05", 1, (1.50, -1.85, -0.80), (0, -0.25, -0.16), 32, {"fstop": 5.6})),
    # C06: nhìn ngang, máy đứng yên: hai mũi tên bằng nhau · chống cằm nằm trên không khí
    cam("c06", ("C06", 0, (3.3, -0.12, -0.25), (0, -0.12, -0.22), 32, {"fstop": 5.6}), ("C06", "pulls", (3.28, -0.12, -0.25), (0, -0.12, -0.22), 32, {"fstop": 5.6}), hand=0.3),
    cam("c06", ("C06", "pulls", (0.72, -1.75, -0.22), ("ava.eyes", 0, 0.10, -0.07), 44, {"fstop": 4}), ("C06", 1, (0.55, -1.62, -0.14), ("ava.eyes", 0, 0.10, -0.06), 46, {"fstop": 4})),
    # C07: từ chỗ Leo ngửa mặt vẫy, Ava là chữ thập nhỏ trên cao · mắt Ava: ý tưởng
    cam("c07", ("C07", 0, (0.62, -1.75, -0.50), (0.12, 0.55, 2.0), 20, {"fstop": 8}), ("C07", "a", (0.50, -1.85, -0.35), (0.14, 0.55, 2.2), 20, {"fstop": 8})),
    cam("c07", ("C07", "a", ("ava.eyes", 0.45, -1.15, -0.28), ("ava.eyes", 0, 0, -0.02), 42, {"fstop": 3.5}), ("C07", 1, ("ava.eyes", 0.16, -0.72, -0.12), ("ava.eyes", 0, 0, -0.02), 46, {"fstop": 3.5})),
    # C08: tưởng tượng bao cát kéo xuống · cười, nheo mắt · gập người, chân trời nghiêng
    cam("c08dream", ("C08", 0, (1.15, -1.75, -0.10), ("@ava", 0, -0.2, -0.15), 30, {"fstop": 5.6}), ("C08", "but", (1.05, -1.55, 0.35), ("@ava", 0, -0.2, 0.25), 30, {"fstop": 5.6})),
    cam("c08", ("C08", "but", ("ava.eyes", 0.40, -0.92, -0.16), ("ava.eyes", 0, 0, -0.02), 42, {"fstop": 3.5}), ("C08", "change", ("ava.eyes", 0.16, -0.50, -0.62), ("ava.eyes", 0, 0, 0.0), 44, {"fstop": 3.5})),
    cam("c08", ("C08", "change", (1.95, -1.1, 0.40), (0, -0.10, 0), 30, {"fstop": 5.6}), ("C08", 1, (1.85, -1.3, 0.05), (0, -0.05, -0.05), 30, {"fstop": 5.6, "roll": 14})),
    # C09: nhìn từ thẳng bên dưới: viền to thu thành viền nhỏ · khí chạm mũ · lướt dọc thân từ mũ tới giày
    cam("c09", ("C09", 0, (0.05, -0.24, -2.75), (0, -0.02, 0), 32, {"fstop": 8}), ("C09", "smaller", (0.02, -0.12, -2.70), (0, 0.0, 0), 34, {"fstop": 8})),
    cam("c09", ("C09", "smaller", (1.3, 1.05, -1.65), (0, 0, -0.52), 34, {"fstop": 5.6}), ("C09", "so", (1.45, 0.7, -1.45), (0, 0, -0.45), 34, {"fstop": 5.6})),
    cam("c09", ("C09", "so", (2.15, -1.0, -1.05), (0, 0, -0.42), 32, {"fstop": 5.6}), ("C09", 1, (2.35, -0.7, 0.55), (0, 0, 0.22), 32, {"fstop": 5.6})),
    # C10: cô lao vượt qua máy · từ chỗ Leo nhìn lên · xoè người, nắm tay
    cam("c10", ("C10", 0, ("@ava", 1.9, -1.7, -2.3), ("@ava", 0, 0, 0.1), 28, {"fstop": 5.6}), ("C10", "up", ("@ava", 1.8, -1.4, 2.1), ("@ava", 0, 0, -0.4), 27, {"fstop": 5.6})),
    cam("c10", ("C10", "up", (1.9, -4.6, -0.9), ("@half", 0, 0, 0.3), 25, {"fstop": 8}), ("C10", "much", (1.6, -4.1, -0.5), ("@half", 0, 0, 0.1), 25, {"fstop": 8})),
    cam("c10", ("C10", "much", (2.75, -1.35, 0.62), (0, -0.82, 0.04), 25, {"fstop": 5.6}), ("C10", 1, (2.05, -1.40, 0.34), (0, -0.82, 0.0), 28, {"fstop": 5.6})),
    # C11: Frightful rơi vào khung, ngang tầm mắt chim · người nuôi chim giơ găng · đua cạnh mỏ · kéo dài thân, tuột khỏi ta
    cam("c11", ("C11", 0, (0.62, -0.62, 0.05), ("@bird", 0, -0.05, 0.02), 38, {"fstop": 4}), ("C11", "Frightful", ("@eye", 0.36, -0.30, 0.02), ("@eye", -0.02, 0.05, 0), 42, {"fstop": 4})),
    cam("c11man", ("C11", "Frightful", (0.58, -2.8, 1.20), (0.70, 3.0, 3.75), 25, {"fstop": 5.6, "focus": ("keeper.head", 0, 0, 0)}), ("C11", "two", (0.48, -2.5, 1.25), (0.62, 3.0, 3.25), 26, {"fstop": 5.6, "focus": ("keeper.head", 0, 0, 0)})),
    cam("c11", ("C11", "two", ("@eye", 0.30, -0.10, -0.22), ("@eye", -0.02, 0.03, 0.02), 32, {"fstop": 4}), ("C11", "by", ("@eye", 0.40, 0.06, 0.05), ("@eye", 0, 0.05, 0.08), 32, {"fstop": 4})),
    cam("c11", ("C11", "by", (0.80, -0.62, 0.30), ("@bird", 0, 0, 0), 38, {"fstop": 5.6}), ("C11", "and", (0.55, -0.72, 0.55), ("@bird", 0, 0, 0), 42, {"fstop": 5.6}), ("C11", 1, (0.40, -0.68, 0.72), ("@bird", 0, 0, 0), 46, {"fstop": 8})),
    # C12: lướt trên mũ và vai áo bóng · tay đua xẹt qua sau lưng hai người · nhìn theo: đã là một chấm
    cam("c12suit", ("C12", 0, ("@nose", 0.62, -0.62, -0.10), ("@nose", 0, 0, 0.10), 36, {"fstop": 4}), ("C12", "pass", ("@shoulder", 0.80, -0.62, 0.02), ("@shoulder", 0, 0, 0.0), 32, {"fstop": 4})),
    cam("c12", ("C12", "pass", (-2.7, -1.0, -0.25), ("@mid", 0.6, 0, 0.15), 27, {"fstop": 8}), ("C12", "hundred", (-2.5, -1.05, -0.15), ("@mid", 0.6, 0, 0.1), 28, {"fstop": 8})),
    cam("c12", ("C12", "hundred", (-1.1, -1.0, 1.9), ("@mid", 0.55, 0.1, -0.5), 24, {"fstop": 8}), ("C12", 1, (-0.9, -0.95, 2.1), ("@mid", 0.55, 0.1, -0.5), 24, {"fstop": 8})),
    # C13: bóng khí cầu trên đường cong Trái Đất · người trên bậc cửa, kính đầy Trái Đất
    cam("c13", ("C13", 0, (-30, -86, 5), (2, 0, 27), 24, {"fstop": 11}), ("C13", "faster", (-26, -74, 4), (2, 0, 25), 25, {"fstop": 11}), hand=0.3),
    cam("c13", ("C13", "faster", (0.95, -2.75, 0.75), (0, 0.10, 1.12), 31, {"fstop": 5.6}), ("C13", 1, (0.62, -2.05, 1.15), (0, 0.08, 1.34), 34, {"fstop": 5.6}), hand=0.4),
    # C14: ngả khỏi bậc · nhìn qua đôi giày thẳng xuống · túi khí thưa dần, còn một, rồi hết
    cam("c14", ("C14", 0, (1.75, -1.35, 1.95), ("@man", 0, 0, 0.05), 27, {"fstop": 5.6}), ("C14", "miles", (1.55, -1.0, 2.5), ("@man", 0, 0, 0.0), 27, {"fstop": 5.6})),
    cam("c14", ("C14", "miles", ("@man", 0.55, 1.75, 1.9), ("@man", 0.0, -0.45, -0.35), 25, {"fstop": 8}), ("C14", "where", ("@man", 0.40, 1.85, 2.9), ("@man", 0.0, -0.55, -0.45), 25, {"fstop": 8})),
    cam("c14b", ("C14", "where", ("@head", 1.05, -1.75, -0.35), ("@head", 0, 0.10, -0.05), 34, {"fstop": 5.6}), ("C14", "times", ("@head", 0.70, -1.30, -0.20), ("@head", 0, 0.05, -0.03), 36, {"fstop": 4}), ("C14", 1, ("@head", 0.45, -0.95, -0.08), ("@head", 0, 0, 0), 40, {"fstop": 4})),
    # C15: túi khí cuối cùng trượt khỏi vai · khoang vụt nhỏ thành một chấm · nón sương, đường cong Trái Đất quay
    cam("c15", ("C15", 0, ("@shoulder", 1.0, -0.85, 0.12), ("@shoulder", -0.06, 0, -0.08), 34, {"fstop": 4}), ("C15", "he", ("@shoulder", 0.75, -0.95, 0.25), ("@shoulder", -0.06, 0, 0.0), 35, {"fstop": 4})),
    cam("c15", ("C15", "he", ("@head", -0.62, 1.10, -0.85), ("@head", 0.06, -0.10, 0.55), 22, {"fstop": 8}), ("C15", "eight", ("@head", -0.45, 0.90, -0.95), ("@head", 0.06, -0.08, 0.50), 23, {"fstop": 8})),
    cam("c15", ("C15", "eight", (3.3, -2.3, 0.75), (0, 0, 0.05), 32, {"fstop": 8, "roll": -14}), ("C15", 1, (3.0, -3.0, 1.15), (0, 0, 0.1), 31, {"fstop": 8, "roll": 16})),
    # C16: khí dày đập vào ngực · găng tay nắm tay cầm, giật · dù bung · nối hình: dù của Ava bung đúng chỗ đó
    cam("c16", ("C16", 0, (-1.75, -1.85, -1.15), (0, -0.30, -0.02), 32, {"fstop": 5.6}), ("C16", "him", (-1.40, -1.65, -1.30), (0, -0.30, -0.02), 32, {"fstop": 5.6})),
    cam("c16", ("C16", "him", ("@knob", -0.72, -0.98, -0.55), ("@knob", 0.06, -0.02, 0.09), 36, {"fstop": 4}), ("C16", "did", ("@knob", -0.60, -0.92, -0.62), ("@knob", 0.04, -0.02, 0.08), 36, {"fstop": 4})),
    cam("c16white", ("C16", "did", (1.5, -4.6, -2.1), (0, 0.1, 2.05), 24, {"fstop": 8}), ("C16", "rest", (1.42, -4.75, -2.15), (0, 0.1, 2.1), 24, {"fstop": 8})),
    cam("c16ava", ("C16", "rest", (1.42, -4.75, -2.15), (0, 0.1, 2.1), 24, {"fstop": 8}), ("C16", 1, (1.3, -4.95, -2.2), (0, 0.1, 2.15), 24, {"fstop": 8})),
    # C17: từ đôi giày ngước lên vòm dù · lướt qua cả nhà bên hàng rào · chạm đất, ba bước chạy, Leo ào tới
    cam("c17up", ("C17", 0, (1.05, -1.75, -1.15), (0.0, 0.15, 2.05), 20, {"fstop": 8}), ("C17", "so", (0.80, -1.85, -1.45), (0.0, 0.15, 2.25), 20, {"fstop": 8})),
    cam("c17over", ("C17", "so", (0.2, 37.0, 1.55), ("@ava", 1.2, 0, -0.6), 44, {"fstop": 5.6}), ("C17", "under", (0.6, 36.0, 1.65), ("@ava", 1.4, 0, -0.8), 44, {"fstop": 5.6})),
    cam("c17", ("C17", "under", (1.9, -6.6, 0.55), (-0.10, 0.4, 1.35), 26, {"fstop": 5.6}), ("C17", 1, (1.5, -6.0, 0.95), (-0.35, -1.4, 1.20), 31, {"fstop": 5.6})),
    # C18: hai người cười, thở dốc · ba ký ức trên trời: mảng khí nhỏ, lớn hơn, khổng lồ
    cam("c18", ("C18", 0, (0.35, -2.35, 1.50), (-0.02, 0, 1.54), 44, {"fstop": 4}), ("C18", "same", (-0.15, -2.05, 1.50), (-0.02, 0, 1.54), 45, {"fstop": 4, "nth": 2})),
    cam("c18mem", ("C18", "same", (-2.9, -8.6, 2.6), (0, 0, 6.2), 25, {"fstop": 8, "nth": 2}), ("C18", "just", (-1.5, -9.0, 2.7), (0, 0, 6.3), 25, {"fstop": 8})),
    cam("c18mem", ("C18", "just", (-3.4, -8.6, 3.9), (0, 0, 4.5), 30, {"fstop": 8}), ("C18", 1, (-1.6, -11.0, 5.0), (0, 0, 7.4), 28, {"fstop": 8})),
    # C19: ngồi thẳng, áo phồng như buồm · cúi xuống, máy kéo chào · khí trượt qua lưng, xe vọt lên
    cam("c19", ("C19", 0, ("@bike", 1.05, -3.0, 0.95), ("@bike", 0, -0.10, 1.18), 36, {"fstop": 4}), ("C19", "tuck", ("@bike", 1.20, -2.7, 1.05), ("@bike", 0, -0.10, 1.18), 36, {"fstop": 4})),
    cam("c19", ("C19", "tuck", ("@bike", 3.2, -0.55, 1.15), ("@bike", 0, -0.12, 0.98), 30, {"fstop": 5.6}), ("C19", "and", ("@bike", 3.0, -0.75, 1.10), ("@bike", 0, -0.12, 0.95), 30, {"fstop": 5.6})),
    cam("c19", ("C19", "and", ("@bike", 1.5, -2.1, 1.75), ("@bike", 0, -0.05, 1.05), 32, {"fstop": 4}), ("C19", 1, ("@bike", 1.75, -1.1, 1.55), ("@bike", 0, -0.45, 1.05), 32, {"fstop": 4})),
    # C20: dừng xe, ngước lên · xoè tay đón gió, hai chấm rơi khỏi máy bay · bay tới cửa máy bay: vòng về khung đầu
    cam("c20", ("C20", 0, ("ava.eyes", 0.75, -1.45, -0.50), ("ava.eyes", 0, 0, 0.0), 42, {"fstop": 4}), ("C20", "fall", ("ava.eyes", 0.52, -1.10, -0.48), ("ava.eyes", 0, 0, 0.0), 45, {"fstop": 4})),
    cam("c20", ("C20", "fall", (-0.54, -0.10, 1.44), (-0.24, -2.6, 2.10), 26, {"fstop": 5.6, "focus": ("@palm", 0, 0, 0)}), ("C20", "up", (-0.49, -0.16, 1.40), (-0.26, -2.7, 2.15), 26, {"fstop": 8, "focus": ("@palm", 0, 0, 0)})),
    cam("c20door", ("C20", "up", (3.4, -11.0, 1.2), (0, 0.2, 0.55), 30, {"fstop": 8}), ("C20", 1, (0.75, -3.0, 0.60), (0, 0.1, 0.62), 30, {"fstop": 5.6})),
]
COVERS = [("C13", 0.80, 1.0), ("C07", 0.62, 1.0), ("C09", 0.52, 1.0)]
FOLEY = [
    sound("C01", 0, "rush", -9), sound("C01", "a", "breath_in", -9), sound("C01", "fall", "clothes", -10), sound("C01", "fall", "whoosh", -5),
    sound("C02", 0, "rush", -11), sound("C02", "one", "whoosh", -13), sound("C02", "miles", "rush", -14),
    sound("C03", 0, "clothes", -17), rhythm(("C03", "seconds"), ("C03", "stop"), "clank", 0.33, -27), sound("C03", "stop", "ding", -19), sound("C03", "speeding", "clothes", -16),
    rhythm(("C04", 0), ("C04", "twice"), "drip", 0.17, -22), rhythm(("C04", "fast"), ("C04", "hit"), "drip", 0.09, -20), sound("C04", "you", "rush", -12), *[sound("C04", w, "step_belt", -14, nth=n) for w, n in (("twice", 3), ("as", 2), ("hard", 1))],
    sound("C05", "push", "power_up", -16), sound("C05", "push", "step_belt", -13), sound("C05", "four", "step_belt", -11), sound("C05", "times", "step_belt", -9), sound("C05", "bigger", "whoosh", -10), sound("C05", "four", "gasp", -15),
    sound("C06", 0, "power_up", -18), sound("C06", "as", "squeeze", -15), sound("C06", "pulls", "breath_out", -14),
    sound("C07", 0, "rush", -15), sound("C07", "catch", "clothes", -14), sound("C07", "a", "clothes", -15),
    sound("C08", "weight", "whoosh", -12), sound("C08", "weight", "gasp", -15), sound("C08", "change", "clothes", -11), sound("C08", "shape", "whoosh", -13),
    sound("C09", "down", "whoosh", -10), sound("C09", "smaller", "power_down", -17), sound("C09", "pushes", "rush", -15),
    sound("C10", 0, "whoosh", -4), sound("C10", "up", "rush", -8), sound("C10", "much", "clothes", -9), sound("C10", "eighty", "squeeze", -10), sound("C10", "eighty", "gasp", -16),
    sound("C11", 0, "whoosh", -9), sound("C11", "Frightful", "clothes", -18), sound("C11", "two", "rush", -5), sound("C11", "long", "whoosh", -8),
    sound("C12", 0, "rush", -10), sound("C12", "pass", "whoosh", -2), sound("C12", "hundred", "gasp", -14),
    rhythm(("C13", 0), ("C14", "jumped"), "breath_out", 2.1, -13), sound("C13", "one", "breath_in", -14), sound("C14", "jumped", "clothes", -18), sound("C14", "thinner", "ding", -24), sound("C14", "air", "breath_in", -15),
    sound("C15", 0, "breath_out", -13), sound("C15", "passed", "breath_in", -13), sound("C15", "eight", "heart", -10), sound("C15", "miles", "breath_out", -13),
    sound("C16", "thicker", "rush", -6), sound("C16", "slowed", "clothes", -9), sound("C16", "parachute", "snap", -8), sound("C16", "did", "whoosh", -5), sound("C16", "rest", "snap", -7), sound("C16", "rest", "breath_out", -14),
    sound("C17", 0, "clothes", -19), sound("C17", "land", "cheer", -21), rhythm(("C17", "miles"), ("C17", 1), "step_track", 0.28, -10), sound("C17", "an", "clothes", -12), sound("C17", "ten", "breath_out", -14),
    sound("C18", 0, "step_belt", -14), sound("C18", "you", "breath_out", -13), sound("C18", "just", "power_up", -17), sound("C18", "way", "whoosh", -14),
    sound("C19", 0, "rush", -14), rhythm(("C19", 0), ("C19", "tuck"), "clothes", 0.8, -19), sound("C19", "tuck", "clothes", -14), sound("C19", "pushes", "whoosh", -12),
    sound("C20", 0, "brake", -24), sound("C20", 0, "step_road", -14), sound("C20", "you", "breath_in", -14), sound("C20", "up", "rush", -10),
]
SOUNDS = {**dict.fromkeys(("c01", "c02", "c03", "c04", "c05", "c06", "c07", "c08dream", "c08", "c09", "c10", "c11", "c12suit", "c12", "c16", "c16white", "c16ava", "c20door"), "skyfall"),
          "c11man": "park", "c13": "moon", "c14": "moon", "c14b": "moon", "c15": "moon", "c17up": "park", "c17over": "park", "c17": "park", "c18": "park", "c18mem": "park", "c19": "trail", "c20": "trail"}
