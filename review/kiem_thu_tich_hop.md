# Báo cáo kiểm thử tích hợp (WP-09) – RUN-TEST-DOCKER-01

**Người kiểm:** TV3 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Kết luận:** **ĐẠT**. Mọi chỉ số khớp, không phát sinh lỗi mới trong mã của nhóm.

**Mục đích (theo kế hoạch WP-09):** chứng minh cả luồng từ tương tác tới bảng kết quả cho số đúng. Lượt này do người không dựng lab và không viết bộ xử lý tự chạy lại trên máy khác. Kết quả được đối chiếu bằng phép đếm không dùng mã của TV2.

Minh chứng: `evidence/run_test_docker_2026-12-14/` (có `SHA256SUMS`).

## 1. Môi trường

| Mục | RUN-TEST-DOCKER-01 | RUN-01 (để so) |
| --- | --- | --- |
| Máy chạy | Máy TV3, Docker Desktop (`Implement/lab_docker/`) | Máy TV1, VMware |
| Honeypot | Image `cowrie/cowrie:3.1.6@sha256:99dc2531f317…`, IP `192.168.239.20` | Cowrie 3.1.6 cài bằng pip trên VM-H `192.168.239.20` |
| `cowrie.cfg` | Cùng file trong repo; sha256 `be5a4773f90e` sau khi đổi CRLF→LF (bản trong container là CRLF) | sha256 `be5a4773f90e` |
| `userdb.txt` | sha256 `e576ff3ec5cc` | sha256 `e576ff3ec5cc` |
| Nguồn tấn công | Container `attacker` (Ubuntu 24.04), IP `192.168.239.10` | VM-A `192.168.239.10` và host `192.168.239.1` |
| Script kịch bản | `experiments/scripts/kb_vma.py` của `main` (bản TV1 dùng cho RUN-01) | Như trái |
| Mạng | Docker `internal: true`, không publish cổng | Host-only, ufw chặn hai chiều |
| Lệch giờ δ | 0 (hai container dùng chung đồng hồ nhân của máy chạy Docker) | +0,024 s |

**Kiểm cách ly trước lượt chạy:** `kiem_cach_ly.sh` đạt 15/15. Mọi thử ra ngoài từ cả hai container đều thất bại, `wget` trong shell giả không tải được file. Kết quả nằm ở `evidence/run_test_docker_2026-12-14/kiem_cach_ly/kiem_cach_ly_docker.txt`. Log của lượt kiểm cách ly được tách khỏi log RUN-TEST: honeypot được dừng, xóa log, rồi khởi động lại; lúc đó chỉ kiểm qua `docker logs` để không tạo phiên lạ.

## 2. Lượt chạy

- **Thời gian:** 2026-12-14 13:27:06 → 13:29:29 UTC.
- **Kịch bản:** KB-01, 02, 03, 06, 07, 08, 09 từ nguồn `.10`, và KB-03-THAT (đối chứng trong container attacker).
- **Lệnh chạy:** `Implement/lab_docker/chay_chuan_bi.sh RUN-TEST-DOCKER-01`.
- **Không chạy:** KB-01 (Host) và KB-05. Cả hai cần nguồn `192.168.239.1`, mà mạng internal của Docker dành địa chỉ này cho gateway.
- **Đầu ra:**
  - 104 dòng JSON;
  - 5 file TTY;
  - 1 file lưu nội dung `authorized_keys` (KB-08);
  - nhật ký 75 dòng H.2.

## 3. Kết quả kiểm

| # | Phép kiểm | Cách làm | Kết quả |
| --- | --- | --- | --- |
| 1 | Toàn vẹn log | `sha256sum -c SHA256SUMS`; `process_run` cũng kiểm lại | OK, 0 lỗi |
| 2 | Bộ xử lý chạy một lệnh, báo cáo chất lượng sạch | `python -m analysis.process_run --run-dir … --data-origin lab --logbook …` | 104 sự kiện, 0 JSON hỏng, 0 event lạ, 0 mất trường bắt buộc, 0 lỗi timestamp |
| 3 | Gắn kịch bản | Báo cáo chất lượng mục 6 | 11/11 phiên gắn đúng; 0 unmatched, 0 ambiguous, 0 needs_review |
| 4 | Số phiên, lần đăng nhập, lệnh: đếm độc lập so với `sessions.csv` và `events.csv` | `python -I review/tai_hien/dem_doc_lap.py <run> <processed>` (chỉ thư viện chuẩn, không import `analysis/`) | **KHỚP**: 11 phiên; 11 thất bại / 5 thành công; 24 `command.input`; 1 `command.failed` |
| 5 | Bảng O1–O6 | `python -m analysis.make_tables --scenario KB-03` | Sinh đủ O1, O2, O3, O4, O6. Tổng O3 = 24 = tổng `n_commands` của O1 (xác nhận bản sửa ISS-05 trên lượt mới) |
| 6 | Lệnh không hỗ trợ | Đọc `events.csv` | `nt140_cmd_khong_ton_tai` là `unsupported`; 23 lệnh còn lại `unknown` (xác nhận bản sửa ISS-06) |
| 7 | Thứ tự lệnh và đối chiếu nhật ký ↔ sự kiện | `experiments/scripts/doi_chieu.py` | 75 dòng nhật ký → 88 `khop`, 18 `khong_co_su_kien_rieng` (dòng mốc, bước gửi username), **0 `khong_khop`, 0 `mo_ho`** |
| 8 | Tái lập RUN-01 | `python -I review/tai_hien/so_voi_RUN-01.py`: so từng kịch bản với các phiên nguồn `.10` của RUN-01 | **0 ô lệch.** Từng KB trùng số phiên, sự kiện, lần đăng nhập, lệnh và danh sách lệnh theo thứ tự. Bảng đối chiếu cũng trùng: 88/18 ở cả hai lượt |

Chi tiết phép 8 (mỗi ô: RUN-01 / RUN-TEST; nguồn `evidence/run_test_docker_2026-12-14/so_voi_RUN-01.txt`):

| KB | Phiên | Sự kiện | Đăng nhập thất bại | Đăng nhập thành công | Lệnh |
| --- | --- | --- | --- | --- | --- |
| KB-01 | 1 / 1 | 4 / 4 | 0 / 0 | 0 / 0 | 0 / 0 |
| KB-02 | 2 / 2 | 19 / 19 | 5 / 5 | 1 / 1 | 1 / 1 |
| KB-03 | 1 / 1 | 21 / 21 | 0 / 0 | 1 / 1 | 11 / 11 |
| KB-06 | 4 / 4 | 20 / 20 | 4 / 4 | 0 / 0 | 0 / 0 |
| KB-07 | 1 / 1 | 9 / 9 | 0 / 0 | 1 / 1 | 1 / 1 |
| KB-08 | 1 / 1 | 18 / 18 | 0 / 0 | 1 / 1 | 8 / 8 |
| KB-09 | 1 / 1 | 13 / 13 | 2 / 2 | 1 / 1 | 3 / 3 |
| **Tổng** | **11 / 11** | **104 / 104** | **11 / 11** | **5 / 5** | **24 / 24** |

**Ghi chú về file TTY:** 5 file TTY của RUN-TEST trùng tên và kích thước với 5 file TTY phía VM-A của RUN-01, nhưng khác nội dung byte. Tên file vì vậy không phải SHA-256 của chính file. Có thể Cowrie đặt tên theo nội dung hiển thị, còn mốc thời gian ghi trong file khác nhau, nhưng điều này chưa được kiểm trên mã Cowrie. Đầu ra hiển thị giống nhau, nên các điểm lộ D1, D3, D4 trong `results/RUN-01/diem_lo.md` lặp lại trên lượt này.

## 4. Lỗi phát hiện

Không có lỗi mới trong bộ xử lý (`analysis/`) hay script kịch bản. Hai chỗ chỉ thuộc lab Docker do TV3 viết đã được sửa ngay, không mở issue:

- `chay_chuan_bi.sh` còn gọi `kb_host.py` cho KB-09. Từ RUN-01, TV1 đã chuyển KB-09 sang `kb_vma.py`. Sửa: mọi KB đều chạy bằng `kb_vma.py`.
- `chay_chuan_bi.sh` và `kb_vma.py` chỉ nhận mã `RUN-xx` và `CHUAN-BI…`. Sửa: cho phép thêm `RUN-TEST…`. Mã `RUN-xx` chính thức vẫn không chạy được trên lab Docker.

Transcript KB-03-THAT của lượt này chạy trong container Ubuntu (nhân WSL2), không giống VM thật. Vì vậy nó **không** dùng để so điểm lộ; bảng điểm lộ dùng bản trên VM-A của RUN-01.

## 5. Giới hạn

- **Không kiểm nguồn thứ hai** (host `.1`: KB-01 Host, KB-05). Phần này chỉ có trong RUN-01.
- **δ = 0:** lượt này không thử được cách bộ xử lý chịu lệch giờ. Độ nhạy δ đã được kiểm riêng khi đóng ISS-01 (`review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md`) và trên RUN-01 (TV1: không đổi kết quả khi δ từ 0 đến 2 s).
- Lab Docker không phải lab chính thức. Dữ liệu RUN-TEST **không** đưa vào `data/raw/` và không dùng cho bảng kết quả của nhóm. Nó chỉ chứng minh luồng xử lý tái lập được.
- Kế hoạch có bước "TV4 lặp lại một phép đối chiếu". Nhóm đã bỏ bước này từ 2026-12-14 (`BAN_GIAO.md`). Thay vào đó, mọi phép kiểm ở mục 3 có lệnh chạy lại được và có đầu ra lưu trong `evidence/`.

## 6. Cách chạy lại

```bash
# Ở gốc repo, Git Bash
E=evidence/run_test_docker_2026-12-14
(cd $E/RUN-TEST-DOCKER-01 && sha256sum -c SHA256SUMS)
python -m analysis.process_run --run-dir $E/RUN-TEST-DOCKER-01 --data-origin lab \
  --logbook $E/client/nhat_ky_VM-A.csv --out-processed <tmp>/processed
python -I review/tai_hien/dem_doc_lap.py $E/RUN-TEST-DOCKER-01 <tmp>/processed
python experiments/scripts/doi_chieu.py --run-dir $E/RUN-TEST-DOCKER-01 \
  --logbook $E/client/nhat_ky_VM-A.csv --transcript-dir $E/client --out <tmp>/doi_chieu.csv
```

Muốn chạy một lượt mới (cần Docker Desktop):

1. Ở `Implement/lab_docker`, chạy `docker compose up -d` rồi `./kiem_cach_ly.sh`.
2. Dừng honeypot và xóa `du_lieu/log`, `du_lieu/tty`, `du_lieu/downloads`.
3. Khởi động lại honeypot.
4. Chạy `./chay_chuan_bi.sh RUN-TEST-DOCKER-02`.
