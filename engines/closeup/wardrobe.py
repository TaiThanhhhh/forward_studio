"""D-057 — TỦ ĐỒ: dựng một người đã mặc đồ. Dùng qua `S.person(name, look={...}, extra=False)` (world.py) hoặc gọi thẳng.

    build(look)  → khung xương "rig" của nhân vật chính (tóc sợi, mặt diễn được, nếp vải)      extra(look) → người nền, một lưới nhẹ, cùng khung xương
    lift(look)   → mét phải CỘNG vào z của pel, ftR, ftL vì đế giày (thường 0,022 = SOLE_THICK; giày trượt 0,078; chân trần 0)

look = dict, khoá nào cũng bỏ trống được. Món đồ viết "loại", "loại:#màu" hoặc "loại:#màu:#màu nhấn".
  build     man · woman · teen · kid (kid: thêm size=0.68 ở S.person, đầu đã to theo tuổi; teen size=0.93, woman size=0.94)
  skin      "#d8a583" (sáng) · "#b98260" · "#8a5a3c" · "#6b4028" (sẫm)…          age   "old" = da có nếp nhăn (tự chọn hair xám)
  hair      "#20140e"                    hairdo  short · buzz · long · bob · ponytail · bun · curly · bald (woman mặc định long)
  beard     "beard" · "stubble" · "moustache" (True = beard), cùng màu hair
  top       tee · longsleeve · halfzip · sweater · hoodie · jacket · puffer · parka · raincoat · blazer (vét, V trắng trước ngực, thêm tie được) · overshirt · shirt · shirt_rolled (tay xắn) · polo · tank_covered · coat · dress_skate
  tie, belt  tie "#hex" (chỉ với shirt, shirt_rolled, blazer) · belt "#hex" | False (shirt tự có thắt lưng)
  bottom    slim · trousers · jeans · joggers · shorts · leggings (dress_skate, áo dài: mặc leggings)
  shoes     runners · sneakers · boots · skates · climbing · socks · bare            socks "#hex" màu tất ngắn trong giày
  hat       cap · cap_back · flatcap · hardhat · beanie · tophat (1854) · bike (mũ xe đạp) · sky (mũ + kính nhảy dù)
  phụ kiện  glasses · headphones · earbuds · watch (tay trái) · gloves · scarf · backpack: True hoặc "#hex"
  suit      "astronaut" (Mặt Trăng 1971; visor "down" (mặc định) = kính vàng kín mọi góc, không có khuôn mặt bên trong, dùng cho người có thật; "up" = thấy mặt, "none" = chỉ mũ trong, "off" = đã tháo mũ) · "skydive" (áo liền + ba lô dù + mũ kính; suit_color "suit:#chính:#mảng hông") · "flight" (áo liền trong trạm vũ trụ, suit_color) · "lab" (áo blouse trắng)
  xray      nhìn xuyên, bám theo người khi cử động, tính ở dáng đứng (figure.J):
            {"at": "kneeR" | ["hipR", "kneeR", "ankleR"] | [x, y, z], "r": 0.14, "amount": [(khung cảnh, 0..1), …], "show": ["bone", "muscle", "vessel", "organ", "heart", "lungs", "nerve", "brain"], "glass": 1.0,
             "fire": {"at": …, "r": 0.09, "amount": […], "power": 1.6, "color": "#ff7a2a"} = cơ sáng lên,  "signal"/"beat": […] cho dây thần kinh (inside.py),  "brain": […] độ sáng não,  "side": "R"}
            Mốc `at`: khớp trong figure.J (hipR kneeR ankleR ballR shR elR wrR haR, …L) hoặc head neck chest belly pelvis ear. Khung lấy bằng S.l(...). Xem não mà giữ khuôn mặt: "at": [0, -0.06, 1.59], "r": 0.09, "show": ["brain"].
extra() bỏ qua: beard, tie, belt, phụ kiện, suit, xray, age. Áo phi hành gia rất dày: đặt tay cách tâm người ≥ 0,40 m, đừng khép sát hông.

Vải, áo, quần ở garments.py · tóc, mũ, giày ở hair_shoes.py · phụ kiện, đồ liền thân ở suits.py. Từng món được lưu ở assets/lib/closeups/_figure nên lần sau chỉ nạp."""
import json
import math

import bpy
import drape
import figure as F
import ictface
import inner
import numpy as np
import rig as R
from garments import (
    BOTTOM,
    CHAIN,
    CODE,
    NECK,
    NECK_N,
    POSE,
    SOLE_THICK,
    TOP,
    TRUNK,
    J,
    Sheet,
    cord,
    dye,
    emit,
    fabric,
    firm,
    hoop,
    interp,
    limb_at,
    loft,
    make_bottom,
    make_top,
    smooth_path,
    st,
)
from hair_shoes import LIFT, SKULL, dome, make_hair, make_hat, mirror, roots, shades, shoe, strands, unit  # noqa: F401 — roots, strands: phim gọi qua đây
from mathutils import Matrix, Vector
from suits import (
    L1,
    REST,
    _past_wrist,
    drop,
    from_skin,
    make_astronaut,
    make_backpack,
    make_beard,
    make_belt,
    make_scarf,
    make_skydive,
    make_tie,
    make_watch,
    wrist_cut,
)


# ================================================================ nhìn xuyên
def xray(objs, skin_like, deep, K, arm):
    """K = {"at": khớp | [khớp, …] | điểm (dáng đứng, figure.J), "r": mét, "amount": [(khung cảnh, 0..1)], "show": [...], "fire": {...}}: vải và da quanh đường nối các khớp tan thành vỏ kính, lộ phần bên trong. Bám theo người khi cử động."""
    import inside  # noqa: PLC0415
    at = K.get("at") or ["head", "pelvis"]
    pts = _spots(at)
    r, pairs = float(K.get("r", 0.16)), [(int(f), float(v)) for f, v in K.get("amount") or [(0, 1.0)]]
    if K.get("from"):                                                              # lan dọc chi: bắt đầu đúng mốc đầu, tới hết chi ở khoảng 3/4 quãng
        pairs = [(f, 0.25 + 0.75 * v) for f, v in pairs]
    for ob in [*objs, *deep]:
        _far(ob, pts, "xr")
        if K.get("from"):
            _sweep(ob, pts, _spots(K["from"])[0], r)
    fire = K.get("fire")
    if fire:
        for ob in deep:
            _far(ob, _spots(fire["at"]), "xf")
    done = set()
    for ob, inner_ in [*((o, False) for o in objs), *((o, True) for o in deep)]:
        for m in ob.data.materials:
            if not m or m.name in done:
                continue
            done.add(m.name)
            nt = m.node_tree
            n = inside.Nodes(nt)
            out = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL" and x.is_active_output)
            old = out.inputs["Surface"].links[0].from_socket
            d = nt.nodes.new("ShaderNodeAttribute")
            d.attribute_name = "xr"
            reach = n.op("SUBTRACT", n.op("MULTIPLY", n.val(pairs), r + 0.05), 0.05)
            on = n.step(n.op("SUBTRACT", reach, d.outputs["Fac"]), 0.0, 0.035 if not inner_ else 0.025)
            tr, mix = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(on, mix.inputs[0])
            if inner_:
                if fire and ob.name.startswith("flesh_"):
                    p = nt.nodes.get("Principled BSDF")
                    q = nt.nodes.new("ShaderNodeAttribute")
                    q.attribute_name = "xf"
                    hot = n.step(n.op("SUBTRACT", float(fire.get("r", 0.09)), q.outputs["Fac"]), 0.0, 0.05)
                    p.inputs["Emission Color"].default_value = (*R.hexlin(fire.get("color", "#ff7a2a")), 1)
                    nt.links.new(n.op("MULTIPLY", hot, n.op("MULTIPLY", n.val([(int(f), float(v)) for f, v in fire["amount"]]), float(fire.get("power", 1.6)))), p.inputs["Emission Strength"])
                nt.links.new(tr.outputs[0], mix.inputs[1])
                nt.links.new(old, mix.inputs[2])
            else:
                em, shell_, lw = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeLayerWeight")
                lw.inputs[0].default_value = 0.35
                skin_ = m.name.startswith(skin_like)
                em.inputs[0].default_value, em.inputs[1].default_value = (0.78, 0.62, 0.52, 1) if skin_ else (0.45, 0.60, 0.72, 1), (0.50 if skin_ else 0.20) * float(K.get("glass", 1.0))
                nt.links.new(n.op("POWER", lw.outputs["Facing"], 2.4), shell_.inputs[0])
                nt.links.new(tr.outputs[0], shell_.inputs[1])
                nt.links.new(em.outputs[0], shell_.inputs[2])
                nt.links.new(old, mix.inputs[1])
                nt.links.new(shell_.outputs[0], mix.inputs[2])
                if K.get("from"):                                                  # mép đang lan: một vệt sáng mảnh chạy dọc tay
                    edge, add = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeAddShader")
                    edge.inputs[0].default_value = (1.0, 0.72, 0.42, 1)
                    nt.links.new(n.op("MULTIPLY", n.op("MULTIPLY", on, n.op("SUBTRACT", 1.0, on)), 4.0 * float(K.get("edge", 0.28))), edge.inputs[1])
                    nt.links.new(mix.outputs[0], add.inputs[0])
                    nt.links.new(edge.outputs[0], add.inputs[1])
                    mix = add
            nt.links.new(mix.outputs[0], out.inputs["Surface"])
    was = None
    for f in range(min(p[0] for p in pairs) - 2, max(p[0] for p in pairs) + 3):    # lúc không nhìn xuyên: tắt hẳn phần bên trong
        off = all(inside.value(pairs, g) < 0.01 for g in (f - 1, f, f + 1))
        if off != was:
            for ob in deep:
                ob.hide_render = off
                ob.keyframe_insert("hide_render", frame=f)
            was = off
    return arm


SPOT = {"head": (0, -0.08, 1.56), "neck": (0, -0.06, 1.42), "chest": (0, -0.09, 1.22), "belly": (0, -0.10, 1.00), "pelvis": (0, -0.07, 0.84), "ear": (-0.075, -0.075, 1.505)}
SHOW = {"bone": ("bone_",), "muscle": ("flesh_leg", "flesh_arm", "flesh_trunk"), "vessel": ("flesh_artery", "flesh_vein"), "organ": ("organ_",), "heart": ("organ_heart", "organ_aorta", "organ_cava"), "lungs": ("organ_lungs", "organ_trachea"), "brain": ("brain",), "nerve": ()}


def _spots(at):
    if isinstance(at, str) or isinstance(at[0], (int, float)):
        at = [at]
    return np.array([SPOT[a] if a in SPOT else J[a] if isinstance(a, str) else a for a in at], float)


def _sweep(ob, pts, start, r):
    """D-071: lớp trong suốt lan dần dọc chi từ một chỗ, không hiện cái đùng. "xr" đổi từ khoảng cách tới trục thành quãng đường từ chỗ bắt đầu."""
    if ob.type != "MESH":
        return
    x, d = inner.co_of(ob), np.empty(len(ob.data.vertices), np.float32)
    ob.data.attributes["xr"].data.foreach_get("value", d)
    if "rest" in ob.data.attributes:
        x = np.empty(len(d) * 3, np.float32)
        ob.data.attributes["rest"].data.foreach_get("vector", x)
        x = x.reshape(-1, 3)
    far = np.linalg.norm(x - start, axis=1) / max(np.linalg.norm(p - start) for p in pts)
    ob.data.attributes["xr"].data.foreach_set("value", (0.66 * r * far + 10 * np.maximum(0, d - r)).astype(np.float32))


def _far(ob, pts, name):
    """Khoảng cách (dáng đứng) từ từng điểm của vật tới đường gấp khúc qua các mốc."""
    if ob.type == "CURVES":
        x = np.empty(len(ob.data.points) * 3, np.float32)
        ob.data.points.foreach_get("position", x)
        x = x.reshape(-1, 3).astype(float)
    elif "rest" in ob.data.attributes:
        x = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.attributes["rest"].data.foreach_get("vector", x)
        x = x.reshape(-1, 3).astype(float)
    else:
        x = inner.co_of(ob)
    d = np.linalg.norm(x - pts[0], axis=1)
    for a, b in zip(pts, pts[1:], strict=False):
        t = np.clip((x - a) @ (b - a) / max(1e-9, (b - a) @ (b - a)), 0, 1)
        d = np.minimum(d, np.linalg.norm(x - a - t[:, None] * (b - a), axis=1))
    if np.all(np.abs(pts[:, 0]) > 0.03) and abs(np.sign(pts[:, 0]).sum()) == len(pts):    # vùng ở một bên: không lan sang chân, tay bên kia
        d += np.clip(-x[:, 0] * np.sign(pts[0, 0]) + 0.004, 0, 0.01) * 100
        if np.all(np.abs(pts[:, 0]) > 0.15):                                       # cánh tay: không lan sang hông, sườn nằm sát bên
            on = ob.data.attributes.get("arm") if ob.type == "MESH" else None
            axis = np.interp(x[:, 2], [0.68, 0.80, 1.045, 1.31], [0.285, 0.245, 0.222, 0.158])
            if not on:
                d += np.clip(axis - 0.056 - np.abs(x[:, 0]), 0, 0.01) * 100 * (x[:, 2] < 1.30)
            else:                                                                 # vải, da: chỉ ống tay và cánh tay tan ra
                a = np.empty(len(x), np.float32)
                on.data.foreach_get("value", a)
                d += np.clip(0.6 - a, 0, 0.3) * 3
    at = ob.data.attributes.get(name) or ob.data.attributes.new(name, "FLOAT", "POINT")
    at.data.foreach_set("value", d.astype(np.float32))
    return d


HEAD = ("skin_w", "lash", "brow", "tooth", "gum", "cavity", *(f"{n}{q}" for n in ("socket", "sclera") for q in "RL"))
HATS = ("cap", "cap_back", "tophat", "flatcap", "hardhat", "beanie", "bike", "sky")


def hides(kind, u):
    """Độ dài dọc chi (mét) mà ống tay / ống quần dài tới u che được."""
    a, b = L1[kind]
    return u * a if u <= 1 else a + (u - 1) * b


def tuck(skin, sleeve, leg, neck=0.016):
    """Da trong ống tay, ống quần thụt nhẹ dần từ mép vải (sleeve, leg = vị trí mép): nhìn vào ống thấy da, không thấy khoảng đen, da không trồi qua vải. Da dưới đường viền cổ áo lún dần vào trong: xương đòn không trồi qua vải, nhìn từ trên xuống không thấy khoảng đen."""
    x, no = inner.co_of(skin), np.empty(len(skin.data.vertices) * 3, np.float32)
    skin.data.vertices.foreach_get("normal", no)
    arm = np.empty(len(x), np.float32)
    skin.data.attributes["arm"].data.foreach_get("value", arm)
    d = (x - np.array(NECK)) @ np.array(NECK_N)
    deep = np.clip((0.012 - d) * 0.60 * neck / 0.016, 0, neck) * ((arm < 0.5) & (x[:, 2] > 1.2))
    for q, sg in (("R", -1), ("L", 1)):
        for kind, end, mine in (("arm", sleeve, arm > 0.5), ("leg", leg, (arm < 0.5) & (x[:, 2] < 0.7))):
            t1, t2, _th, _d = limb_at(x, kind, q, REST)
            t = np.where(t2 > 0, t2 + L1[kind][0], t1)
            deep += (x[:, 0] * sg >= 0) * mine * st((end - 0.004 - t) / 0.045) * 0.0085
    off = no.reshape(-1, 3) * deep[:, None]
    for kb in skin.data.shape_keys.key_blocks if skin.data.shape_keys else ():
        q = np.empty(len(x) * 3, np.float32)
        kb.data.foreach_get("co", q)
        kb.data.foreach_set("co", (q - off.ravel()).astype(np.float32))
    skin.data.vertices.foreach_set("co", (x - off).ravel())


def undress(skin, sleeve=0.0, leg=0.0, ankle=-1.0, hands=False, neck=0.016):
    """Bỏ phần da nằm dưới vải, giày, găng: không bao giờ thò qua vải, card cũng nhẹ hơn."""
    x = inner.co_of(skin)
    arm = np.empty(len(x), np.float32)
    skin.data.attributes["arm"].data.foreach_get("value", arm)
    gone = np.zeros(len(x), bool)
    for q, sg in (("R", -1), ("L", 1)):
        side = x[:, 0] * sg >= 0
        for kind, end, mine in (("arm", sleeve, arm > 0.5), ("leg", leg, (arm < 0.5) & (x[:, 2] < 0.7))):
            t1, t2, _th, _d = limb_at(x, kind, q, REST)
            t = np.where(t2 > 0, t2 + L1[kind][0], t1)
            gone |= side & mine & (t < end)
        if hands:
            t1, t2, _th, _d = limb_at(x, "arm", q, REST)
            gone |= side & (arm > 0.5) & (t2 > L1["arm"][1] - 0.012)
    room = np.clip(neck - np.clip(np.abs(x[:, 0]) - 0.070, 0, None) * 1.8, min(neck, -0.008), neck)      # chỉ giữ da sát cổ; da cầu vai để lại là lòi qua áo khi nghiêng người
    gone |= ((arm < 0.5) & (x[:, 2] < ankle)) | ((arm < 0.5) & (x[:, 2] > 1.2) & ((x - np.array(NECK)) @ np.array(NECK_N) < -room))
    drop(skin, gone)


# ================================================================ mặc đồ
SKIN, HAIR = "#d8a583", "#20140e"
DEFAULT = {"build": "man", "skin": SKIN, "hair": HAIR, "hairdo": None, "top": "tee", "bottom": "slim", "shoes": "runners", "hat": None, "suit": None, "xray": None}
TINT = {"tee": "#e9e6df", "longsleeve": "#39434f", "halfzip": "#24303c", "sweater": "#b9a78c", "hoodie": "#5d6b62", "jacket": "#22303f", "puffer": "#2f4a3f", "overshirt": "#6b6a4c", "tank_covered": "#3a5568", "polo": "#27405a", "coat": "#e8e8e6",
        "dress_skate": "#5a1f3a", "shorts": "#26292e", "trousers": "#3a3a3d", "slim": "#4b463e", "joggers": "#33363b", "jeans": "#2c4059", "leggings": "#1d1f24", "runners": "#dfe3e6", "sneakers": "#e8e6e0", "boots": "#6e4a2c", "skates": "#ecebe8", "suit": "#1f6f74", "flight": "#27477a", "climbing": "#3a6b74",
        "cap": "#2b3440", "cap_back": "#2b3440", "flatcap": "#5a5245", "tophat": "#141416", "glasses": "#1b1b1d", "blazer": "#262b36", "hardhat": "#e8b21e", "shirt": "#dfe6ee", "shirt_rolled": "#cfdbe8", "parka": "#46543f", "raincoat": "#e3b32c", "backpack": "#33424f", "tie": "#7a2530", "watch": "#1b1d21", "belt": "#2a1c13", "beanie": "#8a4a2c", "bike": "#d9dbde", "gloves": "#1c1d20", "scarf": "#8c3b32", "socks": "#e6e5e1"}


def part(v):
    """"hoodie" | "hoodie:#224466" | ["hoodie", "#224466", "#ffffff"] → (loại, màu, màu nhấn)."""
    if not v:
        return None, None, None
    v = v.split(":") if isinstance(v, str) else list(v)
    v += [None] * (3 - len(v))
    return v[0], v[1] or TINT.get(v[0]), v[2]


def piece(key, make):
    """Một món đồ đã may, lưu sẵn trong assets/lib/closeups/_figure."""
    def alone():
        out = make()
        if not any(ob.type == "ARMATURE" for ob in out):                           # không kéo theo khung xương của bản lưu: lúc mặc mới gắn vào người
            for ob in out:
                ob.parent = None
                for m in ob.modifiers:
                    if m.type == "ARMATURE":
                        m.object = None
        return out
    return F.take(F.lib(f"w_{CODE}{json.dumps(key)}", alone, "figure.py", "anatomy.py", "inner.py"))


def paint(objs, name, color):
    for ob in objs:
        for m in ob.data.materials:
            if m and m.name.split(".")[0] == name:
                if "dye" in m:
                    dye(m, color)
                else:
                    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)


def sewn(kind, v, build_):
    """Các vật của áo hoặc quần, đã nhuộm màu."""
    n, c, c2 = part(v)

    def make():
        s, mats = (make_top if kind == "top" else make_bottom)(n, build_)
        return [drape.drape(emit(n, s, mats, cap=shoulder(n) if kind == "top" else None), n, kind == "bottom")]
    got = list(piece([kind, n, build_], make).values())
    paint(got, n, R.hexlin(c))
    paint(got, f"{n}_rib", R.hexlin(c2 or c))
    if c2:
        for m in ("lacing", f"{n}_tape"):
            paint(got, m, R.hexlin(c2))
    return got


def shoulder(n):
    """Bán kính cầu vai: da 6 cm cộng độ dày áo."""
    return 0.0600 + dict(TOP[n]["ease"])[1.25] * 0.42


def shod(v):
    n, c, c2 = part(v)
    if n in (None, "bare"):
        return []

    def make():
        if n == "socks":
            return [from_skin("socks", lambda x, a: (a < 0.5) & (x[:, 2] < 0.19), 0.0014, [fabric("socks", (0.8, 0.8, 0.78), "wool")], 4, cuts=[((0, 0, 0.155), (0, 0, 1), 0)])]
        if n == "kneesocks":                                                       # tất bó y khoa cao tới dưới gối
            return [from_skin("socks", lambda x, a: (a < 0.5) & (x[:, 2] < 0.44), 0.0016, [fabric("kneesocks", (0.8, 0.8, 0.78), "jersey")], 4, cuts=[((0, 0, 0.405), (0, 0, 1), 0)])]
        s, mats = shoe(n)
        return [emit("shoeR", s, mats, pose=None, ease=0, keep_volume=False), emit("shoeL", mirror(s), mats, pose=None, ease=0, keep_volume=False)]
    got = list(piece(["shoes", n], make).values())
    paint(got, n if n in ("socks", "kneesocks") else f"shoe_{n}", R.hexlin(c))
    if c2:
        accent(got, f"shoe_{n}", c2)
    return got


def lift(look=None):
    """Mang giày này thì gan bàn chân cao hơn mặt đất bao nhiêu mét: cộng vào độ cao hông và cổ chân của tư thế."""
    look = {**DEFAULT, **(look or {})}
    n = "moon" if look["suit"] == "astronaut" else part(look["shoes"])[0]
    return LIFT.get(n or "bare", SOLE_THICK)


def tint(v, name):
    """True | "#hex" → màu."""
    return R.hexlin(v if isinstance(v, str) and v.startswith("#") else TINT[name])


SUITED = {"astronaut": dict(arm=1.88, leg=1.86), "skydive": dict(arm=1.92, leg=1.90), "flight": dict(arm=1.92, leg=1.90)}


def build(look=None):
    """Dựng một người theo `look` (xem đầu file) → khung xương tên "rig"."""
    look = {**DEFAULT, **(look or {})}
    kind, suit = look["build"], look["suit"]
    if suit == "lab":
        look = {**look, "top": "coat:#ecedec", "suit": None}
        suit = None
    if suit == "skydive":
        look = {**look, "hat": look["hat"] or "sky", "gloves": look.get("gloves", True)}
    hat = part(look["hat"])[0] if suit != "astronaut" else None
    seen = look.get("xray")
    show = tuple(p for w in (seen or {}).get("show", ("bone", "muscle", "nerve")) for p in SHOW[w])
    got = F.take(F.body(), lambda n: n == "rig" or n in HEAD or (seen and n.startswith(show or ("-",))))
    deep = {n: ob for n, ob in got.items() if n != "rig" and n not in HEAD}
    arm, tone = got["rig"], R.hexlin(look["skin"])
    top_, bot, feet = part(look["top"])[0], part(look["bottom"])[0], part(look["shoes"])[0]
    worn = []
    if suit:
        worn += piece(["suit", suit, kind, look.get("visor", "down")], (lambda: make_astronaut(kind, look.get("visor", "down"))) if suit == "astronaut" else (lambda: make_skydive(kind, suit == "skydive"))).values()
        if suit != "astronaut":
            c, c2 = (part(["suit", *part(look.get("suit_color", "suit"))[1:]])[1:] if ":" in str(look.get("suit_color")) else (look.get("suit_color") or TINT[suit if suit == "flight" else "suit"], None))
            paint(worn, "suit", R.hexlin(c))
            if c2:
                accent(worn, "suit", c2)
        else:
            feet = "moon"
    else:
        worn += sewn("top", look["top"], kind) + sewn("bottom", look["bottom"], kind)
    if feet != "moon":
        worn += shod(look["shoes"])
    if feet in ("runners", "sneakers"):
        g = list(piece(["liner"], lambda: [from_skin("liner", lambda x, a: (a < 0.5) & (x[:, 2] < 0.12) & (x[:, 2] > -0.03), 0.0010, [fabric("socks", (0.8, 0.8, 0.78), "jersey")], cuts=[((0, 0, 0.088), (0, 0.12, 1), 0)], sink=lambda x: 0.0062 * st((0.036 - x[:, 2]) / 0.022))]).values())
        if isinstance(look.get("socks"), str):
            paint(g, "socks", R.hexlin(look["socks"]))
        worn += g
    if not suit and (top_ == "dress_skate" or feet == "skates"):                   # váy trượt băng: bỏ phần quần tất nằm dưới váy và trong cổ giày, khỏi thò qua vải khi nhấc đùi, gập cổ chân
        for ob in (o for o in worn if o.name.startswith(bot)):
            z = inner.co_of(ob)[:, 2]
            drop(ob, ((z > 0.655) & (top_ == "dress_skate")) | ((z < 0.092) & (feet == "skates") & (bot == "leggings")))
    if feet == "boots" and bot not in ("shorts", "leggings"):                      # ống quần phủ ngoài cổ giày
        for ob in (o for o in worn if o.name.startswith("shoe")):
            lace = {i for p in ob.data.polygons if p.material_index == 3 for i in p.vertices}
            z = inner.co_of(ob)[:, 2]
            drop(ob, (z > 0.075) | ((z > 0.018) & np.isin(np.arange(len(z)), list(lace))))
    if look.get("gloves") and suit != "astronaut":
        g = list(piece(["gloves"], lambda: [from_skin("gloves", lambda x, a: (a > 0.5) & _past_wrist(x, -0.055), 0.0020, [fabric("gloves", (0.02, 0.02, 0.022), "stretch")], 3, cuts=[wrist_cut(q, -0.032) for q in "RL"])]).values())
        paint(g, "gloves", tint(look["gloves"], "gloves"))
        worn += g
    if not suit:
        if top_ in ("shirt", "shirt_rolled") and look.get("belt", True):
            worn += _small("belt", look.get("belt", True), ["belt", kind], lambda: make_belt(kind))
        if look.get("tie"):
            worn += _small("tie", look["tie"], ["tie", top_, kind], lambda: make_tie(top_, kind))
        if look.get("backpack"):
            worn += _small("backpack", look["backpack"], ["backpack", top_, kind], lambda: make_backpack(top_, kind))
        if look.get("scarf"):
            worn += _small("scarf", look["scarf"], ["scarf"], make_scarf)
    if look.get("watch"):
        worn += _small("watch", look["watch"], ["watch"], make_watch)
    shade = R.hexlin(look["hair"])
    hairdo = look["hairdo"] or {"woman": "long"}.get(kind, "short")
    under = hat if hat in HATS else "beanie" if suit == "astronaut" and hairdo in ("long", "bob", "curly", "ponytail", "bun") else None
    if suit == "astronaut" and hairdo in ("long", "bob", "curly", "ponytail", "bun"):
        hairdo, under = "short", None                                              # trong mũ kín: tóc gọn
    hair = list(piece(["hair", hairdo, under], lambda: make_hair(hairdo, under)).values())
    if look.get("beard"):
        style = look["beard"] if isinstance(look["beard"], str) else "beard"
        hair += list(piece(["beard", style], lambda: make_beard(style)).values())
    paint([ob for ob in hair if ob.type == "MESH"], "hairdo", tuple(c * (0.9 if hairdo in ("short", "buzz") else 0.38) for c in shade))
    for ob in hair:
        if ob.type == "CURVES":
            shades(ob.data.materials[0], shade)
    worn += hair
    for k in ("hat", "headphones", "earbuds", "glasses"):
        n, c, _c2 = part(look["hat"]) if k == "hat" and hat else (k if look.get(k) and k != "hat" else None, look.get(k) if isinstance(look.get(k), str) else None, None)
        if n:
            g = list(piece(["hat", n], lambda n=n: make_hat(n)).values())
            for m in (n, f"{n}_rib", *(["helmet"] if n in ("bike", "sky") else [])) if c else ():
                paint(g, m, R.hexlin(c))
            worn += g
    old = look.get("age") == "old"
    skin = F.skin_mat(tone)
    ictface.person(got.values(), look)
    if old:
        wrinkle(skin)
    F.wear(got["skin_w"], skin)
    paint([got["brow"]], "brow", tuple(c * 1.3 + 0.012 for c in shade))
    k_top, k_bot = TOP.get(top_), BOTTOM.get(bot)
    sleeve = hides("arm", SUITED[suit]["arm"]) - 0.022 if suit else hides("arm", k_top["arm"][-1][0]) - (0.048 if top_ in ("tee", "polo", "tank_covered") else 0.022)
    legs = hides("leg", SUITED[suit]["leg"]) - 0.022 if suit else hides("leg", k_bot["leg"][-1][0]) - (0.14 if bot == "shorts" else 0.022)
    undress(got["skin_w"], sleeve, legs, {"bare": -1, "socks": 0.125, "kneesocks": 0.375, "climbing": -0.012, "skates": 0.100, None: -1}.get(feet, 0.062), bool(look.get("gloves")) or suit == "astronaut", 0.042 if suit != "astronaut" else -0.012)
    if suit != "astronaut":
        tuck(got["skin_w"], *((hides("arm", SUITED[suit]["arm"]), hides("leg", SUITED[suit]["leg"])) if suit else (hides("arm", k_top["arm"][-1][0]), hides("leg", k_bot["leg"][-1][0]))), neck=look.get("tuck", 0.016))   # người nằm, đầu ngửa: "tuck" 0.034 để da vai không trồi qua cổ áo
    if kind != "man":
        inner.write(got["skin_w"], "beard", np.zeros(len(got["skin_w"].data.vertices)))
        gentle([ob for n, ob in got.items() if ob.type == "MESH" and n not in deep], kind)
    if kind == "kid":
        arm.pose.bones["head"].scale = look.get("head") or (1.16,) * 3              # head = (ngang, cao, sâu): em bé tập đi đầu to hơn trẻ lớn
    got["skin_w"].name = "skin"
    if suit == "astronaut" and look.get("visor", "down") == "down" and not seen:   # kính vàng đóng: không có khuôn mặt nào bên trong, nhìn góc nào cũng kín
        gone = [*(o for n, o in got.items() if n != "rig"), *hair]
        got, worn = {"rig": arm}, [ob for ob in worn if ob not in hair]
        for ob in gone:
            bpy.data.objects.remove(ob)
    if seen:
        deep = _inside(got, deep, seen, arm)
    F.hang({**{n: ob for n, ob in got.items() if n not in deep}, **deep, **{ob.name: ob for ob in worn}}, arm)
    if seen:
        xray([ob for n, ob in got.items() if n not in deep and n != "rig"] + worn, ("skin", "lid", "lip"), list(deep.values()), seen, arm)
    return arm


def _inside(got, deep, K, arm):
    """Phần bên trong: bỏ những khối ở xa vùng nhìn, gắn vật liệu xương, não, dây thần kinh."""
    import clips_body  # noqa: PLC0415
    import inside  # noqa: PLC0415
    pts, r, out = _spots(K.get("at") or ["head", "pelvis"]), float(K.get("r", 0.16)), {}
    bone = clips_body.bone_mat()
    for n, ob in deep.items():
        far = _far(ob, pts, "xr")
        if far.min() > r:
            bpy.data.objects.remove(ob)
            got.pop(n)
            continue
        if ob.type == "MESH" and not ob.data.shape_keys and (far > r + 0.05).any():
            drop(ob, far > r + 0.05)                                               # bỏ hẳn phần không bao giờ hiện: nhẹ card, không còn mạch kéo dài qua thân
        if ob.type == "MESH" and np.all(np.abs(pts[:, 0]) > 0.15):                 # mạch máu cạnh hông không được bám theo thân khi tay giơ lên
            ids = {g.index for g in ob.vertex_groups if g.name[:-1] in ("arm", "fore", "hand") or (g.name[0] == "f" and g.name[1:2].isdigit())}
            body_ = np.array([sum(g.weight for g in v.groups if g.group not in ids) for v in ob.data.vertices])
            drop(ob, (body_ > 0.5) & (inner.co_of(ob)[:, 2] < 1.22))
        if n == "brain":
            F.wear(ob, inside.brain_mat({"brain": K["brain"]} if K.get("brain") else {}))
        elif n.startswith("bone_") and n not in ("bone_ribs", "bone_front"):
            F.wear(ob, bone)
        ob.cycles.use_deform_motion = False
        out[n] = ob
    if "nerve" in K.get("show", ()):
        end = int(max((f for f, _v in K.get("amount") or [(300, 1)]), default=300)) + 60
        out["nerve"] = F.Nerve(arm, inside.nerve_mat({k: K[k] for k in ("signal", "beat", "noise", "cut", "start") if k in K}, end), side=K.get("side", "R")).ob
        out["nerve"].parent = arm
        inner.write(out["nerve"], "rest", inner.co_of(out["nerve"]), "FLOAT_VECTOR")
    return out


def _small(name, v, key, make):
    if not v:
        return []
    got = list(piece(key, make).values())
    paint(got, name, tint(v, name))
    return got


def accent(objs, name, color):
    for ob in objs:
        for m in ob.data.materials:
            if m and m.name.split(".")[0] == name and "mark" in m:
                m.node_tree.nodes[m["mark"]].inputs[7].default_value = (*R.hexlin(color), 1)


def wrinkle(m):
    """Da người lớn tuổi: rãnh ngang trán, chân chim, rãnh cười, đốm sậm nhẹ."""
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    was = p.inputs["Normal"].links[0].from_node
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 0.8, 0.0036
    far, half = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
    far.operation, far.inputs[1].default_value, half.operation = "SUBTRACT", 0.5, "ABSOLUTE"
    nt.links.new(R._noise(nt, R._coords(nt, (0.35, 0.5, 1.6), "rest"), 75, 3, 0.55), far.inputs[0])
    nt.links.new(far.outputs[0], half.inputs[0])
    nt.links.new(half.outputs[0], b.inputs["Height"])
    nt.links.new(b.outputs[0], was.inputs["Normal"])


def gentle(obs, kind):
    """Nắn mặt, cổ, cẳng tay cho nữ, thiếu niên, trẻ em: hàm gọn, cổ thon, tay mảnh. Cùng một phép cho mọi lớp và mọi khoá mặt."""
    a = {"woman": 1.0, "teen": 0.7, "kid": 0.9}[kind]

    def warp(x):
        x = x.copy()
        z, head = x[:, 2], np.abs(x[:, 0]) < 0.13
        jaw = st((1.487 - z) / 0.045) * st((z - 1.395) / 0.03) * st((-0.06 - x[:, 1]) / 0.05) * head
        x[:, 0] *= 1 - 0.095 * a * jaw
        chin = st((1.452 - z) / 0.02) * st((-0.13 - x[:, 1]) / 0.03) * head
        x[:, 2] += 0.0035 * a * chin
        nose = np.exp(-(x[:, 0] / 0.016) ** 2 - ((z - 1.489) / 0.016) ** 2) * st((-0.178 - x[:, 1]) / 0.02)
        x[:, 1] += 0.0040 * a * nose
        x[:, 0] *= 1 - 0.14 * a * nose
        neck = st((1.440 - z) / 0.03) * st((z - 1.33) / 0.05) * head
        x[:, 0] *= 1 - 0.10 * a * neck
        x[:, 1] = -0.065 + (x[:, 1] + 0.065) * (1 - 0.10 * a * neck)
        for q, sg in (("R", -1), ("L", 1)):
            for lim, k, part_ in (("arm", 0.12, x[:, 0] * sg > 0.17), ("leg", 0.06, (x[:, 0] * sg > 0) & (z < 0.6) & (np.abs(x[:, 0]) < 0.17))):
                t1, t2, _th, _d = limb_at(x, lim, q, REST)
                A0, B0, C0 = (np.array(J[n + q]) for n in CHAIN[lim][:3])
                d1, d2 = unit((B0 - A0)[None])[0], unit((C0 - B0)[None])[0]
                on = np.where((t2 > 0)[:, None], B0 + t2[:, None] * d2, A0 + t1[:, None] * d1)
                f = k * a * part_ * st((L1[lim][1] + 0.02 - t2) / 0.05)
                x = on * f[:, None] + x * (1 - f)[:, None]
        return x
    for ob in obs:
        if ob.name.startswith("brow") and kind != "teen":                          # lông mày mảnh hơn
            c = inner.co_of(ob)
            at = np.clip((np.abs(c[:, 0]) * 400).astype(int), 0, 39)
            mid = np.bincount(at, c[:, 2], 40) / np.maximum(np.bincount(at, minlength=40), 1)
            dz = (mid[at] - c[:, 2]) * 0.42
            for kb in ob.data.shape_keys.key_blocks if ob.data.shape_keys else ():
                q = np.empty(len(kb.data) * 3, np.float32)
                kb.data.foreach_get("co", q)
                q[2::3] += dz
                kb.data.foreach_set("co", q)
            c[:, 2] += dz
            ob.data.vertices.foreach_set("co", c.ravel())
        if ob.name.startswith(("sclera", "socket", "lash")):
            continue
        keys = ob.data.shape_keys.key_blocks if ob.data.shape_keys else []
        for kb in keys:
            c = np.empty(len(kb.data) * 3, np.float32)
            kb.data.foreach_get("co", c)
            kb.data.foreach_set("co", warp(c.reshape(-1, 3).astype(float)).astype(np.float32).ravel())
        ob.data.vertices.foreach_set("co", warp(inner.co_of(ob)).ravel())
        ob.data.update()


# ================================================================ người nền
def extra(look=None, lod=1):
    """Người trong đám đông: một lưới duy nhất dưới 25 nghìn mặt, không tóc sợi, không khoá mặt; cùng khung xương nên dùng chung Actor."""
    look = {**DEFAULT, **(look or {})}
    if look["suit"] == "lab":
        look = {**look, "top": "coat:#ecedec"}
    kind, hat = look["build"], part(look["hat"])[0]
    hairdo = look["hairdo"] or {"woman": "long"}.get(kind, "short")
    top_, bot, feet = part(look["top"])[0], part(look["bottom"])[0], part(look["shoes"])[0]
    feet = feet or "bare"
    got = piece(["extra", lod, kind, hairdo, hat, top_, bot, feet], lambda: _extra(kind, hairdo, hat, top_, bot, feet, 0.016 * lod ** 0.5))
    arm, ob = got["rig"], got["crowd"]
    colors = {"x_skin": look["skin"], "x_lip": look["skin"], "x_hair": look["hair"], "x_top": part(look["top"])[1], "x_bot": part(look["bottom"])[1], "x_shoe": part(look["shoes"])[1], "x_hat": part(look["hat"])[1]}
    for n, c in colors.items():
        if c:
            c = R.hexlin(c)
            paint([ob], n, c if n != "x_lip" else (c[0] * 0.62, c[1] * 0.40, c[2] * 0.40))
    F.hang({"crowd": ob}, arm)
    if kind == "kid":
        arm.pose.bones["head"].scale = (1.16,) * 3
    return arm


def _extra(kind, hairdo, hat, top_, bot, feet, vox):
    body = F.take(F.body(), lambda n: n in ("rig", "skin_w", "hairdo", "brow"))
    look = {"x_skin": 0.55, "x_lip": 0.5, "x_hair": 0.55, "x_top": 0.88, "x_bot": 0.85, "x_shoe": 0.6, "x_sole": 0.7, "x_eye": 0.2, "x_iris": 0.15, "x_hat": 0.8}
    mat = {n: R.solid(n, (0.5, 0.5, 0.5), rough=r) for n, r in look.items()}
    for n, c in (("x_sole", (0.030, 0.028, 0.027) if feet == "boots" else (0.75, 0.75, 0.73)), ("x_eye", (0.62, 0.57, 0.53)), ("x_iris", (0.02, 0.012, 0.008))):
        mat[n].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
    for n in ("x_skin", "x_top", "x_bot"):
        p = mat[n].node_tree.nodes["Principled BSDF"]
        if n == "x_skin":
            p.inputs["Subsurface Weight"].default_value, p.inputs["Subsurface Scale"].default_value = 0.3, 0.006
        else:
            R._bump(mat[n].node_tree, p, R._noise(mat[n].node_tree, R._coords(mat[n].node_tree, (1, 1, 0.5), "rest"), 16, 2, 0.5), 0.5, 0.006)
    skin = body["skin_w"]
    skin.shape_key_clear()
    undress(skin, hides("arm", TOP[top_]["arm"][-1][0]) - 0.03, hides("leg", BOTTOM[bot]["leg"][-1][0]) - 0.03, {"bare": -1, "socks": -1, "kneesocks": -1}.get(feet, 0.03))
    if kind != "man":
        gentle([body["skin_w"]], kind)
    made = []
    for n, lim, m in (("skin_w", 9000, "x_skin"), ("brow", 900, "x_hair")):
        ob = body[n]
        if ob.data.shape_keys:
            ob.shape_key_clear()
        inner.light(ob, lim)
        made.append((ob, m))
    for q in (-1, 1):
        for r, dy, m in ((0.0119, 0.0, "x_eye"), (0.0062, -0.0078, "x_iris")):
            ob = R.ball((0, 0, 0), r, mat[m], seg=10)
            ob.data.transform(Matrix.Translation((q * F.EYE.x, F.EYE.y + dy, F.EYE.z)) @ Matrix.Diagonal((1, 1 if m == "x_eye" else 0.75, 1, 1)))
            made.append((F.bind(ob, body["rig"], lambda _c: {"head": 1.0}), m))
    if hairdo not in ("bald", "buzz"):
        made.append((inner.light(body["hairdo"], 2600), "x_hair"))
        if hairdo in ("long", "bob", "curly", "ponytail", "bun"):
            v, f = _mane(hairdo)
            made.append((emit("mane", firm(Sheet(v, f), "head"), [], pose=None, sub=0), "x_hair"))
    for s, m, pose in ((make_top(top_, kind, vox, False)[0], "x_top", POSE), (make_bottom(bot, kind, vox, False)[0], "x_bot", POSE)):
        made.append((emit("p", s, [], pose=pose, sub=0, ease=0, cap=shoulder(top_) if m == "x_top" else None), m))
    if feet not in ("bare", "socks", "kneesocks"):
        s, _m = shoe(feet, 0.0105, False)
        for o in (s, mirror(s)):
            made.append((emit("p", o, [mat["x_shoe"], mat["x_sole"], mat["x_sole"], mat["x_sole"], mat["x_sole"]], pose=None, sub=0, ease=0), None))
    if hat in HATS:
        for ob in make_hat(hat):
            made.append((ob, "x_hat"))
    for ob, m in made:
        if m:
            F.wear(ob, mat[m])
            red = ob.data.attributes.get("lips")
            ob.data.polygons.foreach_set("material_index", [int(bool(red) and sum(red.data[i].value for i in p.vertices) > 0.5 * len(p.vertices)) for p in ob.data.polygons])
            if red:
                ob.data.materials.append(mat["x_lip"])
        for q in list(ob.modifiers):
            ob.modifiers.remove(q)
        ob.parent, ob.matrix_world = None, Matrix()
    for ob, _m in made:
        F.tag(ob) if "s" not in ob.data.attributes else None
    ob = inner.join([o for o, _m in made], "crowd")
    for a in [a.name for a in ob.data.attributes if a.name in ("edge", "sa", "sb", "turn", "mark", "fade", "flush", "beard", "lips", "ict", "free", "arm", "s")]:
        ob.data.attributes.remove(ob.data.attributes[a])
    count = lambda: sum(len(p.vertices) - 2 for p in ob.data.polygons)  # noqa: E731
    if count() > 24000:                                                            # gộp mặt phẳng nhất trước: vải thưa đi, mặt người giữ nét
        inner.light(ob, 24000 / count() * len(ob.data.polygons))
    m = ob.modifiers.new("arm", "ARMATURE")
    m.object, m.use_deform_preserve_volume = body["rig"], False
    print(f"wardrobe extra: {len(ob.data.polygons)} faces, {count()} tris")
    return [body["rig"], ob]


def _mane(kind):
    """Khối tóc đơn giản cho người nền."""
    if kind in ("ponytail", "bun"):
        T = np.array((0, 0.040, 1.572))
        return cord(smooth_path([T, T + (0, 0.030, 0.0), T + (0, 0.055, -0.045), T + (0, 0.050, -0.13), T + (0, 0.042, -0.23)], 14), [0.010, *np.linspace(0.021, 0.026, 6), *np.linspace(0.025, 0.004, 7)] + [0.004] * 4, 10) if kind == "ponytail" else _blob(T + (0, 0.012, 0.012), 0.031)
    if kind == "curly":
        v, f = dome(lambda a, e: 0.030 + 0.006 * math.sin(a * 9) * math.cos(e * 7), lambda a: 0.50 - 0.85 * float(st((abs((a + math.pi) % math.tau - math.pi) - 0.9) / 0.5)), 40, 14)
        return v, f
    low, rows = 1.33 if kind == "long" else 1.43, []
    for z in np.linspace(1.62, low, 14):
        zz = max(z, 1.40)
        a, _yf, yb = interp(SKULL, zz)
        back = yb if z > 1.42 else max(yb, float(interp(TRUNK, z)[2]) + 0.022)
        th = np.linspace(-2.05, 2.05, 24) + math.pi
        w = 0.016 + 0.012 * float(st((1.55 - z) / 0.1))
        rows.append(np.c_[np.sin(th) * (a + w), -0.070 - np.cos(th) * (back + w + 0.070), np.full(24, z)])
    v = np.concatenate(rows)
    f = [(i * 24 + j, i * 24 + j + 1, (i + 1) * 24 + j + 1, (i + 1) * 24 + j) for i in range(13) for j in range(23)]
    return v, f


def _blob(at, r):
    return loft([hoop(Vector(at) + Vector((0, 0, math.sin(t) * r)), (0, 0, 1), max(0.001, math.cos(t) * r), max(0.001, math.cos(t) * r), 14) for t in np.linspace(-1.55, 1.55, 9)])
