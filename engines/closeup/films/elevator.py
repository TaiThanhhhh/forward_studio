"""D-057 — film `elevator`: "What If You Jump in a Falling Elevator?" (82.2s, 21 shots, 42 cameras).

Modules:
  elevator_kit.py      shared cast, timing, props, sparks, air ribbons, moving shaft walls
  elevator_car.py      office elevator scenes (C01, C03, C04, C05, C14, C20, C21)
  elevator_shaft.py    concrete shaft, mid-air jump, modern wedge brake (C02, C15, C19)
  elevator_nasa.py     NASA drop tower, foam beads, two-egg bench test (C06, C07, C08, C09)
  elevator_history.py  Empire State 1945 & Crystal Palace 1854 Otis hoist (C10-C13, C16-C18)
"""
from elevator_car import car_alarm, car_coffee, car_crouch, car_end, car_float, car_hook, car_jump
from elevator_history import (
    esb_car,
    esb_cushion,
    esb_rescue,
    esb_rope,
    esb_shaft,
    ny_1945,
    ny_plane,
    otis_catch,
    otis_cut,
    palace_1854,
)
from elevator_nasa import nasa_beads, nasa_drop, nasa_eggs, nasa_fall
from elevator_shaft import shaft_brake, shaft_fall, shaft_midair, shaft_pit

STAGES = {
    fn.__name__: fn
    for fn in (
        car_hook,
        shaft_fall,
        car_crouch,
        car_float,
        car_coffee,
        nasa_drop,
        nasa_fall,
        nasa_beads,
        nasa_eggs,
        ny_1945,
        ny_plane,
        esb_car,
        esb_rope,
        esb_shaft,
        esb_rescue,
        esb_cushion,
        car_jump,
        shaft_midair,
        shaft_pit,
        palace_1854,
        otis_cut,
        otis_catch,
        shaft_brake,
        car_alarm,
        car_end,
    )
}
