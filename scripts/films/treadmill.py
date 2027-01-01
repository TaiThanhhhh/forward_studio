"""Góc máy, bìa và âm thanh của phim "Why Is Running on a Treadmill Easier?" (treadmill, D-057).

Sân khấu nằm ở engines/closeup/films/treadmill*.py.
"""
from scripts.films.kit import cam, rhythm, sound

ARCHETYPE = "editorial_clash"

CAMS = [
    # C01 (0–75f): belt-level slide past Sam's shoes -> look past him through window at Priya fighting gusts
    cam("c01_gym",
        ("C01", 0, (2.02, 0.62, 0.42), ("@sam_feet", 0.0, 0.0, 0.10), 32, {"fstop": 3.4}),
        ("C01", "easier", (1.78, -1.10, 0.44), ("@sam_feet", 0.0, 0.0, 0.12), 34, {"fstop": 3.2})),
    cam("c01_gym",
        ("C01", "easier", (-1.88, -3.58, 1.44), ("@pair_mid", 0.0, 0.15, -0.02), 24, {"fstop": 3.8}),
        ("C01", 1, (-1.62, -3.22, 1.42), ("@pair_mid", 0.0, 0.12, -0.02), 26, {"fstop": 3.8})),

    # C02 (75–184f): neighbor points at Sam's belt -> side macro on calf/thigh pushing belt back
    cam("c02_belt",
        ("C02", 0, (-0.65, -3.65, 1.46), ("@two_gym", 0.0, 0.0, 0.04), 25, {"fstop": 3.6}),
        ("C02", "but", (-0.55, -2.95, 1.38), ("@sam_belt", -0.22, 0.0, 0.25), 30, {"fstop": 3.4}), soft=20),
    cam("c02_belt",
        ("C02", "but", (1.86, -0.42, 0.66), ("@sam_leg", 0.0, 0.0, 0.0), 38, {"fstop": 2.8}),
        ("C02", 1, (1.68, -0.24, 0.60), ("@sam_leg", 0.0, 0.0, -0.02), 40, {"fstop": 2.8}), soft=36),

    # C03 (184–306f): match cut foot onto road strip -> locked hip profile as lane/leaf/toy car stream past
    cam("c03_road",
        ("C03", 0, (3.05, -1.05, 0.62), ("@sam_feet", 0.0, 0.0, 0.62), 35, {"fstop": 3.4}),
        ("C03", "road", (3.20, -1.35, 0.68), ("@sam_feet", 0.0, 0.0, 0.64), 35, {"fstop": 3.4})),
    cam("c03_road",
        ("C03", "road", (2.35, -0.65, 1.15), ("@sam_hip", 0.0, 0.0, 0.14), 32, {"fstop": 3.6}),
        ("C03", 1, (2.15, -0.42, 1.18), ("@sam_hip", 0.0, 0.0, 0.16), 34, {"fstop": 3.6}), soft=20),

    # C04 (306–483f, chip 8% OF ENERGY): palm feeling nothing -> outside glass with slapping leaves -> Priya's glowing thigh strands
    cam("c04_window",
        ("C04", 0, (0.72, -1.92, 1.48), ("@sam_palm", 0.0, 0.0, 0.04), 42, {"fstop": 2.8}),
        ("C04", "invisible", (0.58, -1.65, 1.46), ("@sam_palm", 0.0, 0.0, 0.02), 46, {"fstop": 2.8}), soft=20),
    cam("c04_window",
        ("C04", "invisible", (4.42, -1.95, 1.44), ("@glass_palm", -0.15, 0.05, 0.0), 32, {"fstop": 3.2}),
        ("C04", "eight", (4.25, -1.62, 1.40), ("@glass_palm", -0.10, 0.05, 0.0), 35, {"fstop": 3.0})),
    cam("c04_window",
        ("C04", "eight", (6.05, -1.25, 0.86), ("@priya_thigh", 0.0, 0.0, 0.02), 40, {"fstop": 3.0}),
        ("C04", 1, (5.82, -1.05, 0.88), ("@priya_thigh", 0.0, 0.0, 0.04), 44, {"fstop": 2.8}),
        chip=[0.5, 0.16], soft=20),

    # C05 (483–588f): frontal glide parting glowing mist bow wave -> elevated rear showing vortex swirls
    cam("c05_wind",
        ("C05", 0, ("@sam_mid", 0.95, -2.55, 1.20), ("@sam_mid", 0.0, 0.10, -0.05), 30, {"fstop": 3.4}),
        ("C05", "every", ("@sam_mid", 0.70, -2.10, 1.05), ("@sam_mid", 0.0, 0.10, -0.03), 30, {"fstop": 3.2})),
    cam("c05_wind",
        ("C05", "every", ("@sam_mid", 0.95, 2.45, 2.55), ("@sam_mid", 0.0, 0.45, -0.10), 28, {"fstop": 4.0}),
        ("C05", 1, ("@sam_mid", 0.55, 2.70, 2.40), ("@sam_mid", 0.0, 0.50, -0.10), 28, {"fstop": 4.0})),

    # C06 (588–725f, chip 4× THE COST): tunnel front-low toward fan -> researcher dial 1→2 -> side 1 ball vs 4 balls
    cam("c06_tunnel",
        ("C06", 0, (-1.15, -2.95, 1.62), ("@tunnel_mid", 0.0, 0.45, 0.12), 30, {"fstop": 3.8}),
        ("C06", "double", (-0.42, -2.75, 1.28), ("@tunnel_mid", 0.0, 0.45, 0.14), 34, {"fstop": 3.5})),
    cam("c06_tunnel",
        ("C06", "double", (0.72, -2.42, 1.46), ("@dial_focus", 0.0, 0.0, 0.0), 34, {"fstop": 3.2}),
        ("C06", "four", (0.88, -2.12, 1.44), ("@dial_focus", 0.0, 0.0, 0.0), 36, {"fstop": 3.2})),
    cam("c06_tunnel",
        ("C06", "four", (-1.30, -1.55, 2.25), ("@tunnel_chest", 0.05, 0.12, -0.08), 28, {"fstop": 3.4}),
        ("C06", 1, (-1.15, -1.40, 2.15), ("@tunnel_chest", 0.05, 0.12, -0.06), 28, {"fstop": 3.4}),
        chip=[0.5, 0.16]),

    # C07 (725–869f, chip 1 METER BEHIND): elevated bow wave splitting around pair -> tight pocket with feather & Priya grinning
    cam("c07_draft",
        ("C07", 0, ("@draft_mid", 1.35, -1.75, 2.45), ("@draft_mid", 0.0, 0.05, 0.0), 30, {"fstop": 4.0}),
        ("C07", "the", ("@draft_mid", 1.55, -0.55, 2.35), ("@draft_mid", 0.0, 0.15, 0.0), 30, {"fstop": 3.8}),
        chip=[0.5, 0.16]),
    cam("c07_draft",
        ("C07", "the", ("@pocket", 1.15, -1.05, 0.14), ("@pocket", 0.04, 0.52, 0.02), 34, {"fstop": 3.0}),
        ("C07", 1, ("@pocket", 0.98, -0.82, 0.12), ("@pocket", 0.04, 0.48, 0.02), 38, {"fstop": 3.0})),

    # C08 (869–1000f): high rear glide over dark pacer arrow -> low rear feet in sync toward dawn light (zero faces!)
    cam("c08_pacers",
        ("C08", 0, ("@lead_pos", 1.65, 4.95, 2.85), ("@lead_pos", 0.0, -0.35, 0.25), 32, {"fstop": 4.0}),
        ("C08", "one", ("@lead_pos", 1.25, 4.15, 2.45), ("@lead_pos", 0.0, -0.45, 0.22), 34, {"fstop": 3.8})),
    cam("c08_pacers",
        ("C08", "one", ("@lead_pos", 0.55, 3.15, 1.75), ("@lead_pos", 0.0, -0.40, 0.62), 34, {"fstop": 3.6}),
        ("C08", 1, ("@lead_pos", 0.32, 2.75, 1.60), ("@lead_pos", 0.0, -0.60, 0.64), 36, {"fstop": 3.6})),

    # C09 (1000–1134f): wider quiet gym -> angled side-front glide clear of treadmill monitor
    cam("c09_still",
        ("C09", 0, (-2.65, -2.55, 1.56), ("@sam_chest", 0.0, 0.2, 0.04), 30, {"fstop": 3.8}),
        ("C09", "because", (-1.55, -2.25, 1.48), ("@sam_chest", 0.0, 0.0, 0.06), 34, {"fstop": 3.5})),
    cam("c09_still",
        ("C09", "because", (1.58, -1.85, 1.46), ("@sam_chest", 0.0, 0.0, 0.14), 34, {"fstop": 3.2}),
        ("C09", 1, (1.28, -1.58, 1.48), ("@sam_chest", 0.0, 0.0, 0.16), 36, {"fstop": 3.2})),

    # C10 (1134–1224f): side-by-side comparison Road Sam vs Gym Sam -> angled push clear of console to Gym Sam smiling
    cam("c10_compare",
        ("C10", 0, (0.0, -4.05, 2.35), ("@comp_mid", 0.0, 0.0, -0.05), 26, {"fstop": 3.6}),
        ("C10", "disappears", (0.0, -3.70, 2.25), ("@comp_mid", 0.0, 0.0, -0.03), 26, {"fstop": 3.4})),
    cam("c10_compare",
        ("C10", "disappears", (2.15, -2.10, 1.50), ("gym_sam.eyes", 0.0, 0.0, -0.10), 34, {"fstop": 2.8}),
        ("C10", 1, (1.95, -1.85, 1.50), ("gym_sam.eyes", 0.0, 0.0, -0.08), 36, {"fstop": 2.8}), soft=20),

    # C11 (1224–1327f): macro wet sweating Sam forehead -> cut to Priya outside dried by breeze
    cam("c11_sweat",
        ("C11", 0, (0.36, -1.18, 1.58), ("sam.eyes", 0.0, -0.02, 0.0), 66, {"fstop": 2.4}),
        ("C11", "can't", (0.28, -1.04, 1.54), ("sam.eyes", 0.0, -0.02, 0.0), 70, {"fstop": 2.4}), soft=25, stick=0.4),
    cam("c11_sweat",
        ("C11", "can't", (4.22, -1.35, 1.52), ("priya.eyes", 0.0, -0.02, 0.02), 50, {"fstop": 2.6}),
        ("C11", 1, (4.30, -1.15, 1.52), ("priya.eyes", 0.0, -0.02, 0.02), 52, {"fstop": 2.6}), soft=25, stick=0.4),

    # C12 (1327–1511f, chip 16% VS 4%): orange heat lab two cyclists -> glowing hearts -> fan cooling right cyclist
    cam("c12_heat",
        ("C12", 0, (-0.18, -3.55, 1.38), ("@bikes_mid", 0.0, 0.15, 0.05), 32, {"fstop": 3.5}),
        ("C12", "hearts", (0.02, -3.15, 1.36), ("@bikes_mid", 0.0, 0.12, 0.08), 34, {"fstop": 3.4})),
    cam("c12_heat",
        ("C12", "hearts", (0.0, -3.68, 1.40), ("@hearts_mid", 0.0, 0.0, 0.22), 26, {"fstop": 3.0}),
        ("C12", "four", (0.0, -3.50, 1.40), ("@hearts_mid", 0.0, 0.0, 0.24), 26, {"fstop": 3.0}),
        chip=[0.5, 0.16]),
    cam("c12_heat",
        ("C12", "four", (1.28, -2.95, 1.32), ("@cyc_right", -0.18, -0.08, 0.06), 34, {"fstop": 3.2}),
        ("C12", 1, (1.12, -2.72, 1.34), ("@cyc_right", -0.12, -0.05, 0.06), 36, {"fstop": 3.2})),

    # C13 (1511–1623f, chip 1% TILT): Sam turns fan toward face -> macro under deck rising 1% beside coin -> sync with Priya
    cam("c13_tilt",
        ("C13", 0, (1.15, -2.80, 1.56), ("@fan_face", -0.22, 0.0, -0.14), 24, {"fstop": 3.2}),
        ("C13", "tilt", (1.02, -2.62, 1.54), ("@fan_face", -0.22, 0.0, -0.12), 24, {"fstop": 3.0})),
    cam("c13_tilt",
        ("C13", "tilt", (2.75, -0.62, 0.50), ("@deck_front", -0.32, 0.72, 0.42), 26, {"fstop": 3.2}),
        ("C13", "fast", (2.55, -0.50, 0.44), ("@deck_front", -0.32, 0.72, 0.40), 26, {"fstop": 3.2}),
        chip=[0.5, 0.16]),
    cam("c13_tilt",
        ("C13", "fast", (-1.88, -3.58, 1.44), ("@pair_mid", 0.0, 0.15, -0.02), 24, {"fstop": 3.8}),
        ("C13", 1, (-1.62, -3.22, 1.42), ("@pair_mid", 0.0, 0.12, -0.02), 26, {"fstop": 3.8})),

    # C14 (1623–1720f): loop back to C01 belt-level shoes -> angled rise showing both Sam & Priya clearly
    cam("c14_loop",
        ("C14", 0, (2.02, 0.62, 0.42), ("@sam_feet", 0.0, 0.0, 0.10), 32, {"fstop": 3.4}),
        ("C14", "same", (1.78, -1.10, 0.48), ("@both_feet", 0.0, 0.0, 0.08), 32, {"fstop": 3.4, "nth": 2})),
    cam("c14_loop",
        ("C14", "same", (-1.68, -3.65, 1.46), ("@both_faces", 0.0, 0.0, -0.04), 26, {"fstop": 3.6, "nth": 2}),
        ("C14", 1, (-1.42, -3.35, 1.48), ("@both_faces", 0.0, 0.0, -0.02), 28, {"fstop": 3.6})),
]

COVERS = [
    ("C01", 0.78, 1.0),
    ("C02", 0.68, 1.0),
    ("C13", 0.56, 1.0),
]

FOLEY = [
    rhythm(("C01", 0.05), ("C01", 0.95), "step_belt", 0.34, -11),
    sound("C01", "easier", "whoosh", -11),
    rhythm(("C02", 0.05), ("C02", 0.95), "step_belt", 0.35, -10),
    sound("C02", "belt", "snap", -12),
    rhythm(("C03", 0.05), ("C03", 0.95), "step_road", 0.35, -10),
    sound("C03", "road", "whoosh", -11),
    sound("C04", "invisible", "whoosh", -9),
    sound("C04", "eight", "ding", -11),
    rhythm(("C05", 0.05), ("C05", 0.95), "step_road", 0.34, -10),
    sound("C05", "shove", "rush", -8),
    sound("C06", "double", "power_up", -9),
    sound("C06", "four", "ding", -11),
    sound("C06", "four", "rush", -7),
    rhythm(("C07", 0.05), ("C07", 0.95), "step_road", 0.34, -11),
    sound("C07", "hide", "whoosh", -10),
    sound("C07", "one", "ding", -12),
    rhythm(("C08", 0.05), ("C08", 0.95), "step_road", 0.30, -10),
    sound("C08", "under", "cheer", -12),
    rhythm(("C09", 0.05), ("C09", 0.95), "step_belt", 0.35, -11),
    sound("C10", "disappears", "power_down", -10),
    sound("C11", "sweat", "drip", -9),
    sound("C11", "cool", "whoosh", -11),
    rhythm(("C12", 0.40), ("C12", 0.92), "heart", 0.48, -9),
    sound("C12", "sixteen", "ding", -11),
    sound("C12", "fan", "power_up", -10),
    sound("C13", "fan", "power_up", -9),
    sound("C13", "tilt", "clank", -10),
    sound("C13", "one", "ding", -11),
    rhythm(("C14", 0.05), ("C14", 0.95), "step_belt", 0.35, -11),
]

SOUNDS = {
    "c01_gym": "gym",
    "c02_belt": "gym",
    "c03_road": "default",
    "c04_window": "gym",
    "c05_wind": "default",
    "c06_tunnel": "tunnel",
    "c07_draft": "default",
    "c08_pacers": "stadium",
    "c09_still": "gym",
    "c10_compare": "gym",
    "c11_sweat": "gym",
    "c12_heat": "sportlab",
    "c13_tilt": "gym",
    "c14_loop": "gym",
}
