"""Entry point for Blender 3D film "Why Do Golf Balls Have Dimples?" (golf, D-057)."""
from golf_lab import c11, c13bench, c13range
from golf_links import c03, c04
from golf_outro import c15, c16earth, c16moon, c17, c18, c19
from golf_play import c01, c01macro, c02, c05, c20, c20loop
from golf_tunnel import c05spin, c06full, c06macro, c06spin, c07, c07skin, c08, c08side, c09, c10, c12, c12side, c14, c14maya

STAGES = {
    "c01": c01,
    "c01macro": c01macro,
    "c02": c02,
    "c03": c03,
    "c04": c04,
    "c05": c05,
    "c05spin": c05spin,
    "c06spin": c06spin,
    "c06full": c06full,
    "c06macro": c06macro,
    "c07": c07,
    "c07skin": c07skin,
    "c08": c08,
    "c08side": c08side,
    "c09": c09,
    "c10": c10,
    "c11": c11,
    "c12": c12,
    "c12side": c12side,
    "c13bench": c13bench,
    "c13range": c13range,
    "c14": c14,
    "c14maya": c14maya,
    "c15": c15,
    "c16moon": c16moon,
    "c16earth": c16earth,
    "c17": c17,
    "c18": c18,
    "c19": c19,
    "c20": c20,
    "c20loop": c20loop,
}
