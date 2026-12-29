"""Phim "Why Is Running on a Treadmill Easier?" (treadmill, D-057) — bảng sân khấu."""
from treadmill_gym import c01_gym, c02_belt, c04_window, c09_still, c10_compare, c11_sweat, c13_tilt, c14_loop
from treadmill_lab import c06_tunnel, c12_heat
from treadmill_out import c03_road, c05_wind, c07_draft, c08_pacers

STAGES = {
    "c01_gym": c01_gym,
    "c02_belt": c02_belt,
    "c03_road": c03_road,
    "c04_window": c04_window,
    "c05_wind": c05_wind,
    "c06_tunnel": c06_tunnel,
    "c07_draft": c07_draft,
    "c08_pacers": c08_pacers,
    "c09_still": c09_still,
    "c10_compare": c10_compare,
    "c11_sweat": c11_sweat,
    "c12_heat": c12_heat,
    "c13_tilt": c13_tilt,
    "c14_loop": c14_loop,
}
