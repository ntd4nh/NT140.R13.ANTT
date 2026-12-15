# KHÁC – Kiểm lại ISS-07 và báo cáo cuối kỳ sau thay đổi của TV2 (TV3)

**Ngày:** 2026-12-15 · **Người làm:** TV3 · **Trạng thái:** Xong

ISS-07 đã sửa đúng. Báo cáo cuối kỳ sau khi TV2 cập nhật vẫn khớp số liệu (40/40). Phát hiện và sửa 2 con số sai trong lời văn: "9 kịch bản" (đúng là 8) và "O4 18 sự kiện" (đúng là 21).

## Đã làm gì
- Chạy pytest (40 passed). Chạy lại script kiểm số liệu, sau khi thêm 5 khẳng định mới.
- ISS-07:
  - Sinh lại O1–O6 vào thư mục tạm, so với bản trong repo.
  - Đếm O3 độc lập.
  - Thử `_command_root` với các ca biên.
- So `analysis.classify` với `results/RUN-01/`. Sinh lại `report/security_report.md` để so với bản trong repo.
- Sửa "9 kịch bản" ở `report/bao_cao_cuoi_ky.md`, `report/TV1_bao_cao_cuoi_ky.md`, `report/TV2_bao_cao_cuoi_ky.md`. Sửa "18 sự kiện" ở `report/TV2_bao_cao_cuoi_ky.md`.

## Kết quả
- Sản phẩm: `review/ra_soat_BG-13_bao_cao_cuoi_ky.md` mục 6; `review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` (40 khẳng định); các bản sửa nêu trên.
- Đã kiểm tra bằng cách: `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → 40/40 khớp.
  - Bảng sinh lại và `security_report.md` giống bản trong repo.
  - `classify` trùng nội dung, chỉ khác dòng metadata.

## Còn thiếu / vướng mắc
- Không. Hai lưu ý (tách lệnh không xét dấu nháy; hai script phân loại cùng tồn tại) ghi ở mục 6 biên bản, không mở issue.

## Liên quan tới người khác
- Bàn giao: BG-11 (TV2 → TV3, ISS-07): đã nhận, xác nhận đóng.
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- RUN-01 có **8 kịch bản khác nhau** (9 lượt, vì KB-01 chạy từ 2 nguồn). Đừng ghi "9 kịch bản".
