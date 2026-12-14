# Lab Docker (không cần tự cài máy ảo)

**Người dựng:** TV3 (có AI hỗ trợ) · **Ngày:** 2026-12-14 · **Trạng thái:** đã chạy trên máy TV3. Kiểm cách ly 15/15 đạt; một phiên chuẩn bị chạy đủ KB nguồn VM-A (`evidence/chuan_bi_docker_2026-12-14/`). **Chưa được nhóm thống nhất** làm lab chính thức.

Lab này dựng lại phần VM-H và VM-A của lab VMware (`docs/02_so_do_lab.md`) bằng hai container. Chỉ cần Docker Desktop, không phải cài Ubuntu.

## Dùng để làm gì, không dùng để làm gì

| Dùng được | Không dùng |
| --- | --- |
| Phiên chuẩn bị: chạy thử script, trả lời các điểm [XM] về hành vi Cowrie | **RUN chính thức** (RUN-01…): vẫn chạy trên lab VMware của TV1, theo sơ đồ đã thống nhất |
| TV3 tái lập lab và kiểm thử tích hợp (WP-09, RUN-TEST) trên máy khác | **Kiểm tra cách ly BG-04:** biên bản phải kiểm đúng lab sẽ chạy RUN |
| Tập dượt quy trình RUN, thử bộ xử lý và bảng của TV2 trên log Cowrie thật | Nguồn Host `192.168.239.1` (KB-05, KB-01 lặp lại từ Windows): container không đóng vai này được |
| | Đối chứng KB-03 "máy thật": container chạy trên nhân WSL2, không giống VM Ubuntu |

Log sinh ở đây **không** đưa vào `data/raw/`. Script chỉ cho dùng mã lượt `CHUAN-BI…` (phiên chuẩn bị) hoặc `RUN-TEST…` (kiểm thử tích hợp WP-09, xem `review/kiem_thu_tich_hop.md`); mã `RUN-xx` chính thức bị từ chối.

## Thành phần

| Container | Thay cho | IP | Nội dung |
| --- | --- | --- | --- |
| `honeypot` | VM-H | `192.168.239.20` | `cowrie/cowrie:3.1.6`, ghim theo digest; gắn đúng `Implement/lab/cowrie/cowrie.cfg`; `userdb.txt` một dòng `labuser:x:LabOnly-2026` (mật khẩu giả, giống `docs/03` mục 0.2); chạy bằng UID 999; bỏ mọi capability |
| `attacker` | VM-A | `192.168.239.10` | Ubuntu 24.04 có `ssh`, `sshpass`, `python3`, `script`; gắn `experiments/scripts/` (chỉ đọc) |

Mạng `lab` là mạng Docker `internal`: không có default route, không NAT, không có DNS ra ngoài. Không container nào publish cổng ra Windows hay mạng LAN. Dùng cùng dải `192.168.239.0/24` như lab VMware, nên script, hợp đồng dữ liệu và bộ xử lý chạy không phải sửa gì.

Image Cowrie chính thức mặc định chạy bằng host network (`docs/01` mục 3.5). Ở đây container được đặt vào mạng `internal`, **không** dùng host network; `kiem_cach_ly.sh` kiểm lại điều này mỗi lần chạy.

## Cách dùng

Chạy trong **Git Bash** ở thư mục này. Lần đầu cần Internet để tải image; sau đó lab chạy không cần mạng.

```bash
cd Implement/lab_docker
docker compose up -d --build        # khởi động lab (lần đầu tự build attacker)
./kiem_cach_ly.sh                   # BẮT BUỘC trước khi chạy kịch bản; phải ra "0 không đạt"
./chay_chuan_bi.sh CHUAN-BI-DOCKER-02            # chạy đủ KB nguồn VM-A
./chay_chuan_bi.sh CHUAN-BI-DOCKER-03 KB-07      # hoặc chỉ một vài KB
# Lượt kiểm thử tích hợp: log phải bắt đầu trống, không lẫn phiên của kiem_cach_ly.sh
docker compose stop honeypot && rm -rf du_lieu/log/* du_lieu/tty/* du_lieu/downloads/* && docker compose start honeypot
docker compose logs honeypot | grep "Ready to accept"   # kiểm sẵn sàng bằng log, KHÔNG dùng nc (sẽ tạo phiên)
./chay_chuan_bi.sh RUN-TEST-DOCKER-02
docker compose down                 # tắt lab
```

Đầu ra nằm trong `du_lieu/` (đã có trong `.gitignore`, không commit):

| Thư mục | Nội dung |
| --- | --- |
| `du_lieu/log/cowrie.json` | Log JSON của Cowrie |
| `du_lieu/tty/` | File TTY |
| `du_lieu/attacker/<mã lượt>/` | Nhật ký H.2 và transcript |

**Log sạch cho mỗi lượt:** trước khi chạy, dừng honeypot và chuyển log cũ đi chỗ khác:

```bash
docker compose stop honeypot
mkdir -p du_lieu/cu && mv du_lieu/log/* du_lieu/tty/* du_lieu/cu/
docker compose start honeypot
```

**Xử lý bằng mã của TV2:** chép `cowrie.json`, `tty/` vào một thư mục tạm có tên bằng mã lượt, rồi tạo `run_note.txt` và `SHA256SUMS`. Ví dụ ở `evidence/chuan_bi_docker_2026-12-14/README.md`. `run_note.txt` ghi `clock_offset_s=0`, vì hai container dùng chung đồng hồ. Sau đó chạy:

```bash
python -m analysis.process_run --run-dir <tmp>/CHUAN-BI-DOCKER-02 --data-origin lab \
  --out-processed <tmp>/proc --logbook du_lieu/attacker/CHUAN-BI-DOCKER-02/nhat_ky_VM-A.csv \
  --op-tolerance-seconds 1.0
```

## Lỗi thường gặp

- **`can't open file '/home/labadmin/C:/Program Files/Git/...'`:** Git Bash đã đổi đường dẫn thành đường dẫn Windows. Hai script trong thư mục này đã đặt sẵn `MSYS_NO_PATHCONV=1`; khi tự gõ lệnh `docker compose exec`, nhớ đặt biến này.
- **Bộ xử lý báo `không có trong SHA256SUMS`:** tạo manifest với tiền tố `./` như TV1 (`sha256sum ./cowrie.json ./tty/* ./run_note.txt`), và nhớ đưa cả `run_note.txt` vào.
