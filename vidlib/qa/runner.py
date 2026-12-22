"""Runner QA tập trung (Bước 6): chuẩn hoá mọi kiểm sang Check(id, label_vi, severity, value, limit, detail).

`qa.blocking` trong config/channel.json dùng danh sách `id` tiếng Anh cố định; nhãn tiếng Việt chỉ để hiển thị.
"""
import os
import re

from ..common import ROOT, channel, load_json, save_json, save_text
from .types import Check

# Bảng ánh xạ tiền tố nhãn tiếng Việt → id tiếng Anh cố định (giữ tương thích cho các module chưa trả Check trực tiếp)
LABEL_PREFIX_TO_ID = (
    ("kích thước", "dimensions"),
    ("fps", "fps"),
    ("số audio track", "audio_tracks"),
    ("codec", "codec"),
    ("loudness", "loudness"),
    ("true peak", "true_peak"),
    ("LRA", "lra"),
    ("freeze", "freeze"),
    ("black frame", "black_frame"),
    ("chữ đúng chính tả", "text_spelling"),
    ("không chồng chữ", "text_overlap"),
    ("màu BT.709", "color_bt709"),
    ("màu dải limited", "color_range"),
    ("pix_fmt", "pix_fmt"),
    ("faststart", "faststart"),
    ("bitrate tổng", "bitrate"),
    ("profile H.264", "h264_profile"),
    ("audio 48 kHz", "audio_48khz"),
    ("file hỏng", "corrupt_file"),
    ("nền tảng", "platform_metadata"),
    ("quyền thương mại BỊ CẤM", "rights_forbidden"),
    ("quyền:", "rights_note"),
    ("khung lặp giữa các video", "duplicate_frame"),
    ("chữ không đè hình", "text_on_object"),
    ("chữ không bị cắt mép", "text_clip"),
    ("phụ đề tách vùng hình", "caption_clearance"),
    ("mật độ thị giác", "visual_density"),
    ("chuyển động", "motion"),
    ("OCR đọc được", "ocr_readable"),
    ("sổ dữ kiện", "facts_ledger"),
    ("SEO Shorts", "seo_shorts"),
    ("hook", "hook"),
    ("diễn viên", "cast"),
    ("kịch bản giữ chân", "retention_script"),
    ("vòng câu hỏi", "question_arc"),
    ("màu đáp án", "accent_reveal"),
    ("độ sáng video", "video_brightness"),
    ("đoạn chết", "dead_air"),
    ("ánh sáng & tách viền", "lightcheck"),
    ("độ đầy khung & nhân vật shot hook", "hook_frame_fill"),
    ("độ đầy khung", "frame_fill"),
    ("nơi chốn 3 lớp", "place_missing"),
    ("hạn mức thẻ chữ", "card_share"),
    ("ngữ pháp hybrid", "hybrid_grammar"),
    ("nhân vật & bối cảnh", "cast_match"),
    ("cảnh nhìn bên trong", "inside_missing"),
    ("đồng nhất ánh sáng/màu", "shot_consistency"),
    ("độ lệch mốc từ", "word_sync"),
    ("ghim bản dựng", "pinned_old_code"),
    ("nguồn Flow", "flow_source_res"),
    ("tốc độ đọc phụ đề", "caption_cps"),
    ("phụ đề đè vật chính", "caption_overlap"),
    ("tỉ lệ âm thanh thư viện", "audio_library_share"),
    ("khớp vòng lặp", "loop_match"),
    ("hành động khớp động từ", "verb_motion"),
    ("nhất quán manifest", "manifest_drift"),
    ("độ phủ manifest", "manifest_coverage"),
    ("dự phòng giấy cắt", "asset_fallback"),
    ("ước lượng loài", "species_approx"),
    ("ước lượng nơi chốn", "location_approx"),
    ("câu đầu = câu hỏi tiêu đề", "title_spoken"),
    ("cài manh mối", "question_clue"),
    ("tỉ lệ khung đứng yên", "static_share"),
    ("clip Mixamo dự phòng", "clip_fallback"),
    ("phủ sự kiện theo câu", "beat_coverage"),
    ("độ lệch vị trí qua cắt cảnh", "cut_jump"),
    ("hậu quả thấy được sau nguyên nhân", "effect_missing"),
    ("path tracer dự phòng", "pathtrace_fallback"),
    ("hình khớp lời từng shot (shot_match)", "shot_match"),
    ("rủi ro hình đồ hoạ / y khoa (graphic_risk)", "graphic_risk"),
    ("độ giựt hình (jitter)", "jitter"),
    ("tiêu đề chương không đè hình (title_over_subject)", "title_over_subject"),
    ("nhãn không đè vật chính (label_over_subject)", "label_over_subject"),
    ("phụ đề né vật chính (caption_over_subject)", "caption_over_subject"),
    ("bố cục & squint test (composition)", "composition"),
    ("một điểm nhìn (competing_focus)", "competing_focus"),
    ("độ rối nền (clutter)", "clutter"),
    ("độ khớp bảng màu mạch truyện (color_script_drift)", "color_script_drift"),
    ("luật trục 180° qua điểm cắt (axis_break)", "axis_break"),
    ("dẫn mắt qua điểm cắt (eyeline_jump)", "eyeline_jump"),
    ("độ lệch phong cách so khung mẫu (style_drift)", "style_drift"),
    ("mảng đen trống không chi tiết (empty_void)", "empty_void"),
    ("mật độ chi tiết nền set (flat_set)", "flat_set"),
    ("tách sáng & màu nhân vật khỏi nền (actor_separation)", "actor_separation"),
    ("nét mực trên bề mặt set (set_ink)", "set_ink"),
    ("shadow dìm đen (crushed_blacks)", "crushed_blacks"),
    ("nhân vật bám set & bóng tiếp xúc (floating_actor)", "floating_actor"),
    ("phát âm chuẩn thuật ngữ (pronunciation)", "pronunciation"),
    ("đồng nhất màu cùng bối cảnh (grade_jump)", "grade_jump"),
    ("chống răng cưa chữ & nét mảnh (edge_alias)", "edge_alias"),
    ("tương phản theme mùa (season_contrast)", "season_contrast"),
    ("mật độ trang trí mùa (season_clutter)", "season_clutter"),
)

# Ngược lại: cho phép kiểm tương thích nếu config/test cũ truyền tiền tố tiếng Việt
LEGACY_PREFIX_TO_ID = dict(LABEL_PREFIX_TO_ID)


def resolve_id(label, explicit_id=None):
    """Trả về id tiếng Anh cố định cho một kiểm QA."""
    if explicit_id:
        return str(explicit_id)
    s = str(label or "")
    for prefix, cid in LABEL_PREFIX_TO_ID:
        if s.startswith(prefix):
            return cid
    slug = re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
    return slug or "check"


def to_checks(items, level_fn):
    """Chuyển dict legacy {label: (val, ok)} hoặc list[Check] sang list[Check] đã gán severity theo id."""
    out = []
    if isinstance(items, dict):
        for label, pair in items.items():
            val, ok = pair
            cid = resolve_id(label)
            sev = level_fn(label, ok, check_id=cid)
            out.append(Check(id=cid, label_vi=label, severity=sev, value=str(val), ok=ok))
    else:
        for ch in items:
            if isinstance(ch, Check):
                sev = level_fn(ch.label_vi, ch.ok, check_id=ch.id)
                out.append(Check(
                    id=ch.id, label_vi=ch.label_vi, severity=sev, value=ch.value,
                    limit=ch.limit, detail=ch.detail, ok=ch.ok,
                ))
            else:
                label, val, ok = ch
                cid = resolve_id(label)
                sev = level_fn(label, ok, check_id=cid)
                out.append(Check(id=cid, label_vi=label, severity=sev, value=str(val), ok=ok))
    return out


def run_all(run_obj):
    """Chạy toàn bộ kiểm QA cho một phiên `Run`, ghi `qa/report.md`, `qa/report.html` và `work/qa.json`."""
    from .. import (boardqa, facts, ingest, lightcheck, mix, motiongate, policy, qa, qagate, retention, rights, seo,
                    textstyle, wordsync)

    cuts = qa.cut_strips(run_obj.rinfo["samples"], run_obj.p("qa", "cuts")) if getattr(run_obj, "rinfo", None) else []
    final = run_obj.p("out", "final.mp4")
    info, checks = qa.check_final(final)
    checks.update(qagate.spec_checks(final))
    loud = mix.measure(final) or {}
    checks.update(qagate.audio_checks(
        loud, mix.cfg()["master"]["lufs"],
        float((channel().get("qa") or {}).get("true_peak_max", -1.0)),
    ))
    ing = load_json(os.path.join(ingest.ingest_dir(run_obj.proj), "_ingest.json"), {})
    low = [f"{k} {v['src_size'][0]}x{v['src_size'][1]}" for k, v in ing.items()
           if isinstance(v, dict) and v.get("src_size") and min(v["src_size"]) < 720]
    if ing and not run_obj.dry:
        checks["nguồn Flow ≥ 720p (tải bản 1080p từ Flow)"] = (", ".join(low[:4]) or "đạt", not low or None)
    holds = qa.hold_spans(run_obj.csb, run_obj.tl)
    fz = qa.freeze_black(final, holds, textstyle.load_style(run_obj.sb["style_resolved"]).get("qa_black_pic_th"))
    checks["freeze ≥ 0.4s (ngoài hold)"] = (f"{len(fz['freezes_bad'])} đoạn", not fz["freezes_bad"])
    blacks = fz["blacks"]
    if run_obj.spine():
        blacks = [b for b in blacks if b[0] < info["duration"] - 0.25]
    checks["black frame"] = (f"{len(blacks)} đoạn", not blacks)

    mg = motiongate.measure(final)
    save_json(os.path.join(run_obj.work, "motion_gate.json"), mg)
    from .checks import minimal as mini_mod  # noqa: PLC0415
    is_mini = mini_mod.applies(run_obj.sb.get("style_resolved"))
    checks["chuyển động (không như slide)"] = motiongate.verdict(
        mg, calm=mini_mod.config().get("calm_motion") if is_mini else None)
    checks["độ sáng video (không tối như màn hình tắt)"] = motiongate.brightness_verdict(mg)

    ms_cfg = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
    bb_on = bool(run_obj.csb.get("body_bright") or ms_cfg.get("body_bright", False))
    lc = lightcheck.measure_video(
        final, style=run_obj.sb["style_resolved"], segments=run_obj.tl.get("segments") or [],
        black_min_override=0.0 if bb_on else None,
    )
    if lc:
        save_json(os.path.join(run_obj.work, "light_check.json"), lc)
        checks["ánh sáng & tách viền (lightcheck)"] = lightcheck.verdict(lc)
        ff_chk = lightcheck.frame_fill_check(lc)
        checks[ff_chk.label_vi] = (ff_chk.value, ff_chk.ok)
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
        vfa_on = bool(run_obj.csb.get("visual_fix_a") or ms.get("visual_fix_a", False))
        hm = lc.get("hook_metrics") or {}
        if (run_obj.csb.get("story_film") or ms.get("story_film")) and hm.get("sid"):
            ec = lightcheck.subject_edge_clip(run_obj.work, hm["sid"])     # hộp bao thật của engine, không phải Otsu
            if ec is not None:
                hm.update(edge_clip=ec, edge_clip_source="subject_boxes")
        hff_chk = lightcheck.hook_frame_fill_check(lc, csb=run_obj.csb, blocking=vfa_on)
        checks[hff_chk.label_vi] = (hff_chk.value, hff_chk.ok)
    cons = lightcheck.measure_shot_consistency(final, run_obj.tl.get("segments") or [])
    if cons:
        save_json(os.path.join(run_obj.work, "shot_consistency.json"), cons)
        checks["đồng nhất ánh sáng/màu giữa các shot"] = lightcheck.consistency_verdict(cons)

    ws_qa = wordsync.measure_vo_accuracy(run_obj.vo)
    if ws_qa:
        save_json(os.path.join(run_obj.work, "word_sync_qa.json"), ws_qa)
        checks["độ lệch mốc từ (wordsync)"] = wordsync.verdict(ws_qa)

    bq = None
    if run_obj.spine() and getattr(run_obj, "board", None):
        vf = boardqa.VideoFrames(final, boardqa.frames_needed(run_obj.board),
                                 run_obj.board["width"], run_obj.board["height"])
        bq = boardqa.run(run_obj.board, vf, run_obj.p("qa", "board"))
        save_json(os.path.join(run_obj.work, "board_qa.json"), bq)
        checks.update(boardqa.summary_checks(bq))

    qa.qa_sheet(final, run_obj.p("qa", "qa_sheet.jpg"))
    ocr_rep = qa.ocr_report(getattr(run_obj, "render_events", []), run_obj.proj, run_obj.code_jobs,
                            getattr(run_obj, "code_texts", {}), run_obj.p("qa", "text_fx"))
    if ocr_rep["total"]:
        g_ok = sum(r["glyph_ok"] for r in ocr_rep["rows"])
        checks["chữ đúng chính tả (chuỗi code + đủ glyph)"] = (f"{g_ok}/{ocr_rep['total']}", g_ok == ocr_rep["total"])
        if ocr_rep["available"]:
            checks["OCR đọc được (≥ 80% chữ, mỗi chữ giống ≥ 70%)"] = (
                f"{ocr_rep['ok']}/{ocr_rep['total']}", ocr_rep["ok"] >= 0.8 * ocr_rep["total"])
    checks.update(qa.studio_checks(run_obj.csb, ocr_rep, captions_on=bool(run_obj.csb.get("_captions_on", True))))

    run_obj.rights_report, rrows = rights.write_project(run_obj.proj, run_obj.csb, run_obj.dry)
    checks.update(rrows)

    f_iss = facts.lint(run_obj.csb, run_obj.proj)
    save_text(run_obj.p("qa", "facts.md"), facts.report_md(run_obj.csb, f_iss))
    f_warn = [i for i in f_iss if i["level"] in ("warn", "error")]
    checks["sổ dữ kiện (số liệu có claim + nguồn)"] = (f"{len(f_warn)} vấn đề — qa/facts.md" if f_warn else "đạt",
                                                      not f_warn)
    aud, _prm = seo.brand_hits(run_obj.csb)
    checks["nền tảng — metadata không chứa tên kênh khác"] = ("; ".join(f"{w}: {n}" for w, n in aud[:3]) or "đạt",
                                                             not aud)
    sc, _ = seo.score(run_obj.csb)
    checks["SEO Shorts (từ khoá/tiêu đề/mô tả/hashtag)"] = (f"{sc}/100 — xem out/publish.md", sc >= 70)

    p_rows, p_iss = policy.checks(run_obj.csb, run_obj.slug)
    save_text(run_obj.p("qa", "policy.md"), policy.report_md(run_obj.csb, p_iss, run_obj.slug))
    checks.update(p_rows)

    checks.update(retention.checks(run_obj.csb, run_obj.slug, info["duration"]))
    checks["hook ↔ bìa có hình (không phải nền trống)"] = retention.cover_image_check(
        run_obj.csb, getattr(run_obj, "thumbs", []))
    from .checks.question_arc import check_question_arc  # noqa: PLC0415
    qa_arc = check_question_arc(run_obj.csb, vo=run_obj.vo, tl=run_obj.tl)
    checks[qa_arc.label_vi] = (qa_arc.value, qa_arc.ok)
    from .checks.visual_craft import (  # noqa: PLC0415
        check_card_share,
        check_cast_match,
        check_hybrid_grammar,
        check_inside_missing,
        check_place_missing,
    )
    pm_chk = check_place_missing(run_obj.csb)
    checks[pm_chk.label_vi] = (pm_chk.value, pm_chk.ok)
    cs_chk = check_card_share(run_obj.csb, tl=run_obj.tl)
    checks[cs_chk.label_vi] = (cs_chk.value, cs_chk.ok)
    hg_chk = check_hybrid_grammar(run_obj.csb)
    checks[hg_chk.label_vi] = (hg_chk.value, hg_chk.ok)
    cm_chk = check_cast_match(run_obj.csb)
    checks[cm_chk.label_vi] = (cm_chk.value, cm_chk.ok)
    im_chk = check_inside_missing(run_obj.csb)
    checks[im_chk.label_vi] = (im_chk.value, im_chk.ok)
    from .checks.verb_motion import check_verb_motion  # noqa: PLC0415
    vm_chk = check_verb_motion(run_obj.csb)
    checks[vm_chk.label_vi] = (vm_chk.value, vm_chk.ok)
    from ..plan import manifest as manifest_mod  # noqa: PLC0415
    man_data = manifest_mod.load_manifest(run_obj.proj) or run_obj.csb.get("manifest")
    if man_data or run_obj.csb.get("manifest_build") or ms_cfg.get("scene_manifest"):
        from .checks.manifest_qa import run_all_manifest_checks  # noqa: PLC0415
        for mchk in run_all_manifest_checks(run_obj.csb, man_data):
            checks[mchk.label_vi] = (mchk.value, mchk.ok)
    if run_obj.csb.get("title_spoken") or ms_cfg.get("title_spoken"):
        from .checks.title_spoken import check_title_spoken  # noqa: PLC0415
        ts_chk = check_title_spoken(run_obj.csb, vo=run_obj.vo)
        checks[ts_chk.label_vi] = (ts_chk.value, ts_chk.ok)
    if (run_obj.csb.get("clue_arc") or ms_cfg.get("clue_arc")
            or isinstance(((run_obj.csb.get("question_arc") or {}).get("clue")), dict)):
        from .checks.question_arc import check_question_clue  # noqa: PLC0415
        cl_chk = check_question_clue(run_obj.csb)
        checks[cl_chk.label_vi] = (cl_chk.value, cl_chk.ok)
    if run_obj.csb.get("static_share_gate") or ms_cfg.get("static_share_gate"):
        from .checks.static_share import check_static_share  # noqa: PLC0415
        ss_chk = check_static_share(final)
        checks[ss_chk.label_vi] = (ss_chk.value, ss_chk.ok)
    if run_obj.csb.get("motion_director") or ms_cfg.get("motion_director"):
        from ..plan.action_lexicon import check_clip_fallback  # noqa: PLC0415
        from ..plan.beat_director import check_beat_coverage, check_dead_air_visual  # noqa: PLC0415
        from ..plan.transitions import check_cut_jump  # noqa: PLC0415
        cf_chk = check_clip_fallback(run_obj.csb)
        checks[cf_chk.label_vi] = (cf_chk.value, cf_chk.ok)
        bc_chk = check_beat_coverage(run_obj.csb)
        checks[bc_chk.label_vi] = (bc_chk.value, bc_chk.ok)
        da_chk = check_dead_air_visual(final)
        checks[da_chk.label_vi] = (da_chk.value, da_chk.ok)
        cj_chk = check_cut_jump(run_obj.csb)
        checks[cj_chk.label_vi] = (cj_chk.value, cj_chk.ok)
    if any(run_obj.csb.get(k) or ms_cfg.get(k) for k in ("film_pacing", "film_look")):
        from ..plan.film_pacing import check_effect_missing  # noqa: PLC0415
        em_chk = check_effect_missing(run_obj.csb)
        checks[em_chk.label_vi] = (em_chk.value, em_chk.ok)
    if run_obj.csb.get("pathtrace") or ms_cfg.get("pathtrace"):
        from .checks.pathtrace import check_pathtrace_fallback  # noqa: PLC0415
        pt_chk = check_pathtrace_fallback(getattr(run_obj, "code_stats", None) or load_json(
            os.path.join(run_obj.work, "code_stats.json"), {}))
        checks[pt_chk.label_vi] = (pt_chk.value, pt_chk.ok)
    from .checks import shot_match as sm_mod  # noqa: PLC0415
    if sm_mod.enabled(run_obj.csb, ms_cfg):
        sm_frames = sm_mod.frames_from_video(final, run_obj.tl.get("segments") or [], run_obj.p("qa", "shot_match"),
                                             fps=run_obj.tl.get("fps", 30))
        sm_chk = sm_mod.check_shot_match(run_obj.csb, sm_frames, man_data, work_dir=run_obj.work)
        checks[sm_chk.label_vi] = (sm_chk.value, sm_chk.ok)
    from .checks import graphic_risk as gr_mod  # noqa: PLC0415
    if gr_mod.enabled(run_obj.csb, ms_cfg):
        gr_samples, gr_f0 = gr_mod.sample_video(final, run_obj.p("qa", "graphic_risk"))
        gr_chk = gr_mod.check_graphic_risk(run_obj.csb, gr_samples, gr_f0,
                                           gr_mod.cover_paths(run_obj.proj, getattr(run_obj, "thumbs", [])))
        checks[gr_chk.label_vi] = (gr_chk.value, gr_chk.ok)
    from .checks import jitter as jit_mod  # noqa: PLC0415
    from ..plan import story_film as sf_mod  # noqa: PLC0415
    sf_on = sf_mod.enabled(run_obj.csb, ms_cfg)
    if sf_on or run_obj.csb.get("jitter_gate"):
        jt_chk, _jm = jit_mod.run(final, jit_mod.with_spine_frames(run_obj.tl.get("segments") or [], run_obj.work),
                                  work_dir=run_obj.work, blocking=sf_on)
        checks[jt_chk.label_vi] = (jt_chk.value, jt_chk.ok)
    if sf_on:
        cs = load_json(os.path.join(run_obj.work, "caption_subject.json"), None)
        if cs is None:
            checks["phụ đề né vật chính (caption_over_subject)"] = (
                "không có hộp bao vật chính (engine chưa ghi subject_boxes)", None)
        else:
            share = float(cs.get("over_subject_share") or 0.0)
            checks["phụ đề né vật chính (caption_over_subject)"] = (
                f"đè vật {share * 100:.1f}% thời lượng phụ đề · dải trên {cs.get('top_band_sec', 0)} s", share <= 0.04)
    from ..render import shotstore  # noqa: PLC0415
    held = sorted(shotstore.pins(run_obj.work))
    if held:                                                   # U3 --keep-others: nhắc cho tới khi được làm lại
        checks["ghim bản dựng bằng mã cũ (pinned_old_code)"] = (
            f"{', '.join(held)} — làm lại: studio.py redo {run_obj.slug} {' '.join(held)}", None)
    if getattr(run_obj, "is_loop_frame_outro", lambda: False)():
        from .checks.loop import check_loop_match  # noqa: PLC0415
        lp_chk = check_loop_match(final, loop_enabled=True)
        checks[lp_chk.label_vi] = (lp_chk.value, lp_chk.ok)

    def _mid_frame_map(fmap):
        """Chuẩn hoá {sid: path | [p0, p1, p2]} → {sid: mid_path} hợp lệ trên đĩa."""
        out_m = {}
        for sid, val in (fmap or {}).items():
            cand = val[len(val) // 2] if isinstance(val, (list, tuple)) and val else val
            if isinstance(cand, (str, os.PathLike)) and os.path.isfile(cand):
                out_m[sid] = str(cand)
        return out_m

    _shared_mid_frames = None

    def _get_mid_frames(subdir):
        nonlocal _shared_mid_frames
        if _shared_mid_frames is None:
            raw = sm_mod.frames_from_video(
                final, run_obj.tl.get("segments") or [], run_obj.p("qa", subdir),
                fps=run_obj.tl.get("fps", 30),
            )
            _shared_mid_frames = _mid_frame_map(raw)
        return _shared_mid_frames

    # PHẦN H (cờ art_direction): chấm bố cục H1, color script H2, trục 180° & dẫn mắt H3, lệch phong cách H7
    from ..plan import art_direction as ad_mod  # noqa: PLC0415
    if ad_mod.enabled(run_obj.csb, ms_cfg):
        from ..plan import color_rules, color_script as cs_mod, transitions as tr_mod  # noqa: PLC0415
        from .checks import composition as comp_mod, style_drift as sd_mod  # noqa: PLC0415
        ax_chk = tr_mod.check_axis_180(run_obj.csb)
        el_chk = tr_mod.check_eyeline_lead(run_obj.csb)
        checks[ax_chk.label_vi] = (ax_chk.value, ax_chk.ok)
        checks[el_chk.label_vi] = (el_chk.value, el_chk.ok)
        ad_frames = _get_mid_frames("art_direction")
        frame_items = [
            {"shot_id": sid, "img": path, "is_hook": (i == 0 or sid == "C01")}
            for i, (sid, path) in enumerate(ad_frames.items())
        ]
        if frame_items:
            comp_chks, comp_reps = comp_mod.check_composition_frames(frame_items)
            save_json(os.path.join(run_obj.work, "composition.json"), comp_reps)
            for cc in comp_chks:
                checks[cc.label_vi] = (cc.value, cc.ok)
            cplan = run_obj.csb.get("color_script") or cs_mod.plan_color_script(run_obj.csb, apply_to_shots=False)
            cs_mod.render_color_script_strip(
                cplan, run_obj.p("qa", "color_script.jpg"), rendered_frames=ad_frames,
            )
            if not color_rules.applies(run_obj.csb):         # M5: look tối giản cố định màu, mạch màu chỉ chỉnh quầng
                csd_chk = cs_mod.check_color_script_drift(cplan, ad_frames)
                checks[csd_chk.label_vi] = (csd_chk.value, csd_chk.ok)
            sd_chk = sd_mod.check_style_drift(
                [x["img"] for x in frame_items[:4]],
                look=run_obj.sb.get("style_resolved"),
            )
            checks[sd_chk.label_vi] = (sd_chk.value, sd_chk.ok)

    # PHẦN T8 (cờ detail_set): mảng đen trống, mật độ nền, tách nhân vật, nét mực set, shadow dìm đen, floating_actor
    from ..plan import diegetic as dieg_mod  # noqa: PLC0415
    if dieg_mod.enabled(run_obj.csb, ms_cfg):
        from .checks import detail as det_mod  # noqa: PLC0415
        det_frames = _get_mid_frames("detail_set")
        det_paths = list(det_frames.values())
        det_mode = "detail_bright" if "bright" in str(run_obj.sb.get("style_resolved") or "") else "detail_dark"
        det_chks, det_metrics = det_mod.check_detail_frames(det_paths, csb=run_obj.csb, mode=det_mode)
        save_json(os.path.join(run_obj.work, "detail_metrics.json"), det_metrics)
        for dc in det_chks:
            checks[dc.label_vi] = (dc.value, dc.ok)

    # PHẦN M7 (look minimal-studio): ít màu, nền ít nét, khoảng trống, quầng, tách nền, nhãn không đè vật chính
    if is_mini:
        m_frames = _get_mid_frames("minimal")
        s_boxes, l_boxes = mini_mod.boxes_from_meta(run_obj.work, list(m_frames))
        m_chks, m_rows = mini_mod.check_frames(m_frames, csb=run_obj.csb, subject_boxes=s_boxes, label_boxes=l_boxes,
                                             work_dir=run_obj.work)
        save_json(os.path.join(run_obj.work, "minimal_metrics.json"), m_rows)
        for mc in m_chks:
            checks[mc.label_vi] = (mc.value, mc.ok)

    # PHẦN Z3/Z4 (cờ unified_grade / supersample_text): đồng nhất màu grade_jump & chống răng cưa edge_alias
    from ..render import grade_lut as gl_mod, supersample as ss_mod  # noqa: PLC0415
    if gl_mod.enabled(run_obj.csb, ms_cfg) or ss_mod.enabled(run_obj.csb, ms_cfg):
        z_frames = _get_mid_frames("studio_polish")
        if gl_mod.enabled(run_obj.csb, ms_cfg):
            gj = gl_mod.check_grade_jump(z_frames, csb=run_obj.csb)
            checks[gj.label_vi] = (gj.value, gj.ok)
        if ss_mod.enabled(run_obj.csb, ms_cfg):
            z_paths = list(z_frames.values())
            ea = ss_mod.check_edge_alias(z_paths[:4])
            checks[ea.label_vi] = (ea.value, ea.ok)

    # PHẦN S2 (cờ seasonal_theme): tương phản theme mùa & giới hạn mật độ trang trí mùa
    from ..plan import season as season_mod  # noqa: PLC0415
    if season_mod.enabled(run_obj.csb, ms_cfg):
        s_obj = season_mod.resolve_season(sb=run_obj.csb)
        sc = season_mod.check_season_contrast(s_obj)
        sl = season_mod.check_season_clutter(run_obj.csb)
        checks[sc.label_vi] = (sc.value, sc.ok)
        checks[sl.label_vi] = (sl.value, sl.ok)

    check_objs = to_checks(checks, qagate.level)
    rows = [c.to_row() for c in check_objs]
    run_obj.gate = qagate.summary(rows)
    segs = [s for s in run_obj.tl["segments"] if s["sid"] != "OUTRO"]
    ctx = {
        "title": run_obj.csb.get("title") or run_obj.csb["topic"], "dry_run": run_obj.dry,
        "style": run_obj.sb["style_resolved"],
        "duration": info["duration"], "n_shots": len(segs),
        "outro_sec": sum(s["dur"] for s in run_obj.tl["segments"] if s["sid"] == "OUTRO"),
        "avg_shot": sum(s["dur"] for s in segs) / max(len(segs), 1),
        "kinds": getattr(run_obj, "rinfo", {}).get("kinds", {}), "auto_punches": run_obj.tl["auto_punches"],
        "loudness": (f"vào {run_obj.loud['input_lufs']} LUFS → gain tuyến tính {run_obj.loud['gain_db']} dB → "
                     f"{run_obj.loud['output_lufs']} LUFS, TP {run_obj.loud['output_tp']} dBTP")
        if getattr(run_obj, "loud", None) else "—",
        "checks": checks, "ingest": getattr(run_obj, "ingest_report", {}) or
        load_json(os.path.join(ingest.ingest_dir(run_obj.proj), "_ingest.json"), {}),
        "trims": run_obj.trims, "cuts": cuts, "gate": run_obj.gate, "rows": rows,
        "vo_notes": (run_obj.vo or {}).get("notes", ["Không có lời đọc."]),
        "vo_lines": [dict(ln, shot_ids=[run_obj.csb["shots"][i]["id"] for i in ln["shots"]])
                     for ln in (run_obj.vo or {}).get("lines", [])],
        "text_events": run_obj.text_report, "mix": run_obj.mix, "thumbs": getattr(run_obj, "thumbs", []),
        "notes": run_obj.notes, "issues": [i for i in run_obj.issues if i["level"] != "info"],
        "freeze": fz, "ocr": ocr_rep, "board_qa": bq, "board_stats": getattr(run_obj, "board_stats", None) or load_json(
            os.path.join(run_obj.work, "board_stats.json"), {}),
        "look": getattr(run_obj, "look_metrics", None) or load_json(
            os.path.join(run_obj.work, "look.json"), {}), "code_stats": run_obj.code_stats or load_json(
            os.path.join(run_obj.work, "code_stats.json"), {}),
    }
    qa.write_report(run_obj.p("qa", "report.md"), ctx)
    qa.write_html(run_obj.p("qa", "report.html"), ctx, run_obj.proj)
    save_json(os.path.join(run_obj.work, "qa.json"), {
        "checks": {k: [str(v[0]), v[1]] for k, v in checks.items()},
        "rows": rows, "verdict": run_obj.gate["verdict"], "gate": run_obj.gate,
        "cuts": cuts, "ok": run_obj.gate["verdict"] != "red", "freeze": fz, "ocr": ocr_rep,
    })
    word = {"green": "XANH", "yellow": "VÀNG", "red": "ĐỎ"}[run_obj.gate["verdict"]]
    if getattr(run_obj, "brief_output", False):
        bad_shots = sorted({m.group(0) for it in (run_obj.gate["red_items"] + run_obj.gate["yellow_items"])
                            for m in [re.search(r"\bC\d{2}\b", str(it))] if m})
        run_obj.log(
            f"[BRIEF] QA {word}: {run_obj.gate['red']} đỏ · {run_obj.gate['yellow']} vàng · "
            f"{run_obj.gate['green']} xanh"
            + (f" · shot lỗi: {','.join(bad_shots)}" if bad_shots else "")
            + f" · {os.path.relpath(run_obj.p('qa', 'report.html'), ROOT)}"
        )
    else:
        run_obj.head("qa", f"{word} · {run_obj.gate['red']} đỏ · {run_obj.gate['yellow']} vàng · "
                           f"{run_obj.gate['green']} xanh · "
                           f"{os.path.relpath(run_obj.p('qa', 'report.html'), ROOT)}")
    for it in run_obj.gate["red_items"]:
        run_obj.log("  ⛔ " + it)
    return run_obj.gate["verdict"]
