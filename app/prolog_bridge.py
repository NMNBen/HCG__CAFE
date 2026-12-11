"""Cầu nối Python ↔ Prolog (qua pyswip).

Toàn bộ tri thức và suy diễn nằm ở phía Prolog (prolog/kb.pl, prolog/engine.pl).
Lớp này chỉ chuyển dữ liệu qua lại, không chứa tri thức chẩn đoán nào.

Thiết kế "không trạng thái": mỗi lần gọi `chan_doan()` ta xóa bộ nhớ làm việc
của Prolog rồi nạp lại toàn bộ câu trả lời của phiên hiện tại. Nhờ vậy nhiều
phiên web (nhiều tab trình duyệt) không giẫm lên dữ liệu của nhau. Một khóa
(lock) bảo đảm tại mỗi thời điểm chỉ có một luồng dùng Prolog.
"""
from __future__ import annotations

import threading
from dataclasses import dataclass, field
from pathlib import Path

from pyswip import Prolog

PROLOG_DIR = Path(__file__).resolve().parent.parent / "prolog"


def _s(x):
    """pyswip trả chuỗi Prolog dưới dạng bytes → đổi sang str (đệ quy)."""
    if isinstance(x, bytes):
        return x.decode("utf-8")
    if isinstance(x, list):
        return [_s(i) for i in x]
    return x


@dataclass
class CauHoi:
    id: str
    nhom: str
    nhan: str
    noi_dung: str


@dataclass
class KetLuan:
    id: str
    ten: str
    cf: float
    muc_do: str
    mo_ta: str = ""
    canh_tac: str = ""
    thuoc: str = ""
    how: list[str] = field(default_factory=list)
    # Giải thích HOW dạng cây: mỗi nút {do_sau, loai, ma, tieu_de, chi_tiet, cf}
    how_cay: list[dict] = field(default_factory=list)


@dataclass
class BuocWhy:
    """Một tầng trong chuỗi lý do của câu hỏi (đỉnh ngăn xếp trước)."""
    su_kien: str
    luat: str
    gia_thuyet: str
    neu: str
    thi: str
    cf_luat: float


@dataclass
class ChuKy:
    """Một chu kỳ khớp → giải quyết xung đột → kích hoạt của suy diễn tiến."""
    so: int
    tap_xung_dot: str
    luat: str
    mo_ta_luat: str
    ket_luan: str
    neu: str
    ve_trai: float
    dong_gop: float
    cf_truoc: float
    cf_sau: float


@dataclass
class KetQuaTien:
    ket_luan: list[KetLuan]
    da_xet: list[KetLuan]
    chu_ky: list[ChuKy]
    vet: list[str]


@dataclass
class TrangThai:
    """Kết quả một lần chạy máy suy diễn."""
    xong: bool
    cau_hoi: CauHoi | None = None      # khi chưa xong: câu cần hỏi tiếp
    why: list[str] = field(default_factory=list)
    why_cay: list[BuocWhy] = field(default_factory=list)
    ket_luan: list[KetLuan] = field(default_factory=list)   # CF >= ngưỡng
    da_xet: list[KetLuan] = field(default_factory=list)     # mọi giả thuyết đã xét


class HeChuyenGia:
    def __init__(self, prolog_dir: Path = PROLOG_DIR):
        self._lock = threading.Lock()
        self._p = Prolog()
        engine = (prolog_dir / "engine.pl").as_posix().replace("'", "\\'")
        self._q(f"consult('{engine}')")
        if not self._q("kiem_tra_kb"):
            raise RuntimeError("Cơ sở tri thức có lỗi – chạy test_engine.pl để xem chi tiết.")
        self._nap_metadata()

    # ---------- tiện ích ----------
    def _q(self, query: str) -> list[dict]:
        return [{k: _s(v) for k, v in r.items()} for r in self._p.query(query)]

    def _nap_metadata(self):
        self.cau_hoi = {
            r["F"]: CauHoi(r["F"], r["G"], r["N"], r["Q"])
            for r in self._q("hoi(F, G, N, Q)")
        }
        self.muc_tra_loi = [
            (int(r["K"]), r["N"], float(r["C"]))
            for r in self._q("muc_tra_loi(K, N, C)")
        ]
        self.bo_phan = [(r["B"], r["T"]) for r in self._q("bo_phan(B, T)")]
        self.chan_doan = {r["H"]: r["T"] for r in self._q("chan_doan(H, T)")}
        self._mo_ta = {r["H"]: r["M"] for r in self._q("mo_ta(H, M)")}
        self._xu_ly = {r["H"]: (r["C"], r["T"]) for r in self._q("xu_ly(H, C, T)")}
        self.chien_luoc = {r["C"]: r["T"] for r in self._q("chien_luoc(C, T)")}
        self.lien_quan = {r["H"]: r["S"].split(",") for r in self._q("lien_quan_van_ban(H, S)")}
        self.luat = [
            {"id": r["R"], "neu": r["V"], "thi": r["K"], "cf": float(r["C"])}
            for r in self._q("luat_van_ban(R, V, K, C)")
        ]
        self.trung_gian = {r["H"]: r["T"] for r in self._q("trung_gian(H, T)")}
        v = int(self._q("current_prolog_flag(version, V)")[0]["V"])
        self.phien_ban_prolog = f"{v // 10000}.{v // 100 % 100}.{v % 100}"

    def _ket_luan(self, h: str, cf: float) -> KetLuan:
        muc = self._q(f"muc_do({cf:.6f}, M)")[0]["M"]
        how = self._q(f"giai_thich_how({h}, L)")[0]["L"]
        cay = []
        for dong in self._q(f"how_cay({h}, L)")[0]["L"]:
            d, loai, ma, td, ct, cf_ = dong.split("	")
            cay.append({"do_sau": int(d), "loai": loai, "ma": ma, "tieu_de": td,
                        "chi_tiet": ct, "cf": float(cf_)})
        canh_tac, thuoc = self._xu_ly.get(h, ("", ""))
        return KetLuan(h, self.chan_doan[h], cf, muc,
                       self._mo_ta.get(h, ""), canh_tac, thuoc, how, cay)

    def chi_tiet(self, h: str) -> dict:
        """Mô tả và biện pháp xử lý của một kết luận."""
        canh_tac, thuoc = self._xu_ly.get(h, ("", ""))
        return {"mo_ta": self._mo_ta.get(h, ""), "canh_tac": canh_tac, "thuoc": thuoc}

    def _kiem_tra_tra_loi(self, tra_loi: dict[str, float]):
        for f, cf in tra_loi.items():
            if f not in self.cau_hoi:
                raise ValueError(f"Sự kiện không có trong KB: {f}")
            if not -1.0 <= cf <= 1.0:
                raise ValueError(f"CF ngoài khoảng [-1, 1]: {f}={cf}")

    def _nap_phien(self, bo_phan: list[str], tra_loi: dict[str, float]):
        """Xóa bộ nhớ làm việc rồi nạp lại dữ liệu của phiên (gọi khi đang giữ khóa)."""
        self._q("bat_dau_phien")
        self._q(f"chon_bo_phan([{', '.join(bo_phan)}])")
        for f, cf in tra_loi.items():
            self._q(f"tra_loi({f}, {float(cf):.6f})")

    def _ket_qua_cuoi(self) -> tuple[list[KetLuan], list[KetLuan]]:
        ket_luan = [self._ket_luan(x["H"], float(x["CF"]))
                    for x in self._q("ket_qua(DS), member(H-CF, DS)")]
        da_xet = [self._ket_luan(x["H"], float(x["CF"]))
                  for x in self._q("da_xet(DS), member(H-CF, DS)")]
        return ket_luan, da_xet

    # ---------- API: suy diễn lùi (hỏi đáp) ----------
    def chan_doan_buoc(self, bo_phan: list[str], tra_loi: dict[str, float]) -> TrangThai:
        """Chạy suy diễn lùi với các câu trả lời hiện có.

        Trả về câu hỏi tiếp theo (kèm giải thích Why), hoặc kết quả cuối
        (kèm giải thích How cho từng giả thuyết đã xét).
        """
        bp_hop_le = {b for b, _ in self.bo_phan}
        for b in bo_phan:
            if b not in bp_hop_le:
                raise ValueError(f"Bộ phận không hợp lệ: {b}")
        self._kiem_tra_tra_loi(tra_loi)

        with self._lock:
            self._nap_phien(bo_phan, tra_loi)

            r = self._q("buoc(K), (K = hoi(F) -> true ; F = xong)")[0]
            if r["F"] != "xong":
                why = self._q("giai_thich_why(L)")[0]["L"]
                why_cay = []
                for dong in self._q("why_cay(L)")[0]["L"]:
                    sk, lu, gt, neu, thi, cfl = dong.split("	")
                    why_cay.append(BuocWhy(sk, lu, gt, neu, thi, float(cfl)))
                return TrangThai(xong=False, cau_hoi=self.cau_hoi[r["F"]], why=why,
                                 why_cay=why_cay)

            ket_luan, da_xet = self._ket_qua_cuoi()
            return TrangThai(xong=True, ket_luan=ket_luan, da_xet=da_xet)

    # ---------- API: suy diễn tiến (chọn triệu chứng) ----------
    def suy_dien_tien(self, tra_loi: dict[str, float], chien_luoc: str = "uu_tien") -> KetQuaTien:
        """Suy diễn tiến từ các sự kiện người dùng cung cấp sẵn.

        Thứ tự của `tra_loi` là thứ tự sự kiện được đưa vào bộ nhớ làm việc
        (dùng cho chiến lược 'moi_nhat').
        """
        if chien_luoc not in self.chien_luoc:
            raise ValueError(f"Chiến lược không hợp lệ: {chien_luoc}")
        self._kiem_tra_tra_loi(tra_loi)

        with self._lock:
            self._nap_phien([], tra_loi)
            self._q(f"suy_dien_tien({chien_luoc})")
            chu_ky = [
                ChuKy(int(r["N"]), r["S"], r["R"], r["M"], r["T"], r["V"],
                      float(r["VT"]), float(r["D"]), float(r["Cu"]), float(r["Moi"]))
                for r in self._q(
                    "chu_ky(N, TXD, R, VT, D, Cu, Moi), atomic_list_concat(TXD, ', ', S), "
                    "luat(R, _, KL, _), ten(KL, T), mo_ta_luat(R, M), luat_van_ban(R, V, _, _)")
            ]
            vet = self._q("vet_tien(L)")[0]["L"]
            ket_luan, da_xet = self._ket_qua_cuoi()
            return KetQuaTien(ket_luan, da_xet, chu_ky, vet)
