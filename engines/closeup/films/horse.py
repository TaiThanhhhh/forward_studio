"""Phim `horse` ("Can a Human Outrun a Horse?"): bảng sân khấu."""
import os
import sys

ENGINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ENGINE)                                                         # films/arms.py trùng tên với arms.py của bộ máy: nạp bản của bộ máy trước
import arms  # noqa: E402, F401

sys.path.remove(ENGINE)
import horse_desk  # noqa: E402
import horse_finish  # noqa: E402
import horse_gait as G  # noqa: E402
import horse_hill  # noqa: E402
import horse_inside  # noqa: E402
import horse_pub  # noqa: E402
import horse_street  # noqa: E402
import horse_track  # noqa: E402
import horse_wall  # noqa: E402
import places_kit as P  # noqa: E402


def zoo_run(S):
    kinds = ("walk", "trot", "canter", "gallop")
    sp = (1.6, 3.8, 6.0, 12.0)
    for i, (k, v) in enumerate(zip(kinds, sp, strict=True)):
        go = G.Pace(k, G.straight((0, 3.0 * i), 90), lambda g, v=v: v * (g - 10) / 30)
        G.tracks(S, go, k)
        if not S.ghost:
            if i == 0:
                P.begin(S, far=300)
                P.dome(S, sun=(-55, 38), clouds=0.3)
                P.sunlight((-140, 38), 4.0, (1, 0.93, 0.82), 0.6)
                P.plane("ground", -40, 40, -40, 40, P.lawn_mat())
            G.build(S, go, k, coat=("bay", "grey", "chestnut", "black")[i], voxel=0.009, hairs=0.4)


STAGES = {**horse_hill.STAGES, **horse_finish.STAGES, **horse_pub.STAGES, **horse_track.STAGES, **horse_inside.STAGES, **horse_desk.STAGES, **horse_wall.STAGES, **horse_street.STAGES, "zoo_run": zoo_run}
