# Sửa ghi chú deception theo review, kiểm lại ISS-04, review kịch bản của TV4 (TV3)

**Ngày:** 2026-12-01 · **Người làm:** TV3 · **Trạng thái:** Xong

Đã sửa ghi chú deception theo 9 góp ý của TV4, đóng ISS-04, và review xong kịch bản KB-01 → KB-05 (đạt, 4 lưu ý, chưa đủ phạm vi cho RUN-01).

## Đã làm gì
- Sửa `docs/00_nguyen_ly_deception_telemetry.md` theo V1–V9 trong `review/review_TV4_WP-13_deception.md`: tách giả thuyết khỏi điều đã kiểm, thêm điều kiện cho L4, bỏ chữ "nổi tiếng" ở L2, sửa chỗ tìm bằng chứng L3, sửa rủi ro mức trung bình, sửa dòng `[proxy]` thành `cfg:359`. Sửa các câu tương ứng trong `report/TV3_review_deception.md`.
- Kiểm lại ISS-04 trên commit `512bdb8` của TV1: đã sửa đúng, đóng lỗi.
- Review `docs/03_kich_ban_thu_nghiem.md`, quy ước nhật ký và hai script chạy kịch bản.

## Kết quả
- Sản phẩm: `docs/00_nguyen_ly_deception_telemetry.md`, `report/TV3_review_deception.md`, `review/issues.md`, `review/review_TV4_WP-04_kich_ban.md`
- Đã kiểm tra bằng cách: `sed -n 359p` cấu hình → `[proxy]`; đọc mục 3.5 `docs/01` và mục 1 `docs/02` sau khi TV1 sửa; tự cộng tổng mong đợi của một RUN từ bảng bước (khớp 6 phiên, 7/3 lần đăng nhập, 15 lệnh); so `step_no` trong script với bảng bước; `py_compile` 5 script; liệt kê mọi IP trong script (chỉ `.20`, `.10`, `.1`).

## Còn thiếu / vướng mắc
- Chưa chạy script trên lab; hành vi thật của Cowrie chỉ xác nhận được ở phiên chuẩn bị.
- `docs/03` chưa có KB-06 → KB-09 theo yêu cầu ngày 22/11; RUN-01 còn chờ phần này.

## Liên quan tới người khác
- Bàn giao: BG-11 → TV1: ISS-04 đã đóng. ISS-01 → ISS-03 của TV2 vẫn mở.
- Cần review: TV4 xem lại ghi chú deception đã sửa; TV1 vẫn cần kiểm mục 4 (yếu tố mồi).

## Các thành viên khác cần biết
- TV4: thêm BG-04 làm tiền điều kiện của RUN thật (lưu ý K1), và cho phép ghi đúng người chạy script (K2).
- TV2: quy ước dòng bắt đầu/kết thúc của TV4 xử lý được ca ISS-01; cần TV2 xác nhận để đóng lỗi.
