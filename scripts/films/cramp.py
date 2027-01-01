"""Góc máy của phim "Why Do Muscles Cramp? It May Not Be Sweat" (D-057).

Sân khấu và chuyển động nằm ở engines/closeup/films/cramp*.py.
"""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01 (0–61f): low tracking on calves, right calf knots on "cramp" -> tight face & leg grab
    cam("c01",
        ("C01", 0, ("@run", 1.55, -2.35, 0.62), ("@run", 0.0, 0.0, 0.80), 30, {"fstop": 5.6}),
        ("C01", "cramp", ("@run", 1.15, -1.75, 0.50), ("@run", -0.05, 0.0, 0.52), 33, {"fstop": 5.6})),
    cam("c01",
        ("C01", "cramp", ("@run", 1.00, -1.62, 0.52), ("@run", -0.03, -0.12, 0.68), 29, {"fstop": 5.6}),
        ("C01", 1, ("@run", 0.84, -1.42, 0.50), ("@run", -0.04, -0.12, 0.66), 30, {"fstop": 5.6})),

    # C02 (61–137f): sweat drop macro on brow -> three helpful hands offering cup, banana, salt
    cam("c02",
        ("C02", 0, (0.22, -0.88, 1.62), ("hero.eyes", 0.0, -0.02, 0.02), 56, {"fstop": 2.8}),
        ("C02", "and", (0.18, -0.76, 1.60), ("hero.eyes", 0.0, -0.02, 0.02), 60, {"fstop": 2.8})),
    cam("c02",
        ("C02", "and", (0.18, -1.92, 1.48), ("hero.chest", 0.0, -0.08, 0.04), 28, {"fstop": 3.5}),
        ("C02", 1, (0.12, -1.72, 1.44), ("hero.chest", 0.0, -0.08, 0.04), 30, {"fstop": 3.5})),

    # C03 (137–294f, 5.23s, chip 1920s MINES): tunnel backs -> salt macro into tin cup -> straightens & shovel
    cam("c03",
        ("C03", 0, (0.75, 2.55, 1.18), ("@miner_chest", 0.0, 0.0, -0.10), 30, {"fstop": 4.0}),
        ("C03", "salty", (0.55, 2.15, 1.10), ("@miner_chest", 0.0, 0.0, -0.06), 32, {"fstop": 4.0}),
        chip=[0.5, 0.16]),
    cam("c03",
        ("C03", "salty", ("@tincup", 0.24, -0.46, 0.14), ("@tincup", 0.0, 0.0, 0.11), 50, {"fstop": 2.8}),
        ("C03", "cut", ("@tincup", 0.18, -0.38, 0.12), ("@tincup", 0.0, 0.0, 0.09), 52, {"fstop": 2.8})),
    cam("c03",
        ("C03", "cut", (-0.85, 2.60, 1.28), ("@miner_chest", 0.0, 0.0, 0.04), 32, {"fstop": 4.0}),
        ("C03", 1, (-0.72, 2.30, 1.32), ("@miner_chest", 0.0, 0.0, 0.06), 34, {"fstop": 4.0})),

    # C04 (294–414f, chip 210 RACERS): beach weighing & blood tubes -> wide crane over surf runners
    cam("c04",
        ("C04", 0, (0.68, -2.10, 1.26), ("@table4", 0.0, 0.0, 0.16), 34, {"fstop": 3.5}),
        ("C04", "two", (0.48, -1.78, 1.20), ("@table4", -0.08, 0.0, 0.15), 36, {"fstop": 3.5}),
        chip=[0.5, 0.16]),
    cam("c04",
        ("C04", "two", (-4.8, -5.2, 2.8), (0.0, 6.5, 0.6), 26, {"fstop": 5.6}),
        ("C04", 1, (-2.6, -4.0, 5.4), (0.5, 9.5, 0.5), 28, {"fstop": 5.6})),

    # C05 (414–552f): symmetric two finishers & scales -> macro blood tubes against sun
    cam("c05",
        ("C05", 0, (0.0, -3.55, 1.28), (0.0, 0.0, 0.92), 30, {"fstop": 4.0}),
        ("C05", "or", (0.0, -3.15, 1.24), (0.0, 0.0, 0.88), 32, {"fstop": 4.0})),
    cam("c05",
        ("C05", "or", ("@tubes5", 0.0, -0.82, 0.04), ("@tubes5", 0.0, 0.0, 0.03), 38, {"fstop": 2.8}),
        ("C05", 1, ("@tubes5", 0.0, -0.74, 0.04), ("@tubes5", 0.0, 0.0, 0.03), 40, {"fstop": 2.8})),

    # C06 (552–617f): hard side tracking along beach promenade leaving slower runners behind
    cam("c06",
        ("C06", 0, ("@fast6", 2.35, -1.55, 0.82), ("@fast_eyes", -0.05, -0.10, -0.35), 32, {"fstop": 3.5}),
        ("C06", 1, ("@fast6", 2.15, -1.25, 0.78), ("@fast_eyes", -0.05, -0.10, -0.30), 34, {"fstop": 3.5})),

    # C07 (617–705f): lab bed + gloved hand turning dial -> macro curling bare toe & glowing nerve
    cam("c07",
        ("C07", 0, (-1.58, -2.02, 1.38), ("@bed7", -0.14, -0.08, 0.18), 28, {"fstop": 3.5}),
        ("C07", "the", (-1.30, -1.72, 1.32), ("@bed7", -0.18, -0.12, 0.18), 30, {"fstop": 3.5})),
    cam("c07",
        ("C07", "the", ("@foot7", 0.42, -0.62, 0.16), ("@foot7", 0.0, 0.12, 0.04), 48, {"fstop": 2.8}),
        ("C07", 1, ("@foot7", 0.34, -0.48, 0.14), ("@foot7", 0.0, 0.10, 0.03), 50, {"fstop": 2.8})),

    # C08 (705–898f, 6.43s, chip 3 S VS 56 S): nerve blue gate -> two feet + stopwatch -> stopwatch close & surprised head
    cam("c08gate",
        ("C08", 0, (-0.35, -2.30, -0.45), (0.05, 0.0, -0.10), 34, {"fstop": 5.6}),
        ("C08", "lab", (-0.12, -1.75, 0.05), (0.06, -0.05, 0.02), 36, {"fstop": 5.6})),
    cam("c08feet",
        ("C08", "lab", (0.10, -1.72, 1.36), ("@foot8", 0.10, 0.06, -0.02), 40, {"fstop": 4.0}),
        ("C08", "not", (0.04, -1.42, 1.18), ("@foot8", 0.08, 0.04, -0.02), 44, {"fstop": 4.0}),
        chip=[0.5, 0.14]),
    cam("c08feet",
        ("C08", "not", (1.02, -1.70, 1.30), ("@foot8b", 0.10, 0.06, -0.02), 40, {"fstop": 4.0}),
        ("C08", 1, (0.92, -1.40, 1.12), ("@foot8b", 0.08, 0.04, -0.02), 44, {"fstop": 4.0})),
    # C09 (898–1022f): ride up nerve to glowing star neuron -> follow pulse down to sliding fibers
    cam("c09cord",
        ("C09", 0, (0.06, -0.62, 0.98), (0.0, -0.05, 0.0), 32, {"fstop": 5.6}),
        ("C09", "cells", (0.03, -0.24, 0.44), (0.0, 0.0, 0.0), 40, {"fstop": 5.6})),
    cam("c09cell",
        ("C09", "cells", (-0.45, -1.60, 0.25), (0.0, 0.0, 0.02), 34, {"fstop": 5.6}),
        ("C09", "muscle", (-0.10, -1.75, -0.35), (0.0, 0.0, -0.22), 32, {"fstop": 5.6})),
    cam("c09fibre",
        ("C09", "muscle", (-0.40, -1.90, 0.60), (0.0, -0.10, 0.05), 36, {"fstop": 5.6}),
        ("C09", 1, (0.20, -2.15, 0.30), (0.0, 0.0, 0.0), 34, {"fstop": 5.6})),

    # C10 (1022–1177f): coil spindle red sparks -> tendon blue twigs -> neuron calm red/blue
    cam("c10spindle",
        ("C10", 0, (-0.35, -1.75, 0.35), (0.02, 0.0, 0.05), 32, {"fstop": 5.6}),
        ("C10", "and", (0.05, -1.05, 0.10), (0.03, 0.0, 0.04), 36, {"fstop": 5.6})),
    cam("c10tendon",
        ("C10", "and", (0.40, -1.90, 0.55), (0.02, 0.0, 0.15), 32, {"fstop": 5.6}),
        ("C10", "say", (0.10, -1.20, 0.05), (0.04, 0.0, 0.02), 36, {"fstop": 5.6, "nth": 2})),
    cam("c10cell",
        ("C10", "say", (0.30, -1.95, 0.20), (0.0, 0.0, 0.02), 32, {"fstop": 5.6, "nth": 2}),
        ("C10", 1, (0.05, -1.55, 0.12), (0.0, 0.0, 0.0), 32, {"fstop": 5.6})),

    # C11 (1177–1326f): trembling tired fibers -> screaming red coil -> red-flooded shaking neuron
    cam("c11fibres",
        ("C11", 0, (-0.45, -1.70, 0.45), (0.0, 0.1, 0.0), 32, {"fstop": 5.6}),
        ("C11", "go", (0.05, -1.45, 0.10), (0.0, 0.1, 0.0), 34, {"fstop": 5.6})),
    cam("c11spindle",
        ("C11", "go", (0.45, -1.35, -0.15), (0.03, 0.0, 0.05), 34, {"fstop": 5.6}),
        ("C11", "stop", (0.10, -0.90, 0.10), (0.03, 0.0, 0.06), 36, {"fstop": 5.6})),
    cam("c11cell",
        ("C11", "stop", (0.35, -1.85, 0.15), (0.0, 0.0, 0.02), 32, {"fstop": 5.6}),
        ("C11", 1, (-0.10, -1.30, 0.08), (0.0, 0.0, 0.0), 32, {"fstop": 5.6})),

    # C12 (1326–1449f): close xray calf knot + thumbs -> Marcus pleading face + banana runner passing
    cam("c12",
        ("C12", 0, (0.76, -1.16, 0.44), ("hero.calfR", 0.0, 0.0, 0.0), 44, {"fstop": 3.0}),
        ("C12", "can't", (0.62, -0.96, 0.42), ("hero.calfR", 0.0, 0.0, -0.02), 48, {"fstop": 3.0})),
    cam("c12",
        ("C12", "can't", (0.55, -1.55, 0.72), ("@eyes", 0.08, 0.0, 0.04), 34, {"fstop": 2.8}),
        ("C12", 1, (0.48, -1.38, 0.74), ("@eyes", 0.10, 0.0, 0.04), 36, {"fstop": 2.8})),

    # C13 (1449–1571f): sour pickle juice face & jar -> two feet side by side (one open, one curled)
    cam("c13",
        ("C13", 0, (0.30, -0.62, 1.52), ("hero.eyes", -0.10, -0.05, -0.02), 30, {"fstop": 2.8}),
        ("C13", "faster", (0.22, -0.48, 1.50), ("hero.eyes", -0.10, -0.05, 0.0), 33, {"fstop": 2.8})),
    cam("c13",
        ("C13", "faster", (0.0, -2.62, 1.32), ("@feet13", 0.0, 0.0, 0.08), 30, {"fstop": 4.0}),
        ("C13", 1, (0.0, -2.36, 1.28), ("@feet13", 0.0, 0.0, 0.08), 32, {"fstop": 4.0})),

    # C14 (1571–1704f): inside vein RBCs + unchanged salt crystals -> throat cutaway blue calming spine
    cam("c14vein",
        ("C14", 0, (0.16, -1.75, 0.10), (0.05, 0.6, 0.0), 26, {"fstop": 5.6}),
        ("C14", "so", (0.05, -1.15, 0.02), (0.05, 1.2, 0.0), 27, {"fstop": 5.6})),
    cam("c14throat",
        ("C14", "so", (1.00, -0.42, 1.52), (0.0, 0.0, 1.47), 44, {"fstop": 5.6}),
        ("C14", "calmed", (0.72, -0.30, 1.52), (0.0, 0.01, 1.49), 48, {"fstop": 5.6})),
    cam("c14calm",
        ("C14", "calmed", (0.30, -1.45, 0.15), (0.0, 0.0, 0.02), 32, {"fstop": 5.6}),
        ("C14", 1, (0.05, -1.85, 0.05), (0.0, 0.0, 0.0), 32, {"fstop": 5.6})),

    # C15 (1704–1844f): low side stretch toes -> close xray Achilles blue -> relieved face
    cam("c15",
        ("C15", 0, (1.86, -1.08, 0.56), ("hero.ankleR", -0.10, -0.05, 0.08), 32, {"fstop": 3.5}),
        ("C15", "tendon", (1.62, -0.92, 0.50), ("hero.ankleR", -0.06, -0.04, 0.06), 34, {"fstop": 3.5})),
    cam("c15",
        ("C15", "tendon", (0.72, -0.68, 0.28), ("hero.ankleR", 0.0, 0.0, 0.12), 48, {"fstop": 2.8}),
        ("C15", "stop", (0.62, -0.58, 0.30), ("hero.calfR", 0.0, 0.0, -0.02), 50, {"fstop": 2.8})),
    cam("c15",
        ("C15", "stop", (0.48, -1.26, 1.12), ("@eyes", 0.0, 0.0, -0.04), 40, {"fstop": 2.8}),
        ("C15", 1, (0.42, -1.12, 1.14), ("@eyes", 0.0, 0.0, -0.02), 42, {"fstop": 2.8})),

    # C16 (1844–1935f): pouring cup over head laughing -> jogging to finish arch, drop to calf loop
    cam("c16pour",
        ("C16", 0, (0.46, -1.35, 1.62), ("@eyes", 0.0, 0.0, -0.02), 36, {"fstop": 2.8}),
        ("C16", "it's", (0.40, -1.22, 1.60), ("@eyes", 0.0, 0.0, -0.02), 38, {"fstop": 2.8})),
    cam("c16run",
        ("C16", "it's", (1.35, -2.05, 1.24), ("@chest", 0.0, 0.0, -0.10), 32, {"fstop": 3.5}),
        ("C16", "go", (1.22, -1.85, 0.62), ("@calf", 0.0, 0.0, 0.02), 38, {"fstop": 3.5}),
        ("C16", 1, (1.15, -1.75, 0.42), ("@calf", 0.0, 0.0, 0.0), 40, {"fstop": 3.5})),
]

COVERS = [("C05", 0.45, 1.0), ("C12", 0.25, 1.0), ("C13", 0.40, 1.0)]

FOLEY = [
    rhythm(("C01", 0), ("C01", "cramp"), "step_road", 0.34, -14),
    sound("C01", "cramp", "snap", -10),
    sound("C01", "cramp", "gasp", -12),
    sound("C02", "sweat", "drip", -16),
    sound("C02", "salt", "clothes", -14),
    sound("C03", "salty", "drip", -13),
    sound("C03", "cut", "clank", -16),
    sound("C03", "miners", "breath_out", -14),
    rhythm(("C04", "two"), ("C04", 1), "step_wet", 0.40, -16),
    sound("C04", "scientists", "clank", -18),
    sound("C05", "dehydrated", "ding", -18),
    sound("C05", "salt", "drip", -18),
    rhythm(("C06", 0), ("C06", 1), "step_road", 0.30, -12),
    sound("C06", "faster", "whoosh", -14),
    sound("C07", "tested", "clank", -15),
    sound("C07", "nerve", "power_up", -12),
    sound("C08", "blocked", "power_down", -10),
    sound("C08", "three", "ding", -16),
    sound("C08", "fifty-six", "gasp", -16),
    sound("C09", "spine", "whoosh", -12),
    sound("C09", "tell", "power_up", -11),
    sound("C09", "squeeze", "squeeze", -9),
    sound("C10", "go", "snap", -13),
    sound("C10", "stop", "power_down", -14),
    sound("C11", "tires", "squeeze", -14),
    sound("C11", "louder", "heart", -9),
    sound("C11", "weaker", "power_down", -14),
    sound("C12", "locks", "squeeze", -8),
    sound("C12", "locks", "gasp", -12),
    sound("C12", "relax", "breath_out", -14),
    sound("C13", "pickle", "drip", -14),
    sound("C13", "juice", "gasp", -13),
    sound("C13", "faster", "ding", -16),
    sound("C14", "blood", "heart", -14),
    sound("C14", "calmed", "power_down", -11),
    sound("C15", "stretch", "clothes", -14),
    sound("C15", "stop", "breath_out", -11),
    sound("C16", "thirsty", "drip", -11),
    sound("C16", "stuck", "cheer", -18),
    rhythm(("C16", "stuck"), ("C16", 1), "step_road", 0.34, -14),
]

SOUNDS = {
    "c01": "stadium",
    "c02": "stadium",
    "c03": "tunnel",
    "c04": "park",
    "c05": "park",
    "c06": "park",
    "c07": "sportlab",
    "c08gate": "body",
    "c08feet": "sportlab",
    "c09cord": "body",
    "c09cell": "body",
    "c09fibre": "body",
    "c10spindle": "body",
    "c10tendon": "body",
    "c10cell": "body",
    "c11fibres": "body",
    "c11spindle": "body",
    "c11cell": "body",
    "c12": "stadium",
    "c13": "sportlab",
    "c14vein": "body",
    "c14throat": "body",
    "c14calm": "body",
    "c15": "stadium",
    "c16pour": "stadium",
    "c16run": "stadium",
}
