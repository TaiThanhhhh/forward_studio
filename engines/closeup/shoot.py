"""D-055 — trường quay nhiều góc máy: người diễn bằng `act.Actor`, mỗi góc máy là một đường lướt riêng, có thể ở trong phòng hoặc ở hẳn bên trong cơ thể.

spec["act"]  = {"base": "SIT", "keys": [[khung phim, tên tư thế | dict, số khung]], "dangle": [[bên, từ, tới]]}
spec["cams"] = [{"stage": "room" | tunnel.STAGES, "keys": [{"f", "pos", "look", "lens", "focus", "fstop", "roll"}]}]
  pos, look, focus = [x, y, z] mét (phòng) hoặc toạ độ hành lang; hoặc ["ankleL", dx, dy, dz] = khớp của người tại mốc đó cộng độ lệch.
Mọi khung tính theo cả phim nên hành động, nhịp tim, xung thần kinh liền mạch qua ranh giới câu."""
import math

import act
import bpy
import clips_body as B
import figure as F
import inner
import inside
import lens
import numpy as np
import rig as R
import sets
import tunnel
import world
from mathutils import Euler, Matrix, Vector

AT = {"head": ("head", Vector((0, -0.12, 1.50))), "eyes": ("head", Vector((0, -0.16, 1.518))), "chest": ("chest", Vector((0, -0.10, 1.22))), "belly": ("spine", Vector((0, -0.12, 0.98)))}
for _q in "RL":
    AT |= {f"knee{_q}": (f"shin{_q}", act.J[f"knee{_q}"]), f"calf{_q}": (f"shin{_q}", act.J[f"knee{_q}"].lerp(act.J[f"ankle{_q}"], 0.4)), f"ankle{_q}": (f"foot{_q}", act.J[f"ankle{_q}"]),
           f"ball{_q}": (f"foot{_q}", act.J[f"ball{_q}"]), f"hand{_q}": (f"hand{_q}", act.J[f"ha{_q}"]), f"thigh{_q}": (f"thigh{_q}", act.J[f"hip{_q}"].lerp(act.J[f"knee{_q}"], 0.6))}


def spline(ts, vs, t):
    """Đường cong tự nhiên qua các mốc: vận tốc và gia tốc liên tục nên máy lướt không giật. Hai mốc = lướt đều."""
    ts, vs = np.asarray(ts, float), np.asarray(vs, float)
    n = len(ts)
    if n == 1:
        return vs[0]
    h = np.maximum(np.diff(ts), 1e-6)
    a, b = np.eye(n), np.zeros_like(vs)
    for i in range(1, n - 1):
        a[i, i - 1:i + 2] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
        b[i] = 6 * ((vs[i + 1] - vs[i]) / h[i] - (vs[i] - vs[i - 1]) / h[i - 1])
    m = np.linalg.solve(a, b)
    i = int(np.clip(np.searchsorted(ts, t) - 1, 0, n - 2))
    x, y = ts[i + 1] - t, t - ts[i]
    if t > ts[-1] or t < ts[0]:                                                    # ngoài hai đầu: đi tiếp với đúng vận tốc cuối
        e, i = (n - 1, n - 2) if t > ts[-1] else (0, 0)
        v = (vs[i + 1] - vs[i]) / h[i] + (h[i] * (m[i] + 2 * m[i + 1]) / 6 if e else -h[i] * (2 * m[i] + m[i + 1]) / 6)
        return vs[e] + v * (t - ts[e])
    return (m[i] * x ** 3 + m[i + 1] * y ** 3) / (6 * h[i]) + (vs[i] / h[i] - m[i] * h[i] / 6) * x + (vs[i + 1] / h[i] - m[i + 1] * h[i] / 6) * y



class Set:
    def __init__(self, frames, spec, samples):
        self.start = spec.get("start") or 0
        self.spec, self.frames = spec, frames
        self.sc = R.reset(max(frames) + 2, samples=samples)
        self.night = self.sc.world
        self.cams = sorted(spec["cams"], key=lambda c: c["keys"][0]["f"])
        self.kits, self.stages = {}, {}
        self.film = world.film(spec["film"]).STAGES if spec.get("film") else {}

    def live(self, f):
        """Góc máy đang quay ở khung f của cảnh."""
        g = f + self.start
        return max((i for i, c in enumerate(self.cams) if c["keys"][0]["f"] <= g + 0.01), default=0)

    # ---------------------------------------------------------------- dựng
    def build(self):
        if self.spec.get("real") is not None:                                               # D-068: hộp trong đạo cụ bo tròn thật
            import props_kit  # noqa: PLC0415
            props_kit.SOFT = True
        used = sorted({self.live(f) for f in self.frames})
        self.span = {i: [f for f in self.frames if self.live(f) == i] for i in used}
        R.CUTS = {fs[-1] for i, fs in self.span.items() if self.live(fs[-1] + 1) != i} | set(self.spec.get("cuts") or ())
        a = self.spec.get("act") or {}
        keys = [(k[0], getattr(act, k[1]) if isinstance(k[1], str) else k[1], k[2]) for k in a.get("keys") or []]
        total = int(self.spec.get("total") or self.frames[-1] + self.start + 1)
        for stage in sorted({self.cams[i]["stage"] for i in used}, key=lambda s: s != "room"):   # người trước: tên vật liệu của người không bị trùng
            had = set(bpy.data.objects)
            if stage in self.film:
                s = self.stages[stage] = world.Stage(self.spec, stage, [f for i in used if self.cams[i]["stage"] == stage for f in self.span[i]])
                self.film[stage](s)
            elif stage == "room":
                self.room(act.Actor, a, keys, total)
            else:
                fr = [f for i in used if self.cams[i]["stage"] == stage for f in self.span[i]]
                tunnel.STAGES[stage](self.spec, list(range(min(fr), max(fr) + 1)))
            self.kits[stage] = self._own(set(bpy.data.objects) - had, stage)
            for ob in set(bpy.data.objects) - had:                                 # trả lại tên "kay:rig", "kay:skin"… cho sân khấu sau: đồ gắn theo tên không bám nhầm người của sân khấu trước
                if ":" in ob.name:
                    for m in {q.material for q in ob.material_slots if q.material and ":" in q.material.name and "/" not in q.material.name}:
                        m.name = f"{stage}/{m.name}"
                    ob.name = f"{stage}/{ob.name}"
            for m in bpy.data.materials:                                           # vật liệu chỉ đúng với một sân khấu (nắng gợn theo giờ, nước đục): đổi tên để sân khấu sau không dùng lại
                if m.get("own") and "/" not in m.name:
                    m.name = f"{stage}/{m.name}"
                m["seen"] = True
        self.rides = {}
        for i in used:
            self._camera(i)
        for i in used:                                                             # bụi, tàn lửa sát ống kính nở thành đĩa trắng: bỏ
            c = self.cams[i]["stage"]
            lens.clear(self.shot[i], self.span[i], [o for o in self.kits[c].objects if o.get("grain")])
        for own, rows in self.rides.values():                                      # thân người xem: một dãy khoá cho mọi góc máy của sân khấu
            fr = sorted(rows)
            own.me.rotation_mode = "QUATERNION"
            R.bake(own.me, "", [rows[f] for f in fr], fr)
        sc = self.sc
        sc.cycles.transparent_max_bounces = 48
        sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.45
        sc.render.motion_blur_position = "START"                                   # nhoè về phía trước: khung đầu của góc mới không dính góc cũ
        sc.view_settings.exposure = float(self.spec.get("exposure", 0.0))
        R.bloom(sc)
        R.settle(list(bpy.data.objects))
        if self.spec.get("real") is not None:                                               # D-068: người bớt nhựa, chỉ phim có bật
            import real  # noqa: PLC0415
            real.dress(look=self.spec["real"])
        return sc

    def _own(self, obs, name):
        col = bpy.data.collections.new(name)
        self.sc.collection.children.link(col)
        for ob in obs:
            for c in list(ob.users_collection):
                if not c.get("keep"):                                              # nhóm dùng để đặt bản sao đám đông thì giữ nguyên
                    c.objects.unlink(ob)
            col.objects.link(ob)
        return col

    def cue(self, f):
        """Ngay trước khi vẽ khung f: đúng máy, đúng sân khấu."""
        i = self.live(f)
        self.sc.camera = self.shot[i]
        for name, col in self.kits.items():
            col.hide_render = name != self.cams[i]["stage"]
            for c in col.children:
                c.hide_render = False
        for k, col in self.lamps.items():
            col.hide_render = k != i
        own = self.stages.get(self.cams[i]["stage"])
        self.sc.render.motion_blur_shutter = own.shutter if own else 0.45
        self.sc.world = own.world if own and own.world else self.night
        self.sc.view_settings.exposure = float(self.spec.get("exposure", 0.0)) + (own.exposure if own else 0.0)
        dark = self.cams[i]["stage"] != "room"
        if own:
            return
        self.sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.0015, 0.001, 1) if dark else (*R.DEEP, 1)

    # ---------------------------------------------------------------- phòng có người
    def room(self, actor, a, keys, total):
        K, who = self.spec, self.spec.get("hero") or {}
        tone = R.hexlin(who["skin"]) if who.get("skin") else (0.68, 0.390, 0.270)
        end = max(self.frames)
        xray = any(K.get(k) and max(inside.value(K[k], f) for f in self.frames) > lo for k, lo in (("wave", -0.01), ("knee", 0.005)))
        arm = F.build(tone, B.bone_mat(), inside.nerve_mat(K, end + 1) if xray else None, inside.brain_mat(K), side=K.get("side", "R"))
        for part in ("shirt", "shorts"):
            if who.get(part):
                F.dye(part, R.hexlin(who[part]))
        if who.get("hair"):
            F.dye("hairdo", R.hexlin(who["hair"]))
        base = {**getattr(act, a.get("base", "SIT")), **{k: v for k, v in (a.get("start") or {}).items()}}
        man = actor(arm, base, keys, total, dangle=[tuple(d) for d in a.get("dangle") or []])
        lo, hi = min(self.frames) - 1, end + 1
        man.bake(list(range(lo, hi + 1)), self.start)
        self.man = man
        deep = [ob for ob in bpy.data.objects if ob.name.startswith(("bone_", "flesh_", "organ_")) or ob.name == "brain"]
        if xray:
            inner.alive(self.frames, self.start)
            seen = [f for f in self.frames if inside.value(inside.keys(K, "knee"), f) > 0.01] or [self.frames[0]]
            D = man.solve(seen[len(seen) // 2] + self.start)
            q = K.get("side", "R")
            inside.apply(K, D[f"shin{q}"] @ (act.J[f"knee{q}"] + Vector((0, 0.045, 0))), end + 1)
        else:
            inside.numb(bpy.data.materials["skin"], K)
            inside.prick(bpy.data.materials["skin"], K, end + 1)
            for ob in deep:
                bpy.data.objects.remove(ob)
        had = set(bpy.data.objects)
        room, lamps = sets.SETS[self.spec["set"]]
        room(0.0, seat=0.407)
        lamps(0.0, self.start, total)
        self.props = set(bpy.data.objects) - had

    # ---------------------------------------------------------------- máy quay
    def spot(self, v, g, stage):
        if stage in self.stages:
            return self.stages[stage].spot(v, g)
        if isinstance(v[0], str):
            bone, p = AT[v[0]]
            if not hasattr(self, "man"):
                raise ValueError("mốc theo khớp chỉ dùng trong phòng")
            return self.man.solve(int(round(g)))[bone] @ p + Vector(v[1:])
        if stage == "room":
            return Vector(v)
        c = tunnel.line(v[0]) if stage != "axon" else np.array([v[0], 0, 0])
        return Vector((v[0], c[1] + v[1], c[2] + v[2]))

    @staticmethod
    def _rel(k, name):
        v = k.get(name) or k["look"]
        return (v[0], [float(q) for q in v[1:]] or [0.0, 0.0, 0.0]) if isinstance(v[0], str) else (None, [float(q) for q in v])

    def _ride(self, own, rows, ts, f, soft=0, stick=0.0):
        """Các mốc bám vật chuyển động: tại mỗi khung, gốc = vị trí thật của vật lúc đó; giữa hai mốc bám hai vật khác nhau thì hoà dần."""
        def base(a):                                                               # soft=n: gốc = trung bình ±n khung, máy trôi theo người mà không nảy theo bước chân
            pts = [own.spot([a, 0, 0, 0], f + self.start + d) for d in range(-soft, soft + 1)]
            return (sum(pts, Vector((0.0, 0.0, 0.0))) / len(pts)).lerp(pts[soft], stick)   # stick: phần nhún được giữ lại, cao thì cả hậu cảnh rung theo
        at = [base(a) + Vector(d) if a else Vector(d) for a, d in rows]
        return Vector(spline(ts, at, f))

    @staticmethod
    def _body(ms, j, own, seen, t):
        """Thân của người xem ở khung j: đúng chỗ của mắt, hướng trễ vài khung cho có sức nặng, ít chúi hơn đầu."""
        fwd = sum((ms[max(0, j - q)].to_3x3() @ Vector((0, 0, -1)) for q in range(5)), Vector()) / 5
        turn = Vector((fwd.x, fwd.y, fwd.z * 0.5)).to_track_quat("Y", "Z").to_matrix().to_4x4()
        k = own.me_scale if seen else 1e-6
        return Matrix.Translation(ms[j].translation + Vector((0, 0, 0.05 * own.me_scale * math.sin(t * 24)))) @ turn @ Matrix.Scale(k, 4)

    def _camera(self, i):
        c, stage = self.cams[i], self.cams[i]["stage"]
        ts = [k["f"] - self.start for k in c["keys"]]
        if any(b <= a for a, b in zip(ts, ts[1:], strict=False)):
            raise ValueError(f"góc máy {i}: các mốc phải đi tới theo thời gian, đang là {ts}")
        pos = [self.spot(k["pos"], k["f"], stage) for k in c["keys"]]
        look = [self.spot(k["look"], k["f"], stage) for k in c["keys"]]
        focus = [self.spot(k["focus"], k["f"], stage) if k.get("focus") else q for k, q in zip(c["keys"], look, strict=True)]
        num = lambda name, d: [[float(k.get(name, d))] for k in c["keys"]]  # noqa: E731
        lens, stop, roll = num("lens", 35), num("fstop", 2.8), num("roll", 0)
        cd = bpy.data.cameras.new(f"cam{i}")
        cam = bpy.data.objects.new(f"cam{i}", cd)
        self.sc.collection.objects.link(cam)
        cam.rotation_mode, cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = "QUATERNION", "VERTICAL", 36, 0.004, 100
        fr = list(range(self.span[i][0] - 1, self.span[i][-1] + 2))
        own = self.stages.get(stage)
        if own:
            cd.clip_start, cd.clip_end = own.near, own.far
        ms, k = [], (own.hand if own else 1.0 if stage == "room" else 0.45) * float(c.get("hand", 1.0))
        glue = own and any(isinstance(q[n][0], str) for q in c["keys"] for n in ("pos", "look", "focus") if q.get(n))
        if glue:                                                                   # máy đi theo vật đang chạy: độ lệch lướt êm, còn gốc bám đúng từng khung
            raw = {n: [self._rel(k_, n) for k_ in c["keys"]] for n in ("pos", "look", "focus")}
        cd.dof.use_dof, unit = True, own.unit if own else 1.0
        for f in fr:
            t = (f + self.start) / 30
            sway = Vector((math.sin(t * 1.13) + 0.5 * math.sin(t * 2.31 + 1), math.sin(t * 0.97 + 2), math.sin(t * 1.41 + 4) + 0.4 * math.sin(t * 2.9))) * 0.0026 * k * unit   # máy cầm tay rất nhẹ
            p, q, w = (Vector(spline(ts, v, f)) for v in (pos, look, focus)) if not glue else (self._ride(own, raw[n], ts, f, int(c.get("soft", 0)), float(c.get("stick", 0.0))) for n in ("pos", "look", "focus"))
            p += sway
            r = math.radians(float(spline(ts, roll, f)[0]) + 0.25 * k * math.sin(t * 0.83))
            ms.append(Matrix.Translation(p) @ (q - p).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ Euler((0, 0, r)).to_matrix().to_4x4())
            cd.lens = float(spline(ts, lens, f)[0])
            cd.dof.focus_distance, cd.dof.aperture_fstop = max(0.01, (w - p).length), max(0.7, float(spline(ts, stop, f)[0])) / unit
            for path in ("lens", "dof.focus_distance", "dof.aperture_fstop"):
                cd.keyframe_insert(path, frame=f)
        if fr[-2] in R.CUTS:                                                       # máy bám vật mà vật nhảy ở chỗ cắt: đứng yên, đừng lao theo
            ms[-1] = ms[-2]
        R.bake(cam, "", ms, fr, scale=False)
        if own and own.__dict__.get("glass"):                                      # vật quét qua ống kính ở chỗ nối hai câu
            import joins  # noqa: PLC0415
            joins.attach(own, ms, fr, self.start)
        if own and own.me:
            rows = self.rides.setdefault(stage, (own, {}))[1]
            for j, f in enumerate(fr):
                if f not in rows or f in self.span[i]:
                    rows[f] = self._body(ms, j, own, c.get("me", True), (f + self.start) / 30)
        self.shot = {**getattr(self, "shot", {}), i: cam}
        self.lamps = getattr(self, "lamps", {})
        if stage != "room" and (not own or own.inside):
            had = set(bpy.data.objects)
            tunnel.headlight(ms, fr, float(c.get("lamp", 1.0)))
            self.lamps[i] = self._own(set(bpy.data.objects) - had, f"lamp{i}")
