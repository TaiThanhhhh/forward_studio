"""Phim "How fast can a skydiver fall?" (D-057): Ava rời máy bay, đuổi theo Leo, chim cắt, tay đua, người rơi từ rìa vũ trụ, chiếc dù và chuyến đạp xe về nhà."""
import skydive_bird
import skydive_ground
import skydive_sky
import skydive_space

STAGES = {**skydive_sky.STAGES, **skydive_bird.STAGES, **skydive_space.STAGES, **skydive_ground.STAGES}
