# WP-11 – Chạy lượt hỗn hợp đánh giá bộ phân loại H.6 trên lab Docker (TV2)

**Ngày:** 2026-12-15 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã chạy lượt hỗn hợp gồm 5 phiên đa hành vi và ca bẫy (`HH-01` → `HH-05`) trên `Implement/lab_docker`, cho `analysis.classify` tự gán nhãn không truyền `scenario_id` và đạt **5/5 phiên đúng hoàn toàn** (0 FP, 0 FN).

## Đã làm gì
- Chạy 5 phiên SSH thật trên Cowrie 3.1.6 (`lab_docker`, mạng `internal: true`): `HH-01` (2 sai + `uname -a` + ca bẫy `crontab -l`), `HH-02` (`whoami` + `wget` + `history -c`), `HH-03` (3 sai + lệnh thường `pwd`, `echo`), `HH-04` (`exec` không PTY ghép `&&` ghi `authorized_keys`), `HH-05` (ngắt không đăng nhập).
- Lưu log gốc, `tty/`, `client_records.json`, `run_note.txt`, `SHA256SUMS` và bảng đánh giá tại `evidence/luot_hon_hop_docker_2026-12-15/`.
- Chạy `analysis.process_run` + `analysis.classify` không dùng `scenario_id` và đối chiếu TP/FP/FN cho từng nhóm B1–B5.
- Cập nhật mục 12 của `report/bao_cao_cuoi_ky.md` (giữ nguyên toàn bộ số liệu `RUN-01`).

## Kết quả
- Sản phẩm: `evidence/luot_hon_hop_docker_2026-12-15/`, `report/bao_cao_cuoi_ky.md`.
- Đã kiểm tra bằng cách:
  - `analysis.process_run` (exit 0) + `analysis.classify` (exit 0) → **5/5 phiên khớp nhãn kỳ vọng** (`B2+B3`, `B3+B4+B5`, `B2`, `B3+B5`, `B1`), **0 FP, 0 FN**.
  - `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → 40/40 khẳng định khớp (0 lệch).

## Còn thiếu / vướng mắc
- Ghi chú minh bạch trong `danh_gia_hon_hop.md`: kịch bản do TV2 duyệt với gợi ý từ AI; nếu muốn blind test không có AI, TV3 có thể tự soạn thêm.

## Liên quan tới người khác
- Bàn giao: không thay đổi `RUN-01` hay `BAN_GIAO.md`.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14.

## Các thành viên khác cần biết
- `analysis.classify` vượt qua các ca bẫy (`crontab -l`, lệnh thường `pwd`/`echo`) và phiên đa hành vi `B3+B4+B5`, đồng thời xác nhận hoạt động gom liên phiên trong cửa sổ 5 phút (`CUA_SO_GIAY = 300`).
