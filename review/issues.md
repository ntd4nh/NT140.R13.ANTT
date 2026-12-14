# Danh sách lỗi (TV3)

Mức độ: **Chặn** (không dùng được kết quả) · **Trung bình** (kết quả dùng được nhưng tốn công sửa tay hoặc dễ hiểu sai) · **Thấp** (tài liệu, trình bày).
Trạng thái: `Mở` → người xây sửa → `Chờ kiểm lại` → TV3 kiểm lại → `Đóng`.

Thư mục tái hiện dùng chung: `review/tai_hien/`. Bản sao smoke test tạo như sau (chạy ở gốc repo, Git Bash):

```bash
mkdir -p /tmp/tv3/RUN-SMOKE
cp -r evidence/smoke_test/{cowrie.json,cowrie.log,tty,SHA256SUMS} /tmp/tv3/RUN-SMOKE/
```

| Mã | Mức | Người sửa | Sản phẩm | Tóm tắt | Trạng thái |
| --- | --- | --- | --- | --- | --- |
| ISS-01 | Trung bình | TV2 (+ TV4 cho nhật ký) | `analysis/process_run.py` | Kịch bản chỉ có một dòng nhật ký không khớp được phiên khi δ nhỏ | Đóng (TV3 kiểm lại 2026-12-14) |
| ISS-02 | Thấp | TV2 | `analysis/process_run.py` | Báo cáo chất lượng tính phiên chỉ dò cổng là "thiếu trường bắt buộc" | Đóng (TV3 kiểm lại 2026-12-14) |
| ISS-03 | Thấp | TV2 | `docs/04_hop_dong_du_lieu.md` | Trạng thái BG-05 trong hợp đồng lỗi thời | Đóng (TV3 kiểm lại 2026-12-14) |
| ISS-04 | Thấp | TV1 | `docs/02_so_do_lab.md`, `docs/01_quyet_dinh_pham_vi_cong_cu.md` | Còn chỗ trống và ghi chú "[cần xem trên máy thật]" đã có câu trả lời | Đóng (TV3 kiểm lại 2026-12-01) |
| ISS-05 | Trung bình | TV2 | `analysis/make_tables.py` | O3 đếm một lệnh không tồn tại thành hai lần | Đóng (kiểm tự động trên RUN-01, 2026-12-14) |
| ISS-06 | Trung bình | TV2 | `analysis/process_run.py` | Lệnh không tồn tại bị gán `command_supported=unknown` vì `input` của `command.failed` có dấu cách thừa | Đóng (kiểm tự động trên RUN-01, 2026-12-14) |
| ISS-07 | Thấp | TV2 | `analysis/make_tables.py` | O3 lấy gốc lệnh của lệnh ghép còn dính dấu `;` (`whoami;`) và đếm lệnh sau pipe vào lệnh đầu | Đóng (kiểm tự động trên RUN-01, 2026-12-14) |

---

## ISS-01 – Kịch bản một dòng nhật ký không khớp được phiên

- **Mức:** Trung bình. Lỗi an toàn (không gán sai kịch bản), nhưng sẽ đẩy nhiều phiên RUN-01 sang review tay.
- **Vị trí:** `analysis/process_run.py`, hàm `_attach_scenarios` (khoảng dòng 595–619).
- **Bước tái hiện:**
  ```bash
  python -m analysis.process_run --run-dir /tmp/tv3/RUN-SMOKE --data-origin lab \
    --out-processed /tmp/tv3/outL --logbook review/tai_hien/nhat_ky_smoke_tv3.csv --delta-seconds 0.5
  cut -d, -f1,3,4,6,7,9 /tmp/tv3/outL/sessions.csv
  ```
  `nhat_ky_smoke_tv3.csv` ghi đúng 6 thao tác và giờ trong bảng "Đã làm gì" của `evidence/smoke_test/README.md` (giờ đến giây, mỗi thao tác một dòng). δ = 0,5 s phù hợp với "lệch dưới 1 giây" trong README đó.
- **Mong đợi:** 6 phiên đăng nhập đều `matched` đúng kịch bản; 2 phiên chỉ dò cổng (`3f8ff8b71f88`, `0722a6a2bff3`) `unmatched` vì nhật ký không có dòng cho chúng.
- **Thực tế:** 2 phiên Telnet `e02625c405d3` (bắt đầu 14:47:49.819) và `d976c4e34a27` (14:48:13.604) bị `unmatched`. Với `--delta-seconds 1.0` thì cả 6 phiên khớp.
- **Nguyên nhân:** cửa sổ khớp là `[giờ dòng đầu − δ, giờ dòng cuối + δ]`. Kịch bản chỉ có một dòng thì cửa sổ rộng 2δ quanh một thời điểm. Giờ client ghi đến giây và kết nối luôn mở **sau** thời điểm ghi, nên phiên bắt đầu trễ hơn δ là trượt. δ là độ lệch đồng hồ, không bao gồm độ trễ thao tác.
- **Gợi ý (người xây quyết định):** thêm một khoảng dung sai thao tác riêng, ghi vào báo cáo chất lượng; hoặc thống nhất với TV4 là nhật ký H.2 phải có dòng bắt đầu và dòng kết thúc cho mỗi kịch bản. Sau khi sửa cần thêm test cho trường hợp này.

- **Kiểm lại (TV3, 2026-12-14, commit `3e415ad`):** δ=0,5 s không dung sai vẫn cho 2 phiên Telnet `unmatched` như cũ; thêm `--op-tolerance-seconds 1.0` thì 6/6 phiên đăng nhập `matched` đúng kịch bản, có cảnh báo cửa sổ một dòng. Thử dung sai 5 s: không gán nhầm, 2 phiên chuyển `ambiguous` kèm cảnh báo chồng lấn. Chi tiết: `review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md` mục 1. **Đóng.**

## ISS-02 – Phiên chỉ dò cổng bị tính là thiếu trường bắt buộc

- **Mức:** Thấp.
- **Bước tái hiện:**
  ```bash
  python -m analysis.process_run --run-dir /tmp/tv3/RUN-SMOKE --data-origin lab --out-processed /tmp/tv3/out1
  sed -n '/^4\./,/^5\./p' /tmp/tv3/out1/bao_cao_chat_luong.txt
  ```
- **Mong đợi:** người đọc báo cáo biết đây là hệ quả bình thường của thao tác dò cổng (KB-01), không phải mất dữ liệu.
- **Thực tế:** mục 4 ghi `cowrie.client.version.version: 1`. Đó là `json:3` của phiên `3f8ff8b71f88`: client mở cổng 2222 rồi đóng, không gửi chuỗi phiên bản; `cowrie.log` ghi `Bad protocol version identification: b''`. Hành vi đúng theo hợp đồng mục 7 (chuỗi rỗng là thiếu), nhưng báo cáo không phân biệt với trường hợp mất dữ liệu thật.
- **Gợi ý:** tách dòng riêng trong báo cáo, ví dụ "client.version rỗng ở phiên không bắt tay SSH (n_events ≤ 3, không có kex)", hoặc ghi chú trong hợp đồng mục 7.

- **Kiểm lại (TV3, 2026-12-14, commit `3e415ad`):** mục 4 báo cáo chất lượng ghi "Mất dữ liệu thật: Không có" và tách riêng "Phiên chỉ dò cổng: 2 (`0722a6a2bff3`, `3f8ff8b71f88`)". Chi tiết: `review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md` mục 1. **Đóng.**

## ISS-03 – Trạng thái BG-05 trong hợp đồng lỗi thời

- **Mức:** Thấp.
- **Bước tái hiện:** mở `docs/04_hop_dong_du_lieu.md`, dòng 3 và mục 11.
- **Mong đợi:** khớp `BAN_GIAO.md` (BG-05 `Đã gửi`, TV3 đã review: `review/review_TV2_WP-05_WP-07.md`).
- **Thực tế:** dòng 3 ghi "BG-05 chưa gửi"; mục 11 ghi trạng thái "Chưa – chờ TV3 review" và điều kiện "TV3 đã review", trong khi bảng A của `BAN_GIAO.md` đã tách review khỏi điều kiện bàn giao.

- **Kiểm lại (TV3, 2026-12-14, commit `3e415ad`):** dòng 3 và mục 11 của hợp đồng đã ghi BG-05 "Đã gửi", điều kiện khớp Bảng A của `BAN_GIAO.md`. Chi tiết: `review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md` mục 1. **Đóng.**

## ISS-04 – Tài liệu lab còn chỗ trống đã có câu trả lời

- **Mức:** Thấp.
- **Thực tế và mong đợi:**
  - `docs/02_so_do_lab.md` mục 1 còn `VMware Workstation <phiên bản>`; mục 8 đã ghi 25H2.
  - `docs/01_quyet_dinh_pham_vi_cong_cu.md` mục 3.5 còn hai ghi chú "[cần xem trên máy thật]". Cả hai đã có câu trả lời: chỉ `[output_jsonlog]` được bật trong `cowrie.cfg` (các mục `enabled = true` duy nhất là `[ssh]`, `[telnet]`, `[output_jsonlog]`), và `[ssh] forwarding = false` (`cowrie.cfg:813`).
- **Kiểm lại (TV3, 2026-12-01, commit sửa `512bdb8`):** `docs/02_so_do_lab.md` mục 1 đã ghi `VMware Workstation 25H2`; `docs/01_quyet_dinh_pham_vi_cong_cu.md` mục 3.5 đã thay hai ghi chú bằng kết quả kiểm (chỉ `[ssh]`, `[telnet]`, `[output_jsonlog]` bật; `forwarding = false` ở `cowrie.cfg:813`). Ghi chú "cần xem trên máy thật" còn lại ở mục 3.2 (tên file log sau xoay vòng) là phần chưa xác minh `[XM]` của hợp đồng dữ liệu, không thuộc lỗi này. **Đóng.**

## ISS-05 – O3 đếm một lệnh không tồn tại thành hai lần

- **Mức:** Trung bình. Không lộ trên smoke test, nhưng sẽ làm sai bảng O3 của RUN-01 vì KB có lệnh `nt140_cmd_khong_ton_tai` (`docs/03_kich_ban_thu_nghiem.md` dòng 170).
- **Vị trí:** `analysis/make_tables.py`, hàm `_o3_command_rows` (khoảng dòng 222–231): đếm cả `cowrie.command.input` và `cowrie.command.failed`.
- **Bước tái hiện:**
  ```bash
  python -I - "$PWD" <<'PY'
  import sys; sys.path.insert(0, sys.argv[1])
  from analysis.make_tables import _o3_command_rows
  rows = [{"event_type": "cowrie.command.input", "command": "nt140_cmd_khong_ton_tai"},
          {"event_type": "cowrie.command.failed", "command": "nt140_cmd_khong_ton_tai"}]
  print(_o3_command_rows(rows))
  PY
  ```
- **Mong đợi:** `command_count` = 1. Theo hợp đồng (`docs/04_hop_dong_du_lieu.md` mục 10 câu h), `command.failed` đi ngay sau `command.input` cùng phiên, cùng `input`, nên đó là **một** lệnh. `sessions.csv` cũng chỉ đếm `command.input` vào `n_commands` (`analysis/process_run.py` khoảng dòng 818).
- **Thực tế:** `command_count` = 2. Tổng O3 lệnh sẽ lệch với tổng `n_commands` của O1.
- **Gợi ý (người xây quyết định):** chỉ đếm `cowrie.command.input`; nếu cần, thêm cột số lệnh `unsupported` dựa trên `command_supported`. Thêm test có cặp `input` + `failed`.
- **Ảnh hưởng tới RUN-01 (TV1, 2026-12-14):** `results/RUN-01/O3_commands.csv` cộng ra **28** lệnh, `O1_sessions` cộng ra **27**; `nt140_cmd_khong_ton_tai` có `command_count` = 2. Sau khi sửa, chạy lại `python -m analysis.make_tables --run-dir data/processed/RUN-01 --scenario KB-03 --out-results results/RUN-01` (không cần lab).
- **Xác nhận trên log Cowrie thật (TV3, 2026-12-14):** phiên chuẩn bị trên lab Docker (`evidence/chuan_bi_docker_2026-12-14/`) cho tổng O3 lệnh = 27, tổng `n_commands` của O1 = 26; `nt140_cmd_khong_ton_tai` có `command_count` = 2.

- **Sửa (TV3 sửa thay TV2, 2026-12-14):** `_o3_command_rows` chỉ đếm `cowrie.command.input`. Test mới `test_o3_counts_each_command_once_and_matches_o1` (báo lỗi trên mã cũ, đạt trên mã mới). Trên log phiên chuẩn bị Docker: tổng O3 = 26 = tổng `n_commands`. **Vì TV3 là người sửa, TV2 kiểm lại** rồi mới đóng.
- **Đóng theo quy trình mới (2026-12-14):** nhóm bỏ bước review (`BAN_GIAO.md` đầu file), thay bằng kiểm tự động có minh chứng. Đã gộp sửa vào nhánh từ `main` (`29c0297`); pytest 32 passed. Chạy lại `process_run` (cùng tham số, `--logbook experiments/nhat_ky_thu_nghiem.csv`) và `make_tables --scenario KB-03` trên `data/raw/RUN-01`: tổng O3 = **27** = tổng `n_commands` của O1 = số `cowrie.command.input` đếm thẳng trong `cowrie.json`; `nt140_cmd_khong_ton_tai` có `command_count` = 1. `sessions.csv` không đổi. **Đóng.**

## ISS-06 – Lệnh không tồn tại bị gán `command_supported=unknown`

- **Mức:** Trung bình. Cột `command_supported` sai cho mọi lệnh không được hỗ trợ, ảnh hưởng bảng điểm lộ O7 và mọi phép đếm lệnh `unsupported`.
- **Vị trí:** `analysis/process_run.py`, khoảng dòng 400–403 (gom `command_failures` theo `(session_id, input)`) và 468–473 (tra cứu bằng `(session_id, command)`), so khớp chuỗi chính xác.
- **Bước tái hiện:** dùng log thật `evidence/chuan_bi_docker_2026-12-14/` (chép ra thư mục tạm tên `CHUAN-BI-DOCKER-01`, thêm `run_note.txt` có `clock_offset_s=0`, tạo `SHA256SUMS` với tiền tố `./`), rồi:
  ```bash
  python -m analysis.process_run --run-dir <tmp>/CHUAN-BI-DOCKER-01 --data-origin lab --out-processed <tmp>/proc
  grep nt140_cmd <tmp>/proc/events.csv
  ```
- **Mong đợi:** dòng `cowrie.command.input` của `nt140_cmd_khong_ton_tai` có `command_supported = unsupported`, theo hợp đồng mục 5 ("gán `unsupported` khi có `cowrie.command.failed` cùng `session_id` và cùng `input`").
- **Thực tế:** `unknown`. Cowrie 3.1.6 ghi `input` của `command.failed` là `'nt140_cmd_khong_ton_tai '`, có dấu cách thừa ở cuối (`cowrie.json:41`), còn `command.input` là `'nt140_cmd_khong_ton_tai'` (`cowrie.json:40`). Hợp đồng mục 10 câu h ghi "cùng `input`" theo quan sát cũ của TV1; quan sát này chưa thấy được dấu cách.
- **Gợi ý (người xây quyết định):** so sánh sau khi bỏ khoảng trắng hai đầu; cập nhật câu h của hợp đồng; thêm test có dấu cách thừa. `experiments/scripts/doi_chieu.py` đã sửa theo cách này.
- **Ảnh hưởng tới RUN-01 (TV1, 2026-12-14):** `data/processed/RUN-01/events.csv` dòng `command.input` của `nt140_cmd_khong_ton_tai` (`cowrie.json:69`) có `command_supported = unknown`; `command.failed` (`cowrie.json:70`) có input `'nt140_cmd_khong_ton_tai '`. Sau khi sửa, chạy lại `process_run` rồi `make_tables` trên `data/raw/RUN-01` (không cần lab).

- **Sửa (TV3 sửa thay TV2, 2026-12-14):** so khớp `(session_id, input)` sau khi `strip()` ở cả hai phía; giá trị `command` ghi ra giữ nguyên. Cập nhật hợp đồng mục 5 và câu h mục 10. Test mới `test_command_failed_with_trailing_space_marks_input_unsupported` (báo lỗi trên mã cũ, đạt trên mã mới). Trên log phiên chuẩn bị Docker: `nt140_cmd_khong_ton_tai` có `command_supported = unsupported`; `sessions.csv` không đổi. **TV2 kiểm lại** rồi mới đóng.
- **Đóng theo quy trình mới (2026-12-14):** chạy lại trên `data/raw/RUN-01`: trong `data/processed/RUN-01/events.csv` chỉ đổi đúng một ô, `command_supported` của `cowrie.json:69` từ `unknown` sang `unsupported` (26 lệnh còn lại vẫn `unknown` vì không có `command.failed`). `sessions.csv` và nội dung `bao_cao_chat_luong.txt` không đổi. **Đóng.**

## ISS-07 – O3 lấy gốc lệnh sai với lệnh ghép

- **Mức:** Thấp. Tổng O3 vẫn đúng (27 = O1), chỉ phân bố theo gốc lệnh bị lệch, dễ hiểu sai khi đọc bảng.
- **Vị trí:** `analysis/make_tables.py`, `_command_root` (gọi từ `_o3_command_rows`): lấy từ đầu tiên của cả chuỗi `input`.
- **Bước tái hiện:** `python -m analysis.make_tables --run-dir data/processed/RUN-01 --scenario KB-03 --out-results <tmp>`, rồi xem `O3_commands.csv`.
- **Mong đợi:** lệnh `whoami; uname -a; hostname; id` (KB-07, `cowrie.json:50`) có gốc `whoami`, không còn dấu `;`. Nhóm quyết định đếm một dòng `command.input` là một lệnh (giữ tổng = O1) hay tách lệnh con; nếu giữ một, gốc lệnh vẫn phải bỏ dấu phân cách. Lệnh `echo '…' | crontab -` (`cowrie.json:84`) đang tính vào `echo`; nên có ghi chú hoặc cột riêng cho lệnh có pipe.
- **Thực tế:** `O3_commands.csv` có dòng `whoami;,1`; `echo,2` gồm cả lệnh cài cron.
- **Gợi ý (người xây quyết định):** cắt gốc lệnh tại `;`, `&&`, `||`, `|` trước khi lấy từ đầu tiên; thêm test. Bộ phân loại `experiments/scripts/phan_loai_hanh_vi.py` (TV4) đã tách lệnh con theo cách này.
- **Phát hiện:** TV4 khi viết nhận xét RUN-01; TV3 ghi vào danh sách khi rà soát BG-13 (2026-12-14). Đã nêu ở mục 9 báo cáo cuối kỳ.
- **Sửa và đóng theo quy trình mới (TV2, 2026-12-14):** `_command_root` cắt tại `;`, `&&`, `||`, `|` trước khi lấy từ đầu tiên; `_o3_command_rows` giữ đơn vị 1 dòng `command.input` = 1 lệnh và thêm cột `compound_count` đếm các dòng có dấu ghép/pipe. Thêm test `test_o3_command_root_strips_compound_separators_and_counts_compound` (`pytest`: 33 passed). Chạy lại `python -m analysis.make_tables --run-dir data/processed/RUN-01 --scenario KB-03 --out-results results/RUN-01`: chỉ đổi `O3_commands.csv`/`.md`; `whoami;` không còn, gộp thành `whoami` (`command_count=3`, `compound_count=1`), `echo` ghi `command_count=2`, `compound_count=1`; tổng O3 = **27** = tổng `n_commands` của O1; `review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` đạt 35/35 khớp (0 lệch). **Đóng.**

