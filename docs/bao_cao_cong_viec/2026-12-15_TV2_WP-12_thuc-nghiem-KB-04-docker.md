# WP-12 – Thực nghiệm bổ sung KB-04 trên lab Docker (TV2)

**Ngày:** 2026-12-15 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã chạy thực nghiệm bổ sung `KB-04` (`wget` tệp văn bản vô hại từ HTTP server nội bộ) trên `Implement/lab_docker`, thu log Cowrie 3.1.6 thật và xác nhận `analysis.classify` phát hiện được **`B4`** và **`T1105 Ingress Tool Transfer`**.

## Đã làm gì
- Khởi động `honeypot` (`cowrie/cowrie:3.1.6`, mạng Docker `internal: true`, `Ports={}`) và kiểm tra chặn kết nối ra ngoài (`1.1.1.1:80` → `Network is unreachable`).
- Dựng `http.server` trên container nguồn `192.168.239.10:8000` phục vụ tệp vô hại `test_kb04.txt` (78 byte), kết nối SSH vào `192.168.239.20:2222` chạy `wget http://192.168.239.10:8000/test_kb04.txt`, `ls -la test_kb04.txt`, `exit`.
- Lưu toàn bộ minh chứng thật (`cowrie.json`, `cowrie_stdout.log`, `tty/`, `run_note.txt`, `SHA256SUMS`, `README.md`) tại `evidence/kb04_docker_2026-12-15/`.
- Chạy `analysis.process_run` và `analysis.classify` trên bản sao tạm để kiểm chứng nhánh `B4`/`T1105`.

## Kết quả
- Sản phẩm: `evidence/kb04_docker_2026-12-15/` (không ghi vào `data/raw/`).
- Đã kiểm tra bằng cách:
  - `analysis.process_run` (exit 0) + `analysis.classify` (exit 0) → phiên `c1e42114bceb` gán `B3+B4`, mapping có **`T1105 Ingress Tool Transfer`** với căn cứ `cowrie.json:7`.
  - Phát hiện cơ chế chống SSRF mặc định của Cowrie 3.1.6 chặn `wget` tới IP RFC1918 (`Attempt to access blocked network address` trong `cowrie_stdout.log`) và in lỗi DNS bất thường cho IP số.

## Còn thiếu / vướng mắc
- Do Cowrie 3.1.6 chặn SSRF tới IP riêng `192.168.239.10`, sự kiện `cowrie.session.file_download` không phát sinh ở dải IP nội bộ này (nhưng lệnh `wget` vẫn được ghi ở `cowrie.command.input` và kích hoạt `B4`/`T1105`).

## Liên quan tới người khác
- Bàn giao: không thay đổi `RUN-01` hay `BAN_GIAO.md`.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14.

## Các thành viên khác cần biết
- Đây là thực nghiệm bổ sung trên lab Docker (mã `CHUAN-BI-KB04-DOCKER-01`), tách biệt với `RUN-01` trên VMware.
