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
    ("định dạng tệp", "file_spec"),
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
    ("ghim bản dựng", "pinned_old_code"),
    ("nguồn Flow", "flow_source_res"),
    ("tốc độ đọc phụ đề", "caption_cps"),
    ("phụ đề đè vật chính", "caption_overlap"),
    ("tỉ lệ âm thanh thư viện", "audio_library_share"),
    ("khớp vòng lặp", "loop_match"),
    ("khung trống (empty_frame)", "empty_frame"),
    ("hành động khớp động từ", "verb_motion"),
    ("câu đầu = câu hỏi tiêu đề", "title_spoken"),
    ("tỉ lệ khung đứng yên", "static_share"),
    ("phủ sự kiện theo câu", "beat_coverage"),
    ("hình khớp lời từng shot (shot_match)", "shot_match"),
    ("rủi ro hình đồ hoạ / y khoa (graphic_risk)", "graphic_risk"),
    ("độ giựt hình (jitter)", "jitter"),
    ("tiêu đề chương không đè hình (title_over_subject)", "title_over_subject"),
    ("nhãn không đè vật chính (label_over_subject)", "label_over_subject"),
    ("phụ đề né vật chính (caption_over_subject)", "caption_over_subject"),
    ("mảng đen trống không chi tiết (empty_void)", "empty_void"),
    ("mật độ chi tiết nền set (flat_set)", "flat_set"),
    ("tách sáng & màu nhân vật khỏi nền (actor_separation)", "actor_separation"),
    ("nét mực trên bề mặt set (set_ink)", "set_ink"),
    ("shadow dìm đen (crushed_blacks)", "crushed_blacks"),
    ("nhân vật bám set & bóng tiếp xúc (floating_actor)", "floating_actor"),
    ("phát âm chuẩn thuật ngữ (pronunciation)", "pronunciation"),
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
    from .. import (facts, ingest, lightcheck, mix, motiongate, policy, qa, qagate, retention, rights, seo,
                    textstyle)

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
        ms = load_json(os.path.join(ROOT, "brand", "motion_system.json"), {}) or {}
        vfa_on = bool(run_obj.csb.get("visual_fix_a") or ms.get("visual_fix_a", False))
        hm = lc.get("hook_metrics") or {}
        if (run_obj.csb.get("story_film") or ms.get("story_film")) and hm.get("sid"):
            ec = lightcheck.subject_edge_clip(run_obj.work, hm["sid"])     # hộp bao thật của engine, không phải Otsu
            if ec is not None:
                hm.update(edge_clip=ec, edge_clip_source="subject_boxes")
        hff_chk = lightcheck.hook_frame_fill_check(lc, csb=run_obj.csb, blocking=vfa_on)
        checks[hff_chk.label_vi] = (hff_chk.value, hff_chk.ok)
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
    from ..plan import manifest as manifest_mod  # noqa: PLC0415
    man_data = manifest_mod.load_manifest(run_obj.proj) or run_obj.csb.get("manifest")
    if run_obj.csb.get("title_spoken") or ms_cfg.get("title_spoken"):
        from .checks.title_spoken import check_title_spoken  # noqa: PLC0415
        ts_chk = check_title_spoken(run_obj.csb, vo=run_obj.vo)
        checks[ts_chk.label_vi] = (ts_chk.value, ts_chk.ok)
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
    from .checks.empty import check_empty_frames  # noqa: PLC0415
    em_chk = check_empty_frames(final)
    checks[em_chk.label_vi] = (em_chk.value, em_chk.ok)
    if any(getattr(run_obj, k, lambda: False)() for k in ("is_loop_frame_outro", "is_loop_outro")):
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

    # PHẦN M7 (look minimal-studio): ít màu, nền ít nét, khoảng trống, quầng, tách nền, nhãn không đè vật chính
    if is_mini:
        m_frames = _get_mid_frames("minimal")
        s_boxes, l_boxes = mini_mod.boxes_from_meta(run_obj.work, list(m_frames))
        m_chks, m_rows = mini_mod.check_frames(m_frames, csb=run_obj.csb, subject_boxes=s_boxes, label_boxes=l_boxes,
                                             work_dir=run_obj.work)
        save_json(os.path.join(run_obj.work, "minimal_metrics.json"), m_rows)
        for mc in m_chks:
            checks[mc.label_vi] = (mc.value, mc.ok)

    # PHẦN S2 (cờ seasonal_theme): tương phản theme mùa & giới hạn mật độ trang trí mùa
    from ..plan import season as season_mod  # noqa: PLC0415
    if season_mod.enabled(run_obj.csb, ms_cfg):
        s_obj = season_mod.resolve_season(sb=run_obj.csb)
        sc = season_mod.check_season_contrast(s_obj)
        sl = season_mod.check_season_clutter(run_obj.csb)
        checks[sc.label_vi] = (sc.value, sc.ok)
        checks[sl.label_vi] = (sl.value, sl.ok)

    checks = qagate.fold(checks, resolve_id)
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
        "freeze": fz, "ocr": ocr_rep,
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
