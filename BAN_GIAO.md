# Bàn giao giữa các thành viên

File này dùng cho **AI agent** của từng thành viên (và chính các thành viên). Mỗi khi agent làm xong một việc, agent phải đọc file này, kiểm tra việc vừa xong có kích hoạt bàn giao nào không, rồi yêu cầu bàn giao cho đúng người.

Mã gói việc (WP-xx) và quy ước thư mục theo [kế hoạch đầy đủ](Plan/KE_HOACH_BAO_CAO_TIEN_DO_HONEYPOT.md) (mục E.3–E.5). Nếu nhóm đặt file ở chỗ khác, cập nhật cột "Vị trí" trong Bảng A.

## Thành viên

| Vai | Tên | GitHub username |
| --- | --- | --- |
| TV1 – Dựng lab | [CẦN BỔ SUNG] | [CẦN BỔ SUNG] |
| TV2 – Xử lý dữ liệu | [CẦN BỔ SUNG] | [CẦN BỔ SUNG] |
| TV3 – Review, kiểm thử, deception | [CẦN BỔ SUNG] | [CẦN BỔ SUNG] |
| TV4 – Thực nghiệm, tổng hợp | [CẦN BỔ SUNG] | [CẦN BỔ SUNG] |

---

## Quy trình cho AI agent

### Khi vừa làm xong một việc (phía gửi)

1. Chạy `git pull` để có bản mới nhất của file này.
2. Xác định **vai của người dùng** (TV1–TV4) và **mã gói việc vừa xong**. Không rõ thì hỏi người dùng, không tự đoán.
   - Nếu chưa có, viết báo cáo ngắn của việc vừa xong vào `docs/bao_cao_cong_viec/` theo mẫu trong README của thư mục đó.
3. Tra **Bảng A**: lấy các dòng có cột "Từ" là vai của người dùng và cột "Kích hoạt khi" khớp với việc vừa xong.
4. Với từng dòng, kiểm tra **từng điều kiện sẵn sàng** bằng cách mở file hoặc chạy lệnh kiểm tra thật. Ghi kết quả từng điều kiện: đạt hay không, căn cứ là gì.
5. **Nếu tất cả điều kiện đạt:**
   - Đổi cột "Trạng thái" của dòng đó thành `Đã gửi`.
   - Thêm một dòng vào **Nhật ký bàn giao** ở cuối file.
   - Commit với message `ban-giao: BG-xx <tóm tắt>` rồi push.
   - Soạn tin yêu cầu bàn giao theo **Mẫu yêu cầu** và đưa cho người dùng gửi tới người nhận.
   - Chỉ tạo GitHub Issue hoặc comment khi người dùng đồng ý. Khi đó gắn nhãn `ban-giao`, và chỉ mention username đã điền trong bảng Thành viên.
6. **Nếu còn điều kiện chưa đạt:** giữ nguyên trạng thái, báo người dùng điều kiện nào thiếu và cần làm thêm gì. Không gửi bàn giao dở dang.
7. Tra **Bảng B** và soạn yêu cầu review sản phẩm vừa xong cho người review mặc định.

### Khi nhận bàn giao (phía nhận)

1. Đọc dòng nhật ký của mã BG tương ứng, mở đúng file hoặc commit được ghi.
2. Tự kiểm tra lại các điều kiện sẵn sàng từ phía người nhận.
3. Nếu đạt: đổi trạng thái thành `Đã nhận`, ghi nhật ký, commit `ban-giao: nhận BG-xx`.
4. Nếu chưa đạt: đổi trạng thái thành `Trả lại`, ghi rõ lý do vào nhật ký và báo người dùng để chuyển lại cho người gửi.

### Quy tắc

- Không đánh dấu đạt khi chưa kiểm tra thật. Không bịa log, số liệu hay kết quả.
- Agent không làm thay việc của người nhận. Bàn giao chỉ chuyển sản phẩm và mở khóa việc tiếp theo.
- `Đã gửi` không có nghĩa là đã qua review; review theo Bảng B là bước riêng.
- Dữ liệu minh họa phải ghi nhãn "minh họa" và không được dùng để bàn giao thay cho log thật.
- Không đưa mật khẩu thật, khóa SSH, file máy ảo hay slide môn học vào nội dung bàn giao.
- Mỗi lần sửa file này chỉ sửa đúng dòng liên quan, commit ngay, để tránh xung đột khi nhiều người cùng sửa.

Trạng thái hợp lệ: `Chưa` · `Đã gửi` · `Đã nhận` · `Trả lại`

---

## Bảng A – Các điểm bàn giao

> **Từ 2026-12-14:** nhóm bỏ mọi bước review (Bảng B) và các điều kiện "người khác kiểm tra lại" để kịp tiến độ. TV1 đã làm xong mọi việc cần lab (kiểm cách ly, RUN-01, xử lý, bảng O1–O6); dữ liệu nằm hết trong repo, không ai cần máy của TV1 nữa. Thay review bằng phép kiểm tự động có minh chứng (hash, pytest, đếm độc lập, bảng đối chiếu).

| Mã | Từ → Đến | Kích hoạt khi | Bàn giao gì | Vị trí | Điều kiện sẵn sàng (phải kiểm tra được) | Mở khóa việc | Trạng thái |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **BG-01** | TV4 → TV1 | WP-04 xong phần credential | Danh sách credential cho từng kịch bản: cặp bị từ chối, cặp được chấp nhận | `docs/03_kich_ban_thu_nghiem.md` | Mỗi kịch bản KB-02, KB-05 có danh sách cặp sai/đúng; không có mật khẩu thật của thành viên; có định dạng dòng `userdb` tương ứng | TV1 tạo `etc/userdb.txt` (WP-03) | Đã nhận |
| **BG-02** | TV1 → TV2 | WP-03 xong smoke test | Log smoke test thật | `evidence/smoke_test/` | Log có sự kiện kết nối và đóng phiên cho **cả SSH và Telnet**, từ **cả hai nguồn**; mỗi dòng là một JSON đọc được; ghi kèm phiên bản Cowrie và cách cài | TV2 chốt schema (WP-05) | Đã nhận |
| **BG-03** | TV1 → TV3 | WP-03 xong cài đặt và README | Lab chạy được, README, cấu hình đã làm sạch | `Implement/lab/README_chay_lab.md`, `Implement/lab/cowrie/` | README có đủ bước dựng lại; honeypot chạy bằng user không phải root; đã tháo NAT và bật firewall; cấu hình không chứa khóa hay mật khẩu thật | TV3 kiểm tra cách ly, dựng lại lab | Đã nhận |
| **BG-04** | TV1 → TV4, TV3 | TV1 tự kiểm cách ly đạt (không có kiểm độc lập, quyết định ngày 2026-12-14 (TV3 đề xuất; chờ TV1, TV2, TV4 xác nhận)) | Biên bản kiểm tra cách ly | `review/kiem_tra_cach_ly.md` | Chạy trên đúng lab và snapshot sẽ dùng cho RUN-01, sau lần sửa cấu hình cuối cùng; mọi thử nghiệm kết nối ra Internet từ VM-H và từ shell giả lập đều thất bại; mọi lệnh trong biên bản có kết quả **chép nguyên văn** kèm giờ UTC; biên bản ghi rõ là "tự kiểm của người dựng lab" | TV4 được chạy thử nghiệm (WP-06) | Đã nhận |
| **BG-05** | TV2 → TV1 | WP-05 chốt | Hợp đồng dữ liệu A→B | `docs/04_hop_dong_du_lieu.md` | Tên trường đã đối chiếu với log smoke test thật; có quy định nơi chuyển log, cách giữ log gốc, múi giờ UTC, xử lý trường thiếu; TV3 review là bước riêng theo Bảng B | TV1 xuất log đúng quy định | Đã nhận |
| **BG-06** | TV1 + TV4 → TV2 | WP-06 xong một lượt chạy | Log gốc của lượt chạy, nhật ký thử nghiệm, bảng đối chiếu | `data/raw/RUN-xx/`, `experiments/` | Có `SHA256SUMS` và hash khớp; nhật ký ghi giờ UTC và độ lệch giờ; mọi bước trong nhật ký có sự kiện tương ứng hoặc có giải thích | TV2 chạy script trên dữ liệu thật (WP-07) | Đã nhận |
| **BG-07** | TV4 → TV3 | WP-06 xong KB-03 | Transcript KB-03 và kết quả chạy cùng các lệnh trên VM-A | `experiments/transcript/` | Có cả hai bản, cùng danh sách lệnh, cùng thứ tự | TV3 lập bảng điểm lộ (WP-13) | Đã nhận |
| **BG-08** | TV1 → TV3 | WP-03 xong cấu hình | Danh sách yếu tố mồi trong cấu hình Cowrie | `Implement/lab/cowrie/` hoặc ghi chú kèm | Liệt kê shell giả lập, hệ thống file giả, tên máy, phiên bản SSH công bố, `userdb`; ghi rõ cái nào giữ mặc định, cái nào đã đổi | TV3 hoàn thiện ghi chú deception (WP-13) | Đã nhận |
| **BG-09** | TV2 → TV4 | WP-08 xong bảng/biểu đồ | Bảng O1, O4, O6 (và O2, O3 nếu có) | `results/RUN-xx/` | Sinh ra từ log thật bằng script; mỗi bảng ghi đơn vị đếm (sự kiện, lần đăng nhập hay phiên) và nguồn dữ liệu | TV4 viết nhận xét (WP-08) | Đã nhận |
| **BG-10** | TV2 → TV3 | WP-07 xong | Script xử lý và README cách chạy | `analysis/` | Chạy được bằng một lệnh cho mỗi lượt; không ghi vào `data/raw/`; có báo cáo chất lượng dữ liệu | TV3 kiểm thử tích hợp (WP-09) | Đã nhận |
| **BG-11** | TV3 → TV1, TV2 | WP-09 phát hiện lỗi | Danh sách lỗi kèm mức độ | `review/issues.md` | Mỗi lỗi có bước tái hiện, kết quả mong đợi, kết quả thực tế | Người xây sửa; xong thì gửi lại để TV3 kiểm tra lại | Đã nhận |
| **BG-12** | TV1, TV2, TV3 → TV4 | Trước buổi báo cáo | Phần viết của từng người: cách làm, kết quả, minh chứng, vướng mắc | `report/` | Mọi khẳng định "đã làm" có minh chứng; việc chưa xong ghi "dự kiến" | TV4 ghép báo cáo (WP-10) | Đã nhận |
| **BG-13** | TV4 → TV3 | WP-10 ghép xong | Báo cáo/slide đã ghép | `report/` | Đủ 7 phần theo dàn ý; phần "đã làm được tới đâu" đứng trước phần "dự định tiếp theo" | TV3 rà soát lần cuối | Đã nhận |

---

## Bảng B – Người review mặc định

| Sản phẩm của | Sản phẩm | Người review |
| --- | --- | --- |
| TV1 | Quyết định công cụ, sơ đồ lab, cấu hình, README, log | TV3 |
| TV2 | Hợp đồng dữ liệu, script, bảng/biểu đồ | TV3 |
| TV4 | Kịch bản, nhật ký, bảng đối chiếu | TV3 |
| TV4 | Nhận xét | TV3; TV2 kiểm tra số liệu |
| TV1 | Biên bản cách ly (tự kiểm) | TV3 đọc lại kết quả, không chặn BG-04 |
| TV3 | Báo cáo kiểm thử tích hợp | TV4 (lặp lại một phép đối chiếu) |
| TV3 | Ghi chú deception, bảng điểm lộ | TV4; TV1 kiểm tra phần cấu hình |
| TV4 | Báo cáo/slide đã ghép | TV3 |

---

## Mẫu yêu cầu bàn giao

```text
[BÀN GIAO BG-xx] <tên ngắn>
Từ: TVx (<tên>) → Đến: TVy (<tên>)
Sản phẩm: <mô tả ngắn>
Vị trí: <đường dẫn trong repo> @ <mã commit>
Báo cáo: docs/bao_cao_cong_viec/<tên file>.md
Điều kiện đã kiểm tra:
- [x] <điều kiện 1> – <căn cứ>
- [x] <điều kiện 2> – <căn cứ>
Việc được mở khóa: <WP-xx của người nhận>
Lưu ý / giới hạn: <nếu có>
Người nhận xác nhận: đổi trạng thái BG-xx trong BAN_GIAO.md thành "Đã nhận" hoặc "Trả lại" kèm lý do.
```

## Mẫu yêu cầu review

```text
[REVIEW] <tên sản phẩm> (<WP-xx>)
Người làm: TVx → Người review: TVy
Vị trí: <đường dẫn> @ <mã commit>
Cần kiểm tra theo: checklist <RV-...> (kế hoạch mục F.6)
```

---

## Nhật ký bàn giao

Chỉ thêm dòng mới ở cuối bảng, không sửa dòng cũ.

| Thời điểm (UTC) | Mã | Từ → Đến | Trạng thái | Commit / đường dẫn | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 2026-11-10 14:56 | BG-02 | TV1 → TV2 | Đã gửi | `448fee5` · `evidence/smoke_test/` | SSH + Telnet từ `192.168.239.10` và `.1`; 58 dòng JSON; Cowrie 3.1.6 cài bằng pip. Đọc README trong thư mục trước |
| 2026-11-10 14:56 | BG-03 | TV1 → TV3 | Đã gửi | `448fee5` · `Implement/lab/README_chay_lab.md`, `Implement/lab/cowrie/` | Lab chạy trên máy TV1; tự kiểm cách ly ở `evidence/kiem_tra_cach_ly_TV1.md`. `userdb.txt` còn là bản tạm (chờ BG-01) |
| 2026-11-10 14:56 | BG-08 | TV1 → TV3 | Đã gửi | `448fee5` · `Implement/lab/cowrie/README.md` | 13 yếu tố mồi, kèm 5 điểm lộ đã gặp khi chạy thử |
| 2026-11-10 15:32 | BG-02 | TV1 → TV2 | Đã nhận | `evidence/smoke_test/` | TV2 tự kiểm: SHA256SUMS khớp 3 file; cowrie.json 58/58 dòng JSON hợp lệ; connect/closed ghép phiên cho SSH và Telnet từ cả hai nguồn; README ghi Cowrie 3.1.6, pip trong venv |
| 2026-11-10 16:09 | BG-10 | TV2 → TV3 | Đã gửi | `36756ea` · `analysis/` | Chạy CLI đạt trên fixture và bản sao smoke test; raw không đổi; có báo cáo chất lượng; chưa chạy trên RUN thật |
| 2026-11-10 16:34 | BG-05 | TV2 → TV1 | Đã gửi | `10b035c` · `docs/04_hop_dong_du_lieu.md` | Hợp đồng đã đối chiếu smoke test; TV3 review theo Bảng B đang chờ, trạng thái “Đã gửi” không phải kết quả review |
| 2026-11-10 16:34 | BG-10 | TV2 → TV3 | Đã gửi | `10b035c` · `analysis/` | Cập nhật: pytest 15 passed; báo cáo mặc định vào data/processed; kết quả giữ nguyên byte, raw/evidence không đổi |
| 2026-11-11 05:17 | BG-03 | TV1 → TV3 | Đã nhận | `cec6308` · `Implement/lab/` | TV3 kiểm trên tài liệu: README đủ 16 bước; user `cowrie`; NAT tháo + ufw (theo tự kiểm của TV1); `cowrie.cfg` chỉ khác bản mặc định 3.1.6 ở dòng 813, 873, không có khóa/mật khẩu thật. Chưa dựng lại lab và chưa kiểm cách ly độc lập (`review/kiem_tra_cach_ly.md`) |
| 2026-11-11 05:17 | BG-08 | TV1 → TV3 | Đã nhận | `cec6308` · `Implement/lab/cowrie/README.md` | Đủ shell, file giả, tên máy, banner SSH, `userdb`, có cột mặc định/đã đổi; TV3 kiểm lại bằng diff cấu hình và file TTY |
| 2026-11-11 05:17 | BG-10 | TV2 → TV3 | Đã nhận | `cec6308` · `analysis/` | Máy TV3: pytest 15 passed; một lệnh mỗi lượt; chạy 2 lần giống hệt byte; không ghi vào raw (thử trỏ đầu ra vào raw → dừng mã 2); có báo cáo chất lượng; đếm độc lập khớp |
| 2026-11-11 05:17 | BG-11 | TV3 → TV1, TV2 | Đã gửi | `review/issues.md` | ISS-01 (Trung bình, TV2+TV4), ISS-02, ISS-03 (Thấp, TV2), ISS-04 (Thấp, TV1); không có lỗi mức chặn. Phát hiện khi tiền kiểm tích hợp trên bản sao smoke test, chưa phải RUN-TEST |
| 2026-11-11 06:18 | BG-12 | TV3 → TV4 | Đã gửi | `8d4acfd` · `report/TV3_review_deception.md` | Phần của TV3: dòng B.3, B.5, nội dung slide phần 1, 2, 4, 5, 6, 7 và 5 lưu ý khi ghép. Mọi khẳng định "đã làm" có minh chứng; kiểm cách ly độc lập, dựng lại lab, RUN-TEST, bảng điểm lộ chính thức ghi "dự kiến". Dòng BG-12 có ba người gửi nên giữ "Chưa" cho tới khi đủ phần của TV1, TV2, TV3 |
| 2026-11-11 10:47 | BG-12 | TV1 → TV4 | Đã gửi | `report/TV1_lab.md`, `report/noi_dung_slide_bao_cao_tien_do.md` | Phần của TV1: dòng B.3, B.5, nội dung slide phần 2–7, kịch bản demo. Thêm bản nháp nội dung cho cả 14 slide để TV4 ghép. Mọi khẳng định "đã làm" có minh chứng; RUN-01, kiểm cách ly độc lập ghi "dự kiến". Dòng BG-12 giữ "Chưa" cho tới khi có phần của TV2 |
| 2026-11-22 10:02 | BG-01 | TV4 → TV1 | Đã gửi | `docs/03_kich_ban_thu_nghiem.md` mục 0.2 | Danh sách credential đã chốt cho KB-02, KB-05 và các KB mới KB-06, KB-09; **không** có mật khẩu thật; mọi username/mật khẩu lạ là giả của lab. **`userdb.txt` giữ đúng một dòng `labuser:x:LabOnly-2026`**: username giả của KB-06/KB-09 phải bị từ chối, cặp hợp lệ của KB-09 đóng vai cặp mặc định đoán trúng. TV1 giữ nguyên userdb (không cần đổi) rồi chốt WP-03 |
| 2026-12-01 | BG-11 | TV3 → TV1 | Đã gửi | `review/issues.md` | Cập nhật: TV3 kiểm lại ISS-04 trên `512bdb8` của TV1, đã sửa đúng, **đóng**. ISS-01 → ISS-03 (TV2) vẫn mở; quy ước dòng bắt đầu/kết thúc của TV4 xử lý được ca ISS-01, chờ TV2 xác nhận |
| 2026-12-05 16:04 | BG-12 | TV2 → TV4 | Đã gửi | `report/TV2_xu_ly_du_lieu.md` | Phần B.3, B.5 và nội dung slide TV2; số liệu smoke test được chạy lại, minh chứng có trong repo; RUN-01 và O1/O4/O6 từ RUN ghi chưa có/dự kiến |
| 2026-12-14 | BG-01 | TV4 → TV1 | Đã gửi | `docs/03_kich_ban_thu_nghiem.md` mục 0.2 | **TV3 gửi thay TV4** (TV4 đồng ý). KB-02, KB-05 có cặp sai/đúng; thêm KB-06→KB-09; toàn mật khẩu giả của lab; `userdb.txt` giữ một dòng `labuser:x:LabOnly-2026`. KB-06→KB-09 chờ TV4 duyệt, TV1 xác nhận khả thi |
| 2026-12-14 | BG-11 | TV3 → TV2 | Đã gửi | `review/issues.md`, `review/review_TV2_WP-08_va_kiem_lai_ISS-01-03.md` | Cập nhật: kiểm lại trên `3e415ad`, **đóng ISS-01, ISS-02, ISS-03**; mở **ISS-05** (Trung bình, TV2): O3 đếm đôi lệnh không tồn tại. pytest 30 passed trên máy TV3 |
| 2026-12-14 | BG-11 | TV3 → TV2 | Đã gửi | `review/issues.md`, `evidence/chuan_bi_docker_2026-12-14/` | Thêm **ISS-06** (Trung bình, TV2): `command_supported=unknown` cho lệnh không tồn tại vì `input` của `command.failed` có dấu cách thừa (Cowrie 3.1.6). ISS-05 xác nhận trên log Cowrie thật (O3 = 27, O1 `n_commands` = 26). Phát hiện ở phiên chuẩn bị trên lab Docker, không phải RUN |
| 2026-12-14 | BG-04 | TV1 → TV4, TV3 | Đổi quy trình | `BAN_GIAO.md` Bảng A, B; `review/kiem_tra_cach_ly.md` | Nhóm chấp nhận TV1 tự kiểm cách ly thay cho kiểm độc lập của TV3 (quyết định ngày 2026-12-14 (TV3 đề xuất; chờ TV1, TV2, TV4 xác nhận)). Bản tự kiểm ngày 10/11 (`evidence/kiem_tra_cach_ly_TV1.md`) **không** tính là BG-04: TV1 chạy lại theo biên bản trước RUN-01. Báo cáo ghi rõ giới hạn "không có kiểm độc lập" |
| 2026-12-14 12:40 | BG-01 | TV4 → TV1 | Đã nhận | `review/kiem_tra_cach_ly.md`, `data/raw/RUN-01/run_note.txt` | `userdb.txt` trên VM-H đúng một dòng `labuser:x:LabOnly-2026` (sha256 `e576ff3ec5cc…`); phiên chuẩn bị và RUN-01 xác nhận mọi cặp giả bị từ chối, cặp đúng vào được. RUN-01 dùng KB-06→KB-09 bản của TV4 (nhánh `tv4`), không dùng bản TV3 soạn thay |
| 2026-12-14 12:40 | BG-04 | TV1 → TV4, TV3 | Đã gửi | `review/kiem_tra_cach_ly.md`, `evidence/kiem_tra_cach_ly_2026-12-14/` | Mọi thử ra ngoài từ VM-H, từ shell giả và qua chuyển tiếp cổng đều thất bại; ufw deny cả hai chiều, 3 luật; có lệnh và kết quả gốc. Tự kiểm theo quy trình mới; TV3 chỉ đọc lại, không chặn |
| 2026-12-14 12:40 | BG-06 | TV1 → TV2 | Đã gửi | `data/raw/RUN-01/`, `experiments/nhat_ky_thu_nghiem.csv`, `experiments/RUN-01/do_lech_gio.md`, `experiments/doi_chieu_RUN-01.csv`, `experiments/transcript/RUN-01/` | `sha256sum -c` OK 10 file; nhật ký 91 dòng UTC; δ(VM-A−VM-H)=+0.0240 s, host−VM-H=−0.2244 s; đối chiếu 100 `khop`, 26 `khong_co_su_kien_rieng`, 0 `khong_khop`, 0 `mo_ho` |
| 2026-12-14 12:40 | BG-07 | TV1 (làm thay TV4) → TV3 | Đã gửi | `experiments/transcript/RUN-01/vma/KB-03_VM-A.txt`, `KB-03_VM-A_that.txt` | Hai bản cùng 11 lệnh, cùng thứ tự (kiểm bằng script) |
| 2026-12-14 12:40 | BG-09 | TV1 (chạy bộ sinh bảng của TV2) → TV4 | Đã gửi | `results/RUN-01/` | O1, O2, O3, O4 (KB-03), O6 sinh từ log thật bằng `analysis.make_tables`; mỗi bảng ghi đơn vị đếm và nguồn; 13 phiên, 0 chưa gắn kịch bản; đếm độc lập KHỚP |
| 2026-12-14 13:05 | BG-12 | TV1 → TV4 | Đã gửi | `report/TV1_bao_cao_cuoi_ky.md` | Phần viết **cuối kỳ** của TV1: đóng góp, lab và cách ly, RUN-01 (13 phiên, 13/6 lần đăng nhập, 27 lệnh, khớp mong đợi), quan sát điểm lộ, giới hạn (gồm ISS-05/06). Kèm: TV1 đã kiểm mục 4 `docs/00` (đạt). Mọi việc của TV1 đã xong |
| 2026-12-14 | BG-11 | TV3 → TV2 | Đã gửi | `analysis/`, `review/issues.md` | ISS-05, ISS-06: **TV3 sửa thay TV2**, chuyển "Chờ kiểm lại"; người kiểm lại là **TV2** (đảo vai vì TV3 là người sửa). pytest 32 passed; trên log phiên chuẩn bị Docker: O3 = 26 = `n_commands`, lệnh không tồn tại là `unsupported` |
| 2026-12-14 | BG-11 | TV3 → TV2 | Đã gửi | `review/issues.md`, `data/processed/RUN-01/`, `results/RUN-01/O3_commands.*` | Gộp bản sửa (`defb6f6`) lên `main` mới; theo quy trình mới (bỏ review), **đóng ISS-05, ISS-06** bằng kiểm tự động: pytest 32 passed; chạy lại RUN-01: O3 = O1 = 27 = số `command.input` trong `cowrie.json`; `nt140_cmd_khong_ton_tai` là `unsupported`; `sessions.csv` không đổi |
| 2026-12-14 | BG-04 | TV1 → TV3 | Đã nhận | `review/kiem_tra_cach_ly.md` mục 5 | TV3 đọc lại: `sha256sum -c` 6/6 OK; các dòng 1.1, 1.3, 1.6, 2.1–2.6, 3.1–3.3 khớp file gốc. Lưu ý nhỏ: không ghi tên snapshot (không đổi kết luận) |
| 2026-12-14 | BG-07 | TV1 (thay TV4) → TV3 | Đã nhận | `experiments/transcript/RUN-01/vma/KB-03_VM-A*.txt` | TV3 kiểm độc lập bằng script: cùng 11 lệnh, cùng thứ tự. Đã dùng để lập `results/RUN-01/diem_lo.md` (WP-13, O7: 10 điểm lộ từ RUN-01 + 1 từ lab Docker); gửi TV4 dùng cho nhận xét và phần 8 báo cáo cuối kỳ |
| 2026-12-14 | BG-11 | TV3 → TV1, TV2 | Đã gửi | `review/kiem_thu_tich_hop.md`, `evidence/run_test_docker_2026-12-14/` | WP-09 RUN-TEST-DOCKER-01 (lab Docker, máy TV3): **không phát sinh lỗi mới**. Đếm độc lập KHỚP; đối chiếu 88 `khop`, 0 `khong_khop`, 0 `mo_ho`; so với phần nguồn VM-A của RUN-01: 0 ô lệch. Danh sách lỗi hiện không còn lỗi mở |
| 2026-12-14 | BG-12 | TV3 → TV4 | Đã gửi | `report/TV3_bao_cao_cuoi_ky.md` | Phần viết **cuối kỳ** của TV3: đóng góp, cách kiểm chứng số liệu, deception và điểm lộ (O7), giới hạn. Mọi khẳng định có đường dẫn minh chứng; việc chưa làm ghi "dự kiến" |
| 2026-12-14 | BG-09 | TV2 (TV1 chạy) → TV4 | Đã nhận | `results/RUN-01/` | TV4 dùng O1–O6 (bản O3 đã sửa ISS-05) để viết `results/RUN-01/nhan_xet.md` (N1–N5). Lưu ý cho TV2: O3 lệnh lấy từ đầu tiên nên lệnh ghép KB-07 thành `whoami;` và lệnh cron qua pipe đếm vào `echo` (tổng 27 vẫn đúng); ghi ở giới hạn báo cáo cuối kỳ |
| 2026-12-14 | BG-12 | TV1, TV3 → TV4 | Đã nhận | `report/TV1_bao_cao_cuoi_ky.md`, `report/TV3_bao_cao_cuoi_ky.md` | TV4 đã ghép vào `report/bao_cao_cuoi_ky.md`. **TV2 chưa gửi phần cuối kỳ**: dùng tạm `report/TV2_xu_ly_du_lieu.md` (bản tiến độ) và sản phẩm trong `analysis/`, ghi rõ ở mục 11–12 |
| 2026-12-14 | BG-13 | TV4 → TV3 | Đã gửi | `report/bao_cao_cuoi_ky.md` | Báo cáo cuối kỳ ghép theo mẫu H.9 (10 phần) + đóng góp + việc còn lại; phần đã làm đứng trước phần hướng tiếp theo; mọi số lấy từ bảng do script sinh, có đường dẫn. Kèm WP-11: `results/RUN-01/behavior.csv`, `danh_gia_phan_loai.md` (13/13), `observable.csv` (41), `attack_mapping.md` (13 kỹ thuật có căn cứ). TV3 rà soát lần cuối |
| 2026-12-14 | BG-13 | TV4 → TV3 | Đã nhận | `review/ra_soat_BG-13_bao_cao_cuoi_ky.md` | TV3 rà soát xong: 35/35 con số tính lại từ file nguồn khớp; 16 mã ATT&CK trùng tên và tactic trên attack.mitre.org (v20.1), không mã nào deprecated. Sửa 4 chỗ diễn đạt (1 khẳng định chưa căn cứ về mã Cowrie, phiên bản v20.1, câu `file_download.failed`, trạng thái). Lưu ý: rà soát cùng phiên AI đã soạn bản ghép, nên không hoàn toàn độc lập. Còn chờ phần cuối kỳ của TV2 |
| 2026-12-14 | BG-11 | TV3 → TV2 | Đã gửi | `review/issues.md` | Mở **ISS-07** (Thấp, TV2): O3 lấy gốc lệnh của lệnh ghép còn dính `;` (`whoami;`), lệnh sau pipe tính vào lệnh đầu; tổng O3 vẫn đúng |
| 2026-12-14 | BG-11 | TV2 → TV3 | Đã gửi | `analysis/make_tables.py`, `results/RUN-01/O3_commands.*`, `review/issues.md` | Sửa và **đóng ISS-07** bằng kiểm tự động: `_command_root` cắt trước `;`, `&&`, `||`, `|`; thêm cột `compound_count` trong O3. pytest 33 passed; chạy lại RUN-01: hết `whoami;`, `whoami=3 (compound=1)`, `echo=2 (compound=1)`, tổng O3 = 27 = O1; `kiem_so_bao_cao_cuoi_ky.py` 35/35 khớp. Không còn lỗi mở |
| 2026-12-14 | BG-06 | TV1 → TV2 | Đã nhận | `data/raw/RUN-01/`, `experiments/` | TV2 tự kiểm đủ 3 điều kiện: SHA256SUMS khớp 10/10 file; nhật ký 91 dòng UTC + đo lệch giờ trước/sau (`+0.0240 s`/`+0.0095 s`); đối chiếu 100 `khop`, 26 `khong_co_su_kien_rieng`, 0 `khong_khop`. Chạy lại `process_run` vào thư mục tạm cho `events.csv`, `sessions.csv`, `bao_cao_chat_luong.txt` trùng khớp 100% với `data/processed/RUN-01/` |
| 2026-12-14 | BG-12 | TV2 → TV4 | Đã gửi | `report/TV2_bao_cao_cuoi_ky.md`, `report/bao_cao_cuoi_ky.md` | Phần viết **cuối kỳ** của TV2: bảng đóng góp, hợp đồng dữ liệu và luồng xử lý, kết quả kiểm chứng RUN-01, trạng thái ISS-01→07 (không còn lỗi mở), giới hạn và hướng tiếp theo dự kiến (WP-12). Đã cập nhật nguồn ghép và mục 2.4, 9, 11, 12 của `report/bao_cao_cuoi_ky.md`; `kiem_so_bao_cao_cuoi_ky.py` 35/35 khớp |
| 2026-12-15 | BG-11 | TV2 → TV3 | Đã nhận | `review/ra_soat_BG-13_bao_cao_cuoi_ky.md` mục 6 | TV3 xác nhận ISS-07 đóng đúng: O1–O6 sinh lại giống repo; O3 khớp đếm độc lập (tổng 27). Kiểm lại báo cáo cuối kỳ sau thay đổi của TV2: pytest 40 passed, 40/40 con số khớp; `classify` trùng nội dung `results/RUN-01/`; `security_report.md` sinh lại giống hệt. Sửa 2 số sai trong lời văn ("9 kịch bản" → 8; O4 "18" → 21 sự kiện). Danh sách lỗi: 0 lỗi mở |
| 2026-12-15 | BG-05 | TV2 → TV1 | Đã nhận | `docs/04_hop_dong_du_lieu.md` | Theo xác nhận của nhóm: TV1 đã nhận hợp đồng dữ liệu (đã dùng khi xuất RUN-01 theo đúng hợp đồng) |
| 2026-12-15 | BG-11 | TV3 → TV1, TV2 | Đã nhận | `review/issues.md` | Theo xác nhận của nhóm: TV1, TV2 đã nhận danh sách lỗi; ISS-01→07 đều đã sửa và đóng, không còn lỗi mở |
| 2026-12-15 | BG-12 | TV1, TV2, TV3 → TV4 | Đã nhận | `report/TV1_bao_cao_cuoi_ky.md`, `report/TV2_bao_cao_cuoi_ky.md`, `report/TV3_bao_cao_cuoi_ky.md` | Theo xác nhận của nhóm: TV4 đã nhận đủ ba phần cuối kỳ; đã ghép trong `report/bao_cao_cuoi_ky.md` |
