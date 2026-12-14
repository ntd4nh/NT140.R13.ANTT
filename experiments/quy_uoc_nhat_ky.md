# Quy ước ghi nhật ký thử nghiệm H.2 (WP-04)

**Người viết:** TV4 (có AI hỗ trợ) · **Ngày:** 2026-11-11 · **Cập nhật:** 2026-12-14
**Trạng thái:** bản đề xuất. TV2 đã đối chiếu với mã (`docs/yeu_cau/2026-12-03_TV2-TV4_xac-nhan-quy-uoc-nhat-ky.md`) và kết luận quy ước tương thích, có 5 điểm cần sửa. Bản cập nhật ngày 2026-12-14 sửa đủ 5 điểm đó và bổ sung KB-06 → KB-09. Phần cập nhật do **TV3 soạn thay TV4** (TV4 đồng ý), **chờ TV4 duyệt**.

Áp dụng cho `experiments/nhat_ky_thu_nghiem.csv`. Mẫu trống: `experiments/mau_nhat_ky.csv`. Kịch bản: `docs/03_kich_ban_thu_nghiem.md`.

Các quy tắc dưới đây dựa trên mã bộ xử lý của TV2, `analysis/process_run.py` tại commit `3e415ad` (viết tắt `pr:<dòng>`, số dòng lấy theo bảng đối chiếu của TV2). Mã đổi thì phải đọc lại quy ước này.

## 1. Cột

Ghi đủ 11 cột theo thứ tự dưới đây, không thêm khoảng trắng:

```csv
run_id,scenario_id,step_no,time_utc_client,may_nguon,ip_nguon,dich_vu_cong,thao_tac,ket_qua_phia_client,nguoi_thuc_hien,ghi_chu
```

**Mã kiểm gì và nhóm tự quy định gì:**

- **Mã kiểm:** thiếu tên cột thì bộ xử lý dừng với lỗi "Nhật ký thiếu cột H.2" (`pr:106-124`, `pr:548-570`).
- **Mã không kiểm:** thứ tự cột, cột thừa và giá trị `step_no`.
- **Nhóm tự quy định:** thứ tự cột cố định và cách đánh `step_no` ở mục này là quy ước để người và `experiments/scripts/doi_chieu.py` đọc dễ, không phải điều kiện của bộ xử lý. Muốn mã bắt buộc những điều này thì phải thống nhất sửa hợp đồng dữ liệu và mã trong một việc riêng.

| Cột | Cách ghi | Ví dụ |
| --- | --- | --- |
| `run_id` | Trùng **đúng** tên thư mục `data/raw/RUN-xx`. Dòng có `run_id` khác bị bỏ qua (`pr:548-570`) | `RUN-01` |
| `scenario_id` | `KB-01` → `KB-09` theo `docs/03_kich_ban_thu_nghiem.md`. Mã không giới hạn danh sách mã (`pr:579-590`). Lượt lặp KB-01 từ Host vẫn ghi `KB-01` | `KB-06` |
| `step_no` | Số nguyên: `0` là dòng bắt đầu; `1..n` theo bảng bước trong `docs/03`; dòng kết thúc là số cuối của bảng | `0` |
| `time_utc_client` | ISO 8601 UTC có `Z`, tới mili giây, lấy bằng đồng hồ máy nguồn **ngay lúc gửi**. Mã nhận cả `Z` và `+00:00` | `2026-11-11T08:15:02.123Z` |
| `may_nguon` | `VM-A` hoặc `Host` | `VM-A` |
| `ip_nguon` | IP nguồn trong lab | `192.168.239.10` |
| `dich_vu_cong` | `ssh/2222` hoặc `telnet/2223`. Bộ xử lý lấy số cổng ở cuối chuỗi (`pr:543-546`) | `ssh/2222` |
| `thao_tac` | Một nhãn ở bảng dưới, sau dấu `:` là chi tiết (lệnh, mật khẩu giả đã gửi) | `GUI_MAT_KHAU: LabWrong-01` |
| `ket_qua_phia_client` | Điều client thấy, chép ngắn từ transcript | `Permission denied, please try again.` |
| `nguoi_thuc_hien` | `TV4 (AI hỗ trợ)` | `TV4 (AI hỗ trợ)` |
| `ghi_chu` | Tùy chọn; ghi "mật khẩu giả của lab" ở dòng có mật khẩu, "dữ liệu giả của lab" ở dòng có khóa SSH hay dòng cron giả (KB-08) | |

**Nhãn `thao_tac`** (để bảng đối chiếu đọc được bằng `experiments/scripts/doi_chieu.py`):

| Nhãn | Dùng khi | Ví dụ |
| --- | --- | --- |
| `BAT_DAU` | Dòng bắt đầu một kịch bản từ một nguồn | `BAT_DAU` |
| `MO_KET_NOI` | Mở kết nối TCP (chạy `ssh`, mở socket Telnet) | `MO_KET_NOI: ssh -v -p 2222 … labuser@192.168.239.20` |
| `GUI_USERNAME` | Gửi username ở `login:` (Telnet) | `GUI_USERNAME: labuser` |
| `GUI_MAT_KHAU` | Gửi một mật khẩu (giả) | `GUI_MAT_KHAU: LabWrong-01` |
| `GO_LENH` | Gõ một lệnh trong shell, hoặc lệnh gửi kèm của KB-07 (mục 3) | `GO_LENH: uname -a` |
| `HUY_DAU_NHAC` | Hủy ở dấu nhắc mật khẩu, không gửi gì (KB-01) | `HUY_DAU_NHAC: Ctrl+C` |
| `CLIENT_TU_NGAT` | Client tự thoát (KB-02 sau 3 lần sai, KB-06 sau 1 lần sai, KB-07 khi lệnh gửi kèm chạy xong) | `CLIENT_TU_NGAT: sau 3 lần sai` |
| `KET_THUC` | Dòng kết thúc, sau khi phiên đã đóng | `KET_THUC` |

## 2. Định dạng thời gian

- Bộ xử lý đọc giờ thành UTC bằng pandas (`pr:306-317`). Giờ **không đọc được** thì dòng đó bị **bỏ qua mà không báo** (`pr:564-566`). Vì vậy script tự ghi giờ bằng `datetime.now(timezone.utc)`, không gõ tay.
- Không đổi giờ hệ thống của máy nào.

## 3. Dòng bắt đầu, dòng thao tác, dòng kết thúc

Mỗi lần chạy **một kịch bản từ một nguồn**:

1. Một dòng **bắt đầu** (`step_no=0`, `thao_tac=BAT_DAU`), ghi **trước** khi mở kết nối.
2. Một dòng cho **mỗi thao tác** (mở kết nối, mỗi lần gửi mật khẩu, mỗi lệnh, hủy), ghi **ngay lúc gửi**.
3. Một dòng **kết thúc** (`thao_tac=KET_THUC`), ghi **sau** khi phiên đã đóng (client đã thoát).

KB-02 (2 kết nối) và KB-06 (4 kết nối) chỉ có **một** cặp bắt đầu/kết thúc bao mọi kết nối của kịch bản. Một kịch bản được phép có nhiều phiên.

KB-07 gửi lệnh kèm theo lệnh `ssh`, nên client tự gửi lệnh ngay sau khi xác thực xong. Script không thấy được thời điểm đó, nên dòng `GO_LENH` lấy giờ của dòng `GUI_MAT_KHAU` và ghi rõ điều này ở `ghi_chu`.

Lý do cần dòng bắt đầu và kết thúc: bộ xử lý gom mọi dòng hợp lệ theo `(scenario_id, ip_nguon, cổng)` và dựng **một cửa sổ** `[giờ sớm nhất − |δ|, giờ muộn nhất + |δ| + op_tolerance]`. Phiên nào có khoảng `[start, end]` **giao** cửa sổ (kể cả chạm biên) thì được gán vào kịch bản đó (`pr:573-610`, `pr:695-704`). Dòng bắt đầu và kết thúc làm cửa sổ bao trọn thời gian chạy kịch bản trên đồng hồ của máy nguồn. Cửa sổ chỉ bao trọn phiên trên đồng hồ Cowrie khi lệch giờ thực tế của **nguồn đó** so với VM-H không vượt `|δ|` (mục 5). Một δ chung cho cả RUN không bảo đảm điều này cho nguồn lệch nhiều hơn.

**Nhãn và mã:** mã có đọc `BAT_DAU`/`KET_THUC`, nhưng chỉ để ghi cờ và cảnh báo trong báo cáo chất lượng (ví dụ cửa sổ chỉ có một dòng, thiếu nhãn). Nhãn **không** tham gia tính giờ hay quyết định khớp (`pr:588-610`, `pr:1035-1067`).

**Trạng thái gắn kịch bản:**

| Trạng thái | Khi nào |
| --- | --- |
| `matched` | Phiên giao đúng một cửa sổ |
| `unmatched` | Phiên không giao cửa sổ nào. Không truyền `--logbook` thì mọi phiên đều ở trạng thái này |
| `ambiguous` | Phiên giao cửa sổ của từ hai kịch bản; mã không tự chọn. Mã cũng dò và cảnh báo khi cửa sổ của hai `scenario_id` khác nhau cùng IP, cùng cổng chồng lấn nhau (`pr:612-642`, `pr:695-714`) |
| `needs_review` | Có nhật ký nhưng `run_note.txt` thiếu `clock_offset_s` (`pr:645-667`) |

## 4. Khoảng nghỉ giữa hai kịch bản

Bộ xử lý **không** dịch đồng hồ theo dấu của offset. Nó dùng trị tuyệt đối `|δ|` làm dung sai ở cả hai đầu cửa sổ, và cộng thêm `op_tolerance` (`--op-tolerance-seconds`, mặc định `0`) vào **cuối** cửa sổ (`pr:1095-1110`). Muốn hai cửa sổ cùng nguồn, cùng cổng không chạm nhau thì phải nghỉ đủ lâu giữa dòng `KET_THUC` của kịch bản trước và dòng `BAT_DAU` của kịch bản sau:

```text
nghỉ ≥ max(10 s, 2×|δ| + op_tolerance + 2 s)
```

Khi `op_tolerance = 0`, công thức này trùng công thức cũ `max(10 s, 2×|δ| + 2 s)`. TV2 đã chỉ ra công thức cũ chỉ đủ khi dung sai dưới 2 giây (bản đối chiếu, mục "Kiểm chứng đã chạy"). Vì vậy ghi giá trị `--op-tolerance-seconds` định dùng vào `experiments/<RUN>/do_lech_gio.md` **trước** khi chạy, rồi tính khoảng nghỉ theo đúng giá trị đó.

Cặp cần chú ý trong một RUN mở rộng (docs/03 mục 0.4): KB-01 → KB-02 → KB-06 → KB-07 → KB-03 → KB-08 đều cùng VM-A, cùng `ssh/2222`; giữ khoảng nghỉ cho **mọi** cặp liền nhau. KB-09 (`telnet/2223` từ VM-A), KB-05 (`telnet/2223` từ Host) và KB-01 lặp từ Host (`.1`, `ssh/2222`) khác bộ khóa với nhau và với VM-A, nhưng vẫn giữ khoảng nghỉ cho dễ đọc. Các KB cùng nguồn/cổng nhưng **khác `scenario_id`** có cửa sổ riêng (mục 7), không bị gộp — vẫn không chạy lại cùng một `scenario_id` hai lần trong một RUN.

## 5. Độ lệch giờ (`clock_offset_s`)

- `run_note.txt` ghi `clock_offset_s` = δ(VM-A − VM-H), đơn vị giây, có dấu (`docs/04_hop_dong_du_lieu.md` mục 2). Bộ xử lý tìm `clock_offset_s` hoặc `clock_offset` bằng regex **không xét ranh giới từ** (`pr:531-541`), nên không thêm khóa nào khác chứa chữ `clock_offset`.
- Bộ xử lý dùng **một** δ cho cả RUN, và có thể ghi đè bằng `--delta-seconds` (`pr:1117-1126`). Lệch của Host so với VM-H ghi riêng trong `experiments/<RUN>/do_lech_gio.md`.
- Nếu Host lệch VM-H nhiều hơn `|δ|`, có thể chạy thêm một lần **kiểm độ nhạy** với `--delta-seconds <max |lệch| của hai nguồn>` ra thư mục khác. Ghi rõ đó là bản phụ.
- KB-01 nên chờ khoảng 1–2 s ở dấu nhắc mật khẩu trước khi hủy, để phiên không quá ngắn. Phiên càng dài thì càng dễ giao cửa sổ khi đồng hồ hai máy lệch nhau.

## 6. Ghi file

- Ghi bằng module `csv` của Python (quote đúng ô có dấu phẩy), UTF-8, không BOM. Bộ xử lý đọc `utf-8-sig` nên có BOM cũng không sao.
- `experiments/nhat_ky_thu_nghiem.csv` đã có thì **thêm dòng**, không ghi đè. Không sửa dòng đã ghi để khớp kịch bản; ghi sai thì thêm dòng mới và giải thích ở `ghi_chu`.
- Không ghi vào nhật ký H.2: bước đối chứng KB-03 trên VM-A thật, phiên chuẩn bị, lệnh quản trị.

## 7. Giới hạn đã biết

ISS-01 đã đóng (`review/issues.md`, TV3 kiểm lại 2026-12-14): `--op-tolerance-seconds` cho phép khớp kịch bản một dòng mà không nới δ. Các giới hạn còn lại:

- **Một δ chung cho hai nguồn:** nếu Host lệch VM-H nhiều hơn `|δ|` và phiên rất ngắn, phiên có thể không giao cửa sổ.
- **Lặp kịch bản trong một RUN:** cùng `(scenario_id, ip_nguon, cổng)` chạy hai lần trong một RUN sẽ gộp thành một cửa sổ, vì khóa gom không có `step_no` hay số lần chạy (`pr:579-610`). Vì vậy không chạy lại kịch bản trong cùng RUN.
- **Nghỉ không đủ:** khoảng nghỉ ngắn hơn mục 4 giữa hai kịch bản cùng nguồn, cùng cổng sẽ cho `ambiguous`. Báo cáo chất lượng có cảnh báo chồng lấn giúp phát hiện trường hợp này.
