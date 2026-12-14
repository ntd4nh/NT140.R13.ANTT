# WP-12 – Tích hợp quy tắc phân loại hành vi vào `analysis/` (TV2)

**Ngày:** 2026-12-14 · **Người làm:** TV2 · **Trạng thái:** Xong

Đã tích hợp bộ quy tắc phân loại hành vi B1–B5 (H.6), trích xuất observable (H.7) và mapping MITRE ATT&CK v20.1 (H.8) từ `experiments/scripts/phan_loai_hanh_vi.py` vào module `analysis/classify.py` kèm bộ test tự động, cho kết quả trùng khớp 100% với bản WP-11 trên `RUN-01`.

## Đã làm gì
- Tạo `analysis/classify.py` với CLI `python -m analysis.classify --run-dir <processed> --out-results <results>`, dùng hoàn toàn thư viện chuẩn.
- Giữ nguyên nguyên tắc không dùng `scenario_id` khi gán nhãn B1–B5; bổ sung các chốt an toàn của gói `analysis/` (chặn ghi vào `data/raw/`, chặn dữ liệu `minh_hoa`/`tham_khao` ghi vào `results/` khi thiếu `--allow-minh-hoa`, ẩn mật khẩu với `tham_khao`, đầu ra tái lập từng byte).
- Viết `analysis/tests/test_classify.py` kiểm chứng đối chiếu từng dòng với `results/RUN-01/behavior.csv`, `observable.csv`, `danh_gia_phan_loai.md`, `attack_mapping.md`, kiểm tính độc lập với `scenario_id`, tái lập từng byte và chốt an toàn.
- Cập nhật hướng dẫn sử dụng trong `analysis/README.md`.

## Kết quả
- Sản phẩm: `analysis/classify.py`, `analysis/tests/test_classify.py`, `analysis/README.md`.
- Đã kiểm tra bằng cách:
  - `python -m pytest analysis/tests -q` → **37 passed** (gồm 4 test mới cho `analysis.classify`, xác nhận khớp 13/13 dòng `behavior.csv`, 41/41 dòng `observable.csv` và 13/13 kỹ thuật ATT&CK của `RUN-01`).

## Còn thiếu / vướng mắc
- Không (phần tự sinh security report từ `results/` sẽ làm ở nhánh riêng tiếp theo).

## Liên quan tới người khác
- Bàn giao: không kích hoạt BG mới; giữ nguyên các file WP-11 của TV4 trong `results/RUN-01/`.
- Cần review: bỏ bước review chéo theo quy trình từ 2026-12-14, thay bằng kiểm tự động ở trên.

## Các thành viên khác cần biết
- `analysis.classify` chạy cùng cấu trúc CLI và chốt an toàn với `analysis.process_run` và `analysis.make_tables`.
