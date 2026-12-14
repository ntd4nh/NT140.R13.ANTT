# WP-10/WP-12 – Ghép báo cáo cuối kỳ (TV4)

**Ngày:** 2026-12-14 · **Người làm:** TV4 · **Trạng thái:** Xong một phần (thiếu phần cuối kỳ của TV2)

Đã ghép `report/bao_cao_cuoi_ky.md` theo mẫu security report H.9 (10 phần), thêm bảng đóng góp và việc còn lại. Bản ghép đã gửi TV3 rà soát (BG-13).

## Đã làm gì
- Ghép phần TV1, TV3 (bản cuối kỳ), phần TV2 (bản tiến độ, kèm sản phẩm trong `analysis/`) và phần của TV4 (nhận xét WP-08, WP-11).
- Mọi số lấy từ bảng do script sinh trong `results/RUN-01/` hoặc file có đường dẫn. Việc chưa làm ghi "dự kiến".
- Khuyến nghị phòng vệ chỉ gắn với hành vi đã quan sát (B2, B3, B5, bot exec, credential mặc định).

## Kết quả
- Sản phẩm: `report/bao_cao_cuoi_ky.md`.
- Đã kiểm tra bằng cách: đối chiếu các tổng với bảng nguồn.
  - O6: 13 phiên, 19 lần đăng nhập.
  - O2: 121 sự kiện.
  - O3: 27 lệnh.
  - Phân loại 13/13; observable 41; ATT&CK 13.
- Sửa một câu sai trong bản nháp tóm tắt (số phiên theo nguồn).

## Còn thiếu / vướng mắc
- TV2 chưa gửi phần cuối kỳ. Dòng TV2 ở mục 11 đang ghi theo sản phẩm có trong repo, cần thay khi TV2 gửi.

## Liên quan tới người khác
- Bàn giao: BG-12 (TV1, TV3): đã nhận. BG-13 → TV3: đã gửi.
- Cần review: TV3 rà soát lần cuối (BG-13).

## Các thành viên khác cần biết
- Báo cáo cuối kỳ chính là `report/bao_cao_cuoi_ky.md`. `report/bao_cao_tien_do.md` là bản tiến độ cũ, giữ nguyên.
