"""TV3 rà soát BG-13: tính lại từ file nguồn mọi con số trong report/bao_cao_cuoi_ky.md và results/RUN-01/nhan_xet.md.

Chạy ở gốc repo: python -I review/tai_hien/kiem_so_bao_cao_cuoi_ky.py
Chỉ đọc file. Mỗi dòng in: KHỚP/LỆCH | khẳng định | giá trị báo cáo | giá trị tính lại.
"""
import csv, json, statistics, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
def rd(p): return list(csv.DictReader(l for l in open(p, encoding="utf-8-sig") if not l.startswith("#")))
raw = [json.loads(l) for l in open("data/raw/RUN-01/cowrie.json", encoding="utf-8")]
S = rd("data/processed/RUN-01/sessions.csv"); E = rd("data/processed/RUN-01/events.csv")
DC = rd("experiments/doi_chieu_RUN-01.csv"); NK = [r for r in rd("experiments/nhat_ky_thu_nghiem.csv") if r["run_id"] == "RUN-01"]
O6s = rd("results/RUN-01/O6_sessions_by_source_protocol.csv"); O6l = rd("results/RUN-01/O6_logins_by_source_protocol.csv")
O3c = rd("results/RUN-01/O3_commands.csv"); O3l = rd("results/RUN-01/O3_logins.csv")
OBS = rd("results/RUN-01/observable.csv"); BEH = rd("results/RUN-01/behavior.csv")
ev = Counter(e["eventid"] for e in raw)
lech = 0
def k(mo_ta, bao_cao, tinh):
    global lech
    ok = str(bao_cao) == str(tinh); lech += not ok
    print(f"{'KHỚP' if ok else 'LỆCH'} | {mo_ta} | {bao_cao} | {tinh}")
k("số dòng JSON", 121, len(raw))
k("số kịch bản khác nhau trên honeypot (sau sửa 2026-12-15)", 8, len({x["scenario_id"] for x in S}))
k("lượt chạy kịch bản (KB, nguồn)", 9, len({(x["scenario_id"], x["src_ip"]) for x in S}))
k("số phiên", 13, len({e['session'] for e in raw}))
k("phiên từ VM-A / host", "11/2", f"{sum(s['src_ip']=='192.168.239.10' for s in S)}/{sum(s['src_ip']=='192.168.239.1' for s in S)}")
k("phiên SSH / Telnet", "11/2", f"{sum(s['protocol']=='ssh' for s in S)}/{sum(s['protocol']=='telnet' for s in S)}")
k("login thất bại / thành công", "13/6", f"{ev['cowrie.login.failed']}/{ev['cowrie.login.success']}")
k("lệnh command.input", 27, ev["cowrie.command.input"])
k("command.failed", 1, ev["cowrie.command.failed"])
k("tổng O3 lệnh", 27, sum(int(r["command_count"]) for r in O3c))
k("số dòng TTY (log.closed)", 6, ev["cowrie.log.closed"])
for n, v in [("session.connect",13),("session.closed",13),("client.version",11),("client.kex",11),("session.params",6),("telnet.option",6),("client.var",4),("client.size",3),("session.file_download",1)]:
    k(f"sự kiện {n}", v, ev["cowrie."+n])
o6 = {(r["src_ip"], r["protocol"]): (r["session_count"],) for r in O6s}
for r in O6l: o6[(r["src_ip"], r["protocol"])] += (r["login_attempt_count"],)
k("O6 .10 ssh phiên/lần ĐN", "10/13", "/".join(o6[("192.168.239.10","ssh")]))
k("O6 .10 telnet", "1/3", "/".join(o6[("192.168.239.10","telnet")]))
k("O6 .1 ssh", "1/0", "/".join(o6[("192.168.239.1","ssh")]))
k("O6 .1 telnet", "1/3", "/".join(o6[("192.168.239.1","telnet")]))
k("labuser/LabOnly-2026 thành công", 6, sum(int(r["login_count"]) for r in O3l if r["username"]=="labuser" and r["password"]=="LabOnly-2026"))
k("số cặp thất bại khác nhau", 13, sum(1 for r in O3l if r["login_result"]=="failed"))
k("dòng nhật ký RUN-01", 91, len(NK))
st = Counter(r["trang_thai"] for r in DC)
k("đối chiếu khop/khong_co/khong_khop/mo_ho", "100/26/0/0", f"{st['khop']}/{st['khong_co_su_kien_rieng']}/{st['khong_khop']}/{st['mo_ho']}")
l = [abs(float(r["lech_giay"])) for r in DC if r["lech_giay"]]
k("trung vị lệch (s)", 0.014, round(statistics.median(l), 3))
k("lệch lớn nhất (s)", 8.58, max(l))
k("lệch lớn nhất trừ file_download (s)", 0.267, max(abs(float(r["lech_giay"])) for r in DC if r["lech_giay"] and r["eventid"]!="cowrie.session.file_download"))
kb03 = [e for e in E if e["session_id"]=="721079319abc"]
k("KB-03 duration_ms", 16213, [s["duration_ms"] for s in S if s["session_id"]=="721079319abc"][0])
from datetime import datetime
t = [datetime.fromisoformat(e["event_time_utc"].replace("Z","+00:00")).timestamp() for e in kb03 if e["event_type"]=="cowrie.command.input"]
g = [b-a for a,b in zip(t,t[1:])]
k("KB-03 khoảng cách lệnh (s)", "1.41–1.44", f"{min(g):.2f}–{max(g):.2f}")
k("O4 KB-03 số sự kiện (TV2 mục 4, sau sửa)", 21, len(rd("results/RUN-01/O4_timeline.csv")))
k("O3 số gốc lệnh khác nhau", 16, len(O3c))
k("SHA256SUMS RUN-01 số file", 10, sum(1 for _ in open("data/raw/RUN-01/SHA256SUMS", encoding="utf-8")))
k("số observable", 41, len(OBS))
k("observable theo loại (IP/ver/HASSH/cred/lệnh/sha)", "2/2/2/14/20/1", "/".join(str(sum(o["loai"]==x for o in OBS)) for x in ["IPv4 nguồn","phiên bản client SSH","HASSH client","cặp credential","mẫu lệnh","SHA-256"]))
hassh = [o for o in OBS if o["loai"]=="HASSH client" and o["gia_tri"].startswith("aae6b960")]
k("HASSH aae6b960 số lần", 10, hassh[0]["so_lan"] if hassh else "không có")
lab = Counter(x for b in BEH for x in b["nhan"].split("+"))
k("nhãn B1/B2/B3/B4/B5", "2/8/4/0/1", "/".join(str(lab[x]) for x in ["B1","B2","B3","B4","B5"]))
print(f"\nTổng số khẳng định lệch: {lech}")
