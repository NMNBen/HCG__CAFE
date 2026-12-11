"""Các thành phần giao diện dùng chung cho ứng dụng desktop."""
from __future__ import annotations

from html import escape

from PySide6.QtCore import QPoint, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QLayout, QPushButton, QScrollArea,
    QSizePolicy, QVBoxLayout, QWidget,
)

from gui_icons import icon as tao_icon
from gui_icons import pixmap
from gui_theme import MAU
from prolog_bridge import BuocWhy, ChuKy, KetLuan


# ==================================================================
# Tiện ích
# ==================================================================
def xoa_layout(layout):
    """Xóa mọi widget con trong một layout (để vẽ lại nội dung)."""
    while layout.count():
        item = layout.takeAt(0)
        w = item.widget()
        if w is not None:
            w.setParent(None)
            w.deleteLater()
        elif item.layout() is not None:
            xoa_layout(item.layout())


def nhan(text: str = "", ten_obj: str | None = None, wrap: bool = True,
         rich: bool = False) -> QLabel:
    lb = QLabel(text)
    if ten_obj:
        lb.setObjectName(ten_obj)
    lb.setWordWrap(wrap)
    lb.setTextFormat(Qt.RichText if rich else Qt.PlainText)
    return lb


def nhan_icon(ten: str, mau: str = MAU["chu_phu"], co: int = 18) -> QLabel:
    lb = QLabel()
    lb.setPixmap(pixmap(ten, mau, co))
    lb.setFixedSize(co + 2, co + 2)
    lb.setAlignment(Qt.AlignCenter)
    lb.setStyleSheet("background: transparent;")
    return lb


def nut(text: str, ten_obj: str | None = None, khi_bam=None, tooltip: str = "",
        icon: str | None = None, mau_icon: str | None = None) -> QPushButton:
    b = QPushButton(("  " + text) if icon and text else text)   # khoảng cách icon – chữ
    if ten_obj:
        b.setObjectName(ten_obj)
    b.setCursor(Qt.PointingHandCursor)
    if icon:
        if mau_icon is None:
            mau_icon = "#ffffff" if ten_obj == "chinh" else (
                MAU["ca_phe"] if ten_obj == "phu_nhe" else MAU["chu"])
        b.setIcon(tao_icon(icon, mau_icon))
        b.setIconSize(QSize(16, 16))
    if khi_bam:
        b.clicked.connect(khi_bam)
    if tooltip:
        b.setToolTip(tooltip)
    return b


def lam_moi_style(w: QWidget):
    """Áp lại stylesheet sau khi đổi dynamic property."""
    w.style().unpolish(w)
    w.style().polish(w)


def the_nhan(text: str, nen: str, chu: str, dam: bool = True) -> QLabel:
    """Nhãn dạng viên thuốc (badge)."""
    lb = QLabel(text)
    lb.setStyleSheet(f"background:{nen}; color:{chu}; border-radius:10px; padding:3px 10px; "
                     f"font-weight:{600 if dam else 400}; font-size:9pt;")
    lb.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
    return lb


def mau_cf(cf: float) -> tuple[str, str]:
    """(nền, chữ) cho nhãn CF theo dấu và độ lớn."""
    if cf >= 0.2:
        return MAU["ung_ho_nhat"], MAU["ung_ho_chu"]
    if cf <= -0.2:
        return MAU["phan_bac_nhat"], MAU["phan_bac_chu"]
    return MAU["trung_tinh_nhat"], MAU["chu_phu"]


def the_cf(cf: float, tien_to: str = "CF ") -> QLabel:
    nen, chu = mau_cf(cf)
    lb = the_nhan(f"{tien_to}{cf:+.2f}", nen, chu)
    lb.setToolTip("Hệ số chắc chắn: +1 chắc chắn đúng · 0 không rõ · −1 chắc chắn sai")
    return lb


def the_muc_do(kl: KetLuan) -> QLabel:
    if kl.cf > 0.7:
        return the_nhan(kl.muc_do, MAU["ung_ho"], "#ffffff")
    nen, chu = mau_cf(kl.cf)
    return the_nhan(kl.muc_do, nen, chu)


def dinh_dang_luat(neu: str, thi: str) -> str:
    """Luật dạng HTML: từ khóa NẾU / VÀ / THÌ in đậm màu cà phê."""
    kw = f"color:{MAU['ca_phe']}; font-weight:700;"
    dk = f" <span style='{kw}'>VÀ</span> ".join(escape(x) for x in neu.split(" VÀ "))
    return (f"<span style='{kw}'>NẾU</span> {dk} "
            f"<span style='{kw}'>THÌ</span> <b>{escape(thi)}</b>")


class The(QFrame):
    """Thẻ nền trắng bo góc."""

    def __init__(self, le: int = 20, cach: int = 10, ten_obj: str = "the"):
        super().__init__()
        self.setObjectName(ten_obj)
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(le, le, le, le)
        self.lay.setSpacing(cach)


def tieu_de_trang(tieu_de: str, phu_de: str) -> QWidget:
    w = QWidget()
    lay = QVBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 8)
    lay.setSpacing(2)
    lay.addWidget(nhan(tieu_de, "tieu_de_trang"))
    lay.addWidget(nhan(phu_de, "phu_de_trang"))
    return w


def tieu_de_muc(ten_icon: str, text: str, mau: str = MAU["ca_phe"]) -> QWidget:
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(8)
    h.addWidget(nhan_icon(ten_icon, mau, 18))
    h.addWidget(nhan(text, "tieu_de_nho", wrap=False))
    h.addStretch()
    return w


# ==================================================================
# FlowLayout: xếp các chip tự xuống dòng
# ==================================================================
class FlowLayout(QLayout):
    def __init__(self, parent=None, cach: int = 6):
        super().__init__(parent)
        self._items = []
        self._cach = cach
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        return self._items.pop(i) if 0 <= i < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientations(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, w):
        return self._xep(QRect(0, 0, w, 0), chi_do=True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._xep(rect, chi_do=False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        s = QSize()
        for it in self._items:
            s = s.expandedTo(it.minimumSize())
        return s

    def _xep(self, rect, chi_do):
        x, y, cao_dong = rect.x(), rect.y(), 0
        for it in self._items:
            sh = it.sizeHint()
            if x + sh.width() > rect.right() and cao_dong > 0:
                x, y, cao_dong = rect.x(), y + cao_dong + self._cach, 0
            if not chi_do:
                it.setGeometry(QRect(QPoint(x, y), sh))
            x += sh.width() + self._cach
            cao_dong = max(cao_dong, sh.height())
        return y + cao_dong - rect.y()


def chip(text: str, nen: str = MAU["trung_tinh_nhat"], chu: str = MAU["chu"],
         vien: str | None = None, dam: bool = False) -> QLabel:
    lb = QLabel(text)
    vien_css = f"border:1px solid {vien};" if vien else "border:none;"
    lb.setStyleSheet(f"background:{nen}; color:{chu}; {vien_css} border-radius:8px; "
                     f"padding:4px 10px; font-size:9.5pt; font-weight:{700 if dam else 400};")
    return lb


def chip_su_kien(ten: str, cf: float) -> QLabel:
    nen, chu = mau_cf(cf)
    lb = chip(f"{ten}   {cf:+.2f}", nen, chu)
    lb.setToolTip(f"{ten}: CF = {cf:+.2f}")
    return lb


def khung_chip(cac_chip: list[QWidget]) -> QWidget:
    w = QWidget()
    fl = FlowLayout(w)
    for c in cac_chip:
        fl.addWidget(c)
    return w


# ==================================================================
# Đồng hồ CF (meter): 0 → 1, một sắc độ; rãnh là sắc nhạt cùng dải màu
# ==================================================================
class DongHoCF(QWidget):
    def __init__(self, cf: float, cao: int = 8):
        super().__init__()
        self.cf = cf
        self.setFixedHeight(cao)
        self.setMinimumWidth(120)
        self.setToolTip(f"CF = {cf:+.2f}")

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        r = QRectF(self.rect())
        bk = r.height() / 2
        p.setBrush(QColor(MAU["ung_ho_nhat"]))
        p.drawRoundedRect(r, bk, bk)
        w = r.width() * max(0.0, min(self.cf, 1.0))
        if w > 0:
            p.setBrush(QColor(MAU["ung_ho"]))
            p.drawRoundedRect(QRectF(0, 0, max(w, r.height()), r.height()), bk, bk)


# ==================================================================
# Biểu đồ thanh phân kỳ: CF của mọi giả thuyết trên trục −1 … 0 … +1
# ==================================================================
RONG_TEN = 300
RONG_SO = 64


class ThanhHaiChieu(QWidget):
    """Một thanh CF: gốc ở giữa (CF = 0), sang phải = ủng hộ, sang trái = phản bác."""

    def __init__(self, cf: float):
        super().__init__()
        self.cf = max(-1.0, min(cf, 1.0))
        self.setFixedHeight(20)
        self.setMinimumWidth(160)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        giua = r.width() / 2
        cao_thanh = 10
        y = (r.height() - cao_thanh) / 2
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#f1ece4"))
        p.drawRoundedRect(QRectF(0, y, r.width(), cao_thanh), 5, 5)
        dai = (giua - 2) * abs(self.cf)
        if dai >= 1:
            p.setBrush(QColor(MAU["ung_ho"] if self.cf > 0 else MAU["phan_bac"]))
            x0 = giua if self.cf > 0 else giua - dai
            p.drawRoundedRect(QRectF(x0, y, dai, cao_thanh), 4, 4)
            vuong = min(4.0, dai)
            xv = giua if self.cf > 0 else giua - vuong
            p.drawRect(QRectF(xv, y, vuong, cao_thanh))
        p.setPen(QColor(MAU["trung_tinh"]))
        p.drawLine(int(giua), 0, int(giua), int(r.height()))


class TrucHaiChieu(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(18)

    def paintEvent(self, _):
        p = QPainter(self)
        p.setPen(QColor(MAU["chu_phu"]))
        f = p.font()
        f.setPointSizeF(8.5)
        p.setFont(f)
        r = self.rect()
        p.drawText(r, Qt.AlignLeft | Qt.AlignVCenter, "−1  phản bác")
        p.drawText(r, Qt.AlignHCenter | Qt.AlignVCenter, "0")
        p.drawText(r, Qt.AlignRight | Qt.AlignVCenter, "ủng hộ  +1")


class BieuDoCFHaiChieu(QWidget):
    """Danh sách giả thuyết với thanh CF phân kỳ, nhãn tên và giá trị in trực tiếp."""

    def __init__(self, ds: list[KetLuan]):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)

        cg = QHBoxLayout()
        cg.addWidget(self._o_mau(MAU["phan_bac"]))
        cg.addWidget(nhan("phản bác (CF < 0)", "chu_phu", wrap=False))
        cg.addSpacing(16)
        cg.addWidget(self._o_mau(MAU["ung_ho"]))
        cg.addWidget(nhan("ủng hộ (CF > 0)", "chu_phu", wrap=False))
        cg.addStretch()
        lay.addLayout(cg)
        lay.addSpacing(6)

        for kl in ds:
            dong = QWidget()
            dong.setToolTip(f"{kl.ten}\nCF = {kl.cf:+.2f} ({kl.muc_do})")
            h = QHBoxLayout(dong)
            h.setContentsMargins(0, 2, 0, 2)
            h.setSpacing(12)
            t = nhan(kl.ten, wrap=False)
            t.setFixedWidth(RONG_TEN)
            t.setText(t.fontMetrics().elidedText(kl.ten, Qt.ElideRight, RONG_TEN))
            if abs(kl.cf) < 1e-9:
                t.setStyleSheet(f"color:{MAU['chu_phu']};")
            h.addWidget(t)
            h.addWidget(ThanhHaiChieu(kl.cf), 1)
            so = nhan(f"{kl.cf:+.2f}", wrap=False)
            so.setFixedWidth(RONG_SO)
            so.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            so.setStyleSheet("font-weight:600;" if abs(kl.cf) >= 0.2 else f"color:{MAU['chu_phu']};")
            h.addWidget(so)
            lay.addWidget(dong)

        truc = QHBoxLayout()
        truc.setSpacing(12)
        truc.addSpacing(RONG_TEN)
        truc.addWidget(TrucHaiChieu(), 1)
        truc.addSpacing(RONG_SO)
        lay.addLayout(truc)

    @staticmethod
    def _o_mau(mau: str) -> QLabel:
        o = QLabel()
        o.setFixedSize(12, 12)
        o.setStyleSheet(f"background:{mau}; border-radius:3px;")
        return o


# ==================================================================
# Cây giải thích HOW (thay cho khối chữ đơn cách)
# ==================================================================
_ICON_NUT = {
    "gia_thuyet": "muc_tieu",
    "luat_kich_hoat": "dung",
    "luat_khong": "sai",
    "su_kien": "nguoi",
    "chua_xet": "thong_tin",
}


class CayGiaiThich(QWidget):
    """Hiển thị chuỗi suy luận: giả thuyết → luật → bằng chứng, thụt lề theo tầng."""

    def __init__(self, cay: list[dict]):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        for n in cay:
            lay.addWidget(self._dong(n))
        lay.addStretch()

    def _dong(self, n: dict) -> QWidget:
        loai = n["loai"]
        khung = QFrame()
        khung.setObjectName("nut_gt_" + ("gia_thuyet" if loai == "gia_thuyet" else "khac"))
        h = QHBoxLayout(khung)
        h.setContentsMargins(10 + 26 * n["do_sau"], 8, 12, 8)
        h.setSpacing(10)

        if loai == "gia_thuyet":
            mau = (MAU["ung_ho"] if n["cf"] >= 0.2 else
                   MAU["phan_bac"] if n["cf"] <= -0.2 else MAU["chu_phu"])
        elif loai == "luat_kich_hoat":
            mau = MAU["tot"]
        elif loai == "su_kien":
            mau = MAU["ca_phe"]
        else:
            mau = "#a99d92"
        ic = nhan_icon(_ICON_NUT.get(loai, "thong_tin"), mau, 18)
        h.addWidget(ic, 0, Qt.AlignTop)

        cot = QVBoxLayout()
        cot.setSpacing(2)
        if loai in ("luat_kich_hoat", "luat_khong"):
            neu, _, thi = n["tieu_de"].removeprefix("NẾU ").partition(" THÌ ")
            td = nhan(f"<span style='color:{MAU['chu_phu']}'>Luật {escape(n['ma'])}</span>&nbsp;&nbsp;"
                      + dinh_dang_luat(neu, thi), rich=True)
            if loai == "luat_khong":
                td.setStyleSheet("color:#8a7f75;")
        elif loai == "gia_thuyet":
            td = nhan(f"<b>{escape(n['tieu_de'])}</b>", rich=True)
            td.setStyleSheet("font-size:11pt;")
        else:
            td = nhan(n["tieu_de"])
        cot.addWidget(td)
        ct = nhan(n["chi_tiet"], "chu_phu")
        cot.addWidget(ct)
        h.addLayout(cot, 1)

        if loai != "luat_khong":
            h.addWidget(the_cf(n["cf"], "" if loai != "gia_thuyet" else "CF "), 0, Qt.AlignTop)
        return khung

    @staticmethod
    def van_ban(cay: list[dict]) -> str:
        dau = {"gia_thuyet": "◆", "luat_kich_hoat": "✔", "luat_khong": "✘", "su_kien": "•",
               "chua_xet": "?"}
        dong = []
        for n in cay:
            le = "    " * n["do_sau"]
            ma = f"{n['ma']}: " if n["loai"].startswith("luat") else ""
            dong.append(f"{le}{dau.get(n['loai'], '-')} {ma}{n['tieu_de']}  [CF {n['cf']:+.2f}]")
            dong.append(f"{le}    {n['chi_tiet']}")
        return "\n".join(dong)


class HopThoaiHow(QDialog):
    def __init__(self, kl: KetLuan, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Giải thích suy luận – {kl.ten}")
        self.resize(1000, 700)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(10)

        dau = QHBoxLayout()
        dau.addWidget(nhan_icon("muc_tieu", MAU["ca_phe"], 22))
        dau.addWidget(nhan(kl.ten, "tieu_de_the"), 1)
        dau.addWidget(the_muc_do(kl))
        dau.addWidget(the_cf(kl.cf))
        lay.addLayout(dau)
        lay.addWidget(nhan("Hệ thống suy ra kết luận như thế nào (HOW). Mỗi tầng thụt vào là bằng "
                           "chứng cho tầng phía trên.", "chu_phu"))

        cg = QHBoxLayout()
        cg.setSpacing(16)
        for ten_ic, mau, mo_ta in [("muc_tieu", MAU["ung_ho"], "giả thuyết"),
                                   ("dung", MAU["tot"], "luật đã kích hoạt"),
                                   ("sai", "#a99d92", "luật không kích hoạt (vế trái ≤ 0.2)"),
                                   ("nguoi", MAU["ca_phe"], "câu trả lời của người dùng")]:
            o = QHBoxLayout()
            o.setSpacing(4)
            o.addWidget(nhan_icon(ten_ic, mau, 15))
            o.addWidget(nhan(mo_ta, "chu_phu", wrap=False))
            cg.addLayout(o)
        cg.addStretch()
        lay.addLayout(cg)

        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.NoFrame)
        nen = QFrame()
        nen.setObjectName("the")
        nl = QVBoxLayout(nen)
        nl.setContentsMargins(12, 12, 12, 12)
        nl.addWidget(CayGiaiThich(kl.how_cay or []))
        sa.setWidget(nen)
        lay.addWidget(sa, 1)

        hang = QHBoxLayout()
        hang.addStretch()
        van_ban = CayGiaiThich.van_ban(kl.how_cay) if kl.how_cay else "\n".join(kl.how)
        hang.addWidget(nut("Sao chép dạng văn bản", icon="sao_chep",
                           khi_bam=lambda: QGuiApplication.clipboard().setText(van_ban)))
        hang.addWidget(nut("Đóng", "chinh", self.accept))
        lay.addLayout(hang)


# ==================================================================
# Khung WHY: vì sao hỏi câu hiện tại
# ==================================================================
class KhungWhy(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("hop_why")
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(18, 14, 18, 14)
        self.lay.setSpacing(8)

    def dat(self, cac_buoc: list[BuocWhy]):
        xoa_layout(self.lay)
        if not cac_buoc:
            self.lay.addWidget(nhan("Đây là câu hỏi thu thập thông tin ban đầu."))
            return
        for i, b in enumerate(cac_buoc):
            if i == 0:
                self.lay.addWidget(nhan(
                    f"Hệ thống đang kiểm tra giả thuyết <b>{escape(b.gia_thuyet)}</b>. "
                    f"Câu trả lời của bạn là một điều kiện của luật <b>{escape(b.luat)}</b>:",
                    rich=True))
                can_lam_noi = b.su_kien
            else:
                hang = QHBoxLayout()
                hang.addWidget(nhan_icon("tiep", MAU["ung_ho_chu"], 15), 0, Qt.AlignTop)
                hang.addWidget(nhan(
                    f"Kết quả đó lại là điều kiện để xác định <b>{escape(b.gia_thuyet)}</b> "
                    f"trong luật <b>{escape(b.luat)}</b>:", rich=True), 1)
                self.lay.addLayout(hang)
                can_lam_noi = cac_buoc[i - 1].gia_thuyet
            self.lay.addWidget(self._the_luat(b, can_lam_noi))

    @staticmethod
    def _the_luat(b: BuocWhy, noi_bat: str) -> QWidget:
        w = QFrame()
        w.setObjectName("the_luat")
        v = QVBoxLayout(w)
        v.setContentsMargins(14, 10, 14, 10)
        v.setSpacing(6)
        chips = [chip("NẾU", "transparent", MAU["ca_phe"], dam=True)]
        dks = b.neu.split(" VÀ ")
        for i, dk in enumerate(dks):
            if dk == noi_bat:
                chips.append(chip(dk, MAU["ung_ho"], "#ffffff", dam=True))
            else:
                chips.append(chip(dk, "#ffffff", MAU["chu"], vien=MAU["vien_dam"]))
            if i < len(dks) - 1:
                chips.append(chip("VÀ", "transparent", MAU["ca_phe"], dam=True))
        chips.append(chip("THÌ", "transparent", MAU["ca_phe"], dam=True))
        chips.append(chip(b.thi, MAU["kem_dam"], MAU["chu"], dam=True))
        v.addWidget(khung_chip(chips))
        v.addWidget(nhan(f"Độ tin cậy của luật (CF luật) = {b.cf_luat:+.2f}", "chu_phu"))
        return w


# ==================================================================
# Thẻ kết luận
# ==================================================================
class TheKetLuan(The):
    def __init__(self, kl: KetLuan, thu_tu: int, parent_window=None):
        super().__init__(le=24, cach=12, ten_obj="the_chinh" if thu_tu == 1 else "the")

        dau = QHBoxLayout()
        dau.setSpacing(14)
        so = QLabel(str(thu_tu))
        so.setFixedSize(34, 34)
        so.setAlignment(Qt.AlignCenter)
        so.setStyleSheet(f"background:{MAU['ung_ho'] if thu_tu == 1 else MAU['ung_ho_nhat']}; "
                         f"color:{'#ffffff' if thu_tu == 1 else MAU['ung_ho_chu']}; "
                         f"border-radius:17px; font-weight:700; font-size:11pt;")
        dau.addWidget(so, 0, Qt.AlignTop)
        cot = QVBoxLayout()
        cot.setSpacing(2)
        cot.addWidget(nhan("KẾT LUẬN CHÍNH" if thu_tu == 1 else f"KẾT LUẬN {thu_tu}", "nhan_nho"))
        cot.addWidget(nhan(kl.ten, "ten_ket_luan"))
        dau.addLayout(cot, 1)
        so_cf = QVBoxLayout()
        so_cf.setSpacing(0)
        gia_tri = nhan(f"{kl.cf:.2f}", "so_cf", wrap=False)
        gia_tri.setAlignment(Qt.AlignRight)
        so_cf.addWidget(gia_tri)
        nho = nhan("độ chắc chắn (CF)", "chu_phu", wrap=False)
        nho.setAlignment(Qt.AlignRight)
        so_cf.addWidget(nho)
        dau.addLayout(so_cf)
        self.lay.addLayout(dau)

        do = QHBoxLayout()
        do.setSpacing(12)
        do.addWidget(DongHoCF(kl.cf), 1)
        do.addWidget(the_muc_do(kl))
        self.lay.addLayout(do)

        mt = nhan(kl.mo_ta, "doan_van")
        self.lay.addWidget(mt)

        hai_o = QHBoxLayout()
        hai_o.setSpacing(12)
        for ten_ic, tieu_de, noi_dung in [("mam", "Biện pháp canh tác", kl.canh_tac),
                                          ("thuoc", "Thuốc tham khảo", kl.thuoc)]:
            o = QFrame()
            o.setObjectName("o_xu_ly")
            ol = QVBoxLayout(o)
            ol.setContentsMargins(14, 12, 14, 12)
            ol.setSpacing(6)
            ol.addWidget(tieu_de_muc(ten_ic, tieu_de, MAU["la"] if ten_ic == "mam" else MAU["ca_phe"]))
            ol.addWidget(nhan(noi_dung, "doan_van"))
            ol.addStretch()
            hai_o.addWidget(o, 1)
        self.lay.addLayout(hai_o)

        chan = QHBoxLayout()
        chan.setSpacing(6)
        chan.addWidget(nhan_icon("canh_bao", MAU["canh_bao"], 15))
        chan.addWidget(nhan("Đối chiếu Danh mục thuốc BVTV được phép sử dụng hiện hành và dùng theo "
                            "hướng dẫn trên nhãn.", "canh_bao"), 1)
        chan.addWidget(nut("Xem giải thích suy luận", "phu_nhe", icon="tiep",
                           khi_bam=lambda: HopThoaiHow(kl, parent_window).exec()))
        self.lay.addLayout(chan)


class TheKhoe(QFrame):
    def __init__(self):
        super().__init__()
        self.setObjectName("the_khoe")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(22, 18, 22, 18)
        lay.setSpacing(14)
        lay.addWidget(nhan_icon("dung", MAU["tot"], 30), 0, Qt.AlignTop)
        cot = QVBoxLayout()
        cot.addWidget(nhan("Không phát hiện dịch hại", "ten_ket_luan"))
        cot.addWidget(nhan("Cây khỏe mạnh hoặc chưa đủ bằng chứng để kết luận (mọi giả thuyết có "
                           "CF < 0.2). Nếu cây vẫn có biểu hiện bất thường, hãy cung cấp thêm thông "
                           "tin hoặc liên hệ cán bộ bảo vệ thực vật địa phương.", "doan_van"))
        lay.addLayout(cot, 1)


# ==================================================================
# Dòng thời gian suy diễn tiến
# ==================================================================
class DongThoiGianTien(QWidget):
    def __init__(self, ban_dau: list[tuple[str, float]], chu_ky: list[ChuKy]):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        lay.addWidget(nhan("BỘ NHỚ LÀM VIỆC BAN ĐẦU", "nhan_nho"))
        lay.addWidget(khung_chip([chip_su_kien(t, cf) for t, cf in ban_dau]))
        lay.addSpacing(4)

        for c in chu_ky:
            lay.addWidget(self._buoc(c))
        lay.addWidget(self._dung(len(chu_ky) + 1))

        cuoi: dict[str, float] = {}
        for c in chu_ky:
            cuoi[c.ket_luan] = c.cf_sau
        lay.addSpacing(4)
        lay.addWidget(nhan("SỰ KIỆN MỚI ĐƯỢC SUY RA", "nhan_nho"))
        if cuoi:
            lay.addWidget(khung_chip([chip_su_kien(t, cf) for t, cf in cuoi.items()]))
        else:
            lay.addWidget(nhan("Không suy ra được sự kiện mới nào.", "chu_phu"))

    @staticmethod
    def _so(n: int, nen: str, chu: str) -> QLabel:
        so = QLabel(str(n))
        so.setFixedSize(30, 30)
        so.setAlignment(Qt.AlignCenter)
        so.setStyleSheet(f"background:{nen}; color:{chu}; border-radius:15px; font-weight:700;")
        return so

    def _buoc(self, c: ChuKy) -> QWidget:
        w = QFrame()
        w.setObjectName("buoc_tien")
        h = QHBoxLayout(w)
        h.setContentsMargins(14, 12, 14, 12)
        h.setSpacing(14)
        h.addWidget(self._so(c.so, MAU["ca_phe"], "#ffffff"), 0, Qt.AlignTop)

        cot = QVBoxLayout()
        cot.setSpacing(6)
        txd = QHBoxLayout()
        txd.setSpacing(6)
        txd.addWidget(nhan("Tập xung đột:", "chu_phu", wrap=False))
        for r in c.tap_xung_dot.split(", "):
            if r == c.luat:
                txd.addWidget(chip(r, MAU["ca_phe"], "#ffffff", dam=True))
            else:
                txd.addWidget(chip(r, "#ffffff", MAU["chu_phu"], vien=MAU["vien_dam"]))
        txd.addStretch()
        cot.addLayout(txd)
        cot.addWidget(nhan(f"<span style='color:{MAU['chu_phu']}'>Kích hoạt luật "
                           f"<b>{escape(c.luat)}</b>:</span>&nbsp; " + dinh_dang_luat(c.neu, c.ket_luan),
                           rich=True))
        kq = QHBoxLayout()
        kq.setSpacing(8)
        kq.addWidget(nhan(f"<b>{escape(c.ket_luan)}</b>: CF {c.cf_truoc:+.2f}  →  {c.cf_sau:+.2f}",
                          rich=True, wrap=False))
        kq.addWidget(the_cf(c.dong_gop, "đóng góp "))
        kq.addStretch()
        cot.addLayout(kq)
        h.addLayout(cot, 1)
        return w

    def _dung(self, n: int) -> QWidget:
        w = QFrame()
        w.setObjectName("buoc_tien")
        h = QHBoxLayout(w)
        h.setContentsMargins(14, 10, 14, 10)
        h.setSpacing(14)
        h.addWidget(self._so(n, MAU["trung_tinh_nhat"], MAU["chu_phu"]))
        h.addWidget(nhan("Tập xung đột rỗng — không còn luật nào kích hoạt được, dừng suy diễn.",
                         "chu_phu"), 1)
        return w

    @staticmethod
    def van_ban(ban_dau, chu_ky) -> str:
        d = ["Bộ nhớ làm việc ban đầu: " + "; ".join(f"{t} ({cf:+.2f})" for t, cf in ban_dau)]
        for c in chu_ky:
            d.append(f"Chu kỳ {c.so}: tập xung đột = {{{c.tap_xung_dot}}} → chọn {c.luat}")
            d.append(f"    {c.ket_luan}: CF {c.cf_truoc:+.2f} ⊕ {c.dong_gop:+.2f} = {c.cf_sau:+.2f}")
        d.append(f"Chu kỳ {len(chu_ky) + 1}: tập xung đột rỗng → dừng.")
        return "\n".join(d)
