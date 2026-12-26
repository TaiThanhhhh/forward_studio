"""Bảng cắt cận cảnh theo lời đọc (D-051): phim → cảnh → [(cụm từ đang đọc, clip, khung bắt đầu của clip?)].

Mỗi cụm phải là một đoạn liền trong câu của cảnh đó. Clip nằm ở engines/closeup/, tên và ghi công ở config/closeups.json.
Sau khi sửa: python scripts/closeups.py --film <slug> (sau bước giọng) để dựng khung còn thiếu."""
from vidlib.render import closeups

CUTS = {
    "why-a-hammer-and-feather-fall-together": {
        "C01": [("Why does this feather fall", "feather_soft"), ("as fast as a hammer", "hammer_steel")],
        "C03": [("They hit the dust at the same moment", "moon_dust")],
        "C05": [("heavy things fall faster", "weight_dial")],
        "C07": [("But a heavier thing", "iron_ball", 20)],
        "C09": [("The hammer shoves through", "air_hammer"), ("but the feather can't", "air_feather")],
        "C10": [("Pump the air out", "gauge_vacuum")],
        "C11": [("Try it put paper on a book", "book_paper")],
        "C12": [("just stuck in the air", "feather_soft", 30)],
    },
    "why-do-phantom-traffic-jams-happen": {
        "C05": [("tapping the brakes", "pedal_press")],
        "C06": [("and brakes harder", "brake_light", 6)],
        "C07": [("until someone stops", "speed_zero")],
        "C08": [("at about twelve miles an hour", "speed_12")],
        "C10": [("just one tap of the brakes", "pedal_press", 8)],
    },
    "why-you-get-stronger-before-you-get-bigger": {
        "C04": [("muscle only pulls when it's told to", "arm_pull")],
        "C05": [("At first that signal is weak", "fibers_weak")],
        "C06": [("it fires faster", "neuron_fire"), ("and wakes fibers sooner", "fibers_strong")],
        "C07": [("So the same muscle pulls harder", "muscle_fibers")],
        "C08": [("muscle growth takes the lead", "arm_grow")],
        "C09": [("So your nerves learned first", "brain_on"), ("and size comes later", "arm_grow", 20)],
        "C10": [("So track the weight you lift", "barbell_load")],
    },
    "how-long-does-it-take-to-form-a-habit": {
        "C02": [("twenty-one days", "calendar_21", 10)],
        "C06": [("a little more automatic", "brain_on")],
        "C09": [("it took sixty-six", "calendar_66", 10)],
        "C10": [("like morning coffee", "coffee_pour")],
    },
    "how-fast-do-skydivers-fall": {
        "C02": [("Belly down they top out", "air_wide")],
        "C04": [("You'd think you'd need more weight", "weight_dial")],
        "C06": [("And they speed up again", "speed_climb")],
        "C08": [("Head down the air hits a smaller shape", "air_slim")],
        "C09": [("Tuck in on a bike", "wheel_spin")],
    },
    "why-running-downhill-makes-your-legs-sore": {
        "C03": [("the pounding on your joints", "knee_joint")],
        "C04": [("But the sore part is your thighs", "thigh_quads")],
        "C07": [("your thighs are the brakes", "brake_disc")],
        "C08": [("leaving tiny damage", "fiber_tear")],
        "C10": [("Easy on your lungs", "lungs_breathe")],
    },
    "why-45-degrees-isnt-the-best-throwing-angle": {
        "C02": [("Your physics class said yes", "chalk_45")],
        "C03": [("release at around thirty-eight", "protractor_38", 14)],
        "C05": [("your arm like a cannon", "cannon_fire")],
        "C06": [("the slower the ball leaves your hand", "iron_ball")],
        "C09": [("For a heavy throw", "iron_ball", 20)],
        "C10": [("Forty-five is perfect", "chalk_45", 24)],
    },
    "why-you-get-dizzy-when-you-stand-up": {
        "C02": [("toward your belly and legs", "blood_pools")],
        "C03": [("gets back to your heart", "heart_beat")],
        "C04": [("and your brain notices first", "brain_dim")],
        "C05": [("But sensors in your neck", "neck_sensor")],
        "C06": [("So your heart speeds up", "heart_fast"), ("and your blood vessels squeeze", "vessel_squeeze")],
        "C09": [("but your blood wasn't", "blood_flow")],
    },
    "how-figure-skaters-spin-so-fast": {
        "C02": [("is three hundred forty-two spins a minute", "rpm_342")],
        "C03": [("once the spin starts", "blade_ice")],
        "C06": [("But the spin they started with", "spin_top")],
        "C07": [("has to turn faster", "blade_ice", 34)],
        "C09": [("just a smaller circle", "spin_top", 20)],
    },
    "why-we-swing-our-arms-when-we-walk": {
        "C02": [("walking burns twelve percent more energy", "thigh_quads")],
        "C04": [("twists your hips one way", "hip_twist")],
        "C05": [("your feet have to fight that twist", "shoe_rubber")],
        "C07": [("But free arms swing the other way", "torso_twist")],
    },
    "can-the-stronger-team-lose-at-tug-of-war": {
        "C03": [("Because the rope pulls both teams", "rope_tight")],
        "C04": [("So strong arms alone", "arm_pull")],
        "C05": [("and their shoes just slide", "shoe_ice")],
        "C06": [("But the kids stand on rubber", "shoe_rubber")],
        "C09": [("but with your shoes", "shoe_rubber", 30)],
    },
    "why-your-foot-falls-asleep": {
        "C02": [("Your foot talks to your brain", "leg_nerve")],
        "C03": [("you squash that line", "leg_nerve_cut")],
        "C05": [("and the nerve wakes back up", "neuron_fire")],
        "C06": [("you feel pins and needles", "foot_tingle")],
    },
    "how-do-bikes-stay-up": {
        "C04": [("twelve miles an hour is enough", "speed_12")],
        "C05": [("It's not just spinning wheels", "wheel_spin")],
        "C06": [("the front wheel steers into the fall", "fork_steer")],
        "C07": [("So the wheels roll back", "tire_road")],
        "C09": [("it's catching itself", "fork_steer", 30)],
    },
    "why-do-muscles-cramp": {
        "C02": [("blame sweat and salt", "skin_sweat")],
        "C04": [("weren't any more dehydrated", "water_glass")],
        "C05": [("now is a tired nerve", "neuron_fire")],
        "C06": [("When a muscle wears out", "muscle_fibers"), ("its nerve can keep shouting", "leg_nerve")],
        "C07": [("So the muscle locks", "calf_cramp")],
    },
    "what-if-you-jump-in-a-falling-elevator": {
        "C02": [("Fall fifteen stories", "floor_drop"), ("you're doing seventy-two miles an hour", "speed_72")],
        "C05": [("Your feet can barely find the floor", "shoes_float")],
        "C06": [("and time it perfectly", "stopwatch_time")],
        "C08": [("backup brakes that grab the rails", "safety_brake")],
    },
    "why-your-veins-pop-out-when-you-work-out": {
        "C02": [("One heavy lift", "barbell_load"), ("blood pressure past four hundred", "cuff_400")],
        "C03": [("out of your tiniest blood vessels", "blood_flow")],
        "C04": [("The muscle soaks it up and swells", "arm_grow")],
        "C07": [("shoves them up against your skin", "veins_rise")],
        "C08": [("After a hard set", "skin_sweat")],
    },
    "why-you-should-run-in-the-rain": {
        "C02": [("you run straight into the drops", "rain_drops")],
        "C05": [("rain gets you in two ways", "drop_splash")],
        "C08": [("It sweeps up every drop", "rain_drops", 24)],
        "C12": [("Caught without an umbrella", "umbrella_drops")],
    },
    "why-golf-balls-have-dimples": {
        "C01": [("golf balls have dimples", "golf_macro")],
        "C03": [("old beat-up balls flew farther", "golf_scuffed")],
        "C04": [("denting the new ones on purpose", "golf_macro", 26)],
        "C05": [("the air breaks away early", "air_smooth")],
        "C07": [("But dimples stir up the air", "air_dimple")],
        "C08": [("a hundredth of an inch deep", "dimple_deep")],
    },
    "why-the-first-mile-is-the-hardest": {
        "C02": [("Your legs feel heavy", "thigh_quads"), ("and you can't catch your breath", "lungs_breathe")],
        "C03": [("your legs run short on oxygen", "blood_flow")],
        "C05": [("So your muscles burn", "fibers_strong")],
        "C06": [("your heart speeds up", "heart_fast")],
        "C11": [("that takes ten to fifteen minutes", "stopwatch_12")],
    },
    "why-your-phone-dies-in-the-cold": {
        "C01": [("shut off in the cold", "phone_frost")],
        "C03": [("But the charge is still in there", "battery_cell")],
        "C04": [("tiny charged particles swim", "ions_swim")],
        "C06": [("But cold thickens the liquid", "ions_cold")],
        "C08": [("so the phone shuts itself off", "phone_off")],
        "C10": [("and it comes back", "phone_warm", 15)],
    },
    "why-running-on-a-treadmill-is-easier": {
        "C02": [("a one percent climb", "incline_1")],
        "C03": [("Most people blame the belt", "belt_run")],
        "C05": [("you shove air aside", "air_wide")],
        "C09": [("no wind means less cooling", "skin_sweat")],
        "C10": [("Tilt it one percent", "incline_1")],
    },
}


def apply(sb):
    """Điền `takes.T1.closeups` cho phim có trong bảng, rồi tự chọn thêm cho cảnh chưa khai (theo config/closeups.json)."""
    if sb["slug"] in CUTS:
        sb["takes"]["T1"]["closeups"] = [closeups.cut(sb, sid, *c) for sid, cs in CUTS[sb["slug"]].items() for c in cs]
        closeups.plan(sb)
    return sb
