"""Phim "Why Does Your Phone Shut Off in the Cold?" (D-057).

Sân khấu tách theo khu vực:
- phone_park.py: công viên tuyết (C01, C02, C11s1, C15) & quầy ca cao (C13, C14s1)
- phone_inside.py: bên trong pin Li-ion (C03–C08, C11s2, C12, C14s2; lõi pin dựng ở cell_kit.py)
- phone_world.py: phòng thí nghiệm pin (C09) & trực thăng Sao Hoả ban đêm (C10)
"""
from phone_inside import (
    bat_coat,
    bat_cold,
    bat_full,
    bat_guard,
    bat_jam,
    bat_plate,
    bat_power,
    bat_queue,
    bat_warm,
    bat_xray,
    phone_flash,
    phone_off,
    phone_on,
)
from phone_park import cocoa_no, cocoa_warm, park_end, park_hook, park_tap, park_thermo
from phone_world import battery_lab, mars_night

STAGES = {
    "park_hook": park_hook,
    "park_thermo": park_thermo,
    "bat_xray": bat_xray,
    "bat_full": bat_full,
    "bat_warm": bat_warm,
    "bat_power": bat_power,
    "phone_on": phone_on,
    "bat_cold": bat_cold,
    "bat_coat": bat_coat,
    "bat_queue": bat_queue,
    "battery_lab": battery_lab,
    "mars_night": mars_night,
    "park_tap": park_tap,
    "phone_flash": phone_flash,
    "bat_jam": bat_jam,
    "phone_off": phone_off,
    "bat_guard": bat_guard,
    "cocoa_warm": cocoa_warm,
    "cocoa_no": cocoa_no,
    "bat_plate": bat_plate,
    "park_end": park_end,
}
