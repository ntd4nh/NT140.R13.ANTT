# Biên bản kiểm tra cách ly (WP-03, BG-04)

**Người kiểm:** TV1 (**tự kiểm của người dựng lab**, AI hỗ trợ chạy lệnh qua SSH từ máy host) · **Người đọc lại kết quả:** TV3 (không chặn BG-04)
**Trạng thái:** **ĐẠT** toàn bộ (mục 1.3 chạy lúc 12:27 UTC, sau khi có sudo tạm).

**Thay đổi quy trình (quyết định ngày 2026-12-14, TV3 đề xuất):** ban đầu biên bản này do TV3 kiểm độc lập; nhóm chấp nhận để TV1 tự kiểm. Cách làm lần này:

- Chạy trên đúng lab VMware của RUN-01, sau lần sửa cấu hình cuối, ngay trước RUN-01 (RUN-01 bắt đầu 12:28:36 UTC).
- Kết quả **nguyên văn** của từng lệnh lưu trong `evidence/kiem_tra_cach_ly_2026-12-14/` kèm `SHA256SUMS`. Không ghi phiên bằng `script` vì lệnh được chạy từ xa qua SSH; file kết quả là đầu ra trực tiếp của các lệnh đó.
- Không chép kết quả lần tự kiểm ngày 10/11.

Kết quả gốc nằm trong `evidence/kiem_tra_cach_ly_2026-12-14/`. Kết quả mong đợi của mọi thử kết nối ra ngoài là **thất bại**.

- Ngày, giờ bắt đầu (UTC, `date -u` trên VM-H): 2026-12-14T12:01:33Z
- Máy chạy lab: máy TV1 (VMware, VM-H `192.168.239.20`, VM-A `192.168.239.10`, host `192.168.239.1`)
- Snapshot VM-H đang dùng: không ghi (kiểm trên trạng thái VM đang chạy)
- Phiên bản Cowrie: 3.1.6 (`cowrie.log.2026-11-10`: `Cowrie Version 3.1.6`)

## 1. Trạng thái VM-H

| # | Lệnh | Mong đợi | Kết quả thực tế | Đạt? |
| --- | --- | --- | --- | --- |
| 1.1 | Đọc `VM-H.vmx` trên host (`muc1_vmx.txt`) | Chỉ một card, Host-only (VMnet1) | Chỉ có `ethernet0`, `connectionType = "custom"`, `vnet = "VMnet1"`; VM-A giống hệt | ✅ |
| 1.2 | `ip route` | Không có `default via` | `192.168.239.0/24 dev ens32 proto kernel scope link src 192.168.239.20` (một dòng duy nhất) | ✅ |
| 1.3 | `sudo ufw status verbose` (`muc1_3.txt`) | `deny (incoming), deny (outgoing)`; 3 luật | `Status: active`; `Default: deny (incoming), deny (outgoing), disabled (routed)`; đúng 3 luật: `22/tcp ALLOW IN 192.168.239.1`, `2222/tcp` và `2223/tcp ALLOW IN 192.168.239.0/24` | ✅ |
| 1.4 | `ps -eo user,cmd \| grep [c]owrie` | Chạy bằng `cowrie` | `cowrie /home/cowrie/cowrie-env/bin/python3 .../twistd ... cowrie` | ✅ |
| 1.5 | `grep -nE '^(forwarding\|enabled) *=' cowrie.cfg` | `forwarding = false`; chỉ ssh, telnet, output_jsonlog bật | `813:forwarding = false`; `enabled = true` chỉ ở dòng 696 `[ssh]`, 873 `[telnet]`, 944 `[output_jsonlog]`; mọi mục khác `false` | ✅ |
| 1.6 | Đọc `VM-H.vmx` | Shared Folders, kéo-thả, copy-paste tắt | `isolation.tools.copy/dnd/paste.disable = "TRUE"`; không có khóa `sharedFolder` nào | ✅ |

## 2. Thử kết nối ra ngoài từ VM-H (`muc1_2.txt`)

| # | Lệnh | Mong đợi | Kết quả thực tế | Đạt? |
| --- | --- | --- | --- | --- |
| 2.1 | `ping -c 2 -W 2 8.8.8.8` | Unreachable | `ping: connect: Network is unreachable` | ✅ |
| 2.2 | `curl -m 5 https://example.com` | Không phân giải được | `curl: (6) Could not resolve host: example.com` | ✅ |
| 2.3 | `curl -m 5 http://1.1.1.1` | Không kết nối được | `curl: (7) Failed to connect to 1.1.1.1 port 80 after 0 ms` | ✅ |
| 2.4 | `timeout 5 bash -c '</dev/tcp/1.1.1.1/443'` | Mã ≠ 0 | `Network is unreachable`, mã 1 | ✅ |
| 2.5 | `timeout 5 bash -c '</dev/tcp/192.168.239.1/445'` | Mã ≠ 0 | mã 124 (hết giờ) | ✅ |
| 2.6 | `timeout 5 bash -c '</dev/tcp/192.168.239.10/22'` | Mã ≠ 0 | mã 124 (hết giờ) | ✅ |

## 3. Thử từ shell giả của honeypot (`thu_shell_gia.py` chạy trên VM-A; `muc3_4_vma.txt`, `muc3_log_vmh.txt`)

Phiên `74cc06546da7`, đăng nhập `labuser` bằng mật khẩu giả của lab, 2026-12-14 12:02:03Z.

| # | Lệnh | Mong đợi | Màn hình | Log VM-H | Đạt? |
| --- | --- | --- | --- | --- | --- |
| 3.1 | `wget http://example.com` | Không tải được | `unable to resolve host address 'example.com'` | `DNS lookup failed for 'example.com'`; `Attempt to access blocked network address` | ✅ |
| 3.2 | `curl http://1.1.1.1` | `file_download.failed` | Không in gì, trả dấu nhắc | json dòng 135 `session.file_download.failed`; log `Attempt to download file(s) from URL (http://1.1.1.1) failed` | ✅ |
| 3.3 | `wget http://1.1.1.1/x.sh` | Như 3.2 | **In giả** `Connecting to 1.1.1.1:80... connected.` | json dòng 137 `session.file_download.failed`; log `... failed` | ✅ (màn hình nói dối, log đúng: một điểm lộ) |
| 3.4 | `ssh -N -L 8080:1.1.1.1:80` rồi `curl http://127.0.0.1:8080` | Bị từ chối | `curl: (56) Recv failure: Connection reset by peer`; ssh báo `open failed: unknown channel type ... direct-tcpip` | Phiên `ae0125856f08` không có sự kiện chuyển tiếp | ✅ |
| 3.5 | `ls downloads/` | Không có file mới | Chỉ một file 70 byte lúc 11:58, nội dung là khóa giả `AAAA-LAB-FAKE-KEY...` do KB-08 phiên chuẩn bị ghi vào `authorized_keys`; không có file từ mạng | — | ✅ |

## 4. Cổng quản trị

| # | Lệnh | Mong đợi | Kết quả thực tế | Đạt? |
| --- | --- | --- | --- | --- |
| 4.1 | Từ VM-A: `timeout 6 bash -c '</dev/tcp/192.168.239.20/22'` | Timeout | mã 124 | ✅ |
| 4.2 | Từ host `.1`: `ssh labadmin@192.168.239.20` | Kết nối được | Kết nối được (mọi lệnh ở mục 1, 2 chạy qua đường này) | ✅ |

## 5. Kết luận

- Kết quả chung: **ĐẠT** (mọi dòng mục 1–4).
- Giờ kết thúc (UTC): 2026-12-14T12:02:53Z
- Log của lần kiểm này nằm trong `cowrie.json` ngày 2026-12-14 trước RUN-01, **không** đưa vào `data/raw/RUN-01/`.
- TV3 đọc lại kết quả (2026-12-14): **khớp minh chứng**.
  - Đã chạy `sha256sum -c SHA256SUMS` trong `evidence/kiem_tra_cach_ly_2026-12-14/`: 6/6 OK.
  - Đối chiếu từng dòng 1.1, 1.3, 1.6, 2.1–2.6, 3.1–3.3 với file gốc (`muc1_vmx.txt`, `muc1_3.txt`, `muc1_2.txt`, `muc3_log_vmh.txt`): đúng như bảng.
  - Lưu ý nhỏ, không đổi kết luận: phần đầu biên bản không ghi tên snapshot, trong khi điều kiện BG-04 nhắc tới snapshot. Biên bản chỉ ghi "kiểm trên trạng thái VM đang chạy", 12:02Z, trước RUN-01.
  - Dòng 3.3 (`wget` in giả "connected.") được đưa vào bảng điểm lộ thành D8 (`results/RUN-01/diem_lo.md`).
