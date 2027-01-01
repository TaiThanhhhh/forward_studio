"""Phim `coaster` ("Why Does Your Stomach Drop on a Roller Coaster?"): danh sách sân khấu."""
from coaster_belly import STAGES as BELLY
from coaster_ear import STAGES as EAR
from coaster_ride import STAGES as RIDE
from coaster_rooms import STAGES as ROOMS

STAGES = {**RIDE, **BELLY, **EAR, **ROOMS}
