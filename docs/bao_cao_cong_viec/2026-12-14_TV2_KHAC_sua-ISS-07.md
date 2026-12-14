# KHAC – Sửa và đóng lỗi ISS-07 (TV2)

**Ngày:** 2026-12-14 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã sửa cách tách gốc lệnh cho lệnh ghép/pipe trong `analysis/make_tables.py`, bổ sung cột `compound_count`, chạy lại bảng `O3_commands` của RUN-01 và đóng lỗi `ISS-07` theo quy trình kiểm tự động.

## Đã làm gì
- Cập nhật `_command_root` trong `analysis/make_tables.py` để cắt chuỗi tại `;`, `&&`, `||`, `|` trước khi lấy từ đầu tiên, loại bỏ dấu `;` thừa ở `whoami;`.
- Giữ quy ước 1 dòng `cowrie.command.input` = 1 lệnh để tổng O3 khớp tổng `n_commands` của O1, đồng thời thêm cột `compound_count` trong `_o3_command_rows` và `O3_commands` để đánh dấu số lệnh có ghép/pipe (như `whoami; uname -a; hostname; id` và `echo '...' | crontab -`).
- Thêm test `test_o3_command_root_strips_compound_separators_and_counts_compound` trong `analysis/tests/test_make_tables.py`.
- Chạy lại `analysis.make_tables` trên `data/processed/RUN-01` và đóng `ISS-07` trong `review/issues.md`.

## Kết quả
- Sản phẩm: `analysis/make_tables.py`, `analysis/tests/test_make_tables.py`, `results/RUN-01/O3_commands.csv`, `results/RUN-01/O3_commands.md`, `review/issues.md`, `BAN_GIAO.md`.
- Đã kiểm tra bằng cách:
  - `python -m pytest analysis/tests -q` → `33 passed, 1 warning`.
  - `python -m analysis.make_tables --run-dir data/processed/RUN-01 --scenario KB-03 --out-results results/RUN-01` → chỉ đổi `O3_commands.csv`/`.md`; `whoami;` không còn, `whoami` = 3 (`compound_count=1`), `echo` = 2 (`compound_count=1`), tổng O3 = 27 = O1.
  - `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → 35/35 khẳng định khớp (0 lệch).

## Còn thiếu / vướng mắc
- Không.

## Liên quan tới người khác
- Bàn giao: cập nhật nhật ký `BG-11` trong `BAN_GIAO.md` (đóng `ISS-07`, không còn lỗi mở trong `review/issues.md`).
- Cần review: bỏ bước review chéo theo quy trình nhóm từ 2026-12-14, thay bằng kiểm tự động ở trên.

## Các thành viên khác cần biết
- `O3_commands.csv` và `O3_commands.md` có thêm cột `compound_count`; tổng `command_count` vẫn bằng 27 và các bảng O1, O2, O3_logins, O4, O6 giữ nguyên.
