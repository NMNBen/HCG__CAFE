"""Bảng màu và stylesheet (QSS) cho giao diện desktop.

Tông màu cà phê cho khung giao diện. Cặp màu thể hiện CF (ủng hộ ↔ phản bác)
là xanh dương ↔ cam đất: cặp ấm–lạnh, đã kiểm tra phân biệt được với người mù màu
(protan ΔE 19, deutan/tritan đều đạt) và đủ tương phản trên nền trắng.
"""

MAU = {
    # Khung giao diện
    "nen": "#f5f1ea",            # nền kem
    "the": "#ffffff",            # nền thẻ
    "vien": "#e7dfd2",
    "vien_dam": "#d6cbbb",
    "chu": "#2b2118",            # chữ chính
    "chu_phu": "#5f544b",        # chữ phụ (đậm hơn để dễ đọc)
    "sidebar": "#2a1d15",        # espresso
    "sidebar_chu": "#e9ddcf",
    "sidebar_active": "#45301f",
    "vang_latte": "#c9a36a",
    "ca_phe": "#6f4e37",
    "ca_phe_dam": "#573b28",
    "kem_dam": "#f6eee4",
    # Dữ liệu CF (phân kỳ: ủng hộ ↔ phản bác, giữa là xám trung tính)
    "ung_ho": "#2f6db5",
    "ung_ho_nhat": "#dce7f5",
    "ung_ho_chu": "#1f4f8a",
    "phan_bac": "#c2553a",
    "phan_bac_nhat": "#f6ddd6",
    "phan_bac_chu": "#8c3520",
    "trung_tinh": "#cfc8be",
    "trung_tinh_nhat": "#eeeae4",
    # Trạng thái
    "tot": "#2e7d4f",
    "la": "#3d7a4f",             # xanh lá (icon canh tác)
    "tot_nhat": "#e3f1e7",
    "canh_bao": "#8a5a12",
}

# Màu nút trả lời theo mức (1 = chắc chắn có … 5 = chắc chắn không)
MAU_MUC = {
    1: (MAU["ung_ho"], "#ffffff", MAU["ung_ho"]),
    2: (MAU["ung_ho_nhat"], MAU["ung_ho_chu"], "#a9c3e6"),
    3: (MAU["trung_tinh_nhat"], MAU["chu"], MAU["vien_dam"]),
    4: (MAU["phan_bac_nhat"], MAU["phan_bac_chu"], "#e8b3a5"),
    5: (MAU["phan_bac"], "#ffffff", MAU["phan_bac"]),
}

_QSS = """
QWidget { color: @chu; font-family: "Segoe UI"; font-size: 10.5pt; }
QMainWindow, #noi_dung, #trang { background: @nen; }
QToolTip { background: @sidebar; color: #ffffff; border: none; padding: 6px 8px; }

/* ---------- Thanh điều hướng ---------- */
#sidebar { background: @sidebar; }
#sidebar QLabel { background: transparent; }
#logo_tieu_de { color: #ffffff; font-size: 13pt; font-weight: 700; }
#logo_phu { color: @vang_latte; font-size: 9pt; }
#sidebar_chan { color: #a8988a; font-size: 8.5pt; }
#sidebar_nhom { color: #8f7d6c; font-size: 8pt; font-weight: 700; letter-spacing: 1px; }
QPushButton#nav {
    color: @sidebar_chu; background: transparent; border: none;
    border-left: 4px solid transparent; border-radius: 0;
    text-align: left; padding: 12px 20px; font-size: 10.5pt;
}
QPushButton#nav:hover { background: #3a281c; }
QPushButton#nav:checked {
    background: @sidebar_active; border-left: 4px solid @vang_latte;
    color: #ffffff; font-weight: 600;
}

/* ---------- Tiêu đề, chữ ---------- */
#tieu_de_trang { font-size: 20pt; font-weight: 700; }
#phu_de_trang { color: @chu_phu; font-size: 10.5pt; }
#tieu_de_the { font-size: 13pt; font-weight: 700; }
#tieu_de_nho { font-size: 11pt; font-weight: 700; }
#nhan_nho { color: @chu_phu; font-size: 8.5pt; font-weight: 700; letter-spacing: 1px; }
#chu_phu { color: @chu_phu; }
#canh_bao { color: @canh_bao; font-size: 9.5pt; }
#cau_hoi { font-size: 16pt; font-weight: 600; }
#so_lieu { font-size: 22pt; font-weight: 700; color: @ca_phe; }

/* ---------- Thẻ ---------- */
#the { background: @the; border: 1px solid @vien; border-radius: 14px; }
#the QLabel { background: transparent; }
#the_chinh { background: @the; border: 2px solid #b9cfea; border-radius: 14px; }
#the_chinh QLabel { background: transparent; }
#ten_ket_luan { font-size: 15pt; font-weight: 700; }
#so_cf { font-size: 24pt; font-weight: 700; color: @ung_ho_chu; }
#doan_van { font-size: 10.5pt; color: @chu; }
#o_xu_ly { background: #faf7f2; border: 1px solid #efe7db; border-radius: 10px; }
#o_xu_ly QLabel { background: transparent; }
#nut_gt_gia_thuyet { background: #f7f3ec; border-radius: 10px; }
#nut_gt_khac { background: transparent; border-bottom: 1px solid #f1ece4; }
#nut_gt_gia_thuyet QLabel, #nut_gt_khac QLabel { background: transparent; }
#buoc_tien { background: #ffffff; border: 1px solid @vien; border-radius: 12px; }
#buoc_tien QLabel { background: transparent; }
#hero {
    border-radius: 16px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2a1d15, stop:0.6 #4a3324, stop:1 #6f4e37);
}
#hero QLabel { background: transparent; color: #ffffff; }
#hero #hero_phu { color: #e9ddcf; font-size: 11pt; }
#hero #hero_the { color: @vang_latte; font-size: 9.5pt; font-weight: 600; }
#the_khoe { background: @tot_nhat; border: 1px solid #b9dcc4; border-radius: 14px; }
#the_khoe QLabel { background: transparent; }
#hop_why { background: #f4f8fd; border: 1px solid #cddcef; border-radius: 12px; }
#hop_why QLabel { background: transparent; }
#the_luat { background: #ffffff; border: 1px solid #dbe5f1; border-radius: 10px; }
#the_luat QLabel { background: transparent; }
#dong_cau_hoi { background: transparent; border: none; border-bottom: 1px solid #efe9df; }
#dong_cau_hoi[da_chon="true"] { background: #fbf6ef; }

/* ---------- Nút ---------- */
QPushButton {
    background: @the; border: 1px solid @vien_dam; border-radius: 8px;
    padding: 8px 16px;
}
QPushButton:hover { background: #f3ede4; }
QPushButton:pressed { background: #ebe3d7; }
QPushButton:disabled { color: #b1a79c; }
QPushButton#chinh {
    background: @ca_phe; color: #ffffff; border: none; font-weight: 600; padding: 10px 22px;
}
QPushButton#chinh:hover { background: @ca_phe_dam; }
QPushButton#chinh:disabled { background: #bfae9e; }
QPushButton#phu_nhe { background: transparent; border: none; color: @ca_phe; font-weight: 600; padding: 6px 8px; }
QPushButton#phu_nhe:hover { color: @ca_phe_dam; text-decoration: underline; }
QPushButton#phu_nhe:checked { color: @ung_ho_chu; }
QPushButton#the_bo_phan {
    text-align: left; padding: 16px 18px; border: 2px solid @vien; border-radius: 14px;
    background: @the; font-size: 11pt;
}
QPushButton#the_bo_phan:hover { border-color: @vang_latte; }
QPushButton#the_bo_phan:checked { border: 2px solid @ca_phe; background: @kem_dam; }
QPushButton#the_bo_phan QLabel { background: transparent; }
QPushButton#tra_loi { font-size: 11pt; font-weight: 600; padding: 14px 6px; border-radius: 10px; }
QPushButton#seg {
    background: transparent; border: none; border-radius: 8px; padding: 8px 16px;
    color: @chu_phu; font-weight: 600;
}
QPushButton#seg:hover { background: #f3ede4; }
QPushButton#seg:checked { background: @kem_dam; color: @ca_phe; }
QPushButton#chon_muc { padding: 5px 6px; border-radius: 6px; font-size: 9pt; background: #faf8f5; }
"""

for _k, (_nen, _chu, _vien) in MAU_MUC.items():
    _QSS += (
        f'QPushButton#tra_loi[muc="{_k}"] {{ background: {_nen}; color: {_chu}; border: 1px solid {_vien}; }}\n'
        f'QPushButton#tra_loi[muc="{_k}"]:hover {{ border: 2px solid {MAU["chu"]}; }}\n'
        f'QPushButton#chon_muc[muc="{_k}"]:checked {{ background: {_nen}; color: {_chu}; '
        f'border: 1px solid {_vien}; font-weight: 700; }}\n'
    )

_QSS += """
/* ---------- Tab, bảng, ô nhập ---------- */
QTabWidget::pane { border: none; }
QTabBar::tab {
    background: transparent; padding: 8px 14px; color: @chu_phu; font-weight: 600;
    border: none; border-bottom: 3px solid transparent;
}
QTabBar::tab:selected { color: @ca_phe; border-bottom: 3px solid @ca_phe; }
QTabBar::tab:hover { color: @chu; }
QTableWidget {
    background: @the; border: 1px solid @vien; border-radius: 10px;
    gridline-color: #efe9df; selection-background-color: #f1e6d8; selection-color: @chu;
}
QTableWidget { alternate-background-color: #fbf8f4; }
QHeaderView::section {
    background: #f6f1ea; border: none; border-bottom: 1px solid @vien;
    padding: 8px; font-weight: 600; color: @chu_phu;
}
QLineEdit, QComboBox {
    background: #ffffff; border: 1px solid @vien_dam; border-radius: 8px; padding: 7px 10px;
}
QLineEdit:focus, QComboBox:focus { border: 1px solid @ca_phe; }
QComboBox QAbstractItemView { background: #ffffff; selection-background-color: @kem_dam; selection-color: @chu; }
QPlainTextEdit#ma, QTextBrowser {
    font-family: Consolas, "Courier New"; font-size: 9.5pt;
    background: #fbfaf7; border: 1px solid @vien; border-radius: 10px; padding: 6px;
}
QTextBrowser { font-family: "Segoe UI"; font-size: 10pt; }
QListWidget { background: transparent; border: none; }
QListWidget::item { padding: 8px 4px; border-bottom: 1px solid #f0ebe3; }
QListWidget::item:selected { background: @kem_dam; color: @chu; }

/* ---------- Cuộn ---------- */
QScrollArea { background: transparent; border: none; }
QScrollArea > QWidget > QWidget { background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #d4c8b8; border-radius: 4px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #bfae9a; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: #d4c8b8; border-radius: 4px; min-width: 30px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }
QSplitter::handle { background: transparent; }
QDialog { background: @nen; }
QStatusBar { background: #ede6db; color: @chu_phu; border-top: 1px solid @vien; }
QStatusBar QLabel { background: transparent; color: @chu_phu; font-size: 9pt; padding: 0 8px; }
#logo_khung { background: @vang_latte; border-radius: 10px; }
"""


def stylesheet() -> str:
    qss = _QSS
    for ten in sorted(MAU, key=len, reverse=True):   # thay khóa dài trước (ca_phe_dam trước ca_phe)
        qss = qss.replace(f"@{ten}", MAU[ten])
    return qss
