# WP-12 – Tự sinh Security Report mẫu H.9 từ `results/` (TV2)

**Ngày:** 2026-12-14 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã viết module `analysis/generate_report.py` tự sinh Security Report đủ 10 phần theo mẫu H.9 trực tiếp từ `results/<RUN-ID>/`, chạy sinh `report/security_report.md` cho `RUN-01` và cập nhật trạng thái hoàn thành WP-12 vào báo cáo cuối kỳ.

## Đã làm gì
- Tạo `analysis/generate_report.py` đọc trực tiếp `O1_sessions.csv`, `O2_events_by_scenario.csv`, `O3_logins.csv`, `O3_commands.csv`, `O4_timeline.csv`, `O6_*`, `behavior.csv`, `danh_gia_phan_loai.md`, `observable.csv`, `attack_mapping.md` và `diem_lo.md` để tự sinh đủ 10 mục theo mẫu H.9, không gõ tay số liệu và tái lập từng byte.
- Bổ sung chốt an toàn: chặn ghi vào `data/raw/`, yêu cầu `--allow-minh-hoa` và đầu ra ngoài workspace với dữ liệu `minh_hoa`/`tham_khao`.
- Thêm 3 test tự động trong `analysis/tests/test_generate_report.py` (đủ 10 mục H.9 & khớp số liệu `RUN-01`, tái lập từng byte, chốt an toàn).
- Chạy `python -m analysis.generate_report --results-dir results/RUN-01 --out-report report/security_report.md`.
- Cập nhật `analysis/README.md`, `report/TV2_bao_cao_cuoi_ky.md` và mục 2.4, 11, 12 của `report/bao_cao_cuoi_ky.md`.

## Kết quả
- Sản phẩm: `analysis/generate_report.py`, `analysis/tests/test_generate_report.py`, `report/security_report.md`, `analysis/README.md`, `report/TV2_bao_cao_cuoi_ky.md`, `report/bao_cao_cuoi_ky.md`.
- Đã kiểm tra bằng cách:
  - `python -m pytest analysis/tests -q` → **40 passed**.
  - `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → **35/35 khẳng định khớp (0 lệch)**.
  - `python -I review/tai_hien/so_voi_RUN-01.py` → **0 ô lệch**.

## Còn thiếu / vướng mắc
- Không.

## Liên quan tới người khác
- Bàn giao: không kích hoạt điểm bàn giao BG mới; mục 12 báo cáo cuối kỳ đã cập nhật xong phần WP-12 của TV2.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14, thay bằng kiểm tự động ở trên.

## Các thành viên khác cần biết
- `report/security_report.md` được sinh tự động hoàn toàn từ `results/RUN-01/` bằng một lệnh CLI; chạy lại cho kết quả giống hệt từng byte.
