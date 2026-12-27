"""D-057 — đồ vật thật cho phim Blender: xe hơi, xe đạp, máy chạy bộ, tạ, ô, dây… Đơn vị mét, chiều "tới trước" là −y như người.

Mỗi hàm trả về một `NS` (gói tên) có `.root` = Empty gốc; đưa `.root` cho S.move(...) hoặc gắn vào xương tay. Gốc đặt ở điểm cầm, chạm tự nhiên:

    car          mặt đường, giữa xe      .wheels .steer .brake .drive(S, fn(g) → (x, y, hướng, quãng đường))
    bicycle      mặt đường, dưới trục giữa   .front (tay lái) .wheel_f .wheel_r .crank .pedals + SEAT, GRIPS, .ride(S, quãng đường, góc lái)
    barbell, dumbbell   giữa thanh cầm, thanh nằm theo x       treadmill   sàn, giữa băng (.top = cao độ mặt băng, .run(S, quãng đường))
    umbrella     tay cầm (vòm ở +z)      rope(S, fn(g) → các điểm)      shot   tâm quả tạ      club   giữa tay cầm (đầu gậy ở −z, mặt gậy hướng −y)
    golf_ball    tâm bóng                tee   mặt đất                  phone  tâm máy, màn hình hướng −y (.glow để tắt, bật)
    cup          đáy cốc                 book  tâm sách, bìa hướng +z   paper  tâm tờ giấy     hammer giữa cán, đầu búa ở +z    feather giữa lông, dọc x
    office_chair sàn (.seat phần xoay)   bench sàn, giữa ghế, lưng ở +y parachute  vai người   handrail tường (+y), giữa thanh
    stopwatch    tâm mặt, mặt hướng −y   backpack giữa hai quai, sát lưng (túi nằm ở +y)
    bottle       đáy; style steel | sport         glass_mug, paper_cup   đáy          laptop   dưới thân máy, màn ở +y (.screen)
    smartwatch, altimeter   tâm cổ tay, cẳng tay dọc z, mặt ở −y        earbud   lỗ tai, side ±1
    wall_clock   lưng áp tường, mặt −y; style modern | 1907             calendar lỗ đinh; .cell(i) tâm ô, crossed(g) gạch dần
    soccer_ball, medicine_ball, bowling_ball   tâm bóng                 protractor   giữa cạnh thẳng, nửa vòng ở +z
    wheelbarrow  dưới trục bánh, đẩy từ +y (.grips(nâng) .lift .wheel)   cannon   dưới trục bánh, nòng −y (.aim .muzzle(độ))
    satellite    tâm thân                lamp_desk    tâm đế, đầu vươn −x; modern | 1907 (.bulb)       telephone tâm đế (1950–1980)
    bystander    người đi đường ở hậu cảnh (chỉ dùng xa ống kính ≥ 8 m); steam(S, at) hơi nóng; car_far xe nền một khối

Kính: `glass` cho đồ cong kín (cốc, bình); `clear_glass` cho tấm phẳng, nghiêng, vách kính, kính chắn gió.
Vật liệu có thể đổi theo thời gian: S.value(props.glow(x.brake), "default_value", lambda g: 0.5 | 9)."""
from props_home import (  # noqa: F401
    bench, bench_mesh, book, bystander, cup, feather, handrail, office_chair, paper, phone,
    steam, umbrella)
from props_kit import (  # noqa: F401
    clear_glass, col, empty, fabric, fuse, glass, glow, grain, Kit, mat, mats_get, pchip, put, shared, _sq,
    tag, tagged)
from props_ride import (  # noqa: F401
    BB, bicycle, car, car_far, car_mats, _car_mesh, driver, GRIPS, HATCH, KINDS, _paint, PAINTS,
    PEDAL, roll, SEAT, SEDAN, SUV, _wheel_mesh)
from props_sport import (  # noqa: F401
    backpack, barbell, barbell_mesh, club, dumbbell, _dumbbell_mesh, golf_ball, parachute,
    _plate, rope, RUBBERS, shot, stopwatch, tee, treadmill, _twine)
from props_things import (  # noqa: F401
    altimeter, bottle, bowling_ball, calendar, cannon, earbud, glass_mug, hammer, lamp_desk, laptop, medicine_ball, paper_cup,
    protractor, satellite, smartwatch, soccer_ball, telephone, wall_clock, wheelbarrow)
