# KHAC – Đổi quy trình BG-04: TV1 tự kiểm cách ly (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 (có AI hỗ trợ) · **Trạng thái:** Xong phần tài liệu; chờ TV1, TV2, TV4 xác nhận quyết định

Nhóm chấp nhận để TV1 tự kiểm cách ly lab VMware, thay cho kiểm độc lập của TV3. Đã sửa các tài liệu đang dùng cho khớp quyết định này. BG-04 vẫn **Chưa**: TV1 phải chạy biên bản trước RUN-01.

## Đã làm gì
- **`BAN_GIAO.md`:**
  - BG-04 đổi thành TV1 → TV4, TV3.
  - Điều kiện mới: chạy trên đúng lab và snapshot của RUN-01, chép kết quả nguyên văn kèm giờ UTC, ghi rõ "tự kiểm".
  - Bảng B: TV3 chỉ đọc lại kết quả, không chặn BG-04. Có thêm dòng nhật ký ghi việc đổi quy trình.
- **`review/kiem_tra_cach_ly.md`:** người kiểm là TV1; thêm cách bù cho việc thiếu kiểm độc lập (ghi phiên bằng `script`, `SHA256SUMS`, không chép lại bản ngày 10/11).
- **Cập nhật cho khớp ở:** `docs/03` mục 0.5, `docs/00`, `report/bao_cao_tien_do.md`, nội dung slide, `results/khung_nhan_xet_du_kien.md`.
- Các bản ghi có ngày (nhật ký bàn giao cũ, review cũ, báo cáo công việc, `evidence/kiem_tra_cach_ly_TV1.md`) giữ nguyên.

## Còn thiếu / vướng mắc
- Báo cáo phải ghi rõ: cách ly chỉ có tự kiểm của người dựng lab. Theo kế hoạch I.1, lab vì vậy chưa đạt nhãn "cơ bản".
- Quyết định này cần TV1, TV2, TV4 xác nhận.

## Liên quan tới người khác
- Bàn giao: BG-04 giờ là việc của TV1, làm ngay trước RUN-01. Khi xong, TV1 đổi BG-04 thành "Đã gửi" và báo TV4, TV3.
- Cần review: TV3 đọc lại kết quả sau khi TV1 chạy.
