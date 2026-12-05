# WP-08 – Bộ sinh bảng phân tích (TV2)

**Ngày:** 2026-12-03 · **Người làm:** TV2 · **Trạng thái:** Xong một phần

Đã viết generator O1/O4/O6 và O2/O3; chưa có RUN-01 nên chưa sinh bảng thật hoặc đủ điều kiện gửi BG-09.

## Đã làm gì
- Tạo `analysis/make_tables.py`: đọc `events.csv`/`sessions.csv`, sinh mỗi bảng thành CSV và Markdown có đơn vị, nguồn dữ liệu, tên script; đầu ra không có thời điểm sinh.
- O1 giữ mọi phiên và trạng thái gắn kịch bản; O4 chọn một phiên, từ chối scenario mơ hồ; O6 tách ma trận phiên và lần đăng nhập. O2/O3 được bổ sung, gồm che password với `tham_khao`.
- Thêm tests chạy trên fixture và bản sao smoke test trong `tmp_path`; cập nhật hướng dẫn tại `analysis/README.md`.

## Kết quả
- Sản phẩm: `analysis/make_tables.py`, `analysis/tests/test_make_tables.py`, `analysis/README.md`.
- Kiểm tra: `python -m pytest analysis/tests -q` → 30 passed, 1 cảnh báo deprecation từ plugin `anyio`.
- Kết quả smoke test trong test: 8 phiên (5 SSH, 3 Telnet); phân bố phiên theo (IP nguồn, giao thức) là `.10/ssh=3`, `.10/telnet=2`, `.1/ssh=2`, `.1/telnet=1`; tổng lần đăng nhập là 8. Bản sao xử lý và bảng đều ghi ra thư mục pytest tạm.
- `data/raw/` không được ghi; `results/` chưa có bảng sinh từ RUN. `data/raw/RUN-01/` chưa tồn tại và BG-06 vẫn "Chưa".

## Còn thiếu / vướng mắc
- Chưa có log RUN thật nên O1/O4/O6 chưa phải bảng kết quả, BG-09 chưa đủ điều kiện và vẫn "Chưa".

## Liên quan tới người khác
- Bàn giao: BG-09 → TV4 chưa gửi; cần log thật, script sinh bảng và metadata đơn vị/nguồn.
- Cần review: TV3 có thể kiểm generator và test.

## Các thành viên khác cần biết
- Dữ liệu `tham_khao`/`minh_hoa` chỉ được dùng với `--allow-minh-hoa`, ghi ngoài workspace, tên file `MINH_HOA_` và có disclaimer.
- Không sinh đầu ra từ fixture hoặc smoke test vào `data/processed/` hay `results/`.
