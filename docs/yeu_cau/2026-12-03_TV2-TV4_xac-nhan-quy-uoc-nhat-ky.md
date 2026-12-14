# Xác nhận quy ước nhật ký H.2 theo mã hiện tại

**Từ:** TV2 · **Gửi:** TV4 · **Ngày:** 2026-12-03 · **Trạng thái:** Đã đối chiếu; 5 điểm cần cập nhật đã sửa trong `experiments/quy_uoc_nhat_ky.md` ngày 2026-12-14 (TV3 soạn thay TV4, chờ TV4 duyệt)

Đã đối chiếu `experiments/quy_uoc_nhat_ky.md` với `analysis/process_run.py`. Các trích dẫn `pr:` dưới đây là số dòng hiện tại, thay cho các số theo commit `9c75ec0`.

## Đối chiếu kỹ thuật

| Khẳng định | Kết quả theo mã hiện tại |
| --- | --- |
| Nhật ký H.2 và lọc lượt chạy | `LOGBOOK_FIELDS` liệt kê đủ 11 tên cột; mã dừng nếu thiếu tên cột, lọc `run_id` theo tên thư mục và bỏ dòng có giờ không parse được (`pr:106-124`, `pr:548-570`). Mã **không** kiểm thứ tự cột, không từ chối cột thừa và không diễn giải `step_no`. Cổng được lấy từ hậu tố số của `dich_vu_cong` (`pr:543-546`). `scenario_id` không bị giới hạn danh sách mã (`pr:579-590`). |
| UTC và độ lệch giờ | `time_utc_client` được parse UTC bằng pandas; giá trị không parse được bị bỏ qua (`pr:306-317`, `pr:564-566`). `Z` và `+00:00` đều được chấp nhận. `clock_offset_s` hoặc `clock_offset` được đọc thành số có dấu; regex không đặt ranh giới từ (`pr:531-541`). Mã dùng một offset cho cả RUN, có thể ghi đè bằng `--delta-seconds` (`pr:1117-1126`). |
| Cửa sổ và giao phiên | Mọi dòng hợp lệ được gom theo `(scenario_id, ip_nguon, cổng)`. Cửa sổ là `[min(giờ) − |δ|, max(giờ) + |δ| + op_tolerance]`; phiên khớp khi khoảng `[start,end]` giao cửa sổ, kể cả điểm biên (`pr:573-610`, `pr:695-704`). Offset dùng trị tuyệt đối, không xét dấu. `--op-tolerance-seconds` mặc định `0.0`, chỉ cộng vào cuối cửa sổ và không nhận số âm/không hữu hạn (`pr:1095-1110`, `pr:1194-1201`). |
| Nhãn và dòng lặp | `BAT_DAU`/`KET_THUC` được đọc để ghi cờ/cảnh báo chất lượng; không tham gia tính giờ hoặc quyết định khớp (`pr:588-610`, `pr:1035-1067`). Vì khóa gom không có `step_no` hay số lần chạy, lặp cùng kịch bản/nguồn/cổng trong một RUN tạo một cửa sổ chung (`pr:579-610`). |
| Chồng lấn và trạng thái | Mã dò cửa sổ giao nhau giữa hai `scenario_id` khác nhau nhưng cùng IP/cổng và ghi cảnh báo; nếu phiên giao nhiều cửa sổ, trạng thái là `ambiguous`, không tự chọn (`pr:612-642`, `pr:695-714`, `pr:1057-1067`). Không có nhật ký thì `unmatched`; có nhật ký mà thiếu offset thì `needs_review` (`pr:645-667`). |

## Kiểm chứng đã chạy

- `python -m pytest analysis/tests/test_fixtures.py::test_logbook_window_grouping_absolute_delta_and_rest_gap -q` → **1 passed**. Test chứng minh offset âm dùng trị tuyệt đối; hai dòng cùng khóa gộp thành một cửa sổ; phiên ở biên min/max khớp; nhãn tùy ý không đổi kết quả; và công thức nghỉ vẫn tách cửa sổ với `δ=0.5s`, dung sai thao tác `1.0s`.
- Với công thức TV4 đề xuất, thời gian nghỉ từ `KET_THUC` tới `BAT_DAU` tối thiểu là `max(10, 2×|δ|+2)`. Ở `δ=0.5s`, dung sai `1.0s`: cửa sổ trước kết thúc tại `t+1.5s`, cửa sổ sau bắt đầu tại `t+9.5s`, cách nhau **8s**; test trên xác nhận không chồng lấn. Công thức hiện tại đủ với dung sai mặc định và với dung sai dưới 2 giây; không bảo đảm cho mọi dung sai không âm. Công thức bảo thủ hơn khi có dung sai là `max(10, 2×|δ| + op_tolerance + 2)`.
- Lệnh tái hiện ISS-01 trên bản sao tạm của smoke test với `--delta-seconds 0.5` vẫn cho hai phiên Telnet unmatched (`e02625c405d3`, `d976c4e34a27`), đúng hành vi mặc định bảo thủ. Thêm `--op-tolerance-seconds 1.0` thì cả 6 phiên đăng nhập matched, 0 unmatched; hai phiên dò cổng vẫn unmatched.

## Tương thích KB-06 đến KB-09

- **KB-06:** nhiều kết nối trong cùng scenario có thể cùng khớp một cửa sổ vì một kịch bản được phép có nhiều session; đây cũng là hệ quả của việc các lần chạy lặp cùng khóa bị gộp.
- **KB-07:** phiên bot ngắn vẫn khớp nếu các mốc nhật ký bao thời gian phiên. Với nhật ký một dòng, dung sai mặc định bằng 0; cần bật dung sai thao tác thích hợp hoặc dùng đủ hai mốc, không dựa vào việc phiên “có vẻ gần” về thời gian.
- **KB-09:** Telnet từ cùng VM-A không chung cửa sổ với SSH vì cổng 2223 khác 2222.
- **KB-03/07/08:** cùng VM-A và SSH/2222 nên cần khoảng nghỉ giữa các scenario; cảnh báo chồng lấn giúp phát hiện nguy cơ `ambiguous`. Không có quy tắc đặc biệt/hard-code cho mã KB mới.

## Điểm TV4 cần cập nhật

1. Phần đầu `experiments/quy_uoc_nhat_ky.md` còn ghi TV2 “chưa xem/chưa đồng ý”; trạng thái này nay đã cũ. Không sửa file của TV4 trong lần này.
2. Các dẫn chiếu `pr:<dòng>` trong tài liệu theo commit cũ cần đổi theo các vị trí ở bảng trên.
3. Mô tả “nhãn không được mã đọc riêng” cần nói chính xác hơn: mã đọc nhãn cho báo cáo chất lượng, nhưng không dùng để khớp. Mô tả cửa sổ “luôn bao trọn phiên” cần giới hạn theo offset thực tế của từng nguồn; một `δ` chung không bảo đảm nếu lệch giờ nguồn khác lớn hơn.
4. Khoảng nghỉ hiện tại đủ với `op_tolerance=0`; nếu dùng dung sai từ 2 giây trở lên, hãy tăng khoảng nghỉ theo công thức ở trên để tránh cửa sổ chạm/chồng lấn.
5. Hướng dẫn ghi `step_no` và chỉ cho phép đúng thứ tự 11 cột chặt hơn hành vi hiện tại: mã chỉ kiểm thiếu tên cột, không kiểm thứ tự hay giá trị `step_no`. Nếu muốn xem đây là điều kiện bắt buộc, cần thống nhất sửa hợp đồng/mã ở một nhiệm vụ riêng.
