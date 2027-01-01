"""Chống "nhựa" cho người trong phim (D-068). Chỉ chạy khi phim bật `REAL = {...}`; phim cũ không đổi hình.

Đo 01/01/2027 trên phim than hồng: tăng mẫu, tăng cỡ hình chỉ cứu được tóc; da và áo vẫn phẳng ở 256 mẫu không khử nhiễu.
Vậy phần còn lại nằm ở chất liệu và đèn:
- `skin`: da thật có một lớp dầu mỏng phản chiếu sắc hơn lớp thịt bên dưới. Tán xạ dưới da xoá lỗ chân lông, nên lỗ chân lông
  phải nằm ở lớp dầu. Trán, mũi, gò má bóng hơn; lông tơ sáng ở viền.
- `cloth`: nếp lớn theo trọng lượng (thân áo rủ dọc, eo và khuỷu dồn ngang), sống nếp nhọn, đáy nếp sậm.
- `mood`: một bên mặt tối hơn bên kia. Đèn chính giữ nguyên, đèn phụ hạ xuống."""

import math

import bpy
import numpy as np
import rig as R


class Net:
    """Bộ nối nút ngắn gọn."""

    def __init__(self, m):
        self.nt = m.node_tree
        self.p = next(n for n in self.nt.nodes if n.type == "BSDF_PRINCIPLED")

    def op(self, kind, *vals, clamp=False):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation, n.use_clamp = kind, clamp
        for i, v in enumerate(vals):
            self.put(n.inputs[i], v)
        return n.outputs[0]

    def put(self, socket, v):
        if isinstance(v, (int, float)):
            socket.default_value = v
        else:
            self.nt.links.new(v, socket)

    def now(self, name):
        """Giá trị đang cắm vào một ổ của BSDF (dây hoặc số)."""
        s = self.p.inputs[name]
        return s.links[0].from_socket if s.links else s.default_value

    def noise(self, scale, *a):
        return R._noise(self.nt, R._coords(self.nt, scale, "rest"), *a)

    def bump(self, height, dist, strength=1.0, under=None):
        b = self.nt.nodes.new("ShaderNodeBump")
        b.inputs["Distance"].default_value = dist
        self.put(b.inputs["Strength"], strength)
        self.nt.links.new(height, b.inputs["Height"])
        if under is not None:
            self.nt.links.new(under, b.inputs["Normal"])
        return b.outputs[0]

    def near(self, far, full):
        """1 khi vật ở gần máy, 0 khi xa: chi tiết nhỏ hơn điểm ảnh thì tắt, kẻo lấp lánh khi máy trôi."""
        eye = self.nt.nodes.new("ShaderNodeCameraData")
        return self.op("DIVIDE", self.op("SUBTRACT", far, eye.outputs["View Distance"]), far - full, clamp=True)

    def shade(self, fac, amount, warm=False):
        """Nhân màu nền với (1 - fac·amount)."""
        mix = self.nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        self.put(mix.inputs[0], fac)
        base = self.p.inputs["Base Color"]
        if base.links:
            self.nt.links.new(base.links[0].from_socket, mix.inputs[6])
        else:
            mix.inputs[6].default_value = base.default_value
        mix.inputs[7].default_value = (1 - amount * (0.35 if warm else 1), 1 - amount, 1 - amount * (1.05 if warm else 0.9), 1)
        self.nt.links.new(mix.outputs[2], base)


def skin(m, oil=0.75, pores=1.0, fuzz=0.12, mottle=0.20):
    n = Net(m)
    pore = n.nt.nodes.new("ShaderNodeTexVoronoi")
    pore.inputs["Scale"].default_value = 560
    n.nt.links.new(R._coords(n.nt, kind="rest"), pore.inputs["Vector"])
    pit = n.op("SUBTRACT", 1.0, n.op("MULTIPLY", pore.outputs["Distance"], 2.2), clamp=True)
    pit = n.op("MULTIPLY", pit, pit)
    grain, patch = n.noise((1, 1, 1), 900, 2, 0.6), n.noise((1, 1, 1), 55, 3, 0.6)
    height = n.op("ADD", n.op("MULTIPLY", pit, -1.0), n.op("MULTIPLY", grain, 0.8))
    n.put(n.p.inputs["Coat Normal"], n.bump(height, 0.0014, n.op("MULTIPLY", n.near(3.2, 0.7), pores), n.now("Normal")))
    n.put(n.p.inputs["Coat Weight"], n.op("MULTIPLY", n.op("ADD", 0.45, n.op("MULTIPLY", patch, 1.1)), oil))
    n.put(n.p.inputs["Coat Roughness"], n.op("ADD", 0.20, n.op("MULTIPLY", patch, 0.26)))
    n.p.inputs["Coat IOR"].default_value = 1.42
    n.p.inputs["Sheen Weight"].default_value, n.p.inputs["Sheen Roughness"].default_value = fuzz, 0.35
    n.p.inputs["Subsurface Scale"].default_value *= 0.72                           # tán xạ rộng quá thì thành sáp
    n.shade(n.op("MULTIPLY", pit, n.near(3.0, 0.7)), 0.30)
    for size, cut, red in ((26, 0.52, 0.3), (110, 0.52, 0.9), (320, 0.60, 2.2)):     # loang đỏ, sắc tố, tàn nhang: không vùng da nào một màu
        n.shade(n.op("MULTIPLY", n.op("SUBTRACT", n.noise((1, 1, 1), size, 2, 0.5), cut), 5.0, clamp=True), mottle * (0.5 + 0.35 * red), warm=True)


STIFF = ("shirt", "blazer", "coat", "jacket", "suit")                              # vải cứng: nếp nông, nhất là khi đèn rọi xiên


def cloth(m, deep=1.0):
    """Nếp lớn vẽ bằng độ nhấp nhô, bám người theo `rest` (cao 1.7 m, tay buông)."""
    n, deep = Net(m), deep * (0.55 if any(w in m.name for w in STIFF) else 1.0)
    sep = n.nt.nodes.new("ShaderNodeSeparateXYZ")
    n.nt.links.new(R._coords(n.nt, kind="rest"), sep.inputs[0])
    z = sep.outputs["Z"]

    def fold(scale, size, sharp):
        """Sống nếp tròn, hai bên thoải dần về 0 (không cắt ngưỡng: cắt là hiện viền cứng như giấy dán)."""
        w = n.op("MULTIPLY", n.op("SUBTRACT", n.noise(scale, size, 1.0, 0.4), 0.5), sharp)
        return n.op("EXPONENT", n.op("MULTIPLY", n.op("MULTIPLY", w, w), -1.0))

    def band(at, wide):
        return n.op("EXPONENT", n.op("MULTIPLY", n.op("POWER", n.op("DIVIDE", n.op("SUBTRACT", z, at), wide), 2.0), -1.0))
    arm = n.nt.nodes.new("ShaderNodeAttribute")
    arm.attribute_name = "arm"
    limb = arm.outputs["Fac"]
    trunk = n.op("SUBTRACT", 1.0, limb, clamp=True)
    hang = n.op("MULTIPLY", fold((1.0, 1.0, 0.22), 13, 9.0), n.op("ADD", 0.35, n.op("MULTIPLY", band(1.02, 0.20), 0.65)))
    pull = n.op("MULTIPLY", fold((0.8, 0.8, 1.3), 10, 10.0), band(1.33, 0.10))       # kéo xéo từ nách, vai
    stack = n.op("MULTIPLY", fold((0.35, 0.35, 1.7), 13, 9.0), n.op("ADD", band(1.00, 0.07), 0.12))
    body = n.op("MULTIPLY", n.op("ADD", hang, n.op("ADD", n.op("MULTIPLY", pull, 0.7), n.op("MULTIPLY", stack, 0.7))), trunk)
    ring = n.op("MULTIPLY", n.op("MULTIPLY", fold((0.5, 0.5, 1.5), 18, 8.0), n.op("ADD", 0.35, band(1.12, 0.10))), limb)
    height = n.op("ADD", body, n.op("MULTIPLY", ring, 0.75))
    n.put(n.p.inputs["Normal"], n.bump(height, 0.016 * deep, 0.85, n.now("Normal")))
    n.shade(n.op("SUBTRACT", 0.55, height, clamp=True), 0.22 * min(1.5, deep))


def seams(ob):
    """Đường may cầu vai, vòng nách: lưới thưa làm nó gãy thành vạch zíc zắc trước vai, trông như dán lên. Áo thật gần như không thấy."""
    me = ob.data
    rest = me.attributes.get("rest")
    if not rest or rest.domain != "POINT" or me.get("real"):
        return
    r = np.empty(len(me.vertices) * 3, np.float32)
    rest.data.foreach_get("vector", r)
    high = r.reshape(-1, 3)[:, 2] > 1.17
    for name in ("sa", "sb"):
        at = me.attributes.get(name)
        if at and at.domain == "POINT":
            v = np.empty(len(high), np.float32)
            at.data.foreach_get("value", v)
            v[high] = 1.0
            at.data.foreach_set("value", v)
    me["real"] = True


def brow(m):
    """Chân mày đen đặc trông như kẻ bút: nhạt hơn một bậc và hơi trong, thấy da giữa các sợi."""
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    c = p.inputs["Base Color"].default_value
    p.inputs["Base Color"].default_value, p.inputs["Alpha"].default_value = (*(min(1.0, v * 1.6 + 0.030) for v in c[:3]), 1), 0.60


def scalp(ob):
    """Nền da đầu của tóc dài thò ra ở thái dương thành ô đen vuông cạnh trán: bỏ mảng đó, tóc bên trên đã phủ kín."""
    import bmesh  # noqa: PLC0415
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    gone = [v for v in bm.verts if v.co.y < -0.066 and abs(v.co.x) > 0.040 and v.co.z < 1.612]
    if len(gone) < len(bm.verts) * 0.4:
        bmesh.ops.delete(bm, geom=gone, context="VERTS")
        bm.to_mesh(ob.data)
    bm.free()


def loose(ob, seed=11, fly=260, baby=900):
    """Tóc dài đổ thành màn thẳng đóng khung mặt thành ô chữ nhật. Thêm sợi tơ trước tai, tóc con ở viền trán, sợi bay ngoài mái."""
    import hair_shoes as H  # noqa: PLC0415
    cu = ob.data
    n, total = len(cu.curves), len(cu.points)
    if not n or total % n:
        return []
    P = np.empty(total * 3, np.float32)
    cu.points.foreach_get("position", P)
    P, rnd = P.reshape(n, -1, 3).astype(float), np.random.RandomState(seed)
    if np.median(np.linalg.norm(P[:, -1] - P[:, 0], axis=1)) < 0.10:               # tóc ngắn, tóc buộc đã có tóc con riêng
        return []
    t, out = np.linspace(0, 1, P.shape[1])[None, :, None], []
    pick = P[rnd.choice(n, min(n, fly), replace=False)]                            # sợi bay: tách dần khỏi mái, uốn nhẹ
    away = np.c_[np.sign(pick[:, 0, 0]) * rnd.uniform(0.2, 1.0, len(pick)), rnd.normal(0, 0.7, len(pick)), rnd.uniform(-0.2, 0.7, len(pick))][:, None]
    curl = np.sin(t * rnd.uniform(3, 9, (len(pick), 1, 1)) + rnd.uniform(0, 6, (len(pick), 1, 1)))
    out.append((pick + away * rnd.gamma(2.0, 0.0022, (len(pick), 1, 1)) * (t ** 0.6 + 0.35 * curl * t), 0.00009))
    pts = P[:, 1:9].reshape(-1, 3)                                                 # mép màn tóc quanh trán và thái dương
    edge = pts[(pts[:, 1] < -0.088) & (pts[:, 2] > 1.555) & (pts[:, 2] < 1.622)]
    if len(edge):
        b = edge[rnd.randint(0, len(edge), baby)] + rnd.normal(0, 0.0012, (baby, 3))
        d = H.unit(np.c_[-np.sign(b[:, 0]) * rnd.uniform(-0.5, 0.6, baby), rnd.uniform(-0.35, 0.05, baby), -rnd.uniform(0.6, 1.2, baby)])
        ln, q, line = np.clip(rnd.gamma(2.2, 0.0055, (baby, 1)), 0.004, 0.034), b, [b]
        for i in range(1, 8):
            q = H.clear_head(q + (d + np.array((0, 0.06, -0.10)) * i) * ln / 7, 0.0008 + 0.0022 * math.sin(math.pi * i / 8) * rnd.random(baby))
            line.append(q)
        out.append((np.stack(line, 1), 0.00007))
    W = H.wisps(rnd, sides=((-1, 9), (1, 14)))                                     # sợi tơ buông trước màn tóc, ôm má
    W[:, :, 0] *= 0.955
    W[:, :, 1] -= 0.015
    out.append((W, 0.00011))
    made = []
    for Q, w in out:
        new = H.strands(Q, w, cu.materials[0], name=f"{ob.name}_loose", taper=0.8)
        twin = ob.copy()                                                           # bám đầu y như mái tóc gốc
        twin.data, twin.name = new.data, new.name
        bpy.data.objects.remove(new)
        for col in ob.users_collection:
            col.objects.link(twin)
        made.append(twin)
    return made


def mood(sc, face, key=1.15, fill=0.35, world=0.5, reach=8.0):
    """Đèn mạnh nhất lên mặt (tính cả khoảng cách) là đèn chính; các đèn khác hạ còn `fill`. Trả về tên đèn chính.

    Chỉ đụng đèn trong vòng `reach` mét quanh mặt, mỗi đèn và ánh trời một lần (một câu có thể có hai sân khấu)."""
    bpy.context.view_layer.update()                                                # đèn vừa đặt chưa có vị trí thật nếu cảnh chưa cập nhật
    lamps = [o for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render and o.data.type == "AREA" and not o.data.get("mood")
             and (o.matrix_world.translation - face).length < reach]
    if not lamps:
        return None
    power = {o: o.data.energy / max(0.09, (o.matrix_world.translation - face).length_squared) for o in lamps}
    main = max(power, key=power.get)
    for o in lamps:
        o.data.energy *= key if o is main else fill
        o.data["mood"] = True
    bg = sc.world.node_tree.nodes.get("Background")
    if bg and not sc.world.get("mood"):
        bg.inputs[1].default_value *= world
        sc.world["mood"] = True
    return main.name


def dress(sc=None, look=None, only=None):
    """Áp lên mọi người trong cảnh đã dựng. `look` = {"skin": {...}, "cloth": {...}}; `only` = một phần tên vật liệu."""
    look, done = look or {}, []
    for m in bpy.data.materials:
        if not m.use_nodes or m.get("real") or (only and only not in m.name):
            continue
        if m.name.split("/")[-1].split(".")[0].endswith(":skin"):
            skin(m, **look.get("skin") or {})
        elif m.name.split("/")[-1].split(".")[0].endswith(":brow"):
            brow(m)
        elif m.get("dye") and not any(w in m.name for w in ("shoe", "sock", "_rib", "_tape", "hat", "cap")):
            cloth(m, **look.get("cloth") or {})
        else:
            continue
        m["real"] = True
        done.append(m.name)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and not only and any(q.material and q.material.name in done and q.material.get("dye") for q in ob.material_slots):
            seams(ob)
    if not only:
        for ob in [o for o in bpy.data.objects if o.type == "CURVES" and o.name.split(".")[0].endswith(":hair") and not o.hide_render]:
            new = loose(ob)
            done += [q.name for q in new]
            cap = bpy.data.objects.get(ob.name.split(":")[0] + ":hairdo")
            if new and cap and cap.type == "MESH":
                scalp(cap)
    return done


def ratio(left, right):
    """Chênh sáng hai bên mặt tính bằng khẩu (phim rạp thường 2–3)."""
    return abs(math.log2(max(left, 1e-4) / max(right, 1e-4)))
