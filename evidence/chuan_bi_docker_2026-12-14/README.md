# Phiên chuẩn bị trên lab Docker – 2026-12-14

**Người chạy:** TV3 (có AI hỗ trợ) · **Mã lượt:** `CHUAN-BI-DOCKER-01` · **Lab:** `Implement/lab_docker/`

> **Đây KHÔNG phải lượt RUN và KHÔNG phải log của lab VMware.** Đây là phiên chuẩn bị chạy trên lab Docker. Mục đích: chạy thử script nguồn VM-A lần đầu và trả lời các điểm [XM] về hành vi của Cowrie. Không dùng số liệu ở đây làm kết quả O1–O7. Phiên chuẩn bị trên lab VMware (`docs/03` mục 0.5) vẫn phải làm.

## Môi trường

| Thành phần | Giá trị |
| --- | --- |
| Honeypot | Image `cowrie/cowrie:3.1.6@sha256:99dc2531…bd345` (tag `sha-ea9513e`), Cowrie Version 3.1.6, chạy bằng UID 999 |
| Cấu hình | `Implement/lab/cowrie/cowrie.cfg` của TV1, gắn nguyên file. So với `cowrie.cfg.dist` trong image: chỉ khác dòng 813 (`forwarding = false`), 873 (`[telnet] enabled = true`), đúng như `Implement/lab/cowrie/README.md` |
| `userdb.txt` | Một dòng `labuser:x:LabOnly-2026` (mật khẩu giả của lab) |
| Mạng | Mạng Docker `internal`, `192.168.239.0/24`; honeypot `.20`, attacker `.10`; không publish cổng nào |
| Attacker | Ubuntu 24.04 trong container (OpenSSH client, `sshpass`, Python 3.12.3), user `labadmin` |
| Đồng hồ | Hai container dùng chung đồng hồ của máy ảo Docker, nên `clock_offset_s = 0` là giá trị thật, không phải giả định |
| Máy chạy | Máy TV3, Windows 11, Docker Desktop 29.4.3 (nhân WSL2) |

## Nội dung

| File | Là gì |
| --- | --- |
| `cowrie.json`, `tty/` | Log gốc của Cowrie cho phiên chuẩn bị: 106 sự kiện, 11 phiên |
| `client/nhat_ky_VM-A.csv` | Nhật ký H.2 do script ghi (`run_id = CHUAN-BI-DOCKER-01`) |
| `client/KB-*_VM-A.txt` | Transcript phía client; `KB-09_VM-A.raw` là byte Telnet nguyên văn |
| `client/KB-03_VM-A_that.*` | Đối chứng KB-03 trên container attacker. **Đây là container trên nhân WSL2, không phải VM Ubuntu**, nên chỉ dùng làm ví dụ, không làm bản đối chứng cho O7 |
| `doi_chieu_CHUAN-BI-DOCKER-01.csv` | Bảng đối chiếu bằng `experiments/scripts/doi_chieu.py` (bản đã sửa ngày 14/12), δ = 0,5 s |
| `kiem_cach_ly_docker.txt` | Kết quả `Implement/lab_docker/kiem_cach_ly.sh`: 15 đạt, 0 không đạt. **Không thay BG-04** |
| `SHA256SUMS` | Hash của mọi file trên |

Thứ tự chạy: KB-01, KB-02, KB-03, KB-06, KB-07, KB-08 (`kb_vma.py`), KB-09 (`kb_host.py`), rồi KB-03-THAT. Nghỉ 12 s giữa hai kịch bản (`Implement/lab_docker/chay_chuan_bi.sh`).

## Kết quả

**Số lượng khớp mong đợi** (`docs/03` mục 0.4, phần nguồn VM-A):

| | Mong đợi | Thực tế (`cowrie.json`) |
| --- | --- | --- |
| Phiên | 11 | 11 |
| `login.failed` / `login.success` | 11 / 5 | 11 / 5 |
| `command.input` | 26 | 26 |

**Gắn kịch bản:** `analysis.process_run` (`--op-tolerance-seconds 1.0`) gán 11/11 phiên `matched` đúng kịch bản; 0 `unmatched`, 0 `ambiguous`. Bảng đối chiếu: 90 dòng `khop`, 18 dòng `khong_co_su_kien_rieng`, 0 dòng `khong_khop`.

**Các điểm [XM] đã trả lời** (Cowrie 3.1.6, cùng cấu hình; vẫn cần xác nhận lại ở phiên chuẩn bị trên VMware):

| Điểm [XM] | Quan sát | Căn cứ |
| --- | --- | --- |
| KB-01 hủy ở dấu nhắc không sinh `login.*` | Đúng: phiên `ac1ea3c5c452` không có sự kiện đăng nhập | `cowrie.json` |
| KB-06: 4 username bị từ chối | Đúng: 4 phiên, mỗi phiên 1 `login.failed` (`admin`, `test`, `oracle`, `ubuntu`) | `cowrie.json` |
| KB-07: lệnh gửi kèm ghi thành mấy `command.input` | **Một**, `input` là nguyên chuỗi `uname -a; whoami; cat /proc/cpuinfo; nproc` (dòng 71) | `cowrie.json:71` |
| KB-07: có `client.size` không | **Không** (phiên `1f79df46a459`); có `log.closed` | `cowrie.json` |
| `nproc`, `crontab`, `busybox` có sinh `command.failed` không | **Không**: shell giả đều trả kết quả. `crontab -l` in `no crontab for labuser`; `crontab -` nhận dòng cron mà không báo gì; `busybox` in `BusyBox v1.20.2 (Debian 1:1.20.0-7)` | `client/KB-08_VM-A.txt`, `client/KB-09_VM-A.txt` |
| Telnet cho 3 lần thử trong một kết nối, với username khác nhau | **Có**: phiên `b12aa745ad20` có `admin`, `root` thất bại rồi `labuser` thành công | `cowrie.json` |
| Shell giả có giữ dòng vừa ghi vào `authorized_keys` trong cùng phiên không | **Có**: `cat ~/.ssh/authorized_keys` in lại đúng chuỗi khóa giả | `client/KB-08_VM-A.txt` |

**Hai hành vi chưa có trong tài liệu của nhóm:**

1. **`command.failed` có dấu cách thừa ở cuối `input`:** `'nt140_cmd_khong_ton_tai '` (dòng 41), trong khi `command.input` là `'nt140_cmd_khong_ton_tai'`. Vì vậy `analysis.process_run` gán `command_supported = unknown` cho lệnh này thay vì `unsupported` (ghi thành **ISS-06** trong `review/issues.md`). `doi_chieu.py` đã sửa để so sau khi bỏ khoảng trắng.
2. **Ghi file bằng chuyển hướng sinh `cowrie.session.file_download`:** lệnh `echo "…" >> ~/.ssh/authorized_keys` (KB-08) cho một sự kiện có `destfile=/home/labuser/.ssh/authorized_keys`, `shasum`, `outfile`, **không có `url`** (dòng 90). Đây là ghi file trong hệ thống file giả, không phải tải qua mạng. Khi đếm "tải tệp" (KB-04, IOC) phải tách loại này ra.

**ISS-05 xác nhận trên log Cowrie thật:** `make_tables` cho tổng O3 lệnh = 27, trong khi tổng `n_commands` của O1 = 26. Lệch đúng 1, do `nt140_cmd_khong_ton_tai` bị đếm 2 lần.

**Quan sát cho bảng điểm lộ (O7, ban đầu):** thông tin CPU giả là `Intel(R) Xeon(R) CPU E5-2680 v4`, giá trị mặc định. Banner `busybox` ghi hai phiên bản khác nhau trong một dòng (`v1.20.2` và `1:1.20.0-7`). `crontab -` không phản hồi gì.
