#!/usr/bin/env python3
"""Phân loại hành vi B1–B5 (H.6), bảng observable (H.7) và mapping ATT&CK có căn cứ (H.8) cho một lượt chạy.

Người viết: TV4 (AI hỗ trợ), 2026-12-14. Bản quy tắc của TV4 (WP-11). TV2 có thể cài lại vào
`analysis/` sau; khi đó phải cho cùng kết quả trên RUN-01.

Chạy ở gốc repo:
    python -I experiments/scripts/phan_loai_hanh_vi.py --processed data/processed/RUN-01 --out results/RUN-01

Chỉ đọc `sessions.csv`, `events.csv` (đầu ra của analysis.process_run), chỉ dùng thư viện chuẩn.
Quy tắc gán nhãn KHÔNG dùng cột `scenario_id`; cột này chỉ dùng ở bước đánh giá (so với nhãn kỳ vọng)
và để ghi ngữ cảnh cho observable. Ghi 4 file: behavior.csv, danh_gia_phan_loai.md, observable.csv,
attack_mapping.md. Chạy lại trên cùng đầu vào cho kết quả giống hệt từng byte.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

# ---------------------------------------------------------------- quy tắc (chốt 2026-12-14)
NGUONG_LAP = 3  # "lặp lại": >= 3 mật khẩu khác nhau cho một username, hoặc >= 3 username cho một mật khẩu
CUA_SO_GIAY = 300  # các lần đăng nhập thất bại cùng nguồn trong 5 phút được xét chung

# Lệnh khám phá (B3): so trên từng lệnh con sau khi tách ; && || |
KHAM_PHA = [
    (r"whoami\b", "T1033"), (r"id\b", "T1033"), (r"w\b", "T1033"),
    (r"uname\b", "T1082"), (r"hostname\b", "T1082"), (r"cat\s+/proc/cpuinfo\b", "T1082"),
    (r"nproc\b", "T1082"), (r"lscpu\b", "T1082"),
    (r"ifconfig\b", "T1016"), (r"ip\s+(a|addr|r|route)\b", "T1016"), (r"netstat\b", "T1016"),
    (r"ls\b", "T1083"), (r"find\b", "T1083"),
    (r"ps\b", "T1057"),
    (r"cat\s+/etc/passwd\b", "T1087.001"),
]
TAI_TEP = re.compile(r"(wget|curl|tftp)\b")
# B5: duy trì truy cập / xóa dấu vết
B5_QUY_TAC = [
    (re.compile(r">>?\s*\S*authorized_keys\b"), "T1098.004"),
    (re.compile(r"^crontab\b(?!\s+-l\b)"), "T1053.003"),  # cài/sửa cron; "crontab -l" chỉ là xem
    (re.compile(r"\bhistory\s+-c\b"), "T1070.003"),
    (re.compile(r"\brm\b.*\.bash_history\b"), "T1070.003"),
]

KY_THUAT = {
    "T1110.001": ("Brute Force: Password Guessing", "Credential Access"),
    "T1110.003": ("Brute Force: Password Spraying", "Credential Access"),
    "T1110": ("Brute Force", "Credential Access"),
    "T1033": ("System Owner/User Discovery", "Discovery"),
    "T1082": ("System Information Discovery", "Discovery"),
    "T1016": ("System Network Configuration Discovery", "Discovery"),
    "T1083": ("File and Directory Discovery", "Discovery"),
    "T1057": ("Process Discovery", "Discovery"),
    "T1087.001": ("Account Discovery: Local Account", "Discovery"),
    "T1098.004": ("Account Manipulation: SSH Authorized Keys", "Persistence, Privilege Escalation"),
    "T1053.003": ("Scheduled Task/Job: Cron", "Execution, Persistence, Privilege Escalation"),
    "T1070.003": ("Indicator Removal: Clear Command History", "Stealth"),
    "T1059.004": ("Command and Scripting Interpreter: Unix Shell", "Execution"),
    "T1105": ("Ingress Tool Transfer", "Command and Control"),
}

# Nhãn kỳ vọng theo kịch bản (H.6). KB-03 thêm B2 nếu phiên có lần đăng nhập sai.
KY_VONG = {
    "KB-01": {"B1"}, "KB-02": {"B2"}, "KB-03": {"B3"}, "KB-04": {"B4"}, "KB-05": {"B2", "B3"},
    "KB-06": {"B2"}, "KB-07": {"B3"}, "KB-08": {"B5"}, "KB-09": {"B2", "B3"},
}


def tach_lenh(cmd: str) -> list[str]:
    return [p.strip() for p in re.split(r";|&&|\|\||\|", cmd) if p.strip()]


def doc_csv(p: Path) -> list[dict]:
    with p.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(line for line in f if not line.startswith("#")))


def giay(ts: str) -> float:
    from datetime import datetime
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--processed", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    a = ap.parse_args()
    S = doc_csv(a.processed / "sessions.csv")
    E = doc_csv(a.processed / "events.csv")
    run_id = E[0]["run_id"] if E else ""
    origin = E[0]["data_origin"] if E else ""
    a.out.mkdir(parents=True, exist_ok=True)
    theo_phien = defaultdict(list)
    for e in E:
        theo_phien[e["session_id"]].append(e)

    # --- nhóm đăng nhập thất bại theo nguồn (kiểu rải / kiểu đoán)
    that_bai = [e for e in E if e["event_type"] == "cowrie.login.failed"]
    nhom_rai: dict[str, list[dict]] = {}
    nhom_doan: dict[str, list[dict]] = {}
    for e in that_bai:
        t0 = giay(e["event_time_utc"])
        cung = [x for x in that_bai if x["src_ip"] == e["src_ip"] and abs(giay(x["event_time_utc"]) - t0) <= CUA_SO_GIAY]
        rai = [x for x in cung if x["password"] == e["password"]]
        if len({x["username"] for x in rai}) >= NGUONG_LAP:
            nhom_rai[e["raw_ref"]] = rai
        doan = [x for x in cung if x["username"] == e["username"]]
        if len({x["password"] for x in doan}) >= NGUONG_LAP:
            nhom_doan[e["raw_ref"]] = doan

    ky_thuat_ref: dict[str, list[tuple[str, str, str]]] = defaultdict(list)  # T -> (session, raw_ref, mô tả)
    lenh_chua_anh_xa: Counter = Counter()
    hang = []
    for s in sorted(S, key=lambda r: r["start_utc"]):
        sid = s["session_id"]
        ev = theo_phien[sid]
        nhan, can_cu, thuoc_tinh = set(), [], []
        n_fail, n_ok = int(s["n_login_failed"]), int(s["n_login_success"])
        lenh = [e for e in ev if e["event_type"] == "cowrie.command.input"]
        if n_fail + n_ok == 0:
            nhan.add("B1")
            can_cu.append("không có login.*: " + ",".join(e["raw_ref"] for e in ev if e["event_type"] in ("cowrie.session.connect", "cowrie.session.closed")))
        if n_fail >= 1:
            nhan.add("B2")
            refs = [e["raw_ref"] for e in ev if e["event_type"] == "cowrie.login.failed"]
            can_cu.append("login.failed: " + ",".join(refs))
            if n_fail >= NGUONG_LAP:
                thuoc_tinh.append(f"lap_lai_trong_phien={n_fail}")
            if any(r in nhom_rai for r in refs):
                thuoc_tinh.append("kieu=rai_mat_khau")
            if any(r in nhom_doan for r in refs):
                thuoc_tinh.append("kieu=doan_mat_khau")
            for r in refs:
                if r in nhom_rai:
                    ky_thuat_ref["T1110.003"].append((sid, r, "một mật khẩu, nhiều username"))
                elif r in nhom_doan:
                    ky_thuat_ref["T1110.001"].append((sid, r, "một username, nhiều mật khẩu"))
                else:
                    ky_thuat_ref["T1110"].append((sid, r, "thất bại không thuộc nhóm rải/đoán"))
        for e in lenh:
            co_anh_xa = False
            if e["protocol"] in ("ssh", "telnet"):
                ky_thuat_ref["T1059.004"].append((sid, e["raw_ref"], e["command"]))
            for con in tach_lenh(e["command"]):
                for mau, t in KHAM_PHA:
                    if re.match(mau, con):
                        nhan.add("B3"); co_anh_xa = True
                        ky_thuat_ref[t].append((sid, e["raw_ref"], con))
                        break
                if TAI_TEP.match(con):
                    nhan.add("B4"); co_anh_xa = True
                    ky_thuat_ref["T1105"].append((sid, e["raw_ref"], con))
                for mau, t in B5_QUY_TAC:
                    if mau.search(con):
                        nhan.add("B5"); co_anh_xa = True
                        ky_thuat_ref[t].append((sid, e["raw_ref"], con))
                        break
            if not co_anh_xa:
                lenh_chua_anh_xa[e["command"]] += 1
        for e in ev:
            if e["event_type"] == "cowrie.session.file_download" and e["download_url"]:
                nhan.add("B4")
                ky_thuat_ref["T1105"].append((sid, e["raw_ref"], e["download_url"]))
        if "B3" in nhan:
            can_cu.append("lệnh khám phá: " + ",".join(e["raw_ref"] for e in lenh))
        if "B5" in nhan:
            can_cu.append("lệnh B5 (xem attack_mapping.md)")
        loai = {e["event_type"] for e in ev}
        if lenh and s["protocol"] == "ssh" and "cowrie.client.size" not in loai:
            thuoc_tinh.append("tu_dong=exec_khong_pty")
        hang.append({
            "session_id": sid, "src_ip": s["src_ip"], "protocol": s["protocol"], "start_utc": s["start_utc"],
            "duration_ms": s["duration_ms"], "nhan": "+".join(sorted(nhan)), "thuoc_tinh": ";".join(thuoc_tinh),
            "can_cu": " | ".join(can_cu), "scenario_id": s["scenario_id"],
        })

    # --- behavior.csv
    meta = [f"# ĐƠN VỊ ĐẾM: phiên", f"# NGUỒN DỮ LIỆU: run_id={run_id}; data_origin={origin}",
            "# SCRIPT: experiments/scripts/phan_loai_hanh_vi.py (quy tắc H.6 của TV4; không dùng scenario_id để gán nhãn)"]
    with (a.out / "behavior.csv").open("w", encoding="utf-8", newline="") as f:
        f.write("\n".join(meta) + "\n")
        w = csv.DictWriter(f, fieldnames=list(hang[0]), lineterminator="\n")
        w.writeheader(); w.writerows(hang)

    # --- đánh giá
    dong, dung = [], 0
    tp, fp, fn = Counter(), Counter(), Counter()
    for h in hang:
        kv = set(KY_VONG.get(h["scenario_id"], set()))
        if h["scenario_id"] == "KB-03" and "B2" in h["nhan"].split("+"):
            kv.add("B2")
        gan = set(h["nhan"].split("+")) - {""}
        ok = gan == kv
        dung += ok
        for b in ["B1", "B2", "B3", "B4", "B5"]:
            if b in gan and b in kv: tp[b] += 1
            elif b in gan: fp[b] += 1
            elif b in kv: fn[b] += 1
        dong.append(f"| {h['session_id']} | {h['scenario_id']} | {'+'.join(sorted(kv))} | {h['nhan']} | {h['thuoc_tinh'] or '–'} | {'đúng' if ok else '**SAI**'} |")
    md = [f"<!-- ĐƠN VỊ ĐẾM: phiên | NGUỒN DỮ LIỆU: run_id={run_id}; data_origin={origin} | SCRIPT: experiments/scripts/phan_loai_hanh_vi.py -->", "",
          f"# Đánh giá bộ phân loại hành vi bằng nhãn kịch bản – {run_id}", "",
          f"Phiên gán đúng toàn bộ tập nhãn: **{dung}/{len(hang)}**.", "",
          "| session_id | Kịch bản | Nhãn kỳ vọng (H.6) | Nhãn gán | Thuộc tính | Kết quả |", "| --- | --- | --- | --- | --- | --- |", *dong, "",
          "## Theo từng nhóm hành vi", "", "| Nhóm | Gán đúng (TP) | Gán thừa (FP) | Bỏ sót (FN) |", "| --- | --- | --- | --- |"]
    for b in ["B1", "B2", "B3", "B4", "B5"]:
        md.append(f"| {b} | {tp[b]} | {fp[b]} | {fn[b]} |")
    md += ["", "Giới hạn: quy tắc viết khi đã biết kịch bản, nên kết quả này chỉ là kiểm trên tình huống đã biết. "
           "Đánh giá khách quan hơn cần một lượt hỗn hợp mà người viết quy tắc không biết trước (H.6, việc của TV3)."]
    (a.out / "danh_gia_phan_loai.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # --- observable.csv (H.7)
    obs = defaultdict(lambda: {"t": [], "phien": set(), "kb": set(), "ref": []})
    dich_vu: dict[str, set] = defaultdict(set)

    def them(loai, gt, e, nc=""):
        o = obs[(loai, gt, nc)]
        o["t"].append(e["event_time_utc"]); o["phien"].add(e["session_id"]); o["kb"].add(e["scenario_id"]); o["ref"].append(e["raw_ref"])
    for e in E:
        et = e["event_type"]
        if et == "cowrie.session.connect":
            them("IPv4 nguồn", e["src_ip"], e)
            dich_vu[e["src_ip"]].add(f"{e['protocol']}/{e['dst_port']}")
        elif et in ("cowrie.login.failed", "cowrie.login.success"):
            them("cặp credential", f"{e['username']} / {e['password']}", e, "thành công" if et.endswith("success") else "thất bại")
        elif et == "cowrie.command.input":
            them("mẫu lệnh", e["command"], e)
        elif et == "cowrie.session.file_download":
            them("SHA-256", e["file_sha256"], e, "URL: " + e["download_url"] if e["download_url"] else "nội dung ghi bằng chuyển hướng (không tải qua mạng)")
        elif et == "cowrie.client.version" and e["client_version"]:
            them("phiên bản client SSH", e["client_version"], e)
        elif et == "cowrie.client.kex" and e["client_hassh"]:
            them("HASSH client", e["client_hassh"], e)
    thu_tu = ["IPv4 nguồn", "phiên bản client SSH", "HASSH client", "cặp credential", "mẫu lệnh", "SHA-256"]
    rows = []
    for i, (k, o) in enumerate(sorted(obs.items(), key=lambda kv: (thu_tu.index(kv[0][0]), min(kv[1]["t"]))), 1):
        loai, gt, nc = k
        if loai == "IPv4 nguồn":
            nc = f"{len(o['phien'])} phiên tới " + ", ".join(sorted(dich_vu[gt]))
        ngu_canh = f"{loai} trong {', '.join(sorted(o['kb']))}" + (f"; {nc}" if nc else "")
        rows.append({
            "ma": f"OBS-{i:03d}", "loai": loai, "gia_tri": gt, "lan_dau_utc": min(o["t"]), "lan_cuoi_utc": max(o["t"]),
            "phien_lien_quan": ";".join(sorted(o["phien"])), "so_lan": len(o["t"]), "ngu_canh": ngu_canh,
            "nguon_du_lieu": origin, "muc_tin_cay": "cao (đọc thẳng từ log gốc)", "can_cu": ",".join(o["ref"][:6]) + (" …" if len(o["ref"]) > 6 else ""),
            "danh_gia_doc_hai": "không độc hại: observable từ nguồn thử nghiệm do nhóm tạo trong lab (H.7)",
        })
    with (a.out / "observable.csv").open("w", encoding="utf-8", newline="") as f:
        f.write("\n".join(["# ĐƠN VỊ ĐẾM: observable (giá trị khác nhau); so_lan = số sự kiện", meta[1], "# SCRIPT: experiments/scripts/phan_loai_hanh_vi.py"]) + "\n")
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)

    # --- attack_mapping.md (H.8)
    md = [f"<!-- ĐƠN VỊ: kỹ thuật | NGUỒN DỮ LIỆU: run_id={run_id}; data_origin={origin} | SCRIPT: experiments/scripts/phan_loai_hanh_vi.py -->", "",
          f"# Mapping MITRE ATT&CK có căn cứ – {run_id}", "",
          "Tên kỹ thuật và tactic theo bảng H.8 của kế hoạch; TV3 đã mở lại cả 16 trang kỹ thuật trên attack.mitre.org ngày 2026-12-14 (site ghi ATT&CK v20.1): tên và tactic trùng bảng dưới, không kỹ thuật nào bị deprecated (`review/ra_soat_BG-13_bao_cao_cuoi_ky.md`). Mỗi dòng có `raw_ref` trỏ tới dòng trong "
          "`cowrie.json` của lượt chạy. Dữ liệu do nhóm tạo theo kịch bản: bảng thể hiện **phương pháp gắn hành vi với kỹ thuật**, "
          "không phải TTP của attacker thật.", "", "## 1. Kỹ thuật có căn cứ", "",
          "| Kỹ thuật | Tên | Tactic (v20.1) | Số sự kiện | Phiên | Căn cứ (`raw_ref` → lệnh/hành vi) |", "| --- | --- | --- | --- | --- | --- |"]
    for t in sorted(ky_thuat_ref, key=lambda x: (x.split(".")[0], x)):
        if t == "T1105" and not ky_thuat_ref[t]:
            continue
        ds = ky_thuat_ref[t]
        vi_du = "; ".join(f"`{r}` {m}" for _, r, m in ds[:4]) + (f"; … (+{len(ds) - 4})" if len(ds) > 4 else "")
        ten, tac = KY_THUAT[t]
        md.append(f"| {t} | {ten} | {tac} | {len(ds)} | {len({p for p, _, _ in ds})} | {vi_du} |")
    md += ["", "Ghi chú:",
           "- **T1110 (không chọn kỹ thuật con):** các lần thất bại trong một phiên Telnet không đủ mẫu (< "
           f"{NGUONG_LAP} mật khẩu cho một username, < {NGUONG_LAP} username cho một mật khẩu) để nói là đoán hay rải; theo hướng dẫn CISA, dừng ở kỹ thuật cha.",
           "- **T1059.004:** shell là giả lập (Cowrie `backend = shell`), không có trình thông dịch thật chạy lệnh.",
           "- **T1053.003:** lệnh cài cron có xuất hiện, nhưng shell giả không lưu (`crontab -l` trả `no crontab`, điểm lộ D7 ở `diem_lo.md`). "
           "Kỹ thuật vẫn gán vì đây là hành vi của phía kết nối, không phải kết quả trên máy.",
           "", "## 2. Chưa đủ căn cứ hoặc không quan sát (để riêng, không tính vào bảng trên)", "",
           "| Kỹ thuật | Lý do |", "| --- | --- |",
           "| T1078 Valid Accounts | Có đăng nhập thành công, nhưng tài khoản là tài khoản giả của honeypot; chỉ đưa vào thảo luận (H.8) |",
           "| T1595 Active Scanning | Phiên chỉ kết nối (B1) đơn lẻ trong lab không đủ căn cứ cho quét (H.8) |",
           "| T1105 Ingress Tool Transfer | " + ("Có căn cứ, xem bảng trên" if ky_thuat_ref.get("T1105") else "Không có `wget`/`curl`/`tftp` hay tải tệp có URL trong lượt này (KB-04 chưa chạy). `session.file_download` của KB-08 là nội dung ghi bằng chuyển hướng `>>`, không phải tải tệp") + " |",
           "", "## 3. Lệnh không ánh xạ vào kỹ thuật nào", "",
           "Liệt kê để thấy quy tắc không bỏ sót âm thầm. Đây là lệnh điều hướng, kiểm tra kết quả hoặc lệnh thử của kịch bản.", "",
           "| Lệnh | Số lần |", "| --- | --- |", *[f"| `{c}` | {n} |" for c, n in sorted(lenh_chua_anh_xa.items())]]
    (a.out / "attack_mapping.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{run_id}: {len(hang)} phiên, đúng {dung}/{len(hang)}; {len(rows)} observable; {len(ky_thuat_ref)} kỹ thuật có căn cứ")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
