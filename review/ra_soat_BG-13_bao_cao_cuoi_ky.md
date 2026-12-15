# Rà soát báo cáo cuối kỳ ghép (BG-13) và kiểm mã ATT&CK (WP-11)

**Người rà soát:** TV3 (AI hỗ trợ) · **Ngày:** 2026-12-14 · **Đối tượng:** `report/bao_cao_cuoi_ky.md` và các file nó dựa vào (`results/RUN-01/nhan_xet.md`, `attack_mapping.md`, `observable.csv`, `behavior.csv`, `danh_gia_phan_loai.md`), commit `4c69972` · **Kết luận:** **Đạt sau khi sửa 4 chỗ** (mục 3). Không có số liệu sai.

> **Giới hạn của lần rà soát:** bản ghép và các bảng WP-11 được soạn trong cùng phiên làm việc có AI hỗ trợ (vai TV4), ngay trước lần rà soát này. Vì vậy lần rà soát không hoàn toàn độc lập. Để bù lại, mọi con số được **tính lại bằng script từ file nguồn**, và mọi mã ATT&CK được **mở lại trên trang chính thức**, không dựa vào trí nhớ.

## 1. Kiểm số liệu

Script: `review/tai_hien/kiem_so_bao_cao_cuoi_ky.py`. Script chỉ đọc file và tính lại từng khẳng định từ các nguồn sau:

- `data/raw/RUN-01/cowrie.json`;
- `data/processed/RUN-01/`;
- `experiments/doi_chieu_RUN-01.csv`;
- nhật ký thử nghiệm;
- các bảng trong `results/RUN-01/`.

Kết quả: **35/35 khẳng định khớp, 0 lệch.** Các nhóm khẳng định đã kiểm:

- Số dòng JSON, phiên, phiên theo nguồn và giao thức, lần đăng nhập, lệnh, `command.failed`, TTY.
- 9 loại sự kiện.
- 4 ô của O6.
- Credential.
- Kết quả đối chiếu (100/26/0/0) và độ lệch thời gian (trung vị 0,014 s, lớn nhất 8,58 s, lớn nhất trừ `file_download` 0,267 s).
- Thời lượng và nhịp lệnh của KB-03.
- 41 observable theo loại, HASSH.
- Phân bố nhãn B1–B5.

Chạy lại bằng lệnh: `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py`.

## 2. Kiểm mã ATT&CK trên attack.mitre.org

Ngày 2026-12-14, TV3 mở lại 16 trang kỹ thuật (13 trang có căn cứ, 3 trang để riêng). Site ghi **ATT&CK v20.1**; liên kết phiên bản trỏ tới `/versions/v20/`. Cả 16 trang tải được và không trang nào ghi deprecated hay revoked.

| Mã | Tên trên trang | Tactic trên trang | Trùng `attack_mapping.md` |
| --- | --- | --- | --- |
| T1110 | Brute Force | Credential Access | Có |
| T1110.001 | Brute Force: Password Guessing | Credential Access | Có |
| T1110.003 | Brute Force: Password Spraying | Credential Access | Có |
| T1033 | System Owner/User Discovery | Discovery | Có |
| T1082 | System Information Discovery | Discovery | Có |
| T1016 | System Network Configuration Discovery | Discovery | Có |
| T1083 | File and Directory Discovery | Discovery | Có |
| T1057 | Process Discovery | Discovery | Có |
| T1087.001 | Account Discovery: Local Account | Discovery | Có |
| T1098.004 | Account Manipulation: SSH Authorized Keys | Persistence, Privilege Escalation | Có |
| T1053.003 | Scheduled Task/Job: Cron | Execution, Persistence, Privilege Escalation | Có |
| T1070.003 | Indicator Removal: Clear Command History | Stealth | Có |
| T1059.004 | Command and Scripting Interpreter: Unix Shell | Execution | Có |
| T1078 (để riêng) | Valid Accounts | Stealth, Persistence, Privilege Escalation, Initial Access | Có |
| T1595 (để riêng) | Active Scanning | Reconnaissance | Có |
| T1105 (để riêng) | Ingress Tool Transfer | Command and Control | Có |

Ngoài tên và tactic, tôi kiểm thêm **mỗi lần gán có đúng phạm vi của kỹ thuật không**, bằng cách đối chiếu với lệnh trong `raw_ref`. Ba lần gán cần lưu ý:

- **T1053.003:** chỉ gán cho lệnh cài cron (`cowrie.json:84`). `crontab -l` chỉ là xem, nên không gán. Đúng.
- **T1098.004:** gán cho lệnh ghi khóa (`cowrie.json:82`). `cat .ssh/authorized_keys` là đọc lại, nên không gán. Đúng.
- **T1110 cha cho KB-05, KB-09:** chỉ có 2 lần thất bại với các cặp khác nhau, không đủ mẫu để chọn kỹ thuật con. Dừng ở kỹ thuật cha là đúng nguyên tắc CISA nêu ở H.8.

## 3. Các chỗ đã sửa

| # | Vị trí | Vấn đề | Sửa |
| --- | --- | --- | --- |
| 1 | `bao_cao_cuoi_ky.md` mục 8; `diem_lo.md` mục 4; `TV3_bao_cao_cuoi_ky.md` mục 3.3 | Khẳng định "`ps aux` rỗng và `ESC[4h` nằm trong mã Cowrie, không sửa được bằng cấu hình" **chưa có căn cứ**: chưa ai đọc mã nguồn Cowrie. Lỗi nằm ở bảng điểm lộ do chính TV3 viết | Đổi thành: không có tùy chọn trong `cowrie.cfg`; có thể nằm trong mã; chưa kiểm mã nguồn (dự kiến) |
| 2 | `bao_cao_cuoi_ky.md` mục 7; `attack_mapping.md` (sinh lại từ script) | Ghi v20.0, trong khi site hiện là v20.1 | Ghi v20.1 và ghi rõ đã kiểm lại 16 trang. Tên và tactic không đổi |
| 3 | `bao_cao_cuoi_ky.md` mục 2.1 | "`wget`/`curl` trong shell giả cho `file_download.failed`" nói quá. Theo biên bản cách ly 3.1, `wget example.com` lỗi ở bước phân giải tên, không sinh `file_download.failed` | Tách hai trường hợp: tên miền → lỗi phân giải tên; địa chỉ IP → `file_download.failed` |
| 4 | `bao_cao_cuoi_ky.md` đầu file, mục 2.4, 9, 12; `TV3_bao_cao_cuoi_ky.md` | "Không con số nào gõ tay" khó kiểm. Chưa có ISS-07. Trạng thái BG-13 lỗi thời | Thay bằng "đã tính lại bằng script, 35/35 khớp". Thêm ISS-07. Ghi BG-13 đã xong |

## 4. Các điều kiện BG-13

| Điều kiện (`BAN_GIAO.md`) | Kết quả |
| --- | --- |
| Đủ 7 phần theo dàn ý | Bản ghép theo mẫu security report H.9 (10 phần) và có thêm phần đóng góp, việc còn lại. Bản này phủ đủ nội dung của 7 phần dàn ý I.1: đề tài và phạm vi, đã làm tới đâu, phương pháp, thu thập và xử lý, kết quả, vướng mắc và giới hạn, hướng tiếp theo. Nếu cần slide theo đúng 7 phần thì dựng từ bản này |
| Phần "đã làm được tới đâu" đứng trước "dự định tiếp theo" | Đạt: mục 1–11 trình bày kết quả, mục 12 là việc còn lại |
| Mọi khẳng định có minh chứng; việc chưa làm ghi "dự kiến" | Đạt sau khi sửa chỗ 1 và chỗ 3 |

## 5. Còn mở sau rà soát

- **Phần cuối kỳ của TV2 chưa có.** Dòng TV2 ở mục 11 đang ghi theo sản phẩm có trong repo.
- **ISS-07** (Thấp, TV2) mở.
- **Lượt hỗn hợp để đánh giá bộ phân loại (H.6): dự kiến.** Bộ quy tắc và lượt kiểm nếu cùng do một phiên AI soạn thì không khách quan. Nội dung lượt hỗn hợp nên do một thành viên tự soạn.

---

## 6. Kiểm lại sau thay đổi của TV2 (2026-12-15, main `81744d2`)

TV2 đã gộp ba thay đổi vào main sau lần rà soát trên:

- phần cuối kỳ của TV2;
- bản sửa ISS-07;
- `analysis/classify.py` và `analysis/generate_report.py`.

Hai thay đổi đầu cũng sửa `report/bao_cao_cuoi_ky.md`.

| Phép kiểm | Kết quả |
| --- | --- |
| `python -m pytest -q analysis/tests` | 40 passed |
| `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py`, thêm 5 khẳng định mới: số kịch bản, số lượt chạy kịch bản, O4, số gốc lệnh O3, số file trong manifest | 40/40 khớp |
| ISS-07: sinh lại O1–O6 vào thư mục tạm | 7 file CSV giống bản trong repo (bỏ qua kiểu xuống dòng) |
| ISS-07: đếm O3 độc lập (cắt tại `;`, `&&`, `\|\|`, `\|`) | Khớp `command_count` và `compound_count` từng dòng; tổng 27 |
| `analysis.classify` so với `results/RUN-01/` (bản do script của TV4 sinh) | 4 file trùng nội dung; chỉ khác dòng ghi tên script và một câu chú thích |
| `analysis.generate_report` sinh lại `report/security_report.md` | Giống hệt bản trong repo |

**Đã sửa thêm 2 số sai** (lỗi diễn đạt, không ảnh hưởng bảng nào):

| Vị trí | Sai | Đúng (căn cứ) |
| --- | --- | --- |
| `bao_cao_cuoi_ky.md` mục 1; `TV1_bao_cao_cuoi_ky.md` mục 1; `TV2_bao_cao_cuoi_ky.md` mục 4 | "9 kịch bản" | 8 kịch bản khác nhau, 9 lượt chạy trên honeypot vì KB-01 chạy từ cả 2 nguồn (`sessions.csv`, nhật ký RUN-01). `security_report.md` ghi đúng 8 |
| `TV2_bao_cao_cuoi_ky.md` mục 4 | O4 KB-03 có "18 sự kiện" | 21 dòng trong `results/RUN-01/O4_timeline.csv` |

**Lưu ý, không phải lỗi:**

- Tách lệnh ghép bằng biểu thức chính quy không xét dấu nháy. Một lệnh như `echo 'a;b'` sẽ bị đánh dấu là lệnh ghép trong `compound_count`, dù gốc lệnh vẫn đúng. RUN-01 không có trường hợp này.
- `results/RUN-01/` hiện do script của TV4 sinh, còn TV2 đã có `analysis.classify` cho cùng nội dung. Nên chọn một nguồn chính cho các lượt sau, để không phải giữ hai bản quy tắc.

**ISS-07: xác nhận đóng đúng.**
