# WP-10 – Phần báo cáo cuối kỳ của TV3 (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 · **Trạng thái:** Xong

Đã viết phần cuối kỳ của TV3 ở `report/TV3_bao_cao_cuoi_ky.md` và gửi TV4 ghép (BG-12).

## Đã làm gì
- Bảng đóng góp của TV3, mỗi dòng trỏ tới file minh chứng.
- Mục "cách nhóm kiểm chứng số liệu": hash, đếm độc lập, đối chiếu nhật ký, tái lập trên máy khác, test tự động.
- Mục deception và điểm lộ: tóm tắt nguyên lý, telemetry kèm ví dụ trong RUN-01, yếu tố mồi, 5 điểm lộ chính, đề xuất cải thiện mồi.
- Mục giới hạn.

## Kết quả
- Sản phẩm: `report/TV3_bao_cao_cuoi_ky.md`.
- Đã kiểm tra bằng cách: đối chiếu từng con số và dòng `json:n` với file nguồn. Sửa hai chỗ đếm sai trong bản nháp: số bản review của TV3 là 4, và số lỗi là 3 trung bình, 3 thấp.

## Còn thiếu / vướng mắc
- Không.

## Liên quan tới người khác
- Bàn giao: BG-12 → TV4: đã gửi.
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- Phần điểm lộ trong báo cáo cuối kỳ dùng `results/RUN-01/diem_lo.md`, không dùng bảng L1–L8 cũ.
