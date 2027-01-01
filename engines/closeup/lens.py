"""Hạt bụi, tàn lửa bay sát ống kính: máy quay thật lấy nét xa thì chúng nở thành đĩa trắng, cục vàng dán trên mặt người. Bỏ các hạt đó."""
import numpy as np

LIMIT = 13.0                                                                                  # đường kính lớn nhất trên khung cao 1920 (điểm ảnh)


def blur_px(d, lens, stop, focus, r):
    """Đường kính một hạt bán kính r (m) ở cách máy d (m): vết nhoè mất nét + kích thước thật."""
    f = lens / 1000
    d = np.maximum(d, 1e-3)
    return (f / stop * f * np.abs(d - focus) / (d * max(focus - f, 1e-3)) + 2 * r * f / d) / 0.036 * 1920


def _track(ob, path, n, frames):
    """Giá trị đã đặt khoá của một thuộc tính, không phải chuyển khung cả cảnh."""
    base = np.atleast_1d(np.array(getattr(ob, path) if "." not in path else ob.path_resolve(path), float))
    out = np.repeat(base[None], len(frames), 0)
    act = ob.animation_data and ob.animation_data.action
    for fc in act.fcurves if act else ():
        if fc.data_path == path and fc.array_index < n:
            out[:, fc.array_index] = [fc.evaluate(f) for f in frames]
    return out


def clear(cam, frames, grains):
    """Xẹp mọi hạt (6 đỉnh một hạt) nở quá LIMIT ở bất kỳ khung nào của góc máy này. Trả về số hạt đã bỏ."""
    at, gone = _track(cam, "location", 3, frames), 0
    lens, focus, stop = (_track(cam.data, p, 1, frames)[:, 0] for p in ("lens", "dof.focus_distance", "dof.aperture_fstop"))
    for ob in grains:
        co = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", co)
        co = co.reshape(-1, 6, 3)
        mid, r = co.mean(1), np.abs(co[:, 0] - co[:, 1]).max(1) / 2
        way, bad = _track(ob, "location", 3, frames), np.zeros(len(mid), bool)
        for i in range(len(frames)):
            d = np.linalg.norm(mid + way[i] - at[i], axis=1)
            bad |= (d < focus[i]) & (blur_px(d, lens[i], stop[i], focus[i], r) > LIMIT)         # nhoè phía sau chủ thể thì giữ: đó là nền
        bad &= r > 0
        if bad.any():
            co[bad] = mid[bad][:, None]
            ob.data.vertices.foreach_set("co", co.ravel())
            ob.data.update()
            gone += int(bad.sum())
    return gone
