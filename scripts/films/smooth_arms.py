"""Tay có giật không: mọi cử chỉ trong `moves.GESTURES` và cầm điện thoại, đo từng khung. Mã thoát 1 nếu có chỗ giật.

blender -b --factory-startup --python-exit-code 1 -P scripts/films/smooth_arms.py
Giật = trong một khung, tốc độ cổ tay hoặc khuỷu đổi quá nhiều (cm mỗi khung, mỗi khung). Chạy lại sau khi sửa arms.py, act.py, moves_*.py."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "engines", "closeup"), os.path.join(ROOT, "engines", "closeup", "films")]
import moves  # noqa: E402
import numpy as np  # noqa: E402
from act import J  # noqa: E402
from world import Pose  # noqa: E402

LIMIT = 5.5                                                                        # gãi gáy, khuỷu chỉ lên trời: 5,3 là mức nhìn vẫn êm
bad = 0
for kind in (*moves.GESTURES, "phone"):
    for side in "RL":
        m = moves.stand("relaxed", seed=3, at=(0, 0, 0), yaw=8, look=(0.2, -4, 1.5))
        m = moves.carry(m, "phone", side, f0=12, f1=70) if kind == "phone" else moves.gesture(m, kind, 12, 40, side)
        p, x = Pose(None, m["base"], [], 140, seed=7, drive=m["drive"], root=m["root"]), {"cổ tay": [], "khuỷu": []}
        for f in range(118):
            D = p.solve(f)
            x["khuỷu"].append([D[f"arm{q}"] @ J[f"el{q}"] for q in "RL"])
            x["cổ tay"].append([D[f"fore{q}"] @ J[f"wr{q}"] for q in "RL"])
        for name, rows in x.items():
            r = np.array(rows) * 100
            v, a = np.linalg.norm(np.diff(r, axis=0), axis=2), np.linalg.norm(np.diff(r, n=2, axis=0), axis=2)
            f, q = np.unravel_index(a.argmax(), a.shape)
            red = a.max() > LIMIT and kind != "clap"                                # vỗ tay: hai bàn tay phải khựng lại lúc chạm
            bad += red
            print(f"{'⛔' if red else '✔'} {kind:8} {side} {name:6} nhanh nhất {v.max():4.1f} cm/khung · đổi tốc {a.max():4.1f} ở khung {f + 1} tay {'RL'[q]}")
print(f"TAY {bad} chỗ giật")
sys.exit(1 if bad else 0)
