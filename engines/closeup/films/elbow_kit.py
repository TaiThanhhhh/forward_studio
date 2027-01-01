"""Đồ nghề của phim `elbow`: cánh tay đặt theo hướng xương (để cùi chỏ chạm đúng một điểm), từng ngón tay riêng, chỗ da nằm ngay trên dây thần kinh trụ."""
import math

import figure as F
import moves
import numpy as np
from mathutils import Matrix, Quaternion, Vector
from moves_core import A1, A2, trunk

J = F.J
JUNO = {"build": "woman", "skin": "#c08a64", "hair": "#20130c", "hairdo": "curly", "top": "tee:#3c7f8f", "bottom": "joggers:#a08a66", "shoes": "socks:#d9d2c2"}
# da ngay trên rãnh sau mỏm trong cùi chỏ, toạ độ dáng đứng gốc (tay phải); mỏm xương ở (-0.1777, -0.0684, 1.0485)
SPOT = Vector((-0.1765, -0.0470, 1.0440))


def ramp(g, a, b):
    u = min(1.0, max(0.0, (g - a) / max(1e-6, b - a)))
    return u * u * (3 - 2 * u)


def arm_keys(m, side, rows, clock=lambda g: g):
    """Cánh tay đi qua các mốc. rows = [(khung, {"u": hướng cánh tay, "w": hướng cẳng tay, "d": hướng bàn tay, "p": hướng lòng bàn tay})], hệ của người.

    Thay u, w bằng "at" (điểm THẾ GIỚI của giữa lòng bàn tay) và "pole" khi bàn tay phải chạm một vật."""
    pts = []
    for g, k in rows:
        c = trunk(m.pose(g))[2]
        s, d, p = c @ J[f"sh{side}"], Vector(k["d"]).normalized(), Vector(k["p"]).normalized()
        if "at" in k:
            v = m["root"](g).inverted() @ Vector(k["at"])
            wr, pole = moves.grip(v, d, p, side), Vector(k["pole"]).normalized()
        else:
            u, w = Vector(k["u"]).normalized(), Vector(k["w"]).normalized()
            wr, pole = s + u * A1 + w * A2, u
        pts.append((g, {"ha": tuple(wr), "pol": tuple(c.to_3x3().inverted() @ pole), "had": tuple(d), "hap": tuple(p)}))
    pas = moves.through(pts)
    way, q = lambda g: pas(clock(g)), side  # noqa: E731
    return m.but(q, **{f"ha{q}": lambda g: (1.0, Vector(way(g)["ha"])), f"pol{q}": lambda g: (1.0, Vector(way(g)["pol"])), f"had{q}": lambda g: (1.0, Vector(way(g)["had"]).normalized()),
                       f"hap{q}": lambda g: (1.0, Vector(way(g)["hap"]).normalized()), f"on{q}": lambda _g: (1.0, 0.0), f"curl{q}": lambda _g: (1.0, 0.3)})


#        ngón:     cái                trỏ                giữa               áp út               út        (gốc, giữa, đầu, xoè) độ
REST = np.array([(6, 8, 6, 0), (16, 22, 12, 1), (20, 26, 14, 0), (24, 30, 15, -1), (28, 32, 16, -3)], float)
STIFF = np.array([(-12, -4, -8, 16), (-9, 3, 1, 13), (-12, 2, 1, 2), (-10, 3, 1, -9), (-13, 2, 1, -21)], float)
OPEN = np.array([(0, 4, 4, 6), (4, 8, 4, 5), (5, 9, 5, 1), (6, 10, 5, -4), (7, 10, 5, -9)], float)


def hand_pose(S, who, q, fn):
    """Đặt từng đốt ngón sau khi người đã dựng. fn(khung) → mảng 5 × 4 như REST: gập (+ về phía lòng bàn tay) và xoè (+ về phía ngón cái)."""
    if S.ghost:
        return
    arm, x = S.people[who].arm, -1 if q == "R" else 1
    got = [np.asarray(fn(g), float) for g in S.film]
    for k in range(5):
        for i in range(3):
            b = arm.data.bones.get(f"f{k}{i}{q}")
            if not b:
                break
            inv = b.matrix_local.to_3x3().inverted()
            bend = Vector((0.25, 0, x * -0.9)) if k == 0 else (b.tail_local - b.head_local).normalized().cross(F.FRONT).normalized()
            pb, ax, out = arm.pose.bones[b.name], inv @ bend.normalized(), inv @ F.FRONT
            for a, f in zip(got, S.frames, strict=True):
                r = Quaternion(ax, math.radians(a[k][i]))
                if i == 0:
                    r = Quaternion(out, math.radians(x * a[k][3])) @ r
                pb.rotation_quaternion = r
                pb.keyframe_insert("rotation_quaternion", frame=f)


def mix(a, b, u):
    return a + (b - a) * u


def seq(rows):
    """Dáng bàn tay theo mốc: rows = [(khung, mảng, số khung chuyển sang)] → hàm(khung)."""
    def fn(g):
        out = np.asarray(rows[0][1], float)
        for f, a, n in rows[1:]:
            out = mix(out, np.asarray(a, float), ramp(g, f, f + n))
        return out
    return fn


def trim(S, who, reach=0.135, sides="RL", cut=0.125, slim=0.40):
    """Bỏ phần da nằm hẳn trong ống tay áo (tính từ khớp vai): giơ tay ngang thì mép da ấy lòi ra ở nách."""
    if S.ghost:
        return
    import bmesh  # noqa: PLC0415
    import bpy  # noqa: PLC0415
    for ob in bpy.data.objects:
        if ob.name.split("/")[-1] not in (f"{who}:skin", f"{who}:skin_w") or ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        lay = bm.verts.layers.float.get("arm")
        if lay:
            ax = {q: (J[f"sh{q}"], (J[f"el{q}"] - J[f"sh{q}"]).normalized()) for q in "RL"}
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if (abs(v.co.x) > 0.115 and 1.17 < v.co.z < 1.40) or v[lay] > 0.5 and ("R" if v.co.x < 0 else "L") in sides and (lambda a: (v.co - a[0]).dot(a[1]) < cut)(ax["R" if v.co.x < 0 else "L"])], context="VERTS")
            for v in bm.verts:                                                      # da ngay trong gấu tay áo: thu nhỏ vào trong để không chọc qua vải
                if v[lay] > 0.5 and ("R" if v.co.x < 0 else "L") in sides:
                    s, d = ax["R" if v.co.x < 0 else "L"]
                    u = (v.co - s).dot(d)
                    c = s + d * u
                    v.co = c + (v.co - c) * (slim + (1 - slim) * ramp(u, reach + 0.002, 0.216))
            bm.to_mesh(ob.data)
        bm.free()


def cuff(S, who, sides="RL"):
    """Mép da bị cắt trong ống tay dài lởm chởm: thu nhỏ dần đoạn da sát mép để mép ấy nấp sau cổ tay."""
    if S.ghost:
        return
    import bmesh  # noqa: PLC0415
    import bpy  # noqa: PLC0415
    for ob in bpy.data.objects:
        if ob.name.split("/")[-1] not in (f"{who}:skin", f"{who}:skin_w") or ob.type != "MESH":
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        lay = bm.verts.layers.float.get("arm")
        for q in sides if lay else ():
            s = J[f"el{q}"]
            d = (J[f"wr{q}"] - s).normalized()
            mine = [v for v in bm.verts if v[lay] > 0.5 and (v.co.x < 0) == (q == "R")]
            edge = max((v.co - s).dot(d) for v in mine if v.is_boundary and (v.co - s).dot(d) < (J[f"wr{q}"] - s).length + 0.01)
            for v in mine:
                u = (v.co - s).dot(d)
                c = s + d * u
                v.co = c + (v.co - c) * (0.45 + 0.55 * ramp(u, edge, edge + 0.022))
        bm.to_mesh(ob.data)
        bm.free()


def ulnar(d, p, q="R"):
    """Phía ngón út của bàn tay: d hướng ngón, p hướng lòng bàn tay."""
    return Vector(p).cross(Vector(d)).normalized() * (1 if q == "R" else -1)


def spot(S, who, g, p=SPOT):
    return S.bone(who, "armR", g) @ p


def solve(m, g):
    """Ma trận xương (thế giới) của động tác, tính trước khi người được dựng: để tay kia bám đúng vào cánh tay này."""
    import act  # noqa: PLC0415
    man = act.Actor.__new__(act.Actor)
    s = m.pose(g)
    c = trunk(s)[2]
    man.at = lambda k, _f: act.flat(s[k])
    man.opt = lambda k, _f: (1.0, act.flat(s[k])) if k in s else (0.0, None)
    man._digits = lambda *_a, **_k: None
    D = {"chest": c}
    man._arm(D, "R", g, 0.0)
    root = m["root"](g)
    return {k: root @ v for k, v in D.items()}


def tip(S, who, q, k, g):
    """Đầu ngón k (0 cái … 4 út), coi như ngón duỗi thẳng theo bàn tay."""
    return S.bone(who, f"hand{q}", g) @ TIPS[k]


TIPS = {4: Vector((-0.2230, -0.1750, 0.6830)), 3: Vector((-0.2495, -0.1865, 0.6695))}   # tay phải, dáng đứng gốc
_ = Matrix
