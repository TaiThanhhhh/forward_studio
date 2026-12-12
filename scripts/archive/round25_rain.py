"""Vòng 25 — take Measured Cinema cho video "why-raindrops-don-t-kill-us" (dùng bởi scripts/round25_pilots.py rain).

Thế giới: set rain_street (phố mưa đêm, đèn natri ở x = 4, tầng mây ở y = 160 = 4 km nén 40 m/km — thước độ cao ghi km thật).
Cột hành trình: x = 4.3, z = 4.6 (lòng bàn tay dưới đèn). Vận tốc cuối theo đường kính
(đo của Gunn & Kinzer 1949 / NASA GPM):
4.4 mm ≈ 8.9 m/s (≈ 20 mph) · 2 mm ≈ 6.5 · 1 mm ≈ 4.0 · 0.25 mm ≈ 0.9 m/s (≈ 2 mph).
"""


def K(shot, u, **kw):
    return {"shot": shot, "u": u, **kw}


DROP_SCALE = 0.0125  # bán kính hiển thị (m) / đường kính thật (mm) — giọt vẽ phóng to, tỉ lệ giữa các cỡ giữ đúng


def r_of(d_mm):
    return round(d_mm * DROP_SCALE, 4)


def rain_take():
    X, Z = 4.3, 4.6
    palm = [X, 1.3, Z]
    km = 40.0  # 1 km = 40 m trong cảnh (nén) — thước ghi km thật
    y_cloud = 4 * km
    props = [
        {"id": "hand", "type": "hand", "at": palm, "rot": [0, 0, 0], "curl": 0.22},
        # C01: giọt chạm lòng bàn tay
        {
            "id": "H",
            "type": "raindrop",
            "d": 3.0,
            "r": 0.03,
            "at": [X, palm[1] + 1.25, Z - 0.02],
            "fall": {
                **K("C01", 0.0),
                "v_t": 8.0,
                "floor": palm[1] + 0.03,
                "sfx": "splash",
                "kick": False,
                "fx": "splash",
                "fx_r": 0.08,
                "fx_drop": 0.0,
            },
            "keys": [K("C01", 0.45, visible=False)],
        },
        {
            "id": "ruler",
            "type": "ruler",
            "from": [X + 1.6, 0.0, Z + 0.4],
            "to": [X + 1.6, y_cloud, Z + 0.4],
            "ticks": 16,
            "size": 1.1,
            "labels": {"0": "0 km", "4": "1 km", "8": "2 km", "12": "3 km", "16": "4 km"},
            "side": [1, 0, 0],
            "visible": False,
            "reveal": 0,
            "keys": [
                K("C01", 0.25, visible=True, reveal=0),
                K("C01", 1.0, reveal=1, ease="easeIn"),
                K("C02", 0.05, visible=False),
            ],
        },
        # C02: Controlled Twin — cùng thế giới, cùng đồng hồ; chỉ khác: không khí
        {
            "id": "A",
            "type": "raindrop",
            "d": 3.0,
            "r": 0.06,
            "at": [X - 0.2, y_cloud - 4, Z],
            "fall": {**K("C02", 0.12), "v_t": 8.0, "floor": 0, "sfx": False, "kick": False},
            "visible": False,
            "keys": [K("C02", 0.0, visible=True), K("C04", 0.0, visible=False)],
        },
        {
            "id": "B",
            "type": "raindrop",
            "d": 3.0,
            "r": 0.06,
            "truth": "hypothesis",
            "at": [X + 0.2, y_cloud - 4, Z],
            "fall": {**K("C02", 0.12), "floor": -9999, "sfx": False, "kick": False},
            "visible": False,
            "marey": {"n": 7, "step": 5, "opacity": 0.6, "shot": "C02", "from": 0.12},
            "keys": [K("C02", 0.0, visible=True), K("C03", 0.0, visible=False)],
        },
        {
            "id": "lA",
            "type": "lightlabel",
            "of": "A",
            "offset": [-0.12, 0.3, 0],
            "side": "left",
            "lines": ["air ON", ["0 mph", "amber"]],
            "readout": {"of": "A", "unit": "mph", "line": 1},
            "visible": False,
            "reveal": 0,
            "keys": [K("C02", 0.18, visible=True, reveal=0), K("C02", 0.35, reveal=1), K("C04", 0.0, visible=False)],
        },
        {
            "id": "lB",
            "type": "lightlabel",
            "of": "B",
            "offset": [0.12, 0.3, 0],
            "lines": ["air OFF", ["0 mph", "#ff8a7e"], ["600+ mph at 4 km", "#aeb8d6"]],
            "readout": {"of": "B", "unit": "mph", "line": 1},
            "visible": False,
            "reveal": 0,
            "keys": [K("C02", 0.3, visible=True, reveal=0), K("C02", 0.5, reveal=1), K("C03", 0.0, visible=False)],
        },
        # C03: hai lực — trọng lực (hổ phách, cố định) · lực cản (băng, tăng theo v²) gặp nhau khi đạt vận tốc cuối
        {
            "id": "vG",
            "type": "vector",
            "of": "A",
            "dir": [0, -1, 0],
            "length": 0.26,
            "gap": 0.08,
            "width": 0.007,
            "color": "amber",
            "visible": False,
            "keys": [K("C03", 0.08, visible=True), K("C04", 0.0, visible=False)],
        },
        {
            "id": "vD",
            "type": "vector",
            "of": "A",
            "dir": [0, 1, 0],
            "length": 0.26,
            "gap": 0.08,
            "width": 0.007,
            "color": "ice",
            "drag_of": "A",
            "visible": False,
            "keys": [K("C03", 0.08, visible=True), K("C04", 0.0, visible=False)],
        },
        {
            "id": "lG",
            "type": "lightlabel",
            "of": "A",
            "anchor_offset": [0, -0.3, 0],
            "offset": [0.3, -0.08, 0],
            "lines": [["gravity", "amber"]],
            "visible": False,
            "keys": [K("C03", 0.12, visible=True), K("C04", 0.0, visible=False)],
        },
        {
            "id": "lD",
            "type": "lightlabel",
            "of": "A",
            "anchor_offset": [0, 0.3, 0],
            "offset": [0.35, 0.12, 0],
            "lines": ["air drag", ["grows with speed", "#aeb8d6"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C03", 0.2, visible=True, reveal=0), K("C03", 0.4, reveal=1), K("C04", 0.0, visible=False)],
        },
        # C04: bốn cỡ giọt rơi cùng lúc, cùng độ cao — vận tốc cuối theo đường kính
    ]
    sizes = [(4.4, 8.9, -0.9), (2.0, 6.5, -0.3), (1.0, 4.0, 0.3), (0.25, 0.9, 0.9)]
    for i, (d, vt, dx) in enumerate(sizes):
        props.append(
            {
                "id": f"S{i}",
                "type": "raindrop",
                "d": d,
                "r": max(0.012, r_of(d) * 3.2),
                "at": [X + dx * 0.55, 120, Z],
                "fall": {**K("C04", 0.05), "v_t": vt, "floor": 0, "sfx": False, "kick": False},
                "visible": False,
                "marey": {"n": 5, "step": 6, "opacity": 0.45, "shot": "C04", "from": 0.05},
                "keys": [K("C04", 0.0, visible=True), K("C05", 0.0, visible=False)],
            }
        )
    props += [
        {
            "id": "lS0",
            "type": "lightlabel",
            "of": "S0",
            "offset": [-0.15, 0.25, 0],
            "side": "left",
            "lines": ["big", ["0 mph", "amber"]],
            "readout": {"of": "S0", "unit": "mph", "line": 1},
            "visible": False,
            "keys": [K("C04", 0.15, visible=True), K("C05", 0.0, visible=False)],
        },
        {
            "id": "lS3",
            "type": "lightlabel",
            "of": "S3",
            "offset": [0.12, 0.25, 0],
            "lines": ["drizzle", ["0 mph", "amber"]],
            "readout": {"of": "S3", "unit": "mph", "line": 1},
            "visible": False,
            "keys": [K("C04", 0.25, visible=True), K("C05", 0.0, visible=False)],
        },
        # C05–C07: một giọt lớn — lầm tưởng giọt lệ (ma) → đáy dẹt thật → túi dù → vỡ
        {
            "id": "D",
            "type": "raindrop",
            "d": 4.0,
            "r": 0.15,
            "at": [X, 108, Z],
            "fall": {**K("C04", 0.0), "v_t": 8.8, "floor": 0, "sfx": False, "kick": False},
            "visible": False,
            "marey": {"n": 5, "step": 3, "opacity": 0.4, "shot": "C06", "from": 0.2, "to": 1.0},
            "keys": [
                K("C05", 0.3, visible=True),
                K("C06", 0.15, d=4.2, bag=0.0),
                K("C06", 0.95, d=5.5, bag=0.85),
                K("C07", 0.08, burst=0.0),
                K("C07", 0.45, burst=1.0, ease="easeOut"),
                K("C07", 0.7, visible=False),
            ],
        },
        {
            "id": "T",
            "type": "raindrop",
            "shape": "tear",
            "r": 0.15,
            "truth": "myth",
            "at": [X, 108, Z],
            "fall": {**K("C04", 0.0), "v_t": 8.8, "floor": 0, "sfx": False, "kick": False},
            "visible": False,
            "keys": [K("C05", 0.0, visible=True), K("C05", 0.42, visible=False)],
        },
        {
            "id": "lT",
            "type": "lightlabel",
            "of": "T",
            "anchor_offset": [-0.16, 0.2, 0],
            "offset": [-0.4, 0.25, 0],
            "side": "left",
            "lines": [["the myth", "#aeb8d6"]],
            "visible": False,
            "keys": [K("C05", 0.05, visible=True), K("C05", 0.42, visible=False)],
        },
        {
            "id": "lDr",
            "type": "lightlabel",
            "of": "D",
            "anchor_offset": [0.1, -0.06, 0],
            "offset": [0.45, -0.25, 0],
            "lines": ["real shape", ["flat bottom", "amber"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C05", 0.5, visible=True, reveal=0), K("C05", 0.75, reveal=1), K("C06", 0.1, visible=False)],
        },
        {
            "id": "lBag",
            "type": "lightlabel",
            "of": "D",
            "offset": [0.25, 0.32, 0],
            "side": "right",
            "lines": ["past 4.5 mm", ["air inflates a bag", "amber"]],
            "visible": False,
            "reveal": 0,
            "keys": [K("C06", 0.3, visible=True, reveal=0), K("C06", 0.55, reveal=1), K("C07", 0.1, visible=False)],
        },
        {
            "id": "H2",
            "type": "raindrop",
            "d": 3.0,
            "r": 0.03,
            "at": [X, palm[1] + 1.25, Z - 0.02],
            "visible": False,
            "keys": [K("C07", 0.75, visible=True)],
        },
    ]
    camera = [
        K("C01", 0.0, pos=[X + 0.55, 1.4, Z + 0.95], look=[X, 1.85, Z - 0.1], fov=42),
        K("C01", 0.18, pos=[X + 0.5, 1.45, Z + 0.85], look=[X, 1.45, Z], fov=40),
        K("C01", 0.32, pos=[X + 0.6, 2.6, Z + 1.2], look=[X, 12, Z - 0.5], fov=46),
        K("C01", 1.0, pos=[X + 0.7, 150, Z + 3.5], look=[X, 163, Z - 1], fov=50, ease="easeIn"),
        K("C02", 0.0, follow="A", offset=[0.2, 0.25, 2.6], look_offset=[0.2, -0.35, 0], fov=40, lag=0.25),
        K("C02", 1.0, follow="A", offset=[0.2, 0.15, 2.5], look_offset=[0.2, -0.3, 0], fov=40, lag=0.25),
        K("C03", 0.0, follow="A", offset=[0.55, 0.05, 1.5], look_offset=[0.15, -0.05, 0], fov=38, lag=0.08),
        K("C03", 1.0, follow="A", offset=[-0.45, 0.1, 1.45], look_offset=[0.1, -0.05, 0], fov=38, lag=0.08),
        K("C04", 0.0, pos=[X + 0.3, 119.6, Z + 9.5], look=[X, 119.2, Z], fov=46),
        K("C04", 1.0, pos=[X + 0.3, 116.2, Z + 9.5], look=[X, 115.8, Z], fov=46),
        K("C05", 0.0, orbit={"of": "D", "r": 1.5, "az": -35, "el": 6}, fov=34),
        K("C05", 1.0, orbit={"of": "D", "r": 1.4, "az": 55, "el": 10}, fov=34),
        K("C06", 0.0, orbit={"of": "D", "r": 1.6, "az": 55, "el": 8}, fov=36),
        K("C06", 1.0, orbit={"of": "D", "r": 1.9, "az": 85, "el": 4}, fov=36),
        K("C07", 0.0, orbit={"of": "D", "r": 1.9, "az": 85, "el": 4}, fov=36),
        K("C07", 0.45, orbit={"of": "D", "r": 2.2, "az": 100, "el": -10}, fov=40),
        K("C07", 0.6, pos=[X + 1.7, 60, Z + 2.6], look=[X, 20, Z - 0.5], fov=48),
        K("C07", 0.85, pos=[X + 1.5, 4.5, Z + 2.2], look=[X, 1.9, Z - 0.1], fov=44, ease="easeOut"),
        K("C07", 1.0, pos=[X + 0.55, 1.4, Z + 0.95], look=[X, 1.85, Z - 0.1], fov=42, ease="easeOut"),
    ]
    time = [
        {"u": 0, "rate": 1},
        K("C01", 0.25, rate=1),
        K("C02", 0.0, rate=0.35),
        K("C02", 1.0, rate=0.35),
        K("C03", 0.0, rate=0.25),
        K("C03", 1.0, rate=0.25),
        K("C04", 0.0, rate=0.25),
        K("C04", 1.0, rate=0.25),
        K("C05", 0.08, rate=0.0),
        K("C05", 0.92, rate=0.0),
        K("C06", 0.05, rate=0.03),
        K("C06", 1.0, rate=0.03),
        K("C07", 0.05, rate=0.08),
        K("C07", 0.5, rate=0.08),
        K("C07", 0.6, rate=1.0),
    ]
    lights = [
        {"type": "point", "follow": "A", "offset": [0.6, 0.5, 0.9], "color": "#ffc58a", "intensity": 1.6},
        {"type": "point", "follow": "D", "offset": [0.5, 0.45, 0.8], "color": "#ffc58a", "intensity": 2.2},
        {"type": "point", "follow": "D", "offset": [-0.6, 0.2, -0.7], "color": "#9fb4ff", "intensity": 2.0},
        {"type": "point", "at": [X + 0.4, 2.2, Z + 0.4], "color": "#ffb36b", "intensity": 2.5},
        {"type": "point", "follow": "S0", "offset": [1.5, 0.5, 2.5], "color": "#ffc58a", "intensity": 4.0},
    ]
    return {
        "set": "rain_street",
        "set_opts": {
            "floors": 6,
            "cloud_y": y_cloud,
            "lamps": [-10, 4, 18],
            "rain_box": [[-4, 0, 1.5], [12, 40, 12]],
            "rain_n": 3000,
            "rain_top": 40,
        },
        "props": props,
        "camera": camera,
        "time": time,
        "lights": lights,
        "twin": {
            "a": ["A", "lA"],
            "b": ["B", "lB"],
            "seam": [K("C02", 0.08, x=1.0), K("C02", 0.3, x=0.5), K("C02", 1.0, x=0.5), K("C03", 0.0, x=1.01)],
        },
        "dof": {
            "of": "H",
            "cinf": 4,
            "switch": [K("C01", 0.3, of="A"), K("C04", 0.0, of="S0"), K("C05", 0.0, of="D"), K("C07", 0.6, of="H2")],
        },
        "cues": [
            K("C01", 0.3, sfx="whoosh"),
            K("C02", 0.12, sfx="tick"),
            K("C05", 0.08, sfx="riser"),
            K("C06", 0.3, sfx="tick"),
            K("C07", 0.08, sfx="pop"),
            K("C07", 0.6, sfx="whoosh"),
        ],
        "shadow_ext": 5,
    }
