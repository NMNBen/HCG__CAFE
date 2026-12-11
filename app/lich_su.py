"""Lưu lịch sử các phiên chẩn đoán vào tệp JSON.

Mỗi mục chỉ lưu DỮ LIỆU ĐẦU VÀO (câu trả lời, bộ phận, chiến lược). Kết quả được
tính lại bằng máy suy diễn khi xem hoặc xuất báo cáo, nên luôn nhất quán với
cơ sở tri thức hiện tại.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path

TEP_MAC_DINH = Path(__file__).resolve().parent.parent / "data" / "lich_su.json"


def tao_muc(che_do: str, tra_loi: dict[str, float], ket_luan_chinh: str, cf: float | None,
            bo_phan: list[str] | None = None, chien_luoc: str | None = None,
            id: str | None = None) -> dict:
    return {
        "id": id or uuid.uuid4().hex[:10],
        "thoi_gian": datetime.now().isoformat(timespec="seconds"),
        "che_do": che_do,                     # "lui" | "tien"
        "bo_phan": bo_phan or [],
        "chien_luoc": chien_luoc,
        "tra_loi": [[f, cf_] for f, cf_ in tra_loi.items()],   # giữ thứ tự
        "ket_luan_chinh": ket_luan_chinh,
        "cf": cf,
    }


class LichSu:
    def __init__(self, tep: Path = TEP_MAC_DINH):
        self.tep = Path(tep)
        self._ds: list[dict] = []
        if self.tep.exists():
            try:
                self._ds = json.loads(self.tep.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                self._ds = []

    def _luu(self):
        self.tep.parent.mkdir(parents=True, exist_ok=True)
        self.tep.write_text(json.dumps(self._ds, ensure_ascii=False, indent=1), encoding="utf-8")

    def danh_sach(self) -> list[dict]:
        """Mới nhất trước."""
        return list(reversed(self._ds))

    def them_hoac_cap_nhat(self, muc: dict):
        for i, m in enumerate(self._ds):
            if m["id"] == muc["id"]:
                self._ds[i] = muc
                break
        else:
            self._ds.append(muc)
        self._luu()

    def xoa(self, id: str):
        self._ds = [m for m in self._ds if m["id"] != id]
        self._luu()

    def xoa_het(self):
        self._ds = []
        self._luu()
