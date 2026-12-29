"""D-057 — phim "búa và lông vũ". Nora (30) và bố Walt (66, cậu bé ngồi trước ti vi năm 1971) đi suốt phim.

Mỗi sân khấu dựng một đoạn: sân sau nhà (thả, nhặt, đẩy xe, nằm cỏ, rơi chậm), trong thép, trong lông vũ, quỹ đạo, buồng chân không, Bern 1907, phòng khách, Mặt Trăng.
Vật rơi luôn đúng g của nơi đó; chỗ nào quay chậm thì cả cảnh cùng chậm (biến SLOW).

Mã nằm ở hammer_kit (dùng chung), hammer_yard, hammer_inside, hammer_space, hammer_rooms."""
from hammer_inside import again, atoms, plume, pulls, strobe, vane
from hammer_rooms import bern, booth, chamber, lamp_feather, rug_drop, shove
from hammer_space import cabin, cage, control, den, moon, path, sat
from hammer_yard import barrows, sail, yard_blow, yard_heft, yard_pick, yard_pull, yard_try

STAGES = {q.__name__: q for q in (yard_try, yard_pick, yard_heft, yard_pull, atoms, pulls, barrows, yard_blow, vane, sail, again, plume, strobe, chamber, booth, sat, cage, control, bern, cabin, path, rug_drop, shove, lamp_feather, moon, den)}
