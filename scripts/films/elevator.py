"""D-057 — "What If You Jump in a Falling Elevator?": 42 cameras, covers, foley, ambience."""

from scripts.films.kit import cam, sound

CAMS = [
    # C01: Office elevator with Dan & Rosa; jolt, flicker, dive past shoes into sill gap
    cam("car_hook",
        ("C01", 0, (0.32, -1.68, 1.48), ("hero.eyes", -0.22, 0.0, -0.08), 30, {"fstop": 3.5}),
        ("C01", "do", (0.18, -1.36, 1.54), ("hero.eyes", -0.08, 0.0, -0.04), 34, {"fstop": 3.0})),
    cam("car_hook",
        ("C01", "jump", (0.30, -1.16, 0.24), ("hero.ankleR", -0.06, -0.08, 0.02), 30, {"fstop": 4.0}),
        ("C01", 1, (0.14, -1.02, 0.20), ("hero.ankleR", -0.02, -0.06, 0.03), 30, {"fstop": 4.5})),

    # C02: Deep concrete shaft — accelerating 15-story fall, 72 MPH chip
    cam("shaft_fall",
        ("C02", 0, (0.92, -1.18, -36.0), ("@car", 0.0, 0.0, 1.2), 26, {"fstop": 5.6}),
        ("C02", "seventy-two", (0.88, -1.10, -30.6), ("@car", 0.0, 0.0, 1.0), 26, {"fstop": 5.6})),
    cam("shaft_fall",
        ("C02", "seventy-two", ("@car", 0.65, -1.10, 5.4), ("@car", 0.0, 0.0, 1.1), 24, {"fstop": 4.5}),
        ("C02", 1, ("@car", 0.45, -1.04, 4.6), ("@car", 0.0, 0.0, 1.0), 24, {"fstop": 4.5}),
        chip=[0.5, 0.16]),

    # C03: Inside falling car — Dan watches floor readout & crouches like a swimmer
    cam("car_crouch",
        ("C03", 0, (0.48, -1.35, 1.56), ("hero.eyes", 0.02, 0.0, -0.05), 35, {"fstop": 3.2}),
        ("C03", "simple", (0.28, -1.18, 1.44), ("hero.eyes", 0.0, 0.0, -0.06), 38, {"fstop": 3.0})),
    cam("car_crouch",
        ("C03", "jump", (-0.58, -1.28, 0.54), ("hero.eyes", 0.0, 0.0, -0.22), 28, {"fstop": 3.5}),
        ("C03", 1, (-0.36, -1.18, 0.82), ("hero.eyes", 0.0, 0.0, -0.10), 30, {"fstop": 3.2})),

    # C04: Floating inside — then outside through clear glass wall
    cam("car_float",
        ("C04", 0, (0.36, -1.42, 1.38), ("hero.eyes", 0.0, 0.0, -0.10), 32, {"fstop": 3.5}),
        ("C04", "fast", (0.14, -1.32, 1.48), ("hero.eyes", 0.0, 0.0, -0.04), 34, {"fstop": 3.2})),
    cam("car_float",
        ("C04", "fast", (-0.62, -2.75, 0.86), (0.0, 0.05, 1.12), 27, {"fstop": 5.6}),
        ("C04", 1, (-0.40, -2.45, 0.62), (0.0, 0.05, 1.08), 26, {"fstop": 5.6})),

    # C05: Floating coffee blobs + feet hunting the mat
    cam("car_coffee",
        ("C05", 0, ("@blob", 0.20, -0.62, 0.05), ("hero.eyes", 0.04, 0.0, -0.06), 38, {"fstop": 5.6, "focus": ("@blob", 0, 0, 0)}),
        ("C05", "out", ("@blob", 0.12, -0.44, 0.05), ("hero.eyes", 0.07, 0.0, -0.07), 42, {"fstop": 5.6, "focus": ("@blob", 0, 0, 0)})),
    cam("car_coffee",
        ("C05", "feet", (0.38, -1.06, 0.16), ("hero.ankleR", -0.06, 0.0, 0.02), 34, {"fstop": 3.5}),
        ("C05", 1, (0.18, -0.94, 0.12), ("hero.ballL", 0.04, 0.0, 0.04), 32, {"fstop": 3.5})),

    # C06: NASA Zero-G Drop Tower (5.27s > 5.2s — clear mid-sentence cut on "dropping")
    cam("nasa_drop",
        ("C06", 0, ("@water", 0.02, -0.48, 0.0), ("@water", 0, 0, 0), 46, {"fstop": 3.2}),
        ("C06", "way", (1.50, -2.70, 1.82), ("@car", 0.0, 0.0, 1.55), 28, {"fstop": 4.5}),
        ("C06", "dropping", (1.60, -2.86, 1.80), ("@car", 0.0, 0.0, 1.52), 28, {"fstop": 4.5})),
    cam("nasa_drop",
        ("C06", "dropping", (1.28, -1.32, 1.85), ("@car", 0.0, 0.0, 0.45), 24, {"fstop": 5.6}),
        ("C06", 1, (1.12, -1.16, 1.60), ("@car", 0.0, 0.0, 0.05), 24, {"fstop": 5.6})),

    # C07: Falling beside NASA vehicle — 113 MPH chip
    cam("nasa_fall",
        ("C07", 0, ("@car", 1.38, -1.62, 1.75), ("@car", 0.0, 0.0, 1.78), 32, {"fstop": 4.0}),
        ("C07", "bottom", ("@car", 0.92, -1.16, 1.80), ("@car", 0.0, 0.0, 1.82), 34, {"fstop": 4.0})),
    cam("nasa_fall",
        ("C07", "hundred", (1.42, -2.05, -122.0), ("@car", 0.0, 0.0, 0.6), 24, {"fstop": 5.6}),
        ("C07", 1, (1.25, -1.80, -123.0), ("@car", 0.0, 0.0, 0.4), 24, {"fstop": 5.6}),
        chip=[0.5, 0.16]),

    # C08: Foam beads catch bin — slow-mo nose dive & Dan squeezing one bead
    cam("nasa_beads",
        ("C08", 0, (1.85, -2.75, -123.6), (0.0, 0.0, -124.2), 28, {"fstop": 4.0}),
        ("C08", "bin", (1.42, -2.18, -124.1), (0.0, 0.0, -124.6), 28, {"fstop": 4.0})),
    cam("nasa_beads",
        ("C08", "foam", ("@palm", 0.30, 0.62, 0.30), ("hero.eyes", 0.06, 0.10, -0.17), 36, {"fstop": 4.0, "focus": ("@palm", 0, 0, 0)}),
        ("C08", 1, ("@palm", 0.20, 0.48, 0.24), ("hero.eyes", 0.10, 0.14, -0.20), 38, {"fstop": 4.0, "focus": ("@palm", 0, 0, 0)})),

    # C09: Two-egg bench test — foam tray vs steel bench
    cam("nasa_eggs",
        ("C09", 0, (0.05, -1.28, 1.26), (0.0, -0.04, 1.12), 40, {"fstop": 6.3, "focus": (0.0, -0.10, 1.10)}),
        ("C09", "stop", (0.03, -0.96, 1.20), (0.02, -0.04, 0.97), 42, {"fstop": 6.3, "focus": (0.0, -0.10, 0.98)})),
    cam("nasa_eggs",
        ("C09", "stop", (0.28, -1.12, 1.38), ("hero.eyes", 0.0, 0.0, -0.04), 42, {"fstop": 2.8}),
        ("C09", 1, (0.16, -0.96, 1.40), ("hero.eyes", 0.0, 0.0, -0.02), 44, {"fstop": 2.8})),

    # C10: 1945 foggy New York street — crane up stone facade into fog
    cam("ny_1945",
        ("C10", 0, (1.3, -6.4, 1.55), (-34.0, 150.0, 74.0), 24, {"fstop": 8}),
        ("C10", "plane", (1.0, -4.6, 1.75), (-36.0, 150.0, 82.0), 24, {"fstop": 8})),
    cam("ny_plane",
        ("C10", "plane", (26.0, 122.0, 262.0), ("@bomber", -30.0, 0.0, 6.0), 44, {"fstop": 11}),
        ("C10", 1, (14.0, 128.0, 268.0), ("@bomber", -16.0, 0.0, 6.0), 46, {"fstop": 11})),

    # C11: 1940s art deco car — 6 cables snapping & behind Betty Lou (NO FACE)
    cam("esb_rope",
        ("C11", 0, (0.34, -0.74, 0.16), (0.0, 0.0, 0.0), 44, {"fstop": 4.0}),
        ("C11", "Betty", (0.22, -0.62, 0.06), (0.0, 0.0, 0.0), 46, {"fstop": 4.0})),
    cam("esb_car",
        ("C11", "Betty", (0.72, 0.56, 1.52), ("betty.handR", -0.02, -0.06, 0.02), 34, {"fstop": 3.2}),
        ("C11", "elevator", (0.64, 0.36, 1.44), ("betty.handR", 0.0, -0.04, 0.02), 36, {"fstop": 3.2})),
    cam("esb_rope",
        ("C11", "elevator", (-0.26, -0.66, -0.06), (0.0, 0.0, 0.02), 42, {"fstop": 4.0}),
        ("C11", 1, (-0.12, -0.58, 0.0), (0.0, 0.0, 0.06), 42, {"fstop": 4.0})),

    # C12: rơi hun hút trong giếng 75 tầng, rồi bàn tay cứu hộ
    cam("esb_shaft",
        ("C12", 0, ("@car", 0.55, -0.72, 8.2), ("@car", 0.0, 0.10, 2.0), 24, {"fstop": 8}),
        ("C12", "and", ("@car", 0.40, -0.60, 15.0), ("@car", 0.0, 0.10, 2.0), 24, {"fstop": 8}),
        chip=[0.5, 0.16]),
    cam("esb_rescue",
        ("C12", "and", (0.60, -1.02, 1.34), ("@clasp", -0.06, 0.0, 0.12), 34, {"fstop": 3.5}),
        ("C12", 1, (0.78, -0.86, 1.60), ("rescuer.eyes", 0.10, 0.0, -0.10), 38, {"fstop": 3.2, "focus": ("rescuer.eyes", 0, 0, 0)})),

    # C13: Shaft cutaway — trapped air cushion + loose cable coil spring
    cam("esb_cushion",
        ("C13", 0, ("@car", 2.95, -1.65, 0.65), ("@car", 0.0, 0.0, 0.15), 28, {"fstop": 5.0}),
        ("C13", "pile", ("@car", 2.65, -1.45, -0.45), ("@car", 0.0, 0.0, -0.55), 28, {"fstop": 5.0})),
    cam("esb_cushion",
        ("C13", "pile", (1.65, -1.95, -16.8), (0.0, 0.0, -15.6), 26, {"fstop": 4.5}),
        ("C13", 1, (1.28, -1.55, -16.2), (0.0, 0.0, -15.4), 26, {"fstop": 4.5})),

    # C14: Dan pulls down to crouch — thigh/calf muscle cutaway, tiny 7 MPH hop
    cam("car_jump",
        ("C14", 0, (0.44, -0.92, 0.62), ("hero.kneeR", 0.0, 0.0, 0.05), 40, {"fstop": 3.5}),
        ("C14", "only", (0.34, -0.78, 0.56), ("hero.kneeR", 0.0, 0.0, 0.06), 42, {"fstop": 3.5})),
    cam("car_jump",
        ("C14", "only", (-2.12, -1.18, 1.32), ("hero.chest", 0.05, 0.0, 0.16), 28, {"fstop": 4.5}),
        ("C14", 1, (-1.88, -0.95, 1.46), ("hero.eyes", 0.0, 0.0, -0.04), 30, {"fstop": 4.0}),
        chip=[0.5, 0.16]),

    # C15: Slow-mo mid-air jump toward pit buffer springs — 65 MPH chip
    cam("shaft_midair",
        ("C15", 0, ("@car", 2.45, -1.55, 1.25), ("hero.chest", 0.0, 0.0, 0.08), 30, {"fstop": 4.0}),
        ("C15", "still", ("@car", 2.15, -1.25, 1.40), ("hero.eyes", 0.0, 0.0, -0.08), 32, {"fstop": 4.0}),
        chip=[0.5, 0.16]),
    cam("shaft_pit",
        ("C15", "still", (1.02, -1.08, -29.25), (0.05, 0.05, -26.2), 22, {"fstop": 8}),
        ("C15", 1, (0.96, -1.02, -29.30), (0.05, 0.05, -26.6), 22, {"fstop": 8})),

    # C16: 1854 Crystal Palace sunlit glide into Victorian crowd & Dan
    cam("palace_1854",
        ("C16", 0, (-2.8, -9.5, 10.2), (0.0, 6.0, 3.8), 26, {"fstop": 6.3}),
        ("C16", "eighteen", (-1.1, -4.8, 3.4), (0.0, 4.0, 2.2), 28, {"fstop": 5.0})),
    cam("palace_1854",
        ("C16", "eighteen", (0.48, 1.48, 1.52), ("hero.eyes", 0.0, 0.0, -0.04), 38, {"fstop": 3.0}),
        ("C16", 1, (0.30, 1.18, 1.54), ("hero.eyes", 0.0, 0.0, -0.02), 40, {"fstop": 3.0})),

    # C17: Elisha Otis rear silhouette on hoist (NO FACE), view down, rope cut macro
    cam("otis_cut",
        ("C17", 0, (1.85, 3.8, 2.8), (0.0, 7.5, 6.4), 30, {"fstop": 4.5}),
        ("C17", "high", (1.25, 4.6, 5.8), (0.0, 7.5, 6.6), 34, {"fstop": 4.0})),
    cam("otis_cut",
        ("C17", "high", (0.55, 6.15, 7.4), (0.0, 1.5, 0.8), 26, {"fstop": 5.6}),
        ("C17", "rope", (0.35, 6.35, 7.2), (0.0, 2.0, 0.6), 26, {"fstop": 5.6})),
    cam("otis_cut",
        ("C17", "rope", (0.52, 6.55, 8.28), (0.0, 7.5, 8.24), 46, {"fstop": 3.2}),
        ("C17", 1, (0.34, 6.72, 8.22), (0.0, 7.5, 8.20), 48, {"fstop": 3.2})),

    # C18: Iron teeth bite rails + over Otis's back as crowd cheers
    cam("otis_catch",
        ("C18", 0, (1.12, 6.55, 7.72), (1.36, 7.5, 7.66), 44, {"fstop": 3.5}),
        ("C18", "barely", (1.02, 6.72, 7.66), (1.38, 7.5, 7.60), 46, {"fstop": 3.5})),
    cam("otis_catch",
        ("C18", "barely", (-0.52, 8.65, 7.05), (0.0, 1.8, 1.5), 28, {"fstop": 5.0}),
        ("C18", 1, (-0.34, 8.45, 7.12), (0.0, 2.4, 2.2), 28, {"fstop": 5.0})),

    # C19: Modern governor wheel + steel wedge safety brake clamping rail with sparks
    cam("shaft_brake",
        ("C19", 0, (0.58, -1.12, 4.18), (0.0, 0.0, 4.05), 32, {"fstop": 4.5}),
        ("C19", "brakes", (0.42, -0.96, 4.12), (0.0, 0.0, 4.05), 36, {"fstop": 4.0})),
    cam("shaft_brake",
        ("C19", "brakes", (0.98, -0.78, -0.02), (1.22, 0.0, 0.02), 40, {"fstop": 4.0}),
        ("C19", 1, (0.86, -0.62, 0.02), (1.23, 0.0, 0.06), 42, {"fstop": 4.0})),

    # C20: Quiet stopped car — Rosa guides Dan's hand to alarm button
    cam("car_alarm",
        ("C20", 0, (-0.10, -1.78, 1.48), ("hero.eyes", -0.22, 0.0, -0.06), 28, {"fstop": 3.2}),
        ("C20", "press", (0.04, -1.48, 1.44), ("hero.eyes", -0.12, 0.0, -0.06), 30, {"fstop": 3.0})),
    cam("car_alarm",
        ("C20", "press", (0.34, -0.68, 1.24), ("@alarm", 0.0, 0.0, 0.0), 48, {"fstop": 2.8}),
        ("C20", 1, (0.44, -0.62, 1.22), ("@alarm", 0.0, 0.0, 0.0), 50, {"fstop": 2.8})),

    # C21: Same jolt, Dan laughs, bright 15th floor doors open, settle back to shoes (loop match!)
    cam("car_end",
        ("C21", 0, (0.32, -1.52, 1.48), ("hero.eyes", 0.0, 0.0, -0.06), 34, {"fstop": 3.2}),
        ("C21", "need", (0.28, -1.35, 0.98), ("hero.chest", 0.0, -0.10, -0.22), 32, {"fstop": 3.5}),
        ("C21", 1, (0.30, -1.14, 0.24), ("hero.ankleR", -0.06, -0.08, 0.02), 30, {"fstop": 4.0})),
]

COVERS = [
    ("C04", 0.55, 1.0),
    ("C03", 0.65, 1.0),
    ("C02", 0.62, 1.0),
]

FOLEY = [
    sound("C01", "falling", "clank", -10),
    sound("C01", "jump", "whoosh", -9),
    sound("C02", "fall", "power_down", -12),
    sound("C02", "seventy-two", "rush", -8),
    sound("C03", "jump", "clothes", -14),
    sound("C04", "falling", "whoosh", -14),
    sound("C04", "float", "breath_in", -13),
    sound("C05", "coffee", "drip", -10),
    sound("C05", "feet", "clothes", -15),
    sound("C06", "dropping", "clank", -12),
    sound("C06", "deep", "whoosh", -12),
    sound("C07", "bottom", "rush", -7),
    sound("C08", "catches", "squeeze", -10),
    sound("C08", "beads", "whoosh", -13),
    sound("C09", "fall", "drip", -14),
    sound("C09", "stop", "snap", -9),
    sound("C10", "plane", "rush", -10),
    sound("C11", "cables", "shiver", -11),
    sound("C11", "snapped", "snap", -5),
    sound("C12", "fell", "power_down", -10),
    sound("C12", "lived", "breath_out", -10),
    sound("C13", "air", "squeeze", -12),
    sound("C13", "softened", "clothes", -12),
    sound("C14", "legs", "squeeze", -13),
    sound("C14", "seven", "whoosh", -13),
    sound("C15", "timed", "heart", -9),
    sound("C15", "sixty-five", "rush", -8),
    sound("C16", "real", "power_up", -14),
    sound("C17", "rope", "snap", -6),
    sound("C17", "cut", "gasp", -10),
    sound("C18", "teeth", "clank", -5),
    sound("C18", "dropped", "cheer", -9),
    sound("C19", "fast", "shiver", -12),
    sound("C19", "brakes", "brake", -5),
    sound("C19", "clamp", "clank", -7),
    sound("C20", "stuck", "clank", -14),
    sound("C20", "alarm", "ding", -8),
    sound("C20", 0.92, "breath_out", -13),
    sound("C21", "so", "ding", -14),
    sound("C21", "jump", "breath_out", -14),
]

SOUNDS = {
    "car_hook": "lift_car",
    "shaft_fall": "lift_shaft",
    "car_crouch": "lift_car",
    "car_float": "lift_car",
    "car_coffee": "lift_car",
    "nasa_drop": "tunnel",
    "nasa_fall": "lift_shaft",
    "nasa_beads": "tunnel",
    "nasa_eggs": "tunnel",
    "ny_1945": "park",
    "ny_plane": "park",
    "esb_rope": "lift_shaft",
    "esb_rescue": "tunnel",
    "shaft_pit": "lift_shaft",
    "esb_car": "lift_car",
    "esb_shaft": "lift_shaft",
    "esb_cushion": "lift_shaft",
    "car_jump": "lift_car",
    "shaft_midair": "lift_shaft",
    "palace_1854": "atrium",
    "otis_cut": "atrium",
    "otis_catch": "atrium",
    "shaft_brake": "lift_shaft",
    "car_alarm": "lift_car",
    "car_end": "lift_car",
}
