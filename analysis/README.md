# Bộ xử lý log Cowrie

## Cài đặt

Từ thư mục gốc repo:

```bash
python -m pip install -r analysis/requirements.txt
```

## Chạy một lượt

Mỗi lượt chạy bằng một lệnh:

```bash
python -m analysis.process_run --run-dir data/raw/RUN-01
```

Có thể thêm nhật ký thử nghiệm H.2 để gắn kịch bản:

```bash
python -m analysis.process_run --run-dir data/raw/RUN-01 --logbook experiments/nhat_ky_thu_nghiem.csv
```

Có thể ghi đè độ lệch giờ từ `run_note.txt` khi cần:

```bash
python -m analysis.process_run --run-dir data/raw/RUN-01 --logbook experiments/nhat_ky_thu_nghiem.csv --delta-seconds 1.0
```

`--op-tolerance-seconds` cộng thêm dung sai thao tác **chỉ vào cuối** cửa sổ
nhật ký; mặc định `0.0` giây. Ví dụ:

```bash
python -m analysis.process_run --run-dir data/raw/RUN-01 --logbook experiments/nhat_ky_thu_nghiem.csv --op-tolerance-seconds 1.0
```

Giá trị âm hoặc không hữu hạn bị từ chối. Báo cáo chất lượng ghi giá trị dùng,
số dòng và nhãn `BAT_DAU`/`KET_THUC` của từng cửa sổ, đồng thời cảnh báo khi
thiếu nhãn, cửa sổ chỉ có một dòng hoặc chồng lấn với kịch bản khác cùng IP
nguồn/cổng. Nhãn chỉ dùng để cảnh báo; thời gian cửa sổ vẫn lấy từ giờ
sớm nhất/muộn nhất của toàn
bộ dòng cùng kịch bản, IP nguồn và cổng. Lượt lặp cùng kịch bản trong một RUN
được gộp thành một cửa sổ. Khi dùng quy tắc nghỉ
`max(10 s, 2×|δ| + 2 s)`, mức nghỉ này vẫn tách cửa sổ nếu dung sai thao tác
nhỏ hơn 2 giây; nếu đặt dung sai lớn hơn, cần tăng thời gian nghỉ tương ứng.

Các tùy chọn `--data-origin`, `--out-processed` và `--out-results` dùng để
khai báo nguồn dữ liệu hoặc đổi thư mục đầu ra. Mặc định, cả `events.csv`,
`sessions.csv` và `bao_cao_chat_luong.txt` nằm trong
`data/processed/RUN-xx/`, theo quy ước tại Plan mục E.5/C4. Nếu chỉ định
`--out-results`, riêng báo cáo chất lượng được ghi vào thư mục đó. Ngoài
`data/raw/RUN-xx`, phải chỉ rõ `--data-origin`. Thư mục `minh_hoa_*` luôn bị
ép thành `minh_hoa`, không thể khai báo là `lab`.

## Đầu vào và đầu ra

- Đầu vào bắt buộc: `SHA256SUMS` và ít nhất một file `cowrie.json*`. Hash của
  mọi file được kê trong manifest, gồm cả file trong `tty/`, phải khớp trước
  khi xử lý.
- Bộ xử lý đọc các file log theo thứ tự xác định: file xoay vòng đứng trước
  `cowrie.json` hiện tại; các file xoay vòng xếp theo tên. Quy tắc hậu tố ngày
  là `[XM]` vì smoke test chưa chạy qua nửa đêm UTC.
- Đầu ra mặc định:
  - `data/processed/RUN-xx/events.csv`
  - `data/processed/RUN-xx/sessions.csv`
  - `data/processed/RUN-xx/bao_cao_chat_luong.txt`
- `events.csv` có 24 trường H.3 và các cột kỹ thuật `protocol_inferred`,
  `duration_computed`, `duplicate_count`.
- Báo cáo chất lượng không ghi thời điểm xử lý; cùng đầu vào và tùy chọn tạo
  nội dung giống hệt nhau từng byte.
- Trong `sessions.csv`, cột `commands` là mảng JSON được mã hóa thành chuỗi
  trong một ô CSV, UTF-8 và không mất thứ tự.
- Nếu không có `--logbook`, kịch bản để trống, trạng thái là `unmatched` và
  báo cáo nêu rõ chưa đối chiếu nhật ký. Nếu có nhật ký nhưng thiếu
  `clock_offset(_s)` trong `run_note.txt`, các phiên cần ghép được đánh dấu
  `needs_review`; bộ xử lý không tự giả định độ lệch bằng 0. Có thể chỉ định
  `--delta-seconds` để ghi đè offset thiếu hoặc đã ghi; giá trị ghi đè xuất
  hiện trong Mục 6 của báo cáo chất lượng.
- Cửa sổ ghép dùng `[min(giờ nhật ký) − |δ|, max(giờ nhật ký) + |δ|]`; nếu có
  `--op-tolerance-seconds`, giá trị này chỉ cộng vào đầu cuối. Phiên được khớp
  khi khoảng thời gian của phiên giao cửa sổ. Báo cáo tách riêng phiên chỉ dò
  cổng có `client.version` rỗng khỏi trường thiếu thật.

## Bảo vệ log gốc

Bộ xử lý chỉ đọc `data/raw/`. Kiểm tra đầu ra bằng đường dẫn tuyệt đối sau khi
resolve; nếu đầu ra trỏ vào `data/raw/` hoặc thư mục đầu vào, chương trình dừng
với mã thoát khác 0. Hash sai, thiếu manifest hoặc thiếu file log cũng làm
chương trình dừng trước khi tạo đầu ra. Không sửa log gốc để xử lý lỗi.

## Sinh bảng phân tích (WP-08)

`analysis.make_tables` nhận thư mục đã xử lý có `events.csv` và `sessions.csv`.
Mặc định chọn đầu ra `results/<run_id>/`:

```bash
python -m analysis.make_tables --run-dir data/processed/RUN-01 --out-results results/RUN-01
```

Lệnh trên sinh O1 (bảng phiên), O2 (sự kiện theo loại và kịch bản), O3 (lần
đăng nhập và lệnh theo lệnh gốc) và hai ma trận O6 riêng: số phiên, số lần
đăng nhập theo IP nguồn × giao thức. Mỗi bảng có CSV và Markdown. Các phiên
không khớp, mơ hồ hoặc cần review vẫn được giữ trong O1; O6/O3 ghi chú số phiên
chưa gắn kịch bản. IP nguồn trong bảng là máy tạo tương tác trong lab.

Để sinh thêm O4, chọn phiên trực tiếp hoặc chọn một scenario chỉ có một phiên:

```bash
python -m analysis.make_tables --run-dir data/processed/RUN-01 --scenario KB-03 --out-results results/RUN-01
python -m analysis.make_tables --run-dir data/processed/RUN-01 --session <session_id> --out-results results/RUN-01
```

Nếu một scenario khớp nhiều phiên, chương trình dừng và yêu cầu `--session`.
O4 sắp sự kiện theo UTC, tính giây tương đối từ `cowrie.session.connect`, và
không xuất trường password.

Với dữ liệu có `data_origin` khác `lab`, phải chỉ rõ `--allow-minh-hoa` và
`--out-results` ngoài workspace (thư mục tạm). Tên tệp có tiền tố
`MINH_HOA_`, có dòng `DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ`, và không
được ghi vào `results/` hoặc `data/raw/`. O3 chỉ hiển thị password giả của lab
khi nguồn là `lab` hoặc fixture tự soạn `minh_hoa`; nguồn `tham_khao` được ẩn.
CLI chỉ in đường dẫn đầu ra, không in password.

Mỗi CSV/Markdown ghi đơn vị đếm, `run_id`, `data_origin` và tên script; không
ghi thời điểm sinh nên cùng đầu vào tạo byte giống nhau. Bộ sinh không làm O5
(đối chiếu nhật ký–log) hay O7 (điểm lộ).

## Phân loại hành vi, observable và ATT&CK (WP-12)

`analysis.classify` tích hợp bộ quy tắc H.6–H.8 của TV4 vào gói `analysis/`,
đọc `events.csv` và `sessions.csv` rồi sinh `behavior.csv`,
`danh_gia_phan_loai.md`, `observable.csv` và `attack_mapping.md`:

```bash
python -m analysis.classify --run-dir data/processed/RUN-01 --out-results results/RUN-01
```

Quy tắc gán nhãn B1–B5 không đọc `scenario_id` (chỉ dùng `scenario_id` để đánh
giá và ghi ngữ cảnh observable). Dữ liệu `minh_hoa`/`tham_khao` yêu cầu cờ
`--allow-minh-hoa`, ghi ngoài workspace với tiền tố `MINH_HOA_` và ẩn mật khẩu
với `tham_khao`.

## Tự sinh Security Report mẫu H.9 (WP-12)

`analysis.generate_report` đọc trực tiếp các bảng trong `results/<RUN-ID>/`
(O1, O2, O3, O4, O6, `behavior.csv`, `observable.csv`, `attack_mapping.md`,
`diem_lo.md`) và sinh báo cáo đủ 10 phần theo mẫu H.9, không gõ tay số liệu
và tái lập giống hệt từng byte:

```bash
python -m analysis.generate_report --results-dir results/RUN-01 --out-report report/security_report.md
```

## Kiểm thử

```bash
python -m pytest analysis/tests -q
```

Test dùng fixture minh họa và bản sao của `evidence/smoke_test/` trong thư mục
tạm. Manifest của fixture được sinh lại từ byte trong bản sao, nên test không
phụ thuộc checkout dùng LF hay CRLF. Không có đầu ra test nào được ghi vào
`data/processed/` hoặc `results/` trong repo, và dữ liệu smoke test trong
`evidence/` chỉ được đọc.

## Giới hạn đã biết

- Tên file Cowrie sau xoay vòng là `[XM]`; tiếp tục đọc glob `cowrie.json*` và
  sắp file xoay vòng trước file `cowrie.json`.
- Chưa chạy trên log `data/raw/RUN-xx/` thật. Smoke test chỉ dùng để xác nhận
  schema và kiểm thử tích hợp trên bản sao tạm.
- Event tải file và `cowrie.command.failed` không có trong smoke test; các
  trường liên quan cần xác minh thêm trên lượt chạy thật.
- Fixture trong `analysis/tests/fixtures/` là dữ liệu tự soạn, KHÔNG phải log
  thật, chưa đối chiếu Cowrie thật và không dùng trong kết quả.
