"""Đọc mã JS của engine khi một file đã tách thành nhiều phần (PHẦN F2).

Quy ước: `props.js` là cửa vào, các phần nằm trong thư mục cùng tên `props/*.js`. Nơi nào dò từ vựng bằng cách đọc mã
nguồn (loài, set, prop, bố cục) phải đọc cả cửa vào lẫn các phần.
"""

import os
import re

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


# ------------------------------------------------------------------------------------------- PHẦN U1: đồ thị import
ROOT = os.path.dirname(ENGINES_DIR)
_COMMENT = re.compile(r"/\*.*?\*/|(?<![:'\"`\\])//[^\n]*", re.S)
_STATIC = re.compile(r"(?:^|[\s;}])(?:import|export)\s*(?P<names>[\w*${}\s,]*?)\s*(?:from\s*)?['\"](?P<path>[^'\"\n]+)['\"]")
_DYNAMIC = re.compile(r"\bimport\(\s*['\"](?P<path>[^'\"\n]+)['\"]\s*\)")
_HTML_SRC = re.compile(r"<script[^>]*\bsrc=['\"](?P<path>[^'\"]+)['\"]")
_ASSET = re.compile(r"['\"(](?P<path>(?:\.\./\.\.)?/?(?:assets|config|vendor|brand)/[\w@./-]+\.\w+)['\")]")
_IMPORTMAP = {"three/addons/": "vendor/three/addons/", "three": "vendor/three/three.module.js"}
_EDGE_CACHE = {}


def _resolve(spec, src):
    for k, v in _IMPORTMAP.items():
        if spec == k or (k.endswith("/") and spec.startswith(k)):
            return os.path.normpath(os.path.join(ROOT, v + spec[len(k):]))
    if spec.startswith("/"):
        return os.path.normpath(os.path.join(ROOT, spec.lstrip("/")))
    if spec.startswith((".", "assets/", "config/", "vendor/", "brand/")):
        base = os.path.dirname(src) if spec.startswith(".") else ROOT
        return os.path.normpath(os.path.join(base, spec))
    return None


def edges(path):
    """[(file đích, {tên import} | None)] của một file .js/.html. `vendor/` là lá: không đi tiếp vào trong."""
    st = os.stat(path)
    key = (path, st.st_size, st.st_mtime_ns)
    if key in _EDGE_CACHE:
        return _EDGE_CACHE[key]
    out = []
    if os.sep + "vendor" + os.sep not in path[len(ROOT):]:
        with open(path, encoding="utf-8") as fh:
            src = fh.read()
        if path.endswith(".js"):
            src = _COMMENT.sub(" ", src)
        for rx in (_STATIC, _DYNAMIC, _HTML_SRC, _ASSET):
            for m in rx.finditer(src):
                dst = _resolve(m.group("path"), path)
                if dst and os.path.isfile(dst):
                    names = m.groupdict().get("names")
                    found = set(re.findall(r"[\w$]+", names or "")) - {"as", "default"} if names and "{" in names else None
                    out.append((dst, found or None))
    _EDGE_CACHE[key] = out
    return out


def closure(entries, skip=None):
    """Mọi file mà `entries` thật sự nạp (đệ quy). `skip(nguồn, đích, tên)` → True để bỏ một cạnh."""
    seen, todo = set(), [os.path.normpath(e) for e in entries]
    while todo:
        f = todo.pop()
        if f in seen or not os.path.isfile(f):
            continue
        seen.add(f)
        if f.endswith((".js", ".mjs", ".html")):
            todo += [d for d, names in edges(f) if not (skip and skip(f, d, names))]
    return sorted(seen)
