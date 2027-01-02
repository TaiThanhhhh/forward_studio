"""Ba nơi chỉ ghé qua một lần của phim `quicksand`: rạp phim cũ (C03), bờ hồ muối (C04), ga-ra có cầu nâng xe (C15)."""
import math

import beats
import bpy
import habit_cinema as HC
import joins
import moves
import numpy as np
import places
import places_kit as P
import props as Q
import props_ride
import quicksand_kit as K
import quicksand_lab as QL
import real
from mathutils import Matrix, Vector
from props import col, Kit

KID = {"build": "woman", "skin": "#d8a583", "hair": "#3a2416", "hairdo": "bob", "top": "sweater:#b07a2c", "bottom": "jeans:#2f3f55", "shoes": "sneakers"}
PAL = {"build": "man", "skin": "#6b4028", "hair": "#17110e", "hairdo": "curly", "top": "hoodie:#3b5872", "bottom": "jeans:#2c3a55", "shoes": "sneakers"}
GREY = {"build": "man", "skin": "#9c9c9c", "hair": "#1c1c1c", "hairdo": "short", "top": "shirt:#c4c4c4", "bottom": "trousers:#3a3a3a", "shoes": "boots:#222222"}
GEO = {"build": "man", "skin": "#d0a080", "hair": "#4a3626", "hairdo": "short", "beard": "stubble", "glasses": True, "top": "shirt_rolled:#a9b8a0", "bottom": "trousers:#6a5c44", "shoes": "boots:#4a3524", "hat": "cap:#8c7a55"}


# ================================================================ C03: cả rạp nín thở trước cảnh cát lún đen trắng
def cinema(S):
    a, swallow, movies = S.f("C03", 0), S.f("C03", "swallow"), S.f("C03", "movies")
    f0 = a - 20
    for who, look, x, seed in (("gal", KID, 0.0, 4), ("pal", PAL, -HC.PITCH, 9)):
        m = moves.stand("relaxed", seed=seed, at=(x, 0, 0), pose=moves.seat_pose(HC.SEAT, look=(0, -6, 2.4)))
        m = HC.eater(HC.holds(m), f0 + seed, until=swallow - 6)
        S.person(who, look=look, seed=seed, keys=[(a, {"look": (0.1, -6, 2.3), **moves.mood("curious", 0.6)}, 4), (swallow, {"look": (0.1, -6, 2.2), **moves.mood("fear", 0.9)}, 8)], **m)
    HC.CROWD[:] = [(-3, 0), (2, 0), (-3, 1), (1, 1), (2, 1), (-2, 2), (1, 2)]                # chừa lối cho máy quay nhìn giữa hai mái đầu hàng trước
    spots = HC.audience(S, f0)
    sink = lambda g: 0.62 * beats.ease((g - a) / max(40, movies - a + 24))  # noqa: E731
    o = Vector((0.0, -8.6, 1.50))                                                    # bãi cát trong phim, nằm sau khung màn ảnh
    size = 2.5
    claw = lambda g: 0.10 * math.sin(g * 0.33) + 0.05 * math.sin(g * 0.71)  # noqa: E731
    act = moves.stand("relaxed", seed=8, at=tuple(o), yaw=180, size=size, arms=False)
    put = act["root"]
    act["root"] = lambda g: put(g) @ Matrix.Translation((0, 0, -1.30 - sink(g)))
    root = act["root"]
    for q, x in (("R", -1), ("L", 1)):
        act = act.but(q, **moves.hand_on(lambda g, x=x: root(g) @ Vector((x * (0.22 + 0.5 * abs(claw(g))), -0.10 + claw(g), 2.02)), q, had=(0, -0.25, 1), hap=(0, -1, -0.2), root=root, body=act.pose, curl=lambda g: 0.45 + 2.6 * abs(claw(g)), hold=False))
    S.person("actor", look=GREY, seed=8, keys=[(a, {"look": (0, -3, 3.0), **moves.mood("panic", 1.0)}, 4)], **act)
    S.track("gal", lambda _g: Vector((0, 0, 1.18)))
    S.track("screen", lambda _g: Vector((0, -6.2, 2.75)))
    if S.ghost:
        return
    HC.flick = lambda g: 0.94 + 0.05 * math.sin(g * 0.045) + 0.02 * math.sin(g * 0.11)        # phim cũ đứng một cảnh: ánh màn chỉ thở nhẹ, không cắt giật
    HC.hall(S, [(0, 0, 0), (-HC.PITCH, 0, 0), *spots])
    for ob in [q for q in bpy.data.objects if q.name.split("/")[-1].startswith("actor:")]:       # người trong phim đen trắng: bỏ hết màu, trên bản sao để không đổi da khán giả
        for slot in ob.material_slots:
            m = slot.material = slot.material.copy() if slot.material else None
            p = m and m.node_tree and m.node_tree.nodes.get("Principled BSDF")
            if not p:
                continue
            nt, grey, sock = m.node_tree, m.node_tree.nodes.new("ShaderNodeRGBToBW"), p.inputs["Base Color"]
            if sock.links:
                nt.links.new(sock.links[0].from_socket, grey.inputs[0])
            else:
                grey.inputs[0].default_value = sock.default_value
            nt.links.new(grey.outputs[0], sock)
            for w in list(p.inputs["Subsurface Weight"].links):
                nt.links.remove(w)
            p.inputs["Subsurface Weight"].default_value = 0.0
    blk = col("masking", (0.006, 0.006, 0.007), rough=0.95)
    for ob in [q for q in bpy.data.objects if q.name.split("/")[-1].startswith("beam")]:
        ob.visible_camera = False                                                   # nhìn từ giữa luồng sáng thì các lớp nón lộ viền
    k, w, z0, z1 = Kit(), 2.45, 1.38, 4.25
    k.box((9, 0.10, z0 + 0.1), (0, -6.25, (z0 + 0.1) / 2 - 0.1), blk).box((9, 0.10, 1.2), (0, -6.25, z1 + 0.6), blk)
    for s in (-1, 1):
        k.box((2.2, 0.10, 4.6), (s * (w + 1.1), -6.25, 2.2), blk)
        k.grid([[(s * (w + 0.10 + 1.2 * u + 0.05 * math.sin(u * 40)), -6.10 + 0.07 * math.sin(u * 40), z) for u in np.linspace(0, 1, 60)] for z in (0.2, 4.6)], Q.fabric("velvet_curtain", (0.20, 0.016, 0.020), 90))
    k.ob("masking")
    sand = Q.grain("film_sand", (0.20, 0.20, 0.20), (0.46, 0.46, 0.46), scale=5, bump=0.5, dist=0.02, rough=0.7)
    xs, ys = np.linspace(-4, 4, 90), np.linspace(-13, -6.6, 80)
    X, Y = np.meshgrid(xs, ys)
    r = np.hypot(X - o.x, Y - o.y)
    dune = lambda X, Y, r: (o.z + 0.13 * (o.y - Y) - 0.12 * np.clip(Y + 7.6, 0, 1) + 0.05 * np.sin(Y * 7 + X) + 0.07 * np.exp(-((r - 0.75) / 0.2) ** 2) - 0.10 * np.exp(-(r / 0.5) ** 2))  # noqa: E731
    P.field("film_sand", xs, ys, dune(X, Y, r), sand, keep=lambda x, y: np.hypot(x - o.x, y - o.y) > 1.15)
    px, py = np.linspace(o.x - 1.30, o.x + 1.30, 104), np.linspace(o.y - 1.30, o.y + 1.30, 104)
    PX, PY = np.meshgrid(px, py)
    P.field("film_quick_water", px, py, dune(PX, PY, np.hypot(PX - o.x, PY - o.y)) - 0.006, sand)        # vữa lỏng nơi diễn viên chìm
    sky, rnd = Kit(), np.random.default_rng(4)
    sky.box((11, 0.05, 7), (0, -13.4, 3.5), col("film_sky", (0.34, 0.34, 0.34), rough=1.0, glow=0.30))
    bark, leaf = Q.grain("film_trunk", (0.012, 0.012, 0.012), (0.07, 0.07, 0.07), scale=7, axis=(4, 4, 0.5), bump=0.8, dist=0.02, rough=0.95), col("film_leaf", (0.035, 0.035, 0.035), rough=0.8)
    for i in range(9):                                                              # rừng rậm trong phim: thân cây, dây leo rủ, tán lá
        x, y = -3.5 + 0.86 * i + rnd.uniform(-0.2, 0.2), -12.6 + 1.1 * (i % 3) * 0.6
        sky.tube([(x, y, 1.6), (x + rnd.uniform(-0.15, 0.15), y, 3.2), (x + rnd.uniform(-0.4, 0.4), y, 5.4)], 0.11 + 0.05 * (i % 3), bark, n=12, res=5)
        v = x + 0.4
        sky.tube([(v - 0.5, y + 0.4, 5.2), (v - 0.2, y + 0.4, 3.2 + 0.3 * (i % 3)), (v + 0.25, y + 0.4, 3.5), (v + 0.5, y + 0.4, 5.2)], 0.016, bark, n=6, res=8)
        for _ in range(26):
            a, c = rnd.uniform(0, 6.28), Vector((x + rnd.normal() * 0.55, y + 0.3 + rnd.normal() * 0.2, 4.5 + rnd.normal() * 0.38))
            u = Vector((math.cos(a), 0.2, math.sin(a) * 0.6 - 0.4)).normalized() * rnd.uniform(0.25, 0.5)
            q = Vector((-u.z, 0.3, u.x)).normalized() * 0.07
            sky.add([c, c + u * 0.45 + q, c + u, c + u * 0.45 - q], [(0, 1, 2, 3)], leaf, False)
    sky.ob("film_sky")
    lamp = P.soft((1.6, -6.9, 4.9), (0, -8.6, 2.1), 110, (1.0, 1.0, 1.0), 0.8)
    S.value(lamp.data, "energy", lambda g: 110 * (0.96 + 0.04 * math.sin(g * 0.13)))
    joins.sweep(S, K.lens_sand("join_film_in", 2, expo=S.exposure), "C03", "in", path=(0.118, 0.0), spin=0.0, way=(0, 1), span=4)
    joins.gust(S, "C03", "out", K.salt("join_popcorn", (0.86, 0.74, 0.50)), seed=9, size=(0.004, 0.012))      # giật mình, bỏng ngô tung qua ống kính
    real.mood(bpy.context.scene, Vector((0, 0, 1.18)), world=0.8)


# ================================================================ C04: hồ muối, xúc cát ướt vào lọ dưa
def sandy_jar(name="salt_jar", full=None):
    """Lọ dưa muối rỗng đựng cát ướt: thuỷ tinh, nhãn giấy, nắp vàng rời."""
    k, root = Kit(), Q.empty(name)
    k.lathe([(0, 0), (0.048, 0), (0.052, 0.008), (0.052, 0.120), (0.043, 0.138), (0.043, 0.152), (0.040, 0.152), (0.040, 0.136), (0.049, 0.118), (0.049, 0.010), (0, 0.008)], QL.pane(), n=56)
    lab = [[(0.0526 * math.sin(t), -0.0526 * math.cos(t), z) for t in np.linspace(-0.9, 0.9, 24)] for z in (0.035, 0.100)]
    k.grid(lab, col("jar_label", (0.74, 0.70, 0.56), rough=0.7))
    k.ob(f"{name}_glass", root)
    for i, (x, z, a) in enumerate(((-0.014, 0.066, 0.35), (0.012, 0.064, -0.25))):        # hình quả dưa in trên nhãn
        t = [(0.0532 * math.sin((x + 0.0035 * math.cos(u) * 2.2) / 0.0526), -0.0534 * math.cos((x + 0.0035 * math.cos(u) * 2.2) / 0.0526), z + 0.019 * math.sin(u) + a * 0.008 * math.cos(u)) for u in np.linspace(0, math.tau, 28, endpoint=False)]
        Kit().add(t, [tuple(range(28))], col("label_pickle", (0.10, 0.24, 0.045), rough=0.6), False).ob(f"{name}_print{i}", root)
    fill = Kit().lathe([(0, 0.0), (0.0485, 0.0), (0.0485, 0.090), (0.030, 0.096), (0, 0.093)], QL.slurry("jar_slurry", (0.10, 0.076, 0.050), (0.20, 0.155, 0.105)), n=48).ob(f"{name}_fill", root, (0, 0, 0.010))
    return root, fill


def lake(S):
    a, scoop, home, pick = S.f("C04", 0), S.f("C04", "scooped"), S.f("C04", "took"), S.f("C04", "pickle")
    pit, jar0 = Vector((0.19, -0.42, 0.0)), Vector((-0.31, -0.42, 0.012))
    dig, pour = beats.stroke(scoop, up=12, hold=6, down=14, wind=0.1), beats.stroke(scoop + 28, up=12, hold=16, down=14, wind=0.0)
    lift = lambda g: beats.ease((g - home + 2) / 22)  # noqa: E731
    m = moves.stand("curious", pose="KNEEL", at=(0, 0, 0), yaw=0, seed=7, look=(0, -0.6, 0.1), arms=False)
    low = lambda g: beats.ease((g - a + 14) / 16) * (1 - beats.ease((g - home + 4) / 20))  # noqa: E731  — cúi hẳn người xuống mới với tới cát
    m = m.plus({"+pelr": lambda g: (1.0, (37 * low(g), 0, -6 * max(0.0, dig(g)))), "+sp": lambda g: (1.0, (22 * low(g), 0, 0)), "+ch": lambda g: (1.0, (17 * low(g), 7 * max(0.0, dig(g)), 0)), "+pel": lambda g: (1.0, (0, -0.05 * low(g), -0.030 * low(g)))})
    hold = lambda g: jar0.lerp(Vector((-0.13, -0.42, 0.86)), lift(g)) + Vector((0, 0, 0.065))  # noqa: E731
    hand = lambda g: Vector((0.30, -0.36, 0.24)).lerp(pit + Vector((0.01, 0.05, 0.19)), max(0.0, dig(g))).lerp(jar0 + Vector((0.07, 0.05, 0.36)), max(0.0, pour(g)))  # noqa: E731
    over = lambda g: beats.ease((g - pick + 12) / 14)  # noqa: E731
    lidded = lambda g: hand(g).lerp(hold(g) + Vector((0.01, 0.0, 0.115)), over(g))  # noqa: E731
    m = m.but("R", **moves.hand_on(lambda g: hold(g) + Vector((-0.032, 0.008, 0.0)), "R", had=(0.75, -0.62, 0.05), hap=(0.55, -0.15, 0.1), root=m["root"], body=m.pose, curl=0.62))
    m = m.but("L", **moves.hand_on(lidded, "L", had=lambda g: (-0.15 - 0.30 * over(g), -0.55 - 0.20 * over(g), -0.80 + 0.45 * over(g)), hap=lambda g: (-0.9 + 0.8 * over(g), 0.1, -0.2 - 0.8 * over(g)), root=m["root"], body=m.pose, curl=0.55))
    S.person("geo", look=GEO, seed=7, keys=[(a, {"look": (0.1, -0.6, 0.05), **moves.mood("curious", 0.8)}, 4), (scoop + 26, {"look": tuple(jar0), **moves.mood("focus", 0.5)}, 8), (home + 4, {"look": (-0.13, -0.50, 0.98), **moves.mood("joy", 0.8)}, 14)], **m)
    S.track("pit", lambda _g: pit)
    S.track("jar", lambda g: hold(g))
    S.track("geo", lambda _g: Vector((0, -0.05, 1.10)))
    if S.ghost:
        return
    P.begin(S, far=3000.0, exposure=0.02)
    P.dome(S, sun=(-48, 34), nishita=0.10, air=(0.80, 0.80, 0.80), sunny=(1.8, 1.6, 1.35), clouds=0.15)
    salt = Q.grain("salt_crust", (0.42, 0.36, 0.28), (0.78, 0.75, 0.70), scale=2.4, bump=0.7, dist=0.012, rough=0.78)
    xs, ys = P.spread(1.8, 0.03, 160, 1.09), P.spread(1.8, 0.03, 200, 1.09)
    X, Y = np.meshgrid(xs, ys)
    cell = np.abs(np.sin(X * 2.6 + 1.3 * P.fbm(X, Y, 3, 3) * 3) * np.sin(Y * 2.9 + 1.1 * P.fbm(X + 5, Y, 6, 3) * 3))
    hole = np.hypot(X - pit.x, (Y - pit.y) * 1.1)
    P.field("salt_flat", xs, ys, 0.012 * np.exp(-(cell / 0.10) ** 2) - 0.10 * np.exp(-(hole / 0.10) ** 2) + 0.014 * np.exp(-((hole - 0.19) / 0.05) ** 2) - 0.02 * np.clip((Y - 2.5) / 1.5, 0, 1), salt)
    P.field("pit_water_mud", np.linspace(-0.17, 0.17, 40) + pit.x, np.linspace(-0.17, 0.17, 40) + pit.y, np.full((40, 40), pit.z - 0.045), QL.slurry("pit_slurry", (0.055, 0.042, 0.030), (0.12, 0.092, 0.062)))
    P.plane("brine_water", -900, 900, 3.4, 420, Q.grain("brine_lake", (0.16, 0.20, 0.20), (0.34, 0.34, 0.31), scale=0.4, axis=(0.3, 2, 1), bump=0.1, dist=0.01, rough=0.06), 0.004)
    P.hills("dry_range", Q.grain("dry_rock", (0.20, 0.125, 0.080), (0.38, 0.27, 0.18), scale=0.04, bump=0.9, dist=1.5, rough=0.95), y=640, height=95, width=1500, seed=17, scale=0.006, depth=240, base=-4, ridge=True)
    P.haze(S, 40, 1500)
    root, fill = sandy_jar()
    jar = lambda g: Matrix.Translation(hold(g) - Vector((0, 0, 0.065))) @ Matrix.Rotation(0.10 * math.sin(g * 0.35) * lift(g), 4, "Y")  # noqa: E731
    S.move(root, jar)
    full = lambda g: 0.30 + 0.70 * beats.ease((g - scoop - 32) / 12)  # noqa: E731
    S.move(fill, lambda g: Matrix.Translation((0, 0, 0.010)) @ Matrix.Diagonal((1, 1, full(g), 1)), scale=True)
    lid = Kit().lathe([(0, 0.018), (0.045, 0.018), (0.047, 0.015), (0.047, 0.0), (0.045, 0.0), (0.045, 0.014), (0, 0.015)], Q.col("pjar_lid", (0.68, 0.50, 0.14), rough=0.32, metal=0.88), n=56).ob("jar_lid")
    S.move(lid, lambda g: Matrix.Translation(Vector((-0.42, -0.30, 0.014)).lerp(jar(g) @ Vector((0, 0, 0.138)) + Vector((0, 0, 0.07 * (1 - over(g)))), beats.ease((g - pick + 24) / 12))) @ Matrix.Rotation(-0.16 * max(0.0, min(30.0, g - pick)), 4, "Z"))
    down_at = scoop + 62
    grip = lambda g: S.joint("geo", "handL", g)  # noqa: E731
    tilt = lambda g: Matrix.Rotation(0.75 * beats.ease((g - scoop - 28) / 8) * (1 - beats.ease((g - scoop - 46) / 10)), 4, "Y")  # noqa: E731

    def spade(g):                                                                  # xẻng nhỏ theo tay; xong việc thì cắm xuống cát
        u = beats.ease((g - down_at) / 9)
        return Matrix.Translation(grip(min(g, down_at + 2)).lerp(Vector((0.34, -0.34, 0.145)), u)) @ tilt(g)
    tool = Kit().tube([(0, 0.012, 0.055), (0, 0, -0.050)], 0.0115, places.oak("spade_handle", (0.16, 0.06, 0.03), (0.30, 0.13, 0.06), "Z"), n=16).tube([(0, 0, -0.050), (0, -0.012, -0.085), (0, -0.034, -0.105)], 0.0045, col("spade_steel", (0.48, 0.49, 0.50), rough=0.3, metal=1.0), n=10)
    tool.grid([[(0.030 * w * math.cos(0.5 * t) ** 0.3 * (1 - 0.75 * t ** 3), -0.034 - 0.030 * t + 0.007 * w * w, -0.100 - 0.085 * t) for w in np.linspace(-1, 1, 11)] for t in np.linspace(0, 1, 12)], col("spade_steel", (0.48, 0.49, 0.50), rough=0.3, metal=1.0))
    S.move(tool.ob("spade"), spade)
    clump, rnd, mud = Kit(), np.random.default_rng(9), Q.grain("scoop_mud", (0.050, 0.038, 0.026), (0.125, 0.096, 0.064), scale=90, bump=1.0, dist=0.003, rough=0.62)
    for _ in range(26):                                                             # vốc cát ướt: nhiều cục dính nhau, mép vỡ
        clump.ball((rnd.normal() * 0.017, rnd.normal() * 0.020, rnd.normal() * 0.006), rnd.uniform(0.008, 0.019), mud, 14, (1.0, 1.1, 0.75))
    clump = clump.ob("scooped_mud")
    wet = lambda g: beats.ease((g - scoop) / 3) * (1 - beats.ease((g - scoop - 33) / 8))  # noqa: E731
    S.move(clump, lambda g: Matrix.Translation(spade(g) @ Vector((0, -0.052, -0.160)) + Vector((0, 0, 0.012 - 0.13 * beats.ease((g - scoop - 32) / 9)))) @ Matrix.Scale(max(1e-3, wet(g)), 4), scale=True)
    P.sunlight((-48, 34), 3.6, (1.0, 0.90, 0.76), 0.6)
    P.soft((-1.2, -1.8, 1.3), (0, -0.2, 0.9), 26, (1.0, 0.92, 0.82), 1.2)
    joins.gust(S, "C04", "in", K.salt("join_salt", (0.86, 0.80, 0.70)), seed=9, size=(0.004, 0.012))      # thành hạt muối bay trên hồ
    real.mood(bpy.context.scene, Vector((0, -0.05, 1.10)), world=0.8)


# ================================================================ C15: cầu nâng đưa cả chiếc xe lên khỏi sàn
def lift_bay(S):
    a, pull, force, lifts = S.f("C15", 0), S.f("C15", "pulling"), S.f("C15", "force"), S.f("C15", "lifts")
    up = lambda g: 0.10 + 1.15 * beats.ease((g - force + 8) / max(34, S.f("C15", 1.0) - force + 4))  # noqa: E731
    S.track("car", lambda g: Vector((0, 0, up(g) + 0.55)))
    S.track("wheel", lambda g: Vector((0.78, -1.35, up(g) + 0.25)))
    S.person("mech", look={"build": "woman", "skin": "#b98260", "hair": "#1a110c", "hairdo": "ponytail", "top": "overshirt:#33485c", "bottom": "jeans:#26303c", "shoes": "boots:#2b231d", "gloves": "#3a3a3a"}, seed=6,
             keys=[(a, {"look": (0, -0.6, 1.2), **moves.mood("focus", 0.5)}, 4), (lifts, {"look": (0.8, -1.2, 1.7), **moves.mood("awe", 0.6)}, 14)], **moves.stand("relaxed", at=(-0.98, -2.75, 0), yaw=150, seed=6, look=(0, -2, 1.2)))
    if S.ghost:
        return
    places.garage(S)
    steel, blue, rub = col("lift_steel", (0.30, 0.31, 0.32), rough=0.35, metal=0.9), col("lift_blue", (0.035, 0.11, 0.26), rough=0.35, coat=0.3), col("lift_rubber", (0.02, 0.02, 0.02), rough=0.9)
    k = Kit()
    for s in (-1, 1):
        k.box((0.26, 0.34, 2.60), (s * 1.42, 0.0, 1.30), blue, 0.02).box((0.40, 0.62, 0.02), (s * 1.42, 0, 0.012), steel, 0.004)
    k.ob("lift_posts")
    arm = Kit()
    for s in (-1, 1):
        arm.box((0.20, 0.44, 0.30), (s * 1.24, 0.0, 0.06), steel, 0.01)
        for t in (-1, 1):
            arm.tube([(s * 1.20, t * 0.12, 0.0), (s * 0.58, t * 0.86, 0.0)], 0.045, blue, n=12).lathe([(0, 0), (0.07, 0), (0.07, 0.07), (0, 0.07)], rub, (s * 0.58, t * 0.86, 0.03), n=28)
    S.move(arm.ob("lift_arms"), lambda g: Vector((0, 0, up(g))))
    c = props_ride.car("red" if "red" in props_ride.PAINTS else "silver", "hatch", people=0)
    sag = lambda g: 0.05 * beats.ease((g - force + 4) / 20)  # noqa: E731  — bánh thõng xuống khi xe rời sàn
    S.move(c.root, lambda g: Vector((0, 0, up(g) - 0.10)))
    for w in c.wheels:
        at = w.location.copy()
        S.move(w, lambda g, at=at: at - Vector((0, 0, sag(g))))
    P.soft((-1.8, -3.6, 2.3), (0, -0.6, 1.1), 70, (1.0, 0.93, 0.84), 1.4)
    P.soft((1.9, -2.6, 0.5), (0, -0.5, 1.2), 34, (0.75, 0.87, 1.0), 1.0)
    del pull
    real.mood(bpy.context.scene, Vector((0, -1.0, 1.5)), world=0.8)


STAGES = {"cinema": cinema, "lake": lake, "lift_bay": lift_bay}
