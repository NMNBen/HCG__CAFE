"""Ứng dụng desktop (GUI) – Hệ chuyên gia chẩn đoán dịch hại cây cà phê.

Chạy (từ thư mục ca_phe_es):
    python app/gui_app.py          hoặc nhấp đúp chay_gui.bat

Giao diện viết bằng PySide6 (Qt). Mọi tri thức và suy diễn nằm ở Prolog
(prolog/kb.pl, prolog/engine.pl), gọi qua prolog_bridge.HeChuyenGia.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import (
    QColor, QFont, QGuiApplication, QIcon, QKeySequence, QPainter, QPixmap, QShortcut,
)
from PySide6.QtWidgets import (
    QAbstractItemView, QApplication, QButtonGroup, QComboBox, QDialog, QFileDialog,
    QFrame, QGridLayout, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPushButton, QScrollArea, QStackedWidget,
    QStatusBar, QTableWidget, QTableWidgetItem, QTabWidget, QTextBrowser, QVBoxLayout, QWidget,
)

import bao_cao
from gui_icons import icon, pixmap
from gui_theme import MAU, stylesheet
from gui_widgets import (
    BieuDoCFHaiChieu, DongThoiGianTien, HopThoaiHow, KhungWhy, The, TheKetLuan, TheKhoe,
    lam_moi_style, nhan, nhan_icon, nut, the_nhan, tieu_de_muc, tieu_de_trang, xoa_layout,
)
from lich_su import LichSu, tao_muc
from prolog_bridge import HeChuyenGia, KetLuan

# nhóm câu hỏi: (tên hiển thị, icon)
NHOM = {
    "la": ("Lá", "la"),
    "canh_qua": ("Cành, quả", "canh"),
    "re": ("Rễ, toàn cây", "mam"),
    "dieu_kien": ("Điều kiện canh tác", "may"),
}
ICON_BO_PHAN = {"la": "la", "canh_qua": "canh", "toan_cay": "mam"}
MO_TA_CHIEN_LUOC = {
    "uu_tien": "Chọn luật đứng trước trong cơ sở tri thức (độ ưu tiên cao nhất).",
    "cu_the": "Chọn luật có nhiều điều kiện nhất, tức luật xử lý nhiều thông tin nhất.",
    "moi_nhat": "Chọn luật dùng sự kiện được khai báo hoặc suy ra gần đây nhất.",
}


# =====================================================================
# Tiện ích
# =====================================================================
def vung_cuon(noi_dung: QWidget) -> QScrollArea:
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.NoFrame)
    sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    sa.setWidget(noi_dung)
    return sa


def bang_chi_doc(cot: list[str]) -> QTableWidget:
    b = QTableWidget(0, len(cot))
    b.setHorizontalHeaderLabels(cot)
    b.verticalHeader().setVisible(False)
    b.setEditTriggers(QAbstractItemView.NoEditTriggers)
    b.setSelectionBehavior(QAbstractItemView.SelectRows)
    b.setSelectionMode(QAbstractItemView.SingleSelection)
    b.setWordWrap(True)
    b.setShowGrid(False)
    b.setAlternatingRowColors(True)
    b.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    return b


def o(text, can_phai: bool = False) -> QTableWidgetItem:
    it = QTableWidgetItem(str(text))
    it.setTextAlignment((Qt.AlignRight if can_phai else Qt.AlignLeft) | Qt.AlignVCenter)
    return it


def nhan_nhom(nhom: str) -> QWidget:
    ten, ic = NHOM.get(nhom, (nhom, "thong_tin"))
    w = QFrame()
    w.setStyleSheet(f"background:{MAU['kem_dam']}; border-radius:11px;")
    h = QHBoxLayout(w)
    h.setContentsMargins(10, 3, 12, 3)
    h.setSpacing(6)
    h.addWidget(nhan_icon(ic, MAU["ca_phe"], 14))
    lb = QLabel(ten)
    lb.setStyleSheet(f"color:{MAU['ca_phe']}; font-weight:600; font-size:9.5pt;")
    h.addWidget(lb)
    return w


def icon_ung_dung() -> QIcon:
    co = 64
    pm = QPixmap(co, co)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(MAU["ca_phe"]))
    p.drawRoundedRect(QRectF(0, 0, co, co), 14, 14)
    p.drawPixmap(10, 10, pixmap("ca_phe", "#ffffff", 44, 2.2).scaled(
        44, 44, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    p.end()
    return QIcon(pm)


# =====================================================================
# Trang chủ
# =====================================================================
class TrangChu(QWidget):
    def __init__(self, win: "CuaSoChinh"):
        super().__init__()
        self.setObjectName("trang")
        hcg = win.hcg
        noi_dung = QWidget()
        lay = QVBoxLayout(noi_dung)
        lay.setContentsMargins(36, 30, 36, 30)
        lay.setSpacing(18)

        hero = QFrame()
        hero.setObjectName("hero")
        hl = QVBoxLayout(hero)
        hl.setContentsMargins(34, 30, 34, 30)
        hl.setSpacing(8)
        hl.addWidget(nhan("PROLOG  ·  SUY DIỄN TIẾN & LÙI  ·  HỆ SỐ CHẮC CHẮN MYCIN", "hero_the"))
        tt = nhan("Hệ chuyên gia chẩn đoán dịch hại cây cà phê")
        tt.setStyleSheet("font-size: 23pt; font-weight: 700;")
        hl.addWidget(tt)
        hl.addWidget(nhan("Nhận diện 7 loại dịch hại phổ biến trên cây cà phê từ triệu chứng quan sát "
                          "được, kèm độ chắc chắn, cách xử lý và lời giải thích cho từng kết luận.",
                          "hero_phu"))
        lay.addWidget(hero)

        so_lieu = QHBoxLayout()
        so_lieu.setSpacing(14)
        for gia_tri, ten, ic in [(len(hcg.chan_doan), "Kết luận", "muc_tieu"),
                                 (len(hcg.cau_hoi), "Câu hỏi quan sát", "hoi"),
                                 (len(hcg.luat), "Luật sản xuất", "luat"),
                                 (2, "Phương pháp suy diễn", "lap")]:
            th = The(le=18, cach=2)
            dau = QHBoxLayout()
            dau.addWidget(nhan(str(gia_tri), "so_lieu"))
            dau.addStretch()
            dau.addWidget(nhan_icon(ic, MAU["vang_latte"], 22), 0, Qt.AlignTop)
            th.lay.addLayout(dau)
            th.lay.addWidget(nhan(ten, "chu_phu"))
            so_lieu.addWidget(th)
        lay.addLayout(so_lieu)

        lay.addWidget(nhan("Chọn cách chẩn đoán", "tieu_de_the"))
        che_do = QHBoxLayout()
        che_do.setSpacing(14)
        for ic, tieu_de, mo_ta, dong, trang in [
            ("hoi_dap", "Chẩn đoán hỏi đáp", "Suy diễn lùi",
             ["Hệ thống đặt giả thuyết và hỏi từng câu cần thiết.",
              "Phù hợp khi chưa biết nên quan sát gì.",
              "Giải thích vì sao hỏi (WHY) và vì sao kết luận (HOW)."], 1),
            ("trieu_chung", "Chẩn đoán theo triệu chứng", "Suy diễn tiến",
             ["Khai báo trước những gì đã quan sát được.",
              "Hệ thống áp dụng luật tới khi không suy ra thêm được gì.",
              "Xem từng chu kỳ khớp → giải quyết xung đột → kích hoạt."], 2),
        ]:
            th = The(le=26, cach=10)
            dau = QHBoxLayout()
            dau.setSpacing(14)
            khung_ic = QFrame()
            khung_ic.setFixedSize(46, 46)
            khung_ic.setStyleSheet(f"background:{MAU['kem_dam']}; border-radius:12px;")
            ki = QVBoxLayout(khung_ic)
            ki.setContentsMargins(0, 0, 0, 0)
            ki.addWidget(nhan_icon(ic, MAU["ca_phe"], 24), 0, Qt.AlignCenter)
            dau.addWidget(khung_ic)
            cot = QVBoxLayout()
            cot.setSpacing(0)
            cot.addWidget(nhan(tieu_de, "tieu_de_the"))
            cot.addWidget(nhan(mo_ta.upper(), "nhan_nho"))
            dau.addLayout(cot, 1)
            th.lay.addLayout(dau)
            for d in dong:
                hd = QHBoxLayout()
                hd.setSpacing(8)
                hd.addWidget(nhan_icon("dung", MAU["la"], 15), 0, Qt.AlignTop)
                hd.addWidget(nhan(d, "chu_phu"), 1)
                th.lay.addLayout(hd)
            th.lay.addStretch()
            hang = QHBoxLayout()
            hang.addWidget(nut("Bắt đầu", "chinh", lambda _=False, i=trang: win.chuyen_trang(i),
                               icon="tiep"))
            hang.addStretch()
            th.lay.addLayout(hang)
            che_do.addWidget(th)
        lay.addLayout(che_do)

        luu_y = The(le=18, cach=6)
        luu_y.lay.addWidget(tieu_de_muc("canh_bao", "Lưu ý khi sử dụng", MAU["canh_bao"]))
        luu_y.lay.addWidget(nhan(
            "Kết quả chỉ mang tính tham khảo, không thay thế ý kiến của cán bộ bảo vệ thực vật. "
            "Hoạt chất thuốc cần đối chiếu Danh mục thuốc BVTV được phép sử dụng hiện hành.", "chu_phu"))
        lay.addWidget(luu_y)
        lay.addStretch()

        ngoai = QVBoxLayout(self)
        ngoai.setContentsMargins(0, 0, 0, 0)
        ngoai.addWidget(vung_cuon(noi_dung))


# =====================================================================
# Phần kết quả dùng chung
# =====================================================================
def hien_ket_qua(lay: QVBoxLayout, ket_luan: list[KetLuan], da_xet: list[KetLuan],
                 win: "CuaSoChinh"):
    if ket_luan:
        for i, kl in enumerate(ket_luan, 1):
            lay.addWidget(TheKetLuan(kl, i, win))
    else:
        lay.addWidget(TheKhoe())
    if da_xet:
        th = The(le=24, cach=10)
        th.lay.addWidget(tieu_de_muc("muc_tieu", "Tất cả giả thuyết đã xét"))
        th.lay.addWidget(nhan("Một kết luận chỉ được báo khi CF ≥ 0.2. Di chuột lên từng dòng để xem "
                              "chi tiết.", "chu_phu"))
        th.lay.addWidget(BieuDoCFHaiChieu(da_xet))
        hang = QHBoxLayout()
        hang.setSpacing(8)
        hang.addWidget(nhan("Xem giải thích suy luận cho:", "chu_phu", wrap=False))
        cb = QComboBox()
        cb.addItems([k.ten for k in da_xet])
        hang.addWidget(cb, 1)
        hang.addWidget(nut("Xem", icon="xem", khi_bam=lambda: win.xem_how(da_xet[cb.currentIndex()])))
        th.lay.addLayout(hang)
        lay.addWidget(th)


def tieu_de_ket_qua(phu: str, cac_nut: list[QPushButton]) -> QWidget:
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(8)
    cot = QVBoxLayout()
    cot.setSpacing(2)
    cot.addWidget(nhan("Kết quả chẩn đoán", "tieu_de_the"))
    cot.addWidget(nhan(phu, "chu_phu"))
    h.addLayout(cot, 1)
    for b in cac_nut:
        h.addWidget(b, 0, Qt.AlignBottom)
    return w


# =====================================================================
# Chẩn đoán hỏi đáp – suy diễn lùi
# =====================================================================
class TrangHoiDap(QWidget):
    SANG_LOC, HOI, KET_QUA = range(3)

    def __init__(self, win: "CuaSoChinh"):
        super().__init__()
        self.setObjectName("trang")
        self.win = win
        self.hcg = win.hcg
        self.bo_phan: list[str] = []
        self.tra_loi: dict[str, float] = {}
        self.id_phien: str | None = None
        self.cau_hien_tai = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(36, 30, 36, 22)
        lay.setSpacing(12)
        lay.addWidget(tieu_de_trang(
            "Chẩn đoán hỏi đáp",
            "Suy diễn lùi: hệ thống đặt giả thuyết và chỉ hỏi những câu cần để chứng minh nó."))
        self.stack = QStackedWidget()
        self.stack.addWidget(self._tao_sang_loc())
        self.stack.addWidget(self._tao_hoi())
        self.stack.addWidget(self._tao_ket_qua())
        lay.addWidget(self.stack, 1)

        # Phím tắt: 1–5 trả lời, W giải thích, Backspace quay lại
        for k, _, cf in self.hcg.muc_tra_loi:
            QShortcut(QKeySequence(str(k)), self, activated=lambda cf=cf: self._phim_tra_loi(cf))
        QShortcut(QKeySequence("W"), self, activated=self._phim_why)
        QShortcut(QKeySequence(Qt.Key_Backspace), self, activated=self._phim_quay_lai)

    # ---------- Bước 1: sàng lọc ----------
    def _tao_sang_loc(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        th = The(le=30, cach=12)
        th.lay.addWidget(nhan("BƯỚC 1 / 2", "nhan_nho"))
        th.lay.addWidget(nhan("Bộ phận nào của cây có biểu hiện bất thường?", "cau_hoi"))
        th.lay.addWidget(nhan("Chọn một hoặc nhiều bộ phận để hệ thống chỉ xét các dịch hại liên quan. "
                              "Nếu không chắc, hãy để trống để xét tất cả.", "chu_phu"))
        th.lay.addSpacing(4)
        hang = QHBoxLayout()
        hang.setSpacing(14)
        self.nut_bo_phan: dict[str, QPushButton] = {}
        for b, ten in self.hcg.bo_phan:
            tieu_de, _, mo_ta = ten.partition(":")
            nb = QPushButton()
            nb.setObjectName("the_bo_phan")
            nb.setCheckable(True)
            nb.setCursor(Qt.PointingHandCursor)
            nb.setMinimumHeight(100)
            bl = QHBoxLayout(nb)
            bl.setContentsMargins(18, 14, 18, 14)
            bl.setSpacing(14)
            ic = nhan_icon(ICON_BO_PHAN.get(b, "la"), MAU["ca_phe"], 28)
            bl.addWidget(ic, 0, Qt.AlignTop)
            cot = QVBoxLayout()
            cot.setSpacing(2)
            t1 = nhan(tieu_de.strip(), "tieu_de_nho")
            t2 = nhan(mo_ta.strip().capitalize(), "chu_phu")
            cot.addWidget(t1)
            cot.addWidget(t2)
            cot.addStretch()
            bl.addLayout(cot, 1)
            for lb in (ic, t1, t2):   # bấm vào chữ vẫn là bấm vào nút
                lb.setAttribute(Qt.WA_TransparentForMouseEvents)
            self.nut_bo_phan[b] = nb
            hang.addWidget(nb)
        th.lay.addLayout(hang)
        th.lay.addSpacing(8)
        hang2 = QHBoxLayout()
        hang2.addWidget(nut("Bắt đầu chẩn đoán", "chinh", self.bat_dau, icon="tiep"))
        hang2.addStretch()
        th.lay.addLayout(hang2)
        lay.addWidget(th)
        lay.addStretch()
        return w

    def bat_dau(self):
        self.bo_phan = [b for b, nb in self.nut_bo_phan.items() if nb.isChecked()]
        self.tra_loi = {}
        self.id_phien = None
        self.cap_nhat()

    def lam_lai(self):
        for nb in self.nut_bo_phan.values():
            nb.setChecked(False)
        self.tra_loi = {}
        self.id_phien = None
        self.stack.setCurrentIndex(self.SANG_LOC)

    # ---------- Bước 2: hỏi ----------
    def _tao_hoi(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(16)

        trai = The(le=30, cach=14)
        dau = QHBoxLayout()
        self.lb_so_cau = nhan("", "nhan_nho", wrap=False)
        dau.addWidget(self.lb_so_cau)
        dau.addStretch()
        self.o_nhom = QHBoxLayout()
        dau.addLayout(self.o_nhom)
        trai.lay.addLayout(dau)
        self.lb_cau_hoi = nhan("", "cau_hoi")
        trai.lay.addWidget(self.lb_cau_hoi)

        hang = QHBoxLayout()
        hang.setSpacing(8)
        for k, ten, cf in self.hcg.muc_tra_loi:
            b = nut(ten, "tra_loi", lambda _=False, cf=cf: self.ghi_tra_loi(cf), f"Phím tắt: {k}")
            b.setProperty("muc", str(k))
            b.setMinimumHeight(54)
            hang.addWidget(b)
        trai.lay.addLayout(hang)

        hw = QHBoxLayout()
        self.nut_why = nut("Vì sao hệ thống hỏi câu này?", "phu_nhe", icon="hoi")
        self.nut_why.setCheckable(True)
        self.nut_why.toggled.connect(lambda bat: self.khung_why.setVisible(bat))
        hw.addWidget(self.nut_why)
        hw.addStretch()
        hw.addWidget(nhan("Phím tắt: 1–5 trả lời · W giải thích · Backspace quay lại", "chu_phu",
                          wrap=False))
        trai.lay.addLayout(hw)
        self.khung_why = KhungWhy()
        self.khung_why.setVisible(False)
        trai.lay.addWidget(self.khung_why)
        trai.lay.addStretch()

        duoi = QHBoxLayout()
        duoi.addWidget(nut("Quay lại câu trước", khi_bam=self.quay_lai, icon="quay_lai"))
        duoi.addStretch()
        duoi.addWidget(nut("Hủy phiên chẩn đoán", "phu_nhe", self.lam_lai))
        trai.lay.addLayout(duoi)
        lay.addWidget(trai, 1)

        phai = The(le=22, cach=8)
        phai.setFixedWidth(350)
        phai.lay.addWidget(tieu_de_muc("nguoi", "Câu trả lời của bạn"))
        self.lb_dem = nhan("", "chu_phu")
        phai.lay.addWidget(self.lb_dem)
        self.ds_tra_loi = QListWidget()
        self.ds_tra_loi.setWordWrap(True)
        self.ds_tra_loi.setFocusPolicy(Qt.NoFocus)
        phai.lay.addWidget(self.ds_tra_loi, 1)
        lay.addWidget(phai)
        return w

    def ghi_tra_loi(self, cf: float):
        if self.stack.currentIndex() != self.HOI or self.cau_hien_tai is None:
            return
        self.tra_loi[self.cau_hien_tai.id] = cf
        self.cap_nhat()

    def quay_lai(self):
        if self.tra_loi:
            self.tra_loi.popitem()
            self.cap_nhat()
        else:
            self.stack.setCurrentIndex(self.SANG_LOC)

    def _dang_hoi(self) -> bool:
        return self.isVisible() and self.stack.currentIndex() == self.HOI

    def _phim_tra_loi(self, cf):
        if self._dang_hoi():
            self.ghi_tra_loi(cf)

    def _phim_why(self):
        if self._dang_hoi():
            self.nut_why.toggle()

    def _phim_quay_lai(self):
        if self._dang_hoi():
            self.quay_lai()

    def cap_nhat(self):
        tt = self.hcg.chan_doan_buoc(self.bo_phan, self.tra_loi)
        if not tt.xong:
            ch = tt.cau_hoi
            self.cau_hien_tai = ch
            self.lb_so_cau.setText(f"BƯỚC 2 / 2  ·  CÂU HỎI {len(self.tra_loi) + 1}")
            xoa_layout(self.o_nhom)
            self.o_nhom.addWidget(nhan_nhom(ch.nhom))
            self.lb_cau_hoi.setText(ch.noi_dung)
            self.khung_why.dat(tt.why_cay)
            self._ve_ds_tra_loi()
            self.stack.setCurrentIndex(self.HOI)
            self.win.trang_thai(f"Đang hỏi câu {len(self.tra_loi) + 1} – kiểm tra giả thuyết "
                                f"“{tt.why_cay[0].gia_thuyet if tt.why_cay else ''}”")
            return
        self.cau_hien_tai = None
        muc = tao_muc("lui", self.tra_loi,
                      tt.ket_luan[0].ten if tt.ket_luan else "Không phát hiện dịch hại",
                      tt.ket_luan[0].cf if tt.ket_luan else None,
                      bo_phan=self.bo_phan, id=self.id_phien)
        self.id_phien = muc["id"]          # sửa câu trả lời rồi xong lại → cập nhật cùng mục
        self.win.lich_su.them_hoac_cap_nhat(muc)
        self._ve_ket_qua(tt.ket_luan, tt.da_xet, muc)
        self.stack.setCurrentIndex(self.KET_QUA)
        self.win.trang_thai(f"Hoàn tất chẩn đoán sau {len(self.tra_loi)} câu hỏi – đã lưu vào lịch sử")

    def _ve_ds_tra_loi(self):
        self.ds_tra_loi.clear()
        self.lb_dem.setText(f"Đã trả lời {len(self.tra_loi)} câu" if self.tra_loi
                            else "Chưa có câu trả lời nào.")
        for i, (f, cf) in enumerate(self.tra_loi.items(), 1):
            ten = bao_cao.nhan_tra_loi(self.hcg, cf)
            ic = "dung" if cf > 0 else ("sai" if cf < 0 else "thong_tin")
            mau = MAU["ung_ho"] if cf > 0 else (MAU["phan_bac"] if cf < 0 else MAU["chu_phu"])
            it = QListWidgetItem(icon(ic, mau), f"{i}. {self.hcg.cau_hoi[f].nhan}\n{ten}")
            self.ds_tra_loi.addItem(it)
        self.ds_tra_loi.scrollToBottom()

    # ---------- Bước 3: kết quả ----------
    def _tao_ket_qua(self) -> QWidget:
        self.kq_noi_dung = QWidget()
        self.kq_lay = QVBoxLayout(self.kq_noi_dung)
        self.kq_lay.setContentsMargins(0, 0, 10, 10)
        self.kq_lay.setSpacing(16)
        return vung_cuon(self.kq_noi_dung)

    def _ve_ket_qua(self, ket_luan: list[KetLuan], da_xet: list[KetLuan], muc: dict):
        xoa_layout(self.kq_lay)
        bp = ", ".join(t.split(":")[0] for b, t in self.hcg.bo_phan if b in self.bo_phan) or "tất cả"
        self.kq_lay.addWidget(tieu_de_ket_qua(
            f"Suy diễn lùi  ·  {len(self.tra_loi)} câu hỏi  ·  bộ phận xét: {bp}",
            [nut("Sửa câu trả lời cuối", khi_bam=self.quay_lai, icon="quay_lai"),
             nut("Xuất báo cáo", khi_bam=lambda: self.win.xuat_bao_cao(muc), icon="bao_cao"),
             nut("Chẩn đoán cây khác", "chinh", self.lam_lai, icon="lam_lai")]))
        hien_ket_qua(self.kq_lay, ket_luan, da_xet, self.win)
        self.kq_lay.addStretch()


# =====================================================================
# Chẩn đoán theo triệu chứng – suy diễn tiến
# =====================================================================
class TrangTrieuChung(QWidget):
    KHONG_RO = 3

    def __init__(self, win: "CuaSoChinh"):
        super().__init__()
        self.setObjectName("trang")
        self.win = win
        self.hcg = win.hcg
        self.gia_tri: dict[str, int] = {f: self.KHONG_RO for f in self.hcg.cau_hoi}
        self.thu_tu: list[str] = []          # thứ tự khai báo (cho chiến lược recency)
        self.nhom_nut: dict[str, QButtonGroup] = {}
        self.dong: dict[str, QFrame] = {}
        self.cf_theo_muc = {k: cf for k, _, cf in self.hcg.muc_tra_loi}
        self._muc_cuoi_da_luu = None

        lay = QVBoxLayout(self)
        lay.setContentsMargins(36, 30, 36, 22)
        lay.setSpacing(12)
        lay.addWidget(tieu_de_trang(
            "Chẩn đoán theo triệu chứng",
            "Suy diễn tiến: khai báo những gì quan sát được; hệ thống áp dụng luật tới khi "
            "không suy ra thêm được gì."))
        lay.addWidget(self._tao_thanh_dieu_khien())
        self.stack = QStackedWidget()
        self.stack.addWidget(self._tao_khai_bao())
        self.stack.addWidget(self._tao_ket_qua())
        lay.addWidget(self.stack, 1)
        self.xem_buoc(0)

    # ---------- Thanh điều khiển ----------
    def _tao_thanh_dieu_khien(self) -> QWidget:
        th = The(le=12, cach=4)
        hang = QHBoxLayout()
        hang.setSpacing(6)
        self.nhom_buoc = QButtonGroup(self)
        for i, (ten, ic) in enumerate([("Khai báo quan sát", "trieu_chung"),
                                       ("Kết quả suy diễn", "muc_tieu")]):
            b = QPushButton(f"  {i + 1}. {ten}")
            b.setObjectName("seg")
            b.setIcon(icon(ic, MAU["chu_phu"], MAU["ca_phe"]))
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            self.nhom_buoc.addButton(b, i)
            hang.addWidget(b)
        self.nhom_buoc.idClicked.connect(self.xem_buoc)
        self.lb_so_su_kien = the_nhan("0 sự kiện", MAU["kem_dam"], MAU["ca_phe"])
        hang.addSpacing(6)
        hang.addWidget(self.lb_so_su_kien)
        hang.addStretch()
        hang.addWidget(nhan("Chiến lược:", "chu_phu", wrap=False))
        self.cb_chien_luoc = QComboBox()
        for ma, ten in self.hcg.chien_luoc.items():
            self.cb_chien_luoc.addItem(ten, ma)
        self.cb_chien_luoc.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        self.cb_chien_luoc.setToolTip("Chiến lược giải quyết xung đột khi nhiều luật cùng kích hoạt được")
        self.cb_chien_luoc.currentIndexChanged.connect(self._doi_chien_luoc)
        hang.addWidget(self.cb_chien_luoc)
        hang.addWidget(nut("Suy diễn tiến", "chinh", self.suy_dien, icon="chay"))
        th.lay.addLayout(hang)
        self.lb_mo_ta_cl = nhan("", "chu_phu")
        self.lb_mo_ta_cl.setAlignment(Qt.AlignRight)
        th.lay.addWidget(self.lb_mo_ta_cl)
        self._doi_chien_luoc()
        return th

    def xem_buoc(self, i: int):
        self.nhom_buoc.button(i).setChecked(True)
        self.stack.setCurrentIndex(i)

    # ---------- Bước 1: khai báo ----------
    def _tao_khai_bao(self) -> QWidget:
        th = The(le=18, cach=8)
        dau = QHBoxLayout()
        dau.addWidget(nhan("Đánh dấu những gì bạn quan sát được. Mục để “Không rõ” sẽ không được "
                           "đưa vào bộ nhớ làm việc.", "chu_phu"), 1)
        dau.addWidget(nut("Xóa tất cả", "phu_nhe", self.xoa_het, icon="xoa"))
        th.lay.addLayout(dau)

        self.tabs = QTabWidget()
        self.tab_nhom: list[str] = []
        ten_muc = {k: ten for k, ten, _ in self.hcg.muc_tra_loi}
        for nhom, (ten_nhom, ic) in NHOM.items():
            noi_dung = QWidget()
            nl = QVBoxLayout(noi_dung)
            nl.setContentsMargins(2, 6, 8, 6)
            nl.setSpacing(0)
            for ch in (c for c in self.hcg.cau_hoi.values() if c.nhom == nhom):
                dong = QFrame()
                dong.setObjectName("dong_cau_hoi")
                dl = QHBoxLayout(dong)
                dl.setContentsMargins(12, 10, 8, 10)
                dl.setSpacing(16)
                dl.addWidget(nhan(ch.noi_dung), 1)
                hang = QHBoxLayout()
                hang.setSpacing(4)
                nhom_nut = QButtonGroup(self)
                nhom_nut.setExclusive(True)
                for k in sorted(ten_muc):
                    b = QPushButton(ten_muc[k])
                    b.setObjectName("chon_muc")
                    b.setProperty("muc", str(k))
                    b.setCheckable(True)
                    b.setCursor(Qt.PointingHandCursor)
                    b.setChecked(k == self.KHONG_RO)
                    nhom_nut.addButton(b, k)
                    hang.addWidget(b)
                nhom_nut.idClicked.connect(lambda k, f=ch.id: self.chon(f, k))
                dl.addLayout(hang)
                nl.addWidget(dong)
                self.nhom_nut[ch.id] = nhom_nut
                self.dong[ch.id] = dong
            nl.addStretch()
            self.tabs.addTab(vung_cuon(noi_dung), icon(ic, MAU["chu_phu"]), ten_nhom)
            self.tab_nhom.append(nhom)
        th.lay.addWidget(self.tabs, 1)
        return th

    def chon(self, f: str, k: int):
        self.gia_tri[f] = k
        if f in self.thu_tu:
            self.thu_tu.remove(f)
        if k != self.KHONG_RO:
            self.thu_tu.append(f)          # vừa khai báo = dữ liệu mới nhất
        self.dong[f].setProperty("da_chon", k != self.KHONG_RO)
        lam_moi_style(self.dong[f])
        self._cap_nhat_dem()

    def xoa_het(self):
        for f, nhom_nut in self.nhom_nut.items():
            nhom_nut.button(self.KHONG_RO).setChecked(True)
            self.gia_tri[f] = self.KHONG_RO
            self.dong[f].setProperty("da_chon", False)
            lam_moi_style(self.dong[f])
        self.thu_tu = []
        self._cap_nhat_dem()
        xoa_layout(self.kq_lay)
        self.kq_lay.addWidget(self._goi_y())
        self.kq_lay.addStretch()

    def _cap_nhat_dem(self):
        self.lb_so_su_kien.setText(f"{len(self.thu_tu)} sự kiện")
        for i, nhom in enumerate(self.tab_nhom):
            n = sum(1 for f in self.thu_tu if self.hcg.cau_hoi[f].nhom == nhom)
            self.tabs.setTabText(i, NHOM[nhom][0] + (f"  ({n})" if n else ""))

    def tra_loi_hien_tai(self) -> dict[str, float]:
        return {f: self.cf_theo_muc[self.gia_tri[f]] for f in self.thu_tu}

    def nap_du_lieu(self, tra_loi: dict[str, float]):
        """Điền sẵn khai báo (dùng cho kiểm thử / mở lại từ lịch sử)."""
        muc_theo_cf = {cf: k for k, _, cf in self.hcg.muc_tra_loi}
        self.xoa_het()
        for f, cf in tra_loi.items():
            k = muc_theo_cf[cf]
            self.nhom_nut[f].button(k).setChecked(True)
            self.chon(f, k)

    # ---------- Bước 2: kết quả ----------
    def _tao_ket_qua(self) -> QWidget:
        self.kq_noi_dung = QWidget()
        self.kq_lay = QVBoxLayout(self.kq_noi_dung)
        self.kq_lay.setContentsMargins(0, 0, 10, 10)
        self.kq_lay.setSpacing(16)
        self.kq_lay.addWidget(self._goi_y())
        self.kq_lay.addStretch()
        self.kq_cuon = vung_cuon(self.kq_noi_dung)
        return self.kq_cuon

    def _goi_y(self) -> QWidget:
        th = The(le=24, cach=6)
        th.lay.addWidget(tieu_de_muc("thong_tin", "Chưa có kết quả"))
        th.lay.addWidget(nhan("Khai báo các triệu chứng và điều kiện ở bước 1, chọn chiến lược "
                              "giải quyết xung đột, rồi bấm “Suy diễn tiến”.", "chu_phu"))
        return th

    def _doi_chien_luoc(self):
        self.lb_mo_ta_cl.setText(MO_TA_CHIEN_LUOC.get(self.cb_chien_luoc.currentData(), ""))

    def suy_dien(self):
        tra_loi = self.tra_loi_hien_tai()
        if not tra_loi:
            QMessageBox.information(self, "Chưa có dữ liệu",
                                    "Hãy khai báo ít nhất một triệu chứng hoặc điều kiện.")
            return
        cl = self.cb_chien_luoc.currentData()
        kq = self.hcg.suy_dien_tien(tra_loi, cl)

        muc = tao_muc("tien", tra_loi,
                      kq.ket_luan[0].ten if kq.ket_luan else "Không phát hiện dịch hại",
                      kq.ket_luan[0].cf if kq.ket_luan else None, chien_luoc=cl)
        khoa = (tuple(tra_loi.items()), cl)
        if khoa != self._muc_cuoi_da_luu:   # không lưu trùng khi bấm lại cùng dữ liệu
            self.win.lich_su.them_hoac_cap_nhat(muc)
            self._muc_cuoi_da_luu = khoa

        ban_dau = [(self.hcg.cau_hoi[f].nhan, cf) for f, cf in tra_loi.items()]
        xoa_layout(self.kq_lay)
        self.kq_lay.addWidget(tieu_de_ket_qua(
            f"Suy diễn tiến  ·  {len(tra_loi)} sự kiện  ·  {len(kq.chu_ky)} lần kích hoạt luật  ·  "
            f"{self.hcg.chien_luoc[cl]}",
            [nut("Sửa khai báo", khi_bam=lambda: self.xem_buoc(0), icon="quay_lai"),
             nut("Xuất báo cáo", khi_bam=lambda: self.win.xuat_bao_cao(muc), icon="bao_cao")]))
        hien_ket_qua(self.kq_lay, kq.ket_luan, kq.da_xet, self.win)

        th = The(le=24, cach=10)
        dau = QHBoxLayout()
        dau.addWidget(tieu_de_muc("lap", "Quá trình suy diễn tiến"), 1)
        van_ban = DongThoiGianTien.van_ban(ban_dau, kq.chu_ky)
        dau.addWidget(nut("Sao chép dạng văn bản", "phu_nhe", icon="sao_chep",
                          khi_bam=lambda: QGuiApplication.clipboard().setText(van_ban)))
        th.lay.addLayout(dau)
        th.lay.addWidget(nhan("Mỗi chu kỳ gồm 3 bước: KHỚP (tìm tập xung đột) → GIẢI QUYẾT XUNG ĐỘT "
                              "(chọn 1 luật theo chiến lược) → KÍCH HOẠT (gộp CF vào kết luận).",
                              "chu_phu"))
        th.lay.addWidget(DongThoiGianTien(ban_dau, kq.chu_ky))
        self.kq_lay.addWidget(th)
        self.kq_lay.addStretch()

        self.xem_buoc(1)
        self.kq_cuon.verticalScrollBar().setValue(0)
        self.win.trang_thai(f"Suy diễn tiến xong: {len(kq.chu_ky)} lần kích hoạt luật – "
                            "đã lưu vào lịch sử")


# =====================================================================
# Cơ sở tri thức
# =====================================================================
class TrangTriThuc(QWidget):
    def __init__(self, win: "CuaSoChinh"):
        super().__init__()
        self.setObjectName("trang")
        hcg = win.hcg
        lay = QVBoxLayout(self)
        lay.setContentsMargins(36, 30, 36, 22)
        lay.setSpacing(12)
        lay.addWidget(tieu_de_trang(
            "Cơ sở tri thức",
            "Tri thức được lưu trong prolog/kb.pl, tách biệt hoàn toàn với máy suy diễn (engine.pl)."))

        tabs = QTabWidget()
        tabs.addTab(self._tab_ket_luan(hcg), icon("muc_tieu", MAU["chu_phu"]),
                    f"Kết luận ({len(hcg.chan_doan)})")
        tabs.addTab(self._tab_luat(hcg), icon("luat", MAU["chu_phu"]),
                    f"Luật sản xuất ({len(hcg.luat)})")
        tabs.addTab(self._tab_cau_hoi(hcg), icon("hoi", MAU["chu_phu"]),
                    f"Câu hỏi quan sát ({len(hcg.cau_hoi)})")
        lay.addWidget(tabs, 1)

    def _tab_ket_luan(self, hcg: HeChuyenGia) -> QWidget:
        noi_dung = QWidget()
        g = QGridLayout(noi_dung)
        g.setContentsMargins(0, 12, 10, 12)
        g.setSpacing(14)
        ten_bp = {b: t.split(":")[0] for b, t in hcg.bo_phan}
        for i, (h, ten) in enumerate(hcg.chan_doan.items()):
            th = The(le=22, cach=8)
            th.lay.addWidget(nhan(ten, "tieu_de_nho"))
            bps = QHBoxLayout()
            bps.setSpacing(6)
            for b in hcg.lien_quan.get(h, []):
                bps.addWidget(the_nhan(ten_bp.get(b, b), MAU["kem_dam"], MAU["ca_phe"]))
            bps.addStretch()
            th.lay.addLayout(bps)
            tt = hcg.chi_tiet(h)
            th.lay.addWidget(nhan(tt["mo_ta"], "doan_van"))
            for ic, mau, td, nd in [("mam", MAU["la"], "Canh tác", tt["canh_tac"]),
                                    ("thuoc", MAU["ca_phe"], "Thuốc", tt["thuoc"])]:
                hang = QHBoxLayout()
                hang.setSpacing(8)
                hang.addWidget(nhan_icon(ic, mau, 16), 0, Qt.AlignTop)
                hang.addWidget(nhan(f"<b>{td}:</b> {nd}", rich=True), 1)
                th.lay.addLayout(hang)
            so_luat = sum(1 for r in hcg.luat if r["thi"] == ten)
            th.lay.addWidget(nhan(f"{so_luat} luật kết luận ra giả thuyết này", "chu_phu"))
            th.lay.addStretch()
            g.addWidget(th, i // 2, i % 2)
        return vung_cuon(noi_dung)

    def _tab_luat(self, hcg: HeChuyenGia) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.setSpacing(10)
        tim = QLineEdit()
        tim.setPlaceholderText("Tìm luật theo mã, điều kiện hoặc kết luận… (ví dụ: gỉ sắt, rễ, r7)")
        tim.addAction(icon("tim", MAU["chu_phu"]), QLineEdit.LeadingPosition)
        tim.setClearButtonEnabled(True)
        lay.addWidget(tim)
        b = bang_chi_doc(["Mã", "NẾU (vế trái)", "THÌ (kết luận)", "CF luật"])
        b.setRowCount(len(hcg.luat))
        for r, l in enumerate(hcg.luat):
            b.setItem(r, 0, o(l["id"]))
            b.setItem(r, 1, o(l["neu"]))
            b.setItem(r, 2, o(l["thi"]))
            it = o(f"{l['cf']:+.2f}", can_phai=True)
            if l["cf"] < 0:
                it.setForeground(QColor(MAU["phan_bac_chu"]))
            b.setItem(r, 3, it)
        hd = b.horizontalHeader()
        hd.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hd.setSectionResizeMode(1, QHeaderView.Stretch)
        hd.setSectionResizeMode(2, QHeaderView.Interactive)
        hd.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        b.setColumnWidth(2, 320)
        b.resizeRowsToContents()

        def loc(text: str):
            t = text.strip().lower()
            for r in range(b.rowCount()):
                khop = not t or any(t in b.item(r, c).text().lower() for c in range(4))
                b.setRowHidden(r, not khop)

        tim.textChanged.connect(loc)
        lay.addWidget(b, 1)
        lay.addWidget(nhan("Luật có CF âm là bằng chứng phản bác. Thứ tự luật là độ ưu tiên khi "
                           "giải quyết xung đột. Ký hiệu KHÔNG (x) nghĩa là CF = −CF(x).", "chu_phu"))
        return w

    def _tab_cau_hoi(self, hcg: HeChuyenGia) -> QWidget:
        b = bang_chi_doc(["Mã sự kiện", "Nhóm", "Câu hỏi"])
        b.setRowCount(len(hcg.cau_hoi))
        for r, ch in enumerate(hcg.cau_hoi.values()):
            b.setItem(r, 0, o(ch.id))
            b.setItem(r, 1, o(NHOM.get(ch.nhom, (ch.nhom,))[0]))
            b.setItem(r, 2, o(ch.noi_dung))
        hd = b.horizontalHeader()
        hd.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hd.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        hd.setSectionResizeMode(2, QHeaderView.Stretch)
        b.resizeRowsToContents()
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 12, 0, 0)
        lay.addWidget(b)
        return w


# =====================================================================
# Lịch sử
# =====================================================================
class TrangLichSu(QWidget):
    def __init__(self, win: "CuaSoChinh"):
        super().__init__()
        self.setObjectName("trang")
        self.win = win
        lay = QVBoxLayout(self)
        lay.setContentsMargins(36, 30, 36, 22)
        lay.setSpacing(12)
        lay.addWidget(tieu_de_trang(
            "Lịch sử chẩn đoán",
            "Các phiên đã hoàn tất được lưu tự động. Kết quả được tính lại từ dữ liệu đầu vào khi xem."))

        hang = QHBoxLayout()
        hang.addWidget(nut("Xem chi tiết", "chinh", self.xem, icon="xem"))
        hang.addWidget(nut("Xuất báo cáo", khi_bam=self.xuat, icon="bao_cao"))
        hang.addStretch()
        hang.addWidget(nut("Xóa mục đã chọn", khi_bam=self.xoa, icon="xoa"))
        hang.addWidget(nut("Xóa tất cả", "phu_nhe", self.xoa_het))
        lay.addLayout(hang)

        self.bang = bang_chi_doc(["Thời gian", "Phương pháp", "Kết luận chính", "CF", "Số dữ liệu"])
        hd = self.bang.horizontalHeader()
        for c in (0, 1, 3, 4):
            hd.setSectionResizeMode(c, QHeaderView.ResizeToContents)
        hd.setSectionResizeMode(2, QHeaderView.Stretch)
        self.bang.doubleClicked.connect(lambda _: self.xem())
        lay.addWidget(self.bang, 1)

        self.trong = The(le=30, cach=6)
        self.trong.lay.addWidget(tieu_de_muc("lich_su", "Chưa có phiên chẩn đoán nào"))
        self.trong.lay.addWidget(nhan("Các phiên chẩn đoán hoàn tất sẽ xuất hiện ở đây.", "chu_phu"))
        lay.addWidget(self.trong)
        lay.addStretch()
        self.ds: list[dict] = []

    def khi_hien(self):
        self.ds = self.win.lich_su.danh_sach()
        self.bang.setRowCount(len(self.ds))
        for r, m in enumerate(self.ds):
            tg = datetime.fromisoformat(m["thoi_gian"]).strftime("%d/%m/%Y  %H:%M")
            pp = ("Suy diễn tiến · " + self.win.hcg.chien_luoc.get(m.get("chien_luoc"), "")
                  if m["che_do"] == "tien" else "Suy diễn lùi (hỏi đáp)")
            cf = "—" if m["cf"] is None else f"{m['cf']:.2f}"
            for c, v in enumerate([tg, pp, m["ket_luan_chinh"], cf, len(m["tra_loi"])]):
                self.bang.setItem(r, c, o(v, can_phai=c in (3, 4)))
        self.bang.resizeRowsToContents()
        self.trong.setVisible(not self.ds)
        self.bang.setVisible(bool(self.ds))

    def _muc_chon(self) -> dict | None:
        r = self.bang.currentRow()
        if 0 <= r < len(self.ds):
            return self.ds[r]
        QMessageBox.information(self, "Chưa chọn", "Hãy chọn một phiên trong bảng.")
        return None

    def xem(self):
        m = self._muc_chon()
        if m:
            HopThoaiBaoCao(self.win, m).exec()

    def xuat(self):
        m = self._muc_chon()
        if m:
            self.win.xuat_bao_cao(m)

    def xoa(self):
        m = self._muc_chon()
        if m:
            self.win.lich_su.xoa(m["id"])
            self.khi_hien()

    def xoa_het(self):
        if self.ds and QMessageBox.question(self, "Xóa tất cả", "Xóa toàn bộ lịch sử chẩn đoán?") \
                == QMessageBox.Yes:
            self.win.lich_su.xoa_het()
            self.khi_hien()


class HopThoaiBaoCao(QDialog):
    def __init__(self, win: "CuaSoChinh", muc: dict):
        super().__init__(win)
        self.setWindowTitle("Báo cáo chẩn đoán")
        self.resize(960, 740)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        tb = QTextBrowser()
        tb.setHtml(bao_cao.tao_html(win.hcg, muc))
        lay.addWidget(tb, 1)
        hang = QHBoxLayout()
        hang.addStretch()
        hang.addWidget(nut("Xuất báo cáo", khi_bam=lambda: win.xuat_bao_cao(muc), icon="bao_cao"))
        hang.addWidget(nut("Đóng", "chinh", self.accept))
        lay.addLayout(hang)


# =====================================================================
# Cửa sổ chính
# =====================================================================
class CuaSoChinh(QMainWindow):
    MUC_NAV = [
        ("home", "Trang chủ"),
        ("hoi_dap", "Chẩn đoán hỏi đáp"),
        ("trieu_chung", "Chẩn đoán theo triệu chứng"),
        ("tri_thuc", "Cơ sở tri thức"),
        ("lich_su", "Lịch sử chẩn đoán"),
    ]

    def __init__(self, hcg: HeChuyenGia, lich_su: LichSu):
        super().__init__()
        self.hcg = hcg
        self.lich_su = lich_su
        self.setWindowTitle("Coffee Doctor – Hệ chuyên gia chẩn đoán dịch hại cây cà phê")
        self.setWindowIcon(icon_ung_dung())
        self.resize(1360, 880)
        self.setMinimumSize(1120, 720)

        goc = QWidget()
        goc.setObjectName("noi_dung")
        h = QHBoxLayout(goc)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        # ---- Thanh điều hướng ----
        sb = QFrame()
        sb.setObjectName("sidebar")
        sb.setFixedWidth(268)
        sl = QVBoxLayout(sb)
        sl.setContentsMargins(0, 26, 0, 18)
        sl.setSpacing(2)
        logo = QHBoxLayout()
        logo.setContentsMargins(20, 0, 16, 0)
        logo.setSpacing(12)
        khung_logo = QFrame()
        khung_logo.setObjectName("logo_khung")
        khung_logo.setFixedSize(42, 42)
        kl = QVBoxLayout(khung_logo)
        kl.setContentsMargins(0, 0, 0, 0)
        kl.addWidget(nhan_icon("ca_phe", MAU["sidebar"], 24), 0, Qt.AlignCenter)
        logo.addWidget(khung_logo)
        lt = QVBoxLayout()
        lt.setSpacing(0)
        lt.addWidget(nhan("Coffee Doctor", "logo_tieu_de", wrap=False))
        lt.addWidget(nhan("Hệ chuyên gia dịch hại cà phê", "logo_phu", wrap=False))
        logo.addLayout(lt, 1)
        sl.addLayout(logo)
        sl.addSpacing(28)
        menu = nhan("MENU", "sidebar_nhom")
        menu.setContentsMargins(24, 0, 0, 6)
        sl.addWidget(menu)

        self.nhom_nav = QButtonGroup(self)
        self.nhom_nav.setExclusive(True)
        for i, (ic, ten) in enumerate(self.MUC_NAV):
            b = QPushButton(f"  {ten}")
            b.setObjectName("nav")
            b.setIcon(icon(ic, MAU["sidebar_chu"], "#ffffff", 19))
            b.setIconSize(QSize(19, 19))
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            self.nhom_nav.addButton(b, i)
            sl.addWidget(b)
        self.nhom_nav.idClicked.connect(self.chuyen_trang)
        sl.addStretch()
        chan = nhan("Đồ án học phần Hệ chuyên gia\nTri thức: Prolog · Giao diện: PySide6",
                    "sidebar_chan")
        chan.setContentsMargins(24, 0, 16, 0)
        sl.addWidget(chan)
        h.addWidget(sb)

        self.trang = QStackedWidget()
        self.trang_chu = TrangChu(self)
        self.trang_hoi_dap = TrangHoiDap(self)
        self.trang_trieu_chung = TrangTrieuChung(self)
        self.trang_tri_thuc = TrangTriThuc(self)
        self.trang_lich_su = TrangLichSu(self)
        for t in [self.trang_chu, self.trang_hoi_dap, self.trang_trieu_chung,
                  self.trang_tri_thuc, self.trang_lich_su]:
            self.trang.addWidget(t)
        h.addWidget(self.trang, 1)
        self.setCentralWidget(goc)

        # ---- Thanh trạng thái ----
        st = QStatusBar()
        st.setSizeGripEnabled(False)
        self.lb_trang_thai = QLabel()
        st.addWidget(self.lb_trang_thai, 1)
        dong_co = QLabel(f"●  Máy suy diễn SWI-Prolog {hcg.phien_ban_prolog} sẵn sàng")
        dong_co.setStyleSheet(f"color:{MAU['tot']};")
        st.addPermanentWidget(dong_co)
        st.addPermanentWidget(QLabel(f"Cơ sở tri thức: {len(hcg.chan_doan)} kết luận · "
                                     f"{len(hcg.luat)} luật · {len(hcg.cau_hoi)} câu hỏi"))
        self.setStatusBar(st)
        self.trang_thai("Sẵn sàng")
        self.chuyen_trang(0)

    def trang_thai(self, text: str):
        self.lb_trang_thai.setText(text)

    def chuyen_trang(self, i: int):
        self.nhom_nav.button(i).setChecked(True)
        self.trang.setCurrentIndex(i)
        t = self.trang.currentWidget()
        if hasattr(t, "khi_hien"):
            t.khi_hien()

    def xem_how(self, kl: KetLuan):
        HopThoaiHow(kl, self).exec()

    def xuat_bao_cao(self, muc: dict):
        ten = "bao_cao_" + datetime.fromisoformat(muc["thoi_gian"]).strftime("%Y%m%d_%H%M%S") + ".html"
        duong_dan, _ = QFileDialog.getSaveFileName(
            self, "Xuất báo cáo chẩn đoán", str(Path.home() / "Documents" / ten), "Trang HTML (*.html)")
        if not duong_dan:
            return
        Path(duong_dan).write_text(bao_cao.tao_html(self.hcg, muc), encoding="utf-8")
        self.trang_thai(f"Đã xuất báo cáo: {duong_dan}")
        QMessageBox.information(self, "Đã xuất báo cáo",
                                f"Đã lưu báo cáo tại:\n{duong_dan}\n\nMở bằng trình duyệt để xem hoặc in.")


def tao_ung_dung(argv=None) -> QApplication:
    app = QApplication.instance() or QApplication(argv or sys.argv)
    app.setApplicationName("Coffee Doctor")
    app.setFont(QFont("Segoe UI", 10))
    app.setStyleSheet(stylesheet())
    return app


def main():
    if sys.platform == "win32":   # icon riêng trên thanh tác vụ Windows
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("CoffeeDoctor.HeChuyenGia")
        except Exception:
            pass
    app = tao_ung_dung()
    try:
        hcg = HeChuyenGia()
    except Exception as e:  # thiếu SWI-Prolog, lỗi KB…
        QMessageBox.critical(None, "Không khởi động được máy suy diễn",
                             f"Không tải được cơ sở tri thức Prolog.\n\n{e}\n\n"
                             "Hãy kiểm tra SWI-Prolog đã được cài và có trong PATH.")
        return 1
    win = CuaSoChinh(hcg, LichSu())
    win.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
