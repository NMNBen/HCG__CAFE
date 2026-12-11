# Hệ chuyên gia chẩn đoán dịch hại cây cà phê

Đồ án học phần **Hệ chuyên gia**. Hệ thống dựa trên luật, dùng **hệ số chắc chắn
Stanford (CF – MYCIN)**, có giải thích **Why / How**, và hỗ trợ cả hai phương pháp suy diễn:

| Chế độ trên web | Phương pháp | Cách hoạt động |
|---|---|---|
| Hỏi đáp | **Suy diễn lùi** (goal-driven) | Bắt đầu từ giả thuyết, chỉ hỏi những câu cần để chứng minh nó |
| Chọn triệu chứng | **Suy diễn tiến** (data-driven) | Người dùng khai báo trước dữ liệu; lặp chu kỳ khớp → giải quyết xung đột → kích hoạt tới khi không suy ra thêm được gì |

Suy diễn tiến có 3 chiến lược giải quyết xung đột: ưu tiên theo thứ tự luật, luật cụ thể
nhất, dữ liệu mới nhất (recency). Với cùng dữ liệu, hai phương pháp cho cùng CF (đã kiểm thử).

- Cơ sở tri thức và máy suy diễn: **SWI-Prolog**
- Ứng dụng desktop (giao diện chính): **Python + PySide6 (Qt)**
- Giao diện web (phụ): **Python + Streamlit**
- Cả hai giao diện nối với Prolog qua cùng một lớp `app/prolog_bridge.py` (thư viện `pyswip`)

## Cấu trúc

```
ca_phe_es/
├── docs/01_bang_tri_thuc.md   Bảng tri thức: bệnh, câu hỏi, luật, CF, ca tính tay
├── prolog/
│   ├── kb.pl                  Cơ sở tri thức (chỉ chứa tri thức)
│   ├── engine.pl              Máy suy diễn lùi + CF + giải thích Why/How
│   ├── cli.pl                 Giao diện dòng lệnh
│   └── test_engine.pl         Kiểm thử tự động (plunit)
├── app/
│   ├── prolog_bridge.py       Cầu nối Python ↔ Prolog (dùng chung)
│   ├── gui_app.py             Ứng dụng desktop: cửa sổ chính và 5 màn hình
│   ├── gui_widgets.py         Thành phần giao diện: thẻ kết luận, thanh CF, biểu đồ CF…
│   ├── gui_theme.py           Bảng màu và stylesheet
│   ├── bao_cao.py             Tạo báo cáo chẩn đoán HTML
│   ├── lich_su.py             Lưu lịch sử chẩn đoán (data/lich_su.json)
│   └── streamlit_app.py       Giao diện web
├── requirements.txt
├── chay_gui.bat               Chạy ứng dụng desktop (nhấp đúp)
└── chay_web.bat               Chạy giao diện web (nhấp đúp)
```

## Cài đặt

1. Cài [SWI-Prolog](https://www.swi-prolog.org/download/stable) (đã thử với bản 10.0.2) và thêm vào PATH.
2. Cài thư viện Python (đã thử với Python 3.13):

   ```
   pip install -r requirements.txt
   ```

## Chạy

| Việc | Lệnh (chạy trong thư mục `ca_phe_es`) |
|---|---|
| **Ứng dụng desktop** | `python app/gui_app.py` hoặc nhấp đúp `chay_gui.bat` |
| Web | `streamlit run app/streamlit_app.py` hoặc nhấp đúp `chay_web.bat` |
| Dòng lệnh | `cd prolog` rồi `swipl -g chay -t halt cli.pl` |
| Kiểm thử | `cd prolog` rồi `swipl -g run_tests -t halt test_engine.pl` |

## Ứng dụng desktop

| Màn hình | Chức năng |
|---|---|
| Trang chủ | Giới thiệu, số liệu cơ sở tri thức, chọn cách chẩn đoán |
| Chẩn đoán hỏi đáp | Suy diễn lùi: chọn bộ phận → trả lời từng câu (phím tắt 1–5, W = giải thích WHY, Backspace = quay lại) → kết quả, giải thích HOW |
| Chẩn đoán theo triệu chứng | Suy diễn tiến: khai báo quan sát theo 4 nhóm, chọn chiến lược giải quyết xung đột, xem bảng chu kỳ khớp → chọn → kích hoạt |
| Cơ sở tri thức | Duyệt kết luận, tìm kiếm luật sản xuất, danh sách câu hỏi |
| Lịch sử chẩn đoán | Phiên đã hoàn tất được lưu tự động; xem lại, xuất báo cáo HTML, xóa |

## Kiến trúc

```
PySide6 / Streamlit ──► prolog_bridge.py ──► engine.pl ──► kb.pl
     ▲  câu hỏi + Why / kết quả + How  ◄───────────┘
```

Khi cần thông tin chưa biết, máy suy diễn dừng và trả về câu hỏi (`buoc(hoi(F))`).
Sau khi người dùng trả lời, suy diễn chạy lại. Các sự kiện đã biết được giữ trong
bộ nhớ làm việc nên không hỏi lại. Giao diện web nạp lại câu trả lời của từng phiên
trước mỗi lần suy diễn, nên nhiều người dùng cùng lúc không ảnh hưởng nhau.

> Kết quả chỉ mang tính tham khảo. Hoạt chất thuốc cần đối chiếu với Danh mục thuốc
> BVTV được phép sử dụng tại Việt Nam đang hiện hành.
