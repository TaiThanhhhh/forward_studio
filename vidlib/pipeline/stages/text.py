"""Pipeline stage group: text."""
import copy
import os

from ... import (boardplan, codeshot, lang, narratives,
                 outro, qa, spine, textfx, textstyle)
from ...common import (FPS, ROOT, channel, duration_profile,
                       load_json, save_json)
from ...render.hud import interpolate_story_hud
from ..helpers import Stop, _fp


def build_loop_frame_outro(csb):
    """VIỆC 6 — Tạo shot OUTRO chế độ `loop_frame`: dựng lại đúng camera & bố cục frame 0 của shot 1
    (không dùng outro.js thẻ NEXT + robot). Tại u=1.0, camera và vật hero khớp frame 0 của shot 1."""
    shots = [s for s in (csb or {}).get("shots") or [] if isinstance(s, dict)]
    if not shots or not (shots[0].get("code") or {}).get("scene"):
        return None
    s0 = copy.deepcopy(shots[0])
    params = copy.deepcopy((s0.get("code") or {}).get("params") or {})
    # Đảo / đưa mọi key prop về đúng trạng thái u=0 ở cuối shot (u=1) để khớp frame 0
    for pr in params.get("props") or []:
        if isinstance(pr, dict):
            # R24: OUTRO không có VO — sự kiện theo từ của shot 1 (prop_actions/gestures/do) không căn được → bỏ
            for k in ("prop_actions", "gestures", "do"):
                pr.pop(k, None)
        if isinstance(pr, dict) and isinstance(pr.get("keys"), list) and len(pr["keys"]) >= 1:
            k0 = copy.deepcopy(pr["keys"][0])
            k0["u"] = 1.0
            if isinstance(k0.get("at"), dict):        # R24: chỉ bỏ mốc thời gian; `at: [x, y, z]` là vị trí frame 0
                k0.pop("at", None)
            k0.pop("t", None)
            k_start = copy.deepcopy(k0)
            k_start["u"] = 0.0
            pr["keys"] = [k_start, k0]
    cam = params.get("camera")
    if isinstance(cam, list) and len(cam) >= 1:
        c0 = copy.deepcopy(cam[0])
        c0["u"] = 1.0
        c0.pop("t", None)
        c_start = copy.deepcopy(c0)
        c_start["u"] = 0.0
        params["camera"] = [c_start, c0]
    params.pop("overlay2d", None)
    fill_val = s0.get("fill")
    if fill_val is None and (s0.get("frame_fill") or (csb or {}).get("frame_fill")):
        fill_val = 0.70
    return {
        "id": "OUTRO",
        "beat": "outro",
        "place": s0.get("place"),
        "foreground": s0.get("foreground"),
        "fill": fill_val,
        "frame_fill": s0.get("frame_fill"),
        "place_layers": s0.get("place_layers"),
        "hybrid_grammar": s0.get("hybrid_grammar"),
        "grade_lock": s0.get("grade_lock"),
        "code": {
            "engine": (s0.get("code") or {}).get("engine"),
            "scene": (s0.get("code") or {}).get("scene"),
            "params": params,
        },
    }


class TextStages:
    def s_text(self):
        """Chữ trong thế giới phim (text_fx, Tầng 1) + .srt + job/metadata của shot code."""
        from ... import autocaptions  # noqa: PLC0415

        style = self.sb["style_resolved"]
        cap_preset = autocaptions.resolve_preset(self.csb, self.want_captions, style)
        self.cap_preset = cap_preset
        self.csb["_captions_on"] = cap_preset != "off"
        layout_grid = channel().get("layout_grid") or {
            "header": [250, 370],
            "stage": [390, 1240],
            "captions": [1340, 1460],
        }
        self.csb["_layout_grid"] = layout_grid
        self.events = [] if self.spine() else textfx.build_events(self.csb, self.tl, self.vo,
                                                                   getattr(self, "analyses", {}), self.trims, style)
        self.text_report = textfx.timing_report(self.events)
        self.text_sfx = textfx.sfx_events(self.events)
        save_json(os.path.join(self.work, "captions.json"), self.text_report)
        if self.vo:
            qa.write_srt(self.vo, self.p("out", "captions.srt"))
        segs = {s["sid"]: s for s in self.tl["segments"]}
        self.code_jobs, self.code_cues = {}, []
        oshot = None
        if self.outro_code() and "OUTRO" in segs:
            o = self.csb.get("outro", {})
            if self.is_loop_frame_outro():
                oshot = build_loop_frame_outro(self.csb)
            if oshot is None:
                params = {
                    "teaser": o.get("teaser") or lang.copy("endscreen_title"),
                    "next_prefix": lang.copy("next_prefix"),
                    "follow": o.get("follow_text") or lang.copy("follow"),
                    **(o.get("params") or {}),
                }
                oshot = {"id": "OUTRO", "beat": "outro", "code": {"scene": o.get("scene", "outro"), "params": params}}
        # engine html: các shot motion liền nhau = một cú máy liền (vidlib/spine.py); render.py bỏ transition giữa chúng
        codeshot.assign_layouts(self.csb, style, [oshot])   # biến thể bố cục xoay vòng (engine html)
        arch_id = self.csb.get("archetype_resolved") or (
            self.csb.get("archetype") if self.csb.get("archetype") not in (None, "", "auto") else None
        )
        if self.csb.get("spine") is False:
            # vòng 27: cả video là MỘT thế giới (vd mặt cắt Trái Đất) → cắt cứng, không bay giữa các ô (lộ mép ô)
            self.html_spine = {}
        elif arch_id:
            extra_map = {"OUTRO": oshot} if oshot else {}
            all_shots = {s["id"]: s for s in self.csb.get("shots", [])}
            all_shots.update(extra_map)
            shot_ids = [s["id"] for s in self.csb.get("shots", [])]

            def _in_run(sh):
                return codeshot.is_3d(sh) and codeshot.engine_of(sh, style) in codeshot.SPINE_ENGINES

            def _entry(sh):
                if codeshot.engine_of(sh, style) != "html":
                    return {"scene": sh["code"]["scene"], "params": {}, "ghost": True}
                p = dict((sh.get("code") or {}).get("params") or {})
                if sh["id"] in shot_ids and "index" not in p:
                    p["index"] = [shot_ids.index(sh["id"]) + 1, len(shot_ids)]
                return {"scene": sh["code"]["scene"], "params": p}

            self.html_spine = spine.context(
                self.tl["segments"], all_shots, style,
                self.csb.get("slug") or self.csb.get("topic", ""), _in_run, _entry,
                prefer=narratives.moves(self.csb.get("narrative_resolved")),
                archetype=arch_id, calm=duration_profile(self.csb).get("name") == "explainer",
            )
        else:
            self.html_spine = codeshot.spine_context(self.csb, self.tl, style, {"OUTRO": oshot} if oshot else None)
        for s in self.csb["shots"]:
            s["spine_html"] = s["id"] in self.html_spine
        shots_by_id = {s["id"]: s for s in self.csb["shots"]}
        from ... import wordsync  # noqa: PLC0415
        word_events = []
        for s in self.code_shots():
            seg = segs.get(s["id"])
            if seg:
                s_job = codeshot.take_shot(self.csb, s, segs)          # vòng 25: shot thuộc một take → params chung + clock
                try:
                    self.code_jobs[s["id"]] = codeshot.job_for(
                        self.proj, self.csb, s_job, seg["n"], style,
                        self.html_spine.get(s["id"]), vo=self.vo, seg=seg, word_events=word_events,
                    )
                except wordsync.WordSyncError as ex:
                    raise Stop("lint_failed", str(ex)) from ex
        for ev in word_events:
            if ev.get("sfx"):
                self.code_cues.append((round(ev["t_abs"], 3), ev["sfx"]))
        if word_events:
            save_json(os.path.join(self.work, "word_sync.json"), word_events)
        if oshot:
            self.code_jobs["OUTRO"] = codeshot.job_for(self.proj, self.csb, oshot, segs["OUTRO"]["n"], style,
                                                       self.html_spine.get("OUTRO"))
        order = [x["id"] for x in self.csb["shots"]]
        zoom_next = {order[i - 1] for i in range(1, len(order))                 # vòng 21: shot đứng trước một zoom_through
                     if shots_by_id[order[i]].get("transition_in") == "zoom_through"}
        from ...render import shotcomp, shotdeps, shotstore  # noqa: PLC0415
        cache_on = shotcomp.enabled(self.csb)
        for sid, job in self.code_jobs.items():
            jdata = load_json(job, {})
            want_cap = bool(self.csb["_captions_on"]) and sid != "OUTRO"
            if isinstance(jdata, dict) and jdata and bool(jdata.get("anchors_out")) != (sid in zoom_next):
                jdata["anchors_out"] = sid in zoom_next        # engine html ghi meta.anchors_end (điểm đích hậu kỳ)
                save_json(job, jdata)
            hud_val = interpolate_story_hud(self.csb, self.tl, shots_by_id.get(sid), segs.get(sid))
            if isinstance(jdata, dict) and jdata:
                changed = False
                if jdata.get("captions_on") != want_cap or jdata.get("layout_grid") != layout_grid:
                    jdata["captions_on"] = want_cap
                    jdata["layout_grid"] = layout_grid
                    changed = True
                if hud_val is not None:
                    if jdata.get("story_hud") != hud_val:
                        jdata["story_hud"] = hud_val
                        changed = True
                elif "story_hud" in jdata:
                    jdata.pop("story_hud", None)
                    changed = True
                if cache_on and shotcomp.apply_pin(self.work, sid, jdata, codeshot.frames_dir(self.proj, sid), self.log):
                    changed = True
                if changed:
                    save_json(job, jdata)
            meta = self._code_meta(sid, job)
            t0 = segs[sid]["start_f"] / FPS
            pack = textstyle.load_style(style).get("sfx_pack") or {}    # gói SFX của style: cue chung → âm cụ thể
            self.code_cues += [(round(t0 + c["f"] / FPS, 3), pack.get(c["name"], c["name"])) for c in meta.get("cues", [])]
            self.code_texts = getattr(self, "code_texts", {})
            self.code_texts[sid] = meta.get("texts", [])
        held = sorted(shotstore.pins(self.work)) if cache_on else []
        if held:
            self.log(f"  ⚠ {len(held)} shot đang ghim bản dựng bằng mã cũ: {', '.join(held)} "
                     f"(bỏ ghim: studio.py shot {self.slug} --unpin)")
        if cache_on and self.code_jobs:
            shotdeps.update(self.work, {sid: load_json(j) for sid, j in self.code_jobs.items()}, log=self.log,
                            keep=set(shotstore.pins(self.work)))
        self.board = None
        if self.spine() or self.board_ids():
            media = boardplan.media_sources(self.proj, self.csb, self.tl, self.trims, self.ingested, extract=False)
            self.board_path, self.board = boardplan.build(self.proj, self.csb, self.tl, self.vo, style, media)
            self.code_cues += [(c["t"], c["name"]) for c in self.board["cues"]]
            for n in self.board["qa"]["notes"]:
                self.log("  ⚠ board: " + n)
        self.head("text", f"{len(self.events)} chữ text_fx · {len(self.code_jobs)} shot code"
                  + (f" · board.json ({self.board['assembly']}: {len(self.board['items'])} vật, "
                     f"{len(self.board['marks'])} dấu đỏ/nhãn, {len(self.board['cues'])} cue)" if self.board else "")
                  + (" · out/captions.srt" if self.vo else ""))

    def _code_meta(self, sid, job):
        mp = os.path.join(codeshot.code_dir(self.proj, sid), "meta.json")
        h = codeshot.coderender.job_hash(load_json(job))
        m = load_json(mp, {})
        if m.get("_hash") != h:
            m = codeshot.meta(job)
            m["_hash"] = h
            save_json(mp, m)
        return m

    def s_outro(self):
        if self.is_loop_outro():
            bf = int((self.csb.get("outro") or {}).get("bridge_frames") or 8)
            self.head("outro", f"Shorts: seamless_loop ({bf}f bridge về frame 0, bỏ thẻ outro tĩnh)")
            return
        from ... import deliver  # noqa: PLC0415
        want_16x9 = "youtube_16x9" in deliver.preset_names(self.platforms)
        if not want_16x9:
            self.head("outro", "Shorts: " + ("TITLE_GLITCH trên bảng (engine board)" if self.spine() else
                                              "cảnh code engine" if self.outro_code() else "template 2D")
                      + " · bỏ qua endscreen_16x9 (không xuất 16:9)")
            return
        es = self.p("out", "endscreen_16x9.mp4")
        fp = _fp(self.csb.get("outro", {}), channel()["outro"], channel().get("copy"), os.path.join(ROOT, "assets", "brand"))
        if self.fresh("outro", fp, [es]):
            return
        outro.render_endscreen(self.csb, es, self.p("out", "endscreen_16x9_guide.png"))
        self.mark("outro", fp)
        self.head("outro", "Shorts: " + ("TITLE_GLITCH trên bảng (engine board)" if self.spine() else
                                          "cảnh code engine" if self.outro_code() else "template 2D")
                  + " · YouTube: out/endscreen_16x9.mp4 (+ guide)")
