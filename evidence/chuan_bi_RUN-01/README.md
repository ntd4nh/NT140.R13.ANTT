# Phiên chuẩn bị trước RUN-01

**Ngày:** 2026-12-14, 11:56–12:01 UTC · **Người chạy:** TV1 (AI hỗ trợ, qua SSH) · **Không thuộc RUN-01**

Chạy mỗi kịch bản một lần với `--run CHUAN-BI` để xác nhận các điểm `[XM]` trong `docs/03_kich_ban_thu_nghiem.md` trước lượt thật. Log Cowrie của phiên này là dòng 1–125 của `cowrie.json` ngày 2026-12-14 trên VM-H; bản tóm tắt từng sự kiện ở `tom_tat_cowrie_dong_1-125.txt` (sinh bằng một đoạn Python đọc từng dòng JSON). Log này **không** đưa vào `data/raw/`.

| Thư mục | Nội dung |
| --- | --- |
| `vma/` | Transcript và nhật ký của `kb_vma.py` trên VM-A: KB-01, 02, 03, 06, 07, 08, 09 |
| `host/` | Transcript và nhật ký của `kb_host.py` trên host: KB-05, KB-01 (bản trước khi sửa K3) |
| `host_KB-01_sau_sua_K3/` | KB-01 từ host chạy lại sau khi sửa K3 |

Đường dẫn chứa tên user Windows trong transcript `ssh -v` đã được thay bằng `<host-user>`. Mật khẩu trong file là mật khẩu giả của lab (`docs/03` mục 0.2).

## Kết quả

Mọi kịch bản khớp thiết kế: số `login.failed`/`login.success`/`command.input` trong log đúng bằng số bước trong bảng của `docs/03`.

| Điểm cần xác nhận | Kết quả thật |
| --- | --- |
| KB-01 không có `cowrie.login.*` | Đúng ở cả VM-A (phiên `bb65d78ea3bd`) và host (`c253903c60fa`): chỉ `connect`, `client.version`, `client.kex`, `closed` |
| KB-02: cặp sai bị từ chối, cặp đúng vào được | 5 `login.failed` (`LabWrong-01..05`) trong 2 kết nối, 1 `login.success` (`LabOnly-2026`) |
| KB-06: bốn username giả bị từ chối với userdb một dòng | `admin`, `root`, `user`, `oracle` đều `login.failed`, mỗi username một phiên |
| KB-07: Cowrie ghi phiên `exec` ra sao | Một `login.success`, **một** `command.input` chứa nguyên chuỗi `whoami; uname -a; hostname; id`, có `log.closed` (có file TTY) |
| KB-03: lệnh không tồn tại | `command.input` + `command.failed` (`Command not found: nt140_cmd_khong_ton_tai`) |
| KB-08: `crontab`, `history`, `authorized_keys` | `crontab -` không báo lỗi và không sinh `command.failed`, nhưng `crontab -l` trả `no crontab for labuser`: shell giả không giữ crontab. `history -c`, `rm -f .bash_history` không lỗi. Khóa giả còn trong cùng phiên (`cat` in lại được). Khi đóng phiên có `session.file_download`: Cowrie lưu file `authorized_keys` vừa tạo vào `downloads/` (70 byte, nội dung là khóa giả) |
| KB-09: số lần thử Telnet trong một kết nối | **3 lần**: 2 `login.failed` (`root`, `admin`) rồi `login.success`, cùng một phiên `94f011eaab8d`. Enter kiểu CRLF dùng được |
| KB-05 từ host | 2 `login.failed`, 1 `login.success`, 3 `command.input` trong một phiên Telnet |
| Dấu nhắc thật | SSH: `password:`; Telnet: `login:`, `Password:`; shell: `labuser@svr04:~$` |
| K3: tiến trình `sleep` treo sau KB-01 host | **Có xảy ra** (còn `sleep.exe`). Đã sửa `kb_host.py`: askpass chờ file dừng thay cho `sleep 600`; chạy lại không còn tiến trình treo |
