# WP-04, WP-10 – Mở rộng kịch bản KB-06 → KB-09, quy ước nhật ký, ghép lại báo cáo (phần việc của TV4)

**Ngày:** 2026-12-14 · **Người làm:** TV3 (có AI hỗ trợ), **soạn thay TV4 với sự đồng ý của TV4** · **Trạng thái:** Xong phần giấy tờ, **chờ TV4 duyệt**; chưa chạy trên lab

Đã soạn KB-06 → KB-09 kèm script, sửa quy ước nhật ký theo đối chiếu của TV2, và ghép lại báo cáo tiến độ có phần của TV2. Tất cả là bản nháp để TV4 duyệt. TV3 không tự review phần mình soạn.

## Đã làm gì
- **`docs/03_kich_ban_thu_nghiem.md`:**
  - Thêm KB-06 (rải mật khẩu), KB-07 (bot gửi lệnh kèm, không mở shell), KB-08 (duy trì truy cập và xóa dấu vết, dùng khóa SSH và dòng cron **giả**), KB-09 (kiểu botnet IoT qua Telnet từ VM-A).
  - Cập nhật mục 0.2 (tài khoản giả) và mục 0.4 (thứ tự RUN, tổng mong đợi: 13 phiên, 13/6 lần đăng nhập, 29 lệnh).
  - Thêm bảng nhãn H.6 và ATT&CK ứng viên, trạng thái "dự kiến". Mọi chỗ chưa chắc về hành vi Cowrie ghi **[XM]**.
- **Script:**
  - `kb_vma.py` thêm KB-06, KB-07, KB-08.
  - `kb_host.py` thêm KB-09, chạy trên VM-A và tự dừng nếu IP nguồn thật không phải `.10`.
  - `doi_chieu.py`: bước `CLIENT_TU_NGAT` nhận cả `log.closed` (cho KB-07).
  - Cập nhật `experiments/scripts/README.md`.
- **`experiments/quy_uoc_nhat_ky.md`:** sửa đủ 5 điểm TV2 nêu: trạng thái cũ, dẫn chiếu `pr:` theo `3e415ad`, vai trò thật của nhãn, giới hạn "cửa sổ bao trọn phiên", công thức nghỉ có `op_tolerance`, phần thứ tự cột và `step_no` là quy ước nhóm chứ mã không kiểm.
- **`report/bao_cao_tien_do.md`:** ghép lại theo bảng "Lưu ý cho TV4 khi ghép" của TV2, và cập nhật tình trạng ISS, kịch bản, phân công.

## Kết quả
- Sản phẩm: các file trên; trạng thái hai yêu cầu trong `docs/yeu_cau/` đã cập nhật.
- Đã kiểm tra bằng cách:
  - `python -I -m py_compile` cho 3 script → không lỗi.
  - KB-09 chạy với một server Telnet **giả** tự viết (không phải Cowrie) → đủ 12 bước đúng bảng. Sai IP nguồn → ghi `LỖI SCRIPT` và dừng, không gửi username nào.
  - `doi_chieu.py` bản cũ và mới chạy trên bản sao smoke test → chỉ khác đúng chỗ `log.closed` được gán cho `CLIENT_TU_NGAT`.
  - KB-06 được ghép đúng từng bước.

## Còn thiếu / vướng mắc
- `kb_vma.py` (KB-06, KB-07, KB-08) cần `pty` nên không chạy được trên Windows; **chưa chạy thử**. Mọi script mới phải qua phiên chuẩn bị trên lab.
- Các điểm [XM] cần phiên chuẩn bị:
  - Cowrie ghi lệnh gửi kèm (KB-07) thành một hay nhiều `command.input`.
  - `crontab`, `nproc`, `busybox` có sinh `command.failed` không.
  - Telnet có cho 3 lần thử với username khác nhau trong một kết nối không.
- KB-10 (tùy chọn) chưa thiết kế. WP-06 / RUN-01 chưa chạy.

## Liên quan tới người khác
- Bàn giao: **BG-01** (TV4 → TV1) đủ điều kiện: mục 0.2 có cặp sai/đúng cho KB-02, KB-05 (và nay cả KB-06 → KB-09), không có mật khẩu thật, có dòng `userdb` một dòng. Đã đổi sang "Đã gửi" và ghi rõ do TV3 gửi thay TV4.
- BG-13 không ghi "Đã gửi": người ghép lần này là TV3, nên TV3 không thể vừa ghép vừa rà soát.
- Cần review: **TV4** duyệt toàn bộ phần soạn thay; **TV1** xác nhận KB-06 → KB-09 khả thi với cấu hình Cowrie.

## Các thành viên khác cần biết
- `userdb.txt` không đổi (vẫn một dòng `labuser:x:LabOnly-2026`).
- RUN-01 nên chạy đủ KB-01 → KB-09 trong một lượt, theo thứ tự ở `docs/03` mục 0.4.
