# WP-10 – Tạo slide thuyết trình cuối kỳ `.pptx` (TV2)

**Ngày:** 2026-12-15 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã viết script `report/tao_slide_cuoi_ky.py` và sinh bộ slide thuyết trình cuối kỳ `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` (bản cập nhật **20 slide**, 16:9, dàn trải thoáng, phóng to cỡ chữ `14–16 pt`, tông màu sáng phong cách UIT) với 2 biểu đồ `matplotlib` vẽ trực tiếp từ `results/RUN-01/*.csv`, bổ sung cả kết quả lượt hỗn hợp H.6 (5/5 đúng).

## Đã làm gì
- Thiết kế bộ slide **20 trang** (tỷ lệ 16:9, nền trắng/xanh sáng, thanh tiêu đề xanh dương `25 pt`, 4 slide chuyển mục navy đậm, thẻ bo góc có nhãn pill `14 pt`, chữ nội dung phóng to `14,5–16 pt`, bảng `13–14 pt`, footer đánh số `1/15`–`15/15`).
- Dàn trải các slide dày chữ (tách riêng Câu hỏi Q1–Q3 & Phạm vi an toàn; tách riêng Thiết lập thực nghiệm phần 1 & phần 2; tách riêng Phân loại hành vi + Lượt hỗn hợp 5/5 với Observable/ATT&CK/KB-04; tách riêng Điểm mạnh/Giới hạn với Khuyến nghị phòng vệ).
- Sinh tự động 2 biểu đồ từ dữ liệu thật `results/RUN-01/`: ma trận nguồn × dịch vụ O6 (`O6_*.csv`) và phân bố nhóm hành vi B1–B5 (`behavior.csv`) với cỡ chữ lớn hơn.

## Kết quả
- Sản phẩm: `report/tao_slide_cuoi_ky.py`, `report/Slide_Bao_Cao_Cuoi_Ky_NT140_R13.pptx` (20 slide, 196,9 KB).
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
