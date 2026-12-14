# KHAC – Kiểm yếu tố mồi (mục 4) và phần báo cáo cuối kỳ của TV1

**Ngày:** 2026-12-14 · **Người làm:** TV1 (AI hỗ trợ) · **Trạng thái:** Xong

Mục 4 của ghi chú deception đã được TV1 kiểm trên VM-H: đạt. Phần viết của TV1 cho báo cáo cuối kỳ đã có. Với việc này, mọi việc của TV1 đã xong và đã bàn giao.

## Đã làm gì
- So `cowrie.cfg` đang chạy với `cowrie.cfg.dist` của gói đã cài, và kiểm từng dòng trong bảng mục 4 của `docs/00_nguyen_ly_deception_telemetry.md`.
- Viết `report/TV1_bao_cao_cuoi_ky.md`: đóng góp, lab và cách ly, RUN-01, quan sát điểm lộ, giới hạn.

## Kết quả
- Sản phẩm: `docs/00_nguyen_ly_deception_telemetry.md` (mục 4 và dòng trạng thái), `report/TV1_bao_cao_cuoi_ky.md`, `evidence/kiem_cau_hinh_moi_2026-12-14/`.
- Đã kiểm tra bằng cách: `diff cowrie.cfg.dist etc/cowrie.cfg` → đúng 2 dòng (813, 873); `sed -n` 10 dòng cấu hình trong bảng → khớp; sha256 `cowrie.cfg` trùng `config_version` của RUN-01. Số liệu trong phần báo cáo lấy từ `results/RUN-01/`, `experiments/doi_chieu_RUN-01.csv`, `data/processed/RUN-01/bao_cao_chat_luong.txt`.

## Còn thiếu / vướng mắc
- Không còn việc nào của TV1. WP-12 (thêm kịch bản hoặc honeypot thứ hai) chỉ làm nếu giảng viên yêu cầu.

## Liên quan tới người khác
- Bàn giao: phần viết cuối kỳ của TV1 → người ghép báo cáo (ghi nhật ký BG-12 trong `BAN_GIAO.md`).
- TV3: mục 4 của `docs/00` không còn chờ TV1.
