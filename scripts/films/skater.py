"""Cameras, covers, foley, and ambient sounds for film `skater` ("How do figure skaters spin so fast?", D-057)."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01 (0–80, 2.67s): OTS past Nina to Maya spinning · ice-level blade throwing snow ring
    cam(
        "c01",
        ("C01", 0, (-0.72, -2.75, 1.06), (-0.08, 0.85, 1.08), 32, {"fstop": 4.0}),
        ("C01", "so", (-0.18, -1.95, 1.16), ("maya.head", 0, 0, -0.06), 36, {"fstop": 4.0}),
    ),
    cam(
        "c01",
        ("C01", "so", (0.78, 0.32, 0.20), ("@blade", 0, 0, 0.04), 38, {"fstop": 3.5}),
        ("C01", 1, (0.62, 0.40, 0.16), ("@blade", 0, 0, 0.04), 40, {"fstop": 3.5}),
    ),
    # C02 (80–245, 5.50s, >5.2s mid-cut on 'more'): dark stadium silhouette crane down · ice-level 5-flicker sweep
    cam(
        "c02",
        ("C02", 0, (0.65, -4.60, 2.75), ("@rec_mid", 0, 0, 0.05), 30, {"fstop": 5.6}),
        ("C02", "more", (0.35, -3.55, 1.65), ("@rec_mid", 0, 0, 0.08), 32, {"fstop": 5.6}),
        chip=[0.5, 0.16],
    ),
    cam(
        "c02",
        ("C02", "more", (1.35, -2.45, 0.22), ("@rec_mid", 0, 0, -0.05), 28, {"fstop": 5.6}),
        ("C02", 1, (0.95, -2.05, 0.28), ("@rec_mid", 0, 0, 0.02), 30, {"fstop": 5.6}),
    ),
    # C03 (245–355, 3.67s): Nina spins dizzy & sits · dive into semicircular canals & bending cupula
    cam(
        "c03",
        ("C03", 0, (0.42, -2.45, 1.12), ("nina.eyes", 0, 0, -0.08), 32, {"fstop": 4.0}),
        ("C03", "inner", (0.28, -2.15, 0.82), ("nina.eyes", 0, 0, -0.06), 34, {"fstop": 4.0, "roll": 9}),
    ),
    cam(
        "c03ear",
        ("C03", "inner", (-0.35, -2.35, 0.34), ("@ear_mid", 0.06, 0, -0.04), 36, {"fstop": 5.6}),
        ("C03", "to", (-0.10, -1.95, 0.22), ("@ear_mid", 0.06, 0, -0.03), 37, {"fstop": 5.6}),
    ),
    cam(
        "c03cup",
        ("C03", "to", (0.10, -1.95, 0.28), ("@cup", -0.10, 0, 0.02), 34, {"fstop": 5.6}),
        ("C03", 1, (-0.08, -1.60, 0.12), ("@cup", -0.12, 0, 0.03), 35, {"fstop": 5.6}),
    ),
    # C04 (355–508, 5.10s): Rotating chair Maya calm in goggles · OTS researcher seeing dual eye-trace screens
    cam(
        "c04",
        ("C04", 0, (0.48, -1.85, 1.32), ("maya.eyes", 0, 0, -0.03), 42, {"fstop": 3.5}),
        ("C04", "reflex", (0.22, -1.48, 1.28), ("maya.eyes", 0, 0, -0.02), 44, {"fstop": 3.5}),
    ),
    cam(
        "c04",
        ("C04", "reflex", (-0.55, -1.65, 1.48), ("@screens_mid", 0.35, -0.35, -0.28), 22, {"fstop": 5.6}),
        ("C04", 1, (-0.25, -1.25, 1.52), ("@screens_mid", 0.38, -0.35, -0.22), 24, {"fstop": 5.6}),
        chip=[0.5, 0.16],
    ),
    # C05 (508–576, 2.27s): Continuous glide across Nina's curious face with Maya spinning behind
    cam(
        "c05",
        ("C05", 0, (0.02, -3.15, 0.86), (-0.28, 0.10, 0.70), 30, {"fstop": 4.0}),
        ("C05", 1, (-0.12, -2.55, 0.72), ("nina.eyes", 0, 0, -0.04), 38, {"fstop": 3.5}),
    ),
    # C06 (576–668, 3.07s): Full figure lifted free foot · low orbit showing empty ice around single blade
    cam(
        "c06",
        ("C06", 0, (1.15, -3.45, 1.05), ("maya.chest", 0, 0, 0.05), 32, {"fstop": 4.0}),
        ("C06", "nobody", (0.75, -3.15, 0.92), ("maya.chest", 0, 0, 0.05), 32, {"fstop": 4.0}),
    ),
    cam(
        "c06",
        ("C06", "nobody", (-2.05, -2.95, 0.56), ("@single_blade", 0, 0, 0.72), 28, {"fstop": 5.6}),
        ("C06", 1, (0.35, -3.15, 0.48), ("@single_blade", 0, 0, 0.70), 28, {"fstop": 5.6}),
    ),
    # C07 (668–808, 4.67s): Macro right at blade-ice contact · low-up showing tiny friction arrow near axis
    cam(
        "c07",
        ("C07", 0, (0.52, -0.78, 0.14), ("@blade", 0, 0, 0.02), 50, {"fstop": 4.0}),
        ("C07", "so", (0.36, -0.58, 0.11), ("@blade", 0, 0, 0.02), 52, {"fstop": 4.0}),
    ),
    cam(
        "c07",
        ("C07", "so", (1.25, -2.35, 0.34), ("@blade", 0, 0, 0.62), 28, {"fstop": 4.5}),
        ("C07", 1, (1.05, -2.45, 0.58), ("maya.chest", 0, 0, -0.05), 28, {"fstop": 5.0}),
    ),
    # C08 (808–920, 3.73s): Eye-level slow turn · rising crane to high angle showing huge fingertip circle
    cam(
        "c08",
        ("C08", 0, (0.65, -2.85, 1.38), ("maya.eyes", 0, 0, -0.04), 34, {"fstop": 4.0}),
        ("C08", "arms", (0.35, -2.65, 1.35), ("maya.eyes", 0, 0, -0.04), 36, {"fstop": 4.0}),
    ),
    cam(
        "c08",
        ("C08", "arms", (1.25, -2.95, 1.85), ("maya.chest", 0, 0, 0.08), 28, {"fstop": 5.6}),
        ("C08", 1, (0.85, -2.75, 3.15), ("maya.chest", 0, 0, 0.0), 26, {"fstop": 5.6}),
    ),
    # C09 (920–1051, 4.37s): Top-down bird's eye wide->small rings · close top-3/4 on hands crossing at chest
    cam(
        "c09",
        ("C09", 0, (0.04, -0.42, 4.25), ("maya.head", 0, 0, -0.05), 32, {"fstop": 5.6}),
        ("C09", "so", (0.02, -0.34, 3.55), ("maya.head", 0, 0, -0.05), 34, {"fstop": 5.6}),
    ),
    cam(
        "c09",
        ("C09", "so", (0.45, -1.25, 2.55), ("maya.chest", 0, 0, 0.08), 36, {"fstop": 4.0}),
        ("C09", 1, (0.28, -0.95, 2.10), ("maya.chest", 0, 0, 0.06), 38, {"fstop": 4.0}),
    ),
    # C10 (1051–1182, 4.37s, 3 beats): Rotating close-up strain · inside shoulder muscle · wide ghost arm outward
    cam(
        "c10",
        ("C10", 0, ("@maya_cam", 0, 0, 0), ("@maya_face", 0, 0, -0.04), 38, {"fstop": 3.5}),
        ("C10", "because", ("@maya_cam", 0, 0, 0), ("@maya_face", 0, 0, -0.04), 40, {"fstop": 3.5}),
    ),
    cam(
        "c10muscle",
        ("C10", "because", (0.55, -2.35, 0.45), (0.0, 0.0, 0.0), 36, {"fstop": 5.6}),
        ("C10", "want", (0.15, -1.85, 0.18), (0.0, 0.0, 0.0), 38, {"fstop": 5.6}),
    ),
    cam(
        "c10",
        ("C10", "want", ("@maya_wide_cam", 0, 0, 0), ("maya.chest", 0, 0, 0.06), 30, {"fstop": 4.5}),
        ("C10", 1, ("@maya_wide_cam", 0, 0, 0), ("maya.chest", 0, 0, 0.06), 30, {"fstop": 4.5}),
    ),
    # C11 (1182–1267, 2.83s): Follow golden honey glow arm->waist · close on Nina hugging arms straining
    cam(
        "c11",
        ("C11", 0, (0.35, -1.85, 1.38), ("@maya_core", 0, 0, 0.05), 38, {"fstop": 4.0}),
        ("C11", "disappear", (0.18, -1.55, 1.05), ("@maya_core", 0, 0, 0.02), 40, {"fstop": 4.0}),
    ),
    cam(
        "c11",
        ("C11", "disappear", (1.28, -2.55, 1.02), ("nina.eyes", 0, 0, -0.04), 42, {"fstop": 3.5}),
        ("C11", 1, (1.36, -2.35, 0.98), ("nina.eyes", 0, 0, -0.03), 44, {"fstop": 3.5}),
    ),
    # C12 (1267–1393, 4.20s): Push-in as core bursts into red blur · Nina amazed turning to big laugh
    cam(
        "c12",
        ("C12", 0, (0.58, -3.55, 1.25), ("maya.chest", 0, 0, 0.06), 32, {"fstop": 4.5}),
        ("C12", "turns", (0.28, -2.45, 1.12), ("maya.chest", 0, 0, 0.04), 34, {"fstop": 4.0}),
    ),
    cam(
        "c12",
        ("C12", "turns", (-0.38, -0.96, 0.96), ("nina.eyes", 0, 0, -0.04), 38, {"fstop": 3.5}),
        ("C12", 1, (-0.48, -1.08, 0.94), ("nina.eyes", 0, 0, -0.03), 40, {"fstop": 3.5}),
    ),
    # C13 (1393–1477, 2.80s): Continuous pullback from crimson blur into collapsing orange giant star
    cam(
        "c13",
        ("C13", 0, (0.0, -5.2, 0.45), ("@star", 0, 0, 0), 34, {"fstop": 5.6}),
        ("C13", 1, (1.8, -14.8, 2.2), ("@star", 0, 0, 0), 28, {"fstop": 8.0}),
    ),
    # C14 (1477–1621, 4.80s): City-sized pearl over coastal night city · Crab Nebula pulsar sweeping beams
    cam(
        "c14city",
        ("C14", 0, (7.4, -18.5, 11.8), ("@city_core", 0, 0, -0.9), 28, {"fstop": 8.0}),
        ("C14", "and", (5.2, -15.5, 9.5), ("@city_core", 0, 0, -0.6), 30, {"fstop": 8.0}),
    ),
    cam(
        "c14pulsar",
        ("C14", "and", (-2.2, -8.8, 1.6), ("@pulsar", 0, 0, 0), 30, {"fstop": 5.6}),
        ("C14", 1, (0.6, -5.6, 0.55), ("@pulsar", 0, 0, 0), 34, {"fstop": 5.6}),
        chip=[0.5, 0.16],
    ),
    # C15 (1621–1761, 4.67s): Top-down swivel chair INSIDE ceiling (h=2.75m!) · chair-mounted close-up
    cam(
        "c15",
        ("C15", 0, (0.12, -1.35, 2.46), ("@nina_chair", 0, 0.0, -0.14), 19, {"fstop": 5.6}),
        ("C15", "then", (0.08, -1.12, 2.38), ("@nina_chair", 0, 0.0, -0.10), 21, {"fstop": 5.6}),
    ),
    cam(
        "c15",
        ("C15", "then", ("@chair_cam", 0, 0, 0), ("nina.eyes", 0, 0, -0.04), 30, {"fstop": 4.0}),
        ("C15", 1, ("@chair_cam", 0, 0, 0), ("nina.eyes", 0, 0, -0.04), 32, {"fstop": 4.0}),
    ),
    # C16 (1761–1852, 3.03s): Nina glides arms wide no push · seamless loop shot matching C01 framing!
    cam(
        "c16",
        ("C16", 0, (1.15, -2.55, 0.92), ("nina.chest", 0, 0, 0.08), 32, {"fstop": 4.0}),
        ("C16", "just", (0.65, -2.25, 0.96), ("nina.eyes", 0, 0, -0.05), 34, {"fstop": 4.0}),
    ),
    cam(
        "c16",
        ("C16", "just", (0.18, -2.55, 1.06), (-0.06, 0.85, 0.90), 32, {"fstop": 4.0}),
        ("C16", 1, (0.08, -1.95, 1.00), ("nina.eyes", 0, 0, -0.04), 36, {"fstop": 4.0}),
    ),
]

COVERS = [
    ("C01", 0.392, 1.0),  # "SPIN, NO PUSH?": khung nhìn thẳng mặt, tay đã thu
    ("C09", 0.68, 1.0),  # "SMALLER CIRCLE"
    ("C14", 0.76, 1.0),  # "STARS DO IT TOO"
]

FOLEY = [
    sound("C01", "spin", "whoosh", -8),
    sound("C01", "fast", "rush", -12),
    sound("C02", "three", "whoosh", -6),
    rhythm(("C02", "more"), ("C02", 1), "whoosh", 0.22, -11),
    sound("C03", "dizzy", "gasp", -11),
    sound("C03", "inner", "power_down", -16),
    sound("C03", "adapt", "drip", -16),
    sound("C04", "reflex", "ding", -20),
    sound("C04", "thirty", "power_down", -17),
    sound("C05", "speed", "clothes", -15),
    sound("C06", "nobody", "whoosh", -11),
    sound("C07", "blade", "rush", -14),
    sound("C07", "slows", "drip", -18),
    sound("C08", "arms", "clothes", -13),
    sound("C08", "wide", "whoosh", -11),
    sound("C09", "pull", "clothes", -11),
    sound("C09", "circle", "power_up", -14),
    sound("C10", "hard", "squeeze", -11),
    sound("C10", "fly", "whoosh", -7),
    sound("C11", "work", "power_up", -14),
    sound("C11", "disappear", "breath_out", -13),
    sound("C12", "spin", "power_up", -9),
    sound("C12", "faster", "whoosh", -5),
    sound("C12", "faster", "gasp", -14),
    sound("C13", "stars", "power_down", -12),
    sound("C13", "same", "whoosh", -8),
    sound("C14", "shrank", "power_down", -10),
    rhythm(("C14", "thirty"), ("C14", 1), "whoosh", 0.14, -14),
    sound("C15", "chair", "clank", -18),
    sound("C15", "pull", "clothes", -11),
    sound("C15", "in", "whoosh", -6),
    sound("C15", "in", "gasp", -13),
    sound("C16", "push", "clothes", -14),
    sound("C16", "circle", "whoosh", -8),
    sound("C16", "circle", "ding", -17),
]

SOUNDS = {
    "c01": "rink",
    "c02": "stadium",
    "c03": "rink",
    "c03ear": "body",
    "c03cup": "body",
    "c04": "sportlab",
    "c05": "rink",
    "c06": "rink",
    "c07": "rink",
    "c08": "rink",
    "c09": "rink",
    "c10": "rink",
    "c10muscle": "body",
    "c11": "rink",
    "c12": "rink",
    "c13": "moon",
    "c14city": "moon",
    "c14pulsar": "moon",
    "c15": "home",
    "c16": "rink",
}
