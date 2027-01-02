"""Bàn làm việc ban đêm của phim `horse` (C13): chồng bảng kết quả, nhiệt kế cũ, cốc trà bốc hơi, ngón tay dò từng hàng dưới đèn bàn."""
import math

import beats
import bpy
import habit_home as HB
import horse_hill as HH
import moves
import numpy as np
import places_in as PI
import places_kit as P
import props as Q
import real
import rig as R
import tongue_archive as TA
from mathutils import Matrix, Vector
from props import Kit

V3, tau = Vector, math.tau
TOP = 0.745
DOC = {"build": "woman", "skin": "#8a5a3c", "hair": "#17100c", "hairdo": "bun", "top": "sweater:#3f6a62", "bottom": "trousers:#2b2e36", "shoes": "sneakers:#cfc8b8", "glasses": "#1c1410", "face": 31}
PAGE = V3((-0.05, 0.02, TOP + 0.004))                                              # tâm tờ giấy đang xem; khổ A4 dựng, chữ quay về người đọc
W_, H_ = 0.210, 0.297
ROW0, STEP = 0.0975, 0.01128                                                       # hàng đầu và khoảng cách hàng, tính từ mép trên tờ giấy (m)
THERMO = V3((0.46, 0.10, TOP))


def sheet_of(name, img, at, yaw=0.0, lift=0.0):
    """Một tờ giấy in, mép cong nhẹ. Người đọc ngồi phía +y quay mặt về −y nên đầu chữ hướng về −y."""
    n = 14
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n))
    c, s = math.cos(yaw), math.sin(yaw)
    x, y = -(u - 0.5) * W_, -(v - 0.5) * H_
    z = lift * (np.maximum(0, u - 0.7) / 0.3) ** 2 * (np.maximum(0, v - 0.6) / 0.4) ** 2 + 0.0008 * np.sin(u * 4 + yaw * 9)
    co = np.stack([at[0] + c * x - s * y, at[1] + s * x + c * y, at[2] + z], -1).reshape(-1, 3)
    i, j = (q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing="ij"))
    ob = R.mesh_from(name, co.tolist(), np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], 1).tolist(), TA.paper_mat(f"print_{img}", f"{img}.jpg", rough=0.8))
    return TA._uv(ob, u.ravel(), v.ravel())


def row_y(i):
    """Vị trí y của hàng thứ i trên tờ giấy (đầu trang ở phía −y)."""
    return PAGE.y - H_ / 2 + ROW0 + i * STEP


def trace(S):
    """Đầu ngón trỏ: rê dọc một hàng rồi nhấc nhẹ xuống hàng dưới, mỗi hàng một nhịp khác nhau."""
    a, hundreds, finish = S.f("C13", "checked"), S.f("C13", "hundreds"), S.f("C13", "finish")
    at = [a - 14, a - 2, a + 9, hundreds + 2, hundreds + 11, hundreds + 21, finish + 6, finish + 20, finish + 40]

    def fn(g):
        k = max(0, sum(g >= q for q in at) - 1)
        f0, f1 = at[k], at[min(k + 1, len(at) - 1)] if k + 1 < len(at) else at[k] + 20
        u = (g - f0) / max(1, f1 - f0)
        hop = beats.ease(u / 0.30)                                                 # nhấc về đầu hàng mới, rồi rê theo chữ
        slide = beats.ease((u - 0.25) / 0.75)
        x0, x1 = 0.072, -0.060
        x = (x1 + (x0 - x1) * hop if k else x0) + (x1 - x0) * slide
        y = row_y(3 + k) - (STEP * (1 - hop) if k else 0)
        return V3((PAGE.x + x, y, PAGE.z + 0.006 + 0.020 * math.sin(math.pi * hop) * (hop < 1) + 0.0008 * math.sin(g * 0.7)))
    return fn


def desk(S):
    a, weather, b = S.f("C13", 0), S.f("C13", "weather"), S.f("C13", 1.0)
    tip = trace(S)
    sit = moves.seat_pose(0.46, lean=20, look=(0.02, -0.50, 0.75))
    m = moves.stand("seated", pose=sit, at=(0.02, 0.50, 0), yaw=0, seed=4)
    m = HB.reach_tip(m, "R", tip, (0.30, -0.78, -0.50), (0.30, 0.45, -0.84), curl=0.16)
    flat = V3((0.20, 0.16, TOP + 0.024))
    # nhịp tay: tay trái nằm yên giữ giấy, tay phải viết theo trace()
    m = m.but("L", **moves.hand_on(lambda _g: flat, "L", had=(-0.35, -0.93, 0.02), hap=(0, 0, -1), root=m["root"], body=m.pose, curl=0.12, out=0.5))
    S.person("doc", look=DOC, keys=[(0, {**moves.mood("focus", 0.7), "look": (-0.05, -0.50, 0.75)}, 0), (weather - 8, {"look": (0.44, -0.40, 0.92), **moves.mood("curious", 0.8)}, 9)], **m)
    S.track("tip", tip)
    S.track("thermo", lambda _g: THERMO + V3((0, 0, 0.17)))
    S.track("mug", lambda _g: V3((-0.34, -0.05, TOP + 0.06)))
    if S.ghost:
        return
    P.begin(S, far=60, exposure=0.15)
    S.near = 0.01
    S.sky((0.010, 0.014, 0.030), 1.0)
    wood = Q.grain("desk_oak", (0.085, 0.040, 0.018), (0.22, 0.115, 0.052), scale=3, axis=(0.5, 8, 8), bump=0.2, dist=0.0006, rough=0.32, coat=0.5)
    wall, floor = P.plaster("desk_wall", (0.16, 0.19, 0.20)), P.planks("desk_floor", (0.09, 0.05, 0.026), (0.20, 0.12, 0.065))
    k = Kit()
    PI.shell(S, -2.2, 2.2, -1.7, 2.0, 2.7, wall, floor, windows=[("S", -1.1, 0.3, 0.95, 2.2, 2, 1)], skirting=wood, frame=wood)
    k.box((1.55, 0.80, 0.036), (0, -0.08, TOP - 0.018), wood, 0.006)
    for s in (-1, 1):
        k.box((0.40, 0.70, 0.68), (s * 0.55, -0.08, 0.35), wood, 0.008)
        for j in range(3):
            k.box((0.34, 0.012, 0.18), (s * 0.55, 0.276, 0.14 + 0.21 * j), wood, 0.006)
    k.ob("desk")
    sheet_of("page", "horse_results0", PAGE)
    sheet_of("under", "horse_results1", PAGE + V3((-0.055, 0.02, -0.0015)), 0.14)
    paper = Q.grain("paper_edge", (0.46, 0.42, 0.34), (0.72, 0.68, 0.58), scale=40, axis=(0.3, 0.3, 90), bump=0.5, dist=0.0006, rough=0.9)
    rnd, k = R.rng(3), Kit()
    for n, (x, y, high) in enumerate(((-0.50, -0.22, 0.155), (-0.255, -0.30, 0.095), (0.185, -0.27, 0.205), (0.52, -0.30, 0.13))):
        z = TOP
        while z < TOP + high:
            t = rnd.uniform(0.008, 0.024)
            k.box((W_, H_ * 0.92, t), (x + rnd.uniform(-0.008, 0.008), y + rnd.uniform(-0.008, 0.008), z + t / 2), paper, 0.0006, (0, 0, rnd.uniform(-0.06, 0.06)))
            z += t
        sheet_of(f"top{n}", f"horse_results{n % 3}", V3((x, y, z + 0.0015)), rnd.uniform(-0.05, 0.05), 0.012)
    thermo(S, k, a, b)
    k.ob("deskthings")
    mug = Q.cup(S, (0.10, 0.22, 0.30), hot=True, name="tea")
    S.move(mug.root, lambda _g: Matrix.Translation((-0.34, -0.05, TOP)) @ Matrix.Rotation(0.5, 4, "Z"))
    vapour(S, a)
    lamp = Q.lamp_desk("desk_lamp")
    S.move(lamp.root if hasattr(lamp, "root") else lamp, lambda _g: V3((0.66, -0.02, TOP)))
    PI.R.area((0.30, -0.02, TOP + 0.43), (-0.05, 0.05, TOP), 11, (1.0, 0.76, 0.46), 0.16)
    P.soft((-1.3, -1.2, 1.9), (0, 0.3, 1.0), 7, (0.42, 0.58, 1.0), 0.9)
    P.soft((1.6, 1.3, 2.0), (0, 0.4, 1.1), 5, (1.0, 0.70, 0.45), 0.8)
    HH.shade_sheet(S, "C13", "in", color=(0.62, 0.56, 0.50), way=(0, 1), span=17)
    real.mood(bpy.context.scene, V3((0.02, 0.28, 1.18)), world=0.9)


def thermo(S, k, a, b):
    """Cùng kiểu nhiệt kế với cây trên đồi, dựng trên đế gỗ; cột rượu đứng ở 24 độ như lúc mở C14."""
    wood = Q.grain("thermo_foot", (0.10, 0.055, 0.028), (0.24, 0.14, 0.07), scale=5, bump=0.2, dist=0.001, rough=0.5)
    k.box((0.13, 0.085, 0.022), THERMO + V3((0, 0.008, 0.011)), wood, 0.005).box((0.05, 0.016, 0.20), THERMO + V3((0, 0.018, 0.12)), wood, 0.004)
    at = THERMO + V3((0, 0, 0.022))
    base, lo, span = HH.gauge(k, at)
    HH.digits("deg", [(str(d), (at.x - 0.033, at.y - 0.0085, lo + span * i / 4)) for i, d in enumerate((0, 10, 20, 30, 40))] + [("\u00b0C", (at.x + 0.030, at.y - 0.0085, lo + span + 0.022))], 0.0135)
    HH.column(S, base, lambda g: lo + span * (23.6 + 0.4 * beats.ease((g - a) / (b - a))) / 40)


def vapour(S, a):
    """Làn hơi trà tiếp nối hơi nước của da: dày ở đầu cảnh rồi thưa dần."""
    import downhill_kit as DK  # noqa: PLC0415
    rnd = R.rng(8)
    spots = [(g, V3((-0.34 + rnd.uniform(-0.015, 0.015), -0.05 + rnd.uniform(-0.015, 0.015), TOP + 0.09)), V3((rnd.uniform(-0.01, 0.03), rnd.uniform(-0.01, 0.01), rnd.uniform(0.09, 0.16))), rnd.uniform(0.020, 0.036)) for g in np.arange(a - 50, a + 150, 4.0)]
    DK.cloud(S, spots, lambda g: g, name="teasteam", mat=HH.heat_mat("teasteam", 0.10, (0.92, 0.94, 1.0)), life=1.9)


STAGES = {"desk": desk}
