"""Phim "Why Do Muscles Cramp? It May Not Be Sweat" (D-057) — bảng sân khấu."""
import cramp_inside
from cramp_lab import c07, c08feet, c13
from cramp_street import c01, c02, c12, c15, c16pour, c16run
from cramp_world import c03, c04, c05, c06

STAGES = {
    "c01": c01,
    "c02": c02,
    "c03": c03,
    "c04": c04,
    "c05": c05,
    "c06": c06,
    "c07": c07,
    "c08feet": c08feet,
    "c12": c12,
    "c13": c13,
    "c15": c15,
    "c16pour": c16pour,
    "c16run": c16run,
    **cramp_inside.STAGES,
}
