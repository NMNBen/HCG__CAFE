/*  cli.pl — GIAO DIỆN DÒNG LỆNH (để chạy thử máy suy diễn)
    Chạy:  swipl cli.pl      rồi gõ   ?- chay.
    hoặc:  swipl -g chay -t halt cli.pl
*/
:- encoding(utf8).
:- ensure_loaded(engine).

chay :-
    set_stream(user_output, encoding(utf8)),
    set_stream(user_input,  encoding(utf8)),
    bat_dau_phien,
    format("~n=== HỆ CHUYÊN GIA CHẨN ĐOÁN DỊCH HẠI CÂY CÀ PHÊ ===~n"),
    catch(( hoi_bo_phan,
            vong_hoi(0, SoCau),
            format("~n(Đã hỏi ~w câu)~n", [SoCau]),
            in_ket_qua,
            menu_how ),
          het_du_lieu_nhap,
          format("~nKết thúc (hết dữ liệu nhập).~n")).

%% ---------- Câu hỏi sàng lọc ----------
hoi_bo_phan :-
    format("~nBộ phận nào của cây có biểu hiện bất thường?~n"),
    findall(B-T, bo_phan(B, T), BTs),
    forall(nth1(I, BTs, _-T), format("  ~w. ~w~n", [I, T])),
    format("Nhập các số, cách nhau dấu cách (Enter = xét tất cả): "),
    doc_dong(S),
    split_string(S, " ,", " ,", Phan),
    findall(B, ( member(P, Phan), number_string(I, P), nth1(I, BTs, B-_) ), DS),
    chon_bo_phan(DS).

%% ---------- Vòng hỏi – suy diễn ----------
vong_hoi(N0, N) :-
    buoc(Kq),
    (   Kq == xong
    ->  N = N0
    ;   Kq = hoi(F),
        N1 is N0 + 1,
        hoi_mot_cau(N1, F),
        vong_hoi(N1, N)
    ).

hoi_mot_cau(So, F) :-
    hoi(F, _, _, CauHoi),
    format("~nCâu ~w. ~w~n", [So, CauHoi]),
    forall(muc_tra_loi(K, Nhan, _), format("  ~w. ~w~n", [K, Nhan])),
    format("  w. Tại sao hỏi câu này?~n> "),
    doc_dong(S),
    (   S == "w"
    ->  giai_thich_why(Dong), in_dong(Dong),
        hoi_mot_cau(So, F)
    ;   number_string(K, S), muc_tra_loi(K, _, CF)
    ->  tra_loi(F, CF)
    ;   format("Lựa chọn không hợp lệ, hãy nhập 1-5 hoặc w.~n"),
        hoi_mot_cau(So, F)
    ).

%% ---------- Kết quả ----------
in_ket_qua :-
    ket_qua(KQ),
    format("~n================ KẾT QUẢ CHẨN ĐOÁN ================~n"),
    (   KQ == []
    ->  format("Không phát hiện dịch hại (cây khỏe mạnh hoặc chưa đủ bằng chứng).~n")
    ;   forall(nth1(I, KQ, H-CF), in_mot_ket_luan(I, H, CF))
    ).

in_mot_ket_luan(I, H, CF) :-
    chan_doan(H, Ten), muc_do(CF, MD),
    mo_ta(H, MoTa), xu_ly(H, CanhTac, Thuoc),
    format("~n~w. ~w~n   Độ chắc chắn: CF = ~2f (~w)~n", [I, Ten, CF, MD]),
    format("   Mô tả: ~w~n", [MoTa]),
    format("   Biện pháp canh tác: ~w~n", [CanhTac]),
    format("   Thuốc (tham khảo): ~w~n", [Thuoc]).

menu_how :-
    da_xet(DS),
    format("~n--- Các giả thuyết đã xét ---~n"),
    forall(nth1(I, DS, H-CF),
           ( chan_doan(H, T), muc_do(CF, MD),
             format("  ~w. ~w: CF = ~2f (~w)~n", [I, T, CF, MD]) )),
    format("Nhập số để xem giải thích HOW (Enter để thoát): "),
    doc_dong(S),
    (   S == ""
    ->  format("Kết thúc phiên chẩn đoán.~n")
    ;   number_string(I, S), nth1(I, DS, H-_)
    ->  format("~n"), giai_thich_how(H, Dong), in_dong(Dong),
        menu_how
    ;   menu_how
    ).

%% ---------- Tiện ích ----------
doc_dong(S) :-
    read_line_to_string(user_input, S0),
    (   S0 == end_of_file
    ->  throw(het_du_lieu_nhap)
    ;   string_lower(S0, S1), normalize_space(string(S), S1) ).

in_dong(Dong) :- forall(member(D, Dong), format("~w~n", [D])).
