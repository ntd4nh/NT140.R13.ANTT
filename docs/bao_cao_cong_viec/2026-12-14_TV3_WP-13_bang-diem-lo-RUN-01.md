# WP-13 – Bảng điểm lộ O7 từ RUN-01; đọc lại biên bản cách ly (TV3)

**Ngày:** 2026-12-14 · **Người làm:** TV3 · **Trạng thái:** Xong

Đã lập bảng điểm lộ chính thức `results/RUN-01/diem_lo.md`. Bảng có 10 điểm lộ từ RUN-01 và 1 điểm bổ sung từ lab Docker. Mỗi điểm có căn cứ là dòng transcript, dòng log hoặc phép so với VM-A thật. Biên bản cách ly của TV1 khớp minh chứng.

## Đã làm gì
- Nhận BG-07. Kiểm độc lập bằng script: transcript KB-03 trên honeypot và trên VM-A có cùng 11 lệnh, cùng thứ tự.
- So từng lệnh giữa hai bản; giải mã file TTY để xác nhận `ps aux` trả rỗng. Kiểm thêm các KB-07/08/09, banner SSH ở KB-01 và log của phiên chuẩn bị Docker.
- Nhận BG-04 (chỉ đọc lại):
  - `sha256sum -c` OK 6/6.
  - Đối chiếu các dòng biên bản với file gốc.
  - Ghi kết quả vào `review/kiem_tra_cach_ly.md` mục 5.

## Kết quả
- Sản phẩm: `results/RUN-01/diem_lo.md`. Thêm ghi chú trỏ tới bảng mới trong `docs/00_nguyen_ly_deception_telemetry.md` mục 5.
- Điểm lộ mạnh nhất:
  - **D1:** `ps aux` in 77 dòng trống.
  - **D4:** `ifconfig` báo IP `192.168.0.1` trong khi client đang kết nối tới `.239.20`; MAC có bit multicast.
  - **D2:** banner OpenSSH 9.2p1 nhưng `ssh -V` trả 7.9p1.
  - **D3:** `labuser` không có trong `/etc/passwd`.
  - **D7:** `crontab -` không lưu.
- Phát hiện về telemetry: không điểm lộ nào sinh `command.failed`. RUN-01 chỉ có 1 `command.failed` trong 27 lệnh, là lệnh cố ý không tồn tại. Vì vậy chỉ đọc TTY hoặc transcript mới thấy điểm lộ.

## Còn thiếu / vướng mắc
- L5 (`curl -m`) vẫn dự kiến: chưa lượt nào gõ lệnh này.
- D5 và D7 chưa chạy đối chứng trên máy thật cùng bản phân phối.
- Biên bản cách ly không ghi tên snapshot. Đây là lưu ý nhỏ, không đổi kết luận ĐẠT.

## Liên quan tới người khác
- Bàn giao: BG-07, BG-04: đã nhận. Bảng O7 → TV4 để đưa vào nhận xét và báo cáo cuối kỳ (phần 8, deception và điểm lộ).
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- Muốn trích điểm lộ thì dùng `results/RUN-01/diem_lo.md`, không dùng bảng L1–L8 cũ trong `docs/00`.
