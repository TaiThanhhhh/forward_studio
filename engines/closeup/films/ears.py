"""Phim `ears` (bảng sân khấu)."""
import os
import sys

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ENGINE)                                                         # films/arms.py trùng tên với arms.py của bộ máy: nạp bản của bộ máy trước
import arms  # noqa: E402, F401

sys.path.remove(ENGINE)
import ears_cabin  # noqa: E402
import ears_doors  # noqa: E402
import ears_hall  # noqa: E402
import ears_inside  # noqa: E402
import ears_sky  # noqa: E402

STAGES = {**ears_cabin.STAGES, **ears_inside.STAGES, **ears_doors.STAGES, **ears_sky.STAGES, **ears_hall.STAGES}
