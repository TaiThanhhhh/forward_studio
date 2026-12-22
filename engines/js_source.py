"""Đọc mã JS của engine khi một file đã tách thành nhiều phần (PHẦN F2).

Quy ước: `props.js` là cửa vào, các phần nằm trong thư mục cùng tên `props/*.js`. Nơi nào dò từ vựng bằng cách đọc mã
nguồn (loài, set, prop, bố cục) phải đọc cả cửa vào lẫn các phần.
"""

import os

ENGINES_DIR = os.path.dirname(os.path.abspath(__file__))
THREE_DIR = os.path.join(ENGINES_DIR, "three")


def js_files(*parts):
    """[cửa vào, các phần…] của một module engine, vd js_files("three", "scenes", "stage.js")."""
    entry = os.path.join(ENGINES_DIR, *parts)
    sub = os.path.splitext(entry)[0]
    more = sorted(f for f in os.listdir(sub) if f.endswith(".js")) if os.path.isdir(sub) else []
    return [entry, *(os.path.join(sub, f) for f in more)]


def js_source(*parts):
    """Toàn bộ mã của module: cửa vào trước, rồi các phần theo tên."""
    out = []
    for p in js_files(*parts):
        with open(p, encoding="utf-8") as fh:
            out.append(fh.read())
    return "\n".join(out)
