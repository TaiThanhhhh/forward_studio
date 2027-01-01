"""Phim "Why Is the First Mile the Hardest?" (D-057) — bảng sân khấu."""
import mile_inside
from mile_river import c08_bench, c09_lace, c10_faces, c10_start, c10_thigh, c13_out, c14_click
from mile_street import c01, c02, c04_face, c05_xray, c06_watch, c15, c16_xray, c17

STAGES = {
    "c01": c01,
    "c02": c02,
    "c04_face": c04_face,
    "c05_xray": c05_xray,
    "c06_watch": c06_watch,
    "c08_bench": c08_bench,
    "c09_lace": c09_lace,
    "c10_start": c10_start,
    "c10_thigh": c10_thigh,
    "c10_faces": c10_faces,
    "c13_out": c13_out,
    "c14_click": c14_click,
    "c15": c15,
    "c16_xray": c16_xray,
    "c17": c17,
} | mile_inside.STAGES
