"""Góc máy, bìa và âm thanh của phim phone ("Why Does Your Phone Shut Off in the Cold?", D-057)."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: qua vai phải Marcus (đặt phía trước vai, tránh áo xanh chắn ống kính!) thấy màn hình sáng · cắt sang mặt sững sờ
    cam(
        "park_hook",
        ("C01", 0, (0.58, 0.28, 1.12), ("@screen", -0.05, 0.12, 0.0), 32, {"fstop": 2.8}),
        ("C01", "kill", (0.50, 0.38, 1.08), ("@screen", -0.05, 0.12, 0.0), 34, {"fstop": 2.8}),
    ),
    cam(
        "park_hook",
        ("C01", "kill", (0.28, 0.88, 1.04), ("marcus.eyes", 0.0, 0.0, -0.04), 34, {"fstop": 2.8}),
        ("C01", 1, (0.22, 0.72, 1.04), ("marcus.eyes", 0.0, 0.0, -0.02), 36, {"fstop": 2.8}),
    ),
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
    # C03: lao xuyên kính đen qua bo mạch · vỏ pin mở trong suốt lộ hàng trăm hạt sáng hổ phách
    cam(
        "bat_xray",
        ("C03", 0, (0.28, -2.55, 0.25), ("@board", -0.1, 0.0, -0.1), 36, {"fstop": 4.0}),
        ("C03", "charge", (0.04, -1.85, 0.02), ("@core", 0.0, 0.0, 0.0), 40, {"fstop": 3.5}),
    ),
    cam(
        "bat_xray",
        ("C03", "charge", (-0.18, -1.32, -0.08), ("@core", 0.0, 0.0, 0.0), 42, {"fstop": 3.2}),
        ("C03", 1, (-0.12, -1.04, -0.06), ("@core", 0.0, 0.0, 0.0), 46, {"fstop": 3.2}),
    ),
    # C04: ngang tầm đàn ion bơi trong pin ấm · xuyên qua lỗ màng ngăn theo dòng ion
    cam(
        "bat_warm",
        ("C04", 0, (-0.65, -2.65, 0.18), ("@stream", 0.1, 0.0, 0.0), 32, {"fstop": 4.0}),
        ("C04", "through", (-0.20, -1.95, 0.08), ("@stream", 0.2, 0.0, 0.0), 36, {"fstop": 4.0}),
    ),
    cam(
        "bat_warm",
        ("C04", "through", (0.35, -1.55, 0.04), ("@stream", 0.0, 0.6, 0.0), 34, {"fstop": 3.5}),
        ("C04", 1, (0.22, -0.75, 0.0), ("@stream", 0.0, 1.0, 0.0), 36, {"fstop": 3.5}),
    ),
    # C05: song song ion & tia điện xanh trên thanh đồng · bay theo tia điện lên màn hình rực sáng
    cam(
        "bat_power",
        ("C05", 0, (0.95, -2.25, 0.20), ("@strip", -0.25, 0.0, 0.0), 32, {"fstop": 4.0}),
        ("C05", "your", (1.25, -1.45, 0.12), ("@strip", 0.0, 0.5, 0.0), 34, {"fstop": 4.0}),
    ),
    cam(
        "bat_power",
        ("C05", "your", (1.45, -0.25, 0.32), ("@screen", 0.0, 0.0, 0.0), 28, {"fstop": 4.0}),
        ("C05", 1, (1.05, 0.55, 0.18), ("@screen", 0.0, 0.0, 0.0), 30, {"fstop": 4.0}),
    ),
    # C06: cận sương giá lan qua mép kim loại · trở lại luồng ion nay kẹt đặc như mật ong lạnh
    cam(
        "bat_cold",
        ("C06", 0, (-0.72, -2.10, 0.36), ("@edge", 0.0, 0.0, 0.0), 40, {"fstop": 3.5}),
        ("C06", "so", (-0.55, -1.78, 0.28), ("@edge", 0.1, 0.2, 0.0), 42, {"fstop": 3.5}),
    ),
    cam(
        "bat_cold",
        ("C06", "so", (-0.35, -2.45, 0.16), ("@stream", 0.0, 0.0, 0.0), 34, {"fstop": 3.5}),
        ("C06", 1, (-0.18, -2.05, 0.10), ("@stream", 0.1, 0.0, 0.0), 38, {"fstop": 3.5}),
    ),
    # C07: một ion mặc áo khoác 5 phân tử · nhìn từ bên trong khe hẹp lúc nó cởi từng phân tử
    cam(
        "bat_coat",
        ("C07", 0, (-1.15, -1.68, 0.18), ("@ion", 0.0, 0.0, 0.0), 44, {"fstop": 3.2}),
        ("C07", "it", (-0.35, -1.38, 0.10), ("@ion", 0.1, 0.0, 0.0), 46, {"fstop": 3.2}),
    ),
    cam(
        "bat_coat",
        ("C07", "it", (0.38, -1.52, 0.10), ("@ion", -0.12, 0.0, 0.0), 30, {"fstop": 3.5}),
        ("C07", 1, (0.58, -1.28, 0.08), ("@ion", -0.05, 0.0, 0.0), 32, {"fstop": 3.5}),
    ),
    # C08: cận cú bật ngược của phân tử dung môi · kéo lùi lộ hàng dài ion kẹt chờ trước khe
    cam(
        "bat_queue",
        ("C08", 0, (-0.15, -1.35, 0.10), ("@hero", 0.0, 0.0, 0.0), 46, {"fstop": 3.0}),
        ("C08", "is", (-0.08, -1.18, 0.08), ("@hero", 0.05, 0.0, 0.0), 48, {"fstop": 3.0}),
    ),
    cam(
        "bat_queue",
        ("C08", "is", (-1.15, -2.25, 0.36), ("@queue", 0.15, 0.0, 0.0), 32, {"fstop": 4.0}),
        ("C08", 1, (-1.45, -2.55, 0.42), ("@queue", 0.05, 0.0, 0.0), 34, {"fstop": 4.0}),
    ),
    # C09: tủ đông xanh mở cửa đặt viên pin lạnh · toàn cảnh hai đu quay song song (trái dừng, phải quay)
    cam(
        "battery_lab",
        ("C09", 0, (-0.52, -0.78, 1.24), ("@freezer", 0.0, 0.0, 0.0), 38, {"fstop": 3.2}),
        ("C09", "gives", (-0.42, -0.58, 1.18), ("@freezer", 0.02, 0.0, 0.0), 40, {"fstop": 3.2}),
    ),
    cam(
        "battery_lab",
        ("C09", "gives", (0.04, -1.68, 1.24), ("@both", 0.0, 0.0, 0.04), 28, {"fstop": 4.0}),
        ("C09", 1, (0.02, -1.48, 1.20), ("@both", 0.0, 0.0, 0.06), 30, {"fstop": 4.0}),
        chip=[0.5, 0.16],
    ),
    # C10: bay thấp qua cát đỏ Sao Hoả tới trực thăng · chui vào khoang pin rực ánh sưởi cam lộ đủ 6 viên pin
    cam(
        "mars_night",
        ("C10", 0, (-1.45, -2.65, 0.58), ("@heli", 0.0, 0.0, 0.08), 32, {"fstop": 5.6}),
        ("C10", "warm", (-0.55, -1.15, 0.36), ("@heli", 0.0, 0.0, 0.02), 36, {"fstop": 4.0}),
    ),
    cam(
        "mars_night",
        ("C10", "warm", (0.08, -0.62, 0.32), ("@bay", 0.0, 0.0, 0.0), 38, {"fstop": 3.2}),
        ("C10", 1, (0.04, -0.48, 0.29), ("@bay", 0.0, 0.0, 0.0), 40, {"fstop": 3.2}),
    ),
    # C11: cận ngón tay bấm nút chụp trên màn hình (tránh vai áo chắn!) · cắt vào con chip hút mạnh dòng điện
    cam(
        "park_tap",
        ("C11", 0, (0.58, 0.28, 1.12), ("@screen", -0.05, 0.12, 0.0), 32, {"fstop": 2.8}),
        ("C11", "and", (0.50, 0.38, 1.08), ("@screen", -0.05, 0.12, 0.0), 34, {"fstop": 2.8}),
    ),
    cam(
        "bat_surge",
        ("C11", "and", (0.45, -1.75, 0.85), ("@strip", 0.0, 0.45, 0.0), 34, {"fstop": 3.5}),
        ("C11", 1, (0.28, -0.95, 0.62), ("@chip", 0.0, -0.1, 0.0), 38, {"fstop": 3.5}),
    ),
    # C12: ion gồng trong siro lạnh · lướt dọc bo mạch đèn tắt từng khối · công tắc bảo vệ mở ngắt nguồn
    cam(
        "bat_fail",
        ("C12", 0, (-0.55, -2.35, 0.16), ("@ions", 0.25, 0.0, 0.0), 34, {"fstop": 3.5}),
        ("C12", "so", (-0.32, -2.02, 0.12), ("@ions", 0.35, 0.0, 0.0), 36, {"fstop": 3.5}),
    ),
    cam(
        "bat_fail",
        ("C12", "so", (0.15, 0.38, 0.36), ("@board", 0.0, 0.0, 0.0), 32, {"fstop": 4.0}),
        ("C12", "protect", (-0.12, 0.62, 0.22), ("@board", 0.0, 0.0, 0.0), 34, {"fstop": 4.0}),
    ),
    cam(
        "bat_fail",
        ("C12", "protect", (0.12, 0.45, 0.24), ("@switch", 0.0, 0.0, 0.0), 42, {"fstop": 3.2}),
        ("C12", 1, (0.04, 0.18, 0.16), ("@switch", 0.0, 0.0, 0.0), 38, {"fstop": 3.2}),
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
        ("C14", 0, (-4.18, 3.92, 1.52), ("@counter", 0.0, 0.0, 0.04), 32, {"fstop": 3.2}),
        ("C14", "that", (-3.96, 4.10, 1.48), ("@counter", 0.04, 0.0, 0.02), 34, {"fstop": 3.2}),
    ),
    cam(
        "bat_plate",
        ("C14", "that", (-0.85, -1.65, 0.22), ("@crust", 0.15, 0.0, 0.0), 38, {"fstop": 3.2}),
        ("C14", 1, (-0.52, -1.32, 0.16), ("@crust", 0.22, 0.0, 0.0), 42, {"fstop": 3.2}),
    ),
    # C15: khớp khung hình C01 lúc hoàng hôn xanh, mũi cà rốt đã gắn, đèn flash loé bắt bông tuyết
    cam(
        "park_end",
        ("C15", 0, (0.58, 0.28, 1.12), ("@screen", -0.05, 0.12, 0.0), 32, {"fstop": 2.8}),
        ("C15", "just", (0.50, 0.38, 1.08), ("@screen", -0.05, 0.12, 0.0), 34, {"fstop": 2.8}),
    ),
    cam(
        "park_end",
        ("C15", "just", (0.38, 0.96, 1.14), ("@ivy", 0.0, 0.0, 0.04), 32, {"fstop": 3.2}),
        ("C15", 1, (0.32, 1.08, 1.16), ("@ivy", 0.0, 0.0, 0.08), 32, {"fstop": 3.2}),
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
    "bat_warm": "body",
    "bat_power": "circuit",
    "bat_cold": "circuit",
    "bat_coat": "body",
    "bat_queue": "circuit",
    "battery_lab": "sportlab",
    "mars_night": "moon",
    "park_tap": "street_snow",
    "bat_surge": "circuit",
    "bat_fail": "circuit",
    "cocoa_warm": "park",
    "cocoa_no": "park",
    "bat_plate": "circuit",
    "park_end": "street_snow",
}
