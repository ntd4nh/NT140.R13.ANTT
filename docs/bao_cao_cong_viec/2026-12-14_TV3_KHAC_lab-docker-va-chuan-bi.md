# KHAC – Dựng lab Docker và chạy phiên chuẩn bị (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 (có AI hỗ trợ) · **Trạng thái:** Xong

Đã dựng lab bằng Docker Compose: chạy được Cowrie 3.1.6 cùng cấu hình của TV1 mà không phải tự cài máy ảo. Lab đạt 15/15 phép kiểm cách ly. Phiên chuẩn bị trên lab này đã chạy thật lần đầu toàn bộ script nguồn VM-A, trả lời phần lớn các điểm [XM] và phát hiện thêm 1 lỗi (ISS-06).

## Đã làm gì
- **Lab:** `Implement/lab_docker/` gồm 2 container (honeypot `.20`, attacker `.10`) trên mạng Docker `internal` dải `192.168.239.0/24`, không publish cổng nào. Image Cowrie ghim theo digest; đã so `cowrie.cfg.dist` trong image với cấu hình TV1: chỉ khác dòng 813, 873.
- **Kiểm cách ly:** `kiem_cach_ly.sh` thử ra Internet từ cả hai container và từ shell giả (`wget`). Kết quả 15 đạt, 0 không đạt.
- **Phiên chuẩn bị `CHUAN-BI-DOCKER-01`:** chạy KB-01, 02, 03, 06, 07, 08, 09 và KB-03-THAT, rồi đối chiếu bằng `doi_chieu.py`, xử lý bằng `process_run` và `make_tables`.
- **Sửa `doi_chieu.py`** (phần soạn thay TV4) cho hai hành vi mới của Cowrie.

## Kết quả
- Sản phẩm:
  - `Implement/lab_docker/`: `docker-compose.yml`, `attacker/Dockerfile`, `kiem_cach_ly.sh`, `chay_chuan_bi.sh`, `README.md`.
  - `evidence/chuan_bi_docker_2026-12-14/`: log, nhật ký, transcript, bảng đối chiếu, kết quả kiểm cách ly, `SHA256SUMS`, `README.md`.
- Đã kiểm tra bằng cách:
  - Log có 11 phiên, 11/5 lần đăng nhập, 26 lệnh, đúng tổng mong đợi của `docs/03`.
  - `process_run` (`--op-tolerance-seconds 1.0`) gán 11/11 phiên `matched` đúng kịch bản.
  - Bảng đối chiếu: 90 dòng `khop`, 0 dòng `khong_khop`.
- Hai hành vi mới của Cowrie 3.1.6:
  - `input` của `command.failed` có dấu cách thừa ở cuối;
  - lệnh `echo … >> file` sinh `session.file_download` có `destfile`, không có `url`.

## Còn thiếu / vướng mắc
- Lab Docker **không thay** lab VMware cho RUN-01, và **không thay** BG-04 (kiểm cách ly độc lập lab của TV1).
- Không thử được nguồn Host (KB-05, KB-01 từ Windows).
- Đối chứng KB-03 chạy trên container nhân WSL2, không phải VM Ubuntu.

## Liên quan tới người khác
- Bàn giao: BG-11 (TV3 → TV2) gửi thêm **ISS-06**: `command_supported` gán sai vì dấu cách thừa. ISS-05 đã xác nhận trên log Cowrie thật.
- Cần review / quyết định:
  - **Cả nhóm:** có dùng lab Docker cho phiên chuẩn bị và WP-09 không.
  - **TV1:** xem cấu hình honeypot trong Docker có đúng ý không.
  - **TV4:** duyệt phần sửa `doi_chieu.py`.

## Các thành viên khác cần biết
- Ai có Docker Desktop đều chạy được lab: xem `Implement/lab_docker/README.md`. Phải chạy `./kiem_cach_ly.sh` trước khi chạy kịch bản.
- Khi đếm "tải tệp" hoặc IOC, phải tách các sự kiện `file_download` không có `url` (ghi file, không phải tải qua mạng).
