/*  engine.pl — MÁY SUY DIỄN
    Suy diễn lùi (backward chaining, goal-driven – Chương 3) kết hợp
    hệ số chắc chắn Stanford CF theo kiểu MYCIN (Chương 4), có giải thích Why/How.

    ------------------------------------------------------------------
    Giao thức "hỏi – trả lời" (dùng chung cho dòng lệnh và web):
      bat_dau_phien.             % xóa bộ nhớ làm việc
      chon_bo_phan([la, ...]).   % (tùy chọn) câu hỏi sàng lọc
      buoc(Kq).                  % chạy suy diễn:
                                 %   Kq = hoi(SuKien) → cần hỏi người dùng
                                 %   Kq = xong        → đã đủ thông tin
      tra_loi(SuKien, CF).       % ghi câu trả lời rồi gọi lại buoc/1
      ket_qua(DS).               % DS = [KetLuan-CF, ...] giảm dần theo CF
      giai_thich_why(Dong).      % vì sao hỏi câu đang chờ
      giai_thich_how(KL, Dong).  % kết luận KL được suy ra như thế nào

    Suy diễn tiến (mục 6): nạp sự kiện bằng tra_loi/2 rồi gọi
      suy_dien_tien(ChienLuoc).  % uu_tien | cu_the | moi_nhat
      vet_tien(Dong).            % vết các chu kỳ khớp – giải quyết xung đột – kích hoạt
    Kết quả dùng chung ket_qua/1, da_xet/1, giai_thich_how/2 như suy diễn lùi.

    Khi cần một sự kiện chưa biết, máy suy diễn ném ngoại lệ can_hoi/2
    (kèm ngăn xếp luật đang xét). buoc/1 bắt ngoại lệ và trả về câu hỏi.
    Sau khi có câu trả lời, buoc/1 chạy lại từ đầu; các sự kiện đã trả lời
    được lưu trong bộ nhớ làm việc nên không bao giờ hỏi lại.
    ------------------------------------------------------------------
*/
:- encoding(utf8).
:- ensure_loaded(kb).

:- dynamic da_tra_loi/2,      % da_tra_loi(SuKien, CF)    – câu trả lời của người dùng
           da_suy_ra/3,       % da_suy_ra(GiaThuyet, CF, Vet) – kết quả đã suy ra + vết suy diễn
           bo_phan_chon/1,    % bộ phận người dùng chọn ở câu hỏi sàng lọc
           cau_hoi_cho/2.     % cau_hoi_cho(SuKien, NganXep) – câu hỏi đang chờ trả lời

%% Ngưỡng MYCIN: luật chỉ kích hoạt khi CF(vế trái) > 0.2,
%% và chỉ báo kết luận có CF >= 0.2.
nguong(0.2).

%% ===================================================================
%% 1. QUẢN LÝ PHIÊN LÀM VIỆC (working memory)
%% ===================================================================
bat_dau_phien :-
    retractall(da_tra_loi(_, _)),
    retractall(bo_phan_chon(_)),
    xoa_ket_qua_tam.

xoa_ket_qua_tam :-
    retractall(da_suy_ra(_, _, _)),
    retractall(cau_hoi_cho(_, _)).

%% chon_bo_phan(+DanhSach): danh sách rỗng = xét mọi giả thuyết
chon_bo_phan(DS) :-
    retractall(bo_phan_chon(_)),
    forall(member(B, DS), ( bo_phan(B, _) -> assertz(bo_phan_chon(B)) ; true )),
    xoa_ket_qua_tam.

%% tra_loi(+SuKien, +CF): ghi (hoặc sửa) câu trả lời
tra_loi(F, CF0) :-
    (   hoi(F, _, _, _) -> true
    ;   throw(error(existence_error(su_kien_hoi, F), tra_loi/2)) ),
    CF is float(CF0),
    (   CF >= -1.0, CF =< 1.0 -> true
    ;   throw(error(domain_error(cf_tu_tru1_den_1, CF0), tra_loi/2)) ),
    retractall(da_tra_loi(F, _)),
    assertz(da_tra_loi(F, CF)),
    xoa_ket_qua_tam.          % câu trả lời đổi → kết quả cũ không còn đúng

%% Các giả thuyết cần xét (lọc theo câu hỏi sàng lọc nếu có)
gia_thuyet_can_xet(H) :-
    chan_doan(H, _),
    (   \+ bo_phan_chon(_)
    ->  true
    ;   lien_quan(H, BPs),
        once(( bo_phan_chon(B), memberchk(B, BPs) ))
    ).

%% ===================================================================
%% 2. VÒNG SUY DIỄN
%% ===================================================================
buoc(Kq) :-
    catch(( forall(gia_thuyet_can_xet(H), cf(H, [], _)),
            Kq = xong ),
          can_hoi(F, NganXep),
          ( retractall(cau_hoi_cho(_, _)),
            assertz(cau_hoi_cho(F, NganXep)),
            Kq = hoi(F) )).

%% cf(+Muc, +NganXep, -CF)
%%   Muc: sự kiện hỏi, giả thuyết trung gian hoặc kết luận.
%%   NganXep: các luật đang xét, dạng [dang_xet(Luat, KetLuan), ...]
%%            (đỉnh ngăn xếp = luật gần nhất) – dùng cho giải thích Why.

% (a) Sự kiện hỏi người dùng
cf(F, NganXep, CF) :-
    hoi(F, _, _, _), !,
    (   da_tra_loi(F, CF) -> true
    ;   throw(can_hoi(F, NganXep)) ).
% (b) Giả thuyết đã suy ra trước đó → dùng lại (không suy diễn lại)
cf(H, _, CF) :-
    da_suy_ra(H, CF, _), !.
% (c) Phát hiện vòng lặp (H đang được xét ở tầng trên) → coi như chưa có bằng chứng
cf(H, NganXep, 0.0) :-
    memberchk(dang_xet(_, H), NganXep), !.
% (d) Suy diễn lùi: tìm mọi luật có H ở vế phải, xét lần lượt theo thứ tự ưu tiên
cf(H, NganXep, CF) :-
    findall(R, luat(R, _, H, _), Luats),
    (   Luats == []
    ->  throw(error(existence_error(muc_tri_thuc, H), cf/3))
    ;   true ),
    xet_cac_luat(Luats, H, NganXep, 0.0, CF, Vet),
    assertz(da_suy_ra(H, CF, Vet)).

%% xet_cac_luat(+Luats, +H, +NganXep, +CFTichLuy, -CF, -Vet)
%%   Vet: kich_hoat(R, VeTrai, CFLuat×VeTrai, CFTichLuy) | khong_kich_hoat(R, VeTrai)
xet_cac_luat([], _, _, CF, CF, []).
xet_cac_luat([R|Rs], H, NganXep, Acc0, CF, [V|Vs]) :-
    luat(R, DieuKien, H, CFLuat),
    ve_trai(DieuKien, [dang_xet(R, H)|NganXep], 1.0, VT),
    nguong(N),
    (   VT > N
    ->  Dong is CFLuat * VT,
        gop(Acc0, Dong, Acc1),
        V = kich_hoat(R, VT, Dong, Acc1)
    ;   Acc1 = Acc0,
        V = khong_kich_hoat(R, VT)
    ),
    xet_cac_luat(Rs, H, NganXep, Acc1, CF, Vs).

%% ve_trai(+DieuKien, +NganXep, +MinTamThoi, -CF)
%%   CF(A ∧ B) = min(CF(A), CF(B)).
%%   Dừng sớm khi min đã ≤ ngưỡng: luật chắc chắn không kích hoạt,
%%   không cần hỏi thêm các điều kiện còn lại.
ve_trai([], _, Min, Min).
ve_trai([D|Ds], NganXep, Min0, Min) :-
    cf_dieu_kien(D, NganXep, C),
    Min1 is min(Min0, C),
    nguong(N),
    (   Min1 =< N
    ->  Min = Min1
    ;   ve_trai(Ds, NganXep, Min1, Min)
    ).

%% CF(NOT A) = -CF(A)
cf_dieu_kien(not(X), NganXep, C) :- !,
    cf(X, NganXep, C0),
    C is -C0.
cf_dieu_kien(X, NganXep, C) :-
    cf(X, NganXep, C).

%% ===================================================================
%% 3. GỘP CF TỪ NHIỀU LUẬT CÙNG KẾT LUẬN (Stanford / MYCIN)
%% ===================================================================
gop(A, B, C) :- A >= 0, B >= 0, !, C is A + B - A * B.
gop(A, B, C) :- A < 0,  B < 0,  !, C is A + B + A * B.
gop(A, B, C) :-                       % trái dấu
    D is 1 - min(abs(A), abs(B)),
    (   D =:= 0 -> C = 0.0            % +1 và -1: mâu thuẫn tuyệt đối
    ;   C is (A + B) / D ).

%% ===================================================================
%% 4. KẾT QUẢ
%% ===================================================================
%% ket_qua(-DS): các kết luận có CF >= ngưỡng, giảm dần theo CF
ket_qua(DS) :-
    nguong(N),
    findall(H-CF, ( gia_thuyet_can_xet(H), da_suy_ra(H, CF, _), CF >= N ), L),
    sort(2, @>=, L, DS).

%% da_xet(-DS): mọi giả thuyết đã xét (kể cả bị bác bỏ), giảm dần theo CF
da_xet(DS) :-
    findall(H-CF, ( gia_thuyet_can_xet(H), da_suy_ra(H, CF, _) ), L),
    sort(2, @>=, L, DS).

muc_do(CF, "rất chắc chắn") :- CF > 0.7, !.
muc_do(CF, "khá chắc chắn") :- CF >= 0.4, !.
muc_do(CF, "có thể")        :- CF >= 0.2, !.
muc_do(CF, "chưa đủ bằng chứng") :- CF > -0.2, !.
muc_do(_,  "bị bác bỏ").

%% ===================================================================
%% 5. GIẢI THÍCH
%% ===================================================================
%% Tên hiển thị của một mục tri thức
ten(not(X), T) :- !, ten(X, T0), format(string(T), "KHÔNG (~w)", [T0]).
ten(X, T) :- hoi(X, _, T, _), !.
ten(X, T) :- chan_doan(X, T), !.
ten(X, T) :- trung_gian(X, T), !.
ten(X, T) :- format(string(T), "~w", [X]).

%% mo_ta_luat(+R, -Text): "NẾU a VÀ b THÌ c (CF = 0.9)"
mo_ta_luat(R, Text) :-
    luat(R, DK, KL, CFL),
    maplist(ten, DK, Ts),
    atomic_list_concat(Ts, " VÀ ", VeTrai),
    ten(KL, TKL),
    format(string(Text), "~w: NẾU ~w THÌ ~w (CF luật = ~2f)",
           [R, VeTrai, TKL, CFL]).

%% luat_van_ban(?R, -VeTrai, -KetLuan, -CF): luật ở dạng chữ (cho màn hình duyệt KB)
luat_van_ban(R, VeTrai, KetLuan, CF) :-
    luat(R, DK, KL, CF),
    maplist(ten, DK, Ts),
    atomic_list_concat(Ts, " VÀ ", VeTrai),
    ten(KL, KetLuan).

%% lien_quan_van_ban(?H, -S): các bộ phận liên quan, ngăn cách bởi dấu phẩy
lien_quan_van_ban(H, S) :-
    lien_quan(H, BPs),
    atomic_list_concat(BPs, ",", S).

%% ---------- WHY: vì sao hỏi câu hiện tại ----------
giai_thich_why(Dong) :-
    cau_hoi_cho(F, NganXep), !,
    why(F, NganXep, Dong).
giai_thich_why(["Hiện không có câu hỏi nào đang chờ."]).

why(F, [], [D]) :- !,
    ten(F, T),
    format(string(D), "Câu hỏi về \"~w\" là bước thu thập thông tin ban đầu.", [T]).
why(F, [dang_xet(R, H)|Tren], [D1, D2|Ds]) :-
    ten(F, TF), ten(H, TH),
    format(string(D1),
           "Tôi cần biết \"~w\" vì đang kiểm tra giả thuyết \"~w\" bằng luật:", [TF, TH]),
    mo_ta_luat(R, L), format(string(D2), "    ~w", [L]),
    why_tiep(Tren, H, Ds).

why_tiep([], _, []).
why_tiep([dang_xet(R, H)|Tren], Con, [D1, D2|Ds]) :-
    ten(Con, TC), ten(H, TH),
    format(string(D1), "  → \"~w\" lại là điều kiện để xác định \"~w\" trong luật:", [TC, TH]),
    mo_ta_luat(R, L), format(string(D2), "    ~w", [L]),
    why_tiep(Tren, H, Ds).

%% ---------- HOW: kết luận được suy ra như thế nào ----------
giai_thich_how(H, Dong) :-
    how(H, "", Dong).

how(H, Le, Dong) :-
    da_suy_ra(H, CF, Vet), !,
    ten(H, T), muc_do(CF, MD),
    format(string(D0), "~w~w: CF = ~2f (~w)", [Le, T, CF, MD]),
    (   Vet == []
    ->  Dong = [D0]
    ;   string_concat(Le, "  ", Le1),
        foldl(how_vet(Le1), Vet, Ls, []),
        Dong = [D0|Ls]
    ).
how(H, Le, [D]) :-
    ten(H, T),
    format(string(D), "~w~w: chưa được xét.", [Le, T]).

%% how_vet(+Le, +Vet)// : DCG sinh các dòng giải thích cho từng luật
how_vet(Le, kich_hoat(R, VT, Dong, Acc)) -->
    { mo_ta_luat(R, ML), luat(R, DK, _, CFL),
      format(string(D1), "~w✔ ~w", [Le, ML]),
      format(string(D2), "~w  vế trái = ~2f → ~2f × ~2f = ~2f; CF tích lũy = ~2f",
             [Le, VT, CFL, VT, Dong, Acc]),
      string_concat(Le, "    ", Le2) },
    [D1, D2],
    how_dieu_kien(DK, Le2).
how_vet(Le, khong_kich_hoat(R, VT)) -->
    { mo_ta_luat(R, ML),
      format(string(D), "~w✘ ~w  → không kích hoạt (vế trái = ~2f ≤ 0.2)", [Le, ML, VT]) },
    [D].

how_dieu_kien([], _) --> [].
how_dieu_kien([D|Ds], Le) -->
    how_mot_dieu_kien(D, Le),
    how_dieu_kien(Ds, Le).

how_mot_dieu_kien(not(X), Le) --> !, how_mot_dieu_kien(X, Le).
how_mot_dieu_kien(X, Le) -->
    (   { hoi(X, _, T, _) }
    ->  { ( da_tra_loi(X, CF) -> true ; CF = 0.0 ),
          nhan_tra_loi(CF, Nhan),
          format(string(D), "~w• ~w: người dùng trả lời \"~w\" (CF = ~2f)",
                 [Le, T, Nhan, CF]) },
        [D]
    ;   { how(X, Le, Ls) },
        Ls
    ).

%% ---------- Giải thích dạng có cấu trúc (cho giao diện đồ họa) ----------
%% how_cay(+H, -Dong): mỗi dòng là chuỗi "DoSau<TAB>Loai<TAB>Ma<TAB>TieuDe<TAB>ChiTiet<TAB>CF"
%%   Loai: gia_thuyet | luat_kich_hoat | luat_khong | su_kien | chua_xet
how_cay(H, Dong) :- how_cay(H, 0, Dong).

how_cay(H, D, [S|Ls]) :-
    da_suy_ra(H, CF, Vet), !,
    ten(H, T), muc_do(CF, MD),
    dong_cay(D, gia_thuyet, H, T, MD, CF, S),
    D1 is D + 1,
    foldl(how_cay_vet(D1), Vet, Ls, []).
how_cay(H, D, [S]) :-
    ten(H, T),
    dong_cay(D, chua_xet, H, T, "chưa được xét", 0.0, S).

how_cay_vet(D, kich_hoat(R, VT, Dong, Acc)) -->
    { luat(R, DK, _, CFL), luat_van_ban(R, Neu, Thi, _),
      format(string(TD), "NẾU ~w THÌ ~w", [Neu, Thi]),
      format(string(CT), "Vế trái = ~2f  →  ~2f × ~2f = ~2f  ·  CF tích lũy = ~2f",
             [VT, CFL, VT, Dong, Acc]),
      dong_cay(D, luat_kich_hoat, R, TD, CT, Dong, S),
      D1 is D + 1 },
    [S],
    how_cay_dk(DK, D1).
how_cay_vet(D, khong_kich_hoat(R, VT)) -->
    { luat_van_ban(R, Neu, Thi, _),
      format(string(TD), "NẾU ~w THÌ ~w", [Neu, Thi]),
      format(string(CT), "Không kích hoạt: vế trái = ~2f ≤ 0.2", [VT]),
      dong_cay(D, luat_khong, R, TD, CT, VT, S) },
    [S].

how_cay_dk([], _) --> [].
how_cay_dk([X|Xs], D) --> how_cay_mot(X, D), how_cay_dk(Xs, D).

how_cay_mot(not(X), D) --> !, how_cay_mot(X, D).
how_cay_mot(X, D) -->
    (   { hoi(X, _, T, _) }
    ->  { ( da_tra_loi(X, CF) -> true ; CF = 0.0 ),
          nhan_tra_loi(CF, N),
          format(string(CT), "Người dùng trả lời: ~w", [N]),
          dong_cay(D, su_kien, X, T, CT, CF, S) },
        [S]
    ;   { how_cay(X, D, Ls) },
        Ls
    ).

dong_cay(D, Loai, Ma, TieuDe, ChiTiet, CF, S) :-
    format(string(S), "~w\t~w\t~w\t~w\t~w\t~4f", [D, Loai, Ma, TieuDe, ChiTiet, CF]).

%% why_cay(-Dong): ngăn xếp luật đang xét (đỉnh trước), mỗi dòng
%%   "SuKien<TAB>Luat<TAB>GiaThuyet<TAB>NEU<TAB>THI<TAB>CFLuat"
why_cay(Dong) :-
    cau_hoi_cho(F, NganXep), !,
    ten(F, TF),
    findall(S, ( member(dang_xet(R, H), NganXep),
                 ten(H, TH), luat_van_ban(R, Neu, Thi, CFL),
                 format(string(S), "~w\t~w\t~w\t~w\t~w\t~4f", [TF, R, TH, Neu, Thi, CFL]) ),
            Dong).
why_cay([]).

nhan_tra_loi(CF, Nhan) :- muc_tra_loi(_, Nhan, C), C =:= CF, !.
nhan_tra_loi(CF, Nhan) :- format(string(Nhan), "~2f", [CF]).

%% ===================================================================
%% 6. SUY DIỄN TIẾN (forward chaining, data-driven – Chương 3)
%%
%%    Người dùng cung cấp trước các sự kiện (qua tra_loi/2). Máy suy diễn
%%    lặp chu kỳ KHỚP → GIẢI QUYẾT XUNG ĐỘT → KÍCH HOẠT:
%%      1. Khớp: tìm tập xung đột = các luật chưa kích hoạt, mọi điều kiện
%%         đã "hoàn tất" và CF(vế trái) > 0.2.
%%      2. Giải quyết xung đột: chọn 1 luật theo chiến lược.
%%      3. Kích hoạt: CF(kết luận) được gộp thêm CF_luật × CF(vế trái);
%%         mỗi luật chỉ kích hoạt một lần.
%%      Dừng khi tập xung đột rỗng.
%%
%%    Một mục suy ra được coi là "hoàn tất" khi mọi luật kết luận ra nó đã
%%    kích hoạt hoặc chắc chắn không thể kích hoạt. Nhờ vậy luật dùng mục đó
%%    chỉ chạy khi CF của mục đã ổn định, và kết quả cuối khớp với suy diễn lùi.
%%
%%    Chiến lược giải quyết xung đột (Chương 3):
%%      uu_tien  – luật có độ ưu tiên cao nhất (đứng trước trong KB)
%%      cu_the   – luật cụ thể nhất (nhiều điều kiện nhất)
%%      moi_nhat – luật dùng dữ liệu được thêm vào gần đây nhất (recency)
%% ===================================================================
:- dynamic wm/3,        % wm(Muc, CF, ThoiDiem) – bộ nhớ làm việc của suy diễn tiến
           da_ban/1,    % luật đã kích hoạt
           chu_ky/7.    % chu_ky(N, TapXungDot, Luat, VeTrai, Dong, CFCu, CFMoi)

chien_luoc(uu_tien,  "Ưu tiên theo thứ tự luật").
chien_luoc(cu_the,   "Luật cụ thể nhất (nhiều điều kiện nhất)").
chien_luoc(moi_nhat, "Dữ liệu mới nhất (recency)").

%% suy_dien_tien(+ChienLuoc): dùng các sự kiện trong da_tra_loi/2 làm dữ liệu ban đầu
suy_dien_tien(CL) :-
    (   chien_luoc(CL, _) -> true
    ;   throw(error(domain_error(chien_luoc, CL), suy_dien_tien/1)) ),
    retractall(wm(_, _, _)), retractall(da_ban(_)),
    retractall(chu_ky(_, _, _, _, _, _, _)),
    xoa_ket_qua_tam,
    findall(F-CF, da_tra_loi(F, CF), BanDau),       % thứ tự nhập = thời điểm
    forall(nth1(I, BanDau, F-CF), assertz(wm(F, CF, I))),
    length(BanDau, T0),
    vong_tien(1, T0, CL),
    luu_ket_qua_tien.

vong_tien(N, T0, CL) :-
    tap_xung_dot(TXD),
    (   TXD == []
    ->  true
    ;   chon_luat(CL, TXD, R),
        kich_hoat_tien(N, T0, TXD, R),
        N1 is N + 1,
        vong_tien(N1, T0, CL)
    ).

%% ---------- Khớp ----------
tap_xung_dot(TXD) :-
    nguong(Ng),
    findall(R, ( luat(R, DK, _, _),
                 \+ da_ban(R),
                 forall(member(D, DK), ( muc(D, X), hoan_tat(X) )),
                 ve_trai_tien(DK, VT), VT > Ng ),
            TXD).

muc(not(X), X) :- !.
muc(X, X).

cf_tien(X, CF) :- ( wm(X, C, _) -> CF = C ; CF = 0.0 ).

cf_dk_tien(not(X), C) :- !, cf_tien(X, C0), C is -C0.
cf_dk_tien(X, C) :- cf_tien(X, C).

ve_trai_tien(DK, VT) :- foldl(min_dk_tien, DK, 1.0, VT).
min_dk_tien(D, M0, M) :- cf_dk_tien(D, C), M is min(M0, C).

%% hoan_tat(+X): CF của X sẽ không thay đổi nữa
hoan_tat(X) :- hoan_tat(X, []).
hoan_tat(X, _) :- hoi(X, _, _, _), !.          % sự kiện người dùng cho: cố định
hoan_tat(X, DaXet) :- memberchk(X, DaXet), !.  % phòng vòng lặp trong KB
hoan_tat(X, DaXet) :-
    forall(luat(R, _, X, _), luat_xong(R, [X|DaXet])).

luat_xong(R, _) :- da_ban(R), !.
luat_xong(R, DaXet) :-                          % chắc chắn không kích hoạt được:
    luat(R, DK, _, _), nguong(Ng),             % có 1 điều kiện đã hoàn tất mà ≤ ngưỡng
    member(D, DK), muc(D, X), hoan_tat(X, DaXet),
    cf_dk_tien(D, C), C =< Ng, !.

%% ---------- Giải quyết xung đột ----------
chon_luat(uu_tien, [R|_], R).
% Khóa sắp xếp (-Điểm)-ViTrí: điểm cao nhất trước, hòa thì luật đứng trước thắng
chon_luat(cu_the, TXD, R) :-
    findall(K-R0, ( nth1(I, TXD, R0), luat(R0, DK, _, _),
                    length(DK, L), Am is -L, K = Am-I ), Ks),
    keysort(Ks, [_-R|_]).
chon_luat(moi_nhat, TXD, R) :-
    findall(K-R0, ( nth1(I, TXD, R0), luat(R0, DK, _, _),
                    thoi_diem_moi_nhat(DK, T), Am is -T, K = Am-I ), Ks),
    keysort(Ks, [_-R|_]).

thoi_diem_moi_nhat(DK, T) :-
    findall(T0, ( member(D, DK), muc(D, X), wm(X, _, T0) ), Ts),
    max_list([0|Ts], T).

%% ---------- Kích hoạt ----------
kich_hoat_tien(N, T0, TXD, R) :-
    luat(R, DK, KL, CFL),
    ve_trai_tien(DK, VT),
    Dong is CFL * VT,
    cf_tien(KL, Cu),
    gop(Cu, Dong, Moi),
    T is T0 + N,
    retractall(wm(KL, _, _)),
    assertz(wm(KL, Moi, T)),
    assertz(da_ban(R)),
    assertz(chu_ky(N, TXD, R, VT, Dong, Cu, Moi)).

%% Ghi kết quả vào da_suy_ra/3 để dùng chung ket_qua/1, da_xet/1, giai_thich_how/2
luu_ket_qua_tien :-
    forall(( chan_doan(H, _) ; trung_gian(H, _) ),
           ( cf_tien(H, CF),
             findall(kich_hoat(R, VT, D, Moi),
                     ( chu_ky(_, _, R, VT, D, _, Moi), luat(R, _, H, _) ), DaBan),
             findall(khong_kich_hoat(R, VT),
                     ( luat(R, DK, H, _), \+ da_ban(R), ve_trai_tien(DK, VT) ), KhongBan),
             append(DaBan, KhongBan, Vet),
             assertz(da_suy_ra(H, CF, Vet)) )).

%% ---------- Vết suy diễn tiến (để hiển thị) ----------
vet_tien(Dong) :-
    findall(D, dong_vet_tien(D), Dong).

dong_vet_tien(D) :-
    findall(S, ( wm(F, CF, _), hoi(F, _, T, _),
                 format(string(S), "~w (~2f)", [T, CF]) ), Ss),
    (   Ss == [] -> S0 = "(trống)" ; atomic_list_concat(Ss, "; ", S0) ),
    format(string(D), "Bộ nhớ làm việc ban đầu: ~w", [S0]).
dong_vet_tien(D) :-
    chu_ky(N, TXD, R, VT, Dong, Cu, Moi),
    luat(R, _, KL, CFL), ten(KL, TKL),
    atomic_list_concat(TXD, ", ", STXD),
    (   format(string(D), "Chu kỳ ~w: tập xung đột = {~w} → chọn ~w", [N, STXD, R])
    ;   format(string(D), "    ~w: CF = ~2f ⊕ (~2f × ~2f = ~2f) = ~2f",
               [TKL, Cu, CFL, VT, Dong, Moi])
    ).
dong_vet_tien(D) :-
    (   aggregate_all(max(N), chu_ky(N, _, _, _, _, _, _), Max)
    ->  N1 is Max + 1
    ;   N1 = 1 ),
    format(string(D), "Chu kỳ ~w: tập xung đột rỗng → dừng.", [N1]).
dong_vet_tien(D) :-
    findall(S, ( wm(X, CF, _), \+ hoi(X, _, _, _), ten(X, T),
                 format(string(S), "~w (~2f)", [T, CF]) ), Ss),
    (   Ss == [] -> S0 = "(không suy ra được gì)" ; atomic_list_concat(Ss, "; ", S0) ),
    format(string(D), "Các sự kiện mới được suy ra: ~w", [S0]).

%% ===================================================================
%% 7. KIỂM TRA TÍNH NHẤT QUÁN CỦA CƠ SỞ TRI THỨC
%%    (tránh lỗi "nhập sai dạng luật/sự kiện" – Chương 5)
%% ===================================================================
kiem_tra_kb :-
    findall(Loi, loi_kb(Loi), Lois),
    (   Lois == []
    ->  true
    ;   forall(member(L, Lois), print_message(error, format("Lỗi KB: ~w", [L]))),
        fail ).

loi_kb(trung_id_luat(R)) :-
    luat(R, _, _, _), aggregate_all(count, luat(R, _, _, _), N), N > 1.
loi_kb(cf_ngoai_khoang(R, CF)) :-
    luat(R, _, _, CF), ( CF < -1 ; CF > 1 ).
loi_kb(dieu_kien_khong_ro(R, X)) :-
    luat(R, DK, _, _), member(D, DK),
    ( D = not(X) -> true ; X = D ),
    \+ hoi(X, _, _, _), \+ luat(_, _, X, _).
loi_kb(ket_luan_khong_khai_bao(R, KL)) :-
    luat(R, _, KL, _), \+ chan_doan(KL, _), \+ trung_gian(KL, _).
loi_kb(thieu_thong_tin(H, Vi_tu)) :-
    chan_doan(H, _),
    member(Vi_tu, [lien_quan, mo_ta, xu_ly]),
    (   Vi_tu == lien_quan -> \+ lien_quan(H, _)
    ;   Vi_tu == mo_ta     -> \+ mo_ta(H, _)
    ;   \+ xu_ly(H, _, _) ).
loi_kb(khong_co_luat(H)) :-
    ( chan_doan(H, _) ; trung_gian(H, _) ), \+ luat(_, _, H, _).
loi_kb(chu_trinh(X)) :-                 % X phụ thuộc vào chính nó qua chuỗi luật
    ( chan_doan(X, _) ; trung_gian(X, _) ),
    once(phu_thuoc(X, X, [X])).

phu_thuoc(Goc, X, DaXet) :-
    luat(_, DK, X, _), member(D, DK), muc(D, Y),
    (   Y == Goc -> true
    ;   \+ memberchk(Y, DaXet), phu_thuoc(Goc, Y, [Y|DaXet]) ).
