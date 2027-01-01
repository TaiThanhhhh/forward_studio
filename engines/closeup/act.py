"""D-055 — diễn xuất: thân người chạy bằng cơ chế thật chứ không nội suy góc khớp.

- Bàn chân, cổ tay có đích trong không gian; đầu gối, khuỷu tự suy ra (hai đoạn xương) nên chân không trượt, không lún.
- Mọi chuyển động qua lò xo có quán tính: có đà, có vọt nhẹ rồi lắng; mắt đi trước, đầu theo sau, thân sau cùng.
- Luôn có nhịp thở, lắc trọng tâm rất nhẹ, chớp mắt, bàn chân vắt đung đưa theo nhịp tim như ngoài đời.

Đơn vị mét, sàn z = 0, người quay mặt về −y. Tư thế là dict, chỉ ghi thứ thay đổi; khoá = (khung, tư thế, số khung để tới nơi)."""
import math

import figure as F
import numpy as np
import rig as R
from mathutils import Euler, Matrix, Quaternion, Vector

J, SOLE = F.J, 0.078                                                              # cổ chân cao hơn gan bàn chân 7,8 cm
UP = Vector((0, 0, 1))


class Spring:
    """Lò xo bậc hai: f = tần số (Hz), z = tắt dần (<1 thì vọt nhẹ), r = đáp ứng đầu (âm = lấy đà ngược)."""

    def __init__(self, x, f, z=0.8, r=0.0):
        w = 2 * math.pi * f
        self.k1, self.k2, self.k3 = z / (math.pi * f), 1 / (w * w), r * z / w
        self.x, self.y, self.v = np.array(x, float), np.array(x, float), np.zeros(len(x))

    def step(self, x, dt):
        x = np.asarray(x, float)
        dx, self.x = (x - self.x) / dt, x
        k2 = max(self.k2, dt * dt / 2 + dt * self.k1 / 2, dt * self.k1)
        self.y = self.y + dt * self.v
        self.v = self.v + dt * (x + self.k3 * dx - self.y - self.k1 * self.v) / k2
        return self.y


SPRING = {"pel": (1.7, 0.85, 0.2), "pelr": (1.6, 0.8, 0.2), "sp": (1.6, 0.72, 0.0), "ch": (1.5, 0.68, -0.2), "ft": (3.4, 0.72, 0.6), "ftr": (2.6, 0.55, 0.0), "toe": (3.2, 0.5, 0.0),
          "ha": (2.6, 0.8, 0.5), "had": (2.8, 0.75, 0.3), "hap": (2.8, 0.75, 0.3), "curl": (3.0, 0.7, 0.0), "on": (2.6, 0.95, 0.3), "look": (2.0, 0.72, 0.3), "headr": (1.7, 0.65, 0.0),
          "splay": (2.0, 0.8, 0.0), "elb": (2.0, 0.8, 0.0), "face": (4.5, 0.75, 0.3)}
FACE = ("brow", "tilt", "knit", "skew", "shut", "squint", "smile", "sad", "grin", "jaw", "lift",
        "smirk", "sneer", "wink", "wide", "puff", "press", "pucker", "funnel", "chin", "stretch", "jawx")


def spring_of(name):
    base = name[:-1] if name[-1] in "RL" and name not in FACE else name
    return SPRING.get("face" if name in FACE else base, (2.4, 0.8, 0.2))


def ease(u):
    """Gia tốc bằng 0 ở hai đầu (min-jerk), đúng kiểu tay chân người đưa tới đích."""
    u = min(1.0, max(0.0, u))
    return u * u * u * (10 - 15 * u + 6 * u * u)


def flat(v):
    return [float(v)] if isinstance(v, (int, float)) else [float(x) for x in v]


class Actor:
    def __init__(self, arm, base, keys, total, seed=7, dangle=(), drive=None, root=None):
        """base = tư thế đầy đủ lúc bắt đầu; keys = [(khung, {đổi}, số khung)]. dangle = [(bên, khung đầu, khung cuối)] chân đang treo.

        drive = {kênh: hàm(khung phim) → (trọng số 0..1, giá trị)}: chuyển động tính bằng công thức (bước chạy, đạp xe, tay bám vật),
        đè lên tư thế theo trọng số. root = hàm(khung phim) → Matrix 4×4: người đi trong thế giới; mọi kênh vẫn tính trong hệ của người."""
        self.arm, self.total, self.dangle = arm, total, dangle
        self.drive, self.root = dict(drive or {}), root or (lambda _f: Matrix())
        self.base = {k: flat(v) for k, v in {**dict.fromkeys(FACE, 0.0), **base}.items()}
        self.tracks = {k: [(0, v, 1)] for k, v in self.base.items()}
        for f, pose, dur in sorted(keys, key=lambda q: (int(q[0]), q[2] > 0)):
            for k, v in pose.items():
                if k not in self.tracks:
                    raise KeyError(f"tư thế không có '{k}'")
                self.tracks[k].append((int(f), flat(v), dur))
        self.rnd = R.rng(seed)
        self.sim = self._run()

    def want(self, k, f):
        """Đích của kênh k tại khung f: đi từ chỗ đang tới, không nhảy khi khoá mới cắt ngang khoá cũ."""
        rows = self.tracks[k]
        x = np.array(rows[0][1])
        for i in range(1, len(rows)):
            at, v, dur = rows[i]
            if f < at:
                break
            end = min(f, rows[i + 1][0]) if i + 1 < len(rows) else f
            x = x + (np.array(v) - x) * (ease((end - at) / dur) if dur else 1.0)
        return x

    def _run(self, sub=4):
        sp = {k: Spring(v, *spring_of(k)) for k, v in self.base.items()}
        out, dt = {k: [] for k in sp}, 1 / 30 / sub
        for f in range(-30, self.total + 2):                                       # chạy trước một giây cho lò xo lắng
            want = {k: self.want(k, max(0, f)) for k in sp}
            for k, s in sp.items():
                if any(at == f and dur == 0 for at, _v, dur in self.tracks[k][1:]):  # đổi ngay (máy đang ở chỗ khác): lò xo bắt đầu lại từ tư thế mới
                    s.x, s.y, s.v = want[k].copy(), want[k].copy(), np.zeros(len(want[k]))
                for _ in range(sub):
                    y = s.step(want[k], dt)
                if f >= 0:
                    out[k].append(y.copy())
        return {k: np.array(v) for k, v in out.items()}

    def at(self, k, f):
        v = self.sim[k][min(max(int(f), 0), len(self.sim[k]) - 1)]
        if k in self.drive:
            w, x = self.drive[k](f)
            v = v if w <= 0 else v * (1 - w) + np.array(flat(x)) * w
        return v + self.plus(k, f) if "+" + k in self.drive else v

    def plus(self, k, f):
        """Phần cộng thêm: drive["+kênh"] = hàm → (trọng số, độ lệch). Dùng cho nhịp thở, đổi chân trụ, run, liếc mắt chồng lên mọi tư thế."""
        w, x = self.drive["+" + k](f) if "+" + k in self.drive else (0.0, 0.0)
        return np.array(flat(x)) * w

    def opt(self, k, f):
        """Kênh không bắt buộc (moves.py dùng): `mtpR/L` = độ gập ngón chân lên khi nhón gót, `polR/L` = hướng khuỷu tay trong hệ của ngực. Không có thì None."""
        if k in self.sim:
            return 1.0, self.at(k, f)
        if k not in self.drive:
            return 0.0, None
        w, x = self.drive[k](f)
        return w, np.array(flat(x))

    # ------------------------------------------------------------ giải tư thế một khung
    def solve(self, f):
        g, t, D = (lambda k: self.at(k, f)), f / 30, {}
        breath, sway = math.sin(t * math.tau / 3.9), (math.sin(t * 0.83 + 1) + 0.6 * math.sin(t * 1.37))
        rot = lambda p, y, r: Euler((math.radians(p), math.radians(r), math.radians(y)), "XYZ").to_matrix()  # noqa: E731 — cúi+, quay trái+, nghiêng+
        pr = g("pelr")
        pel = rot(pr[0], pr[1], pr[2] + 0.35 * sway)
        D["pelvis"] = self._bone(Vector(g("pel")) + pel @ (J["pelvis"] - F.HIP), pel, "pelvis")
        s, c = g("sp"), g("ch")
        D["spine"] = self._bone(D["pelvis"] @ J["waist"], pel @ rot(s[0] - 0.3 * breath, s[1], s[2] - 0.4 * sway), "waist")
        chest = D["spine"].to_3x3() @ rot(c[0] - 0.9 * breath, c[1], c[2] - 0.3 * sway)
        D["chest"] = self._bone(D["spine"] @ J["chest"], chest, "chest")
        self._head(D, f, t)
        for q in "RL":
            self._leg(D, q, f, t)
        for q in "RL":
            self._arm(D, q, f, t)
        return D

    @staticmethod
    def _bone(head, m, joint):
        return Matrix.Translation(head) @ m.to_4x4() @ Matrix.Translation(-J[joint])

    def _angles(self, D, target):
        v = D["chest"].to_3x3().inverted() @ (Vector(target) - D["chest"] @ Vector((0, -0.14, 1.518)))
        return math.degrees(math.atan2(v.x, -v.y)), math.degrees(math.atan2(v.z, math.hypot(v.x, v.y)))

    def _head(self, D, f, t):
        yaw, pitch = self._angles(D, self.at("look", f))
        e = self.at("headr", f)
        yaw, pitch = max(-68, min(68, yaw * 0.86)), max(-46, min(34, pitch * 0.80))
        nod, turn, roll = -pitch + e[0] + 0.7 * math.sin(t * 1.9), yaw + e[1] + 0.8 * math.sin(t * 0.71 + 2), e[2] + 0.7 * math.sin(t * 1.1)
        on, own = self.opt("hd", f) if hasattr(self, "sim") else (0.0, None)                                                # chuyển động thật: đầu đi theo người quay, mắt vẫn theo `look`
        if on:
            nod, turn, roll = (a + (float(b) - a) * on for a, b in zip((nod, turn, roll), own, strict=True))
        rot = lambda k: Euler((math.radians(nod * k), math.radians(roll * k), math.radians(turn * k)), "XYZ").to_matrix()  # noqa: E731
        neck = D["chest"].to_3x3() @ rot(0.45)
        D["neck"] = self._bone(D["chest"] @ J["neck"], neck, "neck")
        D["head"] = self._bone(D["neck"] @ J["head"], neck @ rot(0.55), "head")

    def _leg(self, D, q, f, t):
        hip, ank = D["pelvis"] @ J[f"hip{q}"], Vector(self.at(f"ft{q}", f))
        p, y, r = self.at(f"ftr{q}", f)
        for side, a, b in self.dangle:                                             # mạch đập ở khoeo làm bàn chân vắt nhún theo nhịp tim
            if side == q and a < f < b:
                on, beat = F._st((f - a) / 20) * F._st((b - f) / 12), (f % 27) / 27
                kick = math.exp(-((beat - 0.12) / 0.09) ** 2) - 0.35 * math.exp(-((beat - 0.42) / 0.12) ** 2)
                ank = ank + Vector((0, -0.007, 0.006)) * kick * on
                p += (2.2 * kick + 2.0 * math.sin(t * 1.15)) * on
                y += 2.2 * math.sin(t * 0.77 + 1) * on
        l1, l2 = (J[f"knee{q}"] - J[f"hip{q}"]).length, (J[f"ankle{q}"] - J[f"knee{q}"]).length
        x = -1 if q == "R" else 1
        splay = math.radians(float(self.at(f"splay{q}", f)[0]))
        tall = F._st((D["pelvis"].to_3x3() @ UP).z / 0.5)                          # nằm sấp, lộn đầu: gối chỉ theo phía trước của hông
        pole = D["pelvis"].to_3x3() @ Vector((x * math.sin(splay), -math.cos(splay), 0.0)) + UP * (0.9 * tall)
        on, own = self.opt(f"kpl{q}", f)                                           # hướng gối thật của người quay
        pole = pole.normalized().lerp(Vector(own), on) if on else pole
        knee = two_bone(hip, ank, l1, l2, pole)
        d, s = (knee - hip).normalized(), (ank - knee).normalized()
        front = -(s - d * s.dot(d))
        front = front if front.length > 0.05 else pole
        a, b, c = J[f"hip{q}"], J[f"knee{q}"], J[f"ankle{q}"]
        D[f"thigh{q}"] = Matrix.Translation(hip) @ (F._frame(d, front) @ F._frame(b - a, F.FRONT).transposed()).to_4x4() @ Matrix.Translation(-a)
        D[f"shin{q}"] = Matrix.Translation(knee) @ (F._frame(s, d - s * d.dot(s) if front is not pole else pole) @ F._frame(c - b, F.FRONT).transposed()).to_4x4() @ Matrix.Translation(-b)
        m = Euler((math.radians(p), math.radians(r), math.radians(y)), "XYZ").to_matrix()
        D[f"foot{q}"] = Matrix.Translation(ank) @ m.to_4x4() @ Matrix.Translation(-c)
        curl, (on, up) = float(self.at(f"toe{q}", f)[0]), self.opt(f"mtp{q}", f)
        roll = float(up[0]) * on if on else 0.0                                    # nhón gót: cả năm ngón ở lại mặt đất, chỉ gập ở khớp gốc
        self._digits(D, "t", q, f"foot{q}", lambda k, i: (curl * (26 if k else 34) + 2.0 * math.sin(t * 1.3 + k), Vector((1, 0, 0))), roll)

    def _arm(self, D, q, f, t):
        x = -1 if q == "R" else 1
        wrist = Vector(self.at(f"ha{q}", f))
        on, d, palm = float(self.at(f"on{q}", f)[0]), Vector(self.at(f"had{q}", f)), Vector(self.at(f"hap{q}", f))
        if on > 0.001:                                                             # bám vào chân: `at{q}` = (bên chân, đoạn, dọc 0..1, ra trước, ra ngoài)
            side, seg, along, out, lat = self.at(f"at{q}", f)
            leg, joint = "L" if side > 0 else "R", ("hip", "knee") if seg < 0.5 else ("knee", "ankle")
            bone = D[f"{'thigh' if seg < 0.5 else 'shin'}{leg}"]
            a, b = J[f"{joint[0]}{leg}"], J[f"{joint[1]}{leg}"]
            wrist = wrist.lerp(bone @ (a + (b - a) * along + F.FRONT * out + Vector((lat, 0, 0))), min(1.0, on))
        wrist = clear_trunk(D["chest"], wrist, d)
        l2 = (J[f"wr{q}"] - J[f"el{q}"]).length
        e = math.radians(float(self.at(f"elb{q}", f)[0]))
        pole, (k, own) = Vector((x * math.sin(e), 0.55, -math.cos(e))), self.opt(f"pol{q}", f)
        pole = D["chest"].to_3x3() @ (pole.normalized().lerp(Vector(own), k) if k else pole)
        on_, more = self.opt(f"clv{q}", f)                                         # `clvR/L` = (nhún lên, đưa ra trước) cộng thêm, độ
        add = (float(more[0]) * on_, float(more[1]) * on_) if on_ else (0.0, 0.0)
        D[f"clav{q}"], s, elbow, wrist = reach_arm(D["chest"], q, wrist, pole, *add)
        u, w = (elbow - s).normalized(), (wrist - elbow).normalized()
        front = w - u * w.dot(u)
        up_ = F._frame(u, front if front.length > 0.05 else palm) @ F._frame(J[f"el{q}"] - J[f"sh{q}"], F.FRONT).transposed()
        D[f"arm{q}"] = Matrix.Translation(s) @ up_.to_4x4() @ Matrix.Translation(-J[f"sh{q}"])
        rest = F._frame(J[f"wr{q}"] - J[f"el{q}"], F.FRONT).transposed()
        bent, turned = F._frame(w, u * -1 + w * u.dot(w)) @ rest, F._frame(w, palm) @ rest
        fore = bent.to_quaternion().slerp(turned.to_quaternion(), 0.62).to_matrix()   # cẳng tay xoay theo bàn tay hơn nửa đường: cổ tay không bị vắt
        D[f"fore{q}"] = Matrix.Translation(elbow) @ fore.to_4x4() @ Matrix.Translation(-J[f"el{q}"])
        hand = F._frame(d, palm) @ F._frame(J[f"ha{q}"] - J[f"wr{q}"], F.FRONT).transposed()
        D[f"hand{q}"] = Matrix.Translation(elbow + w * l2) @ hand.to_4x4() @ Matrix.Translation(-J[f"wr{q}"])
        c, thumb = float(self.at(f"curl{q}", f)[0]), x
        bend = (62, 72, 44)
        self._digits(D, "f", q, f"hand{q}", lambda k, i: ((c * bend[i] * (0.80 + 0.09 * k) + 1.5 * math.sin(t * 0.9 + k), None) if k else (c * (16, 26, 26)[i], Vector((0.25, 0, thumb * -0.9)))))

    def _digits(self, D, kind, q, parent, bend, roll=0.0):
        """Gập từng đốt quanh trục riêng của ngón (vuông góc với ngón và lòng bàn tay)."""
        bones = self.arm.data.bones
        for k in range(5):
            up = D[parent]
            for i in range(3):
                b = bones.get(f"{kind}{k}{i}{q}")
                if not b:
                    break
                deg, axis = bend(k, i)
                if kind == "t" and i:
                    deg *= -0.35 if deg < 0 else 0.55
                deg -= 0 if i else roll
                a, d = b.head_local, (b.tail_local - b.head_local).normalized()
                axis = axis or d.cross(F.FRONT).normalized()
                turn = Quaternion(axis, math.radians(deg)).to_matrix().to_4x4()
                up = D[b.name] = up @ Matrix.Translation(a) @ turn @ Matrix.Translation(-a)

    # ------------------------------------------------------------ mặt
    def face(self, frames):
        out, blink = {k: [] for k in (*FACE, "gx", "gy")}, self._blinks()
        for f in frames:
            for k in FACE:
                out[k].append(float(self.at(k, f)[0]))
            D = self.solve(f)
            aim = (self.at("look", f) if "look" in self.drive else self.want("look", max(0, f)) + self.plus("look", f)) + self.plus("eyes", f)
            v = D["head"].to_3x3().inverted() @ (Vector(aim) - D["head"] @ Vector((0, -0.14, 1.518)))   # mắt tới trước, đầu theo sau
            i = f // 11
            dart = (math.sin(i * 12.9898) * 43758.5453 % 1 - 0.5, math.sin(i * 78.233) * 43758.5453 % 1 - 0.5)
            out["gx"].append(0.62 * math.tanh((math.atan2(v.x, -v.y) / 0.62 + 0.10 * dart[0]) / 0.62))        # xa hơn nữa thì con ngươi khuất sau mí, mắt chỉ còn lòng trắng
            out["gy"].append(0.36 * math.tanh((-math.atan2(v.z, math.hypot(v.x, v.y)) / 0.55 + 0.07 * dart[1]) / 0.36))
            out["shut"][-1] = max(out["shut"][-1] - 0.16, blink(f), 0.45 * max(0.0, out["gy"][-1]) - 0.16)   # nhìn xuống thì mí hạ theo
            out["wide"][-1] += 0.22 * (1 - min(1.0, max(0.0, out["shut"][-1])))    # mí trên của mẫu quét hơi sụp: mở mắt tỉnh táo hơn
        return out

    def _blinks(self):
        at, f = [], 22
        while f < self.total:
            at.append(f)
            f += int(self.rnd.uniform(52, 120))
        at += [k[0] + 2 for k in self.tracks["look"][1:]]                          # đổi hướng nhìn thì thường chớp mắt
        curve = {-1: 0.45, 0: 1.0, 1: 0.95, 2: 0.55, 3: 0.2}
        return lambda f: max((curve.get(f - a, 0.0) for a in at), default=0.0)

    # ------------------------------------------------------------ ghi vào khung xương
    def bake(self, frames, start=0):
        """frames = khung của cảnh; start = khung đầu của cảnh trong phim. Trả về các ma trận để máy quay bám theo."""
        bones, solved = list(self.arm.data.bones), []
        bones = [b for b in bones if not b.name.startswith("lid")]                 # mí mắt do `figure.feel` điều khiển
        chans = {b.name: [] for b in bones}
        for f in frames:
            D = self.solve(f + start)
            solved.append(D)
            for b in bones:
                up = D[b.parent.name].inverted() if b.parent else Matrix()
                chans[b.name].append(b.matrix_local.inverted() @ up @ D[b.name] @ b.matrix_local)
        for n, ms in chans.items():
            self.arm.pose.bones[n].rotation_mode = "QUATERNION"
            R.bake(self.arm, f'pose.bones["{n}"].', ms, frames, scale=False)
        self.arm.rotation_mode = "QUATERNION"
        R.bake(self.arm, "", [self.root(f + start) for f in frames], frames, scale=True)
        F.feel(self.face([f + start for f in frames]), frames)
        return solved


def girdle(q, arm, far=0.8, up=0.0, fore=0.0):
    """D-070: xương đòn và bả vai đi theo cánh tay, trong hệ của ngực → Matrix 4×4 quanh khớp ức đòn.

    arm = hướng cánh tay trên trong hệ của ngực; far = tay duỗi bao nhiêu phần (với xa thì vai vươn theo). Người thật: 30° đầu gần như chỉ khớp vai
    xoay, sau đó cứ 2° ở khớp vai có chừng 1° ở bả vai; giơ thẳng lên đầu thì mỏm vai cao lên khoảng 5–6 cm. up, fore = độ cộng thêm."""
    x, a = (-1 if q == "R" else 1), arm.normalized()
    lift = math.degrees(math.acos(max(-1.0, min(1.0, -a.z))))
    high = 25.0 * F._st((lift - 25) / 135) + up
    side = max(0.0, a.x * x)                                                       # dang ngang: vai kéo về sau; đưa ra trước hoặc qua giữa ngực: vai vươn tới
    ahead = 13.0 * max(0.0, -a.y) * F._st((far - 0.55) / 0.42) + 9.0 * max(0.0, -a.x * x) - 7.0 * side * F._st((lift - 40) / 60) - 8.0 * max(0.0, a.y) + fore
    m = Matrix.Rotation(math.radians(ahead), 3, Vector((0, 0, -x))) @ Matrix.Rotation(math.radians(high), 3, Vector((0, -x, 0)))
    return Matrix.Translation(J[f"cl{q}"]) @ m.to_4x4() @ Matrix.Translation(-J[f"cl{q}"])


def reach_arm(chest, q, wrist, pole, up=0.0, fore=0.0):
    """Cả tay từ xương đòn tới cổ tay. Trả về (ma trận xương đòn, vai, khuỷu, cổ tay); xa quá tầm thì cổ tay dừng ở hết tầm với."""
    l1, l2 = (J[f"el{q}"] - J[f"sh{q}"]).length, (J[f"wr{q}"] - J[f"el{q}"]).length
    inv, s = chest.to_3x3().inverted(), chest @ J[f"sh{q}"]
    elbow = two_bone(s, wrist, l1, l2, pole)
    for _ in range(3):
        g = chest @ girdle(q, inv @ (elbow - s), (wrist - s).length / (l1 + l2), up, fore)
        s = g @ J[f"sh{q}"]
        elbow = two_bone(s, wrist, l1, l2, pole)
    far = wrist - s
    if far.length > 0.995 * (l1 + l2):
        wrist = s + far.normalized() * 0.995 * (l1 + l2)
    return g, s, elbow, wrist


def clear_trunk(chest, wrist, hand):
    """Cổ tay và lòng bàn tay không đi vào ngực, bụng: chỗ nào lọt trong ống thân (elip đo trên áo thun) thì đẩy vừa đủ ra mặt áo."""
    inv, out = chest.inverted(), Vector((0, 0, 0))
    for p, k in ((wrist, 1.0), (wrist + hand.normalized() * 0.075, 1.0)):
        v = inv @ p
        on = F._st((v.z - 0.80) / 0.06) * F._st((1.36 - v.z) / 0.06)
        r = math.hypot(v.x / 0.192, (v.y + 0.062) / 0.152)
        if on and 0.02 < r < 1:
            u = Vector((v.x / r - v.x, (v.y + 0.062) / r - (v.y + 0.062), 0)) * on * k
            out = u if u.length > out.length else out
    return wrist + chest.to_3x3() @ out


def two_bone(a, b, l1, l2, pole):
    """Khớp giữa của hai đoạn xương nối a → b, gập về phía `pole`."""
    d = b - a
    n = min(max(d.length, abs(l1 - l2) + 1e-4), 0.995 * (l1 + l2))
    d = d.normalized()
    k = (l1 * l1 + n * n - l2 * l2) / (2 * n)
    side = pole - d * pole.dot(d)
    return a + d * k + side.normalized() * math.sqrt(max(1e-8, l1 * l1 - k * k))


# ---------------------------------------------------------------- tư thế ngồi dùng chung (hông cao 0,505 m; thảm dày 1,8 cm)
SIT = {
    "pel": (0, 0.02, 0.505), "pelr": (-9, 0, 0), "sp": (5, 0, 0), "ch": (5, 0, 0), "look": (0.1, -2.2, 0.95), "headr": (0, 0, 0),
    "ftR": (-0.115, -0.44, 0.096), "ftrR": (0, -9, 0), "splayR": 7, "toeR": 0, "ftL": (0.115, -0.46, 0.096), "ftrL": (0, 9, 0), "splayL": 7, "toeL": 0,
    "haR": (-0.2, -0.3, 0.6), "hadR": (0.18, -1, -0.30), "hapR": (0.05, 0, -1), "elbR": 38, "curlR": 0.28, "onR": 1, "atR": (-1, 0, 0.66, 0.098, -0.012),
    "haL": (0.2, -0.3, 0.6), "hadL": (-0.18, -1, -0.30), "hapL": (-0.05, 0, -1), "elbL": 38, "curlL": 0.28, "onL": 1, "atL": (1, 0, 0.66, 0.098, 0.012),
}
# chân trái vắt qua gối phải: khoeo trái tì lên gối phải, cẳng buông chéo ra ngoài, mũi chân chúc xuống
CROSS = {"pel": (0.012, 0.025, 0.505), "pelr": (-11, -7, -3), "sp": (6, 4, 2), "ftR": (-0.045, -0.435, 0.096), "ftrR": (0, -4, 0), "splayR": 0, "ftL": (-0.235, -0.475, 0.262), "ftrL": (27, -22, 6),
         "splayL": -34, "toeL": 0.12}
OVER = {"ftL": (-0.02, -0.72, 0.55), "ftrL": (12, -8, 0), "splayL": -12, "pel": (0.0, 0.03, 0.505), "pelr": (-17, -3, -4), "ch": (8, 0, 0)}   # đỉnh cung: bàn chân lượn qua gối kia
