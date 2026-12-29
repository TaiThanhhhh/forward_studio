"""Phim "Why Do We Swing Our Arms When We Walk?" (arms, D-057).

Điểm nối STAGES từ ba cụm sân khấu: phố (`arms_street`), nhà & công viên (`arms_home`), phòng thí nghiệm (`arms_lab`)."""
from arms_home import baby_hall, baby_home, park_headrun, park_loop
from arms_lab import lab_cost26, lab_still, lab_wrong, passive_ramp, shoulder_free
from arms_street import cancel_twist, foot_fight, hip_twist, street_cross, street_evening, street_open, under_glass

STAGES = {
    "street_open": street_open,
    "baby_home": baby_home,
    "baby_hall": baby_hall,
    "lab_still": lab_still,
    "lab_wrong": lab_wrong,
    "lab_cost26": lab_cost26,
    "park_headrun": park_headrun,
    "street_cross": street_cross,
    "hip_twist": hip_twist,
    "foot_fight": foot_fight,
    "under_glass": under_glass,
    "cancel_twist": cancel_twist,
    "shoulder_free": shoulder_free,
    "passive_ramp": passive_ramp,
    "street_evening": street_evening,
    "park_loop": park_loop,
}
