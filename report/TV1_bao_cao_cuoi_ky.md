# Phần báo cáo cuối kỳ của TV1 – Lab, cách ly và thu thập RUN-01

**Người viết:** TV1 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Dùng cho:** người ghép báo cáo cuối kỳ và security report (mẫu H.9, phần 2 "Phạm vi và phương pháp", phần 8–9)

Mọi số liệu dưới đây lấy từ file trong repo, đường dẫn ghi kèm. Phần báo cáo tiến độ cũ của TV1 vẫn ở `report/TV1_lab.md`.

## 1. Đóng góp của TV1 (cho bảng đóng góp)

| Việc | Sản phẩm | Minh chứng |
| --- | --- | --- |
| Chọn công cụ, thiết kế lab | Cowrie 3.1.6 (SSH 2222, Telnet 2223), sơ đồ 3 máy host-only | `docs/01_quyet_dinh_pham_vi_cong_cu.md`, `docs/02_so_do_lab.md` |
| Dựng lab, cấu hình | VM-H chạy Cowrie bằng user `cowrie`; `userdb.txt` một dòng; ufw; README dựng lại | `Implement/lab/README_chay_lab.md`, `Implement/lab/cowrie/` |
| Smoke test | Log thật đầu tiên cho TV2 chốt schema | `evidence/smoke_test/` |
| Kiểm cách ly trước RUN-01 | Đạt đủ mục 1–4 (tự kiểm của người dựng lab) | `review/kiem_tra_cach_ly.md`, `evidence/kiem_tra_cach_ly_2026-12-14/` |
| Kiểm yếu tố mồi | Cấu hình chỉ khác bản mặc định 2 dòng | `docs/00_nguyen_ly_deception_telemetry.md` mục 4, `evidence/kiem_cau_hinh_moi_2026-12-14/` |
| Phiên chuẩn bị | Trả lời mọi điểm `[XM]` của KB-01 → KB-09; sửa 2 lỗi script (K2, K3) | `evidence/chuan_bi_RUN-01/README.md` |
| Chạy RUN-01 và xuất log | 8 kịch bản khác nhau, 9 lượt chạy trên honeypot (KB-01 từ cả 2 nguồn), 2 nguồn; log gốc có hash; nhật ký; đối chiếu | `data/raw/RUN-01/`, `experiments/` |
| Chạy bộ xử lý và sinh bảng | `events.csv`, `sessions.csv`, O1–O6 (dùng mã của TV2) | `data/processed/RUN-01/`, `results/RUN-01/` |

Từ 2026-12-14 nhóm bỏ bước review chéo; TV1 làm thêm phần chạy lượt (WP-06, vốn do TV4 chủ trì), kiểm cách ly (vốn của TV3) và chạy bộ sinh bảng của TV2.

## 2. Lab và cách ly (phần "Phạm vi và phương pháp")

- **Máy:** VM-H `192.168.239.20` (Ubuntu Server, Cowrie 3.1.6 trong venv, user `cowrie`); VM-A `192.168.239.10` (nguồn 1); máy host Windows `192.168.239.1` (nguồn 2). Cả hai VM chỉ có một card VMnet1 host-only.
- **Firewall VM-H:** `deny (incoming), deny (outgoing)`; chỉ mở 22 từ host, 2222 và 2223 từ subnet lab.
- **Cấu hình Cowrie:** giữ mặc định trừ `forwarding = false`, bật Telnet và `userdb.txt` một dòng (`labuser` với mật khẩu giả). sha256 `cowrie.cfg` `be5a4773f90e…`.
- **Kiểm cách ly (2026-12-14, 12:01–12:27 UTC, ngay trước RUN-01):** ping, DNS, HTTP, TCP từ VM-H ra ngoài đều thất bại; `wget`/`curl` trong shell giả đều `file_download.failed`; chuyển tiếp cổng SSH bị từ chối; VM-A không vào được cổng quản trị. Đây là **tự kiểm** của người dựng lab, không có kiểm độc lập.

## 3. Thu thập RUN-01

- **Thời gian:** 2026-12-14 12:28:36 → 12:31:53 UTC. Thứ tự và khoảng nghỉ 11 s giữa hai kịch bản theo `docs/03` mục 0.4.
- **Kịch bản:** KB-01, 02, 03, 06, 07, 08, 09 từ VM-A; KB-05, KB-01 lặp lại từ host; KB-03-THAT chạy cùng 11 lệnh trên VM-A thật để so. Không chạy KB-04.
- **Lệch giờ** (`experiments/RUN-01/do_lech_gio.md`): VM-A − VM-H = +0,024 s; host − VM-H = −0,224 s.
- **Log gốc** `data/raw/RUN-01/`: 121 dòng JSON, 6 file TTY, 1 file lưu nội dung chuyển hướng; `SHA256SUMS` kiểm lại khớp cả trên bản clone mới từ GitHub.

| Chỉ số | Mong đợi (`docs/03` mục 0.4) | Log thật |
| --- | --- | --- |
| Phiên | 13 | 13 (VM-A: 10 SSH + 1 Telnet; host: 1 SSH + 1 Telnet) |
| `login.failed` / `login.success` | 13 / 6 | 13 / 6 |
| `command.input` | 27 | 27 |

**Độ đầy đủ của thu thập (O5, `experiments/doi_chieu_RUN-01.csv`):** mọi bước trong 91 dòng nhật ký có sự kiện tương ứng hoặc có giải thích: 100 `khop`, 26 `khong_co_su_kien_rieng` (dòng mốc, bước gửi username), 0 `khong_khop`, 0 `mo_ho`. 13/13 phiên gắn đúng kịch bản; kết quả không đổi khi δ từ 0 đến 2 s. Đếm độc lập bằng script riêng khớp `events.csv` và `sessions.csv`.

## 4. Quan sát về honeypot từ phía lab (đầu vào cho điểm lộ và deception)

- `wget http://1.1.1.1/x.sh` trong shell giả in `Connecting to 1.1.1.1:80... connected.` dù log ghi tải thất bại: màn hình nói dối, log nói thật (`review/kiem_tra_cach_ly.md` mục 3.3).
- `crontab -` nhận lệnh không báo lỗi nhưng `crontab -l` trả `no crontab for labuser`: shell giả không giữ trạng thái crontab (KB-08).
- Banner SSH công bố OpenSSH 9.2p1 nhưng `ssh -V` trong shell trả 7.9p1 (2018): hai phiên bản mâu thuẫn (KB-01, KB-03).
- Cowrie lưu nội dung lệnh `echo ... >> .ssh/authorized_keys` thành `session.file_download` (có `destfile`, không có `url`) lúc đóng phiên; đây là ghi file trong hệ thống file giả, không phải tải qua mạng.
- Lệnh gửi kèm khi kết nối (KB-07, kiểu bot) được ghi thành **một** `command.input` chứa nguyên chuỗi `whoami; uname -a; hostname; id`.
- Telnet cho thử 3 lần trong một kết nối (KB-09).

## 5. Giới hạn cần ghi trong báo cáo

- Dữ liệu do nhóm tự tạo trong lab cô lập; IP nguồn là máy trong lab, **không phải IOC độc hại**.
- Một lượt chạy (RUN-01), cỡ mẫu nhỏ; không có KB-04 (tải tệp).
- Cách ly chỉ có tự kiểm của người dựng lab.
- ~~Hai lỗi mã còn mở ảnh hưởng một phần bảng: ISS-05 (O3 đếm 28 lệnh, đúng là 27), ISS-06 (`command_supported` của lệnh không tồn tại là `unknown`).~~ **Cập nhật 2026-12-14 (TV3):** đã sửa ISS-05, ISS-06 và chạy lại `process_run`, `make_tables` trên `data/raw/RUN-01`: O3 = 27 = O1, lệnh không tồn tại là `unsupported`; cả hai đã đóng (`review/issues.md`).
- Lab chỉ còn trên máy TV1. Mọi dữ liệu cần cho phân tích và báo cáo đã có trong repo; dựng lại lab theo `Implement/lab/README_chay_lab.md` nếu cần lượt mới.
