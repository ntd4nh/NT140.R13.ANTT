# WP-12 – Thử nghiệm cải thiện mồi Cowrie (`v1` vs `v2`) trên lab Docker (TV2)

**Ngày:** 2026-12-15 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã tạo cấu hình mồi `v2` (`Implement/lab_docker/cowrie_moi_v2.cfg`), chạy đối chiếu cùng 9 lệnh giữa cấu hình mặc định `v1` và `v2` trên `Implement/lab_docker`, lưu transcript thật và cập nhật bảng so sánh điểm lộ vào `report/bao_cao_cuoi_ky.md`.

## Đã làm gì
- Tạo `Implement/lab_docker/cowrie_moi_v2.cfg` thay đổi 3 dòng so với `Implement/lab/cowrie/cowrie.cfg`: `hostname = app-srv-01`, `internet_facing_ip = 192.168.239.20`, `ssh_version = OpenSSH_9.2p1 Debian-2+deb12u3, OpenSSL 3.0.13 30 Jan 2024`.
- Chạy cùng chuỗi 9 lệnh trên `v1` (`192.168.239.20`) và `v2` (`192.168.239.21`) trong mạng Docker `internal: true`, thu `transcript_v1_mac_dinh.txt` và `transcript_v2_cai_thien.txt`, sau đó tắt toàn bộ container (`docker compose down`).
- Viết bảng đối chiếu `evidence/cai_thien_moi_docker_2026-12-15/so_sanh_diem_lo_v1_v2.md` và cập nhật mục 8, mục 12 trong `report/bao_cao_cuoi_ky.md` (giữ nguyên toàn bộ số liệu `RUN-01`).

## Kết quả
- Sản phẩm: `Implement/lab_docker/cowrie_moi_v2.cfg`, `evidence/cai_thien_moi_docker_2026-12-15/`, `report/bao_cao_cuoi_ky.md`.
- Đã kiểm tra bằng cách:
  - Đối chiếu trực tiếp 2 transcript thật: `v2` khắc phục được **D9** (`app-srv-01`), **D2/D5** (`ssh -V` khớp banner `OpenSSH_9.2p1`), và phần IP của **D4** (`192.168.239.20`); các điểm lộ **D3** (`/etc/passwd`), **D6** (`ESC[4h`), bit multicast MAC của **D4** vẫn tồn tại.
  - `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → 40/40 khẳng định khớp (0 lệch).

## Còn thiếu / vướng mắc
- Không (cấu hình gốc `Implement/lab/cowrie/cowrie.cfg` và số liệu `RUN-01` không bị thay đổi).

## Liên quan tới người khác
- Bàn giao: không kích hoạt BG mới.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14.

## Các thành viên khác cần biết
- File `Implement/lab_docker/cowrie_moi_v2.cfg` chỉ dùng cho thực nghiệm đối chiếu điểm lộ; không thay thế cấu hình `RUN-01`.
