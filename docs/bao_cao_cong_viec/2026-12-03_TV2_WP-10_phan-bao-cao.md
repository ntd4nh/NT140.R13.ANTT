# WP-10 – Phần báo cáo tiến độ TV2

**Ngày:** 2026-12-03 · **Người làm:** TV2 · **Trạng thái:** Xong một phần

Đã viết phần TV2 cho TV4 ghép báo cáo; BG-12 vẫn giữ "Chưa" vì nhật ký bàn giao còn thiếu căn cứ được yêu cầu.

## Đã làm gì
- Viết dòng B.3, B.5; nội dung slide về tiến độ, luồng xử lý, số liệu smoke test, vướng mắc và công việc tiếp theo trong `report/TV2_xu_ly_du_lieu.md`.
- Chạy đếm độc lập trên `evidence/smoke_test/cowrie.json`: 58 sự kiện, 8 phiên (6 phiên đăng nhập, 2 phiên chỉ dò cổng), 4 đăng nhập thất bại, 4 thành công, 8 lệnh.
- Chạy `python -m analysis.process_run` trên bản sao tạm của smoke test: exit 0; trích đầu ra đã lọc password vào phần demo.
- Xác nhận `data/raw/` chỉ có `.gitkeep`, chưa có `data/raw/RUN-01/`; `results/` chưa có bảng RUN. Không ghi dữ liệu vào các thư mục này.

## Kết quả
- Sản phẩm: `report/TV2_xu_ly_du_lieu.md`.
- Kiểm tra: lệnh đếm trong phần kết quả trả `events=58 sessions=8 login_sessions=6 port_scan_sessions=2 failed=4 success=4 command.input=8`.
- Kiểm tra hồi quy đã chạy: `python -m pytest --cache-clear -v` → 22 passed, 1 cảnh báo deprecation.
- Line endings: `git ls-files --eol -- analysis/tests/fixtures/minh_hoa_RUN-TEST/SHA256SUMS analysis/tests/fixtures/minh_hoa_RUN-TEST/cowrie.json` → `i/lf w/crlf`; không sửa `.gitattributes`, test tự sinh manifest trong bản sao tạm.

## Còn thiếu / vướng mắc
- Chưa có RUN-01/BG-06; BG-01 và BG-04 chưa hoàn tất. Vì vậy O1/O4/O6 từ RUN ghi "dự kiến".
- BG-12 giữ "Chưa": nhật ký có TV1 (2026-11-11 10:47) và TV3 (2026-11-11 06:18), nhưng không thấy dòng BG-12 riêng ngày 2026-11-10 như điều kiện được yêu cầu đối chiếu.

## Liên quan tới người khác
- Bàn giao: soạn nội dung và tin nhắn BG-12 cho TV4 trong `report/TV2_xu_ly_du_lieu.md`; chưa đổi trạng thái và chưa gửi.
- Cần review: TV3 kiểm tra phần báo cáo nếu quy trình yêu cầu.

## Các thành viên khác cần biết
- Số liệu trong phần TV2 chỉ là smoke test; không trình bày như kết quả RUN-01.
- `report/bao_cao_tien_do.md` không được sửa; các dòng cần TV4 cập nhật được liệt kê kèm số dòng trong phần "Lưu ý cho TV4".
