"""Phim "Could a mouse survive any fall?" (đăng 12/01/2027): giếng mỏ, bàn của nhà sinh học, giữa trời, bàn thợ, ống gió, phòng tắm, con ruồi, mép vực."""
import mouse_bath
import mouse_fly
import mouse_people
import mouse_shaft
import mouse_wild

STAGES = {**mouse_shaft.STAGES, **mouse_people.STAGES, **mouse_bath.STAGES, **mouse_fly.STAGES, **mouse_wild.STAGES}
