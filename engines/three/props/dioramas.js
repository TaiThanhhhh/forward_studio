// Danh bạ sa bàn (D-041): tên loại prop → hàm dựng. Thêm sa bàn mới chỉ cần thêm một dòng ở đây.
import { batteryCell, snowPhone } from './battery_model.js';
import { ghostBike, skateBike } from './bike_model.js';
import { bloodBody, nervePress, seatPerson } from './blood_model.js';
import { calfRig, crampRunner } from './cramp_model.js';
import { columnRow, hillRun, thighRig } from './downhill_model.js';
import { airTube, bookDrop, moonDrop } from './drop_model.js';
import { elevatorCar } from './elevator_model.js';
import { golfBall, golfFlight, golfer } from './golf_model.js';
import { stairWalk } from './home_model.js';
import { habitPath, morningDesk, newFace } from './habit_model.js';
import { rainLane } from './rain_model.js';
import { beltRunner } from './run_model.js';
import { freefallPair, windRider } from './sky_model.js';
import { armWalk, iceSpin } from './spin_model.js';
import { gymLift, nerveRig } from './strength_model.js';
import { highwayJam } from './traffic.js';
import { tugLine } from './tug_model.js';
import { armVein } from './vein_model.js';

export const DIORAMAS = {
  moon_drop: moonDrop, air_tube: airTube, book_drop: bookDrop,
  freefall_pair: freefallPair, wind_rider: windRider,
  gym_lift: gymLift, nerve_rig: nerveRig,
  habit_path: habitPath, morning_desk: morningDesk, new_face: newFace,
  hill_run: hillRun, thigh_rig: thighRig, column_row: columnRow,
  stair_walk: stairWalk, highway_jam: highwayJam,
  seat_person: seatPerson, blood_body: bloodBody, nerve_press: nervePress,
  ice_spin: iceSpin, arm_walk: armWalk, tug_line: tugLine,
  ghost_bike: ghostBike, skate_bike: skateBike,
  cramp_runner: crampRunner, calf_rig: calfRig,
  elevator_car: elevatorCar, arm_vein: armVein, rain_lane: rainLane,
  snow_phone: snowPhone, battery_cell: batteryCell,
  golfer, golf_flight: golfFlight, golf_ball: golfBall, belt_runner: beltRunner,
};
