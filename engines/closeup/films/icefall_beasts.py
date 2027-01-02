"""Con vật của phim `icefall`: con chó của người bị nạn và con hải cẩu trườn lên tảng băng."""
import math

import animals_kit as AK
import bpy
import habit_beast as HB
import numpy as np
import places_kit as P
import props as Q
import rig as R
from mathutils import Vector


def _coat(p):
    """Lông chó chăn cừu: lưng đen, ngực, mõm và bốn chân trắng, má nâu."""
    x, y, z = p.T
    stp = HB._stp
    c = np.tile(np.array((0.020, 0.018, 0.020)), (len(p), 1)) + 0.012 * stp(z, 0.45, 0.58)[:, None]
    white = np.maximum.reduce([stp(-z, -0.17, -0.10), stp(-y, 0.16, 0.25) * stp(-z, -0.62, -0.50) * (z > 0.24), stp(-y, 0.47, 0.50), np.exp(-(x / 0.010) ** 2) * (y < -0.38) * (z > 0.66), (y > 0.49) * 1.0])
    tan = np.exp(-(((np.abs(x) - 0.050) / 0.018) ** 2 + ((z - 0.672) / 0.020) ** 2)) * (y < -0.40) + 0.8 * stp(-z, -0.30, -0.19) * (1 - stp(-z, -0.17, -0.10))
    c = c * (1 - 0.85 * np.clip(tan, 0, 1)[:, None]) + np.array((0.30, 0.13, 0.045)) * 0.85 * np.clip(tan, 0, 1)[:, None]
    return c * (1 - white[:, None]) + np.array((0.74, 0.71, 0.66)) * white[:, None]


def dog(S, at, yaw, rows, watch=None, **kw):
    """Con chó của phim (bộ lông riêng). Trả về con vật, chưa dựng mặt: gọi HB.dog_face(b) sau khi S.ghost đã trả về."""
    old = HB.DOG
    HB.DOG = {**old, "color": _coat}
    try:
        return HB.dog(S, at, yaw, rows, watch, **kw)
    finally:
        HB.DOG = old


def tug(barks, f0):
    """Dáng chó kéo căng dây rồi chồm lên sủa ở các khung `barks`."""
    lean = {**HB.STAND, "C": (0, -0.115, 0.415), "cr": (9, 0, 0), "H": (0, 0.215, 0.445), "hr": (7, 0, 0), "A": (0, -0.415, 0.640), "hd": (0, -1, 0.02), "WR": (-0.095, -0.245, 0.078), "WL": (0.090, -0.165, 0.078), "tail": (26, 8, 4)}
    up = {**lean, "C": (0, -0.135, 0.445), "cr": (-2, 0, 0), "A": (0, -0.430, 0.705), "hd": (0, -1, 0.34), "hr": (11, 0, 0)}
    rows = [(f0 - 20, lean)]
    for b in barks:
        rows += [(b - 5, {**lean, "A": (0, -0.395, 0.625)}), (b, up), (b + 7, lean)]
    return rows


def collar(S, b, color=(0.42, 0.030, 0.022)):
    """Vòng cổ đỏ; trả về hàm điểm móc dây ở gáy."""
    k = Q.Kit()
    web, steel = Q.fabric("collar_web", color, 500), Q.col("collar_ring", (0.55, 0.55, 0.57), metal=1.0, rough=0.25)
    c, ax = Vector((0, -0.262, 0.545)), Vector((0, -0.66, 0.75)).normalized()
    q = ax.to_track_quat("Z", "Y").to_matrix()
    a = np.linspace(0, math.tau, 48, endpoint=False)
    rows = [[tuple(c + q @ Vector((r * math.cos(t), r * 1.10 * math.sin(t), h))) for t in a] for h, r in ((-0.013, 0.108), (-0.011, 0.113), (0.011, 0.113), (0.013, 0.108))]
    k.grid(rows, web, wrap=True)
    hook = c + q @ Vector((0, 0.128, 0))
    k.ball(tuple(hook), 0.010, steel, 12)
    b.wear(k.ob("dog_collar"), "neck")
    return hook


# ================================================================ hải cẩu
SPINE = [(0, -0.78, 0.20), (0, -0.52, 0.20), (0, -0.20, 0.22), (0, 0.18, 0.22), (0, 0.52, 0.17), (0, 0.84, 0.12)]


def _hide():
    """Da hải cẩu ướt: lưng xám sẫm, bụng nhạt, đốm vòng."""
    def make(n):
        m, nt, p = R._nodes(n)
        v = R._coords(nt)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(v, sep.inputs[0])
        belly = P._m(nt, "MULTIPLY_ADD", sep.outputs["Z"], -6.0, 1.35, clamp=True)
        c = P._mix(nt, belly, (0.085, 0.082, 0.085), (0.42, 0.40, 0.37))
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 17
        nt.links.new(v, vo.inputs["Vector"])
        d = P._m(nt, "ADD", vo.outputs["Distance"], P._m(nt, "MULTIPLY", R._noise(nt, v, 30, 4, 0.6), 0.25))
        ring = P._m(nt, "SUBTRACT", 1.0, P._m(nt, "MULTIPLY", P._m(nt, "ABSOLUTE", P._m(nt, "SUBTRACT", d, 0.42)), 9.0), clamp=True)
        c = P._mix(nt, P._m(nt, "MULTIPLY", ring, 0.55), c, (0.34, 0.33, 0.32))
        nt.links.new(c, p.inputs["Base Color"])
        p.inputs["Roughness"].default_value, p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.42, 0.55, 0.16
        R._bump(nt, p, R._noise(nt, R._coords(nt, (1, 0.12, 1)), 420, 4, 0.6), 0.5, 0.0016)
        return m
    return Q.mat("seal_hide", make)


def seal(S, root, wave):
    """Hải cẩu dài 1,7 m, đầu về −y, bụng ở z = 0. root(khung) → Matrix; wave(khung, đốt) = góc uốn thêm của đốt (radian)."""
    balls = [((0, -0.20, 0.215), 1.0, (0.215, 0.34, 0.205)), ((0, 0.10, 0.215), 1.0, (0.225, 0.36, 0.208)), ((0, 0.42, 0.165), 1.0, (0.155, 0.28, 0.150)), ((0, -0.50, 0.205), 1.0, (0.145, 0.20, 0.140)),
             ((0, -0.735, 0.235), 1.0, (0.100, 0.120, 0.094)), ((0, -0.835, 0.212), 1.0, (0.058, 0.060, 0.046)), ((0.026, -0.868, 0.204), 1.0, (0.030, 0.028, 0.026)), ((-0.026, -0.868, 0.204), 1.0, (0.030, 0.028, 0.026))]
    tubes = [([(0, 0.55, 0.15), (0, 0.72, 0.125), (0, 0.84, 0.115)], 0.085, [1.0, 0.72, 0.55])]
    for x in (-1, 1):
        for j in range(5):                                                         # vây trước: bàn rộng năm ngón; vây sau chụm về phía sau
            a = math.radians(18 + 15 * j)
            tip = (x * (0.19 + 0.20 * math.sin(a)), -0.34 + 0.05 * j - 0.10 * math.cos(a), 0.026)
            tubes.append(([(x * 0.150, -0.30 + 0.035 * j, 0.115), (x * 0.205, -0.33 + 0.038 * j, 0.055), tip], 0.030, [1.0, 0.95, 0.55]))
            tubes.append(([(x * 0.030, 0.80, 0.115), (x * (0.055 + 0.012 * j), 0.92, 0.10 + 0.010 * (j - 2)), (x * (0.060 + 0.030 * j), 1.06 - 0.012 * abs(j - 2), 0.085 + 0.006 * j)], 0.026, [1, 0.85, 0.45]))
    ob = AK._fused("seal_body", balls, tubes, _hide(), 0.0095, 10)
    hub = bpy.data.objects.new("seal_hub", None)
    bpy.context.scene.collection.objects.link(hub)
    AK.bend(S, ob, SPINE, wave, hub)
    S.move(hub, root)
    head = Q.Kit()
    wet = Q.col("seal_eye", (0.006, 0.005, 0.005), rough=0.03, coat=1.0)
    for x in (-1, 1):
        head.ball((x * 0.060, -0.800, 0.258), 0.0225, wet, 20)
        for i in range(9):                                                         # ria
            y0, z0 = -0.872 + 0.004 * (i % 3), 0.198 + 0.006 * (i // 3)
            head.tube([(x * 0.045, y0, z0), (x * (0.085 + 0.004 * i), y0 - 0.016, z0 - 0.006), (x * (0.125 + 0.005 * i), y0 - 0.010, z0 - 0.026 - 0.002 * i)], 0.0009, Q.col("whisker", (0.72, 0.68, 0.60), rough=0.4), radii=[1, 0.8, 0.3])
    head.ball((0, -0.893, 0.226), 1.0, Q.col("seal_nose", (0.018, 0.015, 0.015), rough=0.22, coat=0.6), 16, (0.022, 0.012, 0.013))
    face = head.ob("seal_face")
    arm = ob.modifiers["rig"].object
    rest_ = arm.data.bones["b0"].matrix_local.copy()

    def stuck(g):                                                                  # mắt mũi theo đúng đốt đầu đã uốn
        bpy.context.scene.frame_set(int(round(g - S.start)))
        return root(g) @ arm.pose.bones["b0"].matrix @ rest_.inverted()
    S.move(face, stuck)
    return ob


__all__ = ["collar", "dog", "seal", "tug"]
