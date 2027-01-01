"""Camera direction, covers, foley, and ambience for `veins` ("Why Do Your Veins Pop Out When You Work Out?")."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: macro glide wrist-to-elbow as cords rise -> cut to Leo curling heavy dumbbell & noticing his arm
    cam(
        "c01_macro",
        ("C01", 0, (-0.30, -0.46, 0.10), (-0.004, -0.010, 0.030), 50, {"fstop": 5.6}),
        ("C01", "pop", (-0.20, -0.40, 0.06), (0.002, -0.010, 0.020), 56, {"fstop": 5.6}),
    ),

    cam(
        "c01_gym",
        ("C01", "pop", (-0.82, -1.85, 1.36), ("leo.eyes", -0.05, -0.05, -0.20), 38, {"fstop": 2.8}),
        ("C01", 1, (-0.56, -1.35, 1.44), ("leo.eyes", -0.03, -0.02, -0.14), 40, {"fstop": 2.8}), soft=20),
    # C02: 1980s sports lab leg press -> inside surging artery -> slamming analog chart pen
    cam(
        "c02_lab80",
        ("C02", 0, (-2.60, -1.25, 1.12), (0.0, -0.24, 0.86), 29, {"fstop": 4.0}),
        ("C02", "blood", (-2.20, -1.10, 1.18), (0.0, -0.12, 0.92), 30, {"fstop": 4.0}),
    ),
    cam(
        "c02_artery",
        ("C02", "blood", (0.0, -1.90, 0.02), (0.0, 2.2, -0.05), 26, {"fstop": 5.6}),
        ("C02", "four", (0.04, -0.40, 0.02), (0.0, 3.6, -0.05), 28, {"fstop": 5.6}),
    ),

    cam(
        "c02_pen",
        ("C02", "four", (0.05, -1.18, 0.02), (0.02, 0.02, 0.02), 45, {"fstop": 3.5}),
        ("C02", 1, (0.02, -0.92, 0.08), (0.02, 0.02, 0.06), 48, {"fstop": 3.5}),
        chip=[0.5, 0.16],
    ),
    # C03: Leo resting calmly on gym bench -> exact same artery framing, calm & sparse
    cam(
        "c03_rest",
        ("C03", 0, (-0.36, -0.58, 1.18), ("leo.eyes", 0.0, 0.0, -0.22), 40, {"fstop": 2.8}),
        ("C03", "still", (-0.18, -0.34, 1.16), ("leo.eyes", 0.0, 0.0, -0.20), 42, {"fstop": 2.8}),
    ),
    cam(
        "c03_artery",
        ("C03", "still", (0.0, -1.90, 0.02), (0.0, 2.2, -0.05), 26, {"fstop": 5.6}),
        ("C03", 1, (0.02, -1.40, 0.03), (0.0, 2.8, -0.05), 27, {"fstop": 5.6}),
        chip=[0.5, 0.16],
    ),

    # C04: muscle bundles crush artery -> push-in on Leo holding his breath from his unobstructed LEFT side
    cam(
        "c04_crush",
        ("C04", 0, (0.45, -2.60, 0.55), (0.0, 0.0, 0.0), 32, {"fstop": 5.6}),
        ("C04", "climbs", (0.12, -2.05, 0.25), (0.0, 0.0, 0.0), 34, {"fstop": 5.6}),
    ),

    cam(
        "c04_face",
        ("C04", "climbs", (0.72, -1.05, 1.56), ("leo.eyes", 0.0, 0.0, -0.05), 48, {"fstop": 2.4}),
        ("C04", 1, (0.58, -0.88, 1.54), ("leo.eyes", 0.0, 0.0, -0.04), 52, {"fstop": 2.4}),
    ),
    # C05: branching arterial tree -> single-file folding cells inside capillary
    cam(
        "c05_capillary",
        ("C05", 0, (0.70, -2.20, 0.75), (0.0, 0.10, 0.05), 32, {"fstop": 5.6}),
        ("C05", "barely", (0.32, -1.30, 0.32), (0.0, 0.05, -0.02), 36, {"fstop": 5.6}),
    ),

    cam(
        "c05_capillary",
        ("C05", "barely", (0.18, -0.70, -0.10), ("@cap_cell", 0.0, 0.0, 0.02), 42, {"fstop": 5.6}),
        ("C05", 1, (-0.12, -0.62, 0.60), ("@cap_cell", 0.0, 0.0, 0.02), 44, {"fstop": 5.6}),
    ),

    # C06: clear plasma droplets push through capillary wall gaps -> surrounding muscle fibers swell
    cam(
        "c06_leak",
        ("C06", 0, (0.22, -0.95, 0.22), (0.0, 0.0, 0.0), 38, {"fstop": 5.6}),
        ("C06", "and", (-0.10, -0.78, 0.10), (0.0, 0.0, 0.0), 38, {"fstop": 5.6}),
    ),

    cam(
        "c06_leak",
        ("C06", "and", (0.30, -1.70, 0.40), (0.0, 0.10, 0.0), 34, {"fstop": 5.6}),
        ("C06", 1, (0.10, -1.95, 0.30), (0.0, 0.10, 0.0), 34, {"fstop": 5.6}),
    ),

    # C07: 1990s university lab barbell squats -> macro on two spun hematocrit tubes (-22% plasma)
    cam(
        "c07_squat",
        ("C07", 0, (-0.35, -4.30, 1.02), (0.05, 0.35, 0.95), 29, {"fstop": 4.0}),
        ("C07", "twenty-two", (0.05, -3.95, 1.06), (0.05, 0.35, 0.96), 30, {"fstop": 4.0}),
    ),
    cam(
        "c07_tubes",
        ("C07", "twenty-two", (0.0, -0.82, 0.05), (0.0, 0.0, 0.04), 52, {"fstop": 4.0}),
        ("C07", 1, (0.02, -0.68, 0.08), (0.0, 0.0, 0.07), 56, {"fstop": 4.0}),
        chip=[0.5, 0.16],
    ),
    # C08: legs-first into humming MRI bore -> glowing cross-sectional thigh slice (+10% quads)
    cam(
        "c08_mri",
        ("C08", 0, (-1.15, -2.55, 1.32), (0.0, 0.65, 0.98), 32, {"fstop": 4.0}),
        ("C08", "thigh", (-0.85, -1.75, 1.24), (0.0, 0.95, 1.00), 34, {"fstop": 4.0}),
    ),
    cam(
        "c08_scan",
        ("C08", "thigh", (0.12, -1.62, 0.04), (0.0, 0.0, 0.0), 44, {"fstop": 8.0}),
        ("C08", 1, (0.02, -1.22, -0.16), (0.0, 0.0, -0.20), 46, {"fstop": 8.0}),
        chip=[0.5, 0.40],
    ),

    # C09: side-by-side resting vs lifted arm slices (same vein size!) -> inside blue vein carrying blood home
    cam(
        "c09_compare",
        ("C09", 0, (-0.02, -0.27, 0.32), (0.0, 0.0, -0.006), 38, {"fstop": 8.0}),
        ("C09", "they're", (0.02, -0.255, 0.31), (0.002, -0.002, -0.003), 38, {"fstop": 8.0}),
    ),

    cam(
        "c09_vein",
        ("C09", "they're", (0.0, -1.90, 0.02), (0.0, 2.2, -0.05), 26, {"fstop": 5.6}),
        ("C09", 1, (0.04, -0.90, 0.03), (0.0, 3.0, -0.05), 27, {"fstop": 5.6}),
    ),

    # C10: Ana presses & wipes Leo's forearm vein flat -> two-shot faces reacting warmly
    cam(
        "c10_wipe",
        ("C10", 0, (-0.16, -0.52, 0.06), (-0.004, -0.02, -0.020), 46, {"fstop": 5.6}),
        ("C10", "and", (-0.12, -0.46, 0.07), (0.0, -0.02, 0.000), 48, {"fstop": 5.6}),
    ),

    cam(
        "c10_faces",
        ("C10", "and", (-0.75, 0.14, 1.30), (1.55, 0.14, 1.10), 40, {"fstop": 2.8}),
        ("C10", 1, (-0.50, 0.14, 1.28), (1.55, 0.14, 1.12), 42, {"fstop": 2.8}),
    ),
    # C11: inside vein looking at translucent double-door valves opening -> snapping shut
    cam(
        "c11_valve",
        ("C11", 0, (0.55, -1.95, 0.95), (0.0, 0.05, 0.18), 34, {"fstop": 5.6}),
        ("C11", "won't", (0.34, -1.55, 0.80), (0.0, 0.05, 0.20), 36, {"fstop": 5.6}),
    ),

    cam(
        "c11_valve",
        ("C11", "won't", (0.10, -1.35, 0.72), (0.0, 0.05, 0.22), 38, {"fstop": 5.6}),
        ("C11", 1, (-0.14, -1.60, 0.58), (0.0, 0.05, 0.20), 38, {"fstop": 5.6}),
    ),

    # C12: London 1628 candlelit study: book drawing glide -> hands ONLY + lace cuff wiping vein flat
    cam(
        "c12_harvey",
        ("C12", 0, (-0.24, -0.16, 0.74), (-0.19, 0.15, 0.0), 38, {"fstop": 4.0}),
        ("C12", "showed", (-0.16, -0.22, 0.62), (-0.10, 0.12, 0.02), 38, {"fstop": 4.0}),
    ),

    cam(
        "c12_harvey",
        ("C12", "showed", (0.02, -0.30, 0.44), (0.10, 0.04, 0.05), 40, {"fstop": 4.0}),
        ("C12", 1, (0.08, -0.22, 0.42), (0.10, 0.06, 0.05), 42, {"fstop": 4.0}),
        chip=[0.5, 0.16],
    ),

    # C13: anatomical side cutaway corridor (muscle below, blue vein middle, skin above)
    cam(
        "c13_layers",
        ("C13", 0, (0.95, -3.30, 1.05), (0.0, 0.0, -0.20), 38, {"fstop": 5.6}),
        ("C13", 1, (0.45, -2.70, 0.80), (0.0, 0.0, -0.12), 40, {"fstop": 5.6}),
    ),

    # C14: KEY PAYOFF! Swollen muscle floor shoves blue vein up against skin -> outside hair-height macro
    cam(
        "c14_shove",
        ("C14", 0, (0.35, -2.55, 0.62), (0.0, 0.0, -0.12), 40, {"fstop": 5.6}),
        ("C14", "against", (0.10, -2.05, 0.60), (0.0, 0.0, 0.06), 42, {"fstop": 5.6}),
    ),

    cam(
        "c14_macro",
        ("C14", "against", (-0.34, -0.26, 0.10), (-0.010, 0.010, 0.040), 62, {"fstop": 5.6}),
        ("C14", 1, (-0.28, -0.30, 0.07), (-0.012, 0.006, 0.030), 66, {"fstop": 5.6}),
    ),

    # C15: Leo rests on bench shoulders dropping -> fluid slips back into capillary
    cam(
        "c15_rest",
        ("C15", 0, (-0.38, -0.58, 1.24), ("leo.eyes", 0.0, 0.0, -0.18), 38, {"fstop": 2.8}),
        ("C15", "the", (-0.18, -0.35, 1.22), ("leo.eyes", 0.0, 0.0, -0.16), 40, {"fstop": 2.8}),
    ),
    cam(
        "c15_return",
        ("C15", "the", (-0.20, -1.10, 0.24), (0.0, 0.0, 0.0), 36, {"fstop": 5.6}),
        ("C15", 1, (0.10, -0.85, 0.12), (0.0, 0.0, 0.0), 37, {"fstop": 5.6}),
    ),

    # C16: Ana drops beside Leo with water bottle, warm relieved laughter
    cam(
        "c16_normal",
        ("C16", 0, (-0.42, 0.14, 1.22), (1.55, 0.14, 1.05), 38, {"fstop": 2.8}),
        ("C16", 1, (-0.30, 0.14, 1.26), (1.55, 0.14, 1.10), 38, {"fstop": 2.8}),
    ),
    # C17: seamless loop mirror of C01 macro (quiet -> muscle swells FIRST -> vein lifts up!)
    cam(
        "c17_loop",
        ("C17", 0, (-0.20, -0.40, 0.06), (0.002, -0.010, 0.020), 56, {"fstop": 5.6}),
        ("C17", 1, (-0.255, -0.43, 0.08), (-0.002, -0.010, 0.022), 54, {"fstop": 5.6}),
    ),

]

COVERS = [("C01", 0.36, 1.0), ("C10", 0.52, 1.0), ("C02", 0.84, 1.0)]

FOLEY = [
    sound("C01", "veins", "squeeze", -14),
    sound("C01", "pop", "gasp", -13),
    sound("C02", "blood", "rush", -11),
    rhythm(("C02", "blood"), ("C02", "four"), "heart", 0.36, -11),
    sound("C02", "four", "snap", -10),
    sound("C03", "still", "breath_out", -14),
    rhythm(("C03", "still"), ("C03", 1), "heart", 0.85, -17),
    sound("C04", "crush", "squeeze", -9),
    sound("C04", "climbs", "breath_in", -13),
    sound("C05", 0, "whoosh", -14),
    sound("C05", "barely", "squeeze", -15),
    sound("C06", "forces", "drip", -12),
    sound("C06", "walls", "drip", -14),
    sound("C06", "swells", "squeeze", -12),
    sound("C07", "squats", "clank", -13),
    sound("C07", "twenty-two", "ding", -15),
    sound("C08", 0, "power_up", -14),
    sound("C08", "ten", "ding", -15),
    sound("C09", 0, "whoosh", -16),
    sound("C09", "home", "rush", -15),
    sound("C10", "press", "clothes", -17),
    sound("C10", "wipe", "clothes", -16),
    sound("C10", "flat", "snap", -18),
    sound("C11", "valves", "snap", -13),
    sound("C11", "slide", "squeeze", -14),
    sound("C12", 0, "whoosh", -15),
    sound("C12", "showed", "clothes", -16),
    sound("C13", 0, "whoosh", -16),
    sound("C14", "swollen", "squeeze", -11),
    sound("C14", "shoves", "snap", -12),
    sound("C15", "rest", "breath_out", -12),
    sound("C15", "slips", "drip", -13),
    sound("C16", "normal", "breath_out", -14),
    sound("C17", "pushed", "squeeze", -12),
]

SOUNDS = {
    "c01_macro": "gym",
    "c01_gym": "gym",
    "c02_lab80": "sportlab",
    "c02_artery": "body",
    "c02_pen": "sportlab",
    "c03_rest": "gym",
    "c03_artery": "body",
    "c04_crush": "body",
    "c04_face": "gym",
    "c05_capillary": "body",
    "c06_leak": "body",
    "c07_squat": "sportlab",
    "c07_tubes": "sportlab",
    "c08_mri": "sportlab",
    "c08_scan": "sportlab",
    "c09_compare": "body",
    "c09_vein": "body",
    "c10_wipe": "gym",
    "c10_faces": "gym",
    "c11_valve": "body",
    "c12_harvey": "home",
    "c13_layers": "body",
    "c14_shove": "body",
    "c14_macro": "gym",
    "c15_rest": "gym",
    "c15_return": "body",
    "c16_normal": "gym",
    "c17_loop": "gym",
}
