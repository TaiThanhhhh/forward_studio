"""D-057 — nơi chốn thật cho phim Blender. Mỗi nơi: `tên(S, **tuỳ chọn)` dựng mọi thứ quanh gốc (mét, sàn z = 0), đặt S.world, S.far, S.exposure, đèn.

Người đứng gần gốc, mặt về −y; máy quay thường ở phía −y nhìn về +y. Hướng nắng: sun=(phương vị, độ cao) độ, 0 = từ sau lưng cảnh (+y), dương = sang phải (+x).
Mọi nơi trả về NS với toạ độ, vật đáng dùng. Đời sống nền (lá, xe, mây, người đi) là hàm của khung phim nên dựng lại khung nào cũng y hệt.
Sương theo khoảng cách nằm trong vật liệu của nơi chốn (gần như miễn phí); đạo diễn thêm đồ XA sau khi gọi nơi chốn thì gọi lại `haze(S)`.

Nơi chốn (tuỳ chọn đầy đủ nằm trong docstring từng hàm):
    NHÀ      kitchen(time, season)  flat(time)  bedroom(time)  garage(time)  stairs_home(steps)  apartment_block(floors)  backyard()
    PHÒNG    gym(time)  sport_lab(time day|evening|dim, treadmill center|back|None, bed)  sports_hall(kind hall|contest|warehouse)
             classroom()  vacuum_chamber()  wind_tunnel(kind vertical|sport|model)  drop_tower()  elevator(view office|glass)  lift_shaft()
    PHỐ      city_street(weather dry|rain|frozen|snow, time dawn|morning|day|evening|night, on sidewalk|road, style shops|rowhouse, event race)
             highway(flow)  test_track(cars)  river_path(time)
    CỎ CÂY   park(time)  snowy_park(time golden|dusk|day)  mountain_trail()  meadow(road=False|True)  village_green(time winter|summer)
             savanna(time golden|sunrise, water)  beach(time, weather, promenade)  golf_course(links=False|True)
    SÂN      stadium(time)  soccer_field(time)  ice_rink(style neighborhood|stadium|fair)
    TRỜI     sky(time day|sunset, speed)  plane_door()  edge_of_space()  orbit()  station()  moon()
    XƯA      patent_office() 1907  surgeon_office() 1960  crystal_palace() 1854  olympic_1908()  castle_wall(gun) thế kỷ 17
Đồ dựng thêm: shell, window, wall, curtain, sofa, books, big_plant, oak (nhà); tower, skyline, lamppost, crowd, onlookers, stands, tree(s), grass,
    rain, snow, dust, stream, streaks, scatter, field, hills, dome, sunlight, soft, haze."""
from places_air import _cloudmat, _copy, _globe, _ground_far, cloud, edge_of_space, orbit, plane_door, sky, station, streaks  # noqa: F401
from places_city import city_street, elevator, lift_shaft, onlookers, river_path, snowy_park  # noqa: F401
from places_field import _track, meadow, mountain_trail, soccer_field, stadium  # noqa: F401
from places_home import apartment_block, bedroom, classroom, garage, patent_office, stairs_home, surgeon_office  # noqa: F401
from places_in import (  # noqa: F401
    big_plant, books, curtain, _cushion, flat, gym, kitchen, linen, oak, outside, pendant, shell,
    sofa, vacuum_chamber, wall, window)
from places_kit import (  # noqa: F401
    _air, asphalt_mat, begin, crowd, dome, _dot, dust, fbm, field, GOLD, grass, haze, hills,
    imported, lamppost, lawn_mat, LEAF, _leafmat, LIB, _m, _mix, MOON, NOON, plane, planks, plaster, quads, rain, _scale,
    scatter, _shaft_mat, skyline, snow, soft, spread, stands, stream, sunlight, sway, tiles, toward, TOWN, tower, tree, trees)
from places_out import _boot, _lander, _regolith, backyard, guardrail, highway, moon, park, ring_flow, test_track, traffic  # noqa: F401
from places_play import castle_wall, golf_course, _graph, _ice, ice_rink, sport_lab, wind_tunnel  # noqa: F401
from places_wide import beach, crystal_palace, drop_tower, olympic_1908, savanna, sports_hall, village_green  # noqa: F401
