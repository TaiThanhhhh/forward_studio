"""Phim "How Can People Walk on Hot Coals?" (đăng 20/01/2027): hố than đêm, ghế khám chân, phòng thí nghiệm, bếp lò nướng, lòng cục than."""
import coals_bench
import coals_inside
import coals_kitchen
import coals_lab
import coals_pit

STAGES = {**coals_pit.STAGES, **coals_kitchen.STAGES, **coals_inside.STAGES, **coals_bench.STAGES, **coals_lab.STAGES}
