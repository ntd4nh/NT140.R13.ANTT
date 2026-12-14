# Phần báo cáo cuối kỳ của TV3 – Kiểm chứng, deception và điểm lộ

**Người viết:** TV3 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Dùng cho:** người ghép báo cáo cuối kỳ và security report (mẫu H.9: phần "Phạm vi và phương pháp" cho cách kiểm chứng, phần 8 "Deception và điểm lộ", phần giới hạn)

Mọi số liệu dưới đây lấy từ file trong repo, đường dẫn ghi kèm. Phần báo cáo tiến độ cũ của TV3 vẫn ở `report/TV3_review_deception.md`.

## 1. Đóng góp của TV3 (cho bảng đóng góp)

| Việc | Sản phẩm | Minh chứng |
| --- | --- | --- |
| Review sản phẩm của TV1, TV2, TV4 (tới 2026-12-14, trước khi nhóm bỏ bước review) | 4 bản review | `review/review_TV1_WP-01_WP-02_WP-03.md`, `review/review_TV2_WP-05_WP-07.md`, `review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md`, `review/review_TV4_WP-04_kich_ban.md` |
| Danh sách lỗi | 7 lỗi (3 trung bình, 4 thấp, 0 chặn), mỗi lỗi có bước tái hiện; ISS-01→06 đã đóng, ISS-07 (Thấp, gốc lệnh ở O3) còn mở | `review/issues.md` |
| Sửa thay TV2 hai lỗi phát hiện trên log Cowrie thật | ISS-05 (O3 đếm đôi lệnh), ISS-06 (`command_supported` lệch vì dấu cách thừa); 2 test mới; chạy lại bảng RUN-01 | `analysis/make_tables.py`, `analysis/process_run.py`, `analysis/tests/`; `docs/bao_cao_cong_viec/2026-12-14_TV3_KHAC_gop-sua-ISS-05-06-chay-lai-RUN-01.md` |
| Phép đếm độc lập (không dùng mã của TV2) | Script đếm thẳng từ `cowrie.json` và so từng phiên, từng dòng với đầu ra của bộ xử lý | `review/tai_hien/dem_doc_lap.py`, `review/tai_hien/so_voi_RUN-01.py` |
| Lab Docker tái lập lab trên máy khác | Cowrie 3.1.6 ghim digest, cùng `cowrie.cfg`, mạng `internal`; script kiểm cách ly 15 mục | `Implement/lab_docker/` |
| Phiên chuẩn bị trên lab Docker | Trả lời các điểm `[XM]` về hành vi Cowrie; tìm ra ISS-06 | `evidence/chuan_bi_docker_2026-12-14/` |
| Kiểm thử tích hợp WP-09 | Lượt RUN-TEST-DOCKER-01: tái lập phần nguồn VM-A của RUN-01 với **0 ô lệch** | `review/kiem_thu_tich_hop.md`, `evidence/run_test_docker_2026-12-14/` |
| Biên bản kiểm tra cách ly (mẫu) và đọc lại bản TV1 tự kiểm | Mẫu biên bản; đọc lại: hash 6/6 OK, các dòng khớp file gốc | `review/kiem_tra_cach_ly.md` mục 5 |
| Ghi chú deception và telemetry (WP-13) | Nguyên lý, mức tương tác, nguồn telemetry, 11 yếu tố mồi | `docs/00_nguyen_ly_deception_telemetry.md` |
| Bảng điểm lộ O7 (WP-13) | 10 điểm lộ từ RUN-01 và 1 điểm từ lab Docker, mỗi điểm có căn cứ | `results/RUN-01/diem_lo.md` |
| Soạn thay TV4 (TV4 đồng ý) | Bản nháp KB-06→KB-09, quy ước nhật ký, ghép báo cáo tiến độ vòng 2. RUN-01 dùng bản KB của TV4, không dùng bản nháp này | `docs/bao_cao_cong_viec/2026-12-14_TV4_WP-04_mo-rong-kich-ban-KB06-09.md` |

## 2. Cách nhóm kiểm chứng số liệu (phần "Phạm vi và phương pháp")

Mọi con số trong bảng kết quả được kiểm bằng ít nhất một cách khác với cách sinh ra nó:

1. **Toàn vẹn:** log gốc có `SHA256SUMS`; bộ xử lý từ chối chạy nếu hash lệch.
2. **Đếm độc lập:** `review/tai_hien/dem_doc_lap.py` chỉ dùng thư viện chuẩn, không import `analysis/`. Script đếm phiên, lần đăng nhập, lệnh từ `cowrie.json` rồi so với `sessions.csv`, `events.csv`.
   - Trên RUN-01: O3 = O1 = 27 lệnh = số `command.input` trong log.
3. **Đối chiếu nhật ký ↔ log:** mỗi bước trong nhật ký H.2 phải có sự kiện khớp hoặc có giải thích (`experiments/scripts/doi_chieu.py`).
   - RUN-01: 100 `khop`, 26 `khong_co_su_kien_rieng`, 0 `khong_khop`, 0 `mo_ho`.
4. **Tái lập trên máy khác (WP-09):** TV3 chạy lại cùng script kịch bản trên lab Docker. RUN-TEST-DOCKER-01 cho đúng 11 phiên, 104 sự kiện, 11/5 lần đăng nhập thất bại/thành công và 24 lệnh. Cả 7 kịch bản nguồn VM-A trùng từng ô với RUN-01, kể cả danh sách lệnh theo thứ tự.
5. **Test tự động:** `python -m pytest -q analysis/tests` cho 32 passed. Mỗi lỗi đã sửa có test báo lỗi trên mã cũ.

**Lỗi tìm được và tác động:** ISS-01→06 đều được tìm trước khi bảng kết quả được dùng; ISS-07 (Thấp) tìm sau, khi viết nhận xét, và không làm sai tổng nào. Hai lỗi đáng kể là ISS-05 và ISS-06; chúng chỉ lộ ra trên log Cowrie thật, không lộ trên smoke test:

- O3 từng cộng ra 28 lệnh, trong khi đúng là 27.
- Lệnh không tồn tại từng bị gán `unknown`, trong khi đúng là `unsupported`.

Cả hai đã được sửa và chạy lại trên `data/raw/RUN-01`, không cần chạy lại lab.

## 3. Deception và điểm lộ (phần 8)

### 3.1. Nguyên lý (tóm tắt `docs/00` mục 1–3)

- Honeypot là tài nguyên giả, không có người dùng hợp lệ, nên mọi tương tác đều đáng quan sát. Giá trị của nó nằm ở **mồi** (thứ làm kẻ tấn công tin là thật) và **telemetry** (dữ liệu ghi được).
- Nhóm dùng Cowrie ở mức **tương tác trung bình** (`backend = shell`): kẻ tấn công vào được shell giả, mọi lệnh do Cowrie tự trả lời. Mức này đủ để quan sát lệnh, còn rủi ro kiểm soát bằng cách ly.
- **Telemetry theo lớp, có ví dụ trong RUN-01** (`data/raw/RUN-01/cowrie.json`, viết tắt `json:n`):

| Lớp | Sự kiện | Ví dụ |
| --- | --- | --- |
| Kết nối | `session.connect` / `session.closed` | `json:1` |
| Phiên bản client | `client.version` | `json:2` |
| Xác thực | `login.failed` / `login.success` | Theo từng phiên trong `data/processed/RUN-01/sessions.csv` |
| Lệnh | `command.input` | `json:60–71` |
| Lệnh không hỗ trợ | `command.failed` | `json:70` |
| Ghi file trong hệ thống file giả | `session.file_download` có `destfile`, không có `url` | `json:89`, KB-08 |
| Màn hình | `log.closed` cùng file TTY | `json:72` |

### 3.2. Yếu tố mồi (`docs/00` mục 4)

- Cấu hình chỉ khác bản mặc định của Cowrie 3.1.6 ở 2 dòng: `forwarding = false` và bật Telnet. Ngoài ra `userdb.txt` có đúng một tài khoản giả.
- Tên máy, banner, nhân, hệ thống file giả đều giữ mặc định. TV1 đã kiểm phần này trên VM-H (đạt).

### 3.3. Điểm lộ (O7, `results/RUN-01/diem_lo.md`)

Năm điểm lộ dễ nhận ra nhất, đều có căn cứ trong RUN-01:

| # | Điểm lộ | Căn cứ |
| --- | --- | --- |
| D1 | `ps aux` in 77 dòng trống, không có tiến trình nào | So transcript KB-03 với VM-A thật; file TTY; lặp lại trên lab Docker |
| D4 | `ifconfig` báo IP `192.168.0.1` trong khi client đang kết nối tới `192.168.239.20`; MAC có bit multicast | Transcript KB-03 |
| D2 | Banner SSH là OpenSSH 9.2p1, nhưng `ssh -V` trong shell trả 7.9p1 (2018) | Transcript KB-01 (host) và KB-03 |
| D3 | `id` trả `labuser` nhưng `/etc/passwd` không có `labuser`, lại có tài khoản mặc định `phil` | Transcript KB-03 |
| D7 | `crontab -` không báo lỗi, nhưng `crontab -l` ngay sau đó trả `no crontab` | Transcript KB-08 |

**Phát hiện chính về telemetry:** RUN-01 có 27 lệnh nhưng chỉ có 1 `command.failed`, là lệnh cố ý không tồn tại. Mọi điểm lộ thật đều là lệnh "chạy được" nhưng trả kết quả sai, nên `cowrie.json` không đánh dấu gì. Muốn biết honeypot lộ ở đâu phải đọc **đầu ra** trong file TTY. Muốn biết kẻ tấn công có nhận ra hay không phải suy từ hành vi sau đó, ví dụ thoát ngay sau `ps aux`.

**Đề xuất cải thiện mồi (dự kiến, chưa làm):**

- Đổi tên máy.
- Cho `ssh_version` khớp banner, và đổi `kernel_version` cùng thời kỳ.
- Thêm `labuser` vào `/etc/passwd` giả.
- Sửa `ifconfig` theo IP thật.

D1 (`ps aux` rỗng) và D6 (mã terminal `ESC[4h`) có thể nằm trong mã Cowrie: `cowrie.cfg` không có tùy chọn cho hai hành vi này, nhưng chưa đọc mã nguồn để khẳng định (dự kiến).

## 4. Giới hạn cần ghi trong báo cáo

- Kẻ tấn công là thành viên nhóm. Bảng điểm lộ cho biết điểm nào **có thể** lộ, không đo được kẻ tấn công thật có nhận ra hay không.
- Mỗi điểm lộ thấy trong một lượt RUN-01. D1, D6, D10 được thấy lại trên lab Docker. D5, D7 chưa đối chứng trên máy thật cùng bản phân phối. `curl -m` (L5) vẫn dự kiến.
- Kiểm thử tích hợp chạy trên lab Docker, không phải lab VMware. Nó không kiểm nguồn thứ hai (host `.1`) và không kiểm lệch giờ (δ = 0). Độ nhạy δ đã được kiểm riêng khi đóng ISS-01 và trên RUN-01.
- Cách ly của lab chính thức chỉ có bản tự kiểm của TV1. TV3 đọc lại và thấy khớp minh chứng, nhưng không kiểm độc lập trên máy TV1.
- Từ 2026-12-14 nhóm bỏ bước review chéo. Các sản phẩm sau ngày này chỉ được kiểm bằng phép kiểm tự động có minh chứng (mục 2), không có người thứ hai đọc lại.
