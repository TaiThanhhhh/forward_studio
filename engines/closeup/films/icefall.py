"""Phim `icefall` ("What should you do if you fall through ice"): bảng sân khấu."""
import icefall_edge
import icefall_inside
import icefall_lake
import icefall_out
import icefall_shore
import icefall_snow
import icefall_under

STAGES = {**icefall_lake.STAGES, **icefall_edge.STAGES, **icefall_inside.STAGES, **icefall_out.STAGES, **icefall_shore.STAGES, **icefall_snow.STAGES, **icefall_under.STAGES}
