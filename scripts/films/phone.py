"""Góc máy, bìa và âm thanh của phim phone ("Why Does Your Phone Shut Off in the Cold?", D-057)."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: nhìn qua vai bố thẳng vào màn hình đang ngắm Ivy, tắt phụt · cắt sang mặt sững sờ
    cam(
        "park_hook",
        ("C01", 0, ("@over", 0, 0, 0), ("@screen", 0.0, 0.0, -0.004), 35, {"fstop": 4.0}),
        ("C01", "your", ("@over", 0.0, 0.020, 0.0), ("@screen", 0.0, 0.0, -0.004), 37, {"fstop": 4.0}),
    ),
    cam(
        "park_hook",
        ("C01", "your", (0.28, 0.88, 1.04), ("marcus.eyes", 0.0, 0.0, -0.04), 34, {"fstop": 2.8}),
        ("C01", 1, (0.22, 0.72, 1.04), ("marcus.eyes", 0.0, 0.0, -0.02), 36, {"fstop": 2.8}), soft=40),
    # C02: lướt macro qua nhiệt kế đóng băng dưới 32°F · chuyển nét sang bàn tay bấm nút nguồn vô vọng
    cam(
        "park_thermo",
        ("C02", 0, (-0.64, -1.32, 1.24), ("@thermo", 0.0, 0.0, 0.0), 50, {"fstop": 2.8}),
        ("C02", "it", (-0.58, -1.16, 1.22), ("@thermo", 0.0, 0.0, 0.01), 54, {"fstop": 2.8}),
        chip=[0.5, 0.16],
    ),
    cam(
        "park_thermo",
        ("C02", "it", (-0.34, 0.62, 1.00), ("@phone", 0.0, 0.0, 0.0), 42, {"fstop": 2.8}),
        ("C02", 1, (-0.24, 0.50, 0.98), ("@phone", 0.0, 0.0, 0.02), 46, {"fstop": 2.8}),
    ),
    # C03: máy mở nắp bám sương, lao vào viên pin · trong cực than chì ion lithium vẫn xếp đầy giữa các lớp
    cam(
        "bat_xray",
        ("C03", 0, (0.50, -2.75, 0.45), ("@board", 0.0, 0.0, 0.0), 32, {"fstop": 8.0}),
        ("C03", "charge", (0.02, -1.55, 0.05), ("@core", 0.0, 0.0, 0.0), 34, {"fstop": 8.0}),
    ),
    cam(
        "bat_full",
        ("C03", "charge", (-0.55, -2.55, 0.42), ("@full", 0.10, 0.0, 0.0), 36, {"fstop": 8.0}),
        ("C03", 1, (-0.95, -1.75, 0.22), ("@full", 0.0, 0.0, 0.0), 38, {"fstop": 8.0}),
    ),
    # C04: toàn cảnh ngăn pin: than chì trái, màng sợi giữa, oxit phải · cận ion khoác áo lách qua màng
    cam(
        "bat_warm",
        ("C04", 0, (-0.75, -3.45, 0.55), ("@stream", 0.0, 0.0, 0.0), 32, {"fstop": 8.0}),
        ("C04", "through", (-0.25, -2.75, 0.35), ("@stream", 0.0, 0.0, 0.0), 32, {"fstop": 8.0}),
    ),
    cam(
        "bat_warm",
        ("C04", "through", (-0.55, -1.75, 0.20), ("@stream", 0.0, 0.0, 0.0), 34, {"fstop": 5.6}),
        ("C04", 1, (0.60, -1.85, 0.12), ("@stream", 0.12, 0.0, 0.0), 34, {"fstop": 5.6}),
    ),
    # C05: ion cởi áo chui vào khe oxit từng con một · điện thoại bừng sáng
    cam(
        "bat_power",
        ("C05", 0, (0.05, -2.10, 0.32), ("@gate", -0.12, 0.0, 0.0), 34, {"fstop": 5.6}),
        ("C05", "your", (0.45, -1.70, 0.16), ("@gate", 0.0, 0.0, 0.0), 36, {"fstop": 5.6}),
    ),
    cam(
        "phone_on",
        ("C05", "your", (-0.62, -2.05, 1.00), ("@phone", 0.0, 0.0, -0.10), 32, {"fstop": 5.6}),
        ("C05", 1, (-0.25, -1.75, 0.92), ("@phone", 0.0, 0.0, -0.10), 32, {"fstop": 5.6}),
    ),
    # C06: chất lỏng lạnh chen đặc quanh ion · cả ngăn pin gần như đứng yên
    cam(
        "bat_cold",
        ("C06", 0, (-0.62, -1.75, 0.24), ("@syrup", 0.0, 0.0, 0.0), 40, {"fstop": 5.6}),
        ("C06", "so", (-0.34, -1.55, 0.14), ("@syrup", 0.04, 0.0, 0.0), 40, {"fstop": 5.6}),
    ),
    cam(
        "bat_cold",
        ("C06", "so", (0.55, -2.75, 0.45), ("@stream", 0.0, 0.0, 0.0), 32, {"fstop": 8.0}),
        ("C06", 1, (0.10, -3.05, 0.30), ("@stream", 0.0, 0.0, 0.0), 32, {"fstop": 8.0}),
    ),
    # C07: một ion khoác bốn phân tử dung môi trôi tới cửa · cởi từng phân tử rồi lọt vào khe
    cam(
        "bat_coat",
        ("C07", 0, (-0.75, -1.45, 0.16), ("@ion", 0.05, 0.0, 0.0), 42, {"fstop": 5.6}),
        ("C07", "it", (-0.10, -1.40, 0.12), ("@ion", 0.05, 0.0, 0.0), 42, {"fstop": 5.6}),
    ),
    cam(
        "bat_coat",
        ("C07", "it", (0.10, -1.70, 0.05), ("@gap", -0.10, 0.0, 0.0), 40, {"fstop": 5.6}),
        ("C07", 1, (0.62, -1.45, 0.03), ("@gap", 0.18, 0.0, 0.0), 40, {"fstop": 5.6}),
    ),
    # C08: phân tử bị kéo căng rồi bật về, áo không chịu rời · lùi ra: cả hàng dài kẹt trước cửa
    cam(
        "bat_queue",
        ("C08", 0, (-0.10, -1.42, 0.10), ("@hero", 0.02, 0.0, 0.0), 44, {"fstop": 5.6}),
        ("C08", "off", (0.08, -1.30, 0.06), ("@hero", 0.04, 0.0, 0.0), 44, {"fstop": 5.6}),
    ),
    cam(
        "bat_queue",
        ("C08", "off", (-0.70, -2.35, 0.34), ("@queue", 0.10, 0.0, 0.0), 34, {"fstop": 8.0}),
        ("C08", 1, (-1.00, -2.95, 0.42), ("@queue", 0.0, 0.0, 0.0), 34, {"fstop": 8.0}),
    ),
    # C09: viên pin phủ sương trong tủ 0°F · hai máy đo cạnh nhau: bên lạnh tắt ở 50, bên ấm chạy tới 100
    cam(
        "battery_lab",
        ("C09", 0, (-0.62, -0.78, 1.24), ("@freezer", 0.0, 0.0, 0.0), 38, {"fstop": 5.6}),
        ("C09", "gives", (-0.40, -0.55, 1.16), ("@freezer", 0.0, 0.0, 0.0), 40, {"fstop": 5.6}),
    ),
    cam(
        "battery_lab",
        ("C09", "gives", (0.12, -1.36, 1.22), ("@both", 0.0, 0.0, 0.03), 26, {"fstop": 5.6}),
        ("C09", 1, (0.0, -1.20, 1.16), ("@both", 0.0, 0.0, 0.02), 26, {"fstop": 5.6}), chip=[0.5, 0.16],
    ),
    # C10: bay thấp qua cát đỏ Sao Hoả tới trực thăng · chui vào khoang pin rực ánh sưởi cam lộ đủ 6 viên pin
    cam(
        "mars_night",
        ("C10", 0, (-1.45, -2.65, 0.58), ("@heli", 0.0, 0.0, 0.08), 32, {"fstop": 5.6}),
        ("C10", "warm", (-0.55, -1.15, 0.36), ("@heli", 0.0, 0.0, 0.02), 36, {"fstop": 4.0}),
    ),
    cam(
        "mars_night",
        ("C10", "warm", (0.16, -0.52, 0.35), ("@bay", 0.0, 0.0, 0.0), 40, {"fstop": 5.6}),
        ("C10", 1, (0.05, -0.40, 0.30), ("@bay", 0.0, 0.0, 0.0), 40, {"fstop": 5.6}),
    ),
    # C11: ngón tay chạm nút chụp trên màn hình phủ sương · cụm máy ảnh, đèn flash loé lên hút điện
    cam(
        "park_tap",
        ("C11", 0, ("@over", 0, 0, 0), ("@screen", 0.0, 0.0, -0.006), 35, {"fstop": 4.0}),
        ("C11", "and", ("@over", 0.0, 0.025, 0.0), ("@screen", 0.0, 0.0, -0.010), 37, {"fstop": 4.0}),
    ),
    cam(
        "phone_flash",
        ("C11", "and", (0.95, -2.55, 0.60), ("@cams", 0.0, 0.0, 0.0), 36, {"fstop": 5.6}),
        ("C11", 1, (0.35, -2.05, 0.42), ("@led", 0.0, 0.0, -0.08), 38, {"fstop": 5.6}),
    ),
    # C12: ion lạnh dồn cứng trước cửa · màn hình tắt phụt · dòng điện dừng trên bản mạch bảo vệ
    cam(
        "bat_jam",
        ("C12", 0, (-0.50, -2.55, 0.30), ("@jam", 0.10, 0.0, 0.0), 34, {"fstop": 8.0}),
        ("C12", "so", (0.10, -2.05, 0.18), ("@jam", 0.20, 0.0, 0.0), 34, {"fstop": 8.0}),
    ),
    cam(
        "phone_off",
        ("C12", "so", (0.55, -2.30, 0.98), ("@phone", 0.0, 0.0, 0.0), 32, {"fstop": 5.6}),
        ("C12", "to", (0.25, -2.12, 0.92), ("@phone", 0.0, 0.0, 0.0), 32, {"fstop": 5.6}),
    ),
    cam(
        "bat_guard",
        ("C12", "to", (-0.85, -1.75, 1.35), ("@switch", -0.05, 0.0, 0.0), 34, {"fstop": 8.0}),
        ("C12", 1, (0.10, -1.45, 1.10), ("@switch", 0.05, 0.0, 0.0), 34, {"fstop": 8.0}),
    ),
    # C13: theo điện thoại cất vào áo ấm dưới đèn dây · cận đủ cả hai bố con khi màn hình bừng sáng lại
    cam(
        "cocoa_warm",
        ("C13", 0, (-3.65, 2.75, 1.44), ("@pair", -0.05, 0.0, -0.06), 30, {"fstop": 2.8}),
        ("C13", "and", (-3.55, 3.05, 1.40), ("@pair", -0.05, 0.0, -0.04), 32, {"fstop": 2.8}),
    ),
    cam(
        "cocoa_warm",
        ("C13", "and", (-3.52, 2.85, 1.42), ("@pair", -0.05, 0.0, -0.02), 32, {"fstop": 2.8}),
        ("C13", 1, (-3.48, 3.02, 1.40), ("@pair", -0.05, 0.0, 0.0), 34, {"fstop": 2.8}),
    ),
    # C14: qua quầy ca cao phía trái tránh vai áo Marcus che khuất cáp sạc · macro lớp gai lithium xám mọc chết ngoài cực
    cam(
        "cocoa_no",
        ("C14", 0, (-4.00, 3.55, 1.56), ("@counter", 0.02, 0.06, -0.06), 28, {"fstop": 3.2}),
        ("C14", "that", (-3.90, 3.72, 1.52), ("@counter", 0.02, 0.06, -0.08), 29, {"fstop": 3.2}),
    ),
    cam(
        "bat_plate",
        ("C14", "that", (0.55, -2.05, 0.35), ("@crust", 0.0, 0.0, 0.0), 36, {"fstop": 8.0}),
        ("C14", 1, (0.10, -1.40, 0.18), ("@crust", 0.05, 0.0, 0.0), 38, {"fstop": 5.6}),
    ),
    # C15: khớp khung hình C01 lúc hoàng hôn xanh, mũi cà rốt đã gắn, đèn flash loé bắt bông tuyết
    cam(
        "park_end",
        ("C15", 0, ("@over", 0, 0, 0), ("@screen", 0.0, 0.0, -0.004), 35, {"fstop": 4.0}),
        ("C15", "just", ("@over", 0.0, 0.020, 0.0), ("@screen", 0.0, 0.0, -0.004), 37, {"fstop": 4.0}),
    ),
    cam(
        "park_end",
        ("C15", "just", (-0.30, 0.42, 0.90), ("@ivy", 0.03, 0.0, -0.06), 26, {"fstop": 3.2}),
        ("C15", 1, (-0.32, 0.56, 0.90), ("@ivy", 0.03, 0.0, -0.02), 26, {"fstop": 3.2}),
    ),
]

COVERS = [("C01", 0.45, 1.0), ("C06", 0.65, 1.0), ("C02", 0.25, 1.0)]

FOLEY = [
    sound("C01", 0, "breath_out", -14),
    sound("C01", "kill", "power_down", -8),
    sound("C01", "kill", "gasp", -14),
    sound("C02", "thirty-two", "shiver", -16),
    sound("C02", "switch", "snap", -14),
    sound("C03", 0, "whoosh", -14),
    sound("C03", "charge", "power_up", -12),
    sound("C04", "swim", "rush", -18),
    sound("C05", "moving", "power_up", -14),
    sound("C05", "power", "ding", -14),
    sound("C06", "cold", "shiver", -14),
    sound("C06", "thickens", "power_down", -12),
    sound("C07", "take", "snap", -14),
    sound("C08", "off", "squeeze", -12),
    sound("C08", "harder", "snap", -12),
    sound("C09", "Fahrenheit", "clank", -14),
    sound("C09", "half", "power_down", -10),
    sound("C10", 0, "whoosh", -15),
    sound("C10", "warm", "power_up", -12),
    sound("C11", "tap", "snap", -12),
    sound("C11", "burst", "power_up", -9),
    sound("C12", "shuts", "power_down", -9),
    sound("C12", "protect", "snap", -10),
    sound("C13", "pocket", "clothes", -12),
    sound("C13", "back", "ding", -12),
    sound("C14", "don't", "clothes", -14),
    sound("C14", "ruin", "squeeze", -12),
    sound("C15", 0, "snap", -12),
    sound("C15", "cold", "breath_out", -14),
    rhythm(("C01", 0), ("C02", 1), "step_snow", 1.2, -24),
]

SOUNDS = {
    "park_hook": "street_snow",
    "park_thermo": "street_snow",
    "bat_xray": "circuit",
    "bat_full": "circuit",
    "bat_warm": "body",
    "bat_power": "circuit",
    "phone_on": "circuit",
    "bat_cold": "circuit",
    "bat_coat": "body",
    "bat_queue": "circuit",
    "battery_lab": "sportlab",
    "mars_night": "moon",
    "park_tap": "street_snow",
    "phone_flash": "circuit",
    "bat_jam": "circuit",
    "phone_off": "circuit",
    "bat_guard": "circuit",
    "cocoa_warm": "park",
    "cocoa_no": "park",
    "bat_plate": "circuit",
    "park_end": "street_snow",
}
