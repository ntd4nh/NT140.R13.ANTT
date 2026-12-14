# WP-08 – Nhận xét kết quả RUN-01 (TV4)

**Ngày:** 2026-12-14 · **Người làm:** TV4 · **Trạng thái:** Xong

Đã viết 5 nhận xét N1–N5 về RUN-01 ở `results/RUN-01/nhan_xet.md`. Mỗi nhận xét có số liệu kèm đường dẫn tới bảng hoặc dòng log, ý nghĩa với Q1/Q2/Q3 và giới hạn.

## Đã làm gì
- Nhận BG-09 (O1–O6, bản O3 đã sửa ISS-05). Đọc thêm O5 (`experiments/doi_chieu_RUN-01.csv`), O7 (`diem_lo.md` của TV3) và kết quả WP-11.
- Viết N1–N5:
  - **N1:** độ đầy đủ thu thập: 100 `khop`, 26 có giải thích, 0 lệch.
  - **N2:** dựng lại phiên KB-03.
  - **N3:** khác biệt SSH và Telnet, nguồn × dịch vụ.
  - **N4:** điểm lộ không có trong log JSON.
  - **N5:** phân loại 13/13 và mapping ATT&CK.
- Đánh dấu `results/khung_nhan_xet_du_kien.md` là khung cũ.

## Kết quả
- Sản phẩm: `results/RUN-01/nhan_xet.md`.
- Đã kiểm tra bằng cách: tính lại từng số từ `events.csv`, `sessions.csv`, `doi_chieu_RUN-01.csv` bằng script Python (chỉ đọc).
  - Ví dụ: trung vị độ lệch nhật ký ↔ sự kiện là 0,014 s.
  - Dòng lệch lớn nhất (+8,58 s) là `file_download` của KB-08, ghi khi đóng phiên.

## Còn thiếu / vướng mắc
- O3 lệnh lấy từ đầu tiên nên ra `whoami;` (lệnh ghép KB-07), và lệnh cron qua pipe bị đếm vào `echo`. Tổng 27 vẫn đúng. Đã báo TV2 qua nhật ký BG-09 và ghi ở giới hạn báo cáo.

## Liên quan tới người khác
- Bàn giao: BG-09: đã nhận.
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- Trích nhận xét từ `results/RUN-01/nhan_xet.md`, không dùng khung dự kiến cũ.
