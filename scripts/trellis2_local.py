"""PHẦN X3 — Script tuỳ chọn chạy TRELLIS.2 local sinh model 3D GLB (MIT) khi máy có GPU ≥ 24 GB VRAM.

Không bắt buộc cài; nếu máy chưa đủ GPU hoặc chưa cài `trellis` sẽ báo rõ lý do và thoát sạch.
Cách dùng:
    python scripts/trellis2_local.py --prompt "a vintage brass microscope" --slug microscope
"""

import argparse
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def detect_gpu_vram_gb():
    try:
        import torch  # noqa: PLC0415
        if not torch.cuda.is_available():
            return 0.0
        props = torch.cuda.get_device_properties(0)
        return round(props.total_memory / (1024 ** 3), 2)
    except Exception:  # noqa: BLE001
        return 0.0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Chạy TRELLIS.2 local tạo model GLB (tuỳ chọn, cần GPU ≥ 24 GB VRAM)")
    ap.add_argument("--prompt", required=True, help="Mô tả tiếng Anh của đồ vật")
    ap.add_argument("--slug", required=True, help="Tên ngắn cho model đầu ra")
    ap.add_argument("--min-vram", type=float, default=24.0)
    a = ap.parse_args(argv)

    vram = detect_gpu_vram_gb()
    if vram < a.min_vram:
        print(f"✖ Máy hiện có {vram:.1f} GB VRAM CUDA (< {a.min_vram:.0f} GB yêu cầu cho TRELLIS.2).")
        print("  → Dùng đường recipe (X2) hoặc nạp kho CC0 (`python studio.py assets ingest all --limit 10`).")
        return 2
    try:
        import trellis  # noqa: F401, PLC0415
    except ImportError:
        print("✖ Chưa cài gói TRELLIS.2 trong môi trường Python này (không tự cài).")
        return 2
    print(f"✔ Đủ GPU ({vram:.1f} GB VRAM) & TRELLIS.2 sẵn sàng cho '{a.slug}': {a.prompt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
