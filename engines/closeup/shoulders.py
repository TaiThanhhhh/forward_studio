"""D-070 — da và áo quanh vai đi theo cả xương đòn, không chỉ theo cánh tay.

Áo may chỉ biết "ngực" và "cánh tay", ranh giới gắt: giơ tay cao là vai lõm thành chữ V cạnh cổ. Ở đây phần ngực sát vai được chia cho xương đòn
(mỏm vai nhấc thì áo nhấc), và chỗ giáp ranh được trải rộng cho cơ vai gồ lên thay vì gãy. Làm lúc mặc đồ nên không phải may lại kho áo."""
import numpy as np
from figure import J, put_weights

SPREAD = 60                                                                        # số lượt trải trọng số theo cạnh lưới
STEP = 0.011                                                                       # mét: lưới dày thì mỗi lượt đi được ít hơn nên cần thêm lượt


def _st(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def hinge(ob, wide=0.026):
    """Khuỷu là bản lề: da chỉ chuyển từ cánh tay sang cẳng tay trong khoảng ±`wide` mét, dài hơn thì cả cánh tay cong như ống cao su."""
    names = {g.index: g.name for g in ob.vertex_groups}
    if "foreR" not in names.values():
        return
    table = {}
    for q in "RL":
        el, axis = J[f"el{q}"], (J[f"wr{q}"] - J[f"sh{q}"]).normalized()
        for v in ob.data.vertices:
            d = v.co - el
            if d.length < 0.15:
                w = {names[g.group]: g.weight for g in v.groups}
                both = w.get(f"arm{q}", 0.0) + w.get(f"fore{q}", 0.0)
                if both > 0.3:
                    k = float(_st((d.dot(axis) + wide) / (2 * wide)))
                    table[v.index] = {**w, f"arm{q}": both * (1 - k), f"fore{q}": both * k}
    if table:
        put_weights(ob, table)


def follow(ob, spread=SPREAD):
    """Sửa trọng số quanh hai vai của một lưới đã gắn xương (da, áo, lớp lót). Lưới không có nhóm ngực và cánh tay thì để nguyên."""
    names = {g.index: g.name for g in ob.vertex_groups}
    have = set(names.values())
    if "chest" not in have or not have & {"armR", "armL"}:
        return False
    n = len(ob.data.vertices)
    co = np.empty(n * 3)
    ob.data.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    edges = np.empty(len(ob.data.edges) * 2, int)
    ob.data.edges.foreach_get("vertices", edges)
    edges = edges.reshape(-1, 2)
    table, done = {}, False
    for q in "RL":
        sh, root = np.array(J[f"sh{q}"]), np.array(J[f"cl{q}"])
        side = np.sign(sh[0])
        box = (co[:, 0] * side > -0.02) & (np.linalg.norm(co - sh, axis=1) < 0.24)
        ids = np.nonzero(box)[0]
        if len(ids) < 20 or f"arm{q}" not in have:
            continue
        new = np.full(n, -1)
        new[ids] = np.arange(len(ids))
        keys = ["chest", f"clav{q}", f"arm{q}"]
        col = {k: i for i, k in enumerate(keys)}
        W, rest = np.zeros((len(ids), 3)), [{} for _ in ids]
        for r, i in enumerate(ids):
            for g in ob.data.vertices[int(i)].groups:
                k = names[g.group]
                if k in col:
                    W[r, col[k]] += g.weight
                elif g.weight > 0.002:
                    rest[r][k] = g.weight
        total = W.sum(1)
        p = co[ids]
        e = edges[box[edges[:, 0]] & box[edges[:, 1]]]
        a, b = new[e[:, 0]], new[e[:, 1]]
        length = np.linalg.norm(p[a] - p[b], axis=1).mean() if len(a) else STEP
        deg = np.bincount(a, minlength=len(ids)) + np.bincount(b, minlength=len(ids))
        arm = W[:, 2] / np.maximum(total, 1e-6)
        edge = _st((0.235 - np.linalg.norm(p - sh, axis=1)) / 0.07)                # mép vùng sửa: giữ nguyên trọng số cũ
        top = 0.35 + 0.65 * _st((p[:, 2] - sh[2] + 0.07) / 0.09)                   # mặt trên vai trải rộng, nách hẹp hơn
        for _ in range(int(min(400, spread * (STEP / max(length, 1e-4)) ** 2))):
            s = np.bincount(a, arm[b], len(ids)) + np.bincount(b, arm[a], len(ids))
            arm += (np.where(deg > 0, s / np.maximum(deg, 1), arm) - arm) * 0.8 * edge * top
        out = (p[:, 0] - root[0]) * side / max(1e-3, (sh[0] - root[0]) * side)     # 0 ở gốc xương đòn, 1 ở mỏm vai
        girdle = _st(out / 0.95) * _st((p[:, 2] - sh[2] + 0.17) / 0.15)
        old = W[:, 1] / np.maximum(total, 1e-6)
        clav = (1 - arm) * (girdle * edge + np.minimum(1, old / np.maximum(1 - W[:, 2] / np.maximum(total, 1e-6), 1e-6)) * (1 - edge))
        for r, i in enumerate(ids):
            if total[r] > 0.002:
                table[int(i)] = {**rest[r], "chest": total[r] * (1 - arm[r] - clav[r]), f"clav{q}": total[r] * clav[r], f"arm{q}": total[r] * arm[r]}
                done = True
    if done:
        put_weights(ob, table)
        for m in ob.modifiers:                                                     # kiểu xoay "giữ thể tích" làm vải dưới nách phồng thành hai bắp thịt giả
            if m.type == "ARMATURE":
                m.use_deform_preserve_volume = False
    return done
