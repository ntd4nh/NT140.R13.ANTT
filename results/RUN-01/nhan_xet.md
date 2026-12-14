<!-- NGUỒN DỮ LIỆU: run_id=RUN-01; data_origin=lab | NGƯỜI VIẾT: TV4 (WP-08, phần diễn giải) -->

# Nhận xét kết quả RUN-01 (WP-08)

**Người viết:** TV4 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Đầu vào:** bảng O1–O6 (`results/RUN-01/`, BG-09), bảng đối chiếu O5 (`experiments/doi_chieu_RUN-01.csv`), bảng điểm lộ O7 (`results/RUN-01/diem_lo.md`, TV3), phân loại hành vi (`results/RUN-01/behavior.csv`, WP-11).

Mỗi nhận xét gồm bốn phần: **quan sát → số liệu kèm nguồn → ý nghĩa với câu hỏi Q1/Q2/Q3 → giới hạn**. Số liệu lấy thẳng từ các bảng do script sinh, không gõ tay. Lượt chạy có 13 phiên, 19 lần đăng nhập (13 thất bại, 6 thành công) và 27 lệnh. Cả 13 phiên đều gắn được kịch bản (`data/processed/RUN-01/bao_cao_chat_luong.txt` mục 6: 0 unmatched, 0 ambiguous, 0 needs_review).

## N1. Cowrie ghi được mọi thao tác có ý nghĩa của kịch bản (Q1, O5)

- **Quan sát:** mọi bước trong nhật ký thử nghiệm hoặc có sự kiện khớp, hoặc có lý do rõ ràng vì sao không có sự kiện riêng. Không bước nào bị lệch hay mơ hồ.
- **Số liệu** (`experiments/doi_chieu_RUN-01.csv`): 91 dòng nhật ký cho 126 dòng đối chiếu, gồm **100 `khop`, 26 `khong_co_su_kien_rieng`, 0 `khong_khop`, 0 `mo_ho`**.
  - Các bước có sự kiện: mở kết nối (35), gõ lệnh (39), gửi mật khẩu (19), client tự ngắt (7).
  - 26 dòng không có sự kiện riêng đều là loại biết trước:
    - 18 dòng mốc bắt đầu/kết thúc;
    - 6 bước gửi username (username nằm trong `login.*` kế tiếp);
    - 2 lần hủy dấu nhắc ở KB-01 (đối chiếu bằng `session.closed`).
- **Thời gian:** độ lệch giữa giờ nhật ký và giờ sự kiện có trung vị 0,014 s.
  - Dòng lệch lớn nhất (+8,58 s) là lệnh `echo … >> authorized_keys` của KB-08. Cowrie chỉ ghi `session.file_download` khi đóng phiên, nên đây không phải lỗi đồng hồ.
  - Bỏ dòng này, lệch lớn nhất là 0,267 s.
  - Lệch giờ đo trước lượt chạy: VM-A − VM-H = +0,024 s (`experiments/RUN-01/do_lech_gio.md`).
- **Ý nghĩa:** với thao tác SSH/Telnet thông thường, log JSON của Cowrie đủ để dựng lại từng bước. Có hai loại thao tác **không** có sự kiện riêng: gửi username, và hủy giữa chừng trước khi xác thực. Phân tích phải suy hai loại này từ sự kiện kế tiếp.
- **Giới hạn:** kịch bản do nhóm tự đặt và biết trước sự kiện mong đợi. Tỉ lệ khớp cao chỉ nói về khả năng ghi của Cowrie với các thao tác này, không nói về thao tác lạ.

## N2. Dựng lại được diễn biến phiên KB-03 từ log (Q2, O1, O4)

- **Quan sát:** chỉ từ `cowrie.json`, dựng lại được đúng 11 lệnh của KB-03 theo đúng thứ tự, kèm thời điểm và thời lượng phiên.
- **Số liệu** (`results/RUN-01/O4_timeline.csv`, phiên `721079319abc`):
  - Kết nối lúc 12:29:46.436Z. Đăng nhập thành công sau 0,417 s (`cowrie.json:56`).
  - Lệnh đầu `whoami` ở giây thứ 2,000. Các lệnh cách nhau 1,410–1,436 s.
  - Lệnh không tồn tại `nt140_cmd_khong_ton_tai` có thêm `command.failed` sau 2,5 ms (`cowrie.json:69–70`).
  - `exit` ở giây 16,205. Phiên đóng ở giây 16,213, khớp `duration_ms` = 16 213 ở O1.
  - Danh sách lệnh trùng transcript phía client (`experiments/transcript/RUN-01/vma/KB-03_VM-A.txt`).
- **Ý nghĩa:** trả lời được câu "phiên này đã làm gì, theo thứ tự nào, trong bao lâu" chỉ bằng log của honeypot. File TTY (`cowrie.json:72`) còn cho thấy **đầu ra** mà phía kết nối nhìn thấy, đây là nguồn chính của bảng điểm lộ (N4).
- **Giới hạn:** lệnh do script gõ đều nhịp khoảng 1,4 s, không phản ánh nhịp gõ của người thật. Vì vậy khoảng cách thời gian ở đây không dùng để phân biệt người với bot.

## N3. SSH và Telnet để lại dấu vết khác nhau; mỗi nguồn nhắm dịch vụ nào thấy rõ ở O6 (Q1, Q2, O2, O6)

- **Quan sát:** SSH cho nhiều loại sự kiện hơn Telnet. Phiên SSH có vân tay client, còn phiên Telnet thì không.
- **Số liệu:**
  - `O6_sessions_by_source_protocol.csv`:
    - `.10`: 10 phiên SSH, 1 phiên Telnet.
    - `.1`: 1 phiên SSH, 1 phiên Telnet.
  - `O6_logins_by_source_protocol.csv`:
    - `.10`: 13 lần đăng nhập SSH, 3 lần Telnet.
    - `.1`: 0 lần SSH, 3 lần Telnet.
  - Đếm loại sự kiện trên `events.csv` theo giao thức:
    - Chỉ có ở SSH: `client.version`, `client.kex` (HASSH), `client.size`, `client.var`, và ở lượt này thêm `command.failed`, `session.file_download`.
    - Chỉ có ở Telnet: `telnet.option`.
  - O2: phiên Telnet (KB-05, KB-09) có `login.*`, `command.input`, `log.closed`, nhưng không có chuỗi phiên bản client.
  - Phiên bot exec (KB-07) có `client.var` nhưng **không có `client.size`**, vì không xin terminal. Đây là dấu hiệu tự động hóa mà bộ phân loại dùng (N5).
- **Ý nghĩa:** với SSH, có thể nhóm phiên theo chuỗi phiên bản và HASSH. 10 phiên SSH từ `.10` có cùng HASSH `aae6b960…` (`results/RUN-01/observable.csv`). Với Telnet, chỉ còn IP nguồn và credential để nhóm phiên.
- **Giới hạn:** mỗi ô của ma trận chỉ có 1–10 phiên, không đủ để nói về tỉ lệ. HASSH giống nhau không chứng minh cùng một máy; ở đây ta biết là cùng VM-A chỉ vì lab do nhóm dựng.

## N4. Shell giả lộ ở đầu ra lệnh, nhưng log không đánh dấu điều đó (Q1 phần deception, O7)

- **Quan sát:** nhiều lệnh khám phá phổ biến trả kết quả mà người quen Linux nhận ra là giả. Tuy vậy, chỉ lệnh cố ý không tồn tại mới sinh `command.failed`.
- **Số liệu** (`results/RUN-01/diem_lo.md`, TV3; so transcript KB-03 trên honeypot với cùng lệnh trên VM-A thật):
  - `ps aux` in 77 dòng trống (D1).
  - `ifconfig` báo IP `192.168.0.1` trong khi phía kết nối đang nối tới `192.168.239.20` (D4).
  - Banner SSH là OpenSSH 9.2p1, nhưng `ssh -V` trả 7.9p1 (D2).
  - `labuser` không có trong `/etc/passwd` (D3).
  - `crontab -l` không thấy cron vừa cài (D7).
  - Cả 27 lệnh chỉ có 1 `command.failed` (`cowrie.json:70`). 26/27 lệnh có `command_supported = unknown`.
- **Ý nghĩa:** mồi mặc định của Cowrie đủ qua mặt bot chỉ thử đăng nhập. Người hoặc bot chạy lệnh khám phá rồi đọc kết quả thì dễ nhận ra. Muốn biết honeypot lộ ở đâu phải đọc file TTY; đếm `command.failed` là không đủ.
- **Giới hạn:** bảng điểm lộ cho biết điểm nào **có thể** lộ. Lab không có kẻ tấn công thật, nên không đo được ai đó có thực sự nhận ra hay không.

## N5. Quy tắc B1–B5 gán đúng nhãn cho cả 13 phiên; dữ liệu cho phép phân biệt rải mật khẩu với đoán mật khẩu (Q3, H.6–H.8)

- **Quan sát:** bộ quy tắc của TV4 (`experiments/scripts/phan_loai_hanh_vi.py`) không dùng `scenario_id` để gán nhãn, nhưng nhãn gán ra trùng nhãn kỳ vọng của mọi kịch bản. Bộ quy tắc tách được hai biến thể của B2.
- **Số liệu** (`results/RUN-01/danh_gia_phan_loai.md`):
  - **13/13** phiên đúng toàn bộ tập nhãn: B1 = 2, B2 = 8, B3 = 4, B5 = 1, B4 = 0 (KB-04 không chạy). Không có nhãn thừa hay thiếu.
  - KB-06: 4 phiên, cùng mật khẩu `LabSpray-2026`, 4 username khác nhau. Gắn `kieu=rai_mat_khau` và ánh xạ T1110.003.
  - KB-02: `labuser` với 5 mật khẩu sai. Gắn `kieu=doan_mat_khau` và ánh xạ T1110.001.
  - KB-07: gắn `tu_dong=exec_khong_pty`.
- **Mapping ATT&CK** (`results/RUN-01/attack_mapping.md`): 13 kỹ thuật có `raw_ref`.
  - Credential Access: T1110, T1110.001, T1110.003.
  - Discovery: T1033, T1082, T1016, T1083, T1057, T1087.001.
  - Persistence: T1098.004, T1053.003.
  - Stealth: T1070.003.
  - Execution: T1059.004.
  - Để riêng vì chưa đủ căn cứ: T1078, T1595, T1105.
- **Observable** (`results/RUN-01/observable.csv`): 41 giá trị: 2 IP, 2 chuỗi phiên bản client, 2 HASSH, 14 cặp credential, 20 mẫu lệnh, 1 SHA-256. Tất cả được đánh giá **không độc hại** vì là observable từ nguồn thử nghiệm của lab (H.7).
- **Ý nghĩa:** dữ liệu Cowrie đủ chi tiết để gán hành vi và kỹ thuật ATT&CK với căn cứ đến từng dòng log. Đây là phương pháp nhóm sẽ dùng nếu có dữ liệu tham khảo.
- **Giới hạn:**
  - Quy tắc viết khi đã biết kịch bản, nên 13/13 chỉ là kiểm trên tình huống đã biết.
  - Quy tắc cũng cho 11/11 trên lượt RUN-TEST của TV3 (lab Docker, chạy thử ngày 2026-12-14). Lượt này cũng do nhóm tạo, nên không thay được một lượt hỗn hợp mà người viết quy tắc không biết trước (H.6, việc của TV3).
  - Nhãn mô tả **hành vi mô phỏng theo kịch bản**, không phải ý định của kẻ tấn công.

## Giới hạn chung

- **Cỡ mẫu:** một lượt chạy, 13 phiên, 19 lần đăng nhập, 27 lệnh. Không đủ để nói về tần suất hay xu hướng.
- **Nguồn dữ liệu:** do thành viên nhóm tạo theo kịch bản trong lab cô lập. Không suy rộng ra kẻ tấn công trên Internet. IP `192.168.239.x` là máy của nhóm, **không phải IOC độc hại**.
- **Shell giả lập:** `backend = shell`. Đầu ra lệnh do Cowrie tự tạo, không phải hệ điều hành thật.
- **Nguồn thời gian:**
  - Giờ sự kiện theo đồng hồ VM-H; giờ nhật ký theo đồng hồ máy nguồn.
  - Bộ xử lý dùng một δ cho cả hai nguồn (`experiments/quy_uoc_nhat_ky.md` mục 5).
  - Kết quả gắn kịch bản không đổi khi δ chạy từ 0 đến 2 s (TV1).
- **Chưa quan sát được:** tải tệp qua mạng (KB-04), SFTP, chuyển tiếp cổng (đã tắt), phiên dài quá `idle_timeout`.
- **Cách ly:** chỉ có bản tự kiểm của người dựng lab (`review/kiem_tra_cach_ly.md`). TV3 đã đọc lại và thấy khớp minh chứng.
