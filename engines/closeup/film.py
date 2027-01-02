"""D-055 — dựng cảnh phim bằng Blender từ cảnh three.js đang chạy: cùng dáng, cùng vật lý, cùng máy quay, cùng mốc từ; chỉ hình là mới.

blender -b --factory-startup -P engines/closeup/film.py -- <manifest.json>
manifest = {"scale": 100, "samples": 16, "shots": [{"grab": tệp cảnh, "out": thư mục, "frames": [...], "spec": takes.T1.blender đã đổi mốc ra khung}]}"""
import base64
import json
import math
import os
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: E402
import clips_body as B  # noqa: E402
import figure as F  # noqa: E402
import inner  # noqa: E402
import inside  # noqa: E402
import numpy as np  # noqa: E402
import rig as R  # noqa: E402
import sets  # noqa: E402
import shoot  # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

Y2Z = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))          # three: y lên · Blender: z lên
BACK = Y2Z.inverted()
turn = lambda v: Vector((v[0], -v[2], v[1]))  # noqa: E731
raw = lambda s, t=np.float32: np.frombuffer(base64.b64decode(s), t)  # noqa: E731
mat4 = lambda e: Matrix([[float(e[c * 4 + r]) for c in range(4)] for r in range(4)])  # noqa: E731


class Scene:
    def __init__(self, d, spec, samples):
        self.d, self.spec, self.frames = d, spec, d["frames"]
        self.sc = R.reset(max(self.frames) + 1, samples=samples)
        F_, n = len(self.frames), len(d["objs"])
        self.M, self.vis = raw(d["M"]).reshape(F_, n, 16), raw(d["vis"], np.uint8).reshape(F_, n)
        self.T = raw(d["T"]).reshape(F_, len(d["mats"]), 8)
        self.mats, self.meshes, self.imgs, self.late = {}, {}, {}, []
        self.native = spec.get("set")
        self.heroes = [i for i, crowd in enumerate(d["crowd"]) if not crowd][:1]
        self.fog = next((f for f in d["fog"] if f), None)

    # ---------------------------------------------------------------- vật liệu
    def image(self, key):
        if key not in self.imgs:
            fd, path = tempfile.mkstemp(suffix=".png")
            with os.fdopen(fd, "wb") as fh:
                fh.write(base64.b64decode(self.d["pics"][key]["url"].split(",", 1)[1]))
            im = bpy.data.images.load(path)
            im.pack()
            os.remove(path)
            self.imgs[key] = im
        return self.imgs[key]

    def texture(self, nt, key, data=False):
        q = self.d["pics"][key]
        uv, mp, tx = (nt.nodes.new(k) for k in ("ShaderNodeUVMap", "ShaderNodeMapping", "ShaderNodeTexImage"))
        mp.inputs["Scale"].default_value, mp.inputs["Location"].default_value = (*q["repeat"], 1), (*q["offset"], 0)
        tx.image, tx.extension = self.image(key), "EXTEND" if q["clamp"] else "REPEAT"
        if data or not q["srgb"]:
            tx.image.colorspace_settings.name = "Non-Color"
        nt.links.new(uv.outputs[0], mp.inputs[0])
        nt.links.new(mp.outputs[0], tx.inputs[0])
        return tx

    def material(self, k):
        if k in self.mats:
            return self.mats[k]
        m, tint = self.d["mats"][k], self.T[:, k]
        b = bpy.data.materials.new(m["name"] or f"m{k}")
        b.use_nodes = True
        nt = b.node_tree
        p, out = nt.nodes["Principled BSDF"], nt.nodes["Material Output"]
        n = inside.Nodes(nt)
        flat = m["type"] == "MeshBasicMaterial"
        rough = 0.6 if m["rough"] is None else min(1.0, max(0.12, m["rough"]))
        p.inputs["Roughness"].default_value, p.inputs["Metallic"].default_value = rough, m["metal"]
        p.inputs["Transmission Weight"].default_value = m["trans"]
        base = nt.nodes.new("ShaderNodeRGB").outputs[0]
        base.default_value = (*(float(x) for x in tint[0, :3]), 1)
        moving = [i for i in range(8) if np.ptp(tint[:, i]) > 1e-4]
        if any(i < 3 for i in moving):
            self._keys(nt, f'nodes["{base.node.name}"].outputs[0].default_value', tint[:, :3])
        info = nt.nodes.new("ShaderNodeObjectInfo")
        col = self._times(nt, base, info.outputs["Color"])                        # màu riêng từng bản nhân (cây, xe, gạch…)
        alpha = None
        if m["vcol"]:
            a = nt.nodes.new("ShaderNodeVertexColor")
            a.layer_name = "col"
            col = self._times(nt, col, a.outputs[0])
        if m["map"]:
            tx = self.texture(nt, m["map"])
            col, alpha = self._times(nt, col, tx.outputs[0]), tx.outputs[1] if m["clear"] else None
        if m["amap"]:
            alpha = self.texture(nt, m["amap"], data=True).outputs[0]
        nt.links.new(col, p.inputs["Base Color"])
        if m["emis"] and (tint[:, 7] * tint[:, 4:7].max(1)).max() > 1e-3:
            e = p.inputs["Emission Color"]
            e.default_value, p.inputs["Emission Strength"].default_value = (*(float(x) for x in tint[0, 4:7]), 1), float(tint[0, 7])
            if m["emap"]:
                rgb = nt.nodes.new("ShaderNodeRGB").outputs[0]
                rgb.default_value = e.default_value
                nt.links.new(self._times(nt, rgb, self.texture(nt, m["emap"]).outputs[0]), e)
            if 7 in moving:
                self._keys(nt, 'nodes["Principled BSDF"].inputs["Emission Strength"].default_value', tint[:, 7:8], single=True)
        surf = p.outputs[0]
        if flat:
            em = nt.nodes.new("ShaderNodeEmission")
            nt.links.new(col, em.inputs[0])
            surf = em.outputs[0]
        if self.fog and m["fog"] and not self.native:
            f = self.fog
            dist = nt.nodes.new("ShaderNodeCameraData").outputs["View Distance"]
            k2 = n.op("SUBTRACT", 1.0, n.op("POWER", 2.718, n.op("MULTIPLY", n.op("POWER", n.op("MULTIPLY", dist, f["d"]), 2.0), -1.0))) if f["d"] else n.step(dist, f["near"], f["far"])
            em, mx = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeMixShader")
            em.inputs[0].default_value = (*f["c"], 1)
            for s, t in ((k2, 0), (surf, 1), (em.outputs[0], 2)):
                nt.links.new(s, mx.inputs[t])
            surf = mx.outputs[0]
        if m["clear"] or alpha:
            v = nt.nodes.new("ShaderNodeValue")
            v.outputs[0].default_value = float(tint[0, 3])
            if 3 in moving:
                self._keys(nt, f'nodes["{v.name}"].outputs[0].default_value', tint[:, 3:4], single=True)
            fac = n.op("MULTIPLY", v.outputs[0], alpha) if alpha else v.outputs[0]
            tr = nt.nodes.new("ShaderNodeBsdfTransparent")
            mx = nt.nodes.new("ShaderNodeAddShader" if m["add"] else "ShaderNodeMixShader")
            if m["add"]:
                em = nt.nodes.new("ShaderNodeEmission")
                nt.links.new(col, em.inputs[0])
                nt.links.new(fac, em.inputs[1])
                nt.links.new(em.outputs[0], mx.inputs[0])
                nt.links.new(tr.outputs[0], mx.inputs[1])
            else:
                for s, t in ((fac, 0), (tr.outputs[0], 1), (surf, 2)):
                    nt.links.new(s, mx.inputs[t])
            surf = mx.outputs[0]
        nt.links.new(surf, out.inputs["Surface"])
        self.mats[k] = b
        return b

    @staticmethod
    def _times(nt, a, b):
        x = nt.nodes.new("ShaderNodeMix")
        x.data_type, x.blend_type, x.inputs[0].default_value = "RGBA", "MULTIPLY", 1
        nt.links.new(a, x.inputs[6])
        nt.links.new(b, x.inputs[7])
        return x.outputs[2]

    def _keys(self, nt, path, rows, single=False):
        fcs = R.curves(nt)
        for i in range(rows.shape[1]):
            fc = fcs.new(path) if single else fcs.new(path, index=i)
            fc.keyframe_points.add(len(self.frames))
            fc.keyframe_points.foreach_set("co", np.column_stack([self.frames, rows[:, i]]).astype(np.float32).ravel())
            fc.update()

    # ---------------------------------------------------------------- vật thể
    def mesh(self, key, mats):
        name = (key, tuple(mats))
        if name in self.meshes:
            return self.meshes[name]
        g = self.d["geos"][key]
        v = raw(g["p"]).reshape(-1, 3)
        i = raw(g["i"], np.uint32) if g["i"] else np.arange(len(v), dtype=np.uint32)
        lo, cnt = g["draw"]
        i = i[lo:lo + cnt] if cnt >= 0 else i[lo:]
        n = len(i) // 3
        me = bpy.data.meshes.new("g")
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", v.ravel())
        me.loops.add(n * 3)
        me.loops.foreach_set("vertex_index", i[:n * 3].astype(np.int32))
        me.polygons.add(n)
        me.polygons.foreach_set("loop_start", np.arange(0, n * 3, 3, dtype=np.int32))
        if g["uv"]:
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", raw(g["uv"]).reshape(-1, 2)[i[:n * 3]].ravel())
        if g["c"]:
            c = raw(g["c"]).reshape(-1, g["cs"])
            c4 = np.ones((len(c), 4), np.float32)
            c4[:, :g["cs"]] = c
            me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c4.ravel())
        for m in mats:
            me.materials.append(self.material(m))
        if g["groups"] and len(mats) > 1:
            idx = np.zeros(n, np.int32)
            for a, c, m in g["groups"]:
                idx[a // 3:(a + c) // 3] = m
            me.polygons.foreach_set("material_index", idx)
        me.update(calc_edges=True)
        if g["n"]:
            me.normals_split_custom_set_from_vertices(raw(g["n"]).reshape(-1, 3))
        self.meshes[name] = me
        return me

    def put(self, name, me, mats, shown=None, color=None):
        ob = bpy.data.objects.new(name, me)
        self.sc.collection.objects.link(ob)
        if color is not None:
            ob.color = (*color, 1)
        ob.rotation_mode = "QUATERNION"
        if len(mats) > 1 and np.ptp(np.array([[c for r in m for c in r] for m in mats]), axis=0).max() > 1e-6:
            R.bake(ob, "", mats, self.frames)
        else:
            ob.location, ob.rotation_quaternion, ob.scale = mats[0].decompose()
        if shown is not None and not shown.all():
            for f, on in zip(self.frames, shown, strict=True):
                ob.hide_render = not on
                ob.keyframe_insert("hide_render", frame=f)
        return ob

    def things(self):
        """Mọi vật trong cảnh three.js, trừ nhân vật chính (có người chi tiết thay) và phông (khi dùng nơi dựng sẵn của Blender)."""
        for k, o in enumerate(self.d["objs"]):
            shown = self.vis[:, k].astype(bool)
            if not shown.any() or o["sky"] or o["man"] in self.heroes or (self.native and o["env"]) or not o["geo"] or self._blob(o):
                continue
            first = int(np.argmax(shown))
            me = self.mesh(o["geo"][0][1], o["m"])
            world = [Y2Z @ mat4(e) for e in self.M[:, k]]
            if o["inst"]:
                self._instances(o, me, world, shown)
                continue
            ob = self.put(o["name"] or f"o{k}", me, world if np.ptp(self.M[:, k], axis=0).max() > 1e-6 else world[first:first + 1], shown)
            if len(o["geo"]) > 1:                                                 # hình khối đổi theo khung (dây, vệt, cờ): thay toạ độ đỉnh đúng khung
                ob.data = me.copy()
                self.late.append((ob, {self.frames[a]: g for a, g in o["geo"]}))

    def _blob(self, o):
        """Bóng tiếp đất giả của three.js (tấm phẳng trong mờ nằm sát sàn): Blender đã có bóng thật."""
        m, p = self.d["mats"][o["m"][0]], raw(self.d["geos"][o["geo"][0][1]]["p"]).reshape(-1, 3)
        return m["type"] == "MeshBasicMaterial" and m["clear"] and not m["add"] and len(p) <= 4 and not o["inst"] and np.ptp(p[:, 1]) < 1e-6

    def _instances(self, o, me, world, shown):
        rows, colors = o["inst"]["m"], raw(o["inst"]["c"]).reshape(-1, 3) if o["inst"]["c"] else None
        n = max(r[2] for r in rows)
        sets_ = [raw(r[1]).reshape(-1, 16) for r in rows]
        if len(rows) == 1 and np.ptp(np.array([[c for r in m for c in r] for m in world]), axis=0).max() < 1e-6:
            for i in range(n):
                self.put("i", me, [world[0] @ mat4(sets_[0][i])], shown, None if colors is None else colors[i])
            return
        at = np.searchsorted([r[0] for r in rows], range(len(self.frames)), side="right") - 1
        for i in range(n):                                                        # đàn vật chuyển động: mỗi bản một đường riêng
            ms = [world[k] @ mat4(sets_[a][i]) if i < len(sets_[a]) else Matrix.Scale(0, 4) for k, a in enumerate(np.maximum(at, 0))]
            self.put("i", me, ms, shown, None if colors is None else colors[i])

    def reshape(self, sc, _dg=None):
        for ob, geo in self.late:
            f = max((k for k in geo if k <= sc.frame_current), default=min(geo))
            v = raw(self.d["geos"][geo[f]]["p"])
            if len(v) == 3 * len(ob.data.vertices):
                ob.data.vertices.foreach_set("co", v)
                ob.data.update()

    # ---------------------------------------------------------------- ánh sáng, trời, máy
    def world(self):
        w = self.sc.world
        nt = w.node_tree
        bg = nt.nodes["Background"]
        sky = next((o["sky"] for k, o in enumerate(self.d["objs"]) if o["sky"] and self.vis[0, k]), None)
        n = inside.Nodes(nt)
        gen = nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(gen, sep.inputs[0])
        h = n.op("ADD", n.op("MULTIPLY", sep.outputs[2], 0.5), 0.5)
        hemi = next((q for ls, q in zip(self.d["lights"], self.d["light"][0], strict=True) if ls["type"] == "HemisphereLight" and q["on"]), None)
        if hemi:                                                                  # rọi sáng bằng đèn vòm của nơi đó, còn mắt máy thấy bầu trời
            k = hemi["k"] / math.pi * float(self.spec.get("ambient", 1.0))
            nt.links.new(R._ramp(nt, h, [(0.0, [c * k for c in hemi["ground"]]), (1.0, [c * k for c in hemi["color"]])]), bg.inputs[0])
        if not sky:
            return
        stops = [(0.35, sky["uLow"]), (0.5, sky["uHor"]), (0.63, sky["uMid"]), (0.92, sky["uTop"])]
        col = R._ramp(nt, h, stops)
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = turn(sky["uSun"])
        nt.links.new(gen, dot.inputs[0])
        s = n.op("MAXIMUM", dot.outputs["Value"], 0.0)
        g = n.op("MULTIPLY", n.op("ADD", n.op("MULTIPLY", n.op("POWER", s, 5.0), 0.32), n.op("MULTIPLY", n.op("POWER", s, 26.0), 0.4)), sky["uK"][0], clamp=True)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[7].default_value = (*sky["uSunC"], 1)
        nt.links.new(g, mx.inputs[0])
        nt.links.new(col, mx.inputs[6])
        eye, back, lp = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeLightPath")
        nt.links.new(mx.outputs[2], eye.inputs[0])
        nt.links.new(n.op("MAXIMUM", lp.outputs["Is Camera Ray"], lp.outputs["Is Glossy Ray"]), back.inputs[0])
        nt.links.new(bg.outputs[0], back.inputs[1])
        nt.links.new(eye.outputs[0], back.inputs[2])
        nt.links.new(back.outputs[0], nt.nodes["World Output"].inputs[0])

    def lights(self):
        """Đèn three.js và Blender cùng đơn vị vật lý: nắng = lux, đèn điểm = candela × 4π."""
        for i, ls in enumerate(self.d["lights"]):
            rows = [r[i] for r in self.d["light"]]
            q = max(rows, key=lambda r: r["k"] * r["on"])
            if ls["type"] == "HemisphereLight" or q["k"] * q["on"] < 0.02:
                continue
            kind = {"DirectionalLight": "SUN", "SpotLight": "SPOT", "PointLight": "POINT"}.get(ls["type"])
            if not kind:
                continue
            li = bpy.data.lights.new(ls["type"], kind)
            li.color, li.energy = q["color"], q["k"] * (1 if kind == "SUN" else 4 * math.pi)
            if kind == "SUN":
                li.angle = 0.03 if ls["shadow"] else 0.5
                li.use_shadow = ls["shadow"] or not any(x["shadow"] for x in self.d["lights"])
            else:
                li.shadow_soft_size = 0.18
            if kind == "SPOT":
                li.spot_size, li.spot_blend = min(3.1, ls["angle"] * 2), max(0.2, ls["soft"])
            ob = bpy.data.objects.new(ls["type"], li)
            self.sc.collection.objects.link(ob)
            ob.location = turn(q["at"])
            if q["to"]:
                ob.rotation_euler = (turn(q["to"]) - turn(q["at"])).to_track_quat("-Z", "Y").to_euler()

    def camera(self):
        cd = bpy.data.cameras.new("cam")
        cam = bpy.data.objects.new("cam", cd)
        self.sc.collection.objects.link(cam)
        self.sc.camera, cam.rotation_mode, cd.sensor_fit, cd.sensor_height, cd.clip_start, cd.clip_end = cam, "QUATERNION", "VERTICAL", 36, 0.01, 2000
        R.bake(cam, "", [Y2Z @ mat4(q["w"]) for q in self.d["cam"]], self.frames, scale=False)
        cd.dof.use_dof = True
        stop = {f: v for f, v in self.spec.get("fstop") or []} or {0: 2.6}
        fs = sorted(stop)
        for f, q in zip(self.frames, self.d["cam"], strict=True):
            cd.lens = 18 / math.tan(math.radians(q["fov"]) / 2)
            cd.dof.focus_distance = (Y2Z @ mat4(q["w"])).translation.__sub__(turn(q["look"])).length
            cd.dof.aperture_fstop = float(np.interp(f, fs, [stop[x] for x in fs]))
            for path in ("lens", "dof.focus_distance", "dof.aperture_fstop"):
                cd.keyframe_insert(path, frame=f)

    # ---------------------------------------------------------------- nhân vật
    def hero(self):
        who, K = self.spec.get("hero") or {}, self.spec
        light = R.hexlin(who["skin"]) if who.get("skin") else (0.68, 0.390, 0.270)
        end = max(self.frames)
        deep = bool(K.get("wave") or K.get("knee") or K.get("signal"))
        arm = F.build(light, B.bone_mat(), inside.nerve_mat(K, end + 1) if deep else None, inside.brain_mat(K), side=K.get("side", "R"))
        if who.get("shirt"):
            F.dye("shirt", R.hexlin(who["shirt"]))
        if who.get("hair"):
            F.dye("hairdo", R.hexlin(who["hair"]))
        rows = [{k: Y2Z @ mat4(e) @ BACK for k, e in r.items()} for r in self.d["men"][self.heroes[0]]]
        grab = (lambda f: inside.value(K["hold"], f)) if K.get("hold") else None
        F.follow(arm, rows, self.frames, who.get("hands"), grab, K.get("side", "R"), K.get("start") or 0)
        faces = [r[self.heroes[0]] for r in self.d.get("mood") or []]
        if faces and all(faces):
            F.feel(F.from_mood(faces), self.frames)
        self.hip = rows[0]["root"].translation - Vector((0, 0, 0.04))
        if deep:
            inner.alive(self.frames, self.spec.get("start") or 0)
            tight = max(K.get("knee") or [(self.frames[0], 0)], key=lambda q: q[1])[0]
            self.sc.frame_set(int(min(max(tight, self.frames[0]), self.frames[-1])))
            ob = bpy.data.objects["nerve"]
            s = np.empty(len(ob.data.vertices), np.float32)
            ob.data.attributes["s"].data.foreach_get("value", s)
            ids = np.nonzero(np.abs(s - 0.268) < 0.004)[0]
            inside.apply(K, ob.matrix_world @ (sum((ob.data.vertices[int(i)].co for i in ids), Vector()) / len(ids)), end + 1)
        else:
            for ob in list(bpy.data.objects):
                if ob.name.startswith(("bone_", "flesh_", "organ_")) or ob.name == "brain":
                    ob.hide_render = True
        return arm

    def build(self):
        self.things()
        if self.heroes:
            self.hero()
        if self.native:
            room, lamps = sets.SETS[self.native]
            had = set(bpy.data.objects)
            room(0.0, seat=self.hip.z - 0.098 * F.FIT)
            lamps(0.0, self.spec.get("start") or 0, self.spec.get("total") or 900)
            bpy.context.view_layer.update()                                        # đồ vừa dựng chưa có matrix_world đúng
            shift = Matrix.Translation((self.hip.x, self.hip.y + 0.075 * F.FIT, 0))
            for ob in set(bpy.data.objects) - had:
                ob.matrix_world = shift @ ob.matrix_world
        else:
            self.world()
            self.lights()
        self.camera()
        sc = self.sc
        sc.cycles.transparent_max_bounces = 48
        sc.render.use_motion_blur, sc.render.motion_blur_shutter = True, 0.45
        sc.view_settings.exposure = float(self.spec.get("exposure", 0.0))
        R.bloom(sc)
        if self.late:
            bpy.app.handlers.frame_change_post.append(self.reshape)
        return sc


def _group_key(shot):
    spec = shot["spec"]
    if not (spec.get("film") and spec.get("real") is not None and spec.get("cams")):
        return None
    cams = sorted(spec["cams"], key=lambda c: c["keys"][0]["f"])
    start = int(spec.get("start") or 0)
    live = lambda f: max((i for i, c in enumerate(cams) if c["keys"][0]["f"] <= f + start + 0.01), default=0)  # noqa: E731
    return (spec["film"], shot.get("scale"), shot.get("samples"), tuple(sorted({cams[live(f)]["stage"] for f in shot["frames"]})))


def _groups(shots):
    out = []
    for shot in shots:
        key = _group_key(shot)
        if key is not None and out and out[-1][0] == key:
            out[-1][1].append(shot)
        else:
            out.append((key, [shot]))
    return [g for _k, g in out]


def main():
    with open(sys.argv[sys.argv.index("--") + 1], encoding="utf-8") as fh:
        man = json.load(fh)
    for group in _groups(man["shots"]):
        t0 = time.time()
        if len(group) == 1:
            shot = group[0]
            with open(shot["grab"], encoding="utf-8") as fh:
                d = json.load(fh)
            bpy.app.handlers.frame_change_post.clear()
            film = shoot.Set(d["frames"], shot["spec"], shot.get("samples") or man["samples"]) if shot["spec"].get("cams") else Scene(d, shot["spec"], man["samples"])
            sc = film.build()
            sc.render.resolution_percentage = shot.get("scale") or man["scale"]
            os.makedirs(shot["out"], exist_ok=True)
            print(f"DUNG {shot['id']} {time.time() - t0:.1f}s {len(bpy.data.objects)} vật", flush=True)
            for f in shot["frames"]:
                fp, t1 = os.path.join(shot["out"], f"f{f:04d}.jpg"), time.time()
                sc.frame_set(f)
                if film.__class__ is shoot.Set:
                    film.cue(f)
                sc.render.filepath = fp + ".tmp.jpg"
                bpy.ops.render.render(write_still=True)
                os.replace(fp + ".tmp.jpg", fp)
                print(f"KHUNG {shot['id']} {f} {time.time() - t1:.2f}s", flush=True)
            continue
        grabs = []
        for shot in group:
            with open(shot["grab"], encoding="utf-8") as fh:
                grabs.append((shot, json.load(fh)))
        all_frames = sorted({f + int(s["spec"].get("start") or 0) for s, d in grabs for f in d["frames"]})
        cuts = [max(d["frames"]) + int(s["spec"].get("start") or 0) for s, d in grabs if d["frames"]]
        base_spec = {**group[0]["spec"], "start": 0, "cuts": cuts}
        bpy.app.handlers.frame_change_post.clear()
        film = shoot.Set(all_frames, base_spec, group[0].get("samples") or man["samples"])
        sc = film.build()
        sc.render.resolution_percentage = group[0].get("scale") or man["scale"]
        ids = "+".join(s["id"] for s in group)
        print(f"DUNG {ids} {time.time() - t0:.1f}s {len(bpy.data.objects)} vật", flush=True)
        for shot, _d in grabs:
            start_s = int(shot["spec"].get("start") or 0)
            os.makedirs(shot["out"], exist_ok=True)
            for f in shot["frames"]:
                fp, t1 = os.path.join(shot["out"], f"f{f:04d}.jpg"), time.time()
                g = f + start_s
                sc.frame_set(g)
                film.cue(g)
                sc.render.filepath = fp + ".tmp.jpg"
                bpy.ops.render.render(write_still=True)
                os.replace(fp + ".tmp.jpg", fp)
                print(f"KHUNG {shot['id']} {f} {time.time() - t1:.2f}s", flush=True)


main()
