/*  test_engine.pl — KIỂM THỬ (verification, Chương 5)
    Chạy:  swipl -g run_tests -t halt test_engine.pl
    Các ca kiểm thử lấy từ mục 6 của docs/01_bang_tri_thuc.md (đã tính tay).
*/
:- encoding(utf8).
:- use_module(library(plunit)).
:- ensure_loaded(engine).

%% ---------- Tiện ích ----------
gan_tra_loi(DS) :- forall(member(F-CF, DS), tra_loi(F, CF)).

%% Chạy suy diễn tới khi xong; mọi câu hỏi chưa có trong ca kiểm thử
%% được trả lời bằng MacDinh. Trả về danh sách câu đã hỏi.
chay_het(MacDinh, DaHoi) :-
    buoc(Kq),
    (   Kq == xong
    ->  DaHoi = []
    ;   Kq = hoi(F),
        tra_loi(F, MacDinh),
        DaHoi = [F|Con],
        chay_het(MacDinh, Con)
    ).
chay_het(MacDinh) :- chay_het(MacDinh, _).

xap_xi(A, B) :- abs(A - B) < 0.001.

ca_1([ la_bot_vang_cam_mat_duoi - 0.6,
       la_dom_vang_mat_tren     - 1.0,
       la_rung_nhieu            - 0.6,
       mua_mua                  - 1.0,
       vuon_ram_rap             - 0.6,
       ca_phe_che               - -1.0 ]).

ca_2([ la_vang_toan_cay - 1.0,
       cay_coi_cham_lon - 0.6,
       re_thoi_it_re_to - -1.0,
       re_u_sung        - -1.0,
       benh_theo_o      - 0.6,
       dat_tai_canh     - 1.0 ]).

%% =================================================================
:- begin_tests(kb).
test(kb_nhat_quan) :- kiem_tra_kb.
:- end_tests(kb).

%% =================================================================
:- begin_tests(gop_cf).
% Ví dụ trong slide Chương 4: 0.4 + 0.6 - 0.24 = 0.76
test(cung_duong)  :- gop(0.4, 0.6, C),     xap_xi(C, 0.76).
test(cung_am)     :- gop(-0.4, -0.6, C),   xap_xi(C, -0.76).
test(trai_dau)    :- gop(0.288, -0.336, C), xap_xi(C, -0.0674).
test(mot_tru_mot) :- gop(1.0, -1.0, C),    C =:= 0.
test(voi_khong)   :- gop(0.0, -0.5, C),    xap_xi(C, -0.5).
:- end_tests(gop_cf).

%% =================================================================
:- begin_tests(ca_kiem_thu).

test(ca1_gi_sat) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    chay_het(0.0),
    da_suy_ra(gi_sat, CF, _),
    xap_xi(CF, 0.678),
    ket_qua([gi_sat-_]).

test(ca1_dieu_kien_nam) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    cf(dk_nam_benh, [], CF),
    xap_xi(CF, 0.816).

test(ca1_luat_r12_khong_kich_hoat) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    chay_het(0.0),
    da_suy_ra(gi_sat, _, Vet),
    memberchk(khong_kich_hoat(r12, VT), Vet),
    VT =:= -1.0.

test(ca2_tuyen_trung_bi_bac_bo) :-
    bat_dau_phien, ca_2(TL), gan_tra_loi(TL),
    chay_het(0.0),
    da_suy_ra(hai_re, CFR, _),       xap_xi(CFR, -0.8),
    da_suy_ra(suy_toan_cay, CFS, _), xap_xi(CFS, 0.48),
    da_suy_ra(tuyen_trung, CFT, _),  xap_xi(CFT, -0.0674),
    da_suy_ra(thieu_dinh_duong, CFD, _), xap_xi(CFD, 0.288),
    ket_qua([thieu_dinh_duong-_]).

test(cay_khoe_khong_ket_luan) :-
    bat_dau_phien,
    chay_het(-1.0),
    ket_qua([]).

:- end_tests(ca_kiem_thu).

%% =================================================================
:- begin_tests(hanh_vi).

test(khong_hoi_lai_cau_da_tra_loi) :-
    bat_dau_phien,
    chay_het(0.0, DaHoi),
    sort(DaHoi, KhongTrung),
    length(DaHoi, N), length(KhongTrung, N).

test(sang_loc_bo_phan_giam_so_cau_hoi) :-
    bat_dau_phien, chay_het(0.0, Tat_ca), length(Tat_ca, N1),
    bat_dau_phien, chon_bo_phan([canh_qua]), chay_het(0.0, ChiCanh), length(ChiCanh, N2),
    N2 < N1,
    \+ da_suy_ra(gi_sat, _, _),          % gỉ sắt chỉ liên quan đến lá → không xét
    \+ memberchk(la_bot_vang_cam_mat_duoi, ChiCanh).

test(dung_som_khong_hoi_dieu_kien_thua) :-
    % mặt trên lá không có đốm vàng → luật r11, r12 dừng sớm,
    % không cần hỏi "lá rụng nhiều" để xét gỉ sắt
    bat_dau_phien, chon_bo_phan([la]),
    tra_loi(la_bot_vang_cam_mat_duoi, -1.0),
    tra_loi(la_dom_vang_mat_tren, -1.0),
    buoc(hoi(F)),
    F \== la_rung_nhieu.

test(why_co_noi_dung) :-
    bat_dau_phien,
    buoc(hoi(_)),
    giai_thich_why(Dong),
    Dong = [D1|_], once(sub_string(D1, _, _, _, "đang kiểm tra giả thuyết")).

test(how_ca1) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    chay_het(0.0),
    giai_thich_how(gi_sat, Dong),
    atomic_list_concat(Dong, "\n", Text),
    once(sub_atom(Text, _, _, _, 'r10')),
    once(sub_atom(Text, _, _, _, 'CF = 0.68')).

test(sua_cau_tra_loi_thi_tinh_lai) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL), chay_het(0.0),
    tra_loi(la_bot_vang_cam_mat_duoi, 1.0),      % người dùng sửa câu trả lời
    chay_het(0.0),
    da_suy_ra(gi_sat, CF, _),
    % R10 = 0.9, R11 = 0.3  → 0.9 + 0.3 - 0.27 = 0.93
    xap_xi(CF, 0.93).

:- end_tests(hanh_vi).

%% =================================================================
%% SUY DIỄN TIẾN
%% =================================================================
cf_moi_chan_doan(DS) :-
    findall(H-CF, ( chan_doan(H, _), da_suy_ra(H, CF, _) ), DS).

cung_ket_qua([], []).
cung_ket_qua([H-A|As], [H-B|Bs]) :- xap_xi(A, B), cung_ket_qua(As, Bs).

%% Suy diễn lùi (trả lời "Không rõ" cho câu ngoài ca kiểm thử) và suy diễn tiến
%% (chỉ biết các sự kiện của ca kiểm thử) phải cho cùng CF mọi kết luận.
lui_va_tien_khop(Ca, CL) :-
    bat_dau_phien, call(Ca, TL), gan_tra_loi(TL), chay_het(0.0),
    cf_moi_chan_doan(Lui),
    bat_dau_phien, call(Ca, TL2), gan_tra_loi(TL2),
    suy_dien_tien(CL),
    cf_moi_chan_doan(Tien),
    cung_ket_qua(Lui, Tien).

:- begin_tests(suy_dien_tien).

test(ca1_khop_suy_dien_lui, [forall(chien_luoc(CL, _))]) :- lui_va_tien_khop(ca_1, CL).
test(ca2_khop_suy_dien_lui, [forall(chien_luoc(CL, _))]) :- lui_va_tien_khop(ca_2, CL).

test(ca1_ket_qua) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    suy_dien_tien(uu_tien),
    ket_qua([gi_sat-CF]), xap_xi(CF, 0.678),
    wm(dk_nam_benh, CFN, _), xap_xi(CFN, 0.816).   % suy diễn tiến suy ra cả mục trung gian

test(moi_luat_chi_kich_hoat_mot_lan) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    suy_dien_tien(uu_tien),
    findall(R, chu_ky(_, _, R, _, _, _, _), Rs),
    sort(Rs, U), length(Rs, N), length(U, N).

test(muc_trung_gian_on_dinh_truoc_khi_duoc_dung) :-
    % r12 dùng dk_nam_benh → mọi luật kết luận dk_nam_benh (r01, r02) phải xong trước
    bat_dau_phien,
    gan_tra_loi([la_dom_vang_mat_tren-1.0, ca_phe_che-1.0, mua_mua-1.0, vuon_ram_rap-1.0]),
    suy_dien_tien(uu_tien),
    chu_ky(N12, _, r12, _, _, _, _),
    chu_ky(N01, _, r01, _, _, _, _), chu_ky(N02, _, r02, _, _, _, _),
    N01 < N12, N02 < N12.

test(uu_tien_chon_luat_dau_tap_xung_dot) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    suy_dien_tien(uu_tien),
    forall(chu_ky(_, [R|_], R1, _, _, _, _), R == R1).

test(cu_the_chon_luat_nhieu_dieu_kien_nhat) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    suy_dien_tien(cu_the),
    forall(chu_ky(_, TXD, R, _, _, _, _),
           ( luat(R, DK, _, _), length(DK, L),
             forall(( member(R2, TXD), luat(R2, DK2, _, _) ), ( length(DK2, L2), L2 =< L )) )).

test(moi_nhat_chon_du_lieu_moi_nhat) :-
    bat_dau_phien,
    % mua_mua nhập SAU CÙNG → r02 (chỉ dùng mua_mua) phải được chọn trước r10
    gan_tra_loi([la_bot_vang_cam_mat_duoi-1.0, mua_mua-1.0]),
    suy_dien_tien(moi_nhat),
    chu_ky(1, TXD, R, _, _, _, _),
    memberchk(r10, TXD), R == r02.

test(vet_tien_co_noi_dung) :-
    bat_dau_phien, ca_1(TL), gan_tra_loi(TL),
    suy_dien_tien(uu_tien),
    vet_tien(Dong),
    Dong = [D0|_], once(sub_string(D0, _, _, _, "Bộ nhớ làm việc ban đầu")),
    last(Dong, DCuoi), once(sub_string(DCuoi, _, _, _, "Các sự kiện mới được suy ra")).

test(how_sau_suy_dien_tien) :-
    bat_dau_phien, ca_2(TL), gan_tra_loi(TL),
    suy_dien_tien(uu_tien),
    giai_thich_how(tuyen_trung, Dong),
    atomic_list_concat(Dong, "\n", Text),
    once(sub_atom(Text, _, _, _, 'r72')).

test(khong_co_du_lieu) :-
    bat_dau_phien,
    suy_dien_tien(uu_tien),
    ket_qua([]),
    \+ chu_ky(_, _, _, _, _, _, _).

:- end_tests(suy_dien_tien).
