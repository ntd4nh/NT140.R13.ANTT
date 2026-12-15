# So sánh điểm lộ trước/sau cải thiện mồi Cowrie (`v1` vs `v2`, lab Docker)

**Ngày:** 2026-12-15 · **Người thực hiện:** TV2 · **Môi trường:** `Implement/lab_docker` (`cowrie/cowrie:3.1.6`, mạng `internal: true`, không mở cổng ra host).

## 1. Thay đổi cấu hình (`v1` → `v2`)
File `Implement/lab_docker/cowrie_moi_v2.cfg` giữ nguyên toàn bộ `Implement/lab/cowrie/cowrie.cfg` (`v1`), chỉ đổi 3 dòng:

| Dòng | `v1` (mặc định Cowrie) | `v2` (cải thiện mồi) | Điểm lộ mục tiêu |
| --- | --- | --- | --- |
| 29 | `hostname = svr04` | `hostname = app-srv-01` | D9 (tên máy mặc định) |
| 203 | `#internet_facing_ip = 9.9.9.9` | `internet_facing_ip = 192.168.239.20` | D4 (IP giả của `ifconfig`) |
| 617 | `ssh_version = OpenSSH_7.9p1, OpenSSL 1.1.1a  20 Nov 2018` | `ssh_version = OpenSSH_9.2p1 Debian-2+deb12u3, OpenSSL 3.0.13 30 Jan 2024` | D2, D5 (khớp banner dòng 738 & nhân Debian 12) |

## 2. Kết quả đối chiếu trước/sau (cùng chuỗi 9 lệnh trên PTY 80×24)
Nguồn minh chứng: `transcript_v1_mac_dinh.txt` và `transcript_v2_cai_thien.txt`.

| Điểm lộ | Trước (`v1`) | Sau (`v2`) | Kết luận |
| --- | --- | --- | --- |
| **D9** Tên máy (`hostname`, `uname -a`, dấu nhắc) | `svr04` (dòng 9–10, 16) | `app-srv-01` (dòng 9–10, 16) | **Đã khắc phục** bằng `cowrie.cfg` |
| **D2 / D5** Mâu thuẫn banner SSH và `ssh -V` | Banner `OpenSSH_9.2p1 Debian-2+deb12u3` vs `ssh -V` `OpenSSH_7.9p1 (2018)` (dòng 1, 18) | `ssh -V` trả `OpenSSH_9.2p1 Debian-2+deb12u3, OpenSSL 3.0.13 30 Jan 2024` (dòng 18), khớp banner & nhân Debian 12 | **Đã khắc phục** bằng `cowrie.cfg` |
| **D4** `ifconfig` sai IP & MAC multicast | `inet addr:192.168.0.1`, `Bcast:192.168.0.255` (dòng 21) | `inet addr:192.168.239.20`, `Bcast:192.168.239.255` (dòng 21); nhưng MAC `d7:ae:8f:93:93:4a` vẫn có byte đầu lẻ (`0xd7`, bit multicast) | **Khắc phục được IP**; MAC ngẫu nhiên của Cowrie vẫn có thể sinh bit multicast |
| **D3** `/etc/passwd` thiếu `labuser`, còn `phil` | `grep -E 'labuser\|phil' /etc/passwd` chỉ ra `phil` (dòng 117) | Giống hệt `v1` (dòng 117) | **Chưa khắc phục** bằng `cowrie.cfg` (cần sửa `honeyfs/etc/passwd`) |
| **D6** Mã terminal `ESC[4h`/`ESC[4l` quanh dấu nhắc | Xuất hiện ở mọi dấu nhắc (dòng 9–119) | Xuất hiện giống hệt `v1` (dòng 9–119) | **Chưa khắc phục** bằng `cowrie.cfg` |
| **D1** `ps aux` | Với PTY `80x24`, Cowrie in 76 dòng tiến trình nhưng cắt cụt ở cột `START` (thiếu cột `TIME`, `COMMAND`; dòng 39–115) | Giống hệt `v1` (dòng 39–115) | **Chưa khắc phục** bằng `cowrie.cfg` (hành vi phụ thuộc chiều rộng PTY trong shell giả lập) |

## 3. Nhận xét ngắn
Chỉ sửa 3 dòng trong `cowrie.cfg` đã xử lý được ngay 3 điểm lộ dễ thấy (**D9**, **D2/D5**, và phần IP của **D4**), không ảnh hưởng tới luồng log JSON. Các điểm lộ còn lại (**D1**, **D3**, **D6** và bit multicast của **D4**) nằm ở lớp hệ thống file giả (`honeyfs`/`fs.pickle`) hoặc lớp mô phỏng lệnh của Cowrie.
