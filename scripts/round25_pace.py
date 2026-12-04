"""Vòng 25b — chủ kênh: "hơi nhanh, visual hơi khó hiểu, gấp quá". Lớp chỉnh nhịp áp lên hai take thí điểm.

Nguyên tắc (docs/VISUAL_BIBLE.md, nghiên cứu ở trang phác thảo): mỗi khoảnh khắc MỘT điều mới (tách lần lượt
thay vì hiện cùng
lúc — Mayer/segmenting, seductive details), chữ to hơn và ít dòng hơn, ít bóng Marey hơn, máy đi êm hơn (quét góc nhỏ, không
lao 150 m trong 2 giây), cắt trên chuyển động thay cho cú lao dài.
"""


def K(shot, u, **kw):
    return {"shot": shot, "u": u, **kw}


def _by_id(take):
    return {p.get("id"): p for p in take["props"]}


def calm_cat(take):
    P = _by_id(take)
    P["cat"]["marey"].update({"n": 4, "opacity": 0.35})
    # C03 — từng thứ một: "the cat" → thước tầng → dải + mèo ma → chữ của dải
    P["l_cat"]["keys"] = [K("C03", 0.02, visible=True, reveal=0), K("C03", 0.16, reveal=1), K("C03", 0.5, visible=False)]
    P["ruler"]["keys"] = [
        K("C03", 0.12, visible=True, reveal=0),
        K("C03", 0.42, reveal=1, ease="easeOut"),
        K("C04", 0.0, visible=False),
    ]
    P["band"]["keys"] = [K("C03", 0.45, visible=True), K("C04", 0.0, visible=False)]
    for i in range(6):
        P[f"gb{i}"]["keys"] = [K("C03", 0.5 + 0.04 * i, visible=True), K("C04", 0.0, visible=False)]
    P["l_band"]["lines"] = ["speed levels off?", ["studies disagree", "#aeb8d6"]]
    P["l_band"]["keys"] = [K("C03", 0.62, visible=True, reveal=0), K("C03", 0.85, reveal=1), K("C04", 0.0, visible=False)]
    P["l_hyp"]["lines"] = ["vets' idea", ["spread out, more drag", "amber"]]
    P["l_door"]["lines"] = [["treated → counted", "amber"]]
    P["l_ghost"]["lines"] = ["never reached a vet?"]
    cam = take["camera"]
    for k in cam:  # C04: quay vòng 40° thay vì 80°
        if k.get("shot") == "C04" and k.get("orbit"):
            k["orbit"]["az"] = -10 if k["u"] == 0.0 else 30
    for k in take["time"]:  # đứng hình nhẹ hơn để mắt kịp theo: 0.06 → 0.08
        if k.get("shot") == "C04":
            k["rate"] = 0.08
    return take


def calm_rain(take):
    P = _by_id(take)
    X, Z = 4.3, 4.6
    # C01: không lao 150 m — bay lên tới ~1 km (40 m) theo thước rồi cắt lên chân mây ở C02
    cam = [k for k in take["camera"] if not (k.get("shot") == "C01" and k["u"] == 1.0)]
    cam.append(K("C01", 1.0, pos=[X + 0.7, 42, Z + 3.5], look=[X, 54, Z - 1], fov=50, ease="smooth"))
    # C07: vỡ → cắt về bàn tay (đẩy vào chậm), bỏ cú lao 60 m
    cam = [k for k in cam if not (k.get("shot") == "C07" and k["u"] in (0.6, 0.85, 1.0))]
    cam += [
        K("C07", 0.62, pos=[X + 0.95, 1.65, Z + 1.7], look=[X, 1.75, Z - 0.1], fov=44),
        K("C07", 1.0, pos=[X + 0.55, 1.4, Z + 0.95], look=[X, 1.85, Z - 0.1], fov=42, ease="smooth"),
    ]
    take["camera"] = sorted(
        cam, key=lambda k: (["C01", "C02", "C03", "C04", "C05", "C06", "C07"].index(k.get("shot", "C01")), k["u"])
    )
    take["time"] = [k for k in take["time"] if not (k.get("shot") == "C07" and k["u"] in (0.5, 0.6))] + [
        K("C07", 0.6, rate=1.0)
    ]
    # C02: chữ ít dòng; ít bóng Marey
    P["lB"]["lines"] = ["air OFF", ["0 mph", "#ff8a7e"]]
    P["B"]["marey"].update({"n": 4})
    # C04: chỉ hai giọt — to nhất và mưa phùn — to hơn, máy gần hơn
    take["props"] = [p for p in take["props"] if p.get("id") not in ("S1", "S2")]
    P["S0"]["at"][0] = X - 0.45
    P["S3"]["at"][0] = X + 0.45
    P["S3"]["r"] = 0.03
    P["lS0"]["lines"] = ["big drop", ["0 mph", "amber"]]
    for k in take["camera"]:
        if k.get("shot") == "C04":
            k["pos"][2] = Z + 6.0
    P["lBag"]["lines"] = ["past 4.5 mm", ["it inflates", "amber"]]
    return take
