<!-- ĐƠN VỊ ĐẾM: điểm lộ (một quan sát) | NGUỒN DỮ LIỆU: run_id=RUN-01; data_origin=lab; bổ sung phiên chuẩn bị CHUAN-BI-DOCKER-01 (lab Docker) | NGƯỜI LẬP: TV3 (WP-13) -->

# Bảng điểm lộ của honeypot (O7) – RUN-01

**Người lập:** TV3 · **Ngày:** 2026-12-14 · **Đầu vào:** BG-07 (transcript KB-03 trên honeypot và trên VM-A thật, cùng 11 lệnh, cùng thứ tự), `data/raw/RUN-01/cowrie.json`, file TTY, transcript các KB khác, biên bản cách ly (BG-04).

Điểm lộ là dấu hiệu giúp người đã vào shell nhận ra đây là hệ thống giả. Bảng này dựa trên lab có thành viên nhóm đóng vai kẻ tấn công. Nó cho biết **điểm nào có thể lộ**, không đo được kẻ tấn công thật có nhận ra hay không.

## Viết tắt

- `T03` = `experiments/transcript/RUN-01/vma/KB-03_VM-A.txt` (honeypot, phía client).
- `R03` = `experiments/transcript/RUN-01/vma/KB-03_VM-A_that.txt` (cùng lệnh trên VM-A thật, Ubuntu 24.04, bash 5.2).
- `json:n` = dòng `n` của `data/raw/RUN-01/cowrie.json`.
- **Mức căn cứ:**
  - **Đối chứng:** so trực tiếp với máy thật trong cùng lượt chạy.
  - **Log/transcript:** thấy trực tiếp trong dữ liệu của honeypot, không cần so.
  - **Suy luận:** dựa trên hiểu biết về hệ thống thật, chưa chạy đối chứng.

## 1. Lệnh không được hỗ trợ (`cowrie.command.failed`)

| Chỉ số | Giá trị | Căn cứ |
| --- | --- | --- |
| Số lệnh (`command.input`) trong RUN-01 | 27 | `results/RUN-01/O3_commands.csv`, O1; đếm thẳng trong `cowrie.json` cũng ra 27 |
| Số `command.failed` | 1: `nt140_cmd_khong_ton_tai` (lệnh cố ý không tồn tại của KB-03) | `json:69–70` |
| `command_supported` sau xử lý | 1 `unsupported`, 26 `unknown` | `data/processed/RUN-01/events.csv` (sau khi sửa ISS-06) |

Nhận xét:

- Thông báo lỗi trên honeypot (`-bash: ...: command not found`, `T03:143`) giống máy thật (`R03`, dòng cuối). Dấu `-` là do honeypot giả lập shell đăng nhập, còn VM-A chạy bash không đăng nhập. Vì vậy **đây không phải điểm lộ**.
- Điểm quan trọng hơn: mọi điểm lộ ở mục 2 **không** sinh `command.failed`. Shell giả vẫn "chạy được" lệnh nhưng trả kết quả sai. Đếm `command.failed` không đủ để tìm điểm lộ; phải đọc đầu ra trong TTY hoặc transcript.

## 2. Bảng điểm lộ

| # | Điểm lộ | Honeypot trả gì | Máy thật / mong đợi | Căn cứ | Mức căn cứ | Độ dễ nhận ra |
| --- | --- | --- | --- | --- | --- | --- |
| D1 | `ps aux` không có tiến trình nào | 77 dòng trống, không có tiêu đề, không có dòng nào | Tiêu đề `USER PID ...` và khoảng 200 tiến trình | `T03:43–121`; TTY `data/raw/RUN-01/tty/3003106954…` (giải mã bằng `review/tai_hien/doc_tty.py`: chỉ có ký tự xuống dòng); `R03`. Lặp lại y hệt trên lab Docker (`evidence/chuan_bi_docker_2026-12-14/client/KB-03_VM-A.txt`) | Đối chứng | Cao: lệnh trinh sát phổ biến, lộ ngay |
| D2 | Hai phiên bản OpenSSH mâu thuẫn | Banner SSH `OpenSSH_9.2p1 Debian-2+deb12u3`; trong shell, `ssh -V` trả `OpenSSH_7.9p1, OpenSSL 1.1.1a 20 Nov 2018` | Hai giá trị trùng nhau (VM-A: `OpenSSH_9.6p1 Ubuntu-3ubuntu13.20` ở cả banner client và `ssh -V`) | Banner: `experiments/transcript/RUN-01/host/KB-01_Host.txt:25`; `T03:141`; `R03`; `json:2` (banner client của VM-A) | Đối chứng | Trung bình: phải so hai chỗ |
| D3 | Người dùng hiện tại không có trong `/etc/passwd` | `id` → `uid=5212(labuser)`; `/etc/passwd` không có `labuser` nhưng có `phil` (tài khoản sẵn có trong hệ thống file giả mặc định); `ls -la` hiện chủ sở hữu là số `5212` thay vì tên | `/etc/passwd` có tài khoản đang đăng nhập (`labadmin`); `ls -la` hiện tên | `T03:13`, `T03:19–20`, `T03:22–42`; `R03` | Đối chứng | Trung bình |
| D4 | Thông tin mạng sai | `ifconfig` báo `eth0` với IP `192.168.0.1`, trong khi client đang kết nối tới `192.168.239.20`; MAC `0d:f3:04:d2:59:19` có bit multicast bật (byte đầu lẻ), nên không thể là MAC của card mạng | IP trùng địa chỉ đang kết nối. Card trên VM-H tên `ens32` (`review/kiem_tra_cach_ly.md` 1.2). VM-A không có `ifconfig` (`command not found`), là hành vi bình thường của bản cài mới | `T03:122–139`; `R03` | Đối chứng (IP, tên card); Log/transcript (MAC) | Cao: so IP là thấy ngay |
| D5 | Phiên bản phần mềm không cùng thời kỳ | Nhân `6.1.0-21-amd64 … Debian 6.1.90-1 (2024-05-03)` (Debian 12); `ssh -V` năm 2018 (thời Debian 10); `/etc/passwd` kiểu cũ (`gnats`, `libuuid`, tài khoản hệ thống dùng `/bin/sh`) | Một bản phân phối có nhân, OpenSSH và `/etc/passwd` cùng thời kỳ (VM-A: tài khoản hệ thống dùng `/usr/sbin/nologin`) | `T03:15`, `T03:141`, `T03:22–41`; `R03` | Suy luận (so thời kỳ phiên bản); đối chứng một phần | Thấp–trung bình: cần kinh nghiệm |
| D6 | Mã điều khiển terminal lạ quanh dấu nhắc | Mỗi dấu nhắc kẹp giữa `ESC[4h` và `ESC[4l` (chế độ chèn) | Bash thật không phát mã này | Có trong mọi phiên shell tương tác, cả SSH và Telnet: KB-02 (1), KB-03 (10), KB-08 (7), KB-09 (3), KB-05 (3 lần `ESC[4h`); 0 lần trong `R03` và bản `typescript` gốc | Đối chứng | Thấp với người, **cao với bot** đọc byte thô |
| D7 | Cài cron không có tác dụng | `echo '…' \| crontab -` chạy im lặng; ngay sau đó `crontab -l` báo `no crontab for labuser` | `crontab -l` in lại dòng vừa cài | `experiments/transcript/RUN-01/vma/KB-08_VM-A.txt`; `json:84–85` | Log/transcript (mâu thuẫn ngay trong một phiên); chưa chạy đối chứng trên VM-A | Cao với bot kiểm tra cơ chế bám trụ |
| D8 | `wget` tới IP báo "connected." rồi treo | `Connecting to 1.1.1.1:80... connected.`, trong khi log ghi `session.file_download.failed` | Trên máy không có tuyến ra ngoài, `wget` báo lỗi ngay (như VM-H ở mục 2 biên bản) | `review/kiem_tra_cach_ly.md` 3.3; `evidence/kiem_tra_cach_ly_2026-12-14/muc3_4_vma.txt`, `muc3_log_vmh.txt` | Log/transcript (phiên kiểm cách ly, không thuộc RUN-01) | Trung bình |
| D9 | Tên máy và cấu hình là giá trị mặc định công khai | Tên máy `svr04`; banner, nhân, phiên bản `ssh -V` trùng `cowrie.cfg.dist` của Cowrie 3.1.6 | Tên máy riêng của tổ chức | `T03:10`; `experiments/transcript/RUN-01/vma/KB-07_VM-A.txt` (`hostname` → `svr04`); so cấu hình ở `docs/00_nguyen_ly_deception_telemetry.md` mục 4 | Log/transcript | Cao với người biết Cowrie |
| D10 | Phần cứng giả giống nhau ở mọi nơi chạy | `/proc/cpuinfo`: 2 nhân Xeon E5-2680 v4, cùng `bogomips`, cùng `microcode` | Thay đổi theo máy | So `/proc/cpuinfo` của KB-09 RUN-01 (VMware, máy TV1) và phiên chuẩn bị Docker (máy TV3): **giống hệt từng ký tự** (2 169 ký tự) | Log/transcript | Thấp với một lần xem; cao với người thu thập nhiều honeypot |

### Chỉ có trên phiên chuẩn bị Docker (bổ sung, không thuộc RUN-01)

| # | Điểm lộ | Căn cứ |
| --- | --- | --- |
| D11 | `busybox` báo `BusyBox v1.20.2 (Debian 1:1.20.0-7)`, bản khoảng năm 2012, lệch với nhân 2024 (cùng kiểu D5) | `evidence/chuan_bi_docker_2026-12-14/client/KB-09_VM-A.txt:71`. RUN-01 dùng bản KB-09 của TV4, không gõ `busybox` |

Các điểm trước đây ghi "dự kiến" trong `docs/00_nguyen_ly_deception_telemetry.md` mục 5:

- **L3** nay là D2 (đã có bằng chứng phiên).
- **L4** nay là D8.
- **L7** được tách thành D1, D3, D4, D5.
- **L8** là mục 1 ở trên.
- **L5** (`curl -m`) vẫn **dự kiến**: biên bản cách ly và RUN-01 không gõ `curl -m`.

## 3. Điều telemetry cho thấy và không cho thấy

- `cowrie.json` chỉ ghi lệnh gõ vào. Mọi điểm lộ D1–D7 nằm ở **đầu ra**, nên chỉ thấy được trong file TTY hoặc transcript phía client. Muốn phát hiện kẻ tấn công "đã nhận ra" honeypot, phải dựa vào hành vi sau đó (thoát ngay, gõ lệnh kiểm tra). Log không có cờ nào cho việc này.
- `command_supported` chỉ có hai giá trị `unsupported` và `unknown`. 26/27 lệnh là `unknown`, kể cả `ps aux` trả kết quả rỗng. Cột này không dùng được để đếm điểm lộ.

## 4. Đề xuất cải thiện mồi (dự kiến, chưa làm)

Theo thứ tự lợi ích trên công sức:

1. Đổi tên máy.
2. Cho `[shell] ssh_version` khớp banner.
3. Đổi `kernel_version` và `kernel_build_string` cùng thời kỳ.
4. Thêm `labuser` vào `/etc/passwd` của `honeyfs`.
5. Sửa đầu ra `ifconfig` theo IP thật của VM-H.

D1 (`ps aux` rỗng) và D6 (`ESC[4h`) **có thể** nằm trong mã Cowrie: trong `cowrie.cfg` không có tùy chọn nào cho hai hành vi này, nhưng nhóm **chưa đọc mã nguồn** Cowrie để khẳng định (dự kiến). Nếu đúng là do mã thì muốn sửa phải vá mã hoặc đổi phiên bản, việc này nằm ngoài phạm vi đồ án.

Mỗi thay đổi phải:

- ghi vào `Implement/lab/cowrie/README.md`;
- chụp snapshot mới;
- ghi `config_version` khác trong `run_note.txt`.

Như vậy dữ liệu trước và sau khi đổi không bị trộn.

## 5. Giới hạn

- Chỉ có một lượt chạy (RUN-01). Mỗi điểm lộ thấy một lần, trừ D1, D6 và D10, đã thấy lại trên lab Docker.
- D5 và D7 chưa chạy đối chứng trên máy thật cùng phiên bản. D5 dựa trên ngày phát hành có trong chính chuỗi phiên bản.
- VM-A thật là Ubuntu 24.04, còn honeypot giả Debian. Các khác biệt chỉ do bản phân phối (ví dụ không có `ifconfig`) không tính là điểm lộ.
