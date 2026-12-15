# WP-10 – Tạo slide thuyết trình cuối kỳ `.pptx` (TV2)

**Ngày:** 2026-12-15 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã viết script `report/tao_slide_cuoi_ky.py` và sinh bộ slide thuyết trình cuối kỳ `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` (16 slide, 16:9, tông màu sáng phong cách UIT) với 2 biểu đồ `matplotlib` vẽ trực tiếp từ `results/RUN-01/*.csv`.

## Đã làm gì
- Thiết kế bộ slide 16 trang (tỷ lệ 16:9, nền trắng/xanh sáng, thanh tiêu đề xanh dương, 4 slide chuyển mục navy đậm, thẻ nội dung bo góc có nhãn pill màu, footer đánh số `1/11`–`11/11`).
- Sinh tự động 2 biểu đồ từ dữ liệu thật `results/RUN-01/`: ma trận nguồn × dịch vụ O6 (`O6_*.csv`) và phân bố nhóm hành vi B1–B5 (`behavior.csv`).
- Tổng hợp đầy đủ toàn bộ kết quả đã kiểm chứng: RUN-01 (8 kịch bản / 9 lượt, 13 phiên, 19 đăng nhập, 27 lệnh, 121 sự kiện), pipeline `analysis/` (4 mô-đun, 40/40 test), WP-11 (13/13 phân loại, 41 observable, 13 kỹ thuật ATT&CK v20.1), WP-13 (11 điểm lộ O7), thực nghiệm mở rộng trên lab Docker (KB-04 `B4`/`T1105` và cải thiện mồi `v1` vs `v2`), giới hạn, khuyến nghị phòng vệ và đóng góp 4 thành viên.

## Kết quả
- Sản phẩm: `report/tao_slide_cuoi_ky.py`, `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` (16 slide, 161,7 KB).
- Đã kiểm tra bằng cách:
  - `python report/tao_slide_cuoi_ky.py` → exit 0, mở lại bằng `python-pptx` xác nhận đủ 16 slide.
  - `python -m pytest analysis/tests -q` → 40 passed.
  - `python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py` → 40/40 khẳng định khớp (0 lệch).

## Còn thiếu / vướng mắc
- Không (bảng tên thật/MSSV thành viên trên trang bìa có thể điền thêm trước buổi thuyết trình).

## Liên quan tới người khác
- Bàn giao: không kích hoạt BG mới; cả nhóm có thể mở trực tiếp `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` bằng PowerPoint hoặc Canva/Google Slides để trình bày.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14.

## Các thành viên khác cần biết
- Chạy `python report/tao_slide_cuoi_ky.py` sẽ sinh lại đúng file `.pptx` từ số liệu hiện tại trong `results/RUN-01/`.
