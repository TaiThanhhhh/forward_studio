"""Stage registry for film `skater` ("How do figure skaters spin so fast?", D-057)."""
import skater_home
import skater_inside
import skater_lab
import skater_rink
import skater_space

STAGES = {
    "c01": skater_rink.c01,
    "c02": skater_rink.c02,
    "c03": skater_rink.c03,
    "c03ear": skater_inside.c03ear,
    "c03cup": skater_inside.c03cup,
    "c04": skater_lab.c04,
    "c05": skater_rink.c05,
    "c06": skater_rink.c06,
    "c07": skater_rink.c07,
    "c08": skater_rink.c08,
    "c09": skater_rink.c09,
    "c10": skater_rink.c10,
    "c10muscle": skater_inside.c10muscle,
    "c11": skater_rink.c11,
    "c12": skater_rink.c12,
    "c13": skater_space.c13,
    "c14city": skater_space.c14city,
    "c14pulsar": skater_space.c14pulsar,
    "c15": skater_home.c15,
    "c16": skater_rink.c16,
}
