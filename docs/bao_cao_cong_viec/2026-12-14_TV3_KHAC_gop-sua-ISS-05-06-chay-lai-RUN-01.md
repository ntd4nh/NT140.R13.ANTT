# KHÁC – Gộp bản sửa ISS-05/06 vào main, chạy lại bảng RUN-01 (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 · **Trạng thái:** Xong

Bản sửa ISS-05 và ISS-06 (commit `defb6f6`, chưa vào main vì PR #7 được gộp trước đó) đã được gộp lên `main` mới. RUN-01 đã được chạy lại: O3 nay khớp O1 (27 lệnh), lệnh không tồn tại có `command_supported = unsupported`. Hai lỗi đã đóng.

## Đã làm gì
- Tạo nhánh từ `main` (`29c0297`) và gộp `defb6f6`. Giải xung đột ở `BAN_GIAO.md` và `review/issues.md` bằng cách giữ cả hai phía.
- Chạy lại `process_run` trên `data/raw/RUN-01`, cùng tham số TV1 đã dùng (`--logbook experiments/nhat_ky_thu_nghiem.csv`). Sau đó chạy `make_tables --scenario KB-03`.
- Đóng ISS-05, ISS-06 theo quy trình mới (bỏ review, thay bằng kiểm tự động có minh chứng).
- Sửa dòng giới hạn trong `report/TV1_bao_cao_cuoi_ky.md`. Dòng cũ còn ghi hai lỗi đang mở.

## Kết quả
- Sản phẩm:
  - `data/processed/RUN-01/events.csv`: chỉ đổi đúng một ô, `cowrie.json:69` từ `unknown` sang `unsupported`.
  - `results/RUN-01/O3_commands.*`: `nt140_cmd_khong_ton_tai` từ 2 xuống 1.
  - Các file còn lại có nội dung không đổi.
- Đã kiểm tra bằng cách:
  - `python -m pytest -q analysis/tests` → 32 passed.
  - Chạy lại vào thư mục tạm rồi so với bản của TV1: `sessions.csv` giống từng byte; báo cáo chất lượng chỉ khác kiểu xuống dòng.
  - Đếm độc lập: tổng O3 = 27, tổng `n_commands` của O1 = 27, số `cowrie.command.input` trong `cowrie.json` = 27.

## Còn thiếu / vướng mắc
- Không.

## Liên quan tới người khác
- Bàn giao: BG-11 → TV2: cập nhật, ISS-05 và ISS-06 đã đóng. BG-09 (bảng RUN-01) → TV4: O3 đã đổi, TV4 dùng bản mới.
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- Từ nay O3 = O1 = 27 lệnh. Mọi chỗ còn ghi "28 lệnh" là số cũ.
