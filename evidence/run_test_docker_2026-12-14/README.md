# RUN-TEST-DOCKER-01 – kiểm thử tích hợp WP-09 (TV3, 2026-12-14)

Đây là lượt kiểm thử trên lab Docker (`Implement/lab_docker/`), **không phải RUN chính thức**. Không đưa vào `data/raw/`. Báo cáo đầy đủ ở `review/kiem_thu_tich_hop.md`.

| Thư mục / file | Nội dung |
| --- | --- |
| `RUN-TEST-DOCKER-01/` | Log gốc: `cowrie.json` (104 dòng), `tty/` (5), `downloads/` (1, nội dung khóa giả của KB-08), `run_note.txt`, `SHA256SUMS` |
| `client/` | Nhật ký H.2 `nhat_ky_VM-A.csv` (75 dòng), transcript từng KB, transcript KB-03-THAT |
| `kiem_cach_ly/` | Kết quả `kiem_cach_ly.sh` ngay trước lượt chạy: 15/15 đạt |
| `processed/` | Đầu ra `analysis.process_run`: `events.csv`, `sessions.csv`, `bao_cao_chat_luong.txt` |
| `results/` | Bảng O1–O6 từ `analysis.make_tables --scenario KB-03` |
| `dem_doc_lap.txt` | Phép đếm độc lập của TV3 so với `processed/`: KHỚP |
| `doi_chieu_RUN-TEST-DOCKER-01.csv` | Đối chiếu nhật ký ↔ sự kiện: 88 `khop`, 18 `khong_co_su_kien_rieng`, 0 `khong_khop`, 0 `mo_ho` |
| `so_voi_RUN-01.txt` | So từng KB với phần nguồn VM-A của RUN-01: 0 ô lệch |

Giá trị IP là địa chỉ trong lab, **không phải IOC**. Mật khẩu và khóa trong log là giá trị giả của lab.
