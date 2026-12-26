"""D-051 — làm việc ngay trong cửa sổ Blender để người dùng nhìn thấy.

    blender --factory-startup -P engines/closeup/show.py -- --clip heart_beat moon_dust [--sec 12]      chạy thử qua ống kính, không ghi file
    blender --factory-startup -P engines/closeup/show.py -- --clip heart_beat:50 --out <thư viện>       dựng khung thật, xong tự đóng
Đóng cửa sổ giữa chừng là dừng; scripts/closeups.py sẽ dựng nốt phần còn thiếu ở chế độ nền."""
import argparse
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # noqa: E402
import clips_body  # noqa: E402
import clips_sport  # noqa: E402
import clips_things  # noqa: E402
import rig  # noqa: E402

CLIPS = {**clips_body.CLIPS, **clips_things.CLIPS, **clips_sport.CLIPS}
ap = argparse.ArgumentParser()
ap.add_argument("--clip", nargs="+", required=True)
ap.add_argument("--sec", type=float, default=12)
ap.add_argument("--out", help="dựng khung thật vào thư mục này")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--shot")                                                      # chụp chính cửa sổ Blender để kiểm tra
A = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])
JOBS = [(n, int(k or 75)) for n, _, k in (c.partition(":") for c in A.clip)]
state = {"i": 0, "area": None}


def biggest():
    """Ô lớn nhất của cửa sổ chính."""
    win = bpy.context.window_manager.windows[0]
    return win, max(win.screen.areas, key=lambda a: a.width * a.height)


def build(name):
    """Dựng cảnh `name`, để nguyên ô lớn nhất cho người xem."""
    win, area = biggest()
    area.type = "VIEW_3D"
    with bpy.context.temp_override(window=win):
        if win.screen.is_animation_playing:
            bpy.ops.screen.animation_cancel(restore_frame=False)
        sc = rig.reset(75, samples=A.samples, live=True)
        CLIPS[name](75)
        sc.name = name
    win.workspace.status_text_set(f"forward. - {name}  ({state['i'] + 1}/{len(JOBS)})")
    return sc, win, area


def view(area):
    """Nhìn qua máy quay, chế độ dựng thật, tắt lưới và tay nắm."""
    sp = area.spaces.active
    sp.region_3d.view_perspective, sp.shading.type, sp.overlay.show_overlays = "CAMERA", "RENDERED", False
    sp.region_3d.view_camera_zoom = 34


def snap(name):
    if A.shot:
        bpy.app.timers.register(lambda: bpy.ops.screen.screenshot(filepath=f"{A.shot}_{name}.png") and None, first_interval=A.sec * 0.6)


def play():
    """Xem thử: mỗi clip chạy A.sec giây rồi sang clip kế; hết một vòng thì dừng cho đỡ tốn card đồ hoạ."""
    if state["i"] >= len(JOBS):
        with bpy.context.temp_override(window=bpy.context.window_manager.windows[0]):
            bpy.ops.screen.animation_cancel(restore_frame=False)
        return None
    name = JOBS[state["i"]][0]
    try:
        sc, win, area = build(name)
        view(area)
        sc.frame_set(0)
        with bpy.context.temp_override(window=win, area=area, region=next(r for r in area.regions if r.type == "WINDOW")):
            bpy.ops.screen.animation_play()
        snap(name)
        print("SHOW", name, flush=True)
    except Exception:
        traceback.print_exc()
    state["i"] += 1
    return A.sec


def bake():
    """Dựng thật: mỗi khung hiện ngay trong cửa sổ rồi mới ghi ra thư viện."""
    if bpy.app.is_job_running("RENDER"):
        return 0.5
    while state["i"] < len(JOBS):
        name, n = JOBS[state["i"]]
        d = os.path.join(A.out, name)
        os.makedirs(d, exist_ok=True)
        gaps = [f for f in range(n) if not os.path.exists(os.path.join(d, f"f{f:04d}.jpg"))]
        if not gaps or state.get(name):                                         # xong, hoặc đã thử mà vẫn thiếu: để chế độ nền lo
            print(f"CLIP {name} {n - len(gaps)}/{n} khung", flush=True)
            state["i"] += 1
            continue
        state[name] = True
        try:
            sc, win, area = build(name)
        except Exception:
            traceback.print_exc()
            continue
        sc.frame_start, sc.frame_end = gaps[0], n - 1
        sc.render.filepath, sc.render.use_overwrite = os.path.join(d, "f####"), False
        area.type = "IMAGE_EDITOR"
        area.spaces.active.image = next((i for i in bpy.data.images if i.type == "RENDER_RESULT"), None) or bpy.data.images.new("Render Result", 8, 8)
        with bpy.context.temp_override(window=win, area=area):
            bpy.ops.render.render("INVOKE_DEFAULT", animation=True)
        snap(name)
        return 1.0
    os._exit(0)


bpy.context.preferences.view.show_splash = False                              # chỉ trong lần mở này, không lưu vào cài đặt của người dùng
bpy.context.preferences.view.render_display_type = "NONE"
bpy.app.timers.register(bake if A.out else play, first_interval=1.0)
