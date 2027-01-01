"""D-057 — thư viện chuyển động: đi, chạy, nhảy, nâng tạ, ném, đạp xe, xoay, rơi… tính bằng công thức, chạy lại khung nào cũng ra đúng hình đó.

Cách dùng (mọi mốc thời gian là KHUNG PHIM, lấy từ S.f("C03", "từ")):
    m = moves.walk(1.3, frm=(0, 2), to=(0, -2), start=S.f("C01", "walks"))
    S.person("hero", look={…}, keys=[(S.f("C01", "looks"), {"look": (1, -3, 1.4), **moves.mood("curious")}, 8)], **m)
Mỗi hàm trả về Move = dict(base, drive, root) kèm thuộc tính m.xxx. `keys` chỉ có tác dụng với kênh hàm không điều khiển (look, nét mặt, headr…);
muốn tự điều khiển tay: m.but("R") | m.but("arms"). at/yaw/size/sole có ở mọi hàm (yaw 0 = quay mặt về −y; sole = 0 khi đi chân trần).

THÊM VÀO MỌI ĐỘNG TÁC
    m.plus(idle("waiting", seed))                 thở, đổi chân trụ, liếc rồi quay đầu: relaxed waiting tired cold curious seated lying (tay bám vật: arms=False; đang bước: shift=False)
    gesture(m, "wipe", f0, dur, side)             cử chỉ tay: wipe scratch chin face head brow watch hip rub hug wave point shrug flex eat cheer clap
    carry(m, "phone", side, f0=, f1=)             cầm suốt: phone photo cup umbrella cover (hộp che đầu) box pocket; m.held(f) = Matrix cho đồ vật cùng tên trong props
    m.plus(jolt(f0, k))                           cú giật, xe xóc
    m.but("R", **hand_on(fn, "R", root=m["root"], body=m.pose))   bàn tay bám điểm thế giới fn(f); had/hap = hướng bàn tay / lòng bàn tay
    chain(a, (f1, b), (f2, c, 14)) · blend(a, b, f0, f1)          nối động tác; a.end = {"at", "yaw"} để b bắt đầu đúng chỗ: jump(f, **a.end)
    m.ride(fn)                                    đặt cả người lên vật đang chạy (thang máy, xe): fn(f) → Matrix
    m.pose(f) · m.world("haR", f)                 tư thế đầy đủ / vị trí thế giới của cổ tay, cổ chân
    mood("strain", 0.7)                           nét mặt: calm curious strain surprise relief joy doubt pain focus tired fear
    through([(f, {kênh: giá trị})], lag={…})      hàm(f) → dict, đi êm qua các mốc · feet(rows, start) bước lẻ · ballistic / fall  đường bay, đường rơi

ĐỨNG, ĐI, CHẠY
    stand(kind, seed, pose="STAND_RELAXED")       đứng sống
    walk(speed, frm, to | path, start, stop, slope, arms="free|locked|hold", effort) · run(…) · treadmill(speed)   m.steps(a, b) = [(khung chạm đất, "R|L")], m.arrive, m.end, m.belt(f), m.dist(f)
    stairs(n, rise, run_, up=True, start)         mép bậc i cách frm (i − 0,5)·run_, cao i·rise
TƯ THẾ GỐC (dict cho base=): STAND STAND_RELAXED SQUAT LUNGE LEAN CROUCH LIE KNEEL FREEFALL_BELLY FREEFALL_HEADDOWN SEATED_BIKE SHOTPUT_LOAD SKATE_WIDE SKATE_TIGHT ELEVATOR_FLOAT TUCK · seat_pose(seat) · bases(sole)
ĐỘNG TÁC
    jump(f0, height | v0, g, dist)                m.takeoff, m.apex, m.land, m.rise(f)
    lift("squat|deadlift|bench|press|air", f0, reps, effort)       m.bar(f) Matrix, m.reps, m.depth(f), m.hard(f)
    curl(f0, reps, sides, alternate)              m.dumbbell(q, f) Matrix, m.flexed(q, f)
    drop(f0, sides, raise_from, g, terminal)      m.thing(q, f), m.hit(q), m.p0
    shot_put(release, angle, speed)               m.ball(f), m.p0, m.v0, m.landing
    sit_to_stand(f0, seat, dizzy) · stand_to_sit(f0, seat)         m.up / m.touch, m.done, m.end
    freefall("belly|headdown|to_headdown|to_belly", f0, f1, at)
    pant(f0, dur)                                 cúi chống gối thở dốc rồi đứng dậy · calf_stretch(f0, side, wall)   chống tường giãn bắp chân
    driver([(khung, giữ, mạnh)], steer=fn, at=xe.seat).ride(Matrix của xe)     m.brake(f), m.gas(f), m.wheel(f)
    push(speed, load, slip, frm, to)              đẩy xe cút kít · kick(f0, reps)   ngồi đá thẳng cẳng chân: m.pad(f), m.knee(f)
    tug(pull, f0, f1, ground="grip|ice", phase)   kéo co: pull(f) = mét dây về phía mình (đội kia: −pull) · m.rope(f)
    cycle(speed | dist=fn, steer=fn, shaky, hands)   S.move(xe.root, m.bike, scale=True); xe.ride(S, m.dist, m.steer)
    spin(f0, tight=(a, b), ratio)                 xoay trên băng, giữ động lượng: m.rate(f) vòng/giây, m.turns(f)
    golf(impact)                                  bóng bay sang trái người: m.club(f), m.ball(f), m.p0, m.v0, m.top
    elevator(f0, rise, rail=fn)                   cáp đứt, người lơ lửng: m.loose(f)
    extras_cycle(kind, phase)                     người ở hậu cảnh: walk stroll jog stand wait cold phone walk_phone watch cheer clap sit squat treadmill

Mã nằm ở moves_core (nền, idle, cử chỉ), moves_gait (đi, chạy), moves_sport (thể thao), moves_life (đời thường)."""
import act
from mathutils import Matrix, Vector
from moves_core import (A1, A2, ARM, ARM0, arm_fk, ARMS, BALL, ballistic, bases, blend, BOTH, CARRY, carry, chain,
    drives, euler, fall, feet, FEET0, fold, FPS, full, G, gesture, GESTURES, grip, hand_on, HEEL, HEEL_R, hermite,
    hill, HIP, IDLE, idle, J, L1, L2, LEG, LEGS, lerp, lowest, mood, moods, Move, pchip, place, plant, reach_z,
    rope_hands, rot, settle, SHOE, SHOT, SOLE, SOLES, st, st5, stand, STAND_Z, tether, through, TIP, TORSO, tread,
    trunk, turned, wob, wrist_turn, ZUP)
from moves_gait import (Gait, Line, run, stairs, treadmill, walk)
from moves_real import real
from moves_sport import (BACK, BARS, CRANK, curl, cycle, golf, HEAD1, jump, kick, lift, SADDLE, shot_put, spin, STEER,
    tug)
from moves_life import (calf_stretch, driver, drop, elevator, EXTRAS, extras_cycle, freefall, jolt, pant, push,
    seat_pose, sit_to_stand, stand_to_sit)

__all__ = ["A1", "A2", "act", "ARM", "ARM0", "arm_fk", "ARMS", "BACK", "BALL", "ballistic", "BARS", "bases", "blend",
           "BOTH", "calf_stretch", "CARRY", "carry", "chain", "CRANK", "CROUCH", "curl", "cycle", "driver", "drives",
           "drop", "elevator", "ELEVATOR_FLOAT", "euler", "EXTRAS", "extras_cycle", "fall", "feet", "FEET0", "fold",
           "FPS", "freefall", "FREEFALL_BELLY", "FREEFALL_HEADDOWN", "full", "G", "Gait", "gesture", "GESTURES",
           "golf", "grip", "hand_on", "HEAD1", "HEEL", "HEEL_R", "hermite", "hill", "HIP", "IDLE", "idle", "J",
           "jolt", "jump", "kick", "KNEEL", "L1", "L2", "LEAN", "LEG", "LEGS", "lerp", "LIE", "lift", "Line",
           "lowest", "LUNGE", "Matrix", "mood", "moods", "Move", "pant", "pchip", "place", "plant", "push", "reach_z", "real",
           "rope_hands", "rot", "run", "SADDLE", "seat_pose", "SEATED_BIKE", "settle", "SHOE", "SHOT", "shot_put",
           "SHOTPUT_LOAD", "sit_to_stand", "SKATE_TIGHT", "SKATE_WIDE", "SOLE", "SOLES", "spin", "SQUAT", "st", "st5",
           "stairs", "STAND", "stand", "STAND_RELAXED", "stand_to_sit", "STAND_Z", "STEER", "tether", "through",
           "TIP", "TORSO", "tread", "treadmill", "trunk", "TUCK", "tug", "turned", "Vector", "walk", "wob",
           "wrist_turn", "ZUP"]

_B = bases()
STAND, STAND_RELAXED, SQUAT, LUNGE, LEAN, CROUCH, LIE, KNEEL = (_B[k] for k in ("STAND", "STAND_RELAXED", "SQUAT", "LUNGE", "LEAN", "CROUCH", "LIE", "KNEEL"))
FREEFALL_BELLY, FREEFALL_HEADDOWN, SEATED_BIKE, SHOTPUT_LOAD = (_B[k] for k in ("FREEFALL_BELLY", "FREEFALL_HEADDOWN", "SEATED_BIKE", "SHOTPUT_LOAD"))
SKATE_WIDE, SKATE_TIGHT, ELEVATOR_FLOAT, TUCK = (_B[k] for k in ("SKATE_WIDE", "SKATE_TIGHT", "ELEVATOR_FLOAT", "TUCK"))
