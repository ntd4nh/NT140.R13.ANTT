# Báo cáo cuối kỳ – Honeypot thu thập và phân tích hành vi tấn công (NT140, đề tài 13)

**Nhóm:** 4 thành viên (TV1–TV4) · **Người ghép:** TV4 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Cấu trúc:** theo mẫu security report H.9 của kế hoạch, thêm phần đóng góp và hướng tiếp theo.

**Nguồn ghép:**

- Phần TV1: `report/TV1_bao_cao_cuoi_ky.md`.
- Phần TV3: `report/TV3_bao_cao_cuoi_ky.md`.
- Phần TV2: `report/TV2_bao_cao_cuoi_ky.md` (bản tiến độ cũ vẫn giữ ở `report/TV2_xu_ly_du_lieu.md`).
- Phần TV4: nhận xét `results/RUN-01/nhan_xet.md` và WP-11.

Mọi con số dưới đây lấy từ bảng do script sinh trong `results/RUN-01/` hoặc từ file đường dẫn ghi kèm. TV3 đã tính lại cả 35 con số từ file nguồn bằng `review/tai_hien/kiem_so_bao_cao_cuoi_ky.py`: khớp hết (`review/ra_soat_BG-13_bao_cao_cuoi_ky.md`). Việc chưa làm ghi "dự kiến".

---

## 1. Tóm tắt

- **Phạm vi:** một honeypot Cowrie 3.1.6 (SSH cổng 2222, Telnet cổng 2223) trong lab cô lập gồm 3 máy. Một lượt chạy chính thức **RUN-01** (2026-12-14, 12:28–12:31 UTC) với 8 kịch bản khác nhau do nhóm thiết kế (9 lượt chạy kịch bản trên honeypot, vì KB-01 chạy từ cả 2 nguồn), từ 2 nguồn; thêm lượt đối chứng KB-03-THAT trên VM-A thật.
- **Số liệu:** 13 phiên (11 từ VM-A, 2 từ host; 11 SSH, 2 Telnet theo O6), 19 lần đăng nhập (13 thất bại, 6 thành công), 27 lệnh, 121 sự kiện.
- **Độ đầy đủ của thu thập:** mọi bước trong nhật ký thử nghiệm có sự kiện khớp hoặc có giải thích. Bảng đối chiếu có 100 `khop`, 26 `khong_co_su_kien_rieng`, 0 `khong_khop`. 13/13 phiên gắn đúng kịch bản.
- **Phân tích:** bộ quy tắc B1–B5 gán đúng nhãn cho 13/13 phiên và phân biệt được rải mật khẩu (T1110.003) với đoán mật khẩu (T1110.001). Có 13 kỹ thuật ATT&CK có căn cứ đến từng dòng log.
- **Deception:** shell giả lộ ở đầu ra lệnh, ví dụ `ps aux` rỗng, `ifconfig` sai IP, hai phiên bản OpenSSH mâu thuẫn. Tuy vậy, log JSON chỉ đánh dấu 1/27 lệnh là không hỗ trợ.
- **Tái lập:** TV3 chạy lại trên lab Docker ở máy khác, cho kết quả trùng từng ô với phần tương ứng của RUN-01.
- **Giới hạn chính:** dữ liệu do nhóm tự tạo, chỉ một lượt chạy, shell giả lập. Kết quả chứng minh **phương pháp** thu thập và phân tích, không mô tả kẻ tấn công thật.

## 2. Phạm vi và phương pháp

### 2.1. Lab và cách ly (TV1)

| Máy | Vai trò | Địa chỉ |
| --- | --- | --- |
| VM-H | Honeypot: Ubuntu Server, Cowrie 3.1.6 trong venv, chạy bằng user `cowrie` | `192.168.239.20` |
| VM-A | Nguồn 1 (Ubuntu 24.04) | `192.168.239.10` |
| Máy host Windows | Nguồn 2 | `192.168.239.1` |

- Cả hai VM chỉ có một card host-only (VMnet1). Firewall VM-H chặn mặc định cả hai chiều; chỉ mở 22 từ host, 2222/2223 từ subnet lab.
- Cấu hình Cowrie giữ mặc định, trừ ba thay đổi:
  - `forwarding = false`;
  - bật Telnet;
  - `userdb.txt` có đúng một tài khoản giả.
- `cowrie.cfg` sha256 `be5a4773f90e…`. Nguồn: `docs/02_so_do_lab.md`, `Implement/lab/`, `report/TV1_bao_cao_cuoi_ky.md` mục 2.
- **Kiểm cách ly ngay trước RUN-01** (`review/kiem_tra_cach_ly.md`, `evidence/kiem_tra_cach_ly_2026-12-14/`):
  - Ping, DNS, HTTP, TCP từ VM-H ra ngoài đều thất bại.
  - `wget`/`curl` trong shell giả không tải được: với tên miền thì lỗi phân giải tên; với địa chỉ IP thì log ghi `file_download.failed`.
  - Chuyển tiếp cổng SSH bị từ chối.
  - Đây là **tự kiểm của người dựng lab**. TV3 đã đọc lại: hash 6/6 khớp, các dòng khớp file gốc.

### 2.2. Công cụ

Nhóm chọn Cowrie vì nó ghi được cả đăng nhập, lệnh, tệp tải và bản ghi màn hình (TTY), ở mức tương tác trung bình (shell giả lập). Mức này đủ để quan sát hành vi sau đăng nhập, còn rủi ro kiểm soát bằng cách ly (`docs/01_quyet_dinh_pham_vi_cong_cu.md`, `docs/00_nguyen_ly_deception_telemetry.md` mục 2).

### 2.3. Kịch bản (TV4, `docs/03_kich_ban_thu_nghiem.md`)

| Kịch bản | Mô phỏng | Nguồn, dịch vụ |
| --- | --- | --- |
| KB-01 | Kết nối rồi ngắt, không đăng nhập | VM-A SSH; lặp lại từ host |
| KB-02 | Đoán mật khẩu: 5 lần sai rồi đúng, qua 2 kết nối | VM-A SSH |
| KB-03 | Chuỗi 11 lệnh khám phá sau đăng nhập, có 1 lệnh không tồn tại | VM-A SSH |
| KB-05 | Telnet: sai 2 lần, đúng, gõ lệnh | Host Telnet |
| KB-06 | Rải mật khẩu: 1 mật khẩu × 4 username, 4 kết nối | VM-A SSH |
| KB-07 | Bot gửi lệnh kèm khi kết nối (exec, không mở shell) | VM-A SSH |
| KB-08 | Duy trì truy cập và xóa dấu vết: thêm khóa giả, cài cron giả, xóa history | VM-A SSH |
| KB-09 | Botnet IoT: thử credential mặc định qua Telnet | VM-A Telnet |
| KB-04 | Tải tệp vô hại | **Không chạy** trong RUN-01 |

Mọi credential và khóa trong kịch bản đều là giá trị giả của lab.

### 2.4. Lượt chạy, xử lý và kiểm chứng

- **RUN-01** (TV1 chạy, dùng script kịch bản của TV4). Log gốc nằm ở `data/raw/RUN-01/`: 121 dòng JSON, 6 file TTY, có `SHA256SUMS`. Nhật ký thử nghiệm 91 dòng UTC (`experiments/nhat_ky_thu_nghiem.csv`). Lệch giờ VM-A − VM-H = +0,024 s (`experiments/RUN-01/do_lech_gio.md`).
- **Xử lý** (TV2, `analysis/`): kiểm SHA-256 → chuẩn hóa theo hợp đồng dữ liệu (`docs/04_hop_dong_du_lieu.md`) → nhóm theo phiên, gắn kịch bản bằng nhật ký → `events.csv`, `sessions.csv`, báo cáo chất lượng → bảng O1–O6.
  - Đơn vị đếm tách riêng: **sự kiện** là một dòng JSON, **lần đăng nhập** là một `login.*`, **phiên** là một `session`.
- **Kiểm chứng** (TV3, `report/TV3_bao_cao_cuoi_ky.md` mục 2):
  1. Hash.
  2. Phép đếm độc lập không dùng mã của TV2.
  3. Đối chiếu nhật ký ↔ log.
  4. Tái lập trên máy khác: RUN-TEST-DOCKER-01, `review/kiem_thu_tich_hop.md`.
  5. Test tự động: 40 passed.
- Bảy lỗi tìm được trong quá trình làm (`review/issues.md`): ISS-01→07 đều đã sửa và đóng (ISS-07 đóng ngày 2026-12-14 bằng kiểm tự động).

## 3. Thống kê tổng quan (O2, O3, O6)

**Phiên và lần đăng nhập theo nguồn × dịch vụ** (`results/RUN-01/O6_*`):

| Nguồn | Dịch vụ | Phiên | Lần đăng nhập |
| --- | --- | --- | --- |
| `192.168.239.10` (VM-A) | SSH | 10 | 13 |
| `192.168.239.10` (VM-A) | Telnet | 1 | 3 |
| `192.168.239.1` (host) | SSH | 1 | 0 |
| `192.168.239.1` (host) | Telnet | 1 | 3 |
| **Tổng** | | **13** | **19** |

**Sự kiện theo loại** (tổng các dòng của `results/RUN-01/O2_events_by_scenario.csv`; tổng 121):

| Loại | Số | Loại | Số |
| --- | --- | --- | --- |
| `session.connect` / `session.closed` | 13 / 13 | `command.input` | 27 |
| `client.version` / `client.kex` | 11 / 11 | `command.failed` | 1 |
| `login.failed` / `login.success` | 13 / 6 | `log.closed` (kèm TTY) | 6 |
| `session.params` | 6 | `telnet.option` | 6 |
| `client.var` / `client.size` | 4 / 3 | `session.file_download` | 1 |

**Credential** (`results/RUN-01/O3_logins.csv`):

- Tài khoản giả đúng `labuser / LabOnly-2026` thành công 6 lần.
- 13 lần thất bại dùng 13 cặp khác nhau:
  - 5 mật khẩu sai cho `labuser` (KB-02);
  - `LabSpray-2026` cho `admin`, `root`, `user`, `oracle` (KB-06);
  - 2 cặp mặc định kiểu IoT (KB-09);
  - 2 mật khẩu sai qua Telnet (KB-05).

**Lệnh** (`results/RUN-01/O3_commands.csv`, đếm theo từ đầu tiên):

- Tổng 27 lệnh, khớp tổng `n_commands` của O1.
- Thường gặp nhất: `exit` 5, `cat` 3, `uname` 3, `whoami` 2 (+1 ở lệnh ghép của KB-07), `echo` 2.

## 4. Diễn biến một phiên tiêu biểu (O4, phiên KB-03 `721079319abc`)

Bảng đầy đủ: `results/RUN-01/O4_timeline.csv`. Thời gian tính từ lúc kết nối:

| t (s) | Sự kiện |
| --- | --- |
| 0,000 | `session.connect` từ `192.168.239.10` (`cowrie.json:53`) |
| 0,001–0,004 | `client.version` (OpenSSH 9.6p1 Ubuntu), `client.kex` |
| 0,417 | `login.success` `labuser` |
| 0,591–0,593 | `client.size`, `client.var`, `session.params` (mở terminal) |
| 2,000 → 14,788 | 10 lệnh, cách nhau 1,41–1,44 s: `whoami`, `id`, `uname -a`, `pwd`, `ls -la`, `cat /etc/passwd`, `ps aux`, `ifconfig`, `ssh -V`, `nt140_cmd_khong_ton_tai` |
| 14,790 | `command.failed` cho lệnh không tồn tại (`cowrie.json:70`) |
| 16,205 | `exit` |
| 16,210–16,213 | `log.closed` (file TTY), `session.closed`, `duration_ms` = 16 213 |

Chỉ từ log của honeypot, dựng lại được đúng thứ tự, thời điểm và thời lượng. File TTY cho thấy cả đầu ra mà phía kết nối nhìn thấy (`results/RUN-01/nhan_xet.md`, N2).

## 5. Phân loại hành vi (H.6, WP-11)

- **Quy tắc** (TV4, `experiments/scripts/phan_loai_hanh_vi.py`). Một phiên có thể mang nhiều nhãn. Script **không** dùng `scenario_id` để gán nhãn.

| Nhãn | Quy tắc |
| --- | --- |
| B1 | Không có `login.*` |
| B2 | Có ≥ 1 `login.failed`. Thuộc tính `kieu=rai_mat_khau` khi cùng nguồn, trong 5 phút, một mật khẩu thử trên ≥ 3 username; `kieu=doan_mat_khau` khi một username thử ≥ 3 mật khẩu |
| B3 | Có lệnh khám phá (`whoami`, `id`, `uname`, `hostname`, `cat /proc/cpuinfo`, `ifconfig`, `ls`, `ps`, `cat /etc/passwd`, …), xét trên từng lệnh con của lệnh ghép |
| B4 | Có `wget`/`curl`/`tftp` hoặc `file_download` có URL |
| B5 | Ghi `authorized_keys`, cài `crontab`, `history -c`, xóa `.bash_history` |

  Thuộc tính `tu_dong=exec_khong_pty`: phiên SSH có lệnh nhưng không có `client.size`.
- **Kết quả** (`results/RUN-01/danh_gia_phan_loai.md`):
  - **13/13 phiên đúng toàn bộ tập nhãn** so với nhãn kỳ vọng H.6: B1 = 2, B2 = 8, B3 = 4, B5 = 1, B4 = 0.
  - KB-06 nhận `kieu=rai_mat_khau`, KB-02 nhận `kieu=doan_mat_khau`, KB-07 nhận `tu_dong=exec_khong_pty`.
  - Chạy cùng quy tắc trên lượt RUN-TEST của TV3: 11/11.
- **Giới hạn:** quy tắc viết khi đã biết kịch bản, nên kết quả chỉ là kiểm trên tình huống đã biết. Đánh giá bằng một lượt hỗn hợp mà người viết quy tắc không biết trước vẫn là **dự kiến** (mục 12).

## 6. Observable và IOC (H.7)

- `results/RUN-01/observable.csv` có 41 giá trị: 2 IP nguồn, 2 chuỗi phiên bản client SSH, 2 HASSH, 14 cặp credential, 20 mẫu lệnh, 1 SHA-256. Mỗi giá trị có lần đầu/lần cuối thấy, phiên liên quan, số lần, ngữ cảnh và `raw_ref`.
- **Đánh giá:** tất cả là **observable từ nguồn thử nghiệm do nhóm tạo, không phải IOC độc hại**. IP là máy trong lab; credential và khóa là giá trị giả. SHA-256 duy nhất là nội dung khóa giả do KB-08 ghi bằng chuyển hướng `>>`, không phải tệp tải qua mạng.
- **Dữ liệu tham khảo:** nhóm chưa dùng (cần giảng viên đồng ý). Vì vậy báo cáo **không có IOC nghi vấn**.

## 7. MITRE ATT&CK (H.8)

`results/RUN-01/attack_mapping.md` trỏ mỗi dòng tới dòng log cụ thể. TV3 đã mở lại 16 trang kỹ thuật (13 có căn cứ, 3 để riêng) trên attack.mitre.org ngày 2026-12-14: site ghi **ATT&CK v20.1**; tên và tactic trùng bảng, không kỹ thuật nào bị deprecated.

| Tactic | Kỹ thuật có căn cứ | Kịch bản |
| --- | --- | --- |
| Credential Access | T1110.001 Password Guessing (5 sự kiện); T1110.003 Password Spraying (4); T1110 Brute Force (4; KB-05, KB-09 chưa đủ mẫu để chọn kỹ thuật con) | KB-02; KB-06; KB-05, KB-09 |
| Discovery | T1033, T1082, T1016, T1083, T1057, T1087.001 | KB-03, KB-07, KB-05, KB-09 |
| Persistence (và các tactic đi kèm theo v20.1) | T1098.004 SSH Authorized Keys; T1053.003 Cron | KB-08 |
| Stealth | T1070.003 Clear Command History (2) | KB-08 |
| Execution | T1059.004 Unix Shell (27 lệnh; shell là giả lập) | Mọi phiên có lệnh |

**Chưa đủ căn cứ, để riêng:**

- T1078 Valid Accounts: tài khoản là tài khoản giả của honeypot.
- T1595 Active Scanning: một kết nối đơn lẻ trong lab không phải quét.
- T1105 Ingress Tool Transfer: không có tải tệp qua mạng; KB-04 chưa chạy.

Mapping thể hiện **phương pháp gắn hành vi với kỹ thuật**, không phải TTP của một attacker thật.

## 8. Deception và điểm lộ (TV3, WP-13)

- **Nguyên lý** (`docs/00_nguyen_ly_deception_telemetry.md`): honeypot không có người dùng hợp lệ, nên mọi tương tác đều đáng quan sát. Giá trị của nó nằm ở **mồi** và **telemetry**. Mỗi lớp tương tác sinh một nhóm sự kiện: kết nối, phiên bản client, xác thực, lệnh, tệp, màn hình (TTY).
- **Yếu tố mồi:** tên máy, banner, nhân, hệ thống file giả đều giữ mặc định của Cowrie 3.1.6. Cấu hình chỉ khác bản mặc định 2 dòng (TV1 kiểm trên VM-H).
- **Điểm lộ** (`results/RUN-01/diem_lo.md`): 10 điểm từ RUN-01 và 1 điểm từ lab Docker, mỗi điểm có căn cứ. Rõ nhất:

| # | Điểm lộ | Căn cứ |
| --- | --- | --- |
| D1 | `ps aux` in 77 dòng trống | So với VM-A thật; file TTY; lặp lại trên lab Docker |
| D4 | `ifconfig` báo IP `192.168.0.1` trong khi phía kết nối đang nối tới `.239.20`; MAC có bit multicast | Transcript KB-03 |
| D2 | Banner OpenSSH 9.2p1, nhưng `ssh -V` trả 7.9p1 (2018) | Transcript KB-01, KB-03 |
| D3 | `labuser` không có trong `/etc/passwd`, lại có tài khoản mặc định `phil` | Transcript KB-03 |
| D7 | `crontab -` không báo lỗi, nhưng `crontab -l` trả `no crontab` | Transcript KB-08 |

- **Phát hiện về telemetry:** các lệnh lộ đều "chạy được", chỉ trả kết quả sai. Vì vậy `cowrie.json` chỉ đánh dấu 1/27 lệnh (`command.failed`). Muốn biết honeypot lộ ở đâu phải đọc file TTY.
- **Đề xuất cải thiện mồi (dự kiến):**
  - Đổi tên máy.
  - Cho `ssh_version` khớp banner, và đổi `kernel_version` cùng thời kỳ.
  - Thêm `labuser` vào `/etc/passwd` giả.
  - Sửa `ifconfig` theo IP thật.

  `ps aux` rỗng và mã terminal `ESC[4h` không có tùy chọn nào trong `cowrie.cfg`; nhiều khả năng nằm trong mã Cowrie, nhưng chưa đọc mã nguồn để khẳng định (dự kiến).
- **Thử nghiệm cải thiện mồi bổ sung trên lab Docker (`v2`, 2026-12-15, `Implement/lab_docker/cowrie_moi_v2.cfg`):** đổi 3 dòng trong `cowrie.cfg` (`hostname = app-srv-01`, `internet_facing_ip = 192.168.239.20`, `ssh_version = OpenSSH_9.2p1 Debian-2+deb12u3, OpenSSL 3.0.13 30 Jan 2024`). Đối chiếu transcript `v1` vs `v2` (`evidence/cai_thien_moi_docker_2026-12-15/so_sanh_diem_lo_v1_v2.md`) cho thấy **D9, D2/D5 và phần IP của D4 được khắc phục**, trong khi **D3 (`/etc/passwd`), D6 (`ESC[4h`) và bit multicast MAC ở D4 vẫn còn lộ** vì không nằm trong `cowrie.cfg`.

## 9. Giới hạn

- **Nguồn dữ liệu:** do thành viên nhóm tạo theo kịch bản trong lab cô lập. Không suy rộng ra kẻ tấn công trên Internet. IP `192.168.239.x` không phải IOC.
- **Cỡ mẫu:** một lượt chính thức (13 phiên, 19 lần đăng nhập, 27 lệnh). Không đủ để nói về tần suất hay xu hướng. Lượt RUN-TEST trên lab Docker chỉ dùng để kiểm tái lập, không gộp vào số liệu.
- **Shell giả lập:** đầu ra lệnh do Cowrie tạo. Mọi kỹ thuật Execution, Persistence, Stealth là **hành vi của phía kết nối**, không có tác động thật trên máy.
- **Chưa quan sát:** tải tệp qua mạng (KB-04), SFTP, chuyển tiếp cổng (đã tắt), phiên vượt `idle_timeout`.
- **Cách ly:** chỉ có tự kiểm của người dựng lab, TV3 đọc lại. Không có kiểm độc lập trên máy TV1.
- **Thời gian:** giờ sự kiện theo VM-H, giờ nhật ký theo máy nguồn. Kết quả gắn kịch bản không đổi khi δ chạy từ 0 đến 2 s.
- **Bảng O3 lệnh:** giữ đơn vị 1 dòng `command.input` = 1 lệnh (tổng 27 = O1). Sau khi TV2 sửa và đóng ISS-07 (`analysis/make_tables.py`), gốc lệnh đã cắt dấu phân cách ghép/pipe (không còn `whoami;`) và bổ sung cột `compound_count` để đánh dấu lệnh ghép/pipe (`whoami`: 1, `echo`: 1); các lệnh con sau dấu ghép/pipe không tách thành dòng riêng trong O3, còn bộ phân loại ở mục 5 tách lệnh con riêng nên không bị ảnh hưởng.
- **Quy trình:** từ 2026-12-14 nhóm bỏ bước review chéo. Sản phẩm sau ngày này được kiểm bằng phép kiểm tự động có minh chứng (hash, đếm độc lập, đối chiếu, pytest), không có người thứ hai đọc lại.

## 10. Khuyến nghị phòng vệ (chỉ gắn với hành vi đã quan sát)

| Hành vi quan sát | Khuyến nghị |
| --- | --- |
| Đoán và rải mật khẩu SSH/Telnet (B2, T1110.x) | Tắt đăng nhập SSH bằng mật khẩu, dùng khóa. Tắt Telnet. Giới hạn nguồn được phép kết nối. Cảnh báo khi một nguồn có nhiều `login.failed` với nhiều username (mẫu rải) hoặc nhiều mật khẩu cho một username (mẫu đoán) |
| Credential mặc định kiểu IoT (KB-09) | Đổi mật khẩu mặc định trước khi đưa thiết bị vào mạng |
| Khám phá ngay sau đăng nhập (B3) | Ghi log lệnh và cảnh báo khi một phiên mới chạy liền nhiều lệnh khám phá |
| Bot exec không xin terminal (KB-07) | Theo dõi phiên SSH có lệnh nhưng không có PTY |
| Ghi `authorized_keys`, cài cron, xóa history (B5) | Giám sát toàn vẹn `~/.ssh/authorized_keys` và crontab. Gửi log lệnh ra máy khác để việc xóa history cục bộ không xóa được dấu vết |

## 11. Đóng góp của từng thành viên

| Thành viên | Việc chính | Sản phẩm, minh chứng |
| --- | --- | --- |
| TV1 – Lab và thu thập | Chọn công cụ, thiết kế và dựng lab, cấu hình Cowrie; smoke test; kiểm cách ly; phiên chuẩn bị; chạy RUN-01 (làm thay TV4 phần chạy lượt); chạy bộ xử lý và sinh bảng | `report/TV1_bao_cao_cuoi_ky.md` mục 1; `Implement/lab/`; `data/raw/RUN-01/`; `experiments/` |
| TV2 – Xử lý dữ liệu | Hợp đồng dữ liệu; bộ xử lý `process_run` (kiểm hash, chuẩn hóa, gắn kịch bản, báo cáo chất lượng); bộ sinh bảng O1–O6; tích hợp phân loại `analysis.classify` và tự sinh security report H.9 (`analysis.generate_report`); 40 test tự động; kiểm nhận BG-06 (RUN-01); sửa ISS-01→03 và ISS-07 | `report/TV2_bao_cao_cuoi_ky.md` mục 1; `docs/04_hop_dong_du_lieu.md`; `analysis/`; `results/RUN-01/O3_commands.*`; `report/security_report.md` |
| TV3 – Kiểm chứng và deception | Review; danh sách lỗi ISS-01→06 (sửa thay TV2 hai lỗi ISS-05/06); phép đếm độc lập; lab Docker và kiểm thử tích hợp WP-09; ghi chú deception; bảng điểm lộ O7 | `report/TV3_bao_cao_cuoi_ky.md` mục 1; `review/`; `results/RUN-01/diem_lo.md` |
| TV4 – Kịch bản, phân tích, tổng hợp | Câu hỏi và kịch bản KB-01→KB-09; quy ước nhật ký; nhận xét RUN-01 (WP-08); quy tắc phân loại, observable, mapping ATT&CK (WP-11); ghép báo cáo | `docs/03_kich_ban_thu_nghiem.md`; `experiments/quy_uoc_nhat_ky.md`; `results/RUN-01/nhan_xet.md`; `experiments/scripts/phan_loai_hanh_vi.py`; file này |

## 12. Việc còn lại và hướng tiếp theo

| Việc | Người | Trạng thái |
| --- | --- | --- |
| Phần viết cuối kỳ của TV2 | TV2 | Xong 2026-12-14 (`report/TV2_bao_cao_cuoi_ky.md`) |
| Rà soát báo cáo ghép này (BG-13) | TV3 | Xong 2026-12-14 (`review/ra_soat_BG-13_bao_cao_cuoi_ky.md`) |
| Lượt hỗn hợp để đánh giá bộ phân loại khách quan hơn | TV3 soạn và chạy; TV4 không biết trước (TV2 chạy bổ sung Docker) | Đã chạy lượt hỗn hợp 5 phiên đa hành vi + ca bẫy trên lab Docker 2026-12-15 (`evidence/luot_hon_hop_docker_2026-12-15/danh_gia_hon_hop.md`: `analysis.classify` đạt **5/5 đúng**, 0 FP, 0 FN); lượt blind test do TV3 tự soạn không có AI: tùy chọn |
| Cài quy tắc phân loại vào `analysis/` và tự sinh security report từ `results/` | TV2 | Xong 2026-12-14 (`analysis/classify.py`, `analysis/generate_report.py`, `report/security_report.md`) |
| KB-04 (tải tệp vô hại) để có căn cứ B4/T1105; dữ liệu tham khảo nếu giảng viên đồng ý | TV1, TV2, TV4 | Đã chạy bổ sung trên lab Docker 2026-12-15 (`evidence/kb04_docker_2026-12-15/`: `analysis.classify` gán `B4`/`T1105`, phát hiện Cowrie 3.1.6 chặn SSRF tới IP RFC1918); RUN chính thức trên VMware và dataset tham khảo: Dự kiến |
| Thử cải thiện mồi (mục 8) và so điểm lộ trước/sau, với `config_version` mới | TV1, TV3 (TV2 chạy bổ sung Docker) | Đã thử nghiệm v1 vs v2 trên lab Docker 2026-12-15 (`evidence/cai_thien_moi_docker_2026-12-15/so_sanh_diem_lo_v1_v2.md`: khắc phục D9, D2/D5, IP của D4; D3, D6 vẫn lộ) |
