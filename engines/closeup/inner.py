"""D-055 — phần bên trong cơ thể cho phim Blender: từng bó cơ (thớ, gân), động mạch, tĩnh mạch, nội tạng. Lưới BodyParts3D, tư thế đứng.

Mỗi đỉnh mang sẵn: `fib` toạ độ theo trục của chính bó cơ (thớ chạy dọc cơ dù cơ nằm hướng nào), `ten` 0..1 đoạn gân,
`tone` sắc riêng từng bó, `dn` khoảng cách tới dây thần kinh (mặt ngoài tính gần hơn) để mở cửa sổ nhìn vào dây."""
import anatomy as A
import bpy
import numpy as np
import rig as R
from mathutils.kdtree import KDTree

LEG = """{s} rectus femoris|{s} vastus lateralis|{s} vastus medialis|{s} vastus intermedius|{s} sartorius|{s} gracilis|{s} adductor longus|{s} adductor magnus|{s} adductor brevis
|{s} pectineus|{s} semitendinosus|{s} semimembranosus|long head of {s} biceps femoris|short head of {s} biceps femoris|{s} tensor fasciae latae|{s} gluteus medius|{s} gluteus maximus
|lateral head of {s} gastrocnemius|medial head of {s} gastrocnemius|{s} soleus|{s} tibialis anterior|{s} extensor digitorum longus|{s} extensor hallucis longus|{s} fibularis longus
|{s} fibularis brevis|{s} flexor digitorum longus|{s} flexor hallucis longus|{s} tibialis posterior|{s} popliteus|{s} calcaneal tendon|{s} extensor hallucis brevis|{s} abductor hallucis
|{s} flexor digitorum brevis"""
ARM = """long head of {s} biceps brachii|short head of {s} biceps brachii|long head of {s} triceps brachii|lateral head of {s} triceps brachii|medial head of {s} triceps brachii|{s} brachialis
|{s} coracobrachialis|clavicular part of {s} deltoid|acromial part of {s} deltoid|spinal part of {s} deltoid|{s} brachioradialis|{s} extensor carpi radialis longus
|{s} extensor carpi radialis brevis|{s} extensor carpi ulnaris|{s} extensor digitorum|{s} flexor carpi radialis|{s} flexor digitorum superficialis|{s} flexor digitorum profundus"""
TRUNK = """clavicular part of {s} pectoralis major|sternocostal part of {s} pectoralis major|abdominal part of {s} pectoralis major|{s} serratus anterior|{s} external oblique
|ascending part of {s} trapezius|transverse part of {s} trapezius|descending part of {s} trapezius|{s} sternocleidomastoid"""
ARTERY = """{s} femoral artery|{s} deep femoral artery|{s} popliteal artery|{s} anterior tibial artery|{s} posterior tibial artery|{s} dorsalis pedis artery|{s} medial plantar artery
|{s} lateral plantar artery|{s} brachial artery|{s} common carotid artery|{s} internal carotid artery"""
VEIN = "{s} femoral vein|{s} popliteal vein|{s} great saphenous vein|{s} small saphenous vein|{s} anterior tibial vein|{s} posterior tibial vein|{s} median antebrachial vein"
ORGANS = {"heart": (0.36, 0.045, 0.035, 0.78, 0.24, 0.17), "lungs": (0.55, 0.20, 0.19, 0.86, 0.52, 0.47), "liver": (0.21, 0.040, 0.026, 0.42, 0.115, 0.075), "stomach": (0.58, 0.24, 0.17, 0.86, 0.52, 0.41),
          "colon": (0.56, 0.24, 0.15, 0.84, 0.50, 0.36), "gut": (0.62, 0.27, 0.22, 0.90, 0.56, 0.47), "spleen": (0.24, 0.035, 0.055, 0.44, 0.10, 0.12), "kidneys": (0.33, 0.075, 0.055, 0.58, 0.19, 0.14)}
MESH = {"heart": ["heart"], "lungs": ["right lung", "left lung"], "liver": ["liver"], "stomach": ["stomach"], "colon": ["large intestine"], "gut": ["small intestine"], "spleen": ["spleen"],
        "kidneys": ["right kidney", "left kidney"]}


def names(text, side):
    have = A._table()
    return [n for n in (x.strip().format(s=side) for x in text.split("|")) if n in have]


def co_of(ob):
    out = np.empty(len(ob.data.vertices) * 3)
    ob.data.vertices.foreach_get("co", out)
    return out.reshape(-1, 3)


def write(ob, name, values, kind="FLOAT"):
    at = ob.data.attributes.get(name) or ob.data.attributes.new(name, kind, "POINT")
    at.data.foreach_set("value" if kind == "FLOAT" else "vector", np.asarray(values, np.float32).ravel())


def light(ob, limit):
    """Giảm lưới về tối đa `limit` mặt: đủ nét ở cự ly quay, nhẹ cho card 8 GB."""
    n = len(ob.data.polygons)
    if n > limit:
        m = ob.modifiers.new("dec", "DECIMATE")
        m.ratio = limit / n
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.modifier_apply(modifier="dec")
    return ob


def path(points, n=10):
    """Đường gấp khúc dày điểm qua các mốc."""
    p = np.asarray(points, float)
    return np.concatenate([p[i] + (p[i + 1] - p[i]) * np.linspace(0, 1, n, endpoint=False)[:, None] for i in range(len(p) - 1)] + [p[-1:]])


def grain(ob, k, nerve=None, side=1):
    """Ghi thớ, gân, sắc và khoảng cách tới dây thần kinh cho một bó cơ. Gân = đoạn thon hẳn so với bụng cơ."""
    c = co_of(ob)
    mid = c.mean(0)
    _w, ax = np.linalg.eigh(np.cov((c - mid).T))
    q = (c - mid) @ ax[:, ::-1]                                                    # cột 0 = trục dài
    t = (q[:, 0] - q[:, 0].min()) / max(1e-6, np.ptp(q[:, 0]))
    b = np.minimum((t * 28).astype(int), 27)
    r = np.array([np.linalg.norm(q[b == i, 1:] - q[b == i, 1:].mean(0), axis=1).mean() if (b == i).any() else 0.0 for i in range(28)])
    r = np.convolve(np.pad(r, 2, mode="edge"), np.ones(5) / 5, "valid")
    u = np.clip((np.interp(t * 28, np.arange(28) + 0.5, r) / max(1e-6, np.percentile(r, 85)) - 0.34) / 0.24, 0, 1)
    write(ob, "ten", 1 - u * u * (3 - 2 * u) if "tendon" not in ob.name else np.ones(len(c)))
    write(ob, "fib", np.c_[q[:, 0] * 0.05, q[:, 1], q[:, 2]], "FLOAT_VECTOR")
    write(ob, "tone", np.full(len(c), (k * 0.618) % 1.0))
    dn = np.ones(len(c))
    if nerve is not None:
        for i in range(0, len(c), 4000):
            v = c[i:i + 4000, None] - nerve[None]
            d = np.linalg.norm(v, axis=2)
            j = d.argmin(1)
            v, d = v[np.arange(len(j)), j], d[np.arange(len(j)), j]
            dn[i:i + 4000] = d * (1 - 0.74 * np.clip((v[:, 0] * side * 0.92 + v[:, 1] * 0.38) / np.maximum(d, 1e-6), 0, 1))
    write(ob, "dn", dn)


def pack(name, items, mat, limit, *, nerve=None, side=1):
    """Nạp nhiều bó cơ → một vật; mỗi bó vẫn giữ thớ và sắc riêng."""
    obs = []
    for k, n in enumerate(items):
        ob = light(A.weld(A.load(n, mat, name=n)), limit)
        grain(ob, k, nerve, side)
        obs.append(ob)
    return join(obs, name)


def join(obs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1:
        bpy.ops.object.join()
    obs[0].name = name
    obs[0].data.polygons.foreach_set("use_smooth", [True] * len(obs[0].data.polygons))
    return obs[0]


def like_skin(skin):
    """Hàm cho trọng số của điểm da gần nhất cùng bên người, để cơ tay và thân gập đúng như da."""
    names_, trees = {g.index: g.name for g in skin.vertex_groups}, {}
    for s in (-1, 1):
        vs = [v for v in skin.data.vertices if v.co.x * s > -0.004 and v.co.z > 0.62]
        t = KDTree(len(vs))
        for v in vs:
            t.insert(v.co, v.index)
        t.balance()
        trees[s] = t
    seen = {}

    def weights(co):
        i = trees[-1 if co.x < 0 else 1].find(co)[1]
        if i not in seen:
            w = {names_[g.group]: g.weight for g in skin.data.vertices[i].groups if g.weight > 0.01}
            total = sum(w.values()) or 1.0
            seen[i] = {n: x / total for n, x in w.items()}
        return seen[i]
    return weights


# ---------------------------------------------------------------- vật liệu
def muscle_mat():
    m, nt, p = R._nodes("muscle")
    at = {k: nt.nodes.new("ShaderNodeAttribute") for k in ("fib", "ten", "tone")}
    for k, a in at.items():
        a.attribute_name = k
    v = at["fib"].outputs["Vector"]
    fine, bundle = R._noise(nt, v, 620, 6, 0.6), R._noise(nt, v, 150, 3, 0.55)
    red = R._ramp(nt, bundle, [(0.34, (0.150, 0.012, 0.010)), (0.52, (0.330, 0.034, 0.024)), (0.70, (0.520, 0.090, 0.060))])
    pale = R._ramp(nt, fine, [(0.35, (0.56, 0.42, 0.31)), (0.65, (0.86, 0.76, 0.63))])
    hue = nt.nodes.new("ShaderNodeHueSaturation")
    val = nt.nodes.new("ShaderNodeMapRange")
    nt.links.new(at["tone"].outputs["Fac"], val.inputs[0])
    val.inputs[3].default_value, val.inputs[4].default_value = 0.78, 1.28
    nt.links.new(val.outputs[0], hue.inputs["Value"])
    nt.links.new(red, hue.inputs["Color"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(at["ten"].outputs["Fac"], mix.inputs[0])
    nt.links.new(hue.outputs[0], mix.inputs[6])
    nt.links.new(pale, mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value, p.inputs["Subsurface Weight"].default_value = 0.40, 0.35
    p.inputs["Subsurface Radius"].default_value, p.inputs["Subsurface Scale"].default_value = (1.0, 0.25, 0.12), 0.004
    p.inputs["Coat Weight"].default_value, p.inputs["Coat Roughness"].default_value = 0.45, 0.16
    both = nt.nodes.new("ShaderNodeMath")
    both.operation, both.inputs[2].default_value = "MULTIPLY_ADD", 0.0
    nt.links.new(bundle, both.inputs[0])
    both.inputs[1].default_value = 1.4
    nt.links.new(fine, both.inputs[2])
    R._bump(nt, p, both.outputs[0], 0.55, 0.0014)
    return m


def vessel_mat(name, dark, light_):
    return R.flesh(name, dark, light_, scale=120, bump=0.15, dist=0.0006, sss_scale=0.002, wet=0.8, rough=0.3)


# ---------------------------------------------------------------- dựng
def build(skin, bind, tag, legs, chest, nerve):
    """legs(co, bên) và like_skin cho trọng số; `nerve` = mốc dây thần kinh của bên phải (bên trái soi gương)."""
    mat, art, vein = muscle_mat(), vessel_mat("artery", (0.42, 0.012, 0.010), (0.72, 0.05, 0.035)), vessel_mat("vein", (0.035, 0.050, 0.170), (0.10, 0.15, 0.40))
    near, arm = like_skin(skin), next(m.object for m in skin.modifiers if m.type == "ARMATURE")
    for q, side, x in (("R", "right", -1), ("L", "left", 1)):
        line = path(nerve) * np.array([-x, 1, 1])
        bind(tag(pack(f"flesh_leg{q}", names(LEG, side), mat, 9000, nerve=line, side=x)), arm, lambda c, q=q: legs(c, q))
        bind(tag(pack(f"flesh_arm{q}", names(ARM, side), mat, 5000)), arm, near)
        bind(tag(pack(f"flesh_trunk{q}", names(TRUNK, side), mat, 9000)), arm, near)
        for kind, text, m in (("artery", ARTERY, art), ("vein", VEIN, vein)):
            ob = join([light(A.load(n, m, name=n), 5000) for n in names(text, side)], f"flesh_{kind}{q}")
            bind(tag(ob), arm, lambda c, q=q: legs(c, q) if c.z < 0.92 else chest(c) if abs(c.x) < 0.12 else near(c))
    for name, (a, b, c, d, e, f) in ORGANS.items():
        m = R.flesh(name, (a, b, c), (d, e, f), scale=70, bump=0.30, dist=0.0015, sss_scale=0.004, wet=0.7, rough=0.34)
        ob = light(A.weld(A.load(MESH[name], m, name=f"organ_{name}")), 40000)
        bind(tag(ob), arm, chest)
        for key, k in {"heart": (("beat", 1.07),), "lungs": (("breath", 1.045),)}.get(name, ()):
            ob.shape_key_add(name="Basis")
            co = co_of(ob)
            to = ob.shape_key_add(name=key)
            for x in (-1, 1) if name == "lungs" else (0,):                         # mỗi lá phổi nở quanh tâm của nó
                on = co[:, 0] * x >= 0
                co[on] = co[on].mean(0) + (co[on] - co[on].mean(0)) * k
            to.data.foreach_set("co", co.ravel())
    pipe = join([light(A.load(n, art, name=n), 8000) for n in ("aorta",)], "organ_aorta")
    cava = join([light(A.load(n, vein, name=n), 5000) for n in ("inferior vena cava", "superior vena cava")], "organ_cava")
    wind = A.load("trachea", R.flesh("trachea", (0.55, 0.40, 0.33), (0.82, 0.70, 0.60), scale=90, wet=0.5), name="organ_trachea")
    for ob in (pipe, cava, wind):
        bind(tag(ob), arm, chest)
    gris = R.flesh("cartilage", (0.50, 0.47, 0.42), (0.80, 0.78, 0.72), scale=80, wet=0.4)
    bind(tag(light(A.load(["costal cartilage", "sternum"], gris, name="bone_front"), 16000)), arm, lambda _c: {"chest": 1.0})


def alive(frames, start=0):
    """Tim đập 66 lần/phút, phổi thở 4 giây một nhịp (30 khung/giây)."""
    for name, key, curve in (("organ_heart", "beat", lambda f: np.exp(-((f % 27) / 4.0) ** 2) + 0.5 * np.exp(-(((f % 27) - 9) / 3.0) ** 2) + np.exp(-(((f % 27) - 27) / 4.0) ** 2)),
                             ("organ_lungs", "breath", lambda f: 0.5 - 0.5 * np.cos(2 * np.pi * f / 120))):
        ob = bpy.data.objects.get(name)
        if ob and ob.data.shape_keys:
            kb = ob.data.shape_keys.key_blocks[key]
            for f in range(min(frames), max(frames) + 1):
                kb.value = float(curve(f + start))
                kb.keyframe_insert("value", frame=f)
