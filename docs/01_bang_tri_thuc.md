# Bảng tri thức — Hệ chuyên gia chẩn đoán dịch hại cây cà phê

> **Trạng thái:** Bản nháp v0.1. Thực hiện giai đoạn *Rapid Prototype* (Chương 5).
> Tri thức được tổng hợp theo hiểu biết phổ biến về bảo vệ thực vật cây cà phê. Danh sách dịch hại lấy theo bộ dữ liệu đã dùng ở dự án Computer Vision.
> Các **hệ số CF là ước lượng ban đầu của kỹ sư tri thức**, chưa được chuyên gia kiểm định.
> Xem mục 8 để biết những phần cần xác minh trước khi đưa vào báo cáo.

---

## 1. Phạm vi bài toán

- **Miền bài toán (problem domain):** bảo vệ thực vật cho cây cà phê.
- **Miền tri thức (knowledge domain):** nhận diện 7 loại dịch hại phổ biến dựa trên triệu chứng quan sát được bằng mắt và điều kiện canh tác. Hệ đưa ra kết luận kèm độ chắc chắn (CF) và đề xuất cách xử lý.
- **Người dùng:** nông dân và cán bộ khuyến nông.

| Mã Prolog | Tên tiếng Việt | Tên trong dataset | Tác nhân | Loại |
|---|---|---|---|---|
| `gi_sat` | Bệnh gỉ sắt | Rust | Nấm *Hemileia vastatrix* | Bệnh nấm |
| `than_thu` | Bệnh thán thư (khô cành khô quả) | Anthracnose | Nấm *Colletotrichum* spp. | Bệnh nấm |
| `nam_hong` | Bệnh nấm hồng | Corticium | Nấm *Corticium salmonicolor* (*Erythricium salmonicolor*) | Bệnh nấm |
| `phoma` | Bệnh khô đầu cành, cháy lá do Phoma | Phoma | Nấm *Phoma* spp. (*P. costaricensis*) | Bệnh nấm |
| `rep_sap` | Rệp sáp | Mealy | Rệp sáp *Planococcus* spp. | Côn trùng |
| `sau_duc_la` | Sâu đục lá (leaf miner) | Miner | Sâu non bộ cánh vảy (*Leucoptera* spp.) | Côn trùng |
| `tuyen_trung` | Tuyến trùng hại rễ | Nematode | *Pratylenchus coffeae*, *Meloidogyne* spp. | Tuyến trùng |
| `thieu_dinh_duong` | Vàng lá sinh lý (nghi thiếu dinh dưỡng) | — | Không phải dịch hại | Kết luận phụ |

Nếu không kết luận nào đạt ngưỡng CF ≥ 0.2, hệ trả lời **"Không phát hiện dịch hại"**, tương ứng nhãn *Healthy* trong dataset.

> Kết luận phụ `thieu_dinh_duong` được thêm vào để hệ **phân biệt** được với tuyến trùng, vì cả hai đều làm vàng lá. Đây là tình huống thực tế hay gặp nhất khi chẩn đoán nhầm.

---

## 2. Các sự kiện quan sát (câu hỏi hệ thống hỏi người dùng)

### 2.1 Thang trả lời → CF của sự kiện

Theo Chương 4, CF(fact) ∈ [-1, 1].

| Người dùng chọn | CF |
|---|---|
| Chắc chắn có | 1.0 |
| Có lẽ có | 0.6 |
| Không rõ | 0.0 |
| Có lẽ không | -0.6 |
| Chắc chắn không | -1.0 |

### 2.2 Triệu chứng trên lá

| Mã | Câu hỏi |
|---|---|
| `la_dom_vang_mat_tren` | Mặt trên lá có các đốm màu vàng nhạt không? |
| `la_bot_vang_cam_mat_duoi` | Lật mặt dưới lá: có lớp bột màu vàng cam (quệt tay thấy dính bột) không? |
| `la_vet_nau` | Trên lá có vết hoặc mảng màu nâu (mô lá chết) không? |
| `la_dom_nau_vong_dong_tam` | Vết nâu trên lá có các vòng đồng tâm hoặc chấm đen li ti trên vết bệnh không? |
| `la_bieu_bi_phong` | Vết nâu có lớp biểu bì phồng lên như bọng, bóc ra thấy sâu non nhỏ hoặc phân đen không? |
| `la_non_bien_dang_den` | Lá non, đọt non bị đen, cong queo, biến dạng không? |
| `la_vang_toan_cay` | Lá vàng đồng loạt trên toàn cây (không chỉ vài lá già) không? |
| `la_rung_nhieu` | Lá rụng nhiều bất thường, cành trơ trụi không? |
| `muoi_den` | Lá hoặc quả có lớp muội đen như bồ hóng phủ bên ngoài không? |
| `sap_trang` | Có khối sáp trắng như bông ở chùm quả, cuống quả, kẽ lá hoặc chồi non không? |
| `kien_nhieu` | Có nhiều kiến bò trên cây (chùm quả, chồi non) không? |

### 2.3 Triệu chứng trên cành và quả

| Mã | Câu hỏi |
|---|---|
| `canh_to_trang_hong` | Trên cành (thường ở mặt dưới, gần chùm quả) có lớp tơ nấm trắng bạc như mạng nhện hoặc màu hồng không? |
| `canh_kho_tu_ngon` | Cành khô dần từ đầu ngọn vào trong không? |
| `canh_kho_ca_canh` | Lá trên một cành héo vàng rồi cả cành khô, lá khô vẫn bám trên cành không? |
| `qua_vet_lom_nau_den` | Quả có vết lõm màu nâu đen không? |
| `qua_kho_den_chum` | Cả chùm quả khô đen, thối nhưng vẫn bám trên cành không? |
| `qua_non_rung` | Quả non rụng nhiều không? |

### 2.4 Triệu chứng ở rễ và toàn cây

| Mã | Câu hỏi |
|---|---|
| `cay_coi_cham_lon` | Cây cằn cỗi, chậm lớn, lá nhỏ hơn cây bên cạnh không? |
| `re_thoi_it_re_to` | Đào gốc kiểm tra: rễ tơ thối, ít rễ tơ, rễ chuyển nâu đen không? |
| `re_u_sung` | Rễ có các u sưng nhỏ không? |
| `re_sap_trang` | Rễ có sáp trắng bám quanh không? |
| `benh_theo_o` | Cây bệnh tập trung thành từng khoảnh (ổ) trong vườn không? |

### 2.5 Điều kiện canh tác và thời tiết

| Mã | Câu hỏi |
|---|---|
| `mua_mua` | Hiện đang mùa mưa hoặc mưa nhiều ngày liên tiếp không? |
| `mua_kho` | Hiện đang mùa khô, nắng hạn kéo dài không? |
| `vuon_ram_rap` | Vườn rậm rạp, ít tỉa cành, thiếu thông thoáng không? |
| `khong_che_bong` | Vườn không có cây che bóng, nắng gắt không? |
| `vung_cao_lanh_gio` | Vườn ở vùng cao (trên khoảng 1000 m), trời lạnh, gió mạnh không? |
| `ca_phe_che` | Giống đang trồng là cà phê chè (Arabica) không? |
| `dat_tai_canh` | Vườn trồng lại (tái canh) trên đất cà phê cũ, hoặc đất thoát nước kém không? |
| `cay_sai_qua_suy` | Cây mang nhiều quả, thiếu phân, suy kiệt không? |

Tổng cộng có **30 sự kiện quan sát**.

---

## 3. Tập luật (production rules) có hệ số chắc chắn

Ký hiệu: `∧` = AND (lấy min), `NOT A` có CF = −CF(A).
Thứ tự điều kiện trong vế trái được sắp: **triệu chứng đặc trưng trước, điều kiện môi trường sau**. Khi min đã ≤ 0.2, máy suy diễn dừng sớm và không hỏi các điều kiện còn lại.
Theo MYCIN, một luật chỉ được kích hoạt khi **CF của vế trái > 0.2**.

### 3.1 Luật trung gian (tạo giả thuyết trung gian, minh họa chuỗi suy diễn nhiều tầng)

| Luật | IF | THEN | CF luật |
|---|---|---|---|
| R01 | `mua_mua` ∧ `vuon_ram_rap` | `dk_nam_benh` (điều kiện thuận lợi cho nấm) | 0.9 |
| R02 | `mua_mua` | `dk_nam_benh` | 0.6 |
| R03 | `mua_kho` ∧ `khong_che_bong` | `dk_con_trung` (điều kiện thuận lợi cho côn trùng) | 0.9 |
| R04 | `mua_kho` | `dk_con_trung` | 0.6 |
| R05 | `re_thoi_it_re_to` | `hai_re` (rễ bị hại) | 0.8 |
| R06 | `re_u_sung` | `hai_re` | 0.9 |
| R07 | NOT `re_thoi_it_re_to` ∧ NOT `re_u_sung` | `hai_re` | **−0.8** |
| R08 | `la_vang_toan_cay` ∧ `cay_coi_cham_lon` | `suy_toan_cay` | 0.8 |

### 3.2 Luật chẩn đoán

| Luật | IF | THEN | CF luật |
|---|---|---|---|
| **Gỉ sắt** | | | |
| R10 | `la_bot_vang_cam_mat_duoi` | `gi_sat` | 0.9 |
| R11 | `la_dom_vang_mat_tren` ∧ `la_rung_nhieu` | `gi_sat` | 0.5 |
| R12 | `la_dom_vang_mat_tren` ∧ `ca_phe_che` ∧ `dk_nam_benh` | `gi_sat` | 0.4 |
| **Thán thư** | | | |
| R20 | `la_vet_nau` ∧ `la_dom_nau_vong_dong_tam` | `than_thu` | 0.7 |
| R21 | `qua_vet_lom_nau_den` | `than_thu` | 0.8 |
| R22 | `canh_kho_tu_ngon` ∧ `cay_sai_qua_suy` | `than_thu` | 0.6 |
| R23 | `la_vet_nau` ∧ `dk_nam_benh` | `than_thu` | 0.3 |
| **Nấm hồng** | | | |
| R30 | `canh_to_trang_hong` | `nam_hong` | 0.95 |
| R31 | `qua_kho_den_chum` ∧ `canh_kho_ca_canh` | `nam_hong` | 0.7 |
| R32 | `qua_kho_den_chum` ∧ `dk_nam_benh` | `nam_hong` | 0.5 |
| **Phoma** | | | |
| R40 | `la_non_bien_dang_den` ∧ `vung_cao_lanh_gio` | `phoma` | 0.8 |
| R41 | `la_non_bien_dang_den` ∧ `canh_kho_tu_ngon` | `phoma` | 0.6 |
| R42 | `la_vet_nau` ∧ `vung_cao_lanh_gio` ∧ `ca_phe_che` | `phoma` | 0.4 |
| **Rệp sáp** | | | |
| R50 | `sap_trang` | `rep_sap` | 0.85 |
| R51 | `muoi_den` ∧ `kien_nhieu` | `rep_sap` | 0.7 |
| R52 | `re_sap_trang` | `rep_sap` | 0.9 |
| R53 | `qua_non_rung` ∧ `dk_con_trung` | `rep_sap` | 0.3 |
| **Sâu đục lá** | | | |
| R60 | `la_bieu_bi_phong` | `sau_duc_la` | 0.9 |
| R61 | `la_vet_nau` ∧ `dk_con_trung` | `sau_duc_la` | 0.4 |
| **Tuyến trùng** | | | |
| R70 | `suy_toan_cay` ∧ `hai_re` | `tuyen_trung` | 0.85 |
| R71 | `suy_toan_cay` ∧ `benh_theo_o` ∧ `dat_tai_canh` | `tuyen_trung` | 0.6 |
| R72 | `suy_toan_cay` ∧ NOT `hai_re` | `tuyen_trung` | **−0.7** |
| **Vàng lá sinh lý** | | | |
| R80 | `suy_toan_cay` ∧ NOT `hai_re` | `thieu_dinh_duong` | 0.6 |

Tổng cộng có **8 luật trung gian và 23 luật chẩn đoán**.

### 3.3 Quy tắc tính CF (Stanford, Chương 4)

1. **Vế trái của luật:** CF(A ∧ B) = min(CF(A), CF(B)) và CF(NOT A) = −CF(A).
2. **Lan truyền qua luật:** CF(kết luận) = CF(luật) × CF(vế trái), chỉ tính khi CF(vế trái) > 0.2.
3. **Gộp nhiều luật cùng kết luận:**
   - Cả hai > 0: CF = CF1 + CF2 − CF1·CF2
   - Cả hai < 0: CF = CF1 + CF2 + CF1·CF2
   - Trái dấu: CF = (CF1 + CF2) / (1 − min(|CF1|, |CF2|))
4. **Ngưỡng báo kết luận:** CF ≥ 0.2. Diễn giải mức độ: 0.2–0.4 *có thể*, 0.4–0.7 *khá chắc chắn*, trên 0.7 *rất chắc chắn*.

---

## 4. Các cặp dễ nhầm và câu hỏi phân biệt

Đây là phần thể hiện "tri thức chuyên gia". Ảnh chụp lá thường không đủ để phân biệt các trường hợp này. Hệ chuyên gia phải hỏi thêm.

| Dễ nhầm giữa | Câu hỏi then chốt | Lý do |
|---|---|---|
| Gỉ sắt ↔ các đốm lá khác | Mặt dưới lá có bột vàng cam không? | Bột bào tử vàng cam là dấu hiệu đặc trưng của gỉ sắt |
| Thán thư ↔ Phoma | Lá non có bị đen, biến dạng không? Vườn ở vùng cao, lạnh, gió không? | Phoma tấn công mô non và ưa lạnh, gió. Thán thư có vòng đồng tâm và hại cả quả |
| Thán thư ↔ Sâu đục lá | Bóc vết nâu có thấy sâu non hoặc phân không? | Sâu đục lá ăn mô lá giữa hai lớp biểu bì |
| Tuyến trùng ↔ Thiếu dinh dưỡng | Đào gốc: rễ thối hoặc u sưng không? | Cả hai đều làm vàng lá. Chỉ kiểm tra rễ mới phân biệt được (luật R72, R80) |
| Nấm hồng ↔ Thán thư (khô cành) | Trên cành có lớp tơ trắng hoặc hồng không? | Lớp tơ nấm là đặc trưng của nấm hồng |

---

## 5. Biện pháp xử lý (phần THEN … DO của luật)

> ⚠ Hoạt chất chỉ ghi để **tham khảo**. Phải đối chiếu với *Danh mục thuốc bảo vệ thực vật được phép sử dụng tại Việt Nam* đang hiện hành và dùng theo hướng dẫn trên nhãn.

| Dịch hại | Biện pháp canh tác | Biện pháp hóa học / sinh học (tham khảo) |
|---|---|---|
| Gỉ sắt | Tỉa cành tạo độ thông thoáng; bón phân cân đối; trồng giống kháng bệnh | Thuốc gốc đồng, hexaconazole, propiconazole. Phun khi bệnh chớm xuất hiện đầu mùa mưa |
| Thán thư | Cắt bỏ cành, quả bệnh và tiêu hủy; bón phân đầy đủ, không để cây mang quá nhiều quả | Azoxystrobin + difenoconazole, mancozeb, thuốc gốc đồng |
| Nấm hồng | Cắt bỏ cành bệnh và đốt tiêu hủy; tỉa cành thông thoáng trong mùa mưa | Validamycin, hexaconazole, thuốc gốc đồng, phun tập trung vào cành |
| Phoma | Trồng đai rừng chắn gió; tỉa bỏ đầu cành bị bệnh | Thuốc gốc đồng, azoxystrobin |
| Rệp sáp | Diệt kiến (kiến tha rệp đi lây lan); tỉa chồi vượt; vệ sinh gốc | Dầu khoáng, spirotetramat; bảo vệ thiên địch |
| Sâu đục lá | Trồng cây che bóng; ngắt và tiêu hủy lá bị hại | Thuốc lưu dẫn (ví dụ abamectin), chỉ dùng khi mật độ cao |
| Tuyến trùng | Nhổ bỏ cây bệnh nặng; xử lý đất bằng vôi; luân canh trước khi tái canh; dùng cây giống sạch bệnh | Chế phẩm sinh học (*Trichoderma*, *Paecilomyces*); thuốc đặc trị tuyến trùng theo danh mục |
| Vàng lá sinh lý | Phân tích đất và lá; bón bổ sung N, Zn, Mg… theo kết quả phân tích | — |

---

## 6. Ví dụ suy diễn tay (dùng làm ca kiểm thử cho chương trình sau này)

### Ca 1: Gỉ sắt

Người dùng trả lời:

- `la_bot_vang_cam_mat_duoi`: Có lẽ có (0.6)
- `la_dom_vang_mat_tren`: Chắc chắn có (1.0)
- `la_rung_nhieu`: Có lẽ có (0.6)
- `mua_mua`: Chắc chắn có (1.0)
- `vuon_ram_rap`: Có lẽ có (0.6)
- `ca_phe_che`: Chắc chắn không (−1.0)

Tính toán:

1. **R01:** min(1.0, 0.6) = 0.6, nhân 0.9 được **0.54**.
   **R02:** 1.0 × 0.6 = **0.60**.
   Gộp hai luật: CF(`dk_nam_benh`) = 0.54 + 0.60 − 0.54·0.60 = **0.816**.
2. **R10:** 0.6 × 0.9 = **0.54**.
3. **R11:** min(1.0, 0.6) = 0.6, nhân 0.5 được **0.30**.
4. **R12:** điều kiện thứ hai `ca_phe_che` = −1.0, nên min ≤ 0.2. Máy suy diễn **dừng sớm**, không xét tiếp `dk_nam_benh`, và luật **không kích hoạt**.
5. Gộp R10 và R11: CF(`gi_sat`) = 0.54 + 0.30 − 0.162 = **0.678**.

**Kết luận:** Gỉ sắt, CF ≈ 0.68 (khá chắc chắn).

### Ca 2: Vàng lá nhưng rễ khỏe (minh họa NOT và gộp hai CF trái dấu)

Người dùng trả lời:

- `la_vang_toan_cay`: 1.0
- `cay_coi_cham_lon`: 0.6
- `re_thoi_it_re_to`: −1.0
- `re_u_sung`: −1.0
- `benh_theo_o`: 0.6
- `dat_tai_canh`: 1.0

Tính toán:

1. **R08:** min(1.0, 0.6) × 0.8, được CF(`suy_toan_cay`) = **0.48**.
2. **R05, R06:** vế trái bằng −1.0 nên không kích hoạt.
   **R07:** min(NOT −1, NOT −1) = min(1, 1) = 1, nhân −0.8, được CF(`hai_re`) = **−0.8**.
3. **R70:** min(0.48, −0.8) = −0.8, không kích hoạt.
4. **R71:** min(0.48, 0.6, 1.0) × 0.6 = **0.288**.
5. **R72:** min(0.48, NOT −0.8 = 0.8) × (−0.7) = **−0.336**.
6. Gộp R71 và R72 (trái dấu): (0.288 − 0.336) / (1 − 0.288) = **−0.067**. Tuyến trùng gần như bị bác bỏ.
7. **R80:** min(0.48, 0.8) × 0.6 = **0.288**.

**Kết luận:** Nghi vàng lá sinh lý do thiếu dinh dưỡng, CF ≈ 0.29 (có thể). Tuyến trùng không đủ bằng chứng.

---

## 7. Gợi ý chiến lược hỏi (cho máy suy diễn lùi)

Để không hỏi cả 30 câu, máy suy diễn sẽ làm như sau:

1. **Hỏi sàng lọc trước:** "Bộ phận nào có biểu hiện bất thường?" (lá / cành / quả / rễ và toàn cây). Chỉ xét các giả thuyết liên quan đến bộ phận được chọn.
2. **Thử giả thuyết theo thứ tự ưu tiên:** ưu tiên luật có CF cao và có dấu hiệu đặc trưng (R10, R30, R50, R60). Đây là chiến lược giải quyết xung đột theo độ ưu tiên ở Chương 3.
3. **Không hỏi lại** câu đã có câu trả lời. Các sự kiện trả lời được lưu vào bộ nhớ làm việc (working memory).
4. **Giải thích:**
   - *Why?*: "Tôi hỏi câu này vì đang kiểm tra luật R10: nếu mặt dưới lá có bột vàng cam thì nhiều khả năng là gỉ sắt."
   - *How?*: in ra chuỗi luật đã kích hoạt và CF từng bước, như ở mục 6.

---

## 8. Việc cần xác minh trước khi nộp báo cáo

- [ ] Đối chiếu triệu chứng và điều kiện phát sinh với ít nhất một nguồn có thể trích dẫn: tài liệu của Viện KHKT Nông Lâm nghiệp Tây Nguyên (WASI), quy trình kỹ thuật cà phê của Bộ NN&PTNT, hoặc giáo trình Bệnh cây / Côn trùng nông nghiệp.
- [ ] Xin ý kiến người có chuyên môn (giảng viên nông nghiệp, cán bộ khuyến nông, người trồng cà phê lâu năm) về các hệ số CF. Đây là bước "chuyên gia đánh giá hệ thống" ở Chương 1 và 5.
- [ ] Kiểm tra lại các hoạt chất ở mục 5 với Danh mục thuốc BVTV hiện hành.
- [ ] Xác nhận tên tiếng Việt chuẩn của nhãn *Miner* (sâu đục lá hay sâu vẽ bùa) và tác nhân *Phoma* trên cà phê ở Việt Nam.
