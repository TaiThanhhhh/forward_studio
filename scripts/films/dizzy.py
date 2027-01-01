"""Góc máy, bìa và âm thanh của phim "Why do you get dizzy when you stand up?" (D-057).

Người, đồ, chuyển động: `engines/closeup/films/dizzy*.py`.
42 góc máy (~88.7s), mỗi góc 1.3–3.8s, cắt đúng từ khoá, đổi cỡ cảnh rõ giữa hai góc liền nhau."""
from scripts.films.kit import cam, rhythm, sound

F2, F28, F4, F56 = {"fstop": 2.0}, {"fstop": 2.8}, {"fstop": 4.0}, {"fstop": 5.6}

CAMS = [
    # C01 (0–74): movie night, Ben springs up from sofa for doorbell pizza, freezes dizzy hand to forehead
    cam(
        "hook",
        ("C01", 0, (-0.95, -1.78, 0.72), ("ben.chest", 0.0, 0.0, 0.08), 26, F28),
        ("C01", "standing", (-0.82, -1.62, 1.05), ("ben.eyes", 0.0, 0.0, -0.04), 32, F28),
        ("C01", "dizzy", (-0.52, -1.35, 1.38), ("ben.eyes", 0.0, 0.0, -0.04), 36, {**F28, "roll": 3.5}),
    ),
    cam(
        "hook",
        ("C01", "dizzy", (-0.28, -0.82, 1.56), ("ben.eyes", 0.0, 0.0, -0.03), 58, {**F2, "roll": 5.5}),
        ("C01", 1, (-0.20, -0.74, 1.58), ("ben.eyes", 0.0, 0.0, -0.02), 62, {**F2, "roll": 8.0}),
    ),
    # C02 (74–201): slowed down, blood glow drains down veins into belly & legs; pint glass fills on table
    cam(
        "drop",
        ("C02", 0, (0.35, -2.55, 1.32), ("ben.chest", 0.0, 0.0, 0.04), 34, F4),
        ("C02", "pint", (0.52, -2.42, 0.96), ("ben.belly", 0.0, 0.0, -0.06), 36, F4),
        chip=[0.5, 0.14],
    ),
    cam(
        "drop",
        ("C02", "pint", (0.86, -1.06, 0.52), ("@pint", -0.02, 0.0, 0.05), 34, F28),
        ("C02", "toward", (0.80, -1.12, 0.56), ("@pint", -0.03, 0.0, 0.04), 37, F28),
        chip=[0.5, 0.14],
    ),
    cam(
        "drop",
        ("C02", "toward", (-0.62, -1.95, 1.02), ("ben.belly", 0.0, 0.0, 0.02), 34, F4),
        ("C02", 1, (-0.46, -1.72, 0.52), ("ben.calfR", 0.09, 0.0, 0.10), 34, F4),
        chip=[0.5, 0.14],
    ),
    # C03 (201–361, 5.3s): inside deep calf vein with one-way valves -> walking street memory calf pump
    cam(
        "vein_valve",
        ("C03", 0, (-0.62, -2.30, -0.30), (0.0, 0.0, 0.10), 40, F4),
        ("C03", "doors", (-0.30, -1.75, 0.02), (0.0, 0.0, -0.10), 44, F4),
        ("C03", "every", (-0.12, -1.50, 0.12), (0.0, 0.0, -0.10), 46, F4),
    ),
    cam(
        "calf_pump",
        ("C03", "every", ("@ben", -1.25, -0.55, 0.40), ("ben.calfR", 0.0, 0.0, 0.02), 38, F4),
        ("C03", "pumps", ("@ben", -1.05, -0.45, 0.44), ("ben.calfR", 0.0, 0.0, 0.05), 42, F4),
        ("C03", 1, ("@ben", -1.18, -0.52, 0.56), ("ben.kneeR", 0.0, 0.0, 0.02), 38, F4),
    ),
    # C04 (361–441): 20 min earlier on couch, crossed socks on coffee table, dog sleeping, slack calf pump
    cam(
        "couch",
        ("C04", 0, (0.95, -1.45, 0.72), ("@feet", 0.06, 0.05, 0.02), 34, F4),
        ("C04", "pump", (0.62, -1.30, 0.80), ("ben.calfR", 0.04, 0.0, 0.02), 38, F4),
    ),
    cam(
        "couch",
        ("C04", "pump", (0.68, -1.12, 0.86), ("ben.calfR", 0.0, 0.10, 0.05), 40, F28),
        ("C04", 1, (0.38, -1.32, 1.18), ("ben.eyes", 0.0, 0.0, -0.04), 42, F28),
    ),
    # C05 (441–516): thin river of red cells climbing great vein -> cutaway heart filling partway
    cam(
        "low_vein",
        ("C05", 0, (0.06, -0.20, -1.10), (0.04, 0.02, 0.90), 21, F56),
        ("C05", "gets", (0.02, -0.10, -0.55), (0.06, 0.04, 1.30), 23, F56),
    ),
    cam(
        "heart_low",
        ("C05", "gets", (0.42, -2.05, 0.78), ("@heart", 0.0, 0.0, 0.04), 50, F4),
        ("C05", 1, (0.16, -1.72, 0.68), ("@heart", 0.0, 0.0, 0.02), 52, F4),
    ),
    # C06 (516–650): upright profile with wooden light-ruler heart->brain -> macro of eye drifting
    cam(
        "brain_foot",
        ("C06", 0, (-1.45, -0.18, 1.38), ("@mid", 0.0, 0.0, 0.02), 36, F4),
        ("C06", "foot", (-1.18, -0.16, 1.44), ("@mid", 0.0, 0.0, 0.06), 40, F4),
        ("C06", "notices", (-0.98, -0.14, 1.58), ("ben.head", 0.0, -0.02, 0.04), 44, F4),
    ),
    cam(
        "brain_foot",
        ("C06", "notices", (-0.34, -0.78, 1.56), ("ben.eyes", 0.0, 0.0, 0.01), 70, F28),
        ("C06", 1, (-0.26, -0.66, 1.56), ("ben.eyes", 0.0, 0.0, 0.01), 76, F28),
    ),
    # C07 (650–729): push from living room TV into golden savanna -> water-level giraffe rising
    cam(
        "savanna_drink",
        ("C07", 0, (0.95, -1.55, 0.72), ("@muzzle", -0.35, 0.0, 0.42), 34, F4),
        ("C07", "giraffe", (0.55, -2.15, 0.80), ("@muzzle", -0.35, 0.0, 0.46), 32, F4),
    ),
    cam(
        "savanna_drink",
        ("C07", "giraffe", (2.55, -6.20, 1.05), ("@mid", 0.05, 0.0, 0.25), 32, F56),
        ("C07", 1, (1.65, -5.75, 1.35), ("@mid", 0.05, 0.0, -0.15), 30, F56),
    ),
    # C08 (729–860): chest window opens on the real heart, climb the neck artery -> Ben beside two pressure gauges
    cam(
        "savanna_press",
        ("C08", 0, (-0.15, -2.10, 1.95), ("@gheart", 0.10, 0.0, 0.25), 38, F4),
        ("C08", "heart", (-0.05, -1.35, 2.35), ("@gheart", 0.04, 0.0, 0.14), 40, F4),
        ("C08", "twice", (0.25, -1.75, 3.10), ("@gneck", 0.0, 0.0, 0.10), 38, F4),
        chip=[0.5, 0.14],
    ),
    cam(
        "savanna_press",
        ("C08", "twice", (1.75, -7.60, 1.75), ("@compare", 0.10, 0.0, 0.35), 42, F56),
        ("C08", 1, (1.45, -7.00, 1.90), ("@compare", 0.10, 0.0, 0.25), 41, F56),
        chip=[0.5, 0.14],
    ),
    # C09 (860–993): giraffe legs walking -> Ben's snug sock -> inside the giraffe's shin, fluid climbing
    cam(
        "savanna_skin",
        ("C09", 0, (0.10, -1.35, 0.55), ("@knees", 0.10, 0.0, 0.10), 30, F4),
        ("C09", "sock", (0.05, -0.95, 0.62), ("@shin", 0.0, 0.0, 0.12), 36, F4),
    ),
    cam(
        "savanna_skin",
        ("C09", "sock", (0.72, -1.05, 0.40), ("ben.calfR", 0.06, 0.0, -0.05), 40, F28),
        ("C09", "pushing", (0.86, -0.88, 0.36), ("ben.calfR", 0.06, 0.0, -0.05), 42, F28),
    ),
    cam(
        "savanna_skin",
        ("C09", "pushing", ("@shin", 0.20, -0.92, -0.10), ("@shin", 0.0, 0.0, -0.04), 58, F28),
        ("C09", 1, ("@shin", 0.04, -0.86, 0.14), ("@shin", 0.0, 0.0, 0.06), 60, F28),
    ),
    # C10 (993–1050): back beside sofa, push-in to Ben's neck above collar, blinking alarm light
    cam(
        "neck_cue",
        ("C10", 0, (-0.75, -1.42, 1.48), ("ben.head", 0.0, -0.02, -0.08), 42, F28),
        ("C10", "alarm", (-0.52, -0.95, 1.50), ("@alarm", 0.0, 0.0, 0.02), 54, F2),
        ("C10", 1, (-0.42, -0.82, 1.50), ("@alarm", 0.0, 0.0, 0.01), 58, F2),
    ),
    # C11 (1050–1200): carotid fork with nerve roots pulsing -> ride bright signal toward brain stem
    cam(
        "carotid_on",
        ("C11", 0, (0.55, -1.60, 0.02), ("@fork", 0.02, 0.0, 0.06), 36, F4),
        ("C11", "heartbeat", (0.10, -1.22, 0.16), ("@fork", 0.0, 0.0, 0.05), 42, F4),
        ("C11", "stretch", (-0.06, -1.02, 0.24), ("@fork", 0.0, 0.0, 0.06), 46, F4),
    ),
    cam(
        "carotid_on",
        ("C11", "stretch", ("@sig", 0.46, -1.10, -0.10), ("@sig", 0.03, 0.05, 0.16), 34, F4),
        ("C11", 1, ("@sig", 0.42, -1.18, 0.06), ("@stem", 0.0, 0.0, 0.02), 36, F4),
    ),
    # C12 (1200–1334): same fork fading slow/dim/dark -> looking up dark nerve as brain stem flares red
    cam(
        "carotid_off",
        ("C12", 0, (0.12, -0.98, 0.22), ("@fork", 0.0, 0.0, 0.06), 50, F28),
        ("C12", "quiet", (-0.12, -0.92, 0.26), ("@fork", 0.0, 0.0, 0.08), 52, F28),
    ),
    cam(
        "carotid_off",
        ("C12", "quiet", (0.42, -1.30, 0.62), ("@stem", -0.03, 0.0, -0.12), 34, F4),
        ("C12", 1, (0.30, -1.10, 0.92), ("@stem", 0.0, 0.0, 0.04), 38, F4),
    ),
    # C13 (1334–1472): heart racing quick firm beats -> inside small artery, smooth muscle ring tightening
    cam(
        "rescue",
        ("C13", 0, (-0.42, -2.05, 0.26), ("@heart", 0.0, 0.0, 0.05), 48, F4),
        ("C13", "race", (0.10, -1.70, 0.18), ("@heart", 0.0, 0.0, 0.04), 50, F4),
    ),
    cam(
        "squeeze",
        ("C13", "vessels", (-0.95, -1.75, 0.62), (0.0, 0.25, 0.0), 40, F4),
        ("C13", 1, (-0.52, -1.45, 0.36), (0.0, 0.15, 0.0), 44, F4),
    ),
    # C14 (1472–1656, 6.1s): dive into working thigh muscles opening vessels -> tall see-through figure
    cam(
        "muscle_open",
        ("C14", 0, (0.62, -1.55, 0.42), (0.0, 0.15, 0.0), 44, F4),
        ("C14", "open", (0.85, -1.70, 0.55), (0.0, 0.20, 0.0), 40, F4),
        ("C14", "pressure", (0.40, -1.95, 0.35), (0.0, 0.20, 0.0), 40, F4),
    ),
    cam(
        "thigh_open",
        ("C14", "pressure", (0.15, -2.55, 1.15), ("ben.chest", 0.0, 0.0, -0.04), 30, F4),
        ("C14", 1, (0.20, -2.35, 1.20), ("ben.chest", 0.0, 0.0, 0.0), 32, F4),
    ),
    # C15 (1656–1781): hallway wall palm, courier through glass door -> macro wall clock second hand
    cam(
        "hall",
        ("C15", 0, (-0.85, -3.75, 1.38), ("ben.chest", 0.18, 0.25, 0.12), 30, F4),
        ("C15", "ten", (-0.52, -3.55, 1.48), ("ben.eyes", 0.10, 0.20, -0.04), 34, F4),
        chip=[0.5, 0.14],
    ),
    cam(
        "hall",
        ("C15", "ten", (0.22, -2.14, 2.00), ("@clock", 0.0, 0.0, 0.0), 48, F28),
        ("C15", 1, (0.18, -2.02, 2.02), ("@clock", 0.0, 0.0, 0.0), 50, F28),
        chip=[0.5, 0.14],
    ),
    # C16 (1781–1904): close on Ben against wall, glow climbs collar->head, horizon levels
    cam(
        "catchup",
        ("C16", 0, (0.42, -3.88, 1.36), ("ben.chest", 0.0, 0.0, 0.14), 38, {**F28, "roll": 4.5}),
        ("C16", "catches", (0.48, -3.48, 1.50), ("ben.eyes", 0.0, 0.0, -0.04), 46, {**F28, "roll": 2.2}),
    ),
    cam(
        "catchup",
        ("C16", "catches", (0.52, -3.32, 1.54), ("ben.eyes", 0.0, 0.0, -0.03), 50, {**F2, "roll": 1.0}),
        ("C16", 1, (0.46, -3.42, 1.52), ("ben.eyes", 0.0, 0.0, -0.02), 48, {**F2, "roll": 0.0}),
    ),
    # C17 (1904–2062, 5.3s): space station drift past Earth window -> inside arm vein losing fluid
    cam(
        "space_station",
        ("C17", 0, (-0.32, -2.25, 0.34), ("@astro", 0.08, 0.10, 0.22), 26, F4),
        ("C17", "astronauts", (-0.24, -1.85, 0.36), ("@astro", 0.08, 0.10, 0.24), 28, F4),
        ("C17", "shed", (-0.16, -1.55, 0.34), ("@astro", 0.12, 0.10, 0.24), 30, F4),
        chip=[0.5, 0.14],
    ),
    cam(
        "arm_vein",
        ("C17", "shed", (0.12, -0.18, -0.70), (0.02, 0.02, 1.10), 21, F56),
        ("C17", "fifteen", (0.04, -0.12, -0.40), (0.03, 0.03, 1.40), 22, F56),
        ("C17", 1, (-0.04, -0.06, 0.05), (0.06, 0.06, 1.90), 23, F56),
        chip=[0.5, 0.14],
    ),
    # C18 (2062–2173): sunrise capsule landing, boots press grass -> medium shot caught by helpers
    cam(
        "landing",
        ("C18", 0, (-1.15, -1.45, 0.36), ("astro.ankleR", 0.0, 0.0, 0.18), 32, F4),
        ("C18", "standing", (-1.10, -1.85, 0.96), ("astro.chest", 0.0, 0.0, 0.08), 30, F4),
    ),
    cam(
        "landing",
        ("C18", "standing", (-0.75, -3.45, 1.28), ("astro.chest", 0.0, 0.0, 0.14), 30, F4),
        ("C18", 1, (-0.52, -3.05, 1.08), ("astro.chest", 0.0, 0.0, 0.06), 32, F4),
    ),
    # C19 (2173–2311): university lab, woman marching knees on chair -> side view glowing thigh pump
    cam(
        "study_knees",
        ("C19", 0, (-0.28, -2.05, 0.66), ("vol.chest", 0.0, 0.0, -0.18), 32, F4),
        ("C19", "raised", (-0.18, -1.78, 0.60), ("vol.belly", 0.0, 0.0, -0.04), 34, F4),
    ),
    cam(
        "study_knees",
        ("C19", "raised", (-1.65, -0.62, 0.72), ("vol.thighR", 0.0, 0.0, 0.10), 36, F4),
        ("C19", 1, (-1.52, -0.52, 0.80), ("vol.chest", 0.0, 0.0, -0.06), 38, F4),
    ),
    # C20 (2311–2409): single smooth glide from glowing dual pressure graph to relieved close-up smile
    cam(
        "study_graph",
        ("C20", 0, (-0.66, -0.95, 1.62), ("@graph", 0.02, 0.0, 0.0), 30, F4),
        ("C20", "and", (-0.60, -0.62, 1.60), ("@graph", 0.02, 0.0, -0.02), 30, F4),
    ),
    cam(
        "study_graph",
        ("C20", "and", (-0.62, -1.75, 1.42), ("vol.eyes", 0.03, 0.0, -0.10), 40, F28),
        ("C20", 1, (-0.38, -1.42, 1.48), ("vol.eyes", 0.0, 0.0, -0.03), 44, F28),
    ),
    # C21 (2409–2534): movie night again, knees marching on sofa -> Ben stands smoothly level
    cam(
        "knees_home",
        ("C21", 0, (-0.35, -1.78, 0.64), ("ben.kneeR", 0.0, 0.0, 0.18), 26, F4),
        ("C21", "knees", (-0.22, -1.62, 0.60), ("ben.kneeR", 0.0, 0.0, 0.16), 28, F4),
        ("C21", "then", (-0.45, -1.85, 0.72), ("ben.belly", 0.0, 0.0, 0.08), 28, F4),
        chip=[0.5, 0.14],
    ),
    cam(
        "knees_home",
        ("C21", "then", (-0.75, -1.92, 0.92), ("ben.chest", 0.0, 0.0, 0.12), 30, F4),
        ("C21", 1, (-0.68, -1.82, 1.32), ("ben.eyes", 0.0, 0.0, -0.04), 34, F4),
        chip=[0.5, 0.14],
    ),
    # C22 (2534–2661): quick confident steps + warm glow -> open door pizza box steam -> settle back into C01 loop
    cam(
        "loop_end",
        ("C22", 0, (-0.95, -1.65, 0.48), ("ben.ankleR", 0.0, 0.0, 0.12), 30, F4),
        ("C22", "blood", (-0.55, -2.55, 1.32), ("ben.eyes", 0.0, 0.0, -0.05), 32, F4),
    ),
    cam(
        "loop_end",
        ("C22", "blood", (0.55, -2.45, 1.42), ("@door_box", 0.0, 0.0, 0.02), 30, F4),
        ("C22", 0.72, (-0.55, -1.85, 1.18), ("ben.chest", 0.0, 0.0, 0.08), 28, F4),
        ("C22", 1, (-0.95, -1.78, 0.72), ("ben.chest", 0.0, 0.0, 0.08), 26, F28),
    ),
]

COVERS = [("C01", 0.65, 1.0), ("C07", 0.62, 1.0), ("C02", 0.50, 1.0)]

FOLEY = [
    sound("C01", "standing", "clothes", -11), sound("C01", "dizzy", "gasp", -10), sound("C01", "dizzy", "whoosh", -13),
    sound("C02", "pulls", "power_down", -12), sound("C02", "pint", "drip", -10), sound("C02", "blood", "rush", -14),
    sound("C03", "doors", "snap", -9), sound("C03", "every", "step_road", -8), sound("C03", "pumps", "squeeze", -9), sound("C03", "up", "snap", -11),
    sound("C04", "couch", "clothes", -15), sound("C04", "off", "power_down", -13),
    sound("C05", "less", "rush", -16), sound("C05", "heart", "heart", -9),
    sound("C06", "foot", "ding", -15), sound("C06", "notices", "power_down", -13),
    sound("C07", 0, "whoosh", -11), sound("C07", "giraffe", "rush", -11), sound("C07", "faint", "drip", -12),
    sound("C08", "heart", "heart", -7), sound("C08", "pumps", "power_up", -10), sound("C08", "twice", "rush", -9),
    rhythm(("C09", 0), ("C09", "skin"), "step_track", 0.58, -14), sound("C09", "skin", "squeeze", -11), sound("C09", "up", "power_up", -14),
    sound("C10", "alarm", "ding", -9), sound("C10", "instead", "heart", -12),
    rhythm(("C11", 0), ("C11", "wall"), "heart", 0.68, -11), sound("C11", "stretch", "snap", -14),
    sound("C12", "fades", "power_down", -12), sound("C12", "quiet", "heart", -18), sound("C12", "alarm", "ding", -8),
    sound("C13", "brain", "whoosh", -13), rhythm(("C13", "race"), ("C13", "vessels"), "heart", 0.40, -9), sound("C13", "squeeze", "squeeze", -8),
    sound("C14", "muscles", "squeeze", -10), sound("C14", "open", "whoosh", -10), sound("C14", "falls", "power_down", -10),
    sound("C15", "rescue", "breath_out", -13), rhythm(("C15", "ten"), ("C15", 1), "snap", 0.35, -18),
    sound("C16", "gap", "heart", -12), sound("C16", "catches", "power_up", -9), sound("C16", "up", "breath_out", -11),
    sound("C17", "space", "whoosh", -12), sound("C17", "shed", "power_down", -11), sound("C17", "fluid", "drip", -13),
    sound("C18", "standing", "clothes", -11), sound("C18", "faint", "gasp", -10), sound("C18", "faint", "power_down", -10),
    rhythm(("C19", "raised"), ("C19", 1), "clothes", 0.42, -13), sound("C19", "knees", "squeeze", -12),
    sound("C20", "less", "ding", -12), sound("C20", "better", "breath_out", -12),
    sound("C21", "sit", "clothes", -12), rhythm(("C21", "knees"), ("C21", "then"), "clothes", 0.40, -11), sound("C21", "stand", "power_up", -12),
    rhythm(("C22", 0), ("C22", "blood"), "step_road", 0.42, -12), sound("C22", "blood", "whoosh", -12), sound("C22", "start", "ding", -12),
]

SOUNDS = {
    "hook": "home",
    "drop": "home",
    "vein_valve": "body",
    "calf_pump": "park",
    "couch": "home",
    "heart_low": "body",
    "low_vein": "body",
    "brain_foot": "body",
    "savanna_drink": "park",
    "savanna_press": "park",
    "savanna_skin": "park",
    "neck_cue": "home",
    "carotid_on": "body",
    "carotid_off": "body",
    "rescue": "body",
    "squeeze": "body",
    "thigh_open": "body",
    "muscle_open": "body",
    "hall": "home",
    "catchup": "home",
    "space_station": "lift_car",
    "arm_vein": "body",
    "landing": "park",
    "study_knees": "sportlab",
    "study_graph": "sportlab",
    "knees_home": "home",
    "loop_end": "home",
}
