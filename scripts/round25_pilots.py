"""Vòng 25 — viết lại storyboard 2 video thí điểm 3D theo Measured Cinema (một take, đồng hồ câu chuyện, chữ ánh sáng…).

    python scripts/round25_pilots.py cats|rain [--dry]

Giữ nguyên lời đọc, claims, nguồn và shot 2D đã được chủ kênh duyệt; chỉ thay phần hình 3D. Bản cũ được lưu ở
projects/<slug>/storyboard.before-r25.json (một lần).
"""

import copy
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vidlib.common import PROJECTS, save_json  # noqa: E402

CAT = "cats-survive-higher-falls-better-or-do-they"
RAIN = "why-raindrops-don-t-kill-us"


def K(shot, u, **kw):
    return {"shot": shot, "u": u, **kw}


def cat_take():
    # Toạ độ: set apartment_night 20 tầng, bay 3 ở x = 3.4; tầng k: sàn y = 4.2 + (k-2)·3; ban công sâu 1.15 m.
    cat0 = [3.4, 53.48, 1.15]  # đứng trên lan can ban công tầng 18 (mặt lan can y = 53.25)
    floorY = lambda k: 4.2 + (k - 2) * 3.0  # noqa: E731
    clinic = [13.6, 0, -0.2]  # phòng khám: nhà bên phải, bay 1
    ghosts_band = []
    for i, (gx, fl) in enumerate([(2.2, 12.6), (4.6, 12.0), (3.0, 11.2), (5.3, 10.6), (1.9, 10.0), (4.1, 9.5)]):
        ghosts_band.append(
            {
                "id": f"gb{i}",
                "type": "feline",
                "truth": "hypothesis",
                "at": [gx, floorY(fl), 1.9],
                "rot": [0, 15 * (i - 3), 0],
                "spread": 1,
                "reach": 0.3,
                "visible": False,
                "seed": 11 + i,
                "keys": [K("C03", 0.12 + 0.05 * i, visible=True), K("C03", 1.0, visible=True), K("C04", 0.0, visible=False)],
            }
        )
    ghosts_street = []
    for i, (gx, gz, ry) in enumerate([(5.6, 2.3, 30), (7.4, 1.6, -40), (8.9, 2.6, 70), (10.3, 1.9, -10)]):
        ghosts_street.append(
            {
                "id": f"gs{i}",
                "type": "feline",
                "truth": "hypothesis",
                "at": [gx, 0.36, gz],
                "rot": [0, ry, 0],
                "crouch": 0.6,
                "seed": 21 + i,
                "visible": False,
                "keys": [K("C06", 0.25 + 0.08 * i, visible=True)],
            }
        )
    props = (
        [
            {
                "id": "cat",
                "type": "feline",
                "at": cat0,
                "seed": 3,
                "fall": {**K("C01", 0.32), "v_t": 27, "floor": 0.36, "sfx": "thud", "flash": True},
                "marey": {"n": 6, "step": 4, "opacity": 0.5, "shot": "C01", "from": 0.33, "to": 1.0},
                "keys": [
                    K("C01", 0.0, at=cat0, twist_front=0, twist_rear=0, righting=-1, reach=0.0, tail=0.6, ears_back=0.1),
                    K("C01", 0.32, at=cat0, twist_front=0, twist_rear=0),
                    K(
                        "C01",
                        0.42,
                        at=[3.45, 53.48, 1.62],
                        twist_front=180,
                        twist_rear=180,
                        righting=-1,
                        ears_back=0.7,
                        ease="easeIn",
                    ),
                    K("C01", 0.425, righting=0),
                    K("C01", 0.9, righting=1, ease="smooth"),
                    K("C01", 1.0, reach=0.35),
                    K("C05", 0.29, flex=0.0),
                    K("C05", 0.36, flex=1.0, ease="easeOut"),
                    K("C06", 0.6, flex=0.4, crouch=0.5),
                ],
            },
            {
                "id": "hyp",
                "type": "feline",
                "truth": "hypothesis",
                "at": [4.2, 53.48, 1.62],
                "seed": 5,
                "spread": 1,
                "reach": 0.4,
                "tail": 0.2,
                "fall": {**K("C01", 0.32), "v_t": 27, "floor": 0.38, "sfx": False, "kick": False},
                "visible": False,
                "keys": [K("C04", 0.12, visible=True), K("C05", 0.15, visible=False)],
            },
            {
                "id": "ruler",
                "type": "ruler",
                "from": [6.75, floorY(2), 1.45],
                "to": [6.75, floorY(20), 1.45],
                "ticks": 18,
                "size": 0.85,
                "labels": {"0": "floor 2", "4": "6", "8": "10", "12": "14", "16": "18"},
                "side": [1, 0, 0],
                "reveal": 0,
                "visible": False,
                "keys": [
                    K("C03", 0.0, reveal=0, visible=True),
                    K("C03", 0.45, reveal=1, ease="easeOut"),
                    K("C04", 0.0, visible=False),
                ],
            },
            {
                "id": "band",
                "type": "band",
                "x": [-8.4, 8.4],
                "y": [floorY(9), floorY(13)],
                "z": 1.7,
                "visible": False,
                "keys": [K("C03", 0.2, visible=True), K("C04", 0.0, visible=False)],
            },
            {
                "id": "l_cat",
                "type": "lightlabel",
                "of": "cat",
                "offset": [0.35, 0.25, 0],
                "lines": ["the cat"],
                "visible": False,
                "reveal": 0,
                "keys": [K("C03", 0.05, visible=True, reveal=0), K("C03", 0.25, reveal=1), K("C04", 0.0, visible=False)],
            },
            {
                "id": "l_band",
                "type": "lightlabel",
                "at": [0.0, floorY(13) + 0.25, 1.7],
                "offset": [0.3, 0.6, 0],
                "side": "right",
                "lines": ["speed levels off?", ["somewhere in this band", "amber"], ["studies disagree", "#aeb8d6"]],
                "reveal": 0,
                "visible": False,
                "keys": [K("C03", 0.3, visible=True, reveal=0), K("C03", 0.6, reveal=1), K("C04", 0.0, visible=False)],
            },
            {
                "id": "l_hyp",
                "type": "lightlabel",
                "of": "hyp",
                "offset": [0.3, 0.35, 0],
                "lines": ["vets' idea", ["relax + spread = more drag", "amber"]],
                "reveal": 0,
                "visible": False,
                "keys": [K("C04", 0.25, visible=True, reveal=0), K("C04", 0.55, reveal=1), K("C05", 0.12, visible=False)],
            },
            {
                "id": "cat2",
                "type": "feline",
                "at": [clinic[0] + 0.2, 1.14, clinic[2] - 1.6],
                "rot": [0, -90, 0],
                "seed": 8,
                "crouch": 0.7,
                "color": {"base": "#b0a69a", "stripe": "#4b433b", "belly": "#efe8dd"},
            },
            {
                "id": "l_door",
                "type": "lightlabel",
                "at": [clinic[0] - 1.25, 1.9, 0.5],
                "offset": [-0.5, 0.35, 0],
                "side": "left",
                "lines": ["treated here", ["→ counted", "amber"]],
                "reveal": 0,
                "visible": False,
                "keys": [K("C06", 0.1, visible=True, reveal=0), K("C06", 0.35, reveal=1)],
            },
            {
                "id": "l_ghost",
                "type": "lightlabel",
                "of": "gs1",
                "offset": [0.3, 0.45, 0],
                "lines": ["never reached a vet?", ["→ not in the data", "#aeb8d6"]],
                "reveal": 0,
                "visible": False,
                "keys": [K("C06", 0.45, visible=True, reveal=0), K("C06", 0.75, reveal=1)],
            },
        ]
        + ghosts_band
        + ghosts_street
    )
    camera = [
        K("C01", 0.0, pos=[4.75, 50.9, 3.6], look=[3.42, 53.2, 1.3], fov=42),
        K("C01", 0.3, pos=[4.7, 51.1, 3.45], look=[3.42, 53.2, 1.35], fov=40),
        K("C01", 0.46, follow="cat", offset=[1.15, -0.9, 1.7], look_offset=[0, 0.1, 0.05], fov=42, lag=0.05),
        K("C01", 1.0, follow="cat", offset=[0.95, -0.45, 1.45], look_offset=[0, 0, 0.05], fov=40, lag=0.05),
        K("C03", 0.0, pos=[14.5, 44, 25], look_at="cat", fov=44, lag=0.2),
        K("C03", 1.0, pos=[13.0, 31, 23], look_at="cat", fov=42, lag=0.2),
        K("C04", 0.0, orbit={"of": "cat", "r": 2.7, "az": -25, "el": -30, "look_offset": [0.42, 0, 0]}, fov=40),
        K("C04", 1.0, orbit={"of": "cat", "r": 2.5, "az": 55, "el": -14, "look_offset": [0.42, 0, 0]}, fov=40),
        K("C05", 0.0, follow="cat", offset=[1.5, 0.55, 2.4], look_offset=[0, -0.1, 0], fov=40, lag=0.06),
        K("C05", 0.3, follow="cat", offset=[1.6, 0.9, 2.6], look_offset=[0, -0.1, 0], fov=40, lag=0.06),
        K("C05", 0.34, pos=[5.6, 1.2, 5.2], look=[3.8, 0.45, 1.5], fov=40),
        K("C05", 0.72, pos=[9.8, 1.8, 7.8], look=[13.4, 1.6, 0.0], fov=40, ease="smooth"),
        K("C05", 1.0, pos=[13.6, 1.6, 4.4], look=[13.8, 1.25, -1.2], fov=36, ease="smooth"),
        K("C06", 0.08, pos=[13.75, 1.4, 0.55], look=[13.8, 1.15, -1.75], fov=34),
        K("C06", 1.0, pos=[8.6, 2.6, 11.5], look=[10.0, 0.9, 0.8], fov=46, ease="smooth"),
        K("C07", 0.0, pos=[8.6, 2.65, 11.5], look=[9.8, 1.0, 0.8], fov=46),
        K("C07", 0.55, pos=[7.5, 32, 14], look=[3.4, 42, 1.0], fov=50, ease="smooth"),
        K("C07", 1.0, pos=[4.75, 50.9, 3.6], look=[3.42, 53.2, 1.3], fov=42, ease="smooth"),
    ]
    time = [
        {"u": 0, "rate": 1},
        K("C01", 0.33, rate=1),
        K("C01", 0.45, rate=0.25),
        K("C01", 1.0, rate=0.25),
        K("C03", 0.0, rate=0.22),
        K("C03", 1.0, rate=0.2),
        K("C04", 0.1, rate=0.06),
        K("C04", 0.9, rate=0.06),
        K("C05", 0.05, rate=0.7),
        K("C05", 0.3, rate=1.0),
    ]
    lights = [
        {"type": "point", "follow": "cat", "offset": [0.8, 0.55, 1.0], "color": "#ffc58a", "intensity": 2.8},
        {"type": "point", "follow": "cat", "offset": [-0.7, 0.4, -0.8], "color": "#9fb4ff", "intensity": 2.2},
        {"type": "point", "follow": "hyp", "offset": [0.0, -0.8, 0.9], "color": "#c9d3ff", "intensity": 1.2},
        {"type": "point", "at": [3.4, 54.6, 0.2], "color": "#ffb36b", "intensity": 3.5},
        {"type": "point", "at": [13.75, 1.7, -0.6], "color": "#e6f3ff", "intensity": 1.6},
        {"type": "point", "at": [8.5, 3.6, 3.0], "color": "#ffc58a", "intensity": 2.5},
    ]
    return {
        "set": "apartment_night",
        "set_opts": {
            "floors": 20,
            "bays": 5,
            "balcony_bays": [1, 3],
            "clinic_bay": 1,
            "clinic_text": "VET",
            "lit": 0.42,
            "lamps": [-15, -2, 19, 32],
            "trees": [-9, 6.5, 26],
        },
        "props": props,
        "camera": camera,
        "time": time,
        "lights": lights,
        "dof": {"of": "cat", "cinf": 5.5},
        "cues": [
            K("C01", 0.33, sfx="whoosh"),
            K("C03", 0.25, sfx="tick"),
            K("C04", 0.1, sfx="riser"),
            K("C06", 0.45, sfx="tick"),
        ],
        "shadow_ext": 6,
    }


def apply(slug, take, take_ids, style="cinema3d-night", extra=None, dry=False):
    path = os.path.join(PROJECTS, slug, "storyboard.json")
    sb = json.load(open(path, encoding="utf-8"))
    # bản sao lưu nằm NGOÀI thư mục dự án: bước `pack` (đầu ra gọn) dọn mọi file lạ trong dự án
    bak = os.path.join(os.path.dirname(PROJECTS), "qa", "round25", "before", "raw", f"{slug}.storyboard.json")
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    if not os.path.exists(bak):
        shutil.copy(path, bak)
    sb["style"] = style
    sb["assembly"] = "cuts"
    sb["takes"] = {"T1": take}
    for s in sb["shots"]:
        if s["id"] in take_ids:
            s["mode"] = "code"
            s["code"] = {"engine": "three", "scene": "stage", "params": {"take": "T1"}}
            s["transition_in"] = "cut"
            s.pop("beat_recipe", None)
    if extra:
        extra(sb)
    if dry:
        print(json.dumps(sb["takes"], ensure_ascii=False)[:2000])
        return
    save_json(path, sb)
    print("ghi", path)


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "cats"
    dry = "--dry" in sys.argv
    from round25_pace import calm_cat, calm_rain  # noqa: PLC0415  (vòng 25b: nhịp chậm, mỗi lúc một điều mới)

    if which == "cats":
        apply(CAT, calm_cat(cat_take()), {"C01", "C03", "C04", "C05", "C06", "C07"}, dry=dry)
    elif which == "rain":
        from round25_rain import rain_take  # noqa: PLC0415

        apply(RAIN, calm_rain(rain_take()), {"C01", "C02", "C03", "C04", "C05", "C06", "C07"}, dry=dry)


if __name__ == "__main__":
    copy  # noqa: B018
    main()
