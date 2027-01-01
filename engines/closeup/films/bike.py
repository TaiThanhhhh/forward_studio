"""Phim "How Do Bikes Stay Up Without a Rider?" (D-057)."""
from bike_hall import (
    garage_wheel,
    hall_cancel,
    hall_front,
    hall_locked,
    hall_models,
    hall_still,
    town_counter,
)
from bike_park import (
    park_broom,
    park_hook,
    park_lean,
    park_loop,
    park_push,
    park_ride,
    park_slow,
    park_tilt,
    park_under,
)

STAGES = {
    "park_hook": park_hook,
    "park_push": park_push,
    "park_slow": park_slow,
    "hall_models": hall_models,
    "garage_wheel": garage_wheel,
    "hall_cancel": hall_cancel,
    "hall_still": hall_still,
    "hall_locked": hall_locked,
    "park_tilt": park_tilt,
    "park_lean": park_lean,
    "hall_front": hall_front,
    "park_under": park_under,
    "park_broom": park_broom,
    "town_counter": town_counter,
    "park_ride": park_ride,
    "park_loop": park_loop,
}
