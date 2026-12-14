<!-- ĐƠN VỊ: báo cáo H.9 | NGUỒN DỮ LIỆU: run_id=RUN-01; data_origin=lab | SCRIPT: analysis.generate_report -->

# Security Report – RUN-01 (Mẫu H.9, tự sinh từ `results/RUN-01/`)

**Nguồn dữ liệu:** `run_id=RUN-01`, `data_origin=lab` · **Script sinh:** `analysis.generate_report` (WP-12, không gõ tay số liệu).

## 1. Tóm tắt

- **Phạm vi lượt chạy `RUN-01`:** nguồn `lab`, khoảng thời gian mở phiên `2026-12-14T12:28:36.204208Z → 2026-12-14T12:31:22.778757Z`, gồm **8** kịch bản (KB-01, KB-02, KB-03, KB-05, KB-06, KB-07, KB-08, KB-09).
- **Quy mô quan sát (O1, O2, O3, O6):** **13 phiên** (`192.168.239.1`: 2, `192.168.239.10`: 11; SSH: 11, TELNET: 2), **19 lần đăng nhập** (13 thất bại, 6 thành công), **27 lệnh** (tổng O3 = 27), **121 sự kiện**.
- **Độ khớp kịch bản:** 13/13 phiên gắn đúng kịch bản (`unassigned = 0`).
- **Phân loại & chỉ dấu:** B1=2, B2=8, B3=4, B4=0, B5=1; **41 observable**; **13 kỹ thuật ATT&CK** có căn cứ.
- **Deception (O7):** ghi nhận **11 điểm lộ** trong `results/RUN-01/diem_lo.md`.
- **Giới hạn chính:** dữ liệu thu từ lab cô lập theo kịch bản do nhóm tạo; kết quả chứng minh quy trình thu thập và phân tích, không suy rộng ra hành vi attacker ngoài Internet.

## 2. Phạm vi và phương pháp

- **Nguồn dữ liệu:** `lab` (đọc từ `results/RUN-01/`).
- **Kịch bản có mặt trong lượt `RUN-01`:** KB-01, KB-02, KB-03, KB-05, KB-06, KB-07, KB-08, KB-09.
- **Quy trình tái lập tự động:** `analysis.process_run` (kiểm SHA-256, chuẩn hóa UTC, nhóm phiên, gắn kịch bản) → `analysis.make_tables` (O1–O6) → `analysis.classify` (B1–B5, observable, ATT&CK) → `analysis.generate_report` (tự sinh báo cáo H.9).
- **Quy ước đơn vị đếm:** tách riêng **sự kiện** (dòng JSON), **lần đăng nhập** (`login.failed`/`login.success`), **lệnh** (`command.input`) và **phiên** (`session_id`).

## 3. Thống kê tổng quan (O2, O3, O6)

### 3.1. Ma trận nguồn × dịch vụ (O6)

| IP nguồn | Giao thức | Số phiên | Số lần đăng nhập | Phiên chưa gắn kịch bản |
| --- | --- | --- | --- | --- |
| `192.168.239.1` | ssh | 1 | 0 | 0 |
| `192.168.239.1` | telnet | 1 | 3 | 0 |
| `192.168.239.10` | ssh | 10 | 13 | 0 |
| `192.168.239.10` | telnet | 1 | 3 | 0 |
| **Tổng** | | **13** | **19** | **0** |

### 3.2. Phân bố sự kiện theo loại (O2)

| Loại sự kiện | Số sự kiện |
| --- | --- |
| `cowrie.command.input` | 27 |
| `cowrie.login.failed` | 13 |
| `cowrie.session.closed` | 13 |
| `cowrie.session.connect` | 13 |
| `cowrie.client.kex` | 11 |
| `cowrie.client.version` | 11 |
| `cowrie.log.closed` | 6 |
| `cowrie.login.success` | 6 |
| `cowrie.session.params` | 6 |
| `cowrie.telnet.option` | 6 |
| `cowrie.client.var` | 4 |
| `cowrie.client.size` | 3 |
| `cowrie.command.failed` | 1 |
| `cowrie.session.file_download` | 1 |
| **Tổng** | **121** |

### 3.3. Lệnh theo gốc lệnh (O3)

| Gốc lệnh | Số lệnh | Lệnh ghép/pipe (`compound_count`) |
| --- | --- | --- |
| `exit` | 5 | 0 |
| `cat` | 3 | 0 |
| `uname` | 3 | 0 |
| `whoami` | 3 | 1 |
| `echo` | 2 | 1 |
| `crontab` | 1 | 0 |
| `history` | 1 | 0 |
| `id` | 1 | 0 |
| `ifconfig` | 1 | 0 |
| `ls` | 1 | 0 |
| `mkdir` | 1 | 0 |
| `nt140_cmd_khong_ton_tai` | 1 | 0 |
| `ps` | 1 | 0 |
| `pwd` | 1 | 0 |
| `rm` | 1 | 0 |
| `ssh` | 1 | 0 |
| **Tổng** | **27** | **2** |

### 3.4. Thống kê đăng nhập (O3)

- Tổng lần đăng nhập: **19** (**13** thất bại, **6** thành công; tổng số dòng tổ hợp trong `O3_logins.csv`: **14**).

## 4. Diễn biến sự kiện chính (O4)

Phiên tiêu biểu `721079319abc` (`192.168.239.10`, `ssh`): **21 sự kiện**, **11 lệnh**, thời lượng tương đối `16.213285 s` (nguồn: `results/RUN-01/O4_timeline.csv`).

| Giây (+s) | Loại sự kiện | Lệnh / Kết quả | `raw_ref` |
| --- | --- | --- | --- |
| 0 | `cowrie.session.connect` | – | `cowrie.json:53` |
| 0.001028 | `cowrie.client.version` | – | `cowrie.json:54` |
| 0.003512 | `cowrie.client.kex` | – | `cowrie.json:55` |
| 0.417227 | `cowrie.login.success` | `success` | `cowrie.json:56` |
| 0.590828 | `cowrie.client.size` | – | `cowrie.json:57` |
| 0.591499 | `cowrie.client.var` | – | `cowrie.json:58` |
| 0.592535 | `cowrie.session.params` | – | `cowrie.json:59` |
| 2.000169 | `cowrie.command.input` | `whoami` | `cowrie.json:60` |
| 3.416169 | `cowrie.command.input` | `id` | `cowrie.json:61` |
| 4.843007 | `cowrie.command.input` | `uname -a` | `cowrie.json:62` |
| 6.25337 | `cowrie.command.input` | `pwd` | `cowrie.json:63` |
| 7.663528 | `cowrie.command.input` | `ls -la` | `cowrie.json:64` |
| 9.089395 | `cowrie.command.input` | `cat /etc/passwd` | `cowrie.json:65` |
| 10.516182 | `cowrie.command.input` | `ps aux` | `cowrie.json:66` |
| 11.952303 | `cowrie.command.input` | `ifconfig` | `cowrie.json:67` |
| 13.365981 | `cowrie.command.input` | `ssh -V` | `cowrie.json:68` |
| 14.787862 | `cowrie.command.input` | `nt140_cmd_khong_ton_tai` | `cowrie.json:69` |
| 14.79039 | `cowrie.command.failed` | `nt140_cmd_khong_ton_tai ` | `cowrie.json:70` |
| 16.205462 | `cowrie.command.input` | `exit` | `cowrie.json:71` |
| 16.209593 | `cowrie.log.closed` | – | `cowrie.json:72` |
| 16.213285 | `cowrie.session.closed` | – | `cowrie.json:73` |

## 5. Phân loại hành vi (H.6)

Tổng hợp từ `results/RUN-01/behavior.csv` (**13 phiên**). Đánh giá theo nhãn kịch bản (`danh_gia_phan_loai.md`): **13/13**.

| Nhóm | Số phiên có nhãn |
| --- | --- |
| B1 | 2 |
| B2 | 8 |
| B3 | 4 |
| B4 | 0 |
| B5 | 1 |

| `session_id` | Kịch bản | Nhãn | Thuộc tính |
| --- | --- | --- | --- |
| `d5b6941583f6` | KB-01 | B1 | – |
| `f6f1b75f4921` | KB-02 | B2 | lap_lai_trong_phien=3;kieu=doan_mat_khau |
| `65720ef3f652` | KB-02 | B2 | kieu=doan_mat_khau |
| `c8bbd14b9393` | KB-06 | B2 | kieu=rai_mat_khau |
| `43ab74c1990e` | KB-06 | B2 | kieu=rai_mat_khau |
| `f62aaddaf62e` | KB-06 | B2 | kieu=rai_mat_khau |
| `b1bbdd2a53b2` | KB-06 | B2 | kieu=rai_mat_khau |
| `c67d5a3559b9` | KB-07 | B3 | tu_dong=exec_khong_pty |
| `721079319abc` | KB-03 | B3 | – |
| `4c021631d776` | KB-08 | B5 | – |
| `4a3d311f2a6f` | KB-09 | B2+B3 | – |
| `e6939c612454` | KB-05 | B2+B3 | – |
| `217327995358` | KB-01 | B1 | – |

## 6. Observable / IOC có ngữ cảnh (H.7)

Tổng số observable khác nhau: **41** (nguồn: `results/RUN-01/observable.csv`, `data_origin=lab`). Vì dữ liệu là từ lab cô lập, không có observable nào được gắn nhãn IOC độc hại.

| Loại observable | Số lượng |
| --- | --- |
| IPv4 nguồn | 2 |
| phiên bản client SSH | 2 |
| HASSH client | 2 |
| cặp credential | 14 |
| mẫu lệnh | 20 |
| SHA-256 | 1 |
| **Tổng** | **41** |

## 7. Mapping MITRE ATT&CK có căn cứ (H.8)

Trích trực tiếp từ `results/RUN-01/attack_mapping.md` (**13 kỹ thuật** có căn cứ):

| Kỹ thuật | Tên | Tactic (v20.1) | Số sự kiện | Phiên | Căn cứ (`raw_ref` → lệnh/hành vi) |
| --- | --- | --- | --- | --- | --- |
| T1016 | System Network Configuration Discovery | Discovery | 1 | 1 | `cowrie.json:67` ifconfig |
| T1033 | System Owner/User Discovery | Discovery | 5 | 3 | `cowrie.json:50` whoami; `cowrie.json:50` id; `cowrie.json:60` whoami; `cowrie.json:61` id; … (+1) |
| T1053.003 | Scheduled Task/Job: Cron | Execution, Persistence, Privilege Escalation | 1 | 1 | `cowrie.json:84` crontab - |
| T1057 | Process Discovery | Discovery | 1 | 1 | `cowrie.json:66` ps aux |
| T1059.004 | Command and Scripting Interpreter: Unix Shell | Execution | 27 | 6 | `cowrie.json:21` exit; `cowrie.json:50` whoami; uname -a; hostname; id; `cowrie.json:60` whoami; `cowrie.json:61` id; … (+23) |
| T1070.003 | Indicator Removal: Clear Command History | Stealth | 2 | 1 | `cowrie.json:86` history -c; `cowrie.json:87` rm -f .bash_history |
| T1082 | System Information Discovery | Discovery | 6 | 4 | `cowrie.json:50` uname -a; `cowrie.json:50` hostname; `cowrie.json:62` uname -a; `cowrie.json:100` cat /proc/cpuinfo; … (+2) |
| T1083 | File and Directory Discovery | Discovery | 1 | 1 | `cowrie.json:64` ls -la |
| T1087.001 | Account Discovery: Local Account | Discovery | 1 | 1 | `cowrie.json:65` cat /etc/passwd |
| T1098.004 | Account Manipulation: SSH Authorized Keys | Persistence, Privilege Escalation | 1 | 1 | `cowrie.json:82` echo 'ssh-ed25519 AAAA-LAB-FAKE-KEY-KHONG-PHAI-KHOA-THAT lab-attacker@nt140' >> .ssh/authorized_keys |
| T1110 | Brute Force | Credential Access | 4 | 2 | `cowrie.json:95` thất bại không thuộc nhóm rải/đoán; `cowrie.json:96` thất bại không thuộc nhóm rải/đoán; `cowrie.json:108` thất bại không thuộc nhóm rải/đoán; `cowrie.json:109` thất bại không thuộc nhóm rải/đoán |
| T1110.001 | Brute Force: Password Guessing | Credential Access | 5 | 2 | `cowrie.json:8` một username, nhiều mật khẩu; `cowrie.json:9` một username, nhiều mật khẩu; `cowrie.json:10` một username, nhiều mật khẩu; `cowrie.json:15` một username, nhiều mật khẩu; … (+1) |
| T1110.003 | Brute Force: Password Spraying | Credential Access | 4 | 4 | `cowrie.json:27` một mật khẩu, nhiều username; `cowrie.json:32` một mật khẩu, nhiều username; `cowrie.json:37` một mật khẩu, nhiều username; `cowrie.json:42` một mật khẩu, nhiều username |

Ghi chú:
- **T1110 (không chọn kỹ thuật con):** các lần thất bại trong một phiên Telnet không đủ mẫu (< 3 mật khẩu cho một username, < 3 username cho một mật khẩu) để nói là đoán hay rải; theo hướng dẫn CISA, dừng ở kỹ thuật cha.
- **T1059.004:** shell là giả lập (Cowrie `backend = shell`), không có trình thông dịch thật chạy lệnh.
- **T1053.003:** lệnh cài cron có xuất hiện, nhưng shell giả không lưu (`crontab -l` trả `no crontab`, điểm lộ D7 ở `diem_lo.md`). Kỹ thuật vẫn gán vì đây là hành vi của phía kết nối, không phải kết quả trên máy.

### Chưa đủ căn cứ hoặc không quan sát

| Kỹ thuật | Lý do |
| --- | --- |
| T1078 Valid Accounts | Có đăng nhập thành công, nhưng tài khoản là tài khoản giả của honeypot; chỉ đưa vào thảo luận (H.8) |
| T1595 Active Scanning | Phiên chỉ kết nối (B1) đơn lẻ trong lab không đủ căn cứ cho quét (H.8) |
| T1105 Ingress Tool Transfer | Không có `wget`/`curl`/`tftp` hay tải tệp có URL trong lượt này (KB-04 chưa chạy). `session.file_download` của KB-08 là nội dung ghi bằng chuyển hướng `>>`, không phải tải tệp |

## 8. Deception và điểm lộ (WP-13, O7)

Tổng hợp **11 điểm lộ** từ `results/RUN-01/diem_lo.md`:

| # | Điểm lộ | Độ dễ nhận ra |
| --- | --- | --- |
| D1 | `ps aux` không có tiến trình nào | Cao: lệnh trinh sát phổ biến, lộ ngay |
| D2 | Hai phiên bản OpenSSH mâu thuẫn | Trung bình: phải so hai chỗ |
| D3 | Người dùng hiện tại không có trong `/etc/passwd` | Trung bình |
| D4 | Thông tin mạng sai | Cao: so IP là thấy ngay |
| D5 | Phiên bản phần mềm không cùng thời kỳ | Thấp–trung bình: cần kinh nghiệm |
| D6 | Mã điều khiển terminal lạ quanh dấu nhắc | Thấp với người, **cao với bot** đọc byte thô |
| D7 | Cài cron không có tác dụng | Log/transcript (mâu thuẫn ngay trong một phiên); chưa chạy đối chứng trên VM-A |
| D8 | `wget` tới IP báo "connected." rồi treo | Trung bình |
| D9 | Tên máy và cấu hình là giá trị mặc định công khai | Cao với người biết Cowrie |
| D10 | Phần cứng giả giống nhau ở mọi nơi chạy | Thấp với một lần xem; cao với người thu thập nhiều honeypot |

## 9. Giới hạn

- **Nguồn và cỡ mẫu:** `data_origin=lab`, **13 phiên**, **19 lần đăng nhập**, **27 lệnh**, **121 sự kiện**. Không suy rộng ra tần suất hay xu hướng tấn công ngoài Internet.
- **Shell giả lập:** đầu ra lệnh do Cowrie mô phỏng; hành vi Execution/Persistence/Stealth chỉ phản ánh thao tác phía kết nối, không có tác động lên máy thật.
- **Bảng O3 lệnh:** giữ 1 dòng `command.input` = 1 lệnh (tổng O3 = 27 = O1); cột `compound_count` đánh dấu **2** dòng có ghép/pipe, còn tách lệnh con chi tiết thực hiện ở `analysis.classify`.
- **Chưa quan sát B4/T1105:** không có sự kiện tải tệp qua mạng (`KB-04` chưa chạy trong lượt này).

## 10. Khuyến nghị phòng vệ (gắn với hành vi đã quan sát)

| Hành vi quan sát | Khuyến nghị |
| --- | --- |
| Thử đăng nhập thất bại / đoán và rải mật khẩu (B2: 8 phiên) | Tắt đăng nhập SSH bằng mật khẩu (dùng khóa), tắt Telnet, đổi mật khẩu mặc định, giới hạn nguồn kết nối và bật cảnh báo nhiều `login.failed` theo username/password. |
| Lệnh khám phá sau đăng nhập (B3: 4 phiên) | Ghi nhận và cảnh báo chuỗi lệnh trinh sát ngay sau khi đăng nhập (đặc biệt phiên SSH exec không mở PTY nếu xuất hiện `tu_dong=exec_khong_pty`). |
| Duy trì truy cập và xóa dấu vết (B5: 1 phiên) | Giám sát toàn vẹn `~/.ssh/authorized_keys` và `crontab`; đẩy log lệnh ra máy chủ tập trung để việc xóa history cục bộ không xóa được dấu vết. |
