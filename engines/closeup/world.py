"""D-057 — sân khấu của một phim Blender. Mỗi phim có `engines/closeup/films/<key>.py` với STAGES = {"tên": hàm(S)}.

Hàm nhận `S` (Stage) và dựng mọi thứ quanh gốc toạ độ (mét, sàn z = 0, người mặc định quay mặt về −y). Thứ tự bắt buộc:

    def moon(S):
        S.person("hero", base=moves.STAND, keys=[(S.f("C02", "dropped"), {...}, 8)], look={...}, at=(0, 0, 0), yaw=0)
        S.track("hammer", lambda g: Vector(...))      # điểm để máy quay bám: "@hammer"
        if S.ghost:                                   # chỉ đang tính chỗ của mặt người: người và track xong là đủ
            return
        ... dựng đồ, đèn, trời, chuyển động của vật ...

S.frames  khung (theo câu đang dựng) mà sân khấu này phải có chuyển động; S.film = cùng dãy đó theo khung của cả phim.
S.f(câu, từ | u, nth)  → khung của cả phim lúc từ đó bắt đầu;  S.l(...) → khung theo câu đang dựng (dùng để đặt keyframe).
Mọi chuyển động tính bằng hàm của khung phim rồi `S.move(ob, hàm)`: chạy lại khung nào cũng ra đúng hình đó."""
import importlib
import os
import sys

import act
import bpy
import figure as F
import rig as R
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))


def film(key):
    """Mã dựng hình riêng của phim."""
    path = os.path.join(HERE, "films")
    if path not in sys.path:
        sys.path.insert(0, path)
    return importlib.import_module(key)


class Pose(act.Actor):
    """Chỉ giải khớp lớn, không dựng nhân vật: dùng khi tính chỗ của mặt."""

    def _digits(self, *_a, **_k):
        return None


class Stage:
    def __init__(self, spec, name, frames, ghost=False):
        self.spec, self.name, self.ghost = spec, name, ghost
        self.start, self.total = int(spec.get("start") or 0), int(spec["total"])
        self.frames = sorted({int(f) + d for f in frames for d in (-1, 0, 1)})
        self.film = [f + self.start for f in self.frames]
        self.people, self.tracks, self.solved, self.crowd = {}, {}, {}, set()
        self.world, self.exposure, self.far, self.near, self.hand, self.inside = None, 0.0, 400.0, 0.01, 1.0, False
        self.shutter = 0.45                                                        # phần khung hình màn trập mở; người chạy thì 0.18 cho rõ mặt
        self.unit = 1.0                                                            # số đơn vị cho "một mét của máy quay": sân khấu 1 đơn vị = 1 mm đặt 40 thì rung tay, độ nhoè ăn theo cỡ đó
        self.me, self.me_scale = None, 1.0                                         # thân của chính người xem (look POV): đi theo mắt máy; góc máy đặt me=False thì ẩn

    # ---------------------------------------------------------------- thời gian
    def f(self, shot, when=0.0, nth=1):
        rows = self.spec["marks"][shot]                                            # {"at": khung đầu câu, "n": số khung, "words": [[từ, khung]]}
        if not isinstance(when, str):
            return rows["at"] + float(when) * max(1, rows["n"] - 1)
        hit = [f for w, f in rows["words"] if w == plain(when)]
        if len(hit) < nth:
            raise KeyError(f"{shot}: không có từ '{when}' (có: {' '.join(w for w, _f in rows['words'])})")
        return hit[nth - 1]

    def l(self, shot, when=0.0, nth=1):  # noqa: E743
        return self.f(shot, when, nth) - self.start

    # ---------------------------------------------------------------- người
    def person(self, name, *, base, keys=(), look=None, at=(0, 0, 0), yaw=0.0, root=None, drive=None, dangle=(), seed=7, size=1.0, extra=False):
        """Một người. keys = [(khung phim, {kênh: giá trị}, số khung)]. look = trang phục (xem wardrobe.py). root = hàm(khung phim) → Matrix khi người di chuyển.

        extra = người nền: lưới nhẹ, không tính chỗ của mặt. Trả về Actor; `S.bone(name, "handR", khung phim)` = ma trận thế giới của xương."""
        if extra:
            self.crowd.add(name)
        self.__dict__.setdefault("worn", {})[name] = {k: v for k, v in {**(look or {}), "size": round(size, 3)}.items() if k != "xray"}
        put = Matrix.Translation(Vector(at)) @ Matrix.Rotation(yaw * 0.017453292519943295, 4, "Z") @ Matrix.Scale(size, 4)
        if root:
            s0 = root(self.film[0]).to_scale().x if self.film else 1.0
            where = (lambda g: root(g) @ Matrix.Scale(size, 4)) if size != 1.0 and abs(s0 - 1.0) < 1e-3 else (lambda g: root(g))
        else:
            where = lambda _g: put
        ks = sorted(((int(round(k[0])), k[1], k[2]) for k in keys), key=lambda k: k[0])
        if self.ghost:
            man = Pose(None, base, ks, self.total, seed=seed, dangle=dangle, drive=drive, root=where)
        else:
            import shoulders  # noqa: PLC0415
            import wardrobe  # noqa: PLC0415
            had = set(bpy.data.objects)
            arm = (wardrobe.extra if extra else wardrobe.build)(look or {})
            for ob in [q for q in set(bpy.data.objects) - had if q.type == "MESH" and q.vertex_groups]:
                shoulders.follow(ob)
                if ob.name.startswith("skin"):
                    shoulders.hinge(ob)
            man = act.Actor(arm, base, ks, self.total, seed=seed, dangle=dangle, drive=drive, root=where)
            man.bake(self.frames, self.start)
            for ob in set(bpy.data.objects) - had:                                 # người sau không đụng tên, vật liệu của người trước
                ob.name = f"{name}:{ob.name}"
                for m in {q.material for q in ob.material_slots if q.material and ":" not in q.material.name}:
                    m.name = f"{name}:{m.name}"
        self.people[name] = man
        return man

    def bone(self, name, bone, g):
        """Ma trận thế giới đưa điểm của dáng đứng gốc (figure.J) tới chỗ của nó ở khung phim g."""
        man, key = self.people[name], (name, int(round(g)))
        if key not in self.solved:
            self.solved[key] = man.solve(key[1])
        return man.root(key[1]) @ self.solved[key][bone]

    def joint(self, name, joint, g):
        """Vị trí thế giới của một khớp: eyes head chest belly knee calf ankle ball hand thigh + R/L."""
        import shoot  # noqa: PLC0415
        bone, p = shoot.AT[joint]
        return self.bone(name, bone, g) @ p

    # ---------------------------------------------------------------- vật
    def track(self, name, fn):
        """fn(khung phim) → Vector. Máy quay, tiêu điểm bám bằng "@name"."""
        self.tracks[name] = fn

    def move(self, ob, fn, *, scale=False):
        """fn(khung phim) → Vector | Matrix 4×4, ghi keyframe cho mọi khung của sân khấu."""
        ms = [q if isinstance(q, Matrix) else Matrix.Translation(q) for q in (fn(g) for g in self.film)]
        ob.rotation_mode = "QUATERNION"
        R.bake(ob, "", ms, self.frames, scale=scale)
        return ob

    def value(self, owner, path, fn, index=-1):
        """Keyframe một thuộc tính số: S.value(đèn.data, "energy", lambda g: ...)."""
        for g, f in zip(self.film, self.frames, strict=True):
            v = fn(g)
            if index >= 0:
                getattr(owner, path)[index] = v
            else:
                setattr(owner, path, v)
            owner.keyframe_insert(path, index=index, frame=f)

    def clip(self, name, **kw):
        """Dùng lại một cận cảnh có sẵn (clips_body, clips_sport, clips_things) làm sân khấu; máy quay của nó bị bỏ."""
        import clips_body  # noqa: PLC0415
        import clips_sport  # noqa: PLC0415
        import clips_things  # noqa: PLC0415
        fn = {**clips_body.CLIPS, **clips_things.CLIPS, **clips_sport.CLIPS}[name]
        had = set(bpy.data.objects)
        fn(max(self.frames) + 2, **kw)
        new = [ob for ob in bpy.data.objects if ob not in had]
        for ob in [q for q in new if q.type == "CAMERA"]:
            bpy.data.objects.remove(ob)
        return [q for q in bpy.data.objects if q not in had]

    # ---------------------------------------------------------------- trời, ánh sáng nền
    def sky(self, color=(0.02, 0.03, 0.05), strength=1.0):
        """Nền một màu. Trời thật (dải màu, nắng, HDRI) nằm ở places.py và gán vào S.world."""
        w = bpy.data.worlds.new(f"{self.name}_sky")
        w.use_nodes = True
        bg = w.node_tree.nodes["Background"]
        bg.inputs[0].default_value, bg.inputs[1].default_value = (*color, 1), strength
        self.world = w
        return w

    def spot(self, v, g):
        """[x, y, z] | ["hero.eyes", dx, dy, dz] | ["@hammer", dx, dy, dz] → Vector ở khung phim g."""
        if not isinstance(v[0], str):
            return Vector(v)
        off = Vector(v[1:]) if len(v) > 1 else Vector()
        if v[0].startswith("@"):
            return Vector(self.tracks[v[0][1:]](g)) + off
        name, joint = v[0].split(".")
        return self.joint(name, joint, g) + off


def plain(word):
    return "".join(c for c in word.lower() if c.isalnum())


__all__ = ["F", "Stage", "film", "plain"]
