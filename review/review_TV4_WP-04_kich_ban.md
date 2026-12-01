# Review kịch bản thử nghiệm của TV4 (WP-04)

**Người review:** TV3 · **Ngày:** 2026-12-01 · **Commit được review:** `490fb4f`
**Sản phẩm:** `docs/03_kich_ban_thu_nghiem.md`, `experiments/quy_uoc_nhat_ky.md`, `experiments/mau_nhat_ky.csv`, `experiments/scripts/` (`kb_vma.py`, `kb_host.py`)
**Kết luận:** **Đạt cho KB-01 → KB-05, có 4 lưu ý; chưa đủ phạm vi cho RUN-01.** Không có lỗi trong nội dung hiện có làm sai dữ liệu. Nhưng RUN-01 còn chờ hai việc: TV4 bổ sung KB-06 → KB-09 theo yêu cầu ngày 22/11 (`docs/yeu_cau/2026-11-22_TV1-TV4_mo-rong-kich-ban.md`), và BG-04.

Phạm vi: TV3 kiểm trên tài liệu và mã nguồn. **Chưa** chạy script trên lab (lab chỉ có trên máy TV1); hành vi thật của Cowrie với từng script chỉ xác nhận được ở phiên chuẩn bị.

## 1. Đối chiếu với tiêu chí WP-04 (kế hoạch E.4)

| Tiêu chí | Kết quả | Căn cứ |
| --- | --- | --- |
| Mỗi bước có sự kiện mong đợi và cách kiểm tra | ✅ | Bảng bước của KB-01, 02, 03, 05 có cột "Sự kiện mong đợi" và "Kiểm bằng"; KB-04 có mục đối chiếu riêng |
| Sự kiện mong đợi có căn cứ | ✅ | Sự kiện đã thấy được trích `json:<dòng>`; `command.failed` và `file_download*` ghi `[XM]` đúng như hợp đồng dữ liệu |
| Không có thao tác nhắm vào máy ngoài lab | ✅ | Mọi IP trong `experiments/scripts/*.py` là `192.168.239.20` (honeypot), `.10` (VM-A, cổng quản trị cho đo giờ), `.1` (host). Kết nối tấn công chỉ tới `.20` cổng 2222/2223. KB-04 có bước kiểm lại cách ly sau khi mở luật ufw |
| Chỉ dùng tài khoản giả (BG-01) | ✅ | Bảng 0.2: mọi mật khẩu dạng `LabWrong-xx`, `TelnetWrong-xx`, `LabOnly-2026`, ghi rõ là mật khẩu giả; `userdb.txt` giữ một dòng. Mật khẩu trong script khớp bảng 0.2 |
| Tổng mong đợi của một RUN | ✅ | TV3 tự cộng từ bảng bước: 6 phiên (KB-01 ×2, KB-02 ×2, KB-03, KB-05); 7 `login.failed` (5 + 2), 3 `login.success`; 15 `command.input` (1 + 11 + 3). Khớp mục 0.4 |
| Bước trong script khớp bảng bước | ✅ | `step_no` trong `kb_vma.py` (KB-01: 0–3, KB-02: 0–11, KB-03: 0–14) và `kb_host.py` (KB-05: 0–11) đúng số bước trong `docs/03`. Danh sách 11 lệnh KB-03 giống nhau ở bản honeypot và bản đối chứng trên VM-A |
| Giờ nhật ký ghi đúng lúc gửi | ✅ | Script lấy `gio_utc()` **trước** khi gửi thao tác, ghi bằng module `csv` |
| Script đọc được | ✅ | `python -I -m py_compile` cả 5 script trên máy TV3: không lỗi |

## 2. Quy ước nhật ký và ISS-01

Quy ước dòng `BAT_DAU` (ghi trước khi mở kết nối) và `KET_THUC` (ghi sau khi phiên đóng) xử lý được trường hợp mà ISS-01 nêu. Bộ xử lý dựng cửa sổ `[dòng sớm nhất − |δ|, dòng muộn nhất + |δ|]` cho mỗi `(scenario_id, ip_nguon, cổng)`. Khi hai dòng mốc bao quanh phiên trên cùng đồng hồ máy nguồn, phiên luôn giao cửa sổ, trừ khi đồng hồ lệch hơn `|δ|`. Khoảng nghỉ `max(10 s, 2×|δ| + 2 s)` giữa hai kịch bản cùng nguồn, cùng cổng tránh `ambiguous`.

ISS-01 vẫn để **Mở**: quy ước này chưa được TV2 đồng ý (TV4 đã ghi rõ ở mục 7 của quy ước), và còn ca "một δ chung cho hai nguồn". Đề nghị TV2 xác nhận quy ước rồi mới đóng.

## 3. Lưu ý

| # | Mức | Vị trí | Vấn đề | Đề nghị |
| --- | --- | --- | --- | --- |
| K1 | Trung bình | `docs/03` mục 0.5, `experiments/scripts/README.md` bước 1 | Tiền điều kiện chỉ yêu cầu phép kiểm cách ly của TV4. Theo `BAN_GIAO.md`, BG-04 (biên bản độc lập của TV3, đã được TV1 kiểm lại) mới mở khóa WP-06 | Thêm điều kiện "BG-04 ở trạng thái Đã gửi" trước khi chạy RUN thật; phép kiểm của TV4 vẫn giữ làm bước kiểm trước mỗi lượt |
| K2 | Thấp | `kb_vma.py:42`, `kb_host.py:44` | `nguoi_thuc_hien` cố định là `TV4 (AI hỗ trợ)`, trong khi yêu cầu ngày 22/11 ghi TV1 sẽ chạy phiên chuẩn bị và RUN-01. Nhật ký sẽ ghi sai người thực hiện | Thêm tùy chọn `--nguoi`, hoặc ghi rõ ai chạy trong `run_note.txt` và `README.md` của transcript |
| K3 | Thấp | `kb_host.py:237–288` (KB-01 từ Host) | Askpass `sleep 600` và dừng ssh bằng `taskkill /T`: nếu `sleep` của Git for Windows không nằm trong cây tiến trình của ssh thì còn tiến trình treo 10 phút. Không ảnh hưởng dữ liệu | Ở phiên chuẩn bị, kiểm danh sách tiến trình sau KB-01 Host; nếu còn `sleep` thì dừng tay và ghi lại |
| K4 | Thấp | `docs/03` mục 0.2 | Bảng tài khoản đủ điều kiện của BG-01, nhưng BG-01 vẫn "Chưa" trong `BAN_GIAO.md`. Khi thêm KB-06 (rải mật khẩu nhiều username) và KB-09 (tài khoản "mặc định" IoT), cần ghi username nào phải bị từ chối, username nào được nhận; nếu cần thêm dòng `userdb` thì báo TV1 trước | TV4 gửi BG-01 sau khi chốt bảng 0.2 bản mở rộng |

Ghi nhận thêm (không phải lỗi): các điểm cần xác nhận ở phiên chuẩn bị đã được ghi `[XM]` đầy đủ (số lần thử Telnet trong một kết nối, `UserKnownHostsFile=/dev/null` trên OpenSSH của Windows, ký tự Enter Telnet `--eol`, dấu nhắc thật của Cowrie). Bước `ssh -V` ở KB-03 và `ssh -v` ở KB-01 cho bằng chứng phiên của điểm lộ L3 (`docs/00_nguyen_ly_deception_telemetry.md`).

## 4. Việc tiếp theo

- TV4: bổ sung KB-06 → KB-09, cập nhật tổng mong đợi ở mục 0.4, xử lý K1–K4; xong thì báo TV3 review phần mở rộng.
- TV2: xác nhận quy ước nhật ký (`experiments/quy_uoc_nhat_ky.md`) để quyết định ISS-01.
- TV3: review phần KB mở rộng và script mới; làm BG-04.
