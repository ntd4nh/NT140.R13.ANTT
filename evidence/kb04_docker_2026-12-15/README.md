# Thực nghiệm bổ sung KB-04 trên lab Docker (`CHUAN-BI-KB04-DOCKER-01`)

**Ngày:** 2026-12-15 · **Người thực hiện:** TV2 (chạy trên `Implement/lab_docker`, mạng `internal: true`, không mở cổng ra host) · **Tính chất:** thực nghiệm bổ sung trên lab Docker (không thay thế `RUN-01` trên lab VMware, không ghi vào `data/raw/`).

## 1. Bối cảnh và cách ly
- Mạng Docker `nt140-lab_lab`: `Internal=true`, `Ports={}` (không publish cổng ra Windows/LAN).
- Kiểm tra kết nối ra ngoài từ container client (`192.168.239.10`): `1.1.1.1:80` thất bại (`[Errno 101] Network is unreachable`).
- Trên `192.168.239.10:8000`, dựng `http.server` phục vụ tệp văn bản vô hại `test_kb04.txt` (78 byte, SHA-256 `4f611c9e4d549bd7ca1bc8c44c48b08faa745d3fde6f95728ec02374af158f36`).

## 2. Thao tác và kết quả quan sát
Phiên SSH `c1e42114bceb` (`192.168.239.10` → `192.168.239.20:2222`, `labuser`/`LabOnly-2026`):

1. `2026-12-15T14:45:14Z`: gõ `wget http://192.168.239.10:8000/test_kb04.txt` (`cowrie.json:7`).
2. `2026-12-15T14:45:18Z`: gõ `ls -la test_kb04.txt` (`cowrie.json:8`).
3. `2026-12-15T14:45:20Z`: gõ `exit` (`cowrie.json:9`).

**Phát hiện kỹ thuật quan trọng về Cowrie 3.1.6:**
- Trong `cowrie_stdout.log` (dòng `14:45:14.693418Z`), Cowrie 3.1.6 ghi:
  `Attempt to access blocked network address`
- Cơ chế chống SSRF tích hợp sẵn của Cowrie 3.1.6 chặn `wget` tải từ địa chỉ IP riêng RFC1918 (`192.168.239.10`) và không có tùy chọn tắt trong `cowrie.cfg`.
- Vì vậy, trong lab dùng dải `192.168.239.0/24`, `cowrie.session.file_download` không phát sinh; đồng thời shell giả in thông báo lỗi phân giải tên miền bất thường cho một địa chỉ IP số (`Resolving 192.168.239.10 ... failed: Temporary failure in name resolution`) — đây cũng là một dấu hiệu lộ mồi bổ sung.

## 3. Kiểm chứng bộ xử lý và phân loại (`analysis.process_run` + `analysis.classify`)
Chạy `analysis.process_run` và `analysis.classify` trên bản sao tạm của thư mục này:
- `SHA256SUMS`: khớp 3/3 file (`cowrie.json`, `run_note.txt`, `tty/5531b181...`).
- `behavior.csv`: phiên `c1e42114bceb` được gán **`B3+B4`** (không dùng `scenario_id`).
- `attack_mapping.md`: ghi nhận **`T1105 Ingress Tool Transfer`** (Command and Control, 1 sự kiện, căn cứ `cowrie.json:7` `wget http://192.168.239.10:8000/test_kb04.txt`), cùng `T1059.004` và `T1083`.
