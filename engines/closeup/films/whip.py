"""Phim `whip` ("Why Does a Whip Crack?"): bảng sân khấu."""
import os
import sys

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ENGINE)                                                         # films/arms.py trùng tên với arms.py của bộ máy: nạp bản của bộ máy trước, không thì moves.gesture hỏng
import arms  # noqa: E402, F401

sys.path.remove(ENGINE)
import whip_air  # noqa: E402
import whip_bench  # noqa: E402
import whip_dusk  # noqa: E402
import whip_lab  # noqa: E402
import whip_mirror  # noqa: E402
import whip_ranch  # noqa: E402
import whip_study  # noqa: E402

STAGES = {**whip_ranch.STAGES, **whip_air.STAGES, **whip_bench.STAGES, **whip_mirror.STAGES, **whip_lab.STAGES, **whip_study.STAGES, **whip_dusk.STAGES}
