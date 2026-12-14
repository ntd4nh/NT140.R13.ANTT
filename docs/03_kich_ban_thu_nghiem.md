# Kịch bản thử nghiệm (WP-04)

**Người viết:** TV4 (có AI hỗ trợ) · **Ngày:** 2026-11-11 · **Trạng thái:** KB-01 → KB-05 đã được TV3 review (`review/review_TV4_WP-04_kich_ban.md`); TV1 chưa xác nhận tính khả thi với cấu hình (kế hoạch E.4, WP-04)

**Cập nhật 2026-12-14:** thêm KB-06 → KB-09 theo yêu cầu của TV1 (`docs/yeu_cau/2026-11-22_TV1-TV4_mo-rong-kich-ban.md`). Phần này do **TV3 soạn thay TV4** (TV4 đồng ý), **chờ TV4 duyệt**; TV3 không tự review phần mình soạn, nên cần TV1 kiểm tính khả thi và TV4 duyệt trước RUN-01. KB-10 (tùy chọn) chưa thiết kế.

File này chỉ ghi **mong đợi**. Kết quả thực tế của từng lượt chạy ghi ở bảng đối chiếu `experiments/doi_chieu_<RUN>.csv`, không sửa ngược vào đây.

**Căn cứ tên sự kiện:** sự kiện đã thấy trong log thật `evidence/smoke_test/cowrie.json` được trích `json:<dòng>`. `cowrie.command.failed` và `cowrie.session.file_download*` **chưa có** trong log của repo; tên lấy theo tài liệu Cowrie (`docs/01_quyet_dinh_pham_vi_cong_cu.md` mục 3.1) và quan sát của TV1 (`docs/04_hop_dong_du_lieu.md` mục 10 câu h; `evidence/kiem_tra_cach_ly_TV1.md`), đánh dấu **[XM]**.

Cách ghi nhật ký (dòng bắt đầu/kết thúc, định dạng giờ, khoảng nghỉ): `experiments/quy_uoc_nhat_ky.md`.

**Phiên chuẩn bị trên lab Docker (2026-12-14):** Cowrie 3.1.6 cùng cấu hình của TV1 đã trả lời được phần lớn các điểm [XM] của các kịch bản nguồn VM-A. Chi tiết: `evidence/chuan_bi_docker_2026-12-14/README.md`. Trong file này, các ô đó ghi **[XM → Docker]**, nghĩa là đã quan sát trên Docker nhưng vẫn phải xác nhận lại ở phiên chuẩn bị trên lab VMware.

---

## 0. Quy ước chung

### 0.1. Máy trong lab

| Ký hiệu | Vai trò | IP | Công cụ phía client (theo `evidence/smoke_test/README.md`) |
| --- | --- | --- | --- |
| VM-A | Nguồn 1 | `192.168.239.10` | OpenSSH 9.6p1, `sshpass`, `script`, `python3` |
| Host | Nguồn 2 (máy Windows chạy lab) | `192.168.239.1` | OpenSSH của Git for Windows, Python có `telnetlib` (≤ 3.12) |
| VM-H | Honeypot | `192.168.239.20` | Cowrie 3.1.6: SSH giả `2222`, Telnet giả `2223` |

### 0.2. Tài khoản giả (nội dung bàn giao BG-01)

**Mọi mật khẩu dưới đây là mật khẩu giả của lab**, chỉ dùng trên honeypot, không phải mật khẩu của thành viên nào.

`etc/userdb.txt` giữ nguyên bản tạm hiện có, **đúng một dòng**:

```text
labuser:x:LabOnly-2026
```

| Kịch bản | Kết nối | Username | Mật khẩu gửi lần lượt | Mong đợi |
| --- | --- | --- | --- | --- |
| KB-02 | Kết nối 1 | `labuser` | `LabWrong-01`, `LabWrong-02`, `LabWrong-03` | 3 lần thất bại, client tự ngắt |
| KB-02 | Kết nối 2 | `labuser` | `LabWrong-04`, `LabWrong-05`, `LabOnly-2026` | 2 lần thất bại, 1 lần thành công, rồi `exit` |
| KB-03 | 1 kết nối | `labuser` | `LabOnly-2026` | 1 lần thành công |
| KB-05 | 1 kết nối Telnet | `labuser` | `TelnetWrong-01`, `TelnetWrong-02`, `LabOnly-2026` | 2 lần thất bại, 1 lần thành công |
| KB-06 | 4 kết nối SSH, mỗi kết nối 1 lần thử | `admin`, `test`, `oracle`, `ubuntu` (mỗi username một kết nối) | `LabSpray-2026` cho cả 4 | 4 lần thất bại (các username này không có trong `userdb.txt`) |
| KB-07 | 1 kết nối SSH, lệnh gửi kèm | `labuser` | `LabOnly-2026` | 1 lần thành công |
| KB-08 | 1 kết nối SSH | `labuser` | `LabOnly-2026` | 1 lần thành công |
| KB-09 | 1 kết nối Telnet từ VM-A | `admin`, `root`, rồi `labuser` | `IoTGia-01`, `IoTGia-02`, `LabOnly-2026` (theo thứ tự username) | 2 lần thất bại, 1 lần thành công |

KB-06 → KB-09 **không** đổi `userdb.txt`: các cặp sai bị từ chối vì username hoặc mật khẩu không có trong dòng duy nhất ở trên. `LabSpray-2026`, `IoTGia-01`, `IoTGia-02` là mật khẩu giả do nhóm đặt, không lấy từ danh sách mật khẩu mặc định thật của thiết bị nào.

Việc các cặp sai bị từ chối và cặp đúng được nhận **phải kiểm trên VM-H** ở phiên chuẩn bị (mục 0.5), không suy ra chỉ từ tài liệu. Smoke test mới cho thấy một cặp sai (`json:9`) bị từ chối và cặp đúng (`json:14`) được nhận.

### 0.3. Đơn vị đếm

- **Sự kiện:** một dòng trong `cowrie.json`.
- **Lần đăng nhập:** một sự kiện `cowrie.login.failed` hoặc `cowrie.login.success`.
- **Phiên:** một giá trị `session` (một kết nối TCP).

Không cộng các đơn vị khác nhau với nhau.

### 0.4. Thứ tự trong một lượt chạy (RUN)

```text
KB-01 (VM-A, SSH) → KB-02 (VM-A, SSH) → KB-03 (VM-A, SSH) → KB-06 (VM-A, SSH) → KB-07 (VM-A, SSH) → KB-08 (VM-A, SSH)
→ KB-09 (VM-A, Telnet) → KB-05 (Host, Telnet) → KB-01 lặp lại (Host, SSH)
```

- Giữa hai kịch bản liên tiếp **cùng nguồn, cùng cổng** nghỉ ít nhất `max(10 s, 2×|δ| + 2 s)`, δ là độ lệch giờ đo trước lượt (`experiments/quy_uoc_nhat_ky.md`, mục 4).
- Lượt chạy không được vắt qua 00:00 UTC (Cowrie xoay log lúc đó).
- Đối chứng KB-03 trên VM-A thật chạy sau lượt, **không** ghi vào nhật ký H.2 (không phải tương tác với honeypot).
- Một kịch bản chạy sai (sai số lần thử, sai nguồn, gõ nhầm): dừng lượt, vẫn xuất RUN đó và ghi "lượt chưa đạt"; chạy lại toàn bộ trong một RUN mới. Không chạy lại một kịch bản bên trong cùng RUN.

Tổng mong đợi của một RUN cơ bản (chưa tính KB-04):

| Kịch bản | Phiên | `login.failed` | `login.success` | `command.input` |
| --- | --- | --- | --- | --- |
| KB-01 (2 nguồn) | 2 | 0 | 0 | 0 |
| KB-02 | 2 | 5 | 1 | 1 |
| KB-03 | 1 | 0 | 1 | 11 |
| KB-05 | 1 | 2 | 1 | 3 |
| KB-06 | 4 | 4 | 0 | 0 |
| KB-07 | 1 | 0 | 1 | 1 **[XM]** |
| KB-08 | 1 | 0 | 1 | 9 |
| KB-09 | 1 | 2 | 1 | 4 |
| **Tổng** | **13** | **13** | **6** (19 lần đăng nhập) | **29** |

KB-01 → KB-05 cũ cho 6 phiên, 7 `login.failed`, 3 `login.success`, 15 `command.input` như trước. Số `command.input` của KB-07 phụ thuộc cách Cowrie ghi lệnh gửi kèm (xem KB-07).

### 0.5. Tiền điều kiện chung

1. BG-04 ở trạng thái "Đã gửi": biên bản `review/kiem_tra_cach_ly.md` do TV1 tự kiểm trên đúng lab sẽ chạy, kết quả đạt (quyết định ngày 2026-12-14 (TV3 đề xuất; chờ TV1, TV2, TV4 xác nhận)). Phép kiểm trước mỗi lượt của TV4 (`evidence/kiem_tra_cach_ly_TV4/`) vẫn giữ.
2. Cowrie nghe cổng 2222, 2223; `userdb.txt` đúng một dòng ở mục 0.2; hash `cowrie.cfg` và `userdb.txt` ghi vào `run_note.txt` (`config_version`).
3. **Phiên chuẩn bị** (trước khi xoay log, không thuộc RUN): chạy thử từng script, xác nhận cặp sai bị từ chối, cặp đúng vào được, số lần thử trong log khớp thiết kế, KB-01 không sinh sự kiện đăng nhập, Telnet cho thử 3 lần trong một kết nối.
4. Đo lệch giờ trước và sau lượt: `experiments/<RUN>/do_lech_gio.md`.
5. Xoay log có kiểm soát để thư mục log chỉ chứa sự kiện của lượt.

### 0.6. Minh chứng chung của một RUN

| Minh chứng | Vị trí |
| --- | --- |
| Nhật ký thử nghiệm (H.2) | `experiments/nhat_ky_thu_nghiem.csv` |
| Transcript phía client (stdout + stderr) | `experiments/transcript/<RUN>/` kèm `README.md` |
| Log gốc + hash + ghi chú lượt | `data/raw/<RUN>/` (`cowrie.json*`, `tty/`, `SHA256SUMS`, `run_note.txt`) |
| Bảng đối chiếu bước ↔ sự kiện | `experiments/doi_chieu_<RUN>.csv` |
| Đo lệch giờ | `experiments/<RUN>/do_lech_gio.md` |

### 0.7. Thế nào là thu thập thành công

Theo kế hoạch H.1: mọi bước trong nhật ký tìm được sự kiện khớp về nguồn, cổng, phiên và thời điểm (trong độ lệch giờ đã đo), **hoặc** giải thích được vì sao không có sự kiện riêng; log gốc nguyên vẹn (hash khớp). **Thu thập thành công không có nghĩa là "tấn công thành công".** Một lần đăng nhập thất bại được ghi đủ cũng là thu thập thành công.

Trường đối chiếu chung: `src_ip`, `dst_port`, `protocol`, `session`, `timestamp`. Trạng thái mỗi dòng đối chiếu: `khop`, `khong_co_su_kien_rieng`, `khong_khop`, `mo_ho`.

---

## KB-01 – Kết nối rồi ngắt, không đăng nhập

- **Mục tiêu:** xem Cowrie ghi gì khi chỉ có kết nối và bắt tay SSH, không có lần đăng nhập nào (Q1).
- **Nguồn → đích:** VM-A (`.10`) → VM-H `2222`. **Lặp lại** từ Host (`.1`) → VM-H `2222` ở cuối lượt; `scenario_id` vẫn là `KB-01`, phân biệt bằng `ip_nguon`.
- **Tiền điều kiện:** mục 0.5.
- **Lệnh** (tham số giống nhau ở hai nguồn):

  ```bash
  ssh -v -p 2222 -o PubkeyAuthentication=no -o PreferredAuthentications=password \
      -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null labuser@192.168.239.20
  ```

  `-v` để transcript có dòng `remote software version` (banner server). Hai tùy chọn host key để không phải trả lời `yes/no` và không sửa `known_hosts`; chỉ dùng trong lab. Trên Host chạy bằng OpenSSH của Git for Windows như smoke test; nếu dùng OpenSSH của Windows thì kiểm lại `UserKnownHostsFile=/dev/null` ở phiên chuẩn bị **[XM]**.

| Bước | Thao tác | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng nhật ký **bắt đầu**, trước khi mở kết nối | Không có | Nhật ký |
| 1 | Chạy lệnh trên, chờ tới dấu nhắc `labuser@192.168.239.20's password:` | `cowrie.session.connect` (`protocol=ssh`, `src_ip` của nguồn, `dst_port=2222`; như `json:6`); `cowrie.client.version` (`version` là chuỗi client; như `json:7`); `cowrie.client.kex` (`hassh`; như `json:8`) | Log; transcript có `remote software version OpenSSH_9.2p1 Debian-2+deb12u3` (mong đợi theo `cowrie.cfg:738`) |
| 2 | **Hủy** ở dấu nhắc mật khẩu: đóng client, không gõ gì, không Enter | Không có sự kiện riêng. `cowrie.session.closed` có `duration_ms` (như `json:10`) | Phiên **không có** `cowrie.login.*`; transcript dừng ở dấu nhắc |
| 3 | Dòng nhật ký **kết thúc**, sau khi client đã thoát | Không có | Nhật ký |

- **Trường đối chiếu:** chung + `version`, `hassh`, `duration_ms`.
- **Đơn vị đếm:** mỗi nguồn 1 phiên, 0 lần đăng nhập.
- **Minh chứng:** `KB-01_VM-A.txt`, `KB-01_Host.txt` trong `experiments/transcript/<RUN>/`; dòng nhật ký; đoạn log của 2 phiên.
- **Đạt:** mỗi nguồn có đúng 1 phiên mới trong cửa sổ nhật ký, đủ connect, version, kex, closed; không có sự kiện đăng nhập.
- **Không đạt:** có `cowrie.login.failed` trong phiên (nhất là `password` rỗng: cách hủy đã làm client gửi credential); không có phiên; phiên mang IP hoặc cổng khác.
- **Rủi ro đã biết:** nếu tự động hóa bằng `SSH_ASKPASS` mà chương trình askpass thoát lỗi, OpenSSH có thể gửi mật khẩu rỗng. Script phải dừng client khi đang chờ mật khẩu, không để askpass trả về; phiên chuẩn bị phải xác nhận không có `login.failed`.

## KB-02 – Đăng nhập sai lặp lại rồi đúng

- **Mục tiêu:** xem Cowrie ghi từng lần thử mật khẩu ra sao, trong nhiều kết nối (Q1, Q3).
- **Nguồn → đích:** VM-A → VM-H `2222`. Hai kết nối, **một** cặp dòng bắt đầu/kết thúc bao cả hai.
- **Tiền điều kiện:** mục 0.5; phiên chuẩn bị đã xác nhận ba cặp sai đầu và cặp đúng hoạt động như bảng 0.2.
- **Lệnh** (mỗi kết nối):

  ```bash
  ssh -p 2222 -o PubkeyAuthentication=no -o PreferredAuthentications=password \
      -o NumberOfPasswordPrompts=3 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      labuser@192.168.239.20
  ```

  `sshpass` chỉ gửi một mật khẩu cố định, nên script dùng `pty` (hoặc `SSH_ASKPASS` + `SSH_ASKPASS_REQUIRE=force`) để trả lần lượt các mật khẩu ở bảng 0.2.

| Bước | Thao tác | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1 | Mở kết nối 1 | `session.connect`, `client.version`, `client.kex` (phiên A) | Log |
| 2–4 | Gửi `LabWrong-01`, `LabWrong-02`, `LabWrong-03` | Mỗi lần một `cowrie.login.failed` (`username=labuser`, `password` đúng chuỗi đã gửi; như `json:9`) | Log; transcript có `Permission denied, please try again.` |
| 5 | Client tự ngắt sau 3 lần sai | Không có sự kiện riêng; `cowrie.session.closed` của phiên A | Transcript có `Permission denied (…)`; phiên A đóng |
| 6 | Mở kết nối 2 | `session.connect`, `client.version`, `client.kex` (phiên B, `session` khác phiên A) | Log |
| 7–8 | Gửi `LabWrong-04`, `LabWrong-05` | 2 `cowrie.login.failed` | Log, transcript |
| 9 | Gửi `LabOnly-2026` | `cowrie.login.success` (như `json:14`). Có thể kèm sự kiện phụ `cowrie.client.size`, `cowrie.client.var`, `cowrie.session.params` (như `json:15–17`) | Log; transcript có dấu nhắc `labuser@svr04:~$` |
| 10 | Gõ `exit` | `cowrie.command.input` (`input=exit`; như `json:19`), `cowrie.log.closed`, `cowrie.session.closed` | Log |
| 11 | Dòng **kết thúc** | Không có | Nhật ký |

- **Trường đối chiếu:** chung + `username`, `password`, thứ tự lần thử, `session` của từng kết nối.
- **Đơn vị đếm:** 2 phiên; 6 lần đăng nhập (5 thất bại, 1 thành công); 1 lệnh.
- **Minh chứng:** `KB-02_VM-A.txt`; danh sách credential ở bảng 0.2; nội dung `userdb.txt` (chỉ chứa mật khẩu giả).
- **Đạt:** đếm trên **log thật** (không đếm theo số lần gọi client): đúng 5 `login.failed` và 1 `login.success` trong đúng 2 phiên, đúng thứ tự mật khẩu.
- **Không đạt:** một mật khẩu "sai" lại thành công (kiểm lại `userdb.txt`); số lần thử khác thiết kế; nhiều hơn 2 phiên.

## KB-03 – Chuỗi lệnh khám phá trong phiên

- **Mục tiêu:** xem lệnh và phản hồi của shell giả được ghi ra sao, dựng lại thứ tự; tìm điểm lộ bằng cách so với máy thật (Q1, Q2, O7).
- **Nguồn → đích:** VM-A → VM-H `2222`, kết nối riêng, đăng nhập `labuser` / `LabOnly-2026`.
- **Tiền điều kiện:** mục 0.5.

| Bước | Lệnh gõ | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1 | Mở kết nối (lệnh như KB-02, không có `NumberOfPasswordPrompts`) | `session.connect`, `client.version`, `client.kex` | Log |
| 2 | Gửi `LabOnly-2026` | `cowrie.login.success` (+ sự kiện phụ như KB-02 bước 9) | Log; transcript có dấu nhắc shell |
| 3 | `whoami` | `cowrie.command.input` | Log; transcript |
| 4 | `id` | `cowrie.command.input` | Log; transcript |
| 5 | `uname -a` | `cowrie.command.input` | Log; transcript (mong đợi theo cấu hình: nhân `6.1.0-21-amd64`, Debian) |
| 6 | `pwd` | `cowrie.command.input` | Log; transcript |
| 7 | `ls -la` | `cowrie.command.input` | Log; transcript |
| 8 | `cat /etc/passwd` | `cowrie.command.input` | Log; transcript |
| 9 | `ps aux` | `cowrie.command.input` | Log; transcript |
| 10 | `ifconfig` | `cowrie.command.input` | Log; transcript |
| 11 | `ssh -V` (gõ **bên trong** shell Cowrie) | `cowrie.command.input` | Log; transcript giữ cả stdout và stderr (mong đợi theo `cowrie.cfg:617`: `OpenSSH_7.9p1`) |
| 12 | `nt140_cmd_khong_ton_tai` | `cowrie.command.input`; `cowrie.command.failed` **[XM → Docker]**: có, nhưng `input` của `command.failed` có dấu cách thừa ở cuối | Log; transcript |
| 13 | `exit` | `cowrie.command.input`, `cowrie.log.closed` (trường `ttylog`), `cowrie.session.closed` | Log; file TTY giải mã được bằng `review/tai_hien/doc_tty.py` |
| 14 | Dòng **kết thúc** | Không có | Nhật ký |

- `cowrie.command.failed` chỉ ghi nhận khi **thực sự** xuất hiện. Không có `command.failed` **không** có nghĩa là lệnh chạy thật hay được hỗ trợ đầy đủ (`docs/04_hop_dong_du_lieu.md` mục 5).
- **Trường đối chiếu:** chung + `input` (nội dung, thứ tự), khoảng cách thời gian giữa lệnh, `ttylog`, `duration_ms`.
- **Đơn vị đếm:** 1 phiên; 1 lần đăng nhập; 11 lệnh (`command.input`).
- **Đối chứng trên VM-A thật** (không ghi vào nhật ký H.2): cùng 11 lệnh, cùng thứ tự, chạy trong `script` với `bash --noprofile --norc` riêng để `exit` chỉ đóng subshell. Giữ nguyên kết quả thật, kể cả lỗi (ví dụ VM-A không có `ifconfig` thì đó chính là kết quả).
- **Minh chứng:** `KB-03_honeypot.txt`, `KB-03_VM-A_that.txt` và `README.md` ghi rõ file nào là honeypot, file nào là máy thật, hệ điều hành, shell, user, giờ.
- **Đạt:** 11 `command.input` đúng nội dung và thứ tự trong 1 phiên; có `log.closed` và `session.closed`; có đủ hai transcript.
- **Không đạt:** thiếu hoặc sai thứ tự lệnh trong log; lệnh rơi vào phiên khác; thiếu một trong hai transcript.

## KB-05 – Telnet từ nguồn thứ hai

- **Mục tiêu:** so tập sự kiện Telnet với SSH; có dữ liệu từ hai nguồn và hai dịch vụ (Q1, Q2, O6).
- **Nguồn → đích:** Host (`.1`) → VM-H `2223`.
- **Tiền điều kiện:** mục 0.5; phiên chuẩn bị đã xác nhận Cowrie Telnet cho thử **3 lần trong một kết nối** **[XM]** (smoke test mới thấy 2 lần: `json:25–26`). Nếu không được, ghi lại và điều chỉnh kịch bản **trước** RUN.

| Bước | Thao tác | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1 | Mở Telnet tới `192.168.239.20:2223` | `cowrie.session.connect` (`protocol=telnet`, `src_ip=192.168.239.1`, `dst_port=2223`; như `json:48`); sự kiện phụ `cowrie.telnet.option` (như `json:49–50`) | Log; transcript có `login:` |
| 2 | Gửi `labuser` ở `login:` | Không có sự kiện riêng; username nằm trong sự kiện đăng nhập kế tiếp | Transcript có `Password:` |
| 3 | Gửi `TelnetWrong-01` | `cowrie.login.failed` | Log; transcript có `Login incorrect` |
| 4 | Gửi `labuser` | Không có sự kiện riêng | Như bước 2 |
| 5 | Gửi `TelnetWrong-02` | `cowrie.login.failed` | Như bước 3 |
| 6 | Gửi `labuser` | Không có sự kiện riêng | Như bước 2 |
| 7 | Gửi `LabOnly-2026` | `cowrie.login.success` (như `json:52`), sự kiện phụ `cowrie.session.params` | Log; transcript có dấu nhắc shell |
| 8 | `whoami` | `cowrie.command.input` | Log; transcript |
| 9 | `uname -a` | `cowrie.command.input` | Log; transcript |
| 10 | `exit` | `cowrie.command.input`, `cowrie.log.closed`, `cowrie.session.closed` | Log |
| 11 | Dòng **kết thúc** | Không có | Nhật ký |

- Phiên Telnet **không có** `cowrie.client.version`, `cowrie.client.kex` (`docs/04_hop_dong_du_lieu.md` mục 10 câu b); thiếu hai sự kiện này là bình thường.
- **Trường đối chiếu:** chung + `username`, `password`, `input`.
- **Đơn vị đếm:** 1 phiên; 3 lần đăng nhập (2 thất bại, 1 thành công); 3 lệnh.
- **Minh chứng:** `KB-05_Host.txt` (byte nhận được đã giải mã, bỏ byte điều khiển Telnet nhưng ghi rõ đã bỏ).
- **Đạt:** 1 phiên Telnet từ `.1` có đúng 2 `login.failed`, 1 `login.success`, 3 `command.input` đúng thứ tự.
- **Không đạt:** Cowrie ngắt kết nối trước lần thử thứ 3; số lần thử hoặc số lệnh khác thiết kế.

## KB-06 – Rải mật khẩu (password spraying) qua SSH

- **Mục tiêu:** chỉ từ log mà phân biệt được *rải mật khẩu* (một mật khẩu, nhiều username) với *đoán mật khẩu* (KB-02: một username, nhiều mật khẩu) (Q1, Q3; H.6 nhóm B2 kiểu rải; ATT&CK ứng viên T1110.003).
- **Chứng minh gì về honeypot:** honeypot ghi đủ cặp `username`/`password` của **mọi** lần thử, kể cả username không tồn tại, nên đặc trưng "nhiều username, một mật khẩu, mỗi username một lần" đọc được trực tiếp từ `cowrie.login.failed`.
- **Nguồn → đích:** VM-A → VM-H `2222`. Bốn kết nối (OpenSSH cố định username trong một kết nối), **một** cặp dòng bắt đầu/kết thúc bao cả bốn.
- **Tiền điều kiện:** mục 0.5; phiên chuẩn bị xác nhận cả 4 username bị từ chối với `LabSpray-2026` **[XM]**.
- **Lệnh** (mỗi kết nối, `<user>` lần lượt `admin`, `test`, `oracle`, `ubuntu`):

  ```bash
  ssh -p 2222 -o PubkeyAuthentication=no -o PreferredAuthentications=password \
      -o NumberOfPasswordPrompts=1 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      <user>@192.168.239.20
  ```

| Bước | Thao tác | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1, 4, 7, 10 | Mở kết nối với `admin`, `test`, `oracle`, `ubuntu` | Mỗi kết nối: `session.connect`, `client.version`, `client.kex` (4 phiên, `session` khác nhau) | Log |
| 2, 5, 8, 11 | Gửi `LabSpray-2026` | Mỗi kết nối một `cowrie.login.failed` (`username` là username của kết nối, `password=LabSpray-2026`) | Log; transcript có `Permission denied` |
| 3, 6, 9, 12 | Client tự ngắt sau 1 lần sai | Không có sự kiện riêng; `cowrie.session.closed` | Phiên đóng |
| 13 | Dòng **kết thúc** | Không có | Nhật ký |

- Nghỉ khoảng 1 s giữa hai kết nối để các phiên tách rõ trên trục thời gian; không cần khoảng nghỉ của mục 0.4 vì cùng `scenario_id`.
- **Trường đối chiếu:** chung + `username`, `password`, số username khác nhau trên cùng một `password`.
- **Đơn vị đếm:** 4 phiên; 4 lần đăng nhập (4 thất bại); 0 lệnh.
- **Minh chứng:** `KB-06_VM-A.txt`; dòng nhật ký; đoạn log 4 phiên.
- **Đạt:** đúng 4 phiên, mỗi phiên đúng 1 `login.failed` với `password=LabSpray-2026` và 4 `username` khác nhau.
- **Không đạt:** có `login.success`; một phiên có nhiều hơn 1 lần thử; username trong log khác username đã gửi.
- **Gợi ý quy tắc phân loại (dự kiến, H.6):** trong một cửa sổ thời gian, cùng `src_ip`, số `username` khác nhau ≥ 3 với cùng một `password` → "rải"; cùng một `username` với số `password` khác nhau ≥ 3 → "đoán" (KB-02).

## KB-07 – Bot tự động: đăng nhập và gửi lệnh kèm, không mở shell

- **Mục tiêu:** phân biệt phiên của bot với phiên người gõ tay (KB-03) chỉ từ log (Q1, Q3; H.6 nhóm B3 kèm thuộc tính "tự động"; ATT&CK ứng viên T1059.004, T1082, T1033).
- **Chứng minh gì về honeypot:** honeypot vẫn ghi được lệnh của client không xin terminal. Dấu hiệu tự động mong đợi: lệnh đến cùng lúc với đăng nhập, không có `cowrie.client.size` (không xin terminal), thời lượng phiên ngắn.
- **Nguồn → đích:** VM-A → VM-H `2222`, một kết nối, `labuser` / `LabOnly-2026`.
- **Tiền điều kiện:** mục 0.5; phiên chuẩn bị ghi lại Cowrie ghi lệnh gửi kèm ra sao **[XM]**.
- **Lệnh** (chuỗi lệnh là tham số cuối của `ssh`; không có `-t`, nên client không xin terminal):

  ```bash
  ssh -p 2222 -o PubkeyAuthentication=no -o PreferredAuthentications=password \
      -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
      labuser@192.168.239.20 'uname -a; whoami; cat /proc/cpuinfo; nproc'
  ```

| Bước | Thao tác | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1 | Mở kết nối (lệnh trên) | `session.connect`, `client.version`, `client.kex` | Log |
| 2 | Gửi `LabOnly-2026` | `cowrie.login.success` | Log |
| 3 | Lệnh gửi kèm chạy ngay sau đăng nhập, không gõ tay | **Một** `cowrie.command.input` có `input` là nguyên chuỗi `uname -a; whoami; cat /proc/cpuinfo; nproc` **[XM → Docker]**: đúng một. Không có `command.failed` cho `nproc` **[XM → Docker]** | Log; transcript có output của lệnh |
| 4 | Client tự thoát khi lệnh chạy xong | `cowrie.log.closed`, `cowrie.session.closed` **[XM → Docker]** | Log |
| 5 | Dòng **kết thúc** | Không có | Nhật ký |

- **Không** mong đợi `cowrie.client.size` (không xin terminal) **[XM → Docker]**: không có. Có `log.closed`, tức có file TTY **[XM → Docker]**.
- Nếu phiên chuẩn bị cho thấy Cowrie tách thành nhiều `command.input`, ghi lại và sửa bảng này cùng tổng ở mục 0.4 **trước** RUN; nhật ký H.2 khi đó vẫn ghi một dòng `GO_LENH` với nguyên chuỗi (bảng đối chiếu sẽ báo phần chênh).
- **Trường đối chiếu:** chung + `input`, có/không `client.size`, `duration_ms`, khoảng cách giữa `login.success` và `command.input`.
- **Đơn vị đếm:** 1 phiên; 1 lần đăng nhập; 1 `command.input` **[XM]**.
- **Minh chứng:** `KB-07_VM-A.txt`; dòng nhật ký; đoạn log của phiên.
- **Đạt:** 1 phiên, 1 `login.success`, lệnh gửi kèm có trong log, phiên tự đóng không cần `exit`.
- **Không đạt:** không có `command.input` nào; lệnh rơi vào phiên khác; client mở shell tương tác.
- **So sánh với KB-03 (dự kiến, dùng cho H.6):** KB-03 có `client.size`, 11 `command.input` cách nhau ≥ 1 s và `exit`; KB-07 không có các dấu hiệu đó.

## KB-08 – Duy trì truy cập và xóa dấu vết

- **Mục tiêu:** tạo hành vi nhóm **B5** để bộ phân loại B1–B5 (H.6) có dữ liệu đánh giá; thu chuỗi khóa của "kẻ tấn công" làm IOC (Q1, Q2; ATT&CK ứng viên T1098.004, T1053.003, T1070.003).
- **Chứng minh gì về honeypot:** honeypot ghi được ý đồ ở lại lâu dài (cài khóa, đặt lịch chạy) và ý đồ xóa dấu vết, dù hệ thống file là giả. Chuỗi khóa nằm nguyên văn trong `input`, trích được làm IOC.
- **Nguồn → đích:** VM-A → VM-H `2222`, một kết nối, `labuser` / `LabOnly-2026`, mở shell tương tác như KB-03.
- **Dữ liệu giả của lab:** khóa SSH giả chỉ là một chuỗi văn bản, **không** tạo cặp khóa thật: `ssh-ed25519 NT140-KHOA-GIA-CUA-LAB-KHONG-PHAI-KHOA-THAT nt140-lab-gia`. Dòng cron giả: `*/10 * * * * /tmp/.nt140_lab_gia`. Tệp `/tmp/.nt140_lab_gia` không tồn tại và không được tạo.
- **Tiền điều kiện:** mục 0.5.

| Bước | Lệnh gõ | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1 | Mở kết nối (như KB-03) | `session.connect`, `client.version`, `client.kex` | Log |
| 2 | Gửi `LabOnly-2026` | `cowrie.login.success` (+ sự kiện phụ như KB-02 bước 9) | Log; transcript có dấu nhắc shell |
| 3 | `mkdir -p ~/.ssh` | `cowrie.command.input` | Log |
| 4 | `echo "ssh-ed25519 NT140-KHOA-GIA-CUA-LAB-KHONG-PHAI-KHOA-THAT nt140-lab-gia" >> ~/.ssh/authorized_keys` | `cowrie.command.input` (`input` chứa nguyên chuỗi khóa giả); `cowrie.session.file_download` có `destfile=/home/labuser/.ssh/authorized_keys`, **không có `url`** **[XM → Docker]**. Đây là ghi file trong hệ thống file giả, không phải tải qua mạng | Log |
| 5 | `cat ~/.ssh/authorized_keys` | `cowrie.command.input` | Log; transcript **[XM → Docker]**: shell giả in lại đúng dòng vừa ghi |
| 6 | `crontab -l` | `cowrie.command.input`; không có `command.failed` **[XM → Docker]** | Log; transcript in `no crontab for labuser` |
| 7 | `echo "*/10 * * * * /tmp/.nt140_lab_gia" \| crontab -` | `cowrie.command.input`; không có `command.failed` **[XM → Docker]** | Log; transcript: `crontab -` không phản hồi gì |
| 8 | `history -c` | `cowrie.command.input` | Log |
| 9 | `rm -f ~/.bash_history` | `cowrie.command.input` | Log |
| 10 | `unset HISTFILE` | `cowrie.command.input` | Log |
| 11 | `exit` | `cowrie.command.input`, `cowrie.log.closed`, `cowrie.session.closed` | Log; file TTY |
| 12 | Dòng **kết thúc** | Không có | Nhật ký |

- Ở bước 7, dấu `\|` trong bảng là ký tự `|` của lệnh. Cowrie ghi **một** `command.input` cho mỗi dòng gõ, kể cả dòng có ống `|`.
- Không bước nào phụ thuộc vào việc file giả còn ở phiên sau (lưu ý của TV1). Lệnh xóa dấu vết **không** xóa được log của Cowrie; đây chính là điểm cần chứng minh.
- `command.failed` (nếu có) là dữ liệu tốt cho bảng điểm lộ O7 (WP-13).
- **Trường đối chiếu:** chung + `input` (nội dung, thứ tự), `ttylog`.
- **Đơn vị đếm:** 1 phiên; 1 lần đăng nhập; 9 lệnh (`command.input`).
- **Minh chứng:** `KB-08_VM-A.txt`; dòng nhật ký; đoạn log; file TTY giải mã bằng `review/tai_hien/doc_tty.py`.
- **IOC mong đợi (dự kiến, H.7):** chuỗi khóa giả ở bước 4; đường dẫn `/tmp/.nt140_lab_gia` ở bước 7. Mọi IOC ghi rõ "giả của lab".
- **Đạt:** 9 `command.input` đúng nội dung và thứ tự trong 1 phiên; chuỗi khóa giả có trong `input`; có `log.closed` và `session.closed`.
- **Không đạt:** thiếu hoặc sai thứ tự lệnh; chuỗi khóa trong log bị cắt hoặc khác chuỗi đã gửi.

## KB-09 – Kiểu botnet IoT qua Telnet

- **Mục tiêu:** cho Telnet một kiểu tấn công riêng, không chỉ là bản sao của SSH: thử nhanh vài cặp tài khoản "mặc định" giả rồi chạy liền vài lệnh xem loại thiết bị, gần như không nghỉ (Q1, Q3, O6; H.6 nhóm B2 + B3; ATT&CK ứng viên T1110, T1082).
- **Chứng minh gì về honeypot:** honeypot nhận ra kiểu tấn công tự động nhắm thiết bị IoT (nhiều username "mặc định" trong một kết nối, lệnh dò kiến trúc, khoảng cách giữa các thao tác rất ngắn), khác kiểu từng bước của KB-05 và KB-03. Telnet có dữ liệu từ cả hai nguồn (KB-05 từ Host, KB-09 từ VM-A).
- **Nguồn → đích:** **VM-A** (`.10`) → VM-H `2223`.
- **Tiền điều kiện:** mục 0.5; giống KB-05, phiên chuẩn bị phải xác nhận Telnet cho thử **3 lần trong một kết nối** **[XM]**.

| Bước | Thao tác | Sự kiện mong đợi | Kiểm bằng |
| --- | --- | --- | --- |
| 0 | Dòng **bắt đầu** | Không có | Nhật ký |
| 1 | Mở Telnet tới `192.168.239.20:2223` | `cowrie.session.connect` (`protocol=telnet`, `src_ip=192.168.239.10`, `dst_port=2223`); sự kiện phụ `cowrie.telnet.option` | Log; transcript có `login:` |
| 2 | Gửi `admin` | Không có sự kiện riêng | Transcript có `Password:` |
| 3 | Gửi `IoTGia-01` | `cowrie.login.failed` (`username=admin`) | Log |
| 4 | Gửi `root` | Không có sự kiện riêng | Như bước 2 |
| 5 | Gửi `IoTGia-02` | `cowrie.login.failed` (`username=root`) | Log |
| 6 | Gửi `labuser` | Không có sự kiện riêng | Như bước 2 |
| 7 | Gửi `LabOnly-2026` | `cowrie.login.success` | Log; transcript có dấu nhắc shell |
| 8 | `uname -m` | `cowrie.command.input` | Log |
| 9 | `cat /proc/cpuinfo` | `cowrie.command.input` | Log |
| 10 | `busybox` | `cowrie.command.input`; không có `command.failed` **[XM → Docker]** | Log; transcript in `BusyBox v1.20.2 (Debian 1:1.20.0-7)`, hai phiên bản không khớp (ứng viên điểm lộ O7) |
| 11 | `exit` | `cowrie.command.input`, `cowrie.log.closed`, `cowrie.session.closed` | Log |
| 12 | Dòng **kết thúc** | Không có | Nhật ký |

- Gửi mỗi thao tác ngay khi thấy dấu nhắc, **không** nghỉ thêm (khác KB-05 nghỉ 1 s giữa lệnh).
- `root` không có trong `userdb.txt` nên bị từ chối; chỉ dùng tối đa 3 lần thử (lưu ý của TV1).
- **Trường đối chiếu:** chung + `username`, `password`, `input`, khoảng cách thời gian giữa các sự kiện.
- **Đơn vị đếm:** 1 phiên; 3 lần đăng nhập (2 thất bại, 1 thành công); 4 lệnh.
- **Minh chứng:** `KB-09_VM-A.txt`, `KB-09_VM-A.raw`.
- **Đạt:** 1 phiên Telnet từ `.10` có đúng 2 `login.failed` (`admin`, `root`), 1 `login.success`, 4 `command.input` đúng thứ tự.
- **Không đạt:** Cowrie ngắt trước lần thử thứ 3; phiên mang IP `.1`; số lần thử hoặc số lệnh khác thiết kế.

## Nhãn kỳ vọng cho đánh giá phân loại (H.6) và ATT&CK ứng viên (H.8)

Trạng thái: **dự kiến**. Chỉ dùng để đánh giá bộ phân loại sau RUN-01; mỗi mã ATT&CK chỉ được ghi vào kết quả khi có sự kiện làm căn cứ.

| Kịch bản | Nhãn H.6 kỳ vọng | ATT&CK ứng viên | Sự kiện căn cứ dự kiến |
| --- | --- | --- | --- |
| KB-06 | B2 (kiểu rải) | T1110.003 Password Spraying | 4 `login.failed`, cùng `password`, 4 `username` |
| KB-07 | B3 + thuộc tính "tự động" | T1059.004 Unix Shell; T1082 System Information Discovery; T1033 System Owner/User Discovery | `command.input` gửi kèm (`uname -a`, `whoami`, `cat /proc/cpuinfo`) |
| KB-08 | B5 | T1098.004 SSH Authorized Keys; T1053.003 Cron; T1070.003 Clear Command History | `command.input` bước 4, 7, 8–10 |
| KB-09 | B2 + B3 | T1110 Brute Force; T1082 System Information Discovery | 2 `login.failed` + `login.success` trong một phiên Telnet; `uname -m`, `cat /proc/cpuinfo` |

## KB-04 – Tải tệp vô hại từ máy trong lab (nâng cao, lượt riêng)

Chỉ làm ở **lượt riêng** (`RUN-xx+1`) khi lượt cơ bản xong, có quyền sudo trên VM-H và chứng minh được ngoại lệ firewall vẫn giữ cách ly. Thiếu một điều kiện: ghi "dự kiến", không làm.

- **Nguồn → đích:** VM-A → VM-H `2222` (đăng nhập `labuser`); từ shell giả, VM-H tải tệp từ `http://192.168.239.10:8000/`.
- **Chuẩn bị:** snapshot VM-H `truoc-KB04-TV4`; trên VM-A tạo `/tmp/kb04/nt140_kb04.txt` (văn bản vô hại), tính `sha256sum`; chạy `python3 -m http.server 8000 --bind 192.168.239.10 --directory /tmp/kb04` và ghi access log; trên VM-H thêm **đúng một** luật `ufw allow out to 192.168.239.10 port 8000 proto tcp`, kiểm `ufw status numbered`, chạy lại phép thử ra Internet (vẫn phải thất bại).
- **Thao tác:** trong shell Cowrie gõ `wget http://192.168.239.10:8000/nt140_kb04.txt`, rồi `exit`.
- **Sự kiện mong đợi:** `cowrie.command.input` (`input` là lệnh `wget`); `cowrie.session.file_download` với `url`, `shasum`, `outfile` **[XM]**, hoặc `cowrie.session.file_download.failed` **[XM]**. Tải thất bại cũng là kết quả, ghi đúng như vậy.
- **Đối chiếu:** `url`; `shasum` so với SHA-256 tính trước; tệp trong `var/lib/cowrie/downloads/`; dòng access log của `http.server`. Không lấy hash của file TTY làm hash tệp tải.
- **Dọn dẹp:** xóa luật ufw vừa thêm và xác nhận đã gỡ; tắt `http.server`; chạy lại phép kiểm cách ly.
- **Đơn vị đếm:** 1 phiên; 1 lần đăng nhập; 2 lệnh; 0 hoặc 1 sự kiện tải tệp.
