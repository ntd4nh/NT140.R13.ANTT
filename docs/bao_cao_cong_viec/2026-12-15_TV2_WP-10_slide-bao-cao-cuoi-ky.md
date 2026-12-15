# WP-10 – Tạo slide thuyết trình cuối kỳ `.pptx` (TV2)

**Ngày:** 2026-12-15 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã viết script `report/tao_slide_cuoi_ky.py` và sinh bộ slide thuyết trình cuối kỳ `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` (bản đồng bộ **format slide báo cáo tiến độ giữa kỳ**: 20 slide, 16:9, tiêu đề navy đậm, tên 4 thành viên màu xanh dương, GVHD ThS. Đỗ Thị Phương Uyên, bảng booktabs kẻ ngang + pill trạng thái, timeline chấm dọc O4, cỡ chữ `13.5–16 pt`), nối mạch trực tiếp từ mốc giữa kỳ (12/11) sang toàn bộ kết quả cuối kỳ.

## Đã làm gì
- Đồng bộ ngôn ngữ thị giác với slide giữa kỳ: trang bìa nền chấm nhẹ + khối bo tròn sky-blue, tiêu đề navy đậm (`#162742`), tên 4 thành viên xanh dương (`Nguyễn Tấn Danh · Diệc Chí Tường · Nguyễn Thị Tuyết Nhi · Nguyễn Quốc Trường`), footer pill `NT140` + tên đề tài đầy đủ + số trang `1/13`–`13/13`, slide chuyển mục & kết thúc navy đậm.
- Dùng bảng học thuật kiểu booktabs (đường kẻ ngang đậm trên/dưới, nền trắng sạch, highlight dòng trọng tâm và pill màu `Xong`/`Đã sửa`/`Khớp IP`/`Còn lộ`) và timeline chấm dọc cho phiên mẫu O4 (KB-03).
- Bố cục 5 phần mạch lạc: (01) Nhắc lại đề tài & mốc giữa kỳ + tháo gỡ 4 nút thắt · (02) Thực nghiệm RUN-01 & kiểm chứng · (03) Phân loại B1–B5 (13/13 + 5/5 lượt hỗn hợp), 41 observable & 13 mã ATT&CK v20.1 · (04) 11 điểm lộ O7 + cải thiện mồi v1→v2, tự động hóa WP-12 & KB-04 · (05) Giới hạn, khuyến nghị phòng vệ & đóng góp 4 thành viên.
- Sinh tự động 2 biểu đồ từ dữ liệu thật `results/RUN-01/`: O6 (`O6_*.csv`) và B1–B5 (`behavior.csv`).

## Kết quả
- Sản phẩm: `report/tao_slide_cuoi_ky.py`, `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` (20 slide, 194,0 KB).
- Đã kiểm tra bằng cách:
  - `python report/tao_slide_cuoi_ky.py` → exit 0, mở lại bằng `python-pptx` xác nhận đủ 20 slide.
  - `python -m pytest analysis/tests -q` → 40 passed.
  - `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → 40/40 khẳng định khớp (0 lệch).

## Còn thiếu / vướng mắc
- Không (bảng tên thật/MSSV thành viên trên trang bìa có thể điền thêm trước buổi thuyết trình).

## Liên quan tới người khác
- Bàn giao: không kích hoạt BG mới; cả nhóm có thể mở trực tiếp `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` bằng PowerPoint hoặc Canva/Google Slides để trình bày.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14.

## Các thành viên khác cần biết
- Chạy `python report/tao_slide_cuoi_ky.py` sẽ sinh lại đúng file `.pptx` từ số liệu hiện tại trong `results/RUN-01/`.
