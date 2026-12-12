"""Kiểu dữ liệu chuẩn cho mọi kiểm QA (Bước 6): mỗi kiểm có id tiếng Anh cố định."""
from dataclasses import dataclass
from typing import Any


@dataclass
class Check:
    id: str
    label_vi: str
    severity: str  # "green" | "yellow" | "red"
    value: Any
    limit: Any = None
    detail: str = ""
    ok: bool | None = True

    def to_row(self):
        return {
            "id": self.id,
            "label": self.label_vi,
            "value": str(self.value),
            "ok": self.ok,
            "level": self.severity,
            "limit": self.limit,
            "detail": self.detail,
        }
