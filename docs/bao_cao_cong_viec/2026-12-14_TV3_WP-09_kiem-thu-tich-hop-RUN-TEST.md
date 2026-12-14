# WP-09 – Kiểm thử tích hợp RUN-TEST-DOCKER-01 (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 · **Trạng thái:** Xong

WP-09 đạt. TV3 tự chạy lại các kịch bản nguồn VM-A trên lab Docker ở máy mình, không cần TV1, TV4. Bộ xử lý của TV2 cho số đúng, và kết quả trùng RUN-01 từng ô (0 ô lệch).

## Đã làm gì
- Kiểm cách ly lab Docker (15/15 đạt). Dọn log để lượt chạy bắt đầu từ log trống.
- Chạy KB-01, 02, 03, 06, 07, 08, 09 và KB-03-THAT với mã `RUN-TEST-DOCKER-01`.
- Đóng gói log như `data/raw/` (có `run_note.txt`, `SHA256SUMS`) vào `evidence/`. Chạy `process_run`, `make_tables`, `doi_chieu.py`, phép đếm độc lập và phép so với RUN-01.
- Sửa hai chỗ: `chay_chuan_bi.sh` gọi đúng `kb_vma.py` cho KB-09; script nhận mã `RUN-TEST…`.

## Kết quả
- Sản phẩm: `review/kiem_thu_tich_hop.md`, `evidence/run_test_docker_2026-12-14/`, `review/tai_hien/so_voi_RUN-01.py`.
- Đã kiểm tra bằng cách:
  - Đếm độc lập → KHỚP (11 phiên; 11/5 lần đăng nhập thất bại/thành công; 24 lệnh).
  - Đối chiếu nhật ký ↔ log → 88 `khop`, 18 `khong_co_su_kien_rieng`, 0 `khong_khop`, 0 `mo_ho`.
  - So từng KB với RUN-01 → 0 ô lệch.
  - O3 = O1 = 24.
  - Lệnh không tồn tại là `unsupported`.

## Còn thiếu / vướng mắc
- Không kiểm được nguồn host `.1` (KB-01 Host, KB-05) và lệch giờ (δ = 0 trên Docker). Lý do ghi ở mục 5 báo cáo.

## Liên quan tới người khác
- Bàn giao: BG-11: không phát sinh lỗi mới.
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- Luồng thu thập → xử lý → bảng đã được tái lập trên máy thứ hai với số y hệt. Có thể nêu điều này trong báo cáo cuối kỳ làm bằng chứng tái lập.
