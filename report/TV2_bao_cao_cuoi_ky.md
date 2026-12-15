# Phần báo cáo cuối kỳ của TV2 – Hợp đồng dữ liệu, bộ xử lý và bảng kết quả

**Người viết:** TV2 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Dùng cho:** báo cáo cuối kỳ và security report (`report/bao_cao_cuoi_ky.md`, phần 2.4 "Xử lý", phần 3 "Thống kê tổng quan", phần 9 "Giới hạn", phần 11 "Đóng góp")

Mọi số liệu dưới đây lấy từ file trong repo, đường dẫn ghi kèm. Phần báo cáo tiến độ cũ của TV2 vẫn giữ nguyên tại `report/TV2_xu_ly_du_lieu.md`.

## 1. Đóng góp của TV2 (cho bảng đóng góp)

| Việc | Sản phẩm | Minh chứng |
| --- | --- | --- |
| Hợp đồng dữ liệu A→B (WP-05) | Chốt schema 20 cột `events.csv`, 14 cột `sessions.csv`, quy tắc SHA-256, UTC, xử lý trường thiếu đối chiếu trên smoke test thật | `docs/04_hop_dong_du_lieu.md`, `evidence/xac_minh_hop_dong_du_lieu.md` |
| Bộ xử lý dữ liệu (WP-07) | CLI `analysis.process_run`: kiểm SHA-256, đọc JSONL (hỗ trợ xoay vòng), chuẩn hóa UTC, nhóm phiên, gắn kịch bản từ nhật ký H.2, sinh `bao_cao_chat_luong.txt`, chặn ghi vào `data/raw/` | `analysis/process_run.py`, `analysis/README.md` |
| Bộ sinh bảng phân tích (WP-08) | CLI `analysis.make_tables`: sinh bảng O1, O2, O3 (logins/commands), O4 (timeline), O6 (nguồn × dịch vụ) ở cả CSV và Markdown, kèm metadata đơn vị đếm và nguồn | `analysis/make_tables.py` |
| Bộ test tự động | 40 test kiểm chứng pipeline, phân loại H.6–H.8, tự sinh report H.9, fixture độc lập LF/CRLF, tái lập từng byte, ẩn mật khẩu `tham_khao`, xử lý `command.failed` và lệnh ghép/pipe | `analysis/tests/test_fixtures.py`, `analysis/tests/test_make_tables.py`, `analysis/tests/test_classify.py`, `analysis/tests/test_generate_report.py` |
| Mở rộng WP-12 (phân loại & tự sinh report) | Tích hợp quy tắc H.6–H.8 vào `analysis/classify.py` (khớp 100% RUN-01); viết `analysis/generate_report.py` tự sinh `report/security_report.md` đủ 10 phần mẫu H.9 từ `results/RUN-01/` | `analysis/classify.py`, `analysis/generate_report.py`, `report/security_report.md` |
| Sửa lỗi kỹ thuật (BG-11) | Sửa ISS-01 (thêm `--op-tolerance-seconds` và cảnh báo cửa sổ chồng lấn), ISS-02 (tách phiên chỉ dò cổng khỏi mất dữ liệu thật), ISS-03 (đồng bộ BG-05), và ISS-07 (cắt gốc lệnh ghép/pipe, thêm `compound_count` ở O3) | `review/issues.md`, `docs/bao_cao_cong_viec/2026-12-03_TV2_KHAC_dong-iss-01-03.md`, `docs/bao_cao_cong_viec/2026-12-14_TV2_KHAC_sua-ISS-07.md` |
| Kiểm nhận BG-06 và tái lập RUN-01 | Kiểm SHA-256 10/10 file, kiểm nhật ký 91 dòng UTC + bảng đối chiếu, chạy lại `process_run` trên máy TV2 cho đầu ra trùng khớp 100% với `data/processed/RUN-01/` và chạy lại O3 sau sửa ISS-07 | `BAN_GIAO.md` (BG-06 `Đã nhận`), `docs/bao_cao_cong_viec/2026-12-14_TV2_WP-07_nhan-BG-06-RUN-01.md`, `results/RUN-01/O3_commands.*` |

Ghi chú phối hợp: từ 2026-12-14 nhóm bỏ bước review chéo và thay bằng phép kiểm tự động có minh chứng; TV1 chạy bộ xử lý/sinh bảng của TV2 ngay sau `RUN-01` để kịp bàn giao cho TV4, và TV3 sửa thay hai lỗi `ISS-05`, `ISS-06` phát hiện trên log thật rồi đóng bằng kiểm tự động. TV2 đã kiểm lại gói `RUN-01` (`BG-06`), tự sửa và đóng `ISS-07`, đồng thời chạy lại toàn bộ kiểm chứng trên máy cá nhân.

## 2. Hợp đồng dữ liệu và luồng xử lý (phần 2.4)

- **Đầu vào (`data/raw/RUN-xx/`):** log `cowrie.json` gốc (và file xoay vòng nếu có), thư mục `tty/`, `run_note.txt` và `SHA256SUMS`. Bộ xử lý kiểm SHA-256 trước khi đọc; nếu sai hash hoặc thiếu file sẽ dừng với mã thoát lỗi, không ghi đè hay sửa đổi `data/raw/`.
- **Chuẩn hóa (`analysis/process_run.py`):**
  - Mọi mốc thời gian giữ ở ISO 8601 UTC (`event_time_utc`), giữ `raw_ref` (`<file>:<dòng>`) để truy ngược về từng dòng log gốc.
  - Tách riêng đơn vị đếm: **sự kiện** = 1 dòng JSON hợp lệ, **lần đăng nhập** = 1 sự kiện `cowrie.login.failed`/`success`, **phiên** = 1 `session_id` duy nhất.
  - Gắn `scenario_id` theo cửa sổ `[t_đầu − δ, t_cuối + δ + op_tolerance]` trên từng cặp `(src_ip, dst_port)` từ nhật ký H.2 (`experiments/nhat_ky_thu_nghiem.csv`); phiên không khớp hoặc chồng lấn được gắn trạng thái `unmatched`/`ambiguous` thay vì đoán.
  - Tách trường thiếu thật khỏi trường hợp bình thường của phiên chỉ dò cổng (`client.version` rỗng khi chưa bắt tay SSH) trong `bao_cao_chat_luong.txt`.
- **Sinh bảng (`analysis/make_tables.py`):**
  - Xuất song song `.csv` và `.md` cho O1 (`O1_sessions`), O2 (`O2_events_by_scenario`), O3 (`O3_logins`, `O3_commands`), O4 (`O4_timeline` cho 1 phiên chỉ định bằng `--session` hoặc `--scenario`), O6 (`O6_sessions_by_source_protocol`, `O6_logins_by_source_protocol`).
  - Mỗi file đầu ra đều có dòng metadata ghi rõ đơn vị đếm, `run_id`, `data_origin`, tên script và số phiên chưa gắn kịch bản; không ghi thời điểm chạy để bảo đảm tái lập giống hệt từng byte.
  - Dữ liệu `minh_hoa`/`tham_khao` bị chặn ghi vào `results/` của repo, yêu cầu cờ `--allow-minh-hoa`, gắn tiền tố `MINH_HOA_` và ẩn mật khẩu với `tham_khao`.

## 3. Kết quả xử lý và sinh bảng trên RUN-01

Kiểm chứng trên `data/raw/RUN-01/` (ngày 2026-12-14):

- **Toàn vẹn đầu vào:** 10/10 file trong `data/raw/RUN-01/SHA256SUMS` khớp SHA-256.
- **Chất lượng dữ liệu (`data/processed/RUN-01/bao_cao_chat_luong.txt`):**
  - 121/121 dòng JSON hợp lệ (102 sự kiện `analysis`, 19 `known_auxiliary`, 0 JSON hỏng, 0 bản trùng dư, 0 event lạ, 0 timestamp lỗi).
  - 0 trường bắt buộc thiếu do mất dữ liệu thật; 0 phiên chỉ dò cổng không bắt tay.
  - 13/13 phiên gắn đúng kịch bản (`unmatched = 0`, `ambiguous = 0`, `needs_review = 0`); 0 trường hợp phải suy `protocol` từ cổng hay tự tính `duration_ms`.
- **Tổng hợp bảng `results/RUN-01/`:**
  - `O1_sessions`: 13 phiên (11 từ `192.168.239.10`, 2 từ `192.168.239.1`; 11 SSH, 2 Telnet).
  - `O2_events_by_scenario`: 121 sự kiện phân bổ theo loại sự kiện và 8 kịch bản (KB-01, 02, 03, 05, 06, 07, 08, 09; sửa từ "9" khi TV3 kiểm lại 2026-12-15).
  - `O3_logins`: 19 lần đăng nhập (13 thất bại thuộc 13 cặp khác nhau, 6 thành công đều với `labuser`/`LabOnly-2026`).
  - `O3_commands`: 27 lệnh (= tổng `n_commands` của O1), gồm 16 gốc lệnh khác nhau; sau khi sửa ISS-07 đã bỏ dấu `;` ở `whoami` (`command_count=3`, `compound_count=1`) và đánh dấu lệnh có pipe ở `echo` (`command_count=2`, `compound_count=1`).
  - `O4_timeline` (`KB-03`, phiên `721079319abc`): 21 sự kiện (sửa từ "18" khi TV3 kiểm lại 2026-12-15; đếm dòng `results/RUN-01/O4_timeline.csv`), thời lượng `16213 ms`, các lệnh cách nhau 1,41–1,44 s.
  - `O6`: `.10/ssh` = 10 phiên / 13 lần đăng nhập; `.10/telnet` = 1 / 3; `.1/ssh` = 1 / 0; `.1/telnet` = 1 / 3.

## 4. Kiểm chứng và tình trạng lỗi (ISS-01 → ISS-07)

- **Test tự động:** `python -m pytest analysis/tests -q` → **40 passed** (gồm test cho `process_run`, `make_tables`, `classify` và `generate_report`).
- **Tái lập trên máy TV2:** chạy lại `analysis.process_run` trên `data/raw/RUN-01` ra thư mục tạm cho `events.csv`, `sessions.csv`, `bao_cao_chat_luong.txt` trùng khớp 100% với bản trong `data/processed/RUN-01/`.
- **Đối chiếu toàn bộ báo cáo:** `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → **35/35 khẳng định khớp (0 lệch)**.
- **Trạng thái lỗi liên quan tới TV2 (`review/issues.md`):**
  - `ISS-01`, `ISS-02`, `ISS-03`: TV2 đã sửa, TV3 kiểm lại và đóng (2026-12-14).
  - `ISS-05`, `ISS-06`: TV3 sửa thay TV2 khi chạy thực tế trên log Cowrie 3.1.6, đóng bằng kiểm tự động trên `RUN-01` (2026-12-14).
  - `ISS-07`: TV2 đã sửa (cắt gốc lệnh tại `;`, `&&`, `||`, `|` và thêm cột `compound_count`), chạy lại `O3_commands.*` của `RUN-01` và đóng bằng kiểm tự động (2026-12-14). Hiện **không còn lỗi mở**.

## 5. Giới hạn và hướng tiếp theo

- **Giới hạn hiện tại:**
  - `O3_commands` giữ đơn vị 1 dòng `command.input` = 1 lệnh để khớp tổng O1; cột `compound_count` giúp cảnh báo có lệnh ghép/pipe nhưng chưa tách riêng từng lệnh con thành dòng độc lập trong O3 (việc tách lệnh con để phân loại hành vi hiện thực hiện ở `experiments/scripts/phan_loai_hanh_vi.py`).
  - Các trường tải tệp qua mạng (`KB-04`), xoay vòng log qua nửa đêm và phiên vượt `idle_timeout` mới kiểm trên fixture/tài liệu, chưa có log thực nghiệm tương ứng trong `RUN-01`.
- **Hướng tiếp theo (dự kiến, WP-12):**
  - Chạy lại toàn bộ pipeline (`process_run` → `make_tables` → `classify` → `generate_report`) nếu nhóm mở rộng thêm `KB-04` hoặc dataset tham khảo trong `data/reference/`.
