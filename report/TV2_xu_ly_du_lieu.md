# Phần báo cáo tiến độ của TV2 – Xử lý dữ liệu (BG-12)

**Người viết:** TV2 · **Ngày:** 2026-12-03 · **Dùng cho:** TV4 ghép báo cáo tiến độ WP-10

Mọi khẳng định "đã làm" dưới đây có minh chứng. Smoke test là log Cowrie thật nhưng không phải lượt RUN theo kịch bản (`evidence/smoke_test/README.md`); fixture minh họa không dùng làm kết quả (`analysis/tests/fixtures/`).

## 1. Dòng cho bảng tiến độ B.3

| Hạng mục | Việc thực tế đã thực hiện | Kết quả/sản phẩm hiện có | Mức độ hoàn thành | Minh chứng | Thành viên | Phần còn thiếu/vướng mắc |
| --- | --- | --- | --- | --- | --- | --- |
| 6. Xử lý/phân tích | Chốt hợp đồng dữ liệu; viết bộ xử lý kiểm SHA-256, chuẩn hóa và nhóm sự kiện theo phiên; TV3 chạy lại và đếm độc lập, TV4 lặp phép đối chiếu | Bảng chuẩn hóa sinh từ log Cowrie smoke test thật, không phải log RUN; phép đếm độc lập khớp | Smoke test: đã kiểm chứng. RUN theo kịch bản: **dự kiến** | `docs/04_hop_dong_du_lieu.md`; `analysis/`; `review/review_TV2_WP-05_WP-07.md`; `review/review_TV4_doi_chieu_smoke.md` | TV2; review TV3, TV4 | Chưa có RUN-01; ISS-01→03 đã sửa, chờ TV3 kiểm lại |
| 7. Thống kê/báo cáo – phần TV2 | Viết generator O1, O4, O6 và các bảng hỗ trợ O2/O3; kiểm thử trên fixture và bản sao smoke test | Generator đã có; **chưa có bảng thật từ RUN** trong `results/` | Chưa có kết quả RUN | `analysis/make_tables.py`; `analysis/tests/test_make_tables.py`; `analysis/README.md` | TV2 | Chờ RUN-01 và điều kiện bàn giao BG-06 |

## 2. Dòng cho bảng đóng góp B.5

| Thành viên | Việc đã làm | Sản phẩm/minh chứng |
| --- | --- | --- |
| TV2 | Chốt hợp đồng dữ liệu; xây bộ xử lý Cowrie, generator bảng và kiểm thử; sửa các lỗi tích hợp được TV3 ghi nhận; viết phần báo cáo tiến độ | `docs/04_hop_dong_du_lieu.md`; `analysis/`; `analysis/tests/`; `docs/bao_cao_cong_viec/`; `review/review_TV2_WP-05_WP-07.md`; `report/TV2_xu_ly_du_lieu.md` |

## 3. Nội dung cho các phần slide thuộc TV2

### Phần 2 – Nhóm đã làm được tới đâu (dòng TV2)

- Có hợp đồng dữ liệu và một lệnh xử lý log Cowrie: kiểm hash trước khi đọc, chuẩn hóa thời gian, nhóm sự kiện thành phiên và báo chất lượng. TV3 review đạt trên smoke test; TV4 đếm độc lập và xác nhận khớp. Minh chứng: `docs/04_hop_dong_du_lieu.md`, `analysis/`, `review/review_TV2_WP-05_WP-07.md`, `review/review_TV4_doi_chieu_smoke.md`.
- ISS-01, ISS-02, ISS-03 đã sửa và chuyển sang **Chờ kiểm lại**; chưa được ghi là đã đóng. Minh chứng: `review/issues.md`, commit `1b36a27`.
- Chưa có kết quả phân tích từ RUN-01; không gọi phần xử lý là đã đạt trên log RUN.

### Phần 4 – Thu thập → xử lý

Luồng dữ liệu: log JSON Cowrie gốc → kiểm SHA-256 → chuẩn hóa theo hợp đồng dữ liệu → gộp sự kiện theo session → `events.csv`, `sessions.csv` và báo cáo chất lượng. Hợp đồng mô tả schema ở H.3; quy trình xử lý ở H.4 (`docs/04_hop_dong_du_lieu.md`, `analysis/README.md`).

Ba đơn vị đếm được tách riêng: **sự kiện** là một dòng JSON; **lần đăng nhập** là một sự kiện `login.failed` hoặc `login.success`; **phiên** là một mã session. Không cộng lẫn các đơn vị.

### Phần 5 – Kết quả kiểm chứng

Trên log smoke test (không phải RUN), phép đếm độc lập cho **58 sự kiện, 8 phiên (6 phiên đăng nhập và 2 phiên chỉ dò cổng), 4 lần đăng nhập thất bại, 4 lần thành công, 8 lệnh**. Các số trùng với phép đếm của TV3 và lần đối chiếu lại của TV4 (`review/review_TV2_WP-05_WP-07.md`, `review/review_TV4_doi_chieu_smoke.md`).

Lệnh kiểm đếm độc lập đã chạy:

```powershell
python -c "import json,collections; e=[json.loads(l) for l in open('evidence/smoke_test/cowrie.json',encoding='utf-8') if l.strip()]; s={x.get('session') for x in e if x.get('session')}; lg={x.get('session') for x in e if x.get('eventid') in {'cowrie.login.failed','cowrie.login.success'}}; c=collections.Counter(x.get('eventid') for x in e); print('events=%d sessions=%d login_sessions=%d port_scan_sessions=%d failed=%d success=%d command.input=%d' % (len(e),len(s),len(lg),len(s-lg),c['cowrie.login.failed'],c['cowrie.login.success'],c['cowrie.command.input']))"
```

```text
events=58 sessions=8 login_sessions=6 port_scan_sessions=2 failed=4 success=4 command.input=8
```

### Phần 6 – Vướng mắc

- ISS-01: bổ sung `--op-tolerance-seconds`, mặc định không nới cửa sổ; thêm cảnh báo nhật ký một dòng và cửa sổ chồng lấn. ISS-02: tách phiên chỉ dò cổng khỏi trường thiếu dữ liệu thật. ISS-03: đồng bộ trạng thái BG-05 trong hợp đồng. Cả ba hiện **Chờ kiểm lại**; không tự ghi là đã đóng. Minh chứng: `analysis/process_run.py`, `analysis/tests/test_fixtures.py`, `docs/04_hop_dong_du_lieu.md`, `review/issues.md`.
- TV4 đề nghị xử lý test phụ thuộc line ending bằng `.gitattributes` (`review/review_TV4_doi_chieu_smoke.md`). TV2 không thêm `-text`: `git ls-files --eol -- analysis/tests/fixtures/minh_hoa_RUN-TEST/SHA256SUMS analysis/tests/fixtures/minh_hoa_RUN-TEST/cowrie.json` cho `i/lf w/crlf`; thay vào đó test tạo manifest theo byte của bản sao tạm. `python -m pytest --cache-clear -v` → **22 passed**, 1 cảnh báo deprecation từ plugin `anyio`. Minh chứng: `analysis/tests/test_fixtures.py`.
- RUN-01 chưa thể xử lý: `data/raw/` hiện chỉ có `.gitkeep`, không có `data/raw/RUN-01/`; BG-06 còn **Chưa**. Kịch bản mở rộng KB-06→KB-09, BG-04 (kiểm tra cách ly độc lập) và BG-01 cũng còn chờ. Không tạo log hoặc số liệu RUN. Căn cứ: `data/raw/`, `BAN_GIAO.md`, `docs/yeu_cau/2026-11-22_TV1-TV4_mo-rong-kich-ban.md`.

### Phần 7 – Dự định tiếp theo

1. Nhận RUN-01 khi TV1/TV4 hoàn tất điều kiện bàn giao BG-06; chạy xử lý và đối chiếu log thật.
2. Generator O1/O4/O6 và O2/O3 đã có; sau khi nhận RUN, sinh bảng thật, kiểm tra đơn vị đếm và bàn giao BG-09.
3. Sau khi TV4 chốt quy tắc H.6, dự kiến hỗ trợ cài quy tắc phân loại behavior vào pipeline (WP-11).
4. Dự kiến tiếp tục WP-12: mở rộng đầu ra và tạo security report theo mẫu H.9 khi có dữ liệu phù hợp.

## 4. Kịch bản demo (khoảng 1 phút)

Trên một bản sao tạm của `evidence/smoke_test/` (không dùng `data/raw/`), chạy:

```powershell
python -m analysis.process_run --run-dir <TEMP>\SMOKE-TEST --data-origin tham_khao --out-processed <TEMP>\processed
```

Lệnh đã chạy trên bản sao tạm: **exit 0**, `OK: cowrie.json`. Đầu ra dưới đây được lọc để không hiện mật khẩu; dữ liệu nguồn là `evidence/smoke_test/cowrie.json:1–58`.

```text
sessions.csv (các cột được chọn)
session_id | scenario_match_status | src_ip | protocol | n_login_failed | n_login_success | n_commands
0722a6a2bff3 | unmatched | 192.168.239.10 | telnet | 0 | 0 | 0
0b41d23a26d6 | unmatched | 192.168.239.10 | ssh | 1 | 0 | 0
17f75198febf | unmatched | 192.168.239.10 | ssh | 0 | 1 | 2

bao_cao_chat_luong.txt
run_id: SMOKE-TEST
data_origin: tham_khao
1. Đầu vào và SHA-256
   File log: cowrie.json
   OK: cowrie.json
2. Đọc dòng và khử trùng
   Dòng vật lý: 58
   JSON hợp lệ: 58
   JSON hỏng: 0
```

Đầu ra demo chỉ nằm trong thư mục tạm và được xóa sau khi lệnh kết thúc; không ghi vào `data/processed/` hoặc `results/`.

## 5. Lưu ý cho TV4 khi ghép

Trong `report/bao_cao_tien_do.md`, các dòng dưới đây cần cập nhật để phản ánh phần TV2 hiện có:

| Dòng | Nội dung hiện tại cần xem | Gợi ý cập nhật |
| --- | --- | --- |
| 6 | Nguồn ghép nói TV2 chưa có phần tự viết | Bổ sung `report/TV2_xu_ly_du_lieu.md`; phần RUN chưa có vẫn ghi dự kiến |
| 42 | Bảng B.3 hạng mục 6 ghi ISS-01→03 còn mở | Đổi thành đã sửa, **Chờ kiểm lại** |
| 43 | Bảng B.3 hạng mục 7 ghi chưa có O1/O4/O6 từ RUN | Vẫn đúng; generator đã xong nhưng chưa có RUN nên ghi **chưa có bảng thật** |
| 44 | Bảng B.3 hạng mục 8 ghi TV2 chưa có phần viết | Cập nhật đường dẫn phần TV2; BG-12 đã gửi sau khi đủ ba phần TV1, TV2, TV3 |
| 61 | Ghi ISS-01 đang tái hiện và TV2 chưa quyết định | Cập nhật cách khắc phục và trạng thái chờ TV3 kiểm lại |
| 67 | Chưa có O1/O4/O6 và nhận xét từ RUN | Vẫn đúng, giữ rõ đây là phần chưa có dữ liệu |
| 75 | Bảng B.5 ghi TV2 chưa gửi phần tự viết | Bổ sung phần đóng góp và minh chứng ở mục 2 |
| 133 | Ghi lỗi một dòng, quy ước chưa được TV2 xem và ISS-01 chưa đóng | Cập nhật thay đổi trong mã, tài liệu xác nhận quy ước và trạng thái **Chờ kiểm lại** |
| 193–194 | Bảng vướng mắc vẫn mô tả ISS-01→03 như đang mở | Cập nhật ba lỗi thành **Chờ kiểm lại** |
| 199 | Ghi TV2 chưa có phần báo cáo | Thay bằng đường dẫn phần TV2; vẫn giữ “chưa có O1/O4/O6 từ RUN” |
| 200 | Ghi TV2 chưa xem quy ước nhật ký | Thay bằng tài liệu xác nhận quy ước `docs/yeu_cau/2026-12-03_TV2-TV4_xac-nhan-quy-uoc-nhat-ky.md` |
| 211 | Ghi TV2 còn phải xem quy ước và xử lý ISS-01→03 | Thay bằng các bước RUN-01 → O1/O4/O6 → WP-11 → WP-12 |

Điều kiện BG-12 trong `BAN_GIAO.md` là: “Mọi khẳng định "đã làm" có minh chứng; việc chưa xong ghi "dự kiến".” Nhật ký đã có TV3 gửi ở dòng 135 và TV1 gửi ở dòng 136; phần của TV2 nằm trong file này. Các file minh chứng được trỏ trong các mục trên đã được kiểm tra tồn tại. Số liệu smoke test được chạy lại bằng lệnh ở mục 3 và kết quả vẫn là `events=58 sessions=8 login_sessions=6 port_scan_sessions=2 failed=4 success=4 command.input=8`. Các phần chưa hoàn tất (RUN-01, bảng từ RUN, WP-11/WP-12) đều ghi rõ là chưa có hoặc dự kiến. Do đó các điều kiện BG-12 đạt và trạng thái được chuyển sang **Đã gửi** trong `BAN_GIAO.md`.

**Tin bàn giao cho TV4 (soạn sẵn, không gửi):**

```text
[BÀN GIAO BG-12] Phần báo cáo tiến độ TV2
Từ: TV2 → Đến: TV4
Sản phẩm: dòng B.3, B.5, nội dung slide TV2, số liệu smoke test và lưu ý khi ghép
Vị trí: report/TV2_xu_ly_du_lieu.md
Lưu ý: RUN-01 và O1/O4/O6 từ RUN chưa có, đang ghi dự kiến; các phần TV1, TV2 và TV3 đã có trong repo.
```
