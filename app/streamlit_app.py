"""Giao diện web – Hệ chuyên gia chẩn đoán dịch hại cây cà phê.

Chạy (từ thư mục ca_phe_es):
    streamlit run app/streamlit_app.py

Hai chế độ:
  • Hỏi đáp        – suy diễn LÙI (goal-driven): hệ thống hỏi từng câu cần thiết.
  • Chọn triệu chứng – suy diễn TIẾN (data-driven): người dùng khai báo trước các
                     triệu chứng, hệ thống suy ra mọi điều có thể.

Giao diện chỉ hiển thị và thu thập dữ liệu. Mọi suy diễn do Prolog thực hiện
(xem prolog/engine.pl). Trạng thái phiên được giữ trong st.session_state.
"""
from __future__ import annotations

import streamlit as st

from prolog_bridge import HeChuyenGia, KetLuan

st.set_page_config(page_title="Chẩn đoán dịch hại cà phê", page_icon="☕", layout="centered")


@st.cache_resource
def tai_he_chuyen_gia() -> HeChuyenGia:
    return HeChuyenGia()


hcg = tai_he_chuyen_gia()

CHE_DO_LUI = "Hỏi đáp (suy diễn lùi)"
CHE_DO_TIEN = "Chọn triệu chứng (suy diễn tiến)"
NHOM_CAU_HOI = {
    "la": "🍃 Lá",
    "canh_qua": "🌿 Cành, quả",
    "re": "🌱 Rễ, toàn cây",
    "dieu_kien": "☁ Điều kiện canh tác",
}
NHAN_KHONG_RO = next(n for _, n, cf in hcg.muc_tra_loi if cf == 0.0)
CF_THEO_NHAN = {n: cf for _, n, cf in hcg.muc_tra_loi}

# ------------------------------------------------------------------
# Trạng thái phiên
# ------------------------------------------------------------------
ss = st.session_state
ss.setdefault("giai_doan", "sang_loc")   # suy diễn lùi: "sang_loc" | "chan_doan"
ss.setdefault("bo_phan", [])
ss.setdefault("tra_loi", {})            # suy diễn lùi: sự kiện -> CF (giữ thứ tự)
ss.setdefault("tien_thu_tu", [])        # suy diễn tiến: thứ tự sự kiện được khai báo
ss.setdefault("tien_da_chay", False)
for _f in hcg.cau_hoi:                  # giá trị mặc định của các ô khai báo (suy diễn tiến)
    ss.setdefault(f"ft_{_f}", NHAN_KHONG_RO)


def bat_dau_lai():
    ss.giai_doan = "sang_loc"
    ss.bo_phan = []
    ss.tra_loi = {}


def bat_dau_chan_doan(bo_phan: list[str]):
    ss.bo_phan = bo_phan
    ss.tra_loi = {}
    ss.giai_doan = "chan_doan"


def ghi_tra_loi(su_kien: str, cf: float):
    ss.tra_loi[su_kien] = cf


def quay_lai():
    if ss.tra_loi:
        ss.tra_loi.popitem()            # bỏ câu trả lời gần nhất
    else:
        ss.giai_doan = "sang_loc"


def tien_cap_nhat_thu_tu(su_kien: str):
    """Sự kiện vừa đổi được đưa xuống cuối = dữ liệu mới nhất (cho chiến lược recency)."""
    if su_kien in ss.tien_thu_tu:
        ss.tien_thu_tu.remove(su_kien)
    ss.tien_thu_tu.append(su_kien)


def tien_xoa_het():
    for f in hcg.cau_hoi:
        ss[f"ft_{f}"] = NHAN_KHONG_RO
    ss.tien_thu_tu = []
    ss.tien_da_chay = False


def tien_chay():
    ss.tien_da_chay = True


def nhan_tra_loi(cf: float) -> str:
    for _, nhan, c in hcg.muc_tra_loi:
        if abs(c - cf) < 1e-9:
            return nhan
    return f"{cf:+.2f}"


# ------------------------------------------------------------------
# Thành phần hiển thị dùng chung
# ------------------------------------------------------------------
def the_ket_luan(kl: KetLuan, thu_tu: int):
    with st.container(border=True):
        st.markdown(f"### {thu_tu}. {kl.ten}")
        st.progress(max(0.0, min(kl.cf, 1.0)),
                    text=f"Độ chắc chắn CF = {kl.cf:.2f} ({kl.muc_do})")
        st.write(kl.mo_ta)
        st.markdown(f"**🌱 Biện pháp canh tác:** {kl.canh_tac}")
        st.markdown(f"**🧪 Thuốc (tham khảo):** {kl.thuoc}")
        st.caption("⚠ Đối chiếu Danh mục thuốc BVTV được phép sử dụng hiện hành và dùng theo nhãn.")
        with st.expander("Giải thích: hệ thống suy ra kết luận này như thế nào? (HOW)"):
            st.code("\n".join(kl.how), language=None, wrap_lines=True)


def hien_ket_qua(ket_luan: list[KetLuan], da_xet: list[KetLuan], chi_tiet: bool):
    if ket_luan:
        for i, kl in enumerate(ket_luan, 1):
            the_ket_luan(kl, i)
    else:
        st.success("✅ Không phát hiện dịch hại. Cây khỏe mạnh hoặc chưa đủ bằng chứng để kết luận.")
        st.write("Nếu cây vẫn có biểu hiện bất thường, hãy cung cấp thêm thông tin "
                 "hoặc liên hệ cán bộ bảo vệ thực vật địa phương.")

    if chi_tiet:
        st.divider()
        st.markdown("#### Tất cả giả thuyết đã xét")
        st.dataframe(
            [{"Giả thuyết": k.ten, "CF": round(k.cf, 3), "Mức độ": k.muc_do} for k in da_xet],
            hide_index=True, width="stretch",
        )
        da_ket_luan = {x.id for x in ket_luan}
        for k in da_xet:
            if k.id not in da_ket_luan:
                with st.expander(f"HOW – {k.ten} (CF = {k.cf:.2f})"):
                    st.code("\n".join(k.how), language=None, wrap_lines=True)


# ------------------------------------------------------------------
# Thanh bên
# ------------------------------------------------------------------
with st.sidebar:
    st.header("☕ Giới thiệu")
    st.write(
        "Hệ chuyên gia dựa trên luật, dùng **hệ số chắc chắn (CF – Stanford/MYCIN)** "
        "để chẩn đoán 7 loại dịch hại phổ biến trên cây cà phê."
    )
    che_do = st.radio("Chế độ suy diễn", [CHE_DO_LUI, CHE_DO_TIEN], key="che_do")
    st.caption(
        "**Suy diễn lùi:** bắt đầu từ giả thuyết, chỉ hỏi những câu cần để chứng minh nó."
        if che_do == CHE_DO_LUI else
        "**Suy diễn tiến:** bắt đầu từ dữ liệu bạn khai báo, áp dụng luật cho tới khi "
        "không suy ra thêm được gì."
    )
    st.caption(f"Cơ sở tri thức: {len(hcg.chan_doan)} kết luận · {len(hcg.cau_hoi)} câu hỏi")
    with st.expander("Thang trả lời → CF"):
        for _, nhan, cf in hcg.muc_tra_loi:
            st.write(f"{nhan}: **{cf:+.1f}**")
    chi_tiet = st.toggle("Hiển thị chi tiết suy diễn", value=False,
                         help="Hiện CF của mọi giả thuyết và giải thích HOW đầy đủ.")
    st.divider()
    if che_do == CHE_DO_LUI:
        st.button("🔄 Chẩn đoán lại từ đầu", on_click=bat_dau_lai, width="stretch")
    else:
        st.button("🔄 Xóa mọi triệu chứng đã chọn", on_click=tien_xoa_het, width="stretch")
    st.caption("Kết quả chỉ mang tính tham khảo, không thay thế ý kiến của cán bộ bảo vệ thực vật.")

st.title("☕ Chẩn đoán dịch hại cây cà phê")


# ------------------------------------------------------------------
# CHẾ ĐỘ 1: hỏi đáp – suy diễn lùi
# ------------------------------------------------------------------
def trang_suy_dien_lui():
    # Giai đoạn 1: câu hỏi sàng lọc
    if ss.giai_doan == "sang_loc":
        st.subheader("Bước 1. Bộ phận nào của cây có biểu hiện bất thường?")
        st.write("Chọn một hoặc nhiều bộ phận. Nếu không chắc, hãy để trống để hệ thống xét tất cả.")
        chon = [b for b, ten in hcg.bo_phan if st.checkbox(ten, key=f"bp_{b}")]
        st.button("Bắt đầu chẩn đoán ▶", type="primary",
                  on_click=bat_dau_chan_doan, args=(chon,))
        return

    # Giai đoạn 2: hỏi – suy diễn
    tt = hcg.chan_doan_buoc(ss.bo_phan, ss.tra_loi)
    if not tt.xong:
        so_cau = len(ss.tra_loi) + 1
        ch = tt.cau_hoi
        st.subheader(f"Bước 2. Câu hỏi {so_cau}")
        st.progress(min(so_cau / len(hcg.cau_hoi), 1.0),
                    text="Hệ thống chỉ hỏi những câu cần thiết cho giả thuyết đang xét")
        st.markdown(f"#### {ch.noi_dung}")

        cot = st.columns(len(hcg.muc_tra_loi))
        for c, (k, nhan, cf) in zip(cot, hcg.muc_tra_loi):
            c.button(nhan, key=f"tl_{ch.id}_{k}", width="stretch",
                     type="primary" if cf > 0 else "secondary",
                     on_click=ghi_tra_loi, args=(ch.id, cf))

        with st.expander("❓ Tại sao hỏi câu này?"):
            st.code("\n".join(tt.why), language=None, wrap_lines=True)

        st.button("← Quay lại câu trước", on_click=quay_lai)

        if ss.tra_loi:
            with st.expander(f"Các câu đã trả lời ({len(ss.tra_loi)})"):
                for f, cf in ss.tra_loi.items():
                    st.write(f"- {hcg.cau_hoi[f].nhan}: **{nhan_tra_loi(cf)}**")
        return

    # Giai đoạn 3: kết quả
    st.subheader("Kết quả chẩn đoán")
    st.caption(f"Đã trả lời {len(ss.tra_loi)} câu hỏi.")
    hien_ket_qua(tt.ket_luan, tt.da_xet, chi_tiet)

    with st.expander(f"Các câu đã trả lời ({len(ss.tra_loi)})"):
        for f, cf in ss.tra_loi.items():
            st.write(f"- {hcg.cau_hoi[f].nhan}: **{nhan_tra_loi(cf)}**")

    c1, c2 = st.columns(2)
    c1.button("← Sửa câu trả lời cuối", on_click=quay_lai, width="stretch")
    c2.button("🔄 Chẩn đoán cây khác", on_click=bat_dau_lai, type="primary", width="stretch")


# ------------------------------------------------------------------
# CHẾ ĐỘ 2: chọn triệu chứng – suy diễn tiến
# ------------------------------------------------------------------
def trang_suy_dien_tien():
    st.subheader("Khai báo những gì bạn quan sát được")
    st.write("Chỉ cần đánh dấu những mục bạn biết; mục để **"
             f"{NHAN_KHONG_RO}** sẽ không được đưa vào bộ nhớ làm việc.")

    nhan_cac_muc = [n for _, n, _ in hcg.muc_tra_loi]
    tabs = st.tabs(list(NHOM_CAU_HOI.values()))
    for tab, nhom in zip(tabs, NHOM_CAU_HOI):
        with tab:
            for ch in (c for c in hcg.cau_hoi.values() if c.nhom == nhom):
                st.radio(ch.noi_dung, nhan_cac_muc,
                         key=f"ft_{ch.id}", horizontal=True,
                         on_change=tien_cap_nhat_thu_tu, args=(ch.id,))

    # Dữ liệu ban đầu theo thứ tự khai báo (sự kiện đổi sau cùng = mới nhất)
    tra_loi = {}
    for f in ss.tien_thu_tu:
        cf = CF_THEO_NHAN[ss[f"ft_{f}"]]
        if cf != 0.0:
            tra_loi[f] = cf

    st.divider()
    c1, c2 = st.columns([2, 1])
    ten_cl = c1.selectbox("Chiến lược giải quyết xung đột", list(hcg.chien_luoc.values()),
                          key="chien_luoc")
    chien_luoc = next(k for k, v in hcg.chien_luoc.items() if v == ten_cl)
    c2.markdown(f"<div style='padding-top:2rem'>Đã khai báo: <b>{len(tra_loi)}</b> sự kiện</div>",
                unsafe_allow_html=True)
    st.button("Suy diễn tiến ▶", type="primary", on_click=tien_chay)

    if not ss.tien_da_chay:
        return
    if not tra_loi:
        st.info("Hãy khai báo ít nhất một triệu chứng hoặc điều kiện rồi bấm **Suy diễn tiến**.")
        return

    kq = hcg.suy_dien_tien(tra_loi, chien_luoc)

    st.subheader("Kết quả chẩn đoán")
    st.caption(f"Suy diễn tiến từ {len(tra_loi)} sự kiện, "
               f"{len(kq.chu_ky)} lần kích hoạt luật · chiến lược: {hcg.chien_luoc[chien_luoc]}.")
    hien_ket_qua(kq.ket_luan, kq.da_xet, chi_tiet)

    with st.expander("🔁 Vết suy diễn tiến: chu trình Khớp → Giải quyết xung đột → Kích hoạt",
                     expanded=chi_tiet):
        if kq.chu_ky:
            st.dataframe(
                [{"Chu kỳ": c.so,
                  "Tập xung đột": "{" + c.tap_xung_dot + "}",
                  "Luật chọn": c.luat,
                  "Kết luận": c.ket_luan,
                  "CF trước": round(c.cf_truoc, 3),
                  "CF luật × vế trái": round(c.dong_gop, 3),
                  "CF sau": round(c.cf_sau, 3)} for c in kq.chu_ky],
                hide_index=True, width="stretch",
            )
        st.code("\n".join(kq.vet), language=None, wrap_lines=True)


if che_do == CHE_DO_LUI:
    trang_suy_dien_lui()
else:
    trang_suy_dien_tien()
