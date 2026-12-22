// Vòng 28 (WP-1) — Thư viện vật HERO dựng thủ tục chi tiết cao cho cận cảnh macro (engine three.js).
// 5 hình học dùng chung: strand (sợi thon cong đầu tròn, instanced ≥ 2000), lathe (tròn xoay từ profile),
// pattern (lặp theo chu vi/lưới), bevel (bo cạnh tránh cạnh sắc "đồ hoạ lập trình"), wear (mòn/bẩn tất định).
// 12 vật hero: tire, bolt, coin, phone, bulb, ice_cube, water_drop, muscle_fiber, bone_section, finger,
// subpixel_grid, food_block.
// Mỗi vật hỗ trợ detail: "far" | "mid" | "macro" và vai màu "hot" | "cold" | "ink" | hex, 100% tất định.

import { bolt, bulb, coin, phone, subpixel_grid, tire } from './hero/machines.js';
import { dish, food_block, ice_cube, water_drop, water_molecules } from './hero/matter.js';
import { bone_section, brain_v2, finger, muscle_fiber, retina_cones } from './hero/body.js';
export { DETAIL_LEVELS, lathe, bevel, pattern, wear, strand } from './hero/kit.js';
export { tire, bolt, coin, phone, bulb, subpixel_grid } from './hero/machines.js';
export { ice_cube, water_drop, food_block, dish, water_molecules } from './hero/matter.js';
export { muscle_fiber, bone_section, finger, brain_v2, retina_cones } from './hero/body.js';

export const HERO_NAMES = [
  'tire', 'bolt', 'coin', 'phone', 'bulb',
  'ice_cube', 'water_drop', 'muscle_fiber', 'bone_section', 'finger', 'subpixel_grid', 'food_block',
  'brain_v2', 'dish', 'water_molecules', 'retina_cones',
];

export const HEROES = {
  tire,
  bolt,
  coin,
  phone,
  bulb,
  ice_cube,
  water_drop,
  muscle_fiber,
  bone_section,
  finger,
  subpixel_grid,
  food_block,
  brain_v2,
  dish,
  water_molecules,
  retina_cones,
};
