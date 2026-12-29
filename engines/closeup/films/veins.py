"""Stage registry for film `veins` ("Why Do Your Veins Pop Out When You Work Out?")."""
from veins_gym import c01_gym, c01_macro, c03_rest, c04_face, c10_faces, c10_wipe, c14_macro, c15_rest, c16_normal, c17_loop
from veins_inside import c02_artery, c03_artery, c04_crush, c05_capillary, c06_leak, c09_compare, c11_valve, c13_layers, c14_shove, c15_return
from veins_lab import c02_lab80, c02_pen, c07_squat, c07_tubes, c08_mri, c08_slice, c12_harvey

STAGES = {
    "c01_macro": c01_macro,
    "c01_gym": c01_gym,
    "c02_lab80": c02_lab80,
    "c02_artery": c02_artery,
    "c02_pen": c02_pen,
    "c03_rest": c03_rest,
    "c03_artery": c03_artery,
    "c04_crush": c04_crush,
    "c04_face": c04_face,
    "c05_capillary": c05_capillary,
    "c06_leak": c06_leak,
    "c07_squat": c07_squat,
    "c07_tubes": c07_tubes,
    "c08_mri": c08_mri,
    "c08_slice": c08_slice,
    "c09_compare": c09_compare,
    "c10_wipe": c10_wipe,
    "c10_faces": c10_faces,
    "c11_valve": c11_valve,
    "c12_harvey": c12_harvey,
    "c13_layers": c13_layers,
    "c14_shove": c14_shove,
    "c14_macro": c14_macro,
    "c15_rest": c15_rest,
    "c15_return": c15_return,
    "c16_normal": c16_normal,
    "c17_loop": c17_loop,
}
