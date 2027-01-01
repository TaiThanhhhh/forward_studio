"""Rút chuyển động thật (CMU, FBX) thành file số gọn: blender -b --factory-startup -P scripts/films/pack_mocap.py -- <thư mục fbx> <thư mục ra> <mã …>.

Mỗi clip: p = vị trí khớp (mét), r = góc xoay so với dáng chữ T (ma trận 3×3), 30 khung/giây. Nguồn: mocap.cs.cmu.edu, tạo từ NSF EIA-0196217."""
import os
import sys

import bpy
import numpy as np

BONES = ("hip", "abdomen", "chest", "neck", "head", *(f"{q}{n}" for q in "rl" for n in ("Shldr", "ForeArm", "Hand", "Thigh", "Shin", "Foot")))
src, out, *ids = sys.argv[sys.argv.index("--") + 1:]
os.makedirs(out, exist_ok=True)
for i in ids:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(src, f"{i}.fbx"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    sc, (a, b) = bpy.context.scene, arm.animation_data.action.frame_range
    rest = {n: (arm.matrix_world @ arm.data.bones[n].matrix_local).to_3x3().normalized() for n in BONES}
    p, r = [], []
    for f in range(int(a) + 1, int(b) + 1):                                        # khung đầu là dáng chữ T
        sc.frame_set(f)
        ms = [arm.matrix_world @ arm.pose.bones[n].matrix for n in BONES]
        p.append([m.translation[:] for m in ms] + [(arm.matrix_world @ arm.pose.bones[f"{q}Foot"].tail)[:] for q in "rl"])
        r.append([np.array(m.to_3x3().normalized() @ rest[n].inverted()) for m, n in zip(ms, BONES, strict=True)])
    np.savez_compressed(os.path.join(out, f"{i}.npz"), p=np.array(p, np.float32) / 100, r=np.array(r, np.float32), fps=sc.render.fps)
    print("clip", i, len(p))
