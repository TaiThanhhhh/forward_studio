"""Phim `penguin` ("Why Should You Walk Like a Penguin on Ice?"): bảng sân khấu."""
import penguin_colony
import penguin_floor
import penguin_street

STAGES = {**penguin_street.STAGES, **penguin_floor.STAGES, **penguin_colony.STAGES}
