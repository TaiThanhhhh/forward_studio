"""PHẦN E1 — Luật chọn `segment_look` ("film_day" | "night_stage") theo từng đoạn kịch bản."""


def assign_segment_looks(sb):
    """Mặc định khi cờ `film_look` bật:
      - Cảnh đời thường mở đầu (hook/setup ngoài cơ thể) & cảnh hậu quả (consequence) → `film_day` (lens 50–85mm, f/2.4)
      - Cảnh giải thích, cơ chế, bên trong cơ thể, đếm, kết A/B (`fork`) → `night_stage`
      - Chuyển giữa hai look bằng `zoom_through` (đi vào night_stage) hoặc match `cut` (trở ra film_day).
    """
    if not isinstance(sb, dict):
        return sb
    shots = [s for s in (sb.get("shots") or []) if isinstance(s, dict)]
    prev_look = None
    for i, sh in enumerate(shots):
        beat = str(sh.get("beat") or "").lower()
        code = sh.get("code") or {}
        scene = str(code.get("scene") or "").lower()
        params = code.setdefault("params", {}) if isinstance(code, dict) else {}
        is_inside = bool(
            params.get("inside_view")
            or params.get("cutaway")
            or str(params.get("shell") or "").lower() == "inside_body"
            or any(isinstance(pr, dict) and pr.get("type") == "body" for pr in (params.get("props") or []))
        )
        explicit = sh.get("segment_look") or params.get("segment_look")
        if explicit in ("film_day", "night_stage"):
            look = explicit
        elif scene in ("fork", "counter", "graph", "dossier", "xray_cutaway") or is_inside:
            look = "night_stage"
        elif beat in ("hook", "setup", "consequence") or (i == 0 and not is_inside):
            look = "film_day"
        else:
            look = "night_stage"

        sh["segment_look"] = look
        if isinstance(params, dict):
            params["segment_look"] = look
            if look == "film_day":
                cam = params.get("camera")
                if isinstance(cam, dict):
                    cam.setdefault("lens", 65)
                    cam.setdefault("aperture", 2.4)

        if prev_look and prev_look != look:
            # Đổi look giữa hai đoạn: vào night_stage bằng zoom_through; trở ra film_day bằng (match) cut.
            # Chạy SAU luật D7 nên chỉ nâng "cut" trơn (không phải match cut gọi lại) lên zoom_through.
            cur = sh.get("transition_in")
            if look == "night_stage" and cur in (None, "", "cut") and not sh.get("match_cut_of"):
                sh["transition_in"] = "zoom_through"
            elif not cur:
                sh["transition_in"] = "cut"
        prev_look = look
    return sb
