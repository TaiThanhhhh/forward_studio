"""Camera angles, covers, foley and ambient sounds for "Why Do Golf Balls Have Dimples?" (golf, D-057)."""
from scripts.films.kit import cam, rhythm, sound

CAMS = [
    # C01: Maya holds dimpled + smooth balls against morning sun · macro skim over cratered dimples
    cam("c01",
        ("C01", 0, (0.03, -1.80, 1.42), ("maya.eyes", 0.0, -0.05, -0.10), 38, {"fstop": 2.8}),
        ("C01", "dimples", (0.02, -1.45, 1.40), ("maya.eyes", 0.0, -0.05, -0.09), 42, {"fstop": 2.8})),
    cam("c01macro",
        ("C01", "dimples", (-0.68, -0.88, 1.66), ("@ball", -0.02, -0.02, 0.04), 46, {"fstop": 4.0}),
        ("C01", 1, (-0.28, -0.78, 1.72), ("@ball", 0.02, 0.0, 0.03), 50, {"fstop": 4.0})),

    # C02: Smooth ball swing · chase behind ball · water-level splash halfway into pond + duck
    cam("c02",
        ("C02", 0, (-2.85, -1.85, 1.38), ("maya.chest", 0.15, 0.10, 0.08), 32, {"fstop": 4.0}),
        ("C02", "fly", (-2.35, -1.25, 1.42), ("maya.chest", 0.25, 0.35, 0.15), 35, {"fstop": 4.0}), soft=20),
    cam("c02",
        ("C02", "fly", ("@ball", -0.20, -0.80, 0.18), ("@ball", 0.0, 0.5, 0.0), 32, {"fstop": 5.6}),
        ("C02", "half", ("@ball", -0.14, -0.66, 0.15), ("@ball", 0.0, 0.5, -0.02), 32, {"fstop": 5.6})),
    cam("c02",
        ("C02", "half", (8.2, 46.5, 1.35), ("@splash", 0.0, 0.0, 0.0), 42, {"fstop": 4.5}),
        ("C02", 1, (7.4, 47.8, 1.12), ("@splash", 0.3, -0.2, -0.05), 44, {"fstop": 4.5}),
        chip=[0.5, 0.18]),

    # C03: 1800s Scottish links — glide to scarred ball · Scot B swings · rising past smooth ball
    cam("c03",
        ("C03", 0, (0.65, 0.78, 0.34), ("@tee_ball", 0.0, 0.0, 0.02), 38, {"fstop": 3.5}),
        ("C03", "old", (0.48, 0.52, 0.28), ("@tee_ball", 0.0, 0.0, 0.02), 42, {"fstop": 3.5})),
    cam("c03",
        ("C03", "old", (-3.1, -2.3, 1.45), ("scot_b.chest", -0.25, 0.0, 0.12), 30, {"fstop": 4.0}),
        ("C03", "farther", (-2.6, -1.75, 1.48), ("scot_b.eyes", -0.20, 0.0, -0.05), 34, {"fstop": 4.0}), soft=20),
    cam("c03",
        ("C03", "farther", ("@scarred", -0.18, -0.70, 0.12), ("@scarred", 0.0, 0.5, 0.0), 32, {"fstop": 5.6}),
        ("C03", 1, ("@scarred", -0.12, -0.56, 0.10), ("@scarred", 0.0, 0.5, 0.0), 32, {"fstop": 5.6})),

    # C04: Scottish workshop — macro hammer tapping ball in cup · slide along dented row to faces
    cam("c04",
        ("C04", 0, (0.20, -0.98, 1.10), ("@cup", -0.03, 0.0, 0.03), 40, {"fstop": 3.2}),
        ("C04", "on", (0.14, -0.88, 1.06), ("@cup", -0.02, 0.0, 0.03), 40, {"fstop": 3.2})),
    cam("c04",
        ("C04", "on", (0.20, -1.72, 1.24), ("smith.eyes", 0.30, -0.04, -0.10), 34, {"fstop": 3.5}),
        ("C04", 1, (0.28, -1.62, 1.28), ("smith.eyes", 0.32, -0.04, -0.08), 36, {"fstop": 3.5}), soft=20),

    # C05: Walt hits dimpled ball · side tracking spinning ball + downwash · low under cushion glow
    cam("c05",
        ("C05", 0, (-2.85, -1.85, 1.42), ("walt.chest", -0.2, 0.1, 0.12), 32, {"fstop": 4.0}),
        ("C05", "backspin", (-2.4, -1.4, 1.48), ("walt.eyes", -0.1, 0.0, -0.04), 36, {"fstop": 4.0}), soft=20),
    cam("c05spin",
        ("C05", "backspin", (-1.48, 0.02, 1.40), ("@lift_ball", 0.0, 0.10, 0.0), 30, {"fstop": 8.0}),
        ("C05", "from", (-1.44, 0.10, 1.36), ("@lift_ball", 0.0, 0.10, 0.0), 30, {"fstop": 8.0})),
    cam("c05spin",
        ("C05", "from", (-1.30, -0.10, 0.98), ("@lift_ball", 0.0, 0.05, -0.03), 30, {"fstop": 8.0}),
        ("C05", 1, (-1.24, 0.12, 0.94), ("@lift_ball", 0.0, 0.05, 0.0), 30, {"fstop": 8.0})),

    # C06: Smooth vs dimpled side-by-side · macro curl over dimple · tee reaction over Maya's arm
    cam("c06spin",
        ("C06", 0, (-1.50, -0.02, 1.36), ("@rig", 0.0, 0.0, 0.0), 27, {"fstop": 8.0}),
        ("C06", "dimples", (-1.44, 0.02, 1.34), ("@rig", 0.0, 0.0, 0.02), 27, {"fstop": 8.0})),
    cam("c06macro",
        ("C06", "dimples", (-0.92, -0.06, 1.70), ("@top", 0.0, -0.02, 0.0), 34, {"fstop": 8.0}),
        ("C06", "give", (-0.86, 0.06, 1.68), ("@top", 0.0, 0.03, 0.0), 35, {"fstop": 8.0})),
    cam("c06full",
        ("C06", "give", (-1.50, 0.02, 1.38), ("@rig", 0.0, 0.0, 0.0), 27, {"fstop": 8.0}),
        ("C06", 1, (-1.44, -0.02, 1.36), ("@rig", 0.0, 0.0, 0.02), 27, {"fstop": 8.0})),

    # C07: Wind tunnel glass glide past Maya · dive into green-lit thin skin of air
    cam("c07",
        ("C07", 0, (3.55, -2.72, 1.60), ("@ball", 0.0, 0.10, 0.02), 40, {"fstop": 5.6}),
        ("C07", "thin", (3.15, -2.32, 1.54), ("@ball", 0.0, 0.10, 0.02), 42, {"fstop": 5.6})),
    cam("c07skin",
        ("C07", "thin", (-1.20, -0.16, 1.68), ("@top", 0.0, 0.02, -0.06), 30, {"fstop": 8.0}),
        ("C07", 1, (-0.84, 0.0, 1.66), ("@top", 0.0, 0.02, 0.0), 34, {"fstop": 8.0})),

    # C08: Between laminar sheets · clean side profile of smooth ball
    cam("c08",
        ("C08", 0, (-0.86, -0.20, 1.68), ("@top", 0.0, -0.06, 0.0), 34, {"fstop": 8.0}),
        ("C08", "slides", (-0.86, 0.02, 1.68), ("@top", 0.0, 0.02, 0.0), 34, {"fstop": 8.0})),
    cam("c08side",
        ("C08", "slides", (-1.50, -0.02, 1.34), ("@ball", 0.0, 0.05, 0.0), 32, {"fstop": 8.0}),
        ("C08", 1, (-1.44, 0.06, 1.34), ("@ball", 0.0, 0.05, 0.0), 32, {"fstop": 8.0})),

    # C09: Riding separation sheet · swinging behind inside wide swirling wake
    cam("c09",
        ("C09", 0, (-1.10, 0.04, 1.52), ("@ball", 0.0, 0.10, 0.13), 38, {"fstop": 8.0}),
        ("C09", "leaves", (-1.10, 0.18, 1.50), ("@ball", 0.0, 0.18, 0.12), 38, {"fstop": 8.0})),
    cam("c09",
        ("C09", "leaves", (-1.42, 0.24, 1.34), ("@ball", 0.0, 0.24, 0.0), 27, {"fstop": 8.0}),
        ("C09", 1, (-1.52, 0.28, 1.34), ("@ball", 0.0, 0.28, 0.0), 25, {"fstop": 8.0})),

    # C10: From inside wake seeing confetti sucked forward · side view of rod flexing & spring stretching
    cam("c10",
        ("C10", 0, (-1.50, 0.20, 1.35), ("@ball", 0.0, 0.20, 0.0), 26, {"fstop": 8.0}),
        ("C10", "drags", (-1.46, 0.16, 1.35), ("@ball", 0.0, 0.18, 0.0), 27, {"fstop": 8.0})),
    cam("c10",
        ("C10", "drags", (-1.24, 0.06, 1.28), ("@ball", 0.0, 0.14, -0.05), 32, {"fstop": 8.0}),
        ("C10", 1, (-1.18, 0.14, 1.28), ("@ball", 0.0, 0.16, -0.05), 32, {"fstop": 8.0})),

    # C11: Macro along cutaway edge · needle tip in dimple beside 3 sheets + Maya squinting
    cam("c11",
        ("C11", 0, (-0.28, -0.92, 1.10), ("@cut", 0.02, 0.0, 0.0), 50, {"fstop": 3.5}),
        ("C11", "hundredth", (0.14, -0.82, 1.06), ("@cut", 0.04, 0.0, 0.02), 54, {"fstop": 3.5})),
    cam("c11",
        ("C11", "hundredth", (0.28, -0.96, 1.18), ("@gauge", -0.02, 0.02, -0.02), 40, {"fstop": 3.5}),
        ("C11", 1, (0.18, -0.88, 1.24), ("maya.eyes", 0.02, 0.0, -0.10), 42, {"fstop": 3.5}),
        chip=[0.5, 0.18]),

    # C12: Low rim-to-rim flight inside tumbling layer · side profile hugging rear
    cam("c12",
        ("C12", 0, (-0.80, -0.14, 1.70), ("@top", 0.0, -0.05, 0.0), 36, {"fstop": 8.0}),
        ("C12", "holds", (-0.80, 0.08, 1.70), ("@top", 0.0, 0.06, -0.01), 36, {"fstop": 8.0})),
    cam("c12side",
        ("C12", "holds", (-1.48, 0.16, 1.34), ("@ball", 0.0, 0.16, 0.0), 28, {"fstop": 8.0}),
        ("C12", 1, (-1.52, 0.22, 1.34), ("@ball", 0.0, 0.22, 0.0), 26, {"fstop": 8.0})),

    # C13 (> 5.2s, 3 shots!): polishing wheel dust · robot club launch · two arcs splitting apart!
    cam("c13bench",
        ("C13", 0, (-0.34, -0.66, 1.16), ("@polish", 0.03, 0.0, 0.01), 40, {"fstop": 8.0}),
        ("C13", "and", (-0.28, -0.56, 1.18), ("@polish", 0.03, 0.0, 0.015), 42, {"fstop": 8.0})),
    cam("c13range",
        ("C13", "and", (3.4, -4.3, 1.45), ("@robot", 0.0, 0.2, -0.05), 30, {"fstop": 4.5}),
        ("C13", "completely", (2.9, -3.8, 1.35), ("@robot", 0.1, 0.6, 0.05), 30, {"fstop": 4.5})),
    cam("c13range",
        ("C13", "completely", (0.9, -5.2, 2.3), ("@mid", 0.0, 0.0, 0.0), 32, {"fstop": 5.6}),
        ("C13", 1, (0.8, -4.2, 2.6), ("@mid", 0.0, 0.0, 0.0), 34, {"fstop": 5.6})),

    # C14 (PAYOFF): Side profile both balls & wakes (strictly inside tunnel wall!) · push to Maya's amazed face!
    cam("c14",
        ("C14", 0, (-1.54, 0.10, 1.34), ("@both", 0.0, 0.14, -0.04), 24, {"fstop": 8.0}),
        ("C14", "drops", (-1.50, 0.16, 1.32), ("@both", 0.0, 0.14, -0.06), 24.5, {"fstop": 8.0}),
        chip=[0.5, 0.16]),
    cam("c14",
        ("C14", "drops", (-1.42, 0.02, 1.32), ("@both", 0.0, 0.02, 0.05), 28, {"fstop": 8.0}),
        ("C14", 1, (-1.34, -0.02, 1.32), ("@both", 0.0, 0.0, 0.05), 28, {"fstop": 8.0}),
        chip=[0.5, 0.12]),

    # C15: Moon 1971 — dust-level behind ball · wide dramatic black sky & astronaut swing
    cam("c15",
        ("C15", 0, (2.1, 2.0, 0.50), ("@astro", 0.25, 0.1, -0.15), 28, {"fstop": 4.5}),
        ("C15", "astronaut", (1.9, 1.7, 0.42), ("@astro", 0.25, 0.1, -0.20), 28, {"fstop": 4.5}),
        chip=[0.5, 0.18]),
    cam("c15",
        ("C15", "astronaut", (-4.4, -3.2, 1.25), ("@astro", 0.4, 1.2, 0.15), 28, {"fstop": 6.3}),
        ("C15", 1, (-3.9, -2.6, 1.38), ("@astro", 0.6, 1.5, 0.20), 30, {"fstop": 6.3})),

    # C16: Twin lunar balls · macro hard black dimple shadows · Maya breathes on ball on Earth
    cam("c16moon",
        ("C16", 0, ("@pair", -1.45, -0.35, 0.18), ("@pair", 0.0, 0.05, 0.0), 40, {"fstop": 5.6}),
        ("C16", "dimples", ("@pair", -1.15, -0.22, 0.14), ("@pair", 0.0, 0.05, 0.0), 42, {"fstop": 5.6})),
    cam("c16moon",
        ("C16", "dimples", ("@dimp", -0.38, -0.26, 0.08), ("@dimp", 0.0, 0.0, 0.0), 54, {"fstop": 4.5}),
        ("C16", "nothing", ("@dimp", -0.32, -0.18, 0.06), ("@dimp", 0.0, 0.0, 0.0), 58, {"fstop": 4.5})),
    cam("c16earth",
        ("C16", "nothing", (0.22, -1.32, 1.48), ("maya.eyes", -0.08, -0.14, -0.05), 40, {"fstop": 2.8}),
        ("C16", 1, (0.16, -1.16, 1.47), ("maya.eyes", -0.08, -0.14, -0.04), 42, {"fstop": 2.8}), soft=20),

    # C17: Airliner window — focus pull ball -> wing · outside flight along tiny VG fins & corkscrew wisps
    cam("c17",
        ("C17", 0, ("@ball", -0.38, -0.46, 0.12), ("@ball", 0.0, 0.0, 0.0), 32, {"fstop": 2.8, "focus": ("@ball", 0, 0, 0)}),
        ("C17", "tiny", ("@ball", -0.30, -0.36, 0.09), ("@ball", 0.02, 0.02, 0.0), 32, {"fstop": 4.0, "focus": ("@ball", 0, 0, 0)})),
    cam("c17",
        ("C17", "tiny", (2.55, 0.02, 1.50), ("@fins", 0.0, 0.0, -0.05), 32, {"fstop": 4.5}),
        ("C17", 1, (3.30, 0.26, 1.46), ("@fins", 0.7, 0.0, -0.06), 34, {"fstop": 4.5})),

    # C18: Evening ballpark — tracking pitch · macro at seam height as air trips over red stitches
    cam("c18",
        ("C18", 0, ("@bb", -0.52, 1.55, 0.10), ("@bb", -0.10, 0.0, 0.04), 32, {"fstop": 4.0}),
        ("C18", "stitches", ("@bb", -0.44, 1.15, 0.08), ("@bb", -0.10, 0.0, 0.03), 33, {"fstop": 4.0})),
    cam("c18",
        ("C18", "stitches", ("@bb", -0.44, -0.18, 0.09), ("@bb", 0.0, 0.0, 0.01), 46, {"fstop": 3.5}),
        ("C18", 1, ("@bb", -0.40, -0.06, 0.08), ("@bb", 0.0, 0.0, 0.01), 48, {"fstop": 3.5})),

    # C19: Macro on thumb over red seam · glide up to smiling Maya & wide-eyed kid
    cam("c19",
        ("C19", 0, (0.04, 3.42, 1.15), ("@bb", 0.0, 0.0, 0.01), 56, {"fstop": 2.8}),
        ("C19", "feel", (-0.02, 3.48, 1.13), ("@bb", 0.0, 0.0, 0.01), 58, {"fstop": 2.8})),
    cam("c19",
        ("C19", "feel", (0.14, 2.55, 1.28), ("@both", 0.0, 0.0, -0.02), 38, {"fstop": 2.8}),
        ("C19", 1, (0.20, 2.38, 1.32), ("@both", 0.04, 0.0, 0.02), 40, {"fstop": 2.8})),

    # C20 (> 5.2s, 4 shots!): pocket smooth · macro club launch · chase over pond onto green · loop matching C01!
    cam("c20",
        ("C20", 0, (-1.85, -1.55, 1.44), ("maya.chest", 0.15, 0.05, 0.14), 38, {"fstop": 3.5}),
        ("C20", "those", (-1.55, -1.25, 1.46), ("maya.eyes", 0.05, 0.0, -0.04), 42, {"fstop": 3.5}), soft=20),
    cam("c20",
        ("C20", "those", (1.95, -4.70, 1.35), ("@shot", -0.45, 0.0, 0.85), 29, {"fstop": 4.0}),
        ("C20", "twice", (1.75, -4.25, 1.42), ("@shot", -1.15, 0.0, 0.85), 29, {"fstop": 4.0})),
    cam("c20",
        ("C20", "twice", ("@ball", -0.20, -0.80, 0.20), ("@ball", 0.0, 0.8, -0.03), 32, {"fstop": 5.6}),
        ("C20", "as", ("@ball", -0.14, -0.62, 0.15), ("@ball", 0.0, 0.8, -0.03), 32, {"fstop": 5.6})),
    cam("c20loop",
        ("C20", "as", (0.04, -1.78, 1.42), ("maya.eyes", 0.0, -0.05, -0.10), 38, {"fstop": 2.8}),
        ("C20", 1, (0.03, -1.80, 1.42), ("maya.eyes", 0.0, -0.05, -0.10), 38, {"fstop": 2.8})),
]

COVERS = [
    ("C14", 0.35, 1.0),   # Side-by-side wakes + spring payoff
    ("C01", 0.72, 1.0),   # Giant sunlit cratered golf dimples macro
    ("C02", 0.85, 1.0),   # Smooth ball splashing halfway into pond
]

FOLEY = [
    sound("C01", "dimples", "whoosh", -14),
    sound("C02", "ball", "golf_hit", -6),
    sound("C02", "fly", "whoosh", -12),
    sound("C02", "half", "drip", -5),
    sound("C03", "old", "golf_hit", -8),
    sound("C03", "farther", "whoosh", -12),
    rhythm(("C04", 0), ("C04", 1), "clank", 17 / 30, -13),
    sound("C05", "lift", "golf_hit", -8),
    sound("C05", "backspin", "rush", -13),
    sound("C06", "dimples", "whoosh", -14),
    sound("C07", "hides", "power_down", -12),
    sound("C07", "skin", "power_up", -10),
    sound("C08", "slides", "rush", -16),
    sound("C09", "breaks", "whoosh", -10),
    sound("C09", "wake", "rush", -11),
    sound("C10", "drags", "squeeze", -11),
    sound("C11", "hundredth", "ding", -14),
    sound("C12", "tumble", "whoosh", -11),
    sound("C13", "thousandth", "rush", -15),
    sound("C13", "ball", "golf_hit", -7),
    sound("C13", "differently", "whoosh", -11),
    sound("C14", "shrinks", "power_down", -10),
    sound("C14", "drops", "snap", -9),
    sound("C14", "half", "gasp", -13),
    sound("C15", "golfed", "golf_hit", -11),
    sound("C16", "nothing", "breath_out", -10),
    sound("C17", "planes", "rush", -14),
    sound("C17", "fins", "whoosh", -13),
    sound("C18", "baseballs", "whoosh", -10),
    sound("C18", "stitches", "snap", -11),
    sound("C19", "feel", "clothes", -14),
    sound("C20", "dents", "golf_hit", -6),
    sound("C20", "twice", "whoosh", -11),
]

SOUNDS = {
    "c01": "golf",
    "c01macro": "golf",
    "c02": "golf",
    "c03": "golf",
    "c04": "home",
    "c05": "golf",
    "c06macro": "tunnel",
    "c07": "tunnel",
    "c08": "tunnel",
    "c09": "tunnel",
    "c10": "tunnel",
    "c11": "sportlab",
    "c12": "tunnel",
    "c13bench": "sportlab",
    "c13range": "golf",
    "c14": "tunnel",
    "c05spin": "tunnel",
    "c06spin": "tunnel",
    "c06full": "tunnel",
    "c07skin": "tunnel",
    "c08side": "tunnel",
    "c12side": "tunnel",
    "c14maya": "tunnel",
    "c15": "moon",
    "c16moon": "moon",
    "c16earth": "golf",
    "c17": "tunnel",
    "c18": "stadium",
    "c19": "stadium",
    "c20": "golf",
    "c20loop": "golf",
}
