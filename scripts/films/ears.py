"""Góc máy, bìa, tiếng động của `ears` ("Why Do Your Ears Pop on a Plane?"). Khung cuối (C15) trở lại đúng góc khung đầu (C01)."""
from scripts.films.kit import cam, sound

REAL = {}
STILL = {"fstop": 22}
OPEN = ((-0.56, -0.60, 1.30), ("@face", 0.02, 0, -0.045), 30, {"fstop": 5})
DRUM = ((0.05, -1.02, -0.02), ("@drum", 0, 0, 0), 32, STILL)
LID = (("@lid", 0.000, 0.012, 0.100), ("@lid", 0, 0, 0), 32, {"fstop": 16})
SLOT = (("@eye", 0, 0, 0), ("@slot", 0, 0, 0), 34, STILL)
TUBE = (("@eye", 0, 0, 0), ("@ahead", 0, 0, 0), 24, STILL)
DIVE = (("@dive", 0, 0, 0), ("@dive_to", 0, 0, 0), 30, {"fstop": 16})

CAMS = [
    # C01: cô gái bịt tai cạnh cửa sổ, cánh và thành phố lên đèn -> da trong lại, hiện đường từ tai xuống họng -> lao vào lỗ tai
    cam("row", ("C01", 0, *OPEN), ("C01", "but", (-0.50, -0.62, 1.29), ("@face", 0.02, 0, -0.03), 32, {"fstop": 5}), hand=0.3),
    cam("row", ("C01", "but", *DIVE), ("C01", 1, *DIVE), hand=0),
    # C02: trong ống tai, màng nhĩ lõm -> lõm thêm như ngón tay ấn -> lùi ra
    cam("canal", ("C02", 0, *DIVE), ("C02", 1, *DIVE), hand=0),
    # C03: ra khỏi tai cô gái -> lối đi, vào tai ông già
    cam("aisle", ("C03", 0, ("@out", 0, 0, 0), ("@out_to", 0, 0, 0), 30, {"fstop": 16}), ("C03", "ears", ("@out", 0, 0, 0), ("@out_to", 0, 0, 0), 30, {"fstop": 8}), hand=0, soft=12),
    cam("aisle", ("C03", "ears", *DIVE), ("C03", 1, *DIVE), hand=0, soft=12),
    # C04: xuyên màng nhĩ -> căn phòng nhỏ, ba xương treo
    cam("pierce", ("C04", 0, *DIVE), ("C04", "theres", *DIVE), hand=0),
    cam("room", ("C04", "theres", (-0.70, 0.62, 0.16), (0.16, 0.24, 0.14), 19, STILL), ("C04", 1, (-0.66, 0.47, -0.13), (0.95, 0.66, -0.12), 24, STILL), hand=0),
    # C05, C06: trôi vào ống, xuống phía họng -> thành ống khép lại
    cam("tube", ("C05", 0, *TUBE), ("C05", 1, *TUBE), hand=0),
    cam("tube", ("C06", 0, *TUBE), ("C06", 1, *TUBE), hand=0),
    # C07: máy bay leo ngang đỉnh núi tuyết -> chai nước, nắp hộp sữa chua phồng lên
    cam("climb", ("C07", 0, (-62, -58, 3), ("@jet", 0, 2, 3), 32, {"fstop": 22}), ("C07", "eightthousandfoot", (-70, -40, -2), ("@jet", 0, 0, 4), 32, {"fstop": 22}), hand=0.3),
    cam("swell", ("C07", "eightthousandfoot", (-0.20, 0.72, 0.93), ("@pair", 0, 0, -0.01), 32, {"fstop": 9}), ("C07", "mountain", (-0.13, 0.62, 0.90), ("@lid", 0.03, 0, 0.005), 32, {"fstop": 9}), ("C07", 1, *LID), hand=0.2),
    # C08: màng nhĩ phồng ra -> khí đẩy khe mở dần
    cam("bulge", ("C08", 0, *DRUM), ("C08", "pushes", (0.16, -0.94, 0.05), ("@drum", 0, 0, 0), 32, STILL), hand=0),
    cam("push", ("C08", "pushes", *TUBE), ("C08", 1, *TUBE), hand=0, lamp=2.4),
    # C09: khe bật mở -> màng nhĩ giật về phẳng
    cam("push", ("C09", 0, *TUBE), ("C09", "open", *TUBE), hand=0),
    cam("flat", ("C09", "open", *DRUM), ("C09", 1, (0.03, -0.96, -0.01), ("@drum", 0, 0, 0), 32, STILL), hand=0),
    # C10: hạ xuống giữa mây -> chai móp, nắp hộp lõm
    cam("descend", ("C10", 0, (-52, -62, -14), ("@jet", 0, 0, 0), 32, {"fstop": 22}), ("C10", "down", (-46, -58, -12), ("@jet", 0, 0, 0), 32, {"fstop": 22}), hand=0.3),
    cam("crush", ("C10", "down", (-0.17, 0.70, 0.90), ("@pair", 0, 0, -0.005), 32, {"fstop": 9}), ("C10", 1, *LID), hand=0.2),
    # C11: màng nhĩ lõm sâu -> nhìn từ họng, cửa bị hút chặt
    cam("dent", ("C11", 0, *DRUM), ("C11", "and", (0.14, -0.86, 0.10), ("@drum", 0, 0, 0), 32, STILL), hand=0),
    cam("stuck", ("C11", "and", ("@eye", 0, 0, 0), ("@slot", 0, 0, 0), 30, STILL), ("C11", 1, ("@eye", -0.25, -0.35, 0.10), ("@slot", 0, 0, 0), 32, STILL), hand=0),
    # C12: lùi khỏi miệng đang ngáp -> thanh kẹo đổi tay -> em bé bú, tiến vào bình sữa
    cam("yawn", ("C12", 0, ("@mouth", -0.03, -0.10, 0.0), ("@mouth", 0, 0, 0.005), 30, {"fstop": 9}), ("C12", "chew", ("@mouth", -0.16, -0.52, 0.05), ("@old", 0.02, 0, -0.03), 32, {"fstop": 6})),
    cam("yawn", ("C12", "chew", (-0.60, -1.15, 1.20), ("@gum", 0, 0, 0.06), 30, {"fstop": 7}), ("C12", "give", (-0.58, -1.02, 1.17), ("@gum", 0, 0.05, 0.10), 30, {"fstop": 7})),
    cam("feed", ("C12", "give", (-0.42, -0.92, 1.25), ("@milk", 0, 0, 0), 30, {"fstop": 7}), ("C12", 1, ("@milk", -0.10, -0.20, 0.10), ("@milk", 0, 0, 0), 50, {"fstop": 9}), soft=10),
    # C13: sữa trôi qua, vòm miệng nhấc, khe hé ra -> màng nhĩ bung phẳng
    cam("throat", ("C13", 0, ("@eye", 0, 0, 0), ("@slot", 0, 0, -0.1), 30, STILL), ("C13", "moment", ("@eye", -0.35, -0.45, 0.20), ("@slot", 0, 0, 0), 30, STILL), hand=0),
    cam("rise", ("C13", "moment", (0.62, 0.52, -0.22), ("@ossicles", -0.05, -0.10, 0), 24, STILL), ("C13", 1, (0.56, 0.54, -0.16), ("@ossicles", -0.05, -0.10, 0), 24, STILL), hand=0),
    # C14: lùi khỏi miệng người ngủ -> cô gái lay vai -> đèn báo sáng
    cam("night", ("C14", 0, ("@mouth", -0.06, -0.22, 0.0), ("@mouth", 0, 0, 0.005), 30, {"fstop": 9}), ("C14", "or", (-0.82, -1.00, 1.26), ("@old", 0.14, 0, 0.0), 30, {"fstop": 6}), soft=20),
    cam("night", ("C14", "or", (-1.18, -0.72, 1.20), ("@old", 0.02, 0, 0.0), 32, {"fstop": 5}), ("C14", 1, (-1.12, -0.66, 1.22), ("@old", 0.02, 0, 0.01), 32, {"fstop": 5}), soft=20),
    # C15: sảnh đến, tai thông, tiếng ồn ùa về -> trở lại góc đầu, người khác bịt tai
    cam("hall", ("C15", 0, (0.50, -3.1, 1.35), ("@her", 0, 0, -0.25), 30, {"fstop": 6}), ("C15", "whole", (0.45, -2.3, 1.45), ("@her", 0, 0, -0.12), 32, {"fstop": 6}), ("C15", 0.80, (0.75, -2.9, 1.25), ("@her", 0, 0, -0.35), 30, {"fstop": 6})),
    cam("again", ("C15", 0.80, (-0.52, -0.66, 1.30), ("@face", 0.02, 0, -0.045), 30, {"fstop": 5}), ("C15", 1, *OPEN), hand=0.3),
]

COVERS = [("C02", 0.45, 0.85, "EARDRUM BENT IN"), ("C01", 0.15, 0.40, "STILL UP THERE"), ("C05", 0.15, 0.9, "ONE TINY DOOR")]
FOLEY = [
    sound("C01", "ears", "clothes", -14),
    sound("C01", "still", "whoosh", -11),
    sound("C02", "bent", "squeeze", -12),
    sound("C02", "pressing", "squeeze", -9),
    sound("C03", 0.03, "whoosh", -13),
    sound("C03", "ears", "whoosh", -12),
    sound("C04", "eardrum", "squeeze", -8),
    sound("C05", "thin", "rush", -17),
    sound("C06", "shut", "squeeze", -9),
    sound("C07", 0.03, "rush", -11),
    sound("C07", "mountain", "squeeze", -13),
    sound("C08", "pushes", "rush", -14),
    sound("C09", "snapping", "snap", -5),
    sound("C10", "down", "clank", -18),
    sound("C10", "harder", "squeeze", -10),
    sound("C11", "wont", "squeeze", -12),
    sound("C12", 0.02, "breath_in", -9),
    sound("C12", "gum", "clothes", -14),
    sound("C12", "drink", "bubbles", -15),
    sound("C13", "opens", "snap", -8),
    sound("C13", "moment", "squeeze", -13),
    sound("C14", "through", "ding", -9),
    sound("C14", "wake", "gasp", -13),
    sound("C15", "pop", "snap", -6),
    sound("C15", "whole", "cheer", -7),
]
SOUNDS = {**dict.fromkeys(("row", "aisle", "yawn", "feed", "night", "again", "swell", "crush"), "lift"), **dict.fromkeys(("climb", "descend"), "skyfall"), **dict.fromkeys(("canal", "pierce", "room", "tube", "bulge", "push", "flat", "dent", "stuck", "throat", "rise"), "tunnel"), "hall": "atrium"}
