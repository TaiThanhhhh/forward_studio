"""Sân khấu của phim `veins` (Why Do Your Veins Pop Out?): phòng tập `veins_gym`, phòng thí nghiệm và Harvey `veins_lab`, cận cẳng tay và trong cơ thể `veins_inside`."""
import veins_inside
from veins_gym import c01_gym, c03_rest, c04_face, c10_faces, c15_rest, c16_normal
from veins_lab import c02_lab80, c02_pen, c07_squat, c07_tubes, c08_mri, c12_harvey

STAGES = {f.__name__: f for f in (c01_gym, c03_rest, c04_face, c10_faces, c15_rest, c16_normal, c02_lab80, c02_pen, c07_squat, c07_tubes, c08_mri, c12_harvey)} | veins_inside.STAGES
