"""D-057 — sân khấu của phim `quicksand` ("Can Quicksand Swallow You?"). Góc máy ở scripts/films/quicksand.py."""
import quicksand_flats
import quicksand_grains
import quicksand_lab
import quicksand_places

STAGES = {**quicksand_flats.STAGES, **quicksand_lab.STAGES, **quicksand_grains.STAGES, **quicksand_places.STAGES}
