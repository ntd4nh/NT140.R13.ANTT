# Review sản phẩm của TV2: WP-08 (bộ sinh bảng) và kiểm lại ISS-01 → ISS-03

**Người review:** TV3 · **Ngày:** 2026-12-14 · **Commit được review:** `3e415ad`
**Máy chạy lại:** máy TV3, Windows 11, Python 3.11.9 (TV2 dùng máy khác)
**Kết luận:** **ISS-01, ISS-02, ISS-03 đã sửa đúng → Đóng.** Bộ sinh bảng WP-08 **Đạt có điều kiện**: bảng khớp phép đếm độc lập trên smoke test; có 1 lỗi mức trung bình (**ISS-05**, O3 đếm đôi lệnh không tồn tại), cần sửa trước khi sinh bảng từ RUN-01. Chưa có log RUN thật nên chưa kiểm được trên dữ liệu thật.

Mọi lệnh chạy trên bản sao smoke test trong thư mục tạm, tạo theo đầu `review/issues.md`. SHA-256 của mọi file trong `evidence/` trước và sau khi chạy: giống nhau.

## 1. Kiểm lại ISS-01 → ISS-03

| Lỗi | Lệnh | Kết quả | Kết luận |
| --- | --- | --- | --- |
| ISS-01 | `process_run ... --logbook review/tai_hien/nhat_ky_smoke_tv3.csv --delta-seconds 0.5` | Như cũ: 2 phiên Telnet `e02625c405d3`, `d976c4e34a27` `unmatched` (mặc định `--op-tolerance-seconds 0` giữ hành vi cũ) | – |
| | Thêm `--op-tolerance-seconds 1.0` | 6/6 phiên đăng nhập `matched` đúng kịch bản (`S-TEL-A`, `S-TEL-W` cho 2 phiên Telnet); 2 phiên dò cổng vẫn `unmatched`. Báo cáo chất lượng ghi dung sai đã dùng và cảnh báo "cửa sổ chỉ có một dòng nhật ký" cho 6 kịch bản | ✅ |
| | Thử dung sai quá lớn: `--op-tolerance-seconds 5` | Không gán nhầm kịch bản: 2 phiên (`17f75198febf`, `67886ab3f25e`) chuyển `ambiguous`, báo cáo có "CẢNH BÁO: cửa sổ của các kịch bản khác nhau chồng lấn" | ✅ an toàn |
| ISS-02 | `process_run ... --out-processed <tmp>/out1` (không nhật ký), xem mục 4 báo cáo chất lượng | "Mất dữ liệu thật: Không có." và dòng riêng "Phiên chỉ dò cổng: 2 (`0722a6a2bff3`, `3f8ff8b71f88`)" | ✅ |
| ISS-03 | Mở `docs/04_hop_dong_du_lieu.md` dòng 3 và mục 11 | Dòng 3: "BG-05 đã gửi; TV3 review kết luận Đạt". Mục 11: trạng thái "Đã gửi", điều kiện khớp Bảng A của `BAN_GIAO.md`, ghi chú tách review khỏi điều kiện bàn giao | ✅ |
| Test | `python -m pytest analysis/tests -q` | `30 passed` | ✅ |

## 2. RV-MÃ-XỬ-LÝ cho `analysis/make_tables.py` (WP-08)

Đầu vào: `events.csv`, `sessions.csv` sinh từ bản sao smoke test với nhật ký `nhat_ky_smoke_tv3.csv`, δ=0,5 s, dung sai 1,0 s.

| Mục kiểm | Kết quả | Căn cứ |
| --- | --- | --- |
| Chạy một lệnh | ✅ | `python -m analysis.make_tables --run-dir <tmp>/outT --out-results <tmp>/tab1` → mã thoát 0, 12 file (O1, O2, O3×2, O6×2; CSV + MD) |
| Chạy lại cho cùng kết quả | ✅ | Chạy lần 2 vào `<tmp>/tab2`: `diff -r` không khác byte nào |
| Không ghi vào `raw/` | ✅ | `--out-results data/raw/x` → "Không được ghi bảng vào data/raw/.", mã thoát 2 |
| Mỗi bảng ghi đơn vị đếm và nguồn | ✅ | Đầu mỗi CSV: `ĐƠN VỊ ĐẾM`, `NGUỒN DỮ LIỆU: run_id=…; data_origin=…`, `SCRIPT`, số phiên chưa gắn kịch bản |
| O6 khớp phép đếm độc lập | ✅ | Đếm thẳng từ `cowrie.json` gốc bằng thư viện chuẩn: phiên `.10/ssh=3, .10/telnet=2, .1/ssh=2, .1/telnet=1`; lần đăng nhập 2 cho mỗi cặp (IP, giao thức). Trùng O6 từng ô |
| O3 lệnh khớp phép đếm độc lập | ✅ trên smoke test | `whoami=4`, `exit=4`, trùng phép đếm `cowrie.command.input`. Smoke test không có `command.failed` nên chưa lộ ISS-05 |
| O4 timeline | ✅ | `--scenario S-SSH-DUNG-A` → 11 sự kiện, bắt đầu từ `cowrie.session.connect` (0 s), tăng dần, không có cột password |
| Phiên chưa gắn kịch bản vẫn giữ | ✅ | O1 có đủ 8 phiên; O6 có cột `unassigned_sessions` |
| Đếm lệnh không tồn tại | ❌ | Xem **ISS-05** |

## 3. Việc TV3 còn làm với phần của TV2

- Kiểm lại ISS-05 sau khi TV2 sửa.
- WP-09: khi có RUN-01, lặp lại bảng 2 trên log thật bằng `review/tai_hien/dem_doc_lap.py`, kèm nhật ký thật.
