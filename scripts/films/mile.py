"""Góc máy, bìa và âm thanh của phim "Why Is the First Mile the Hardest?" (D-057).

Sân khấu nằm ở engines/closeup/films/mile*.py.
"""
from scripts.films.kit import cam, rhythm, sound

ARCHETYPE = "visceral_anatomy"

CAMS = [
    # C01 (0–72f): shoe-level tracking over wet leaves -> glide up to changing face on "hardest"
    cam("c01",
        ("C01", 0, (0.95, 0.35, 0.34), ("@nina_feet", 0.0, 0.0, 0.08), 36, {"fstop": 3.5}),
        ("C01", "hardest", (0.72, -1.65, 0.38), ("@nina_feet", 0.0, 0.0, 0.12), 40, {"fstop": 3.2})),
    cam("c01",
        ("C01", "hardest", (0.58, -2.95, 1.38), ("hero.eyes", 0.0, 0.0, -0.06), 40, {"fstop": 2.8}),
        ("C01", 1, (0.44, -4.15, 1.46), ("hero.eyes", 0.0, 0.0, -0.04), 42, {"fstop": 2.8})),

    # C02 (72–170f): low rear slowing feet -> push into panting face with bulldog behind
    cam("c02",
        ("C02", 0, (0.98, 1.35, 0.36), ("@nina_feet", 0.0, 0.0, 0.06), 36, {"fstop": 3.5}),
        ("C02", "catch", (0.88, -0.15, 0.42), ("@nina_feet", 0.0, 0.0, 0.12), 40, {"fstop": 3.5})),
    cam("c02",
        ("C02", "catch", (0.62, -2.85, 0.92), ("hero.eyes", 0.12, 0.0, -0.06), 36, {"fstop": 2.8}),
        ("C02", 1, (0.44, -2.25, 0.88), ("hero.eyes", 0.10, 0.0, -0.04), 40, {"fstop": 2.8})),

    # C03 (170–280f): dive into muscle fiber -> level with rowing arms as beads thin out
    cam("c03_fiber",
        ("C03", 0, (0.34, -1.65, 0.28), (0.0, 0.85, 0.05), 28, {"fstop": 3.5}),
        ("C03", "seconds", (0.20, -0.95, 0.14), (0.0, 0.65, 0.05), 32, {"fstop": 3.5})),
    cam("c03_fiber",
        ("C03", "seconds", (-0.42, -0.58, 0.06), (0.0, 0.95, 0.02), 38, {"fstop": 2.8}),
        ("C03", 1, (-0.28, -0.35, 0.04), (0.0, 1.25, 0.02), 42, {"fstop": 2.8})),

    # C04 (280–400f, chip +15 SECONDS): macro green capsule -> travel down dimming tunnel -> cut to Nina smiling past bulldog
    cam("c04_pc",
        ("C04", 0, (0.24, -1.35, 0.28), (0.24, -0.15, 0.14), 34, {"fstop": 3.0}),
        ("C04", "fifteen", (0.20, -1.02, 0.24), (0.22, -0.05, 0.14), 36, {"fstop": 3.0})),
    cam("c04_pc",
        ("C04", "fifteen", (0.08, -1.55, 0.36), (0.0, 1.65, 0.06), 30, {"fstop": 3.5}),
        ("C04", "seconds", (0.04, 0.25, 0.28), (0.0, 2.55, 0.06), 32, {"fstop": 3.5}),
        chip=[0.5, 0.16]),
    cam("c04_face",
        ("C04", "seconds", (0.55, -2.25, 1.44), ("hero.eyes", 0.06, 0.0, -0.02), 38, {"fstop": 2.8}),
        ("C04", 1, (0.42, -2.75, 1.44), ("hero.eyes", 0.05, 0.0, -0.02), 40, {"fstop": 2.8})),

    # C05 (400–522f): see-through side tracking runner -> ride beads down artery tunnel
    cam("c05_xray",
        ("C05", 0, (1.85, -0.25, 1.12), ("@nina_mid", 0.0, 0.0, 0.10), 34, {"fstop": 3.5}),
        ("C05", "oxygen", (1.65, -1.95, 1.08), ("@nina_mid", 0.0, 0.0, 0.08), 36, {"fstop": 3.2})),
    cam("c05_artery",
        ("C05", "oxygen", (0.18, -1.45, 0.14), (0.0, 1.55, 0.02), 28, {"fstop": 3.5}),
        ("C05", 1, (0.12, 0.65, 0.08), (0.0, 3.25, 0.02), 30, {"fstop": 3.5})),

    # C06 (522–615f, chip ABOUT 2 MINUTES): glint off watch glass -> sparse capillary between hungry fibers
    cam("c06_watch",
        ("C06", 0, (0.62, -1.85, 1.24), ("@nina_watch", 0.0, 0.0, 0.04), 36, {"fstop": 2.8}),
        ("C06", "minutes", (0.52, -1.55, 1.02), ("hero.kneeR", 0.0, 0.0, 0.22), 40, {"fstop": 3.0}),
        chip=[0.5, 0.16]),
    cam("c06_cap",
        ("C06", "minutes", (0.14, -1.45, 0.10), (0.0, 1.55, 0.0), 30, {"fstop": 3.2}),
        ("C06", 1, (0.08, -0.15, 0.06), (0.0, 2.85, 0.0), 34, {"fstop": 3.2})),

    # C07 (615–730f): golden sugar pantry splitting -> low dramatic view over growing debt pile
    cam("c07_pantry",
        ("C07", 0, (0.18, -1.18, 0.24), (0.0, 1.25, 0.08), 30, {"fstop": 3.5}),
        ("C07", "without", (0.08, -0.45, 0.18), (0.0, 1.75, 0.06), 32, {"fstop": 3.5})),
    cam("c07_pantry",
        ("C07", "without", (-0.42, -0.92, -0.22), (0.0, 0.45, -0.26), 34, {"fstop": 3.0}),
        ("C07", 1, (-0.30, -0.68, -0.16), (0.0, 0.42, -0.22), 36, {"fstop": 3.0})),

    # C08 (730–816f): bench still heaving shoulders -> inside oxygen beads clearing dark pile
    cam("c08_bench",
        ("C08", 0, (0.55, -0.82, 1.18), ("@bench_face", 0.0, 0.0, -0.16), 34, {"fstop": 3.2}),
        ("C08", "puffing", (0.28, -0.42, 1.14), ("@bench_face", 0.0, 0.0, -0.14), 38, {"fstop": 3.0})),
    cam("c08_in",
        ("C08", "puffing", (0.24, -1.05, 0.08), (0.0, 0.45, -0.06), 30, {"fstop": 3.2}),
        ("C08", 1, (0.14, -0.78, 0.24), (0.0, 0.55, 0.18), 34, {"fstop": 3.2})),

    # C09 (816–879f): macro sad hands at shoe lace -> older runner hand & both smiling faces
    cam("c09_lace",
        ("C09", 0, (-0.65, -0.08, 0.34), ("@nina_lace", 0.0, 0.0, 0.02), 48, {"fstop": 2.8}),
        ("C09", "mean", (-0.75, 0.02, 0.36), ("@nina_lace", 0.0, 0.0, 0.04), 52, {"fstop": 2.8})),
    cam("c09_lace",
        ("C09", "mean", (-0.38, -2.15, 1.28), ("@two_faces", 0.0, 0.0, -0.08), 32, {"fstop": 3.0}),
        ("C09", 1, (-0.30, -1.85, 1.28), ("@two_faces", 0.0, 0.0, -0.06), 34, {"fstop": 3.0})),

    # C10 (879–1054f, 5.83s, chip UP TO 60% FASTER): 3 cuts! Relative tracking keeps runners razor sharp & centered!
    cam("c10_start",
        ("C10", 0, ("@club_front", 0.28, -3.55, -0.18), ("@club_front", 0.0, 0.0, 0.08), 32, {"fstop": 3.8}),
        ("C10", "but", ("@club_front", 0.22, -2.85, -0.12), ("@club_front", 0.0, 0.0, 0.12), 34, {"fstop": 3.5})),
    cam("c10_thigh",
        ("C10", "but", ("@two_thighs", 0.06, -2.25, 0.04), ("@two_thighs", 0.0, 0.0, 0.0), 36, {"fstop": 3.2}),
        ("C10", "percent", ("@two_thighs", 0.05, -2.05, 0.04), ("@two_thighs", 0.0, 0.0, 0.0), 38, {"fstop": 3.2}),
        chip=[0.5, 0.16]),
    cam("c10_faces",
        ("C10", "percent", ("@two_heads", 0.05, -2.45, 0.02), ("@two_heads", 0.0, 0.0, -0.04), 36, {"fstop": 2.8}),
        ("C10", 1, ("@two_heads", 0.05, -2.25, 0.02), ("@two_heads", 0.0, 0.0, -0.04), 38, {"fstop": 2.8})),

    # C11 (1054–1155f): sphincter ring opening -> ride cleanly along left branch centerline
    cam("c11_valve",
        ("C11", 0, (0.04, -1.05, 0.10), (0.0, 0.72, 0.0), 28, {"fstop": 3.5}),
        ("C11", "open", (0.0, -0.45, 0.06), (-0.12, 0.85, 0.02), 30, {"fstop": 3.5})),
    cam("c11_valve",
        ("C11", "open", (0.02, -0.85, 0.05), (-0.24, 1.15, 0.06), 28, {"fstop": 3.5}),
        ("C11", 1, (-0.08, -0.25, 0.05), (-0.36, 1.45, 0.08), 30, {"fstop": 3.5})),

    # C12 (1155–1289f, chip 10× MORE BLOOD): slide past beating heart -> roaring fork river to legs
    cam("c12_heart",
        ("C12", 0, (0.48, -2.05, 0.42), (-0.16, 0.0, 0.36), 34, {"fstop": 3.5}),
        ("C12", "ten", (0.38, -1.65, -0.12), (0.08, 0.0, -0.35), 32, {"fstop": 3.5})),
    cam("c12_heart",
        ("C12", "ten", (0.58, -1.95, -0.88), (0.18, 0.0, -1.18), 30, {"fstop": 3.5}),
        ("C12", 1, (0.42, -1.52, -1.28), (0.14, 0.0, -1.58), 32, {"fstop": 3.5}),
        chip=[0.5, 0.16]),

    # C13 (1289–1417f): lit mitochondria & clean floor -> rise from feet to relaxed smiling face on river
    cam("c13_in",
        ("C13", 0, (0.18, -1.25, 0.22), (0.0, 1.45, 0.08), 30, {"fstop": 3.2}),
        ("C13", "same", (0.06, 0.35, 0.16), (0.0, 2.55, 0.08), 32, {"fstop": 3.2})),
    cam("c13_out",
        ("C13", "same", ("@nina_feet", 0.92, -1.75, 0.28), ("@nina_feet", 0.0, 0.0, 0.10), 36, {"fstop": 3.2}),
        ("C13", 1, ("hero.eyes", 0.68, -2.15, -0.04), ("hero.eyes", 0.08, 0.0, -0.04), 38, {"fstop": 2.8})),

    # C14 (1417–1540f, chip 10-15 MINUTES): flowing glide past runners -> land on Nina watching watch & laughing
    cam("c14_click",
        ("C14", 0, ("@glide_anchor", 2.05, -1.15, 0.12), ("@glide_anchor", 0.0, 0.0, 0.0), 34, {"fstop": 3.5}),
        ("C14", "ten", ("hero.eyes", 1.55, -1.45, -0.08), ("hero.eyes", 0.0, 0.0, -0.10), 36, {"fstop": 3.2})),
    cam("c14_click",
        ("C14", "ten", ("@nina_watch", 0.72, -1.95, 0.18), ("@nina_watch", 0.0, 0.0, 0.06), 40, {"fstop": 2.8}),
        ("C14", 1, ("hero.eyes", 0.56, -2.15, -0.04), ("hero.eyes", 0.0, 0.0, -0.06), 42, {"fstop": 2.8}),
        chip=[0.5, 0.16]),

    # C15 (1540–1647f): calmer low shoes matching C01 -> frontal glide smooth easy jog
    cam("c15",
        ("C15", 0, ("@nina_feet", 0.98, -1.65, 0.24), ("@nina_feet", 0.0, 0.0, 0.08), 36, {"fstop": 3.5}),
        ("C15", "easy", ("@nina_feet", 0.85, -1.55, 0.26), ("@nina_feet", 0.0, 0.0, 0.12), 40, {"fstop": 3.2})),
    cam("c15",
        ("C15", "easy", ("hero.eyes", 0.36, -2.45, -0.04), ("hero.eyes", 0.0, 0.0, -0.06), 38, {"fstop": 2.8}),
        ("C15", 1, ("hero.eyes", 0.28, -2.25, -0.02), ("hero.eyes", 0.0, 0.0, -0.04), 40, {"fstop": 2.8})),

    # C16 (1647–1729f): see-through calm jog past baker -> full lit muscle tunnel waiting for fast stride
    cam("c16_xray",
        ("C16", 0, ("@nina_mid", 1.85, -0.55, 0.14), ("@nina_mid", 0.0, 0.0, 0.10), 34, {"fstop": 3.5}),
        ("C16", "before", ("@nina_mid", 1.72, -0.75, 0.12), ("@nina_mid", 0.0, 0.0, 0.08), 36, {"fstop": 3.2})),
    cam("c16_in",
        ("C16", "before", (0.20, -1.15, 0.24), (0.0, 1.45, 0.10), 30, {"fstop": 3.2}),
        ("C16", 1, (0.08, -0.15, 0.18), (0.0, 2.35, 0.10), 32, {"fstop": 3.2})),

    # C17 (1729–1793f): tired shoes -> rise to Nina waving kindly -> both jog off toward light over wet leaves (loop!)
    cam("c17",
        ("C17", 0, ("newbie.ankleR", 0.95, -1.55, 0.32), ("newbie.ankleR", 0.0, 0.0, 0.08), 36, {"fstop": 3.5}),
        ("C17", "you", ("@both_mid", 1.05, -2.55, 0.36), ("@both_mid", 0.0, 0.0, 0.24), 34, {"fstop": 3.0})),
    cam("c17",
        ("C17", "you", ("@both_mid", 0.55, -2.65, 0.28), ("@both_mid", 0.0, 0.0, 0.22), 34, {"fstop": 3.2}),
        ("C17", 1, ("@both_mid", 0.42, -3.45, -0.45), ("@both_mid", 0.0, 0.0, -0.32), 36, {"fstop": 3.5})),
]

COVERS = [
    ("C02", 0.72, 1.0),
    ("C10", 0.25, 1.0),
    ("C06", 0.55, 1.0),
]

FOLEY = [
    rhythm(("C01", 0.15), ("C01", 0.95), "step_road", 0.34, -10),
    sound("C01", "hardest", "breath_out", -8),
    rhythm(("C02", 0.05), ("C02", 0.52), "step_road", 0.46, -9),
    sound("C02", "catch", "gasp", -6),
    sound("C03", "ready", "power_up", -10),
    sound("C03", "seconds", "power_down", -8),
    sound("C04", "fuel", "power_up", -9),
    sound("C04", "fifteen", "ding", -10),
    sound("C05", "oxygen", "whoosh", -9),
    sound("C06", "two", "ding", -11),
    sound("C07", "sugar", "snap", -9),
    sound("C07", "debt", "drip", -10),
    sound("C08", "puffing", "breath_out", -7),
    sound("C09", "unfit", "clothes", -11),
    rhythm(("C10", 0.08), ("C10", 0.55), "step_road", 0.32, -9),
    sound("C10", "sixty", "whoosh", -9),
    sound("C11", "open", "rush", -8),
    rhythm(("C12", 0.05), ("C12", 0.90), "heart", 0.52, -9),
    sound("C12", "ten", "rush", -6),
    sound("C13", "catches", "power_up", -8),
    sound("C13", "easier", "breath_out", -10),
    sound("C14", "click", "ding", -10),
    rhythm(("C15", 0.10), ("C15", 0.95), "step_road", 0.48, -10),
    sound("C16", "pipes", "rush", -9),
    rhythm(("C17", 0.55), ("C17", 0.95), "step_road", 0.42, -10),
]

SOUNDS = {
    "c01": "park",
    "c02": "park",
    "c03_fiber": "body",
    "c04_pc": "body",
    "c04_face": "park",
    "c05_xray": "park",
    "c05_artery": "body",
    "c06_watch": "park",
    "c06_cap": "body",
    "c07_pantry": "body",
    "c08_bench": "riverside",
    "c08_in": "body",
    "c09_lace": "riverside",
    "c10_start": "riverside",
    "c10_thigh": "riverside",
    "c10_faces": "riverside",
    "c11_valve": "body",
    "c12_heart": "body",
    "c13_in": "body",
    "c13_out": "riverside",
    "c14_click": "riverside",
    "c15": "park",
    "c16_xray": "park",
    "c16_in": "body",
    "c17": "park",
}
