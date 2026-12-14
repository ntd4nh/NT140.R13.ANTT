"""So từng kịch bản của RUN-TEST-DOCKER-01 với các phiên nguồn VM-A (192.168.239.10) của RUN-01 (TV3, WP-09).

Chạy ở gốc repo: python -I review/tai_hien/so_voi_RUN-01.py
Đọc data/processed/RUN-01/ và evidence/run_test_docker_2026-12-14/processed/; chỉ đọc file.
"""
import csv,collections,sys
sys.stdout.reconfigure(encoding="utf-8")
def per_kb(sess_csv, ev_csv, only_src=None):
    S=list(csv.DictReader(open(sess_csv,encoding="utf-8")))
    E=list(csv.DictReader(open(ev_csv,encoding="utf-8")))
    keep={s["session_id"] for s in S if only_src is None or s["src_ip"]==only_src}
    out=collections.defaultdict(collections.Counter); cmds=collections.defaultdict(list)
    for s in S:
        if s["session_id"] in keep:
            d=out[s["scenario_id"]]; d["phien"]+=1; d["login_failed"]+=int(s["n_login_failed"]); d["login_success"]+=int(s["n_login_success"]); d["lenh"]+=int(s["n_commands"])
    for e in E:
        if e["session_id"] in keep:
            out[e["scenario_id"]]["su_kien"]+=1
            if e["event_type"]=="cowrie.command.input": cmds[e["scenario_id"]].append(e["command"])
    sup=collections.Counter(e["command_supported"] for e in E if e["session_id"] in keep and e["event_type"]=="cowrie.command.input")
    return out,cmds,sup
a,ca,sa=per_kb("data/processed/RUN-01/sessions.csv","data/processed/RUN-01/events.csv","192.168.239.10")
b,cb,sb=per_kb("evidence/run_test_docker_2026-12-14/processed/sessions.csv","evidence/run_test_docker_2026-12-14/processed/events.csv")
cols=["phien","su_kien","login_failed","login_success","lenh"]
print("So RUN-TEST-DOCKER-01 với RUN-01 (chỉ phiên nguồn VM-A 192.168.239.10). Mỗi ô: RUN-01 / RUN-TEST")
print("| KB | "+" | ".join(cols)+" | Danh sách lệnh giống, cùng thứ tự |")
print("|"+" --- |"*(len(cols)+2))
ta=collections.Counter(); tb=collections.Counter(); lech=0
for k in sorted(set(a)|set(b)):
    cells=[]
    for c in cols:
        x,y=a[k][c],b[k][c]; ta[c]+=x; tb[c]+=y
        cells.append(f"{x} / {y}"+("" if x==y else " **LỆCH**")); lech+= x!=y
    same=ca[k]==cb[k]; lech+= not same
    print(f"| {k} | "+" | ".join(cells)+f" | {'có' if same else '**KHÔNG**'} |")
print("| Tổng | "+" | ".join(f"{ta[c]} / {tb[c]}" for c in cols)+" | |")
print("command_supported RUN-01:",dict(sa)); print("command_supported RUN-TEST:",dict(sb))
print("Số ô lệch:",lech)
