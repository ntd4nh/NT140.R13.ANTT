# WP-09 – Kiểm lại ISS-01 → ISS-03 và review bộ sinh bảng WP-08 (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 (có AI hỗ trợ) · **Trạng thái:** Xong

ISS-01, ISS-02, ISS-03 của TV2 đã sửa đúng và được **đóng**. Bộ sinh bảng WP-08 đạt có điều kiện: bảng khớp phép đếm độc lập trên smoke test, nhưng có một lỗi mới mức trung bình (**ISS-05**) cần sửa trước khi sinh bảng từ RUN-01.

## Đã làm gì
- Chạy lại test của TV2 trên máy TV3 (Windows 11, Python 3.11.9) và tái hiện từng lỗi trên bản sao smoke test trong thư mục tạm.
- ISS-01: thử thêm dung sai quá lớn (5 s) để chắc rằng bản sửa không gán nhầm kịch bản.
- Review `analysis/make_tables.py`: chạy hai lần, thử ghi vào `data/raw/`, so O3/O6 với phép đếm thẳng từ `cowrie.json` gốc, sinh O4 cho một phiên.

## Kết quả
- Sản phẩm: `review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md`; `review/issues.md` (đóng ISS-01→03, thêm ISS-05).
- Đã kiểm tra bằng cách:
  - `python -m pytest analysis/tests -q` → 30 passed.
  - δ=0,5 s kèm `--op-tolerance-seconds 1.0` → 6/6 phiên đăng nhập `matched`; nếu bỏ dung sai thì vẫn như cũ (2 phiên Telnet `unmatched`).
  - Dung sai 5 s → 2 phiên `ambiguous`, có cảnh báo chồng lấn, không phiên nào bị gán nhầm.
  - `make_tables` chạy 2 lần cho đầu ra giống nhau từng byte. O6 (phiên và lần đăng nhập theo nguồn × giao thức) và O3 (`whoami=4`, `exit=4`) khớp phép đếm độc lập. Ghi vào `data/raw/` bị chặn với mã thoát 2.
  - SHA-256 của `evidence/` trước và sau khi chạy không đổi.

## Còn thiếu / vướng mắc
- **ISS-05:** O3 đếm cả `command.input` lẫn `command.failed`, nên một lệnh không tồn tại bị tính 2 lần. Smoke test không có `command.failed` nên chưa lộ, nhưng RUN-01 thì chắc chắn có (KB-03 bước 12).
- Kiểm tra cách ly độc lập (BG-04) vẫn chưa làm: cần lab trên máy TV1, không làm được từ máy TV3.

## Liên quan tới người khác
- Bàn giao: BG-11 (TV3 → TV2) gửi cập nhật: đóng ISS-01→03, mở ISS-05.
- Cần review: không có. Đây là review của TV3 cho sản phẩm TV2.

## Các thành viên khác cần biết
- TV2 sửa ISS-05 trước khi sinh bảng O3 cho RUN-01.
- Khi chạy RUN-01 với nhật ký một dòng, nên dùng `--op-tolerance-seconds 1.0`. Ghi giá trị đã dùng vào `do_lech_gio.md` và tính khoảng nghỉ theo `experiments/quy_uoc_nhat_ky.md` mục 4.
