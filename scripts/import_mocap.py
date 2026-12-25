"""Chuyển động tác quay thật (glTF, rig người chung) sang khung xương người mẫu của kênh → config/mocap_clips.json.

Dùng: python scripts/import_mocap.py <UAL1_Standard.glb> <UAL1_Standard_RM.glb>
Nguồn: Universal Animation Library (Quaternius), CC0 1.0. Tệp gốc không commit; chỉ commit bản đã rút gọn này.

Cách chuyển: hông, thân, đầu, tay lấy góc xoay so với tư thế gốc (trừ phần chúi sẵn của rig gốc); chân giải lại khớp gối để
đế giày chạm đất đúng lúc bàn chân gốc chạm. `stride` = số mét đi được trong một vòng. `upper` = chỉ có thân, đầu, tay.
"""

import argparse
import json
import os
import struct
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from vidlib.common import ROOT, load_json  # noqa: E402

OUT = os.path.join(ROOT, "config", "mocap_clips.json")
# tên trong kênh: (tên gốc, lặp, số khung/giây lưu lại, chỉ thân trên).
# "Chỉ thân trên" = chân để công thức của kênh lo: bản gốc đứng dạng chân rộng, khi đi thì gối gập tới 90° (người thật ~60°).
# KHÔNG lấy Jog/Sprint/Jump: kiểu game, mỗi bước chạy hai chân lơ lửng 0,33 giây và hông nhún 22 cm.
# KHÔNG lấy Push: ngay trong bản gốc chân trụ đã trượt 0,22 m/s.
CLIPS = {
    "walk_arms": ("Walk_Formal_Loop", True, 30, True),
    "talk": ("Idle_Talking_Loop", True, 15, True),
    "interact": ("Interact", False, 30, True),
    "pick_up": ("PickUp_Table", False, 30, True),
    "sit": ("Sitting_Idle_Loop", True, 15, False),
    "sit_talk": ("Sitting_Talking_Loop", True, 15, False),
    "sit_down": ("Sitting_Enter", False, 30, False),
    "stand_up": ("Sitting_Exit", False, 30, False),
    "kneel_fix": ("Fixing_Kneeling", False, 15, False),
    "drive": ("Driving_Loop", True, 15, False),
    "dance": ("Dance_Loop", True, 30, False),
}
JOINTS = ("root", "torso", "head", "shL", "elL", "shR", "elR", "hipL", "kneeL", "footL", "hipR", "kneeR", "footR")
L1, SHIN = 0.4, np.array([0.0, -0.39, 0.04])  # đùi; gối → cổ chân (people.js)
L2 = float(np.linalg.norm(SHIN))
HEEL, BALL = np.array([0, -0.05, -0.06]), np.array([0, -0.05, 0.1])  # hai điểm chạm đất của giày, so với cổ chân


def qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array(
        [
            aw * bx + ax * bw + ay * bz - az * by,
            aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz,
        ]
    )


def mat(q):
    x, y, z, w = q / np.linalg.norm(q)
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def quat(m):
    """Ma trận xoay → quaternion [x, y, z, w]."""
    k = (
        np.array(
            [
                [m[0, 0] - m[1, 1] - m[2, 2], 0, 0, 0],
                [m[0, 1] + m[1, 0], m[1, 1] - m[0, 0] - m[2, 2], 0, 0],
                [m[0, 2] + m[2, 0], m[1, 2] + m[2, 1], m[2, 2] - m[0, 0] - m[1, 1], 0],
                [m[2, 1] - m[1, 2], m[0, 2] - m[2, 0], m[1, 0] - m[0, 1], m[0, 0] + m[1, 1] + m[2, 2]],
            ]
        )
        / 3
    )
    w, v = np.linalg.eigh(k)
    q = v[:, np.argmax(w)]
    return q if q[3] >= 0 else -q


def ortho(m):
    """Ma trận xoay gần `m` nhất (trung bình nhiều phép xoay, hoặc bỏ tỉ lệ)."""
    u, _, vt = np.linalg.svd(m)
    return u @ np.diag([1, 1, np.linalg.det(u @ vt)]) @ vt


def unit(v):
    return v / max(1e-9, np.linalg.norm(v))


def tilt(deg):
    """Xoay quanh trục ngang (gập về trước = dương)."""
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def pitch(m):
    return float(np.degrees(np.arctan2(m[2, 1], m[1, 1])))


def turn(a, b):
    """Phép xoay nhỏ nhất đưa hướng a → b."""
    a, b = unit(a), unit(b)
    v, c = np.cross(a, b), float(a @ b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


class Glb:
    """Đọc tối thiểu một tệp .glb: cây xương, tư thế gốc (inverse bind) và đường cong động tác."""

    TYPES = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}

    def __init__(self, path):
        with open(path, "rb") as fh:
            b = fh.read()
        n = struct.unpack("<I", b[12:16])[0]
        self.g, self.bin = json.loads(b[20 : 20 + n]), b[28 + n :]
        nodes = self.g["nodes"]
        self.names = [x.get("name", "") for x in nodes]
        self.id = {k: i for i, k in enumerate(self.names)}
        self.parent = {c: i for i, x in enumerate(nodes) for c in x.get("children", [])}
        self.rest = [
            (np.array(x.get("translation", [0, 0, 0]), float), np.array(x.get("rotation", [0, 0, 0, 1]), float))
            for x in nodes
        ]
        skin = self.g["skins"][0]
        ibm = self.read(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.bind = {self.names[j]: np.linalg.inv(m) for j, m in zip(skin["joints"], ibm)}
        self.order = []
        todo = list(self.g["scenes"][0]["nodes"])
        while todo:
            i = todo.pop(0)
            self.order.append(i)
            todo += nodes[i].get("children", [])

    def read(self, k):
        a = self.g["accessors"][k]
        v = self.g["bufferViews"][a["bufferView"]]
        if a["componentType"] != 5126 or v.get("byteStride"):
            raise ValueError("chỉ đọc được số thực 32 bit liền nhau")
        n = self.TYPES[a["type"]]
        out = np.frombuffer(self.bin, "<f4", a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0))
        return out.reshape(-1, n) if n > 1 else out

    def clip(self, name):
        a = next(x for x in self.g["animations"] if x["name"] == name)
        cur, end = {}, 0.0
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]
            t = self.read(s["input"])
            cur[(c["target"]["node"], c["target"]["path"])] = (t, self.read(s["output"]))
            end = max(end, float(t[-1]))
        return cur, end

    def pose(self, cur, t):
        """Ma trận thế giới (xoay, vị trí) của mọi xương lúc t giây."""
        R, X = {}, {}
        for i in self.order:
            p, q = self.rest[i]
            for path in ("translation", "rotation"):
                if (i, path) in cur:
                    tt, v = cur[(i, path)]
                    k = int(np.clip(np.searchsorted(tt, t) - 1, 0, max(0, len(tt) - 2)))
                    u = float(np.clip((t - tt[k]) / max(1e-6, tt[min(k + 1, len(tt) - 1)] - tt[k]), 0, 1))
                    a, b = v[k].astype(float), v[min(k + 1, len(tt) - 1)].astype(float)
                    if path == "rotation" and a @ b < 0:
                        b = -b
                    r = a + (b - a) * u
                    p, q = (r, q) if path == "translation" else (p, r)
            up = self.parent.get(i)
            r0, x0 = (R[up], X[up]) if up is not None else (np.eye(3), np.zeros(3))
            R[i], X[i] = r0 @ mat(q), r0 @ p + x0
        return {self.names[i]: (R[i], X[i]) for i in self.order}


def leg_fk(root, hip_at, up, low):
    knee = hip_at + root @ up @ np.array([0, -L1, 0])
    return knee, knee + root @ up @ low @ SHIN


def trunk(src, P):
    """Hướng thân và đầu của bản gốc so với tư thế gốc."""
    D = [ortho(P[n][0] @ src.bind[n][:3, :3].T) for n in ("spine_01", "spine_02", "spine_03", "Head")]
    return ortho(D[0] + D[1] + D[2]), D[3]


def level(src):
    """Rig gốc đứng yên mà thân đã chúi, đầu đã cúi ~12°: đo ở Idle để trừ đi (đứng yên = thân thẳng, mắt nhìn ngang)."""
    cur, end = src.clip("Idle_Loop")
    v = [[pitch(m) for m in trunk(src, src.pose(cur, end * i / 8))] for i in range(8)]
    a = np.mean(v, 0)
    return tilt(-(a[0] - 2.0)), tilt(-(a[1] - 1.0))


def retarget(src, P, k, lvl):
    """Tư thế gốc P (một khung) → (vị trí hông, 13 góc xoay cục bộ) của người mẫu kênh; k = tỉ lệ chân kênh / chân gốc."""
    B = src.bind
    limbs = [f"{b}_{s}" for s in "lr" for b in ("upperarm", "lowerarm", "thigh", "calf", "foot")]
    D = {n: P[n][0] @ B[n][:3, :3].T for n in ("pelvis", *limbs)}
    D = {n: ortho(m) for n, m in D.items()}
    root = D["pelvis"]
    torso, face = trunk(src, P)
    torso, face = torso @ lvl[0], face @ lvl[1]
    out = {"root": root, "torso": root.T @ torso, "head": torso.T @ face}
    mid = (P["thigh_l"][1] + P["thigh_r"][1]) / 2  # giữa hai khớp háng
    at = k * mid + root @ np.array([0, 0.04, 0])
    for s, side, tag in (("r", -1, "L"), ("l", 1, "R")):  # bên trái của kênh nằm ở −x, là bên phải của rig gốc
        z = turn(np.array([0, -1.0, 0]), B[f"lowerarm_{s}"][:3, 3] - B[f"upperarm_{s}"][:3, 3])
        z2 = turn(np.array([0, -1.0, 0]), B[f"hand_{s}"][:3, 3] - B[f"lowerarm_{s}"][:3, 3])
        up, low = D[f"upperarm_{s}"] @ z, D[f"lowerarm_{s}"] @ z2
        out[f"sh{tag}"], out[f"el{tag}"] = torso.T @ up, up.T @ low
        # bàn chân: giữ góc xoay gốc; đế giày cách đất đúng bằng khoảng cách (đã thu theo tỉ lệ) của bàn chân gốc
        foot, X, bf = D[f"foot_{s}"], P[f"foot_{s}"][1], B[f"foot_{s}"][:3, 3]
        ball = B[f"ball_{s}"][:3, 3]
        rel = [np.array([0, -bf[1], -0.05]), np.array([ball[0] - bf[0], -bf[1], ball[2] - bf[2]])]
        gap = max(0.0, min((X + foot @ r)[1] for r in rel))  # mũi giày kênh cứng: không cho chìm xuống đất
        mine = [foot @ HEEL, foot @ BALL]
        tip = X + foot @ rel[1]
        ank = np.array([k * tip[0] - mine[1][0], k * gap - min(m[1] for m in mine), k * tip[2] - mine[1][2]])
        hip = at + root @ np.array([side * 0.085, -0.04, 0])
        d = ank - hip
        n = min(float(np.linalg.norm(d)), (L1 + L2) * 0.9995)
        d = unit(d)
        hinge = D[f"thigh_{s}"] @ np.array([1.0, 0, 0])  # trục gập gối: trục ngang của đùi gốc
        x = unit(hinge - d * (hinge @ d))
        fwd = np.cross(d, x)  # hướng đầu gối nhô ra
        if fwd @ (D[f"thigh_{s}"] @ np.array([0, 0, 1.0])) < 0:
            fwd = -fwd
        c = np.clip((L1**2 + n * n - L2**2) / (2 * L1 * n), -1, 1)
        dir1 = d * c + fwd * np.sqrt(1 - c * c)
        knee = hip + dir1 * L1
        thigh = np.stack([x, -dir1, np.cross(x, -dir1)], 1)
        v = thigh.T @ (hip + d * n - knee)
        a = np.arctan2(-v[2], -v[1]) - np.arctan2(-SHIN[2], -SHIN[1])  # quay quanh trục x
        ca, sa = np.cos(a), np.sin(a)
        low = np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
        out[f"hip{tag}"], out[f"knee{tag}"], out[f"foot{tag}"] = root.T @ thigh, low, (thigh @ low).T @ foot
    return at, [out[j] for j in JOINTS]


def convert(src, rm, name, loop, fps, upper):
    cur, end = src.clip(name)
    k = (L1 + L2 - HEEL[1]) / src.bind["thigh_l"][1, 3]  # khớp háng khi đứng thẳng: kênh / gốc
    n, lvl = max(2, round(end * fps)), level(src)
    ts = [end * i / n for i in range(n if loop else n + 1)]
    P, Q = [], []
    for t in ts:
        at, rot = retarget(src, src.pose(cur, t), k, lvl)
        if upper:
            rot = [rot[0] @ rot[1], *rot[2:7]]  # không lấy hông → thân tính theo mặt đất
        q = [quat(m) for m in rot]
        if Q:
            q = [b if a @ b >= 0 else -b for a, b in zip(Q[-1], q)]  # cùng nửa cầu với khung trước để nội suy đường ngắn
        P.append(at)
        Q.append(q)
    a, stop = rm.clip(name)
    step = (rm.pose(a, stop)["root"][1] - rm.pose(a, 0.0)["root"][1]) * k
    d = {
        "fps": round(n / end, 4),
        "n": len(ts),
        "loop": loop,
        **(
            {"upper": True}
            if upper
            else {"stride": round(float(step[2]), 4), "pos": [round(float(v), 4) for p in P for v in p]}
        ),
        "rot": [round(float(v) * 10000) for q in Q for j in q for v in j],
    }
    return d


def feet(d):
    """Kiểm bằng khung xương kênh → mảng [khung, chân, (đế giày cách đất, z của ức bàn chân trên mặt đất đứng yên)]."""
    R = np.array(d["rot"], float).reshape(d["n"], 13, 4) / 10000
    X = np.array(d["pos"]).reshape(-1, 3)
    out = []
    for i in range(d["n"]):
        m = [mat(q) for q in R[i]]
        row = []
        for side, j in ((-1, 7), (1, 10)):
            _, ank = leg_fk(m[0], X[i] + m[0] @ np.array([side * 0.085, -0.04, 0]), m[j], m[j + 1])
            f = m[0] @ m[j] @ m[j + 1] @ m[j + 2]
            heel, ball = ank + f @ HEEL, ank + f @ BALL
            row.append((min(heel[1], ball[1]), ball[2] + d["stride"] * i / d["n"]))
        out.append(row)
    return np.array(out)


def slip(d):
    """Chân trụ (ức bàn chân chạm đất ở hai khung liền nhau) trượt nhanh nhất bao nhiêu m/s."""
    f = feet(d)
    down = (f[1:, :, 0] < 0.004) & (f[:-1, :, 0] < 0.004)
    v = np.abs(f[1:, :, 1] - f[:-1, :, 1]) * d["fps"]
    return float(np.percentile(v[down], 90)) if down.any() else 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("glb")
    ap.add_argument("root_motion_glb")
    a = ap.parse_args()
    src, rm = Glb(a.glb), Glb(a.root_motion_glb)
    out = {
        "_doc": "Sinh bởi scripts/import_mocap.py, không sửa tay. pos: hông (m); rot: mỗi khung 13 khớp (upper: 6 khớp)"
        " × [x,y,z,w] × 10000.",
        "_source": "Universal Animation Library (Quaternius), CC0 1.0 — https://quaternius.com/packs/universalanimationlibrary.html",
        "joints": list(JOINTS),
        "clips": {},
    }
    for k, (name, loop, fps, upper) in CLIPS.items():
        d = out["clips"][k] = convert(src, rm, name, loop, fps, upper)
        if upper:
            print(f"  {k:<12} {d['n']:>3} khung · thân trên")
            continue
        low = feet(d)[:, :, 0].min(1) * 100
        print(
            f"  {k:<12} {d['n']:>3} khung · {d['stride']:+.2f} m/vòng · giày thấp nhất {low.min():+.1f}…{low.max():+.1f} cm"
            f" · chân trụ trượt {slip(d):.2f} m/s"
        )
    lines = [f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in out["clips"].items()]
    head = {k: v for k, v in out.items() if k != "clips"}
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(
            json.dumps(head, ensure_ascii=False, indent=1)[:-2] + ',\n "clips": {\n  ' + ",\n  ".join(lines) + "\n }\n}\n"
        )
    load_json(OUT, {})["clips"]
    print(f"{os.path.relpath(OUT, ROOT)} · {os.path.getsize(OUT) // 1024} KB")


if __name__ == "__main__":
    main()
