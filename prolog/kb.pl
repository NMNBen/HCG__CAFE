/*  kb.pl — CƠ SỞ TRI THỨC
    Hệ chuyên gia chẩn đoán dịch hại cây cà phê

    Tệp này CHỈ chứa tri thức (sự kiện + luật), không chứa thủ tục suy diễn.
    Máy suy diễn nằm ở engine.pl  → tách tri thức khỏi xử lý (Chương 1, 3).
    Nội dung tương ứng với docs/01_bang_tri_thuc.md.

    Các vị từ:
      chan_doan(Id, Ten)                    – kết luận cuối (giả thuyết cần chứng minh)
      trung_gian(Id, Ten)                   – giả thuyết trung gian
      hoi(Id, NhomCauHoi, NhanNgan, CauHoi) – sự kiện hỏi người dùng (askable)
      luat(Id, DieuKien, KetLuan, CF)       – luật sản xuất IF DieuKien THEN KetLuan (CF)
                                              DieuKien: danh sách, phần tử là X hoặc not(X)
      lien_quan(Id, DanhSachBoPhan)         – dùng cho câu hỏi sàng lọc
      mo_ta(Id, Text), xu_ly(Id, CanhTac, Thuoc)
      muc_tra_loi(So, Nhan, CF)             – thang trả lời của người dùng
*/
:- encoding(utf8).

:- discontiguous hoi/4, luat/4.

%% ===================================================================
%% 1. KẾT LUẬN (thứ tự khai báo = thứ tự ưu tiên xét giả thuyết)
%% ===================================================================
chan_doan(gi_sat,           "Bệnh gỉ sắt (Hemileia vastatrix)").
chan_doan(nam_hong,         "Bệnh nấm hồng (Corticium salmonicolor)").
chan_doan(than_thu,         "Bệnh thán thư – khô cành khô quả (Colletotrichum spp.)").
chan_doan(phoma,            "Bệnh khô đầu cành, cháy lá do nấm Phoma").
chan_doan(sau_duc_la,       "Sâu đục lá (leaf miner)").
chan_doan(tuyen_trung,      "Tuyến trùng hại rễ (Pratylenchus, Meloidogyne)").
chan_doan(thieu_dinh_duong, "Vàng lá sinh lý – nghi thiếu dinh dưỡng").
chan_doan(rep_sap,          "Rệp sáp (Planococcus spp.)").

trung_gian(dk_nam_benh,  "điều kiện thuận lợi cho nấm bệnh").
trung_gian(dk_con_trung, "điều kiện thuận lợi cho côn trùng").
trung_gian(hai_re,       "rễ bị hại").
trung_gian(suy_toan_cay, "cây suy yếu toàn thân").

%% Bộ phận dùng cho câu hỏi sàng lọc ban đầu
bo_phan(la,       "Lá: đốm, vết nâu, bột, sáp, muội đen trên lá").
bo_phan(canh_qua, "Cành và quả: cành khô, tơ nấm, quả thối, quả rụng").
bo_phan(toan_cay, "Toàn cây hoặc rễ: vàng lá cả cây, cằn cỗi, rễ thối").

lien_quan(gi_sat,           [la]).
lien_quan(nam_hong,         [canh_qua]).
lien_quan(than_thu,         [la, canh_qua]).
lien_quan(phoma,            [la, canh_qua]).
lien_quan(rep_sap,          [la, canh_qua, toan_cay]).
lien_quan(sau_duc_la,       [la]).
lien_quan(tuyen_trung,      [toan_cay]).
lien_quan(thieu_dinh_duong, [toan_cay]).

%% ===================================================================
%% 2. THANG TRẢ LỜI → CF của sự kiện (CF ∈ [-1, 1], Chương 4)
%% ===================================================================
muc_tra_loi(1, "Chắc chắn có",     1.0).
muc_tra_loi(2, "Có lẽ có",         0.6).
muc_tra_loi(3, "Không rõ",         0.0).
muc_tra_loi(4, "Có lẽ không",     -0.6).
muc_tra_loi(5, "Chắc chắn không", -1.0).

%% ===================================================================
%% 3. SỰ KIỆN QUAN SÁT (askable) – 30 câu hỏi
%% ===================================================================
% --- Lá ---
hoi(la_dom_vang_mat_tren, la, "mặt trên lá có đốm vàng nhạt",
    "Mặt trên lá có các đốm màu vàng nhạt không?").
hoi(la_bot_vang_cam_mat_duoi, la, "mặt dưới lá có bột vàng cam",
    "Lật mặt dưới lá: có lớp bột màu vàng cam (quệt tay thấy dính bột) không?").
hoi(la_vet_nau, la, "lá có vết/mảng nâu",
    "Trên lá có vết hoặc mảng màu nâu (mô lá chết) không?").
hoi(la_dom_nau_vong_dong_tam, la, "vết nâu có vòng đồng tâm/chấm đen",
    "Vết nâu trên lá có các vòng đồng tâm hoặc chấm đen li ti trên vết bệnh không?").
hoi(la_bieu_bi_phong, la, "biểu bì lá phồng, có sâu non bên trong",
    "Vết nâu có lớp biểu bì phồng lên như bọng, bóc ra thấy sâu non nhỏ hoặc phân đen không?").
hoi(la_non_bien_dang_den, la, "lá non/đọt non bị đen, biến dạng",
    "Lá non, đọt non bị đen, cong queo, biến dạng không?").
hoi(la_vang_toan_cay, la, "lá vàng đồng loạt toàn cây",
    "Lá vàng đồng loạt trên toàn cây (không chỉ vài lá già) không?").
hoi(la_rung_nhieu, la, "lá rụng nhiều",
    "Lá rụng nhiều bất thường, cành trơ trụi không?").
hoi(muoi_den, la, "có muội đen phủ lá/quả",
    "Lá hoặc quả có lớp muội đen như bồ hóng phủ bên ngoài không?").
hoi(sap_trang, la, "có khối sáp trắng như bông",
    "Có khối sáp trắng như bông ở chùm quả, cuống quả, kẽ lá hoặc chồi non không?").
hoi(kien_nhieu, la, "có nhiều kiến trên cây",
    "Có nhiều kiến bò trên cây (chùm quả, chồi non) không?").

% --- Cành, quả ---
hoi(canh_to_trang_hong, canh_qua, "cành có tơ nấm trắng/hồng",
    "Trên cành (thường ở mặt dưới, gần chùm quả) có lớp tơ nấm trắng bạc như mạng nhện hoặc màu hồng không?").
hoi(canh_kho_tu_ngon, canh_qua, "cành khô từ ngọn vào",
    "Cành khô dần từ đầu ngọn vào trong không?").
hoi(canh_kho_ca_canh, canh_qua, "cả cành khô, lá khô không rụng",
    "Lá trên một cành héo vàng rồi cả cành khô, lá khô vẫn bám trên cành không?").
hoi(qua_vet_lom_nau_den, canh_qua, "quả có vết lõm nâu đen",
    "Quả có vết lõm màu nâu đen không?").
hoi(qua_kho_den_chum, canh_qua, "cả chùm quả khô đen nhưng không rụng",
    "Cả chùm quả khô đen, thối nhưng vẫn bám trên cành không?").
hoi(qua_non_rung, canh_qua, "quả non rụng nhiều",
    "Quả non rụng nhiều không?").

% --- Rễ, toàn cây ---
hoi(cay_coi_cham_lon, re, "cây cằn cỗi, chậm lớn",
    "Cây cằn cỗi, chậm lớn, lá nhỏ hơn cây bên cạnh không?").
hoi(re_thoi_it_re_to, re, "rễ tơ thối, ít rễ tơ",
    "Đào gốc kiểm tra: rễ tơ thối, ít rễ tơ, rễ chuyển nâu đen không?").
hoi(re_u_sung, re, "rễ có u sưng",
    "Rễ có các u sưng nhỏ không?").
hoi(re_sap_trang, re, "rễ có sáp trắng",
    "Rễ có sáp trắng bám quanh không?").
hoi(benh_theo_o, re, "cây bệnh tập trung thành ổ",
    "Cây bệnh tập trung thành từng khoảnh (ổ) trong vườn không?").

% --- Điều kiện canh tác, thời tiết ---
hoi(mua_mua, dieu_kien, "đang mùa mưa",
    "Hiện đang mùa mưa hoặc mưa nhiều ngày liên tiếp không?").
hoi(mua_kho, dieu_kien, "đang mùa khô, nắng hạn",
    "Hiện đang mùa khô, nắng hạn kéo dài không?").
hoi(vuon_ram_rap, dieu_kien, "vườn rậm rạp",
    "Vườn rậm rạp, ít tỉa cành, thiếu thông thoáng không?").
hoi(khong_che_bong, dieu_kien, "vườn không có cây che bóng",
    "Vườn không có cây che bóng, nắng gắt không?").
hoi(vung_cao_lanh_gio, dieu_kien, "vùng cao, lạnh, gió mạnh",
    "Vườn ở vùng cao (trên khoảng 1000 m), trời lạnh, gió mạnh không?").
hoi(ca_phe_che, dieu_kien, "giống cà phê chè (Arabica)",
    "Giống đang trồng là cà phê chè (Arabica) không?").
hoi(dat_tai_canh, dieu_kien, "đất tái canh / thoát nước kém",
    "Vườn trồng lại (tái canh) trên đất cà phê cũ, hoặc đất thoát nước kém không?").
hoi(cay_sai_qua_suy, dieu_kien, "cây sai quả, thiếu phân, suy kiệt",
    "Cây mang nhiều quả, thiếu phân, suy kiệt không?").

%% ===================================================================
%% 4. LUẬT SẢN XUẤT  luat(Id, [DieuKien...], KetLuan, CF_luat)
%%    Thứ tự điều kiện trong vế trái được sắp: triệu chứng đặc trưng trước,
%%    điều kiện môi trường sau → nếu triệu chứng không có thì dừng sớm,
%%    không phải hỏi thêm (giảm số câu hỏi).
%%    Thứ tự luật = độ ưu tiên (giải quyết xung đột theo priority, Chương 3).
%% ===================================================================

% --- 4.1 Luật trung gian ---
luat(r01, [mua_mua, vuon_ram_rap],                 dk_nam_benh,   0.9).
luat(r02, [mua_mua],                               dk_nam_benh,   0.6).
luat(r03, [mua_kho, khong_che_bong],               dk_con_trung,  0.9).
luat(r04, [mua_kho],                               dk_con_trung,  0.6).
luat(r05, [re_thoi_it_re_to],                      hai_re,        0.8).
luat(r06, [re_u_sung],                             hai_re,        0.9).
luat(r07, [not(re_thoi_it_re_to), not(re_u_sung)], hai_re,       -0.8).
luat(r08, [la_vang_toan_cay, cay_coi_cham_lon],    suy_toan_cay,  0.8).

% --- 4.2 Gỉ sắt ---
luat(r10, [la_bot_vang_cam_mat_duoi],                       gi_sat, 0.9).
luat(r11, [la_dom_vang_mat_tren, la_rung_nhieu],            gi_sat, 0.5).
luat(r12, [la_dom_vang_mat_tren, ca_phe_che, dk_nam_benh],  gi_sat, 0.4).

% --- 4.3 Thán thư ---
luat(r20, [la_vet_nau, la_dom_nau_vong_dong_tam],  than_thu, 0.7).
luat(r21, [qua_vet_lom_nau_den],                   than_thu, 0.8).
luat(r22, [canh_kho_tu_ngon, cay_sai_qua_suy],     than_thu, 0.6).
luat(r23, [la_vet_nau, dk_nam_benh],               than_thu, 0.3).

% --- 4.4 Nấm hồng ---
luat(r30, [canh_to_trang_hong],                    nam_hong, 0.95).
luat(r31, [qua_kho_den_chum, canh_kho_ca_canh],    nam_hong, 0.7).
luat(r32, [qua_kho_den_chum, dk_nam_benh],         nam_hong, 0.5).

% --- 4.5 Phoma ---
luat(r40, [la_non_bien_dang_den, vung_cao_lanh_gio],       phoma, 0.8).
luat(r41, [la_non_bien_dang_den, canh_kho_tu_ngon],        phoma, 0.6).
luat(r42, [la_vet_nau, vung_cao_lanh_gio, ca_phe_che],     phoma, 0.4).

% --- 4.6 Rệp sáp ---
luat(r50, [sap_trang],                             rep_sap, 0.85).
luat(r51, [muoi_den, kien_nhieu],                  rep_sap, 0.7).
luat(r52, [re_sap_trang],                          rep_sap, 0.9).
luat(r53, [qua_non_rung, dk_con_trung],            rep_sap, 0.3).

% --- 4.7 Sâu đục lá ---
luat(r60, [la_bieu_bi_phong],                      sau_duc_la, 0.9).
luat(r61, [la_vet_nau, dk_con_trung],              sau_duc_la, 0.4).

% --- 4.8 Tuyến trùng ---
luat(r70, [suy_toan_cay, hai_re],                          tuyen_trung,  0.85).
luat(r71, [suy_toan_cay, benh_theo_o, dat_tai_canh],       tuyen_trung,  0.6).
luat(r72, [suy_toan_cay, not(hai_re)],                     tuyen_trung, -0.7).

% --- 4.9 Vàng lá sinh lý ---
luat(r80, [suy_toan_cay, not(hai_re)],             thieu_dinh_duong, 0.6).

%% ===================================================================
%% 5. MÔ TẢ VÀ BIỆN PHÁP XỬ LÝ (phần DO <action> của luật)
%%    Hoạt chất chỉ để tham khảo – phải đối chiếu Danh mục thuốc BVTV hiện hành.
%% ===================================================================
mo_ta(gi_sat,
  "Mặt dưới lá có đốm bột vàng cam (bào tử nấm), mặt trên đốm vàng nhạt; lá rụng sớm, cây suy kiệt, giảm năng suất năm sau. Phát triển mạnh trong mùa mưa.").
mo_ta(nam_hong,
  "Nấm tạo lớp tơ trắng bạc rồi chuyển hồng trên cành, làm cành khô và chùm quả thối đen. Phát triển mạnh giữa mùa mưa, vườn rậm rạp.").
mo_ta(than_thu,
  "Vết nâu trên lá có vòng đồng tâm, chấm đen; quả có vết lõm nâu đen; cành khô từ ngọn. Hại nặng trên cây sai quả, suy kiệt.").
mo_ta(phoma,
  "Nấm tấn công lá non, đọt non làm đen và biến dạng, đầu cành chết khô. Phổ biến ở vùng cao, trời lạnh, gió mạnh.").
mo_ta(rep_sap,
  "Rệp chích hút nhựa ở chùm quả, chồi non, rễ; tiết dịch ngọt gây muội đen và thu hút kiến. Phát triển mạnh mùa khô.").
mo_ta(sau_duc_la,
  "Sâu non ăn mô lá giữa hai lớp biểu bì tạo vết nâu phồng; nặng thì lá rụng. Phát triển mạnh mùa khô, vườn không che bóng.").
mo_ta(tuyen_trung,
  "Tuyến trùng gây hại rễ (thối rễ tơ, u sưng), cây vàng lá, cằn cỗi, bệnh lan thành ổ; thường đi kèm nấm gây vàng lá thối rễ.").
mo_ta(thieu_dinh_duong,
  "Lá vàng toàn cây nhưng rễ khỏe – nhiều khả năng do thiếu dinh dưỡng hoặc mất cân đối phân bón, không phải dịch hại.").

xu_ly(gi_sat,
  "Tỉa cành tạo thông thoáng; bón phân cân đối; trồng giống kháng bệnh.",
  "Thuốc gốc đồng, hexaconazole, propiconazole; phun khi bệnh chớm xuất hiện đầu mùa mưa.").
xu_ly(nam_hong,
  "Cắt bỏ cành bệnh và đốt tiêu hủy; tỉa cành thông thoáng trong mùa mưa.",
  "Validamycin, hexaconazole, thuốc gốc đồng; phun tập trung vào cành.").
xu_ly(than_thu,
  "Cắt bỏ cành, quả bệnh và tiêu hủy; bón phân đầy đủ, không để cây mang quá nhiều quả.",
  "Azoxystrobin + difenoconazole, mancozeb, thuốc gốc đồng.").
xu_ly(phoma,
  "Trồng đai rừng chắn gió; tỉa bỏ đầu cành bị bệnh.",
  "Thuốc gốc đồng, azoxystrobin.").
xu_ly(rep_sap,
  "Diệt kiến (kiến tha rệp lây lan); tỉa chồi vượt; vệ sinh gốc.",
  "Dầu khoáng, spirotetramat; bảo vệ thiên địch.").
xu_ly(sau_duc_la,
  "Trồng cây che bóng; ngắt và tiêu hủy lá bị hại.",
  "Thuốc lưu dẫn (ví dụ abamectin), chỉ dùng khi mật độ sâu cao.").
xu_ly(tuyen_trung,
  "Nhổ bỏ cây bệnh nặng; xử lý đất bằng vôi; luân canh trước tái canh; dùng cây giống sạch bệnh.",
  "Chế phẩm sinh học (Trichoderma, Paecilomyces); thuốc đặc trị tuyến trùng theo danh mục.").
xu_ly(thieu_dinh_duong,
  "Phân tích đất và lá; bón bổ sung N, Zn, Mg… theo kết quả phân tích.",
  "Không cần dùng thuốc bảo vệ thực vật.").
