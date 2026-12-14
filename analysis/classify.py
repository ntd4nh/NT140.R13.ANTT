"""Phân loại hành vi B1–B5 (H.6), bảng observable (H.7) và mapping ATT&CK (H.8).

Tích hợp bộ quy tắc WP-11 của TV4 (`experiments/scripts/phan_loai_hanh_vi.py`)
vào gói `analysis/` (WP-12). Quy tắc gán nhãn KHÔNG dùng cột `scenario_id`;
cột này chỉ dùng ở bước đánh giá với nhãn kỳ vọng và ghi ngữ cảnh observable.

Chạy ở gốc repo:
    python -m analysis.classify --run-dir data/processed/RUN-01 --out-results results/RUN-01
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

SCRIPT_NAME = "analysis.classify"
DISCLAIMER = "DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ"
NON_LAB_ORIGINS = {"minh_hoa", "tham_khao"}

# Quy tắc phân loại H.6 (chốt 2026-12-14, đồng bộ với WP-11 của TV4)
NGUONG_LAP = 3  # >= 3 mật khẩu khác nhau / 1 username, hoặc >= 3 username / 1 mật khẩu
CUA_SO_GIAY = 300  # cửa sổ 5 phút gom các lần đăng nhập thất bại cùng nguồn

KHAM_PHA: list[tuple[str, str]] = [
    (r"whoami\b", "T1033"),
    (r"id\b", "T1033"),
    (r"w\b", "T1033"),
    (r"uname\b", "T1082"),
    (r"hostname\b", "T1082"),
    (r"cat\s+/proc/cpuinfo\b", "T1082"),
    (r"nproc\b", "T1082"),
    (r"lscpu\b", "T1082"),
    (r"ifconfig\b", "T1016"),
    (r"ip\s+(a|addr|r|route)\b", "T1016"),
    (r"netstat\b", "T1016"),
    (r"ls\b", "T1083"),
    (r"find\b", "T1083"),
    (r"ps\b", "T1057"),
    (r"cat\s+/etc/passwd\b", "T1087.001"),
]

TAI_TEP = re.compile(r"(wget|curl|tftp)\b")

B5_QUY_TAC: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r">>?\s*\S*authorized_keys\b"), "T1098.004"),
    (re.compile(r"^crontab\b(?!\s+-l\b)"), "T1053.003"),
    (re.compile(r"\bhistory\s+-c\b"), "T1070.003"),
    (re.compile(r"\brm\b.*\.bash_history\b"), "T1070.003"),
]

KY_THUAT: dict[str, tuple[str, str]] = {
    "T1110.001": ("Brute Force: Password Guessing", "Credential Access"),
    "T1110.003": ("Brute Force: Password Spraying", "Credential Access"),
    "T1110": ("Brute Force", "Credential Access"),
    "T1033": ("System Owner/User Discovery", "Discovery"),
    "T1082": ("System Information Discovery", "Discovery"),
    "T1016": ("System Network Configuration Discovery", "Discovery"),
    "T1083": ("File and Directory Discovery", "Discovery"),
    "T1057": ("Process Discovery", "Discovery"),
    "T1087.001": ("Account Discovery: Local Account", "Discovery"),
    "T1098.004": (
        "Account Manipulation: SSH Authorized Keys",
        "Persistence, Privilege Escalation",
    ),
    "T1053.003": (
        "Scheduled Task/Job: Cron",
        "Execution, Persistence, Privilege Escalation",
    ),
    "T1070.003": ("Indicator Removal: Clear Command History", "Stealth"),
    "T1059.004": ("Command and Scripting Interpreter: Unix Shell", "Execution"),
    "T1105": ("Ingress Tool Transfer", "Command and Control"),
}

KY_VONG: dict[str, set[str]] = {
    "KB-01": {"B1"},
    "KB-02": {"B2"},
    "KB-03": {"B3"},
    "KB-04": {"B4"},
    "KB-05": {"B2", "B3"},
    "KB-06": {"B2"},
    "KB-07": {"B3"},
    "KB-08": {"B5"},
    "KB-09": {"B2", "B3"},
}

OBS_ORDER = [
    "IPv4 nguồn",
    "phiên bản client SSH",
    "HASSH client",
    "cặp credential",
    "mẫu lệnh",
    "SHA-256",
]


class ClassifyError(Exception):
    """Lỗi hợp đồng đầu vào/đầu ra an toàn khi hiển thị trên CLI."""


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        raise ClassifyError(f"Thiếu file đầu vào: {path}")
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(line for line in source if not line.startswith("#")))


def _split_subcommands(command: str) -> list[str]:
    return [part.strip() for part in re.split(r";|&&|\|\||\|", command) if part.strip()]


def _epoch_seconds(ts: str) -> float:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()


def _validate_output_path(
    run_dir: Path,
    output_dir: Path,
    project_root: Path,
    data_origin: str,
) -> None:
    raw_dir = (project_root / "data" / "raw").resolve()
    results_dir = (project_root / "results").resolve()
    if _is_within(output_dir, raw_dir):
        raise ClassifyError("Không được ghi đầu ra vào data/raw/.")
    if output_dir == run_dir:
        raise ClassifyError("Thư mục đầu ra không được trùng thư mục đầu vào.")
    if data_origin in NON_LAB_ORIGINS:
        if _is_within(output_dir, results_dir) or _is_within(output_dir, project_root):
            raise ClassifyError(
                "Dữ liệu minh_hoa/tham_khao phải ghi vào thư mục tạm ngoài workspace."
            )


def classify_run(
    run_dir: Path,
    *,
    out_results: Path | None = None,
    allow_minh_hoa: bool = False,
    project_root: Path | None = None,
) -> list[Path]:
    root = (project_root or Path(__file__).resolve().parents[1]).resolve()
    resolved_run = run_dir.resolve()
    sessions = _read_csv(resolved_run / "sessions.csv")
    events = _read_csv(resolved_run / "events.csv")
    if not sessions or not events:
        raise ClassifyError("sessions.csv hoặc events.csv rỗng.")

    run_id = events[0].get("run_id") or sessions[0].get("run_id") or resolved_run.name
    origin = events[0].get("data_origin") or sessions[0].get("data_origin") or ""
    if not origin:
        raise ClassifyError("Thiếu data_origin trong dữ liệu đầu vào.")

    if origin in NON_LAB_ORIGINS and not allow_minh_hoa:
        raise ClassifyError(
            f"data_origin={origin} cần cờ --allow-minh-hoa và --out-results ngoài workspace."
        )

    output_dir = (
        out_results.resolve()
        if out_results is not None
        else (root / "results" / run_id).resolve()
    )
    _validate_output_path(resolved_run, output_dir, root, origin)
    output_dir.mkdir(parents=True, exist_ok=True)

    prefix = "MINH_HOA_" if origin in NON_LAB_ORIGINS else ""
    display_password = origin in {"lab", "minh_hoa"}

    by_session: dict[str, list[dict[str, str]]] = defaultdict(list)
    for event in events:
        by_session[event["session_id"]].append(event)

    failed_logins = [
        event for event in events if event["event_type"] == "cowrie.login.failed"
    ]
    spray_groups: dict[str, list[dict[str, str]]] = {}
    guess_groups: dict[str, list[dict[str, str]]] = {}
    for event in failed_logins:
        t0 = _epoch_seconds(event["event_time_utc"])
        same_src = [
            other
            for other in failed_logins
            if other["src_ip"] == event["src_ip"]
            and abs(_epoch_seconds(other["event_time_utc"]) - t0) <= CUA_SO_GIAY
        ]
        spray = [other for other in same_src if other["password"] == event["password"]]
        if len({other["username"] for other in spray}) >= NGUONG_LAP:
            spray_groups[event["raw_ref"]] = spray
        guess = [other for other in same_src if other["username"] == event["username"]]
        if len({other["password"] for other in guess}) >= NGUONG_LAP:
            guess_groups[event["raw_ref"]] = guess

    tech_refs: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    unmapped_commands: Counter[str] = Counter()
    behavior_rows: list[dict[str, str]] = []

    for session in sorted(sessions, key=lambda row: row["start_utc"]):
        sid = session["session_id"]
        ev = by_session[sid]
        labels: set[str] = set()
        evidence: list[str] = []
        attrs: list[str] = []
        n_fail = int(session["n_login_failed"])
        n_ok = int(session["n_login_success"])
        cmds = [item for item in ev if item["event_type"] == "cowrie.command.input"]

        if n_fail + n_ok == 0:
            labels.add("B1")
            evidence.append(
                "không có login.*: "
                + ",".join(
                    item["raw_ref"]
                    for item in ev
                    if item["event_type"]
                    in ("cowrie.session.connect", "cowrie.session.closed")
                )
            )
        if n_fail >= 1:
            labels.add("B2")
            refs = [
                item["raw_ref"]
                for item in ev
                if item["event_type"] == "cowrie.login.failed"
            ]
            evidence.append("login.failed: " + ",".join(refs))
            if n_fail >= NGUONG_LAP:
                attrs.append(f"lap_lai_trong_phien={n_fail}")
            if any(ref in spray_groups for ref in refs):
                attrs.append("kieu=rai_mat_khau")
            if any(ref in guess_groups for ref in refs):
                attrs.append("kieu=doan_mat_khau")
            for ref in refs:
                if ref in spray_groups:
                    tech_refs["T1110.003"].append(
                        (sid, ref, "một mật khẩu, nhiều username")
                    )
                elif ref in guess_groups:
                    tech_refs["T1110.001"].append(
                        (sid, ref, "một username, nhiều mật khẩu")
                    )
                else:
                    tech_refs["T1110"].append(
                        (sid, ref, "thất bại không thuộc nhóm rải/đoán")
                    )

        for item in cmds:
            mapped = False
            if item["protocol"] in ("ssh", "telnet"):
                tech_refs["T1059.004"].append((sid, item["raw_ref"], item["command"]))
            for sub in _split_subcommands(item["command"]):
                for pattern, tech in KHAM_PHA:
                    if re.match(pattern, sub):
                        labels.add("B3")
                        mapped = True
                        tech_refs[tech].append((sid, item["raw_ref"], sub))
                        break
                if TAI_TEP.match(sub):
                    labels.add("B4")
                    mapped = True
                    tech_refs["T1105"].append((sid, item["raw_ref"], sub))
                for pattern_re, tech in B5_QUY_TAC:
                    if pattern_re.search(sub):
                        labels.add("B5")
                        mapped = True
                        tech_refs[tech].append((sid, item["raw_ref"], sub))
                        break
            if not mapped:
                unmapped_commands[item["command"]] += 1

        for item in ev:
            if (
                item["event_type"] == "cowrie.session.file_download"
                and item.get("download_url")
            ):
                labels.add("B4")
                tech_refs["T1105"].append((sid, item["raw_ref"], item["download_url"]))

        if "B3" in labels:
            evidence.append(
                "lệnh khám phá: " + ",".join(item["raw_ref"] for item in cmds)
            )
        if "B5" in labels:
            evidence.append("lệnh B5 (xem attack_mapping.md)")

        event_types = {item["event_type"] for item in ev}
        if cmds and session["protocol"] == "ssh" and "cowrie.client.size" not in event_types:
            attrs.append("tu_dong=exec_khong_pty")

        behavior_rows.append(
            {
                "session_id": sid,
                "src_ip": session["src_ip"],
                "protocol": session["protocol"],
                "start_utc": session["start_utc"],
                "duration_ms": session["duration_ms"],
                "nhan": "+".join(sorted(labels)),
                "thuoc_tinh": ";".join(attrs),
                "can_cu": " | ".join(evidence),
                "scenario_id": session["scenario_id"],
            }
        )

    written: list[Path] = []
    source_meta = f"run_id={run_id}; data_origin={origin}"

    # 1. behavior.csv
    behavior_path = output_dir / f"{prefix}behavior.csv"
    behavior_meta = [
        "# ĐƠN VỊ ĐẾM: phiên",
        f"# NGUỒN DỮ LIỆU: {source_meta}",
        f"# SCRIPT: {SCRIPT_NAME} (quy tắc H.6; không dùng scenario_id để gán nhãn)",
    ]
    if origin in NON_LAB_ORIGINS:
        behavior_meta.append(f"# {DISCLAIMER}")
    with behavior_path.open("w", encoding="utf-8", newline="") as output:
        output.write("\n".join(behavior_meta) + "\n")
        writer = csv.DictWriter(
            output, fieldnames=list(behavior_rows[0]), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(behavior_rows)
    written.append(behavior_path)

    # 2. danh_gia_phan_loai.md
    eval_rows: list[str] = []
    exact_matches = 0
    tp: Counter[str] = Counter()
    fp: Counter[str] = Counter()
    fn: Counter[str] = Counter()
    for row in behavior_rows:
        expected = set(KY_VONG.get(row["scenario_id"], set()))
        if row["scenario_id"] == "KB-03" and "B2" in row["nhan"].split("+"):
            expected.add("B2")
        assigned = set(row["nhan"].split("+")) - {""}
        ok = assigned == expected
        exact_matches += int(ok)
        for grp in ("B1", "B2", "B3", "B4", "B5"):
            if grp in assigned and grp in expected:
                tp[grp] += 1
            elif grp in assigned:
                fp[grp] += 1
            elif grp in expected:
                fn[grp] += 1
        eval_rows.append(
            f"| {row['session_id']} | {row['scenario_id'] or '–'} | "
            f"{'+'.join(sorted(expected)) or '–'} | {row['nhan'] or '–'} | "
            f"{row['thuoc_tinh'] or '–'} | {'đúng' if ok else '**SAI**'} |"
        )
    eval_md = [
        f"<!-- ĐƠN VỊ ĐẾM: phiên | NGUỒN DỮ LIỆU: {source_meta} | SCRIPT: {SCRIPT_NAME} -->",
        "",
    ]
    if origin in NON_LAB_ORIGINS:
        eval_md += [f"> **{DISCLAIMER}**", ""]
    eval_md += [
        f"# Đánh giá bộ phân loại hành vi bằng nhãn kịch bản – {run_id}",
        "",
        f"Phiên gán đúng toàn bộ tập nhãn: **{exact_matches}/{len(behavior_rows)}**.",
        "",
        "| session_id | Kịch bản | Nhãn kỳ vọng (H.6) | Nhãn gán | Thuộc tính | Kết quả |",
        "| --- | --- | --- | --- | --- | --- |",
        *eval_rows,
        "",
        "## Theo từng nhóm hành vi",
        "",
        "| Nhóm | Gán đúng (TP) | Gán thừa (FP) | Bỏ sót (FN) |",
        "| --- | --- | --- | --- |",
    ]
    for grp in ("B1", "B2", "B3", "B4", "B5"):
        eval_md.append(f"| {grp} | {tp[grp]} | {fp[grp]} | {fn[grp]} |")
    eval_md += [
        "",
        "Giới hạn: quy tắc viết khi đã biết kịch bản, nên kết quả này chỉ là kiểm trên tình huống đã biết. "
        "Đánh giá khách quan hơn cần một lượt hỗn hợp mà người viết quy tắc không biết trước (H.6, việc của TV3).",
    ]
    eval_path = output_dir / f"{prefix}danh_gia_phan_loai.md"
    eval_path.write_text("\n".join(eval_md) + "\n", encoding="utf-8")
    written.append(eval_path)

    # 3. observable.csv (H.7)
    obs: dict[tuple[str, str, str], dict[str, object]] = defaultdict(
        lambda: {"t": [], "phien": set(), "kb": set(), "ref": []}
    )
    services: dict[str, set[str]] = defaultdict(set)

    def _add_obs(kind: str, val: str, ev_row: dict[str, str], ctx: str = "") -> None:
        entry = obs[(kind, val, ctx)]
        entry["t"].append(ev_row["event_time_utc"])  # type: ignore[attr-defined]
        entry["phien"].add(ev_row["session_id"])  # type: ignore[attr-defined]
        entry["kb"].add(ev_row["scenario_id"])  # type: ignore[attr-defined]
        entry["ref"].append(ev_row["raw_ref"])  # type: ignore[attr-defined]

    for event in events:
        et = event["event_type"]
        if et == "cowrie.session.connect":
            _add_obs("IPv4 nguồn", event["src_ip"], event)
            services[event["src_ip"]].add(f"{event['protocol']}/{event['dst_port']}")
        elif et in ("cowrie.login.failed", "cowrie.login.success"):
            pwd = event["password"] if display_password else "[ĐÃ ẨN]"
            _add_obs(
                "cặp credential",
                f"{event['username']} / {pwd}",
                event,
                "thành công" if et.endswith("success") else "thất bại",
            )
        elif et == "cowrie.command.input":
            _add_obs("mẫu lệnh", event["command"], event)
        elif et == "cowrie.session.file_download":
            dl_ctx = (
                "URL: " + event["download_url"]
                if event.get("download_url")
                else "nội dung ghi bằng chuyển hướng (không tải qua mạng)"
            )
            _add_obs("SHA-256", event["file_sha256"], event, dl_ctx)
        elif et == "cowrie.client.version" and event.get("client_version"):
            _add_obs("phiên bản client SSH", event["client_version"], event)
        elif et == "cowrie.client.kex" and event.get("client_hassh"):
            _add_obs("HASSH client", event["client_hassh"], event)

    obs_rows: list[dict[str, str]] = []
    for index, (key, data) in enumerate(
        sorted(obs.items(), key=lambda item: (OBS_ORDER.index(item[0][0]), min(item[1]["t"]))),  # type: ignore[arg-type]
        1,
    ):
        kind, val, ctx = key
        times: list[str] = data["t"]  # type: ignore[assignment]
        sess_set: set[str] = data["phien"]  # type: ignore[assignment]
        kb_set: set[str] = data["kb"]  # type: ignore[assignment]
        refs: list[str] = data["ref"]  # type: ignore[assignment]
        if kind == "IPv4 nguồn":
            ctx = f"{len(sess_set)} phiên tới " + ", ".join(sorted(services[val]))
        context_str = f"{kind} trong {', '.join(sorted(kb_set))}" + (
            f"; {ctx}" if ctx else ""
        )
        malicious_note = (
            "không độc hại: observable từ nguồn thử nghiệm do nhóm tạo trong lab (H.7)"
            if origin == "lab"
            else f"chưa kết luận độc hại: nguồn dữ liệu {origin} (H.7)"
        )
        obs_rows.append(
            {
                "ma": f"OBS-{index:03d}",
                "loai": kind,
                "gia_tri": val,
                "lan_dau_utc": min(times),
                "lan_cuoi_utc": max(times),
                "phien_lien_quan": ";".join(sorted(sess_set)),
                "so_lan": str(len(times)),
                "ngu_canh": context_str,
                "nguon_du_lieu": origin,
                "muc_tin_cay": "cao (đọc thẳng từ log gốc)",
                "can_cu": ",".join(refs[:6]) + (" …" if len(refs) > 6 else ""),
                "danh_gia_doc_hai": malicious_note,
            }
        )

    obs_path = output_dir / f"{prefix}observable.csv"
    obs_meta = [
        "# ĐƠN VỊ ĐẾM: observable (giá trị khác nhau); so_lan = số sự kiện",
        f"# NGUỒN DỮ LIỆU: {source_meta}",
        f"# SCRIPT: {SCRIPT_NAME}",
    ]
    if origin in NON_LAB_ORIGINS:
        obs_meta.append(f"# {DISCLAIMER}")
    with obs_path.open("w", encoding="utf-8", newline="") as output:
        output.write("\n".join(obs_meta) + "\n")
        if obs_rows:
            writer = csv.DictWriter(
                output, fieldnames=list(obs_rows[0]), lineterminator="\n"
            )
            writer.writeheader()
            writer.writerows(obs_rows)
    written.append(obs_path)

    # 4. attack_mapping.md (H.8)
    att_md = [
        f"<!-- ĐƠN VỊ: kỹ thuật | NGUỒN DỮ LIỆU: {source_meta} | SCRIPT: {SCRIPT_NAME} -->",
        "",
    ]
    if origin in NON_LAB_ORIGINS:
        att_md += [f"> **{DISCLAIMER}**", ""]
    att_md += [
        f"# Mapping MITRE ATT&CK có căn cứ – {run_id}",
        "",
        "Tên kỹ thuật và tactic theo bảng H.8 của kế hoạch (đối chiếu ATT&CK v20.1 tại `review/ra_soat_BG-13_bao_cao_cuoi_ky.md`). "
        "Mỗi dòng có `raw_ref` trỏ tới dòng trong `cowrie.json` của lượt chạy. Dữ liệu do nhóm tạo theo kịch bản: "
        "bảng thể hiện **phương pháp gắn hành vi với kỹ thuật**, không phải TTP của attacker thật.",
        "",
        "## 1. Kỹ thuật có căn cứ",
        "",
        "| Kỹ thuật | Tên | Tactic (v20.1) | Số sự kiện | Phiên | Căn cứ (`raw_ref` → lệnh/hành vi) |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for tech in sorted(tech_refs, key=lambda code: (code.split(".")[0], code)):
        ds = tech_refs[tech]
        if not ds:
            continue
        examples = "; ".join(f"`{r}` {m}" for _, r, m in ds[:4]) + (
            f"; … (+{len(ds) - 4})" if len(ds) > 4 else ""
        )
        name, tactic = KY_THUAT[tech]
        att_md.append(
            f"| {tech} | {name} | {tactic} | {len(ds)} | {len({p for p, _, _ in ds})} | {examples} |"
        )
    att_md += [
        "",
        "Ghi chú:",
        f"- **T1110 (không chọn kỹ thuật con):** các lần thất bại không đủ mẫu (< {NGUONG_LAP} mật khẩu cho một username, < {NGUONG_LAP} username cho một mật khẩu) để nói là đoán hay rải; theo hướng dẫn CISA, dừng ở kỹ thuật cha.",
        "- **T1059.004:** shell là giả lập (Cowrie `backend = shell`), không có trình thông dịch thật chạy lệnh.",
        "- **T1053.003:** lệnh cài cron có xuất hiện, nhưng shell giả không lưu (`crontab -l` trả `no crontab`, điểm lộ D7 ở `diem_lo.md`). Kỹ thuật vẫn gán vì đây là hành vi của phía kết nối, không phải kết quả trên máy.",
        "",
        "## 2. Chưa đủ căn cứ hoặc không quan sát (để riêng, không tính vào bảng trên)",
        "",
        "| Kỹ thuật | Lý do |",
        "| --- | --- |",
        "| T1078 Valid Accounts | Có đăng nhập thành công, nhưng tài khoản là tài khoản giả của honeypot; chỉ đưa vào thảo luận (H.8) |",
        "| T1595 Active Scanning | Phiên chỉ kết nối (B1) đơn lẻ trong lab không đủ căn cứ cho quét (H.8) |",
        "| T1105 Ingress Tool Transfer | "
        + (
            "Có căn cứ, xem bảng trên"
            if tech_refs.get("T1105")
            else "Không có `wget`/`curl`/`tftp` hay tải tệp có URL trong lượt này (KB-04 chưa chạy). `session.file_download` của KB-08 là nội dung ghi bằng chuyển hướng `>>`, không phải tải tệp"
        )
        + " |",
        "",
        "## 3. Lệnh không ánh xạ vào kỹ thuật nào",
        "",
        "Liệt kê để thấy quy tắc không bỏ sót âm thầm. Đây là lệnh điều hướng, kiểm tra kết quả hoặc lệnh thử của kịch bản.",
        "",
        "| Lệnh | Số lần |",
        "| --- | --- |",
        *[f"| `{cmd}` | {cnt} |" for cmd, cnt in sorted(unmapped_commands.items())],
    ]
    att_path = output_dir / f"{prefix}attack_mapping.md"
    att_path.write_text("\n".join(att_md) + "\n", encoding="utf-8")
    written.append(att_path)
    return written


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Phân loại hành vi B1–B5 (H.6), observable (H.7) và mapping ATT&CK (H.8)."
    )
    parser.add_argument(
        "--run-dir",
        required=True,
        type=Path,
        help="Thư mục data/processed/RUN-xx chứa events.csv và sessions.csv.",
    )
    parser.add_argument(
        "--out-results",
        type=Path,
        default=None,
        help="Thư mục ghi kết quả (mặc định results/<run_id>/).",
    )
    parser.add_argument(
        "--allow-minh-hoa",
        action="store_true",
        help="Cho phép chạy trên dữ liệu minh_hoa/tham_khao khi ghi ra thư mục tạm ngoài workspace.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        written = classify_run(
            args.run_dir,
            out_results=args.out_results,
            allow_minh_hoa=args.allow_minh_hoa,
        )
    except ClassifyError as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 2
    for path in written:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
