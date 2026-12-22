// Đạo cụ 3D dựng từ primitive (đơn vị mét). Mỗi hàm trả về { g: THREE.Group, ...tay cầm để animate }.
// Màu là token palette của style (white/grey/accent/danger/iron/...) → shot code khớp palette shot Flow cạnh nó.
// Kính trong suốt KHÔNG che nét của vật bên trong: thành kính ndSkip, đường viền kính dựng bằng ống (giống nét vẽ).
import * as HERO from './hero.js';
export {
  glass, iceCube, ball, scale, thermometer, sign, bench, chamber, gauge, faceCamera, beaker, flask, flame, burner, syringe, anvil,
  pendulum, drop, magnet, rocket, planet, clock, hourglass,
} from './props/lab.js';
export { mannequin, heart, lungs, brain, cell, muscle } from './props/people.js';
export {
  shoe, bottle, stopwatch, medal, trophy, track, dumbbell, barbell, kettlebell, weightplate, shaker, camera, clapper, screen,
  waveform, laptop, server, bug, database, phone, battery, chip, lock, key, partsProp, icon3d,
} from './props/objects.js';
export { curlNoise3, fx3d } from './props/fx.js';
export { SETS, setBase, flower, tuft, rock, tree, bush, volumetricSpotlight, setScene } from './props/sets.js';

export { HERO };
