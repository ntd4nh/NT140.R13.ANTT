# Đánh giá bộ phân loại hành vi H.6 trên lượt hỗn hợp (`CHUAN-BI-HH-DOCKER-01`)

**Ngày:** 2026-12-15 · **Người thực hiện:** TV2 (chạy trên `Implement/lab_docker`, mạng `internal: true`, không mở cổng ra host) · **Bộ phân loại:** `analysis.classify` (chạy không truyền `scenario_id`).

> **Ghi chú minh bạch về tính khách quan:** 5 kịch bản hỗn hợp (`HH-01` → `HH-05`) do TV2 duyệt thực hiện với gợi ý tình huống bẫy từ AI, chạy thật trên Cowrie 3.1.6 (`lab_docker`). Vì cùng sử dụng AI hỗ trợ, lượt này chứng minh bộ phân loại xử lý đúng các phiên đa hành vi và ca bẫy; nếu cần đánh giá mù hoàn toàn (blind test), TV3 vẫn có thể tự soạn thêm một lượt không có AI tham gia.

## 1. Kết quả gán nhãn từng phiên (5/5 đúng toàn bộ tập nhãn)

| Mã | `session_id` | Thao tác chính | Nhãn kỳ vọng (H.6) | Nhãn `analysis.classify` | Thuộc tính phát hiện | Kết quả |
| --- | --- | --- | --- | --- | --- | --- |
| **HH-01** | `28b87be4792d` | Sai 2 lần → đúng → `uname -a`, `crontab -l`, `exit` | `B2+B3` | `B2+B3` | `kieu=doan_mat_khau` | **Đúng** (`crontab -l` không bị gán nhầm `B5`) |
| **HH-02** | `0f6b1a01c8f5` | Đúng → `whoami`, `wget http://192.168.239.10:8000/a.txt`, `history -c`, `exit` | `B3+B4+B5` | `B3+B4+B5` | – | **Đúng** (bắt đủ 3 hành vi trong 1 phiên) |
| **HH-03** | `c32e07016a7f` | Sai 3 mật khẩu cùng user `labuser` → đúng → `pwd`, `echo hello`, `exit` | `B2` | `B2` | `lap_lai_trong_phien=3;kieu=doan_mat_khau` | **Đúng** (`pwd`, `echo` không bị gán nhầm `B3`/`B5`) |
| **HH-04** | `4289773e6dc9` | SSH `exec` không PTY: `id && ls -la && echo '...' >> ~/.ssh/authorized_keys` | `B3+B5` | `B3+B5` | `tu_dong=exec_khong_pty` | **Đúng** (tách `&&` và nhận diện `exec_khong_pty`) |
| **HH-05** | `6f93ff8222d7` | Kết nối rồi ngắt ngay, không đăng nhập | `B1` | `B1` | – | **Đúng** |

## 2. Thống kê theo từng nhóm hành vi (TP / FP / FN)

| Nhóm | Gán đúng (TP) | Gán thừa (FP) | Bỏ sót (FN) |
| --- | --- | --- | --- |
| B1 | 1 | 0 | 0 |
| B2 | 2 | 0 | 0 |
| B3 | 3 | 0 | 0 |
| B4 | 1 | 0 | 0 |
| B5 | 2 | 0 | 0 |

## 3. Nhận xét kỹ thuật
- Bộ quy tắc vượt qua cả 2 ca bẫy (`crontab -l` ở `HH-01` không gây dương tính giả `B5`; lệnh thường `pwd`/`echo` ở `HH-03` không gây dương tính giả `B3`) và nhận diện đúng phiên đa nhãn `B3+B4+B5` (`HH-02`) cũng như bot `exec` ghép lệnh `&&` (`HH-04`).
- **Quan sát về cửa sổ 5 phút (`CUA_SO_GIAY = 300`):** `HH-01` chỉ có 2 lần đăng nhập sai nhưng vẫn nhận thuộc tính `kieu=doan_mat_khau` vì chạy cách `HH-03` (3 lần sai, cùng `src_ip` và cùng `username=labuser`) chỉ ~11 giây, nên tổng số mật khẩu khác nhau trong cửa sổ 5 phút là 5 (≥ 3). Đây là hành vi đúng thiết kế gom liên phiên của H.6.
