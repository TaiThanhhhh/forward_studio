"""D-057 — sân khấu của phim "Why do you get dizzy when you stand up?" (dizzy)."""
from dizzy_home import catchup, couch, drop, hall, hook, knees_home, loop_end, neck_cue
from dizzy_inside import brain_foot, calf_pump, carotid_off, carotid_on, heart_low, rescue, thigh_open, vein_valve
from dizzy_world import landing, savanna_drink, savanna_press, savanna_skin, space_station, study_graph, study_knees

STAGES = {
    "hook": hook,
    "drop": drop,
    "vein_valve": vein_valve,
    "calf_pump": calf_pump,
    "couch": couch,
    "heart_low": heart_low,
    "brain_foot": brain_foot,
    "savanna_drink": savanna_drink,
    "savanna_press": savanna_press,
    "savanna_skin": savanna_skin,
    "neck_cue": neck_cue,
    "carotid_on": carotid_on,
    "carotid_off": carotid_off,
    "rescue": rescue,
    "thigh_open": thigh_open,
    "hall": hall,
    "catchup": catchup,
    "space_station": space_station,
    "landing": landing,
    "study_knees": study_knees,
    "study_graph": study_graph,
    "knees_home": knees_home,
    "loop_end": loop_end,
}
