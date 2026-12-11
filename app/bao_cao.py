"""Tạo báo cáo chẩn đoán dạng HTML (xem trong ứng dụng hoặc lưu ra tệp)."""
from __future__ import annotations

from datetime import datetime
from html import escape

from gui_theme import MAU
from prolog_bridge import ChuKy, HeChuyenGia, KetLuan


def tinh_lai(hcg: HeChuyenGia, muc: dict) -> tuple[list[KetLuan], list[KetLuan], list[ChuKy]]:
    tra_loi = {f: float(cf) for f, cf in muc["tra_loi"]}
    if muc["che_do"] == "tien":
        kq = hcg.suy_dien_tien(tra_loi, muc.get("chien_luoc") or "uu_tien")
        return kq.ket_luan, kq.da_xet, kq.chu_ky
    tt = hcg.chan_doan_buoc(muc.get("bo_phan", []), tra_loi)
    return tt.ket_luan, tt.da_xet, []


def nhan_tra_loi(hcg: HeChuyenGia, cf: float) -> str:
    for _, n, c in hcg.muc_tra_loi:
        if abs(c - cf) < 1e-9:
            return n
    return f"{cf:+.2f}"


def tao_html(hcg: HeChuyenGia, muc: dict) -> str:
    ket_luan, da_xet, chu_ky = tinh_lai(hcg, muc)
    e = escape
    tg = datetime.fromisoformat(muc["thoi_gian"]).strftime("%H:%M ngày %d/%m/%Y")
    if muc["che_do"] == "tien":
        phuong_phap = f"Suy diễn tiến – chiến lược: {hcg.chien_luoc.get(muc.get('chien_luoc'), '')}"
    else:
        bp = ", ".join(t.split(":")[0] for b, t in hcg.bo_phan if b in muc.get("bo_phan", []))
        phuong_phap = "Suy diễn lùi (hỏi đáp)" + (f" – bộ phận: {bp}" if bp else "")

    h = [f"""<html><head><meta charset="utf-8"><title>Báo cáo chẩn đoán</title>
<style>
body {{ font-family: 'Segoe UI', Arial, sans-serif; color: {MAU['chu']}; max-width: 900px;
       margin: 24px auto; line-height: 1.45; }}
h1 {{ color: {MAU['ca_phe']}; margin-bottom: 4px; }}
h2 {{ color: {MAU['ca_phe']}; border-bottom: 2px solid {MAU['vien']}; padding-bottom: 4px; margin-top: 28px; }}
h3 {{ margin-bottom: 4px; }}
.phu {{ color: {MAU['chu_phu']}; }}
table {{ border-collapse: collapse; width: 100%; margin: 8px 0; }}
th, td {{ border: 1px solid {MAU['vien']}; padding: 6px 8px; text-align: left; vertical-align: top; }}
th {{ background: #f6f1ea; }}
pre {{ background: #fbfaf7; border: 1px solid {MAU['vien']}; padding: 10px; font-size: 9pt;
       white-space: pre-wrap; }}
.ket_luan {{ border: 1px solid {MAU['vien']}; border-radius: 10px; padding: 4px 16px 12px; margin: 12px 0; }}
.canh_bao {{ color: {MAU['canh_bao']}; font-size: 9pt; }}
</style></head><body>
<h1>☕ Báo cáo chẩn đoán dịch hại cây cà phê</h1>
<div class="phu">Thời gian: {e(tg)} · Phương pháp: {e(phuong_phap)}</div>
<h2>1. Kết luận</h2>"""]

    if ket_luan:
        for i, kl in enumerate(ket_luan, 1):
            h.append(f"""<div class="ket_luan">
<h3>{i}. {e(kl.ten)}</h3>
<div><b>Độ chắc chắn:</b> CF = {kl.cf:.2f} ({e(kl.muc_do)})</div>
<p>{e(kl.mo_ta)}</p>
<div><b>Biện pháp canh tác:</b> {e(kl.canh_tac)}</div>
<div><b>Thuốc (tham khảo):</b> {e(kl.thuoc)}</div>
<div class="canh_bao">⚠ Đối chiếu Danh mục thuốc BVTV được phép sử dụng hiện hành và dùng theo nhãn.</div>
</div>""")
    else:
        h.append("<p><b>✅ Không phát hiện dịch hại.</b> Cây khỏe mạnh hoặc chưa đủ bằng chứng "
                 "để kết luận (mọi giả thuyết có CF &lt; 0.2).</p>")

    h.append("<h2>2. Dữ liệu đầu vào</h2><table><tr><th>#</th><th>Quan sát</th><th>Trả lời</th><th>CF</th></tr>")
    for i, (f, cf) in enumerate(muc["tra_loi"], 1):
        ch = hcg.cau_hoi.get(f)
        h.append(f"<tr><td>{i}</td><td>{e(ch.noi_dung if ch else f)}</td>"
                 f"<td>{e(nhan_tra_loi(hcg, float(cf)))}</td><td>{float(cf):+.2f}</td></tr>")
    h.append("</table>")

    h.append("<h2>3. Tất cả giả thuyết đã xét</h2><table><tr><th>Giả thuyết</th><th>CF</th><th>Mức độ</th></tr>")
    for kl in da_xet:
        h.append(f"<tr><td>{e(kl.ten)}</td><td>{kl.cf:+.3f}</td><td>{e(kl.muc_do)}</td></tr>")
    h.append("</table>")

    if chu_ky:
        h.append("<h2>4. Vết suy diễn tiến</h2><table><tr><th>Chu kỳ</th><th>Tập xung đột</th>"
                 "<th>Luật chọn</th><th>Kết luận</th><th>CF trước</th><th>Đóng góp</th><th>CF sau</th></tr>")
        for c in chu_ky:
            h.append(f"<tr><td>{c.so}</td><td>{{{e(c.tap_xung_dot)}}}</td><td>{e(c.luat)}</td>"
                     f"<td>{e(c.ket_luan)}</td><td>{c.cf_truoc:+.2f}</td><td>{c.dong_gop:+.2f}</td>"
                     f"<td>{c.cf_sau:+.2f}</td></tr>")
        h.append("</table>")

    so = 5 if chu_ky else 4
    h.append(f"<h2>{so}. Giải thích (HOW)</h2>")
    da_ket_luan = {k.id for k in ket_luan}
    bi_loai = [k for k in da_xet if k.id not in da_ket_luan and abs(k.cf) > 1e-9]
    for kl in ket_luan:
        h.append(f"<h3>{e(kl.ten)}</h3><pre>{e(chr(10).join(kl.how))}</pre>")
    if bi_loai:
        h.append("<p class='phu'>Các giả thuyết có bằng chứng nhưng không đạt ngưỡng CF ≥ 0.2:</p>")
        for kl in bi_loai:
            h.append(f"<h3>{e(kl.ten)} (bị loại)</h3><pre>{e(chr(10).join(kl.how))}</pre>")
    if not ket_luan and not bi_loai:
        h.append("<p>Không luật chẩn đoán nào được kích hoạt với dữ liệu đã cung cấp.</p>")

    h.append("<p class='phu'><i>Báo cáo do Hệ chuyên gia chẩn đoán dịch hại cây cà phê tạo ra. "
             "Kết quả chỉ mang tính tham khảo, không thay thế ý kiến của cán bộ bảo vệ thực vật.</i></p>"
             "</body></html>")
    return "\n".join(h)
