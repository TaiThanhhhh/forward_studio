"""Sân khấu của phim `mosquito` ("Why Do Mosquito Bites Itch? You're the Mosquito") — phim đầu của loạt "Hành tinh Bạn"."""
from mosquito_skin import bug_drink, bug_off, fly, gone, hill, land, mouth, saw, takeoff
from mosquito_under import cells, hunt, pool, stream
from mosquito_yard import approach, heat, reveal, scratch, slap

STAGES = {f.__name__: f for f in (fly, reveal, approach, land, heat, mouth, saw, hunt, stream, bug_drink, takeoff, bug_off, slap, gone, pool, cells, hill, scratch)}
