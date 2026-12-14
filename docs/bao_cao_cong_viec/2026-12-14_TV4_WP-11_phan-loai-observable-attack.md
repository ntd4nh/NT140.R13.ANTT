# WP-11 – Phân loại hành vi, observable, mapping ATT&CK cho RUN-01 (TV4)

**Ngày:** 2026-12-14 · **Người làm:** TV4 · **Trạng thái:** Xong phần TV4. Việc cài vào `analysis/` (TV2) và lượt hỗn hợp (TV3) còn dự kiến.

Đã chốt quy tắc B1–B5 và viết script sinh 4 file kết quả. Quy tắc gán đúng **13/13** phiên RUN-01 và 11/11 phiên RUN-TEST mà không dùng `scenario_id`.

## Đã làm gì
- Chốt quy tắc H.6 thành mã: `experiments/scripts/phan_loai_hanh_vi.py`, chỉ dùng thư viện chuẩn.
  - Có ngưỡng "lặp lại" = 3 và cửa sổ 5 phút.
  - Phân biệt rải mật khẩu (một mật khẩu, ≥ 3 username) với đoán mật khẩu (một username, ≥ 3 mật khẩu).
  - Thuộc tính tự động: SSH có lệnh nhưng không có `client.size`.
- B4 không tính `file_download` không có URL (nội dung ghi bằng `>>` của KB-08).
- Sinh bảng observable theo trường H.7. Mọi giá trị đánh giá "không độc hại – nguồn thử nghiệm lab".
- Sinh mapping ATT&CK theo bảng H.8 (v20.0), mỗi dòng có `raw_ref`:
  - Tách phần chưa đủ căn cứ: T1078, T1595, T1105.
  - Liệt kê lệnh không ánh xạ để thấy quy tắc không bỏ sót âm thầm.

## Kết quả
- Sản phẩm:
  - `results/RUN-01/behavior.csv`
  - `results/RUN-01/danh_gia_phan_loai.md`
  - `results/RUN-01/observable.csv` (41 giá trị)
  - `results/RUN-01/attack_mapping.md` (13 kỹ thuật có căn cứ)
- Đã kiểm tra bằng cách:
  - Chạy hai lần → 4 file giống hệt từng byte.
  - Chạy trên `evidence/run_test_docker_2026-12-14/processed` (ghi ra thư mục tạm) → 11/11 đúng.

## Còn thiếu / vướng mắc
- Quy tắc viết khi đã biết kịch bản. Cần lượt hỗn hợp mà TV4 không biết trước (TV3 soạn) để đánh giá khách quan hơn.
- Tên kỹ thuật và tactic lấy theo bảng H.8 đã đối chiếu v20.0. Chưa mở lại từng trang trên attack.mitre.org trong lần này.

## Liên quan tới người khác
- Bàn giao: kết quả nằm trong BG-13 → TV3. TV2 có thể cài lại quy tắc vào `analysis/`; khi đó phải cho cùng kết quả trên RUN-01.
- Cần review: không (quy trình mới).

## Các thành viên khác cần biết
- Lệnh chạy lại: `python -I experiments/scripts/phan_loai_hanh_vi.py --processed data/processed/RUN-01 --out results/RUN-01`.
