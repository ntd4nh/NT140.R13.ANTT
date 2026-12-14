<!-- ĐƠN VỊ: kỹ thuật | NGUỒN DỮ LIỆU: run_id=RUN-01; data_origin=lab | SCRIPT: experiments/scripts/phan_loai_hanh_vi.py -->

# Mapping MITRE ATT&CK có căn cứ – RUN-01

Tên kỹ thuật và tactic theo bảng H.8 của kế hoạch; TV3 đã mở lại cả 16 trang kỹ thuật trên attack.mitre.org ngày 2026-12-14 (site ghi ATT&CK v20.1): tên và tactic trùng bảng dưới, không kỹ thuật nào bị deprecated (`review/ra_soat_BG-13_bao_cao_cuoi_ky.md`). Mỗi dòng có `raw_ref` trỏ tới dòng trong `cowrie.json` của lượt chạy. Dữ liệu do nhóm tạo theo kịch bản: bảng thể hiện **phương pháp gắn hành vi với kỹ thuật**, không phải TTP của attacker thật.

## 1. Kỹ thuật có căn cứ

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

## 2. Chưa đủ căn cứ hoặc không quan sát (để riêng, không tính vào bảng trên)

| Kỹ thuật | Lý do |
| --- | --- |
| T1078 Valid Accounts | Có đăng nhập thành công, nhưng tài khoản là tài khoản giả của honeypot; chỉ đưa vào thảo luận (H.8) |
| T1595 Active Scanning | Phiên chỉ kết nối (B1) đơn lẻ trong lab không đủ căn cứ cho quét (H.8) |
| T1105 Ingress Tool Transfer | Không có `wget`/`curl`/`tftp` hay tải tệp có URL trong lượt này (KB-04 chưa chạy). `session.file_download` của KB-08 là nội dung ghi bằng chuyển hướng `>>`, không phải tải tệp |

## 3. Lệnh không ánh xạ vào kỹ thuật nào

Liệt kê để thấy quy tắc không bỏ sót âm thầm. Đây là lệnh điều hướng, kiểm tra kết quả hoặc lệnh thử của kịch bản.

| Lệnh | Số lần |
| --- | --- |
| `cat .ssh/authorized_keys` | 1 |
| `crontab -l` | 1 |
| `exit` | 5 |
| `mkdir -p .ssh` | 1 |
| `nt140_cmd_khong_ton_tai` | 1 |
| `pwd` | 1 |
| `ssh -V` | 1 |
