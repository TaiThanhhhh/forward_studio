"""Vật làm chỗ nối của phim `ears`: cụm mây, mảng niêm mạc ướt, sữa. Hai phía của một chỗ nối gọi cùng một hàm."""
import joins
import props as Q
import rig as R

HER_SKIN, MAN_SKIN = "#cf9470", "#d3a083"
SPEED = 0.20                                                                       # cm mỗi khung: tốc độ máy lúc đi qua cửa ống tai


def _cloud_mat():
    return Q.mat("join_cloud", lambda n: R.solid(n, (0.90, 0.92, 0.95), rough=1.0, glow=0.55, noise=0.6, scale=28))


def _sized(S, ob):
    """Khoảng cách của joins tính bằng mét (6 cm trước kính); trong tai 1 đơn vị = 1 cm vẫn để vậy: vật vẫn nằm sát kính hơn mọi mô."""
    return ob


def cloud(S, shot, edge):
    """Mây trắng dồn kín khung từ dưới lên."""
    m = _cloud_mat()
    joins.gust(S, shot, edge, m, n=260, seed=21, span=11, size=(0.003, 0.012), way=(-1, 0))
    return joins.sweep(S, _sized(S, joins.sheet(f"join_cloud_{shot}{edge}", m, wide=0.085, high=0.075, rough=0.016, seed=6, edge=0.020)), shot, edge, far=0.050, path=(0.150, 0.0), spin=0.12)


def flesh_sheet(S, shot, edge):
    """Mảng niêm mạc ướt (vòm miệng) lướt sát ống kính khi máy lùi ra miệng."""
    m = Q.mat("join_mucosa", lambda n: R.flesh(n, (0.44, 0.10, 0.09), (0.82, 0.36, 0.30), scale=60, bump=0.35, dist=0.0015, wet=0.9, rough=0.22, sss_scale=0.004))
    return joins.sweep(S, joins.sheet(f"join_mucosa_{shot}{edge}", m, wide=0.070, high=0.066, rough=0.010, seed=4, edge=0.012), shot, edge, far=0.050, path=(0.0, 0.0), spin=0.05, way=(0, 1), span=9)


def milk(S, shot, edge):
    """Sữa trắng phủ kính rồi trôi xuống."""
    m = Q.mat("join_milk", lambda n: R.solid(n, (0.88, 0.85, 0.78), rough=0.18, coat=0.9, glow=0.25, noise=0.15, scale=40))
    return joins.sweep(S, joins.sheet(f"join_milk_{shot}{edge}", m, wide=0.070, high=0.066, rough=0.006, seed=9, edge=0.014), shot, edge, far=0.048, path=(0.0, 0.0), spin=0.04, way=(0, -1), span=10)


def lamp(S, shot, edge):
    """Tấm đèn báo sáng vàng ấm quét sát kính: đèn thắt dây trên máy bay, rồi đèn bảng ở sảnh đến."""
    m = Q.mat("join_lamp", lambda n: R.solid(n, (1.0, 0.74, 0.40), rough=0.4, glow=2.2, noise=0.25, scale=30))
    return joins.sweep(S, joins.sheet(f"join_lamp_{shot}{edge}", m, wide=0.085, high=0.075, rough=0.002, seed=2, edge=0.002), shot, edge, far=0.055, path=(0.150, 0.0), spin=0.0)
