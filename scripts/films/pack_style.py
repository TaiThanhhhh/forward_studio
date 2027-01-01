"""Rút 100STYLE (Ian Mason, CC BY 4.0) thành cùng dạng với pack_mocap: python -I scripts/films/pack_style.py <100STYLE.zip> <thư mục ra> <Kiểu:ID|FW|TR1|SW|BW …>

Ghi s_<Kiểu>_<dạng>.npz, 30 khung/giây, tối đa 16 giây sau mốc bắt đầu sạch trong Frame_Cuts.csv. Phim dùng clip này phải ghi "The 100STYLE Dataset - Ian Mason" trong mô tả."""
import csv
import io
import os
import sys
import zipfile

import numpy as np

SECONDS = 16
PICK = {"hip": "Hips", "abdomen": "Chest", "chest": "Chest4", "neck": "Neck", "head": "Head"}
PICK |= {f"{a}{n}": f"{b}{m}" for a, b in (("r", "Right"), ("l", "Left")) for n, m in (("Shldr", "Shoulder"), ("ForeArm", "Elbow"), ("Hand", "Wrist"), ("Thigh", "Hip"), ("Shin", "Knee"), ("Foot", "Ankle"))}
AXES = np.array(((1, 0, 0), (0, 0, -1), (0, 1, 0)), float)                         # y lên, z trước → z lên, −y trước


def turn(axis, deg):
    c, s, o = np.cos(np.radians(deg)), np.sin(np.radians(deg)), np.zeros(len(deg))
    e = o + 1
    rows = {"X": (e, o, o, o, c, -s, o, s, c), "Y": (c, o, s, o, e, o, -s, o, c), "Z": (c, -s, o, s, c, o, o, o, e)}[axis]
    return np.stack(rows, 1).reshape(-1, 3, 3)


def read(text, a, b):
    head, body = text.split("MOTION")
    joints, stack, now = [], [], None
    for w in (ln.split() for ln in head.splitlines() if ln.strip()):
        if w[0] in ("ROOT", "JOINT"):
            now = {"name": w[1], "up": stack[-1] if stack else None}
            joints.append(now)
        elif w[0] == "End":
            now = {"name": None}
        elif w[0] == "{":
            stack.append(now)
        elif w[0] == "}":
            stack.pop()
        elif w[0] == "OFFSET":
            now["at"] = np.array(w[1:], float)
        elif w[0] == "CHANNELS":
            now["ch"] = w[2:]
    lines = body.strip().splitlines()[2:]
    m, i, p, r = np.array([ln.split() for ln in lines[a:b:2]], float), 0, {}, {}
    for j in joints:
        at, rot = np.tile(j["at"], (len(m), 1)), np.tile(np.eye(3), (len(m), 1, 1))
        for c in j["ch"]:
            if c.endswith("position"):
                at[:, "XYZ".index(c[0])] = m[:, i]
            else:
                rot = rot @ turn(c[0], m[:, i])
            i += 1
        up = j["up"]
        p[j["name"]] = at if up is None else p[up["name"]] + np.einsum("fij,fj->fi", r[up["name"]], at)
        r[j["name"]] = rot if up is None else r[up["name"]] @ rot
    return p, r


def main(src, out, *want):
    z = zipfile.ZipFile(src)
    cuts = {row["STYLE_NAME"]: row for row in csv.DictReader(io.StringIO(z.read("100STYLE/Frame_Cuts.csv").decode("utf-8-sig")))}
    os.makedirs(out, exist_ok=True)
    for w in want:
        style, kind = w.split(":")
        a, b = int(cuts[style][f"{kind}_START"]), int(cuts[style][f"{kind}_STOP"])
        p, r = read(z.read(f"100STYLE/{style}/{style}_{kind}.bvh").decode(), a, min(b, a + SECONDS * 60))
        P = np.stack([p[PICK[n]] for n in PICK] + [p[f"{s}Toe"] for s in ("Right", "Left")], 1) @ AXES.T / 100
        R = AXES @ np.stack([r[PICK[n]] for n in PICK], 1) @ AXES.T
        np.savez_compressed(os.path.join(out, f"s_{style}_{kind}.npz"), p=P.astype(np.float32), r=R.astype(np.float32), fps=30, hand=np.array((1.0, 0.0, 0.0)))
        print("clip", style, kind, len(P))


if __name__ == "__main__":
    main(*sys.argv[1:])
