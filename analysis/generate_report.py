"""Tự sinh Security Report theo mẫu H.9 từ thư mục `results/<RUN-ID>/` (WP-12).

Mọi số liệu đều đọc trực tiếp từ các bảng CSV/Markdown trong `results/<RUN-ID>/`
(O1, O2, O3, O4, O6, behavior.csv, observable.csv, attack_mapping.md, diem_lo.md),
không gõ tay số liệu và không ghi thời điểm chạy để bảo đảm tái lập từng byte.

Chạy ở gốc repo:
    python -m analysis.generate_report --results-dir results/RUN-01 --out-report report/security_report.md
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

SCRIPT_NAME = "analysis.generate_report"
DISCLAIMER = "DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ"
NON_LAB_ORIGINS = {"minh_hoa", "tham_khao"}


class ReportError(Exception):
    """Lỗi đầu vào/đầu ra khi tự sinh security report."""


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _read_csv_with_meta(path: Path) -> tuple[dict[str, str], list[dict[str, str]]]:
    if not path.is_file():
        raise ReportError(f"Thiếu file đầu vào bắt buộc: {path}")
    meta: dict[str, str] = {}
    data_lines: list[str] = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line in source:
            if line.startswith("#"):
                m_run = re.search(r"run_id=([^;\s]+)", line)
                if m_run:
                    meta["run_id"] = m_run.group(1)
                m_orig = re.search(r"data_origin=([^;\s]+)", line)
                if m_orig:
                    meta["data_origin"] = m_orig.group(1)
            else:
                data_lines.append(line)
    rows = list(csv.DictReader(data_lines))
    return meta, rows


def _extract_markdown_section(text: str, heading: str) -> list[str]:
    lines = text.splitlines()
    out: list[str] = []
    capture = False
    for line in lines:
        if line.strip() == heading:
            capture = True
            continue
        if capture and line.startswith("## "):
            break
        if capture:
            out.append(line)
    while out and not out[0].strip():
        out.pop(0)
    while out and not out[-1].strip():
        out.pop()
    return out


def _validate_output_path(
    out_report: Path,
    project_root: Path,
    data_origin: str,
) -> None:
    raw_dir = (project_root / "data" / "raw").resolve()
    if _is_within(out_report, raw_dir):
        raise ReportError("Không được ghi báo cáo vào data/raw/.")
    if data_origin in NON_LAB_ORIGINS and _is_within(out_report, project_root):
        raise ReportError(
            "Dữ liệu minh_hoa/tham_khao phải ghi báo cáo ra thư mục tạm ngoài workspace."
        )


def generate_security_report(
    results_dir: Path,
    *,
    out_report: Path,
    allow_minh_hoa: bool = False,
    project_root: Path | None = None,
) -> Path:
    root = (project_root or Path(__file__).resolve().parents[1]).resolve()
    res_dir = results_dir.resolve()
    if not res_dir.is_dir():
        raise ReportError(f"Không tìm thấy thư mục kết quả: {res_dir}")

    meta_o1, o1 = _read_csv_with_meta(res_dir / "O1_sessions.csv")
    _, o2 = _read_csv_with_meta(res_dir / "O2_events_by_scenario.csv")
    _, o3_logins = _read_csv_with_meta(res_dir / "O3_logins.csv")
    _, o3_cmds = _read_csv_with_meta(res_dir / "O3_commands.csv")
    _, o6_sess = _read_csv_with_meta(res_dir / "O6_sessions_by_source_protocol.csv")
    _, o6_logins = _read_csv_with_meta(res_dir / "O6_logins_by_source_protocol.csv")

    run_id = meta_o1.get("run_id") or res_dir.name
    data_origin = meta_o1.get("data_origin") or ""
    if not data_origin:
        raise ReportError("Không xác định được data_origin từ O1_sessions.csv.")
    if data_origin in NON_LAB_ORIGINS and not allow_minh_hoa:
        raise ReportError(
            f"data_origin={data_origin} yêu cầu cờ --allow-minh-hoa và đầu ra ngoài workspace."
        )

    resolved_out = out_report.resolve()
    _validate_output_path(resolved_out, root, data_origin)

    o4_path = res_dir / "O4_timeline.csv"
    o4 = _read_csv_with_meta(o4_path)[1] if o4_path.is_file() else []

    beh_path = res_dir / "behavior.csv"
    behavior = _read_csv_with_meta(beh_path)[1] if beh_path.is_file() else []

    obs_path = res_dir / "observable.csv"
    observables = _read_csv_with_meta(obs_path)[1] if obs_path.is_file() else []

    eval_path = res_dir / "danh_gia_phan_loai.md"
    eval_text = eval_path.read_text(encoding="utf-8") if eval_path.is_file() else ""

    att_path = res_dir / "attack_mapping.md"
    att_text = att_path.read_text(encoding="utf-8") if att_path.is_file() else ""

    diem_lo_path = res_dir / "diem_lo.md"
    diem_lo_text = (
        diem_lo_path.read_text(encoding="utf-8") if diem_lo_path.is_file() else ""
    )

    # Tính toàn bộ số liệu trực tiếp từ các bảng đầu vào
    n_sessions = len(o1)
    n_events = sum(int(r["event_count"]) for r in o2)
    n_login_failed = sum(int(r["n_login_failed"]) for r in o1)
    n_login_success = sum(int(r["n_login_success"]) for r in o1)
    n_logins = n_login_failed + n_login_success
    n_commands_o1 = sum(int(r["n_commands"]) for r in o1)
    n_commands_o3 = sum(int(r["command_count"]) for r in o3_cmds)
    n_compound_cmds = sum(int(r.get("compound_count", "0") or 0) for r in o3_cmds)
    unassigned = sum(
        1 for r in o1 if r.get("scenario_match_status") != "matched" or not r.get("scenario_id")
    )

    sources = Counter(r["src_ip"] for r in o1)
    protocols = Counter(r["protocol"] for r in o1)
    scenarios = sorted({r["scenario_id"] for r in o1 if r.get("scenario_id")})
    start_times = [r["start_utc"] for r in o1 if r.get("start_utc")]
    time_span = f"{min(start_times)} → {max(start_times)}" if start_times else "(không rõ)"

    event_type_totals: Counter[str] = Counter()
    for r in o2:
        event_type_totals[r["event_type"]] += int(r["event_count"])

    beh_counts: Counter[str] = Counter()
    attr_set: set[str] = set()
    for r in behavior:
        for grp in r.get("nhan", "").split("+"):
            if grp:
                beh_counts[grp] += 1
        for attr in r.get("thuoc_tinh", "").split(";"):
            if attr:
                attr_set.add(attr)

    obs_counts: Counter[str] = Counter(r["loai"] for r in observables)

    att_sec1 = _extract_markdown_section(att_text, "## 1. Kỹ thuật có căn cứ")
    att_sec2 = _extract_markdown_section(
        att_text, "## 2. Chưa đủ căn cứ hoặc không quan sát (để riêng, không tính vào bảng trên)"
    )
    att_tech_rows = [line for line in att_sec1 if line.startswith("| T")]

    diem_lo_sec2 = _extract_markdown_section(diem_lo_text, "## 2. Bảng điểm lộ")
    diem_lo_rows = [line for line in diem_lo_sec2 if line.startswith("| D")]

    try:
        rel_results = res_dir.relative_to(root).as_posix()
    except ValueError:
        rel_results = res_dir.as_posix()

    md: list[str] = [
        f"<!-- ĐƠN VỊ: báo cáo H.9 | NGUỒN DỮ LIỆU: run_id={run_id}; data_origin={data_origin} | SCRIPT: {SCRIPT_NAME} -->",
        "",
        f"# Security Report – {run_id} (Mẫu H.9, tự sinh từ `{rel_results}/`)",
        "",
        f"**Nguồn dữ liệu:** `run_id={run_id}`, `data_origin={data_origin}` · **Script sinh:** `{SCRIPT_NAME}` (WP-12, không gõ tay số liệu).",
        "",
    ]
    if data_origin in NON_LAB_ORIGINS:
        md += [f"> **{DISCLAIMER}**", ""]

    # --- Phần 1: Tóm tắt
    src_summary = ", ".join(f"`{ip}`: {cnt}" for ip, cnt in sorted(sources.items()))
    proto_summary = ", ".join(f"{p.upper()}: {cnt}" for p, cnt in sorted(protocols.items()))
    md += [
        "## 1. Tóm tắt",
        "",
        f"- **Phạm vi lượt chạy `{run_id}`:** nguồn `{data_origin}`, khoảng thời gian mở phiên `{time_span}`, gồm **{len(scenarios)}** kịch bản ({', '.join(scenarios) if scenarios else 'không gắn kịch bản'}).",
        f"- **Quy mô quan sát (O1, O2, O3, O6):** **{n_sessions} phiên** ({src_summary}; {proto_summary}), **{n_logins} lần đăng nhập** ({n_login_failed} thất bại, {n_login_success} thành công), **{n_commands_o1} lệnh** (tổng O3 = {n_commands_o3}), **{n_events} sự kiện**.",
        f"- **Độ khớp kịch bản:** {n_sessions - unassigned}/{n_sessions} phiên gắn đúng kịch bản (`unassigned = {unassigned}`).",
        f"- **Phân loại & chỉ dấu:** "
        + (
            f"B1={beh_counts['B1']}, B2={beh_counts['B2']}, B3={beh_counts['B3']}, B4={beh_counts['B4']}, B5={beh_counts['B5']}; **{len(observables)} observable**; **{len(att_tech_rows)} kỹ thuật ATT&CK** có căn cứ."
            if behavior
            else "chưa có file `behavior.csv` trong thư mục kết quả."
        ),
        f"- **Deception (O7):** "
        + (
            f"ghi nhận **{len(diem_lo_rows)} điểm lộ** trong `{rel_results}/diem_lo.md`."
            if diem_lo_rows
            else "chưa có bảng điểm lộ `diem_lo.md`."
        ),
        "- **Giới hạn chính:** dữ liệu thu từ lab cô lập theo kịch bản do nhóm tạo; kết quả chứng minh quy trình thu thập và phân tích, không suy rộng ra hành vi attacker ngoài Internet.",
        "",
    ]

    # --- Phần 2: Phạm vi và phương pháp
    md += [
        "## 2. Phạm vi và phương pháp",
        "",
        f"- **Nguồn dữ liệu:** `{data_origin}` (đọc từ `{rel_results}/`).",
        f"- **Kịch bản có mặt trong lượt `{run_id}`:** {', '.join(scenarios) if scenarios else '(không có)'}.",
        "- **Quy trình tái lập tự động:** `analysis.process_run` (kiểm SHA-256, chuẩn hóa UTC, nhóm phiên, gắn kịch bản) → `analysis.make_tables` (O1–O6) → `analysis.classify` (B1–B5, observable, ATT&CK) → `analysis.generate_report` (tự sinh báo cáo H.9).",
        "- **Quy ước đơn vị đếm:** tách riêng **sự kiện** (dòng JSON), **lần đăng nhập** (`login.failed`/`login.success`), **lệnh** (`command.input`) và **phiên** (`session_id`).",
        "",
    ]

    # --- Phần 3: Thống kê tổng quan (O2, O3, O6)
    o6_login_map = {
        (r["src_ip"], r["protocol"]): r["login_attempt_count"] for r in o6_logins
    }
    md += [
        "## 3. Thống kê tổng quan (O2, O3, O6)",
        "",
        "### 3.1. Ma trận nguồn × dịch vụ (O6)",
        "",
        "| IP nguồn | Giao thức | Số phiên | Số lần đăng nhập | Phiên chưa gắn kịch bản |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in o6_sess:
        key = (r["src_ip"], r["protocol"])
        md.append(
            f"| `{r['src_ip']}` | {r['protocol']} | {r['session_count']} | "
            f"{o6_login_map.get(key, '0')} | {r['unassigned_sessions']} |"
        )
    md += [
        f"| **Tổng** | | **{n_sessions}** | **{n_logins}** | **{unassigned}** |",
        "",
        "### 3.2. Phân bố sự kiện theo loại (O2)",
        "",
        "| Loại sự kiện | Số sự kiện |",
        "| --- | --- |",
    ]
    for et, cnt in sorted(event_type_totals.items(), key=lambda kv: (-kv[1], kv[0])):
        md.append(f"| `{et}` | {cnt} |")
    md += [
        f"| **Tổng** | **{n_events}** |",
        "",
        "### 3.3. Lệnh theo gốc lệnh (O3)",
        "",
        "| Gốc lệnh | Số lệnh | Lệnh ghép/pipe (`compound_count`) |",
        "| --- | --- | --- |",
    ]
    for r in sorted(o3_cmds, key=lambda x: (-int(x["command_count"]), x["command_root"])):
        md.append(
            f"| `{r['command_root']}` | {r['command_count']} | {r.get('compound_count', '0')} |"
        )
    md += [
        f"| **Tổng** | **{n_commands_o3}** | **{n_compound_cmds}** |",
        "",
        "### 3.4. Thống kê đăng nhập (O3)",
        "",
        f"- Tổng lần đăng nhập: **{n_logins}** (**{n_login_failed}** thất bại, **{n_login_success}** thành công; tổng số dòng tổ hợp trong `O3_logins.csv`: **{len(o3_logins)}**).",
        "",
    ]

    # --- Phần 4: Diễn biến sự kiện chính (O4)
    md += ["## 4. Diễn biến sự kiện chính (O4)", ""]
    if o4:
        sid_o4 = o4[0]["session_id"]
        o4_cmds = [r for r in o4 if r["event_type"] == "cowrie.command.input"]
        o4_max_sec = o4[-1]["relative_seconds"]
        md += [
            f"Phiên tiêu biểu `{sid_o4}` (`{o4[0]['src_ip']}`, `{o4[0]['protocol']}`): **{len(o4)} sự kiện**, **{len(o4_cmds)} lệnh**, thời lượng tương đối `{o4_max_sec} s` (nguồn: `{rel_results}/O4_timeline.csv`).",
            "",
            "| Giây (+s) | Loại sự kiện | Lệnh / Kết quả | `raw_ref` |",
            "| --- | --- | --- | --- |",
        ]
        for r in o4:
            detail = r["command"] or r["login_result"] or "–"
            detail_fmt = f"`{detail}`" if detail != "–" else "–"
            md.append(
                f"| {r['relative_seconds']} | `{r['event_type']}` | {detail_fmt} | `{r['raw_ref']}` |"
            )
        md.append("")
    else:
        md += ["Chưa có bảng `O4_timeline.csv` trong thư mục kết quả.", ""]

    # --- Phần 5: Phân loại hành vi (H.6)
    md += ["## 5. Phân loại hành vi (H.6)", ""]
    if behavior:
        m_acc = re.search(r"Phiên gán đúng toàn bộ tập nhãn:\s*\*\*([^*]+)\*\*", eval_text)
        acc_note = f" Đánh giá theo nhãn kịch bản (`danh_gia_phan_loai.md`): **{m_acc.group(1)}**." if m_acc else ""
        md += [
            f"Tổng hợp từ `{rel_results}/behavior.csv` (**{len(behavior)} phiên**).{acc_note}",
            "",
            "| Nhóm | Số phiên có nhãn |",
            "| --- | --- |",
        ]
        for grp in ("B1", "B2", "B3", "B4", "B5"):
            md.append(f"| {grp} | {beh_counts[grp]} |")
        md += [
            "",
            "| `session_id` | Kịch bản | Nhãn | Thuộc tính |",
            "| --- | --- | --- | --- |",
        ]
        for r in behavior:
            md.append(
                f"| `{r['session_id']}` | {r['scenario_id'] or '–'} | {r['nhan'] or '–'} | {r['thuoc_tinh'] or '–'} |"
            )
        md.append("")
    else:
        md += ["Chưa có `behavior.csv` trong thư mục kết quả.", ""]

    # --- Phần 6: IOC / Observable có ngữ cảnh (H.7)
    md += ["## 6. Observable / IOC có ngữ cảnh (H.7)", ""]
    if observables:
        md += [
            f"Tổng số observable khác nhau: **{len(observables)}** (nguồn: `{rel_results}/observable.csv`, `data_origin={data_origin}`). "
            + (
                "Vì dữ liệu là từ lab cô lập, không có observable nào được gắn nhãn IOC độc hại."
                if data_origin == "lab"
                else f"Nguồn dữ liệu `{data_origin}` được tách riêng khỏi dữ liệu lab."
            ),
            "",
            "| Loại observable | Số lượng |",
            "| --- | --- |",
        ]
        for kind, cnt in obs_counts.items():
            md.append(f"| {kind} | {cnt} |")
        md += [
            f"| **Tổng** | **{len(observables)}** |",
            "",
        ]
    else:
        md += ["Chưa có `observable.csv` trong thư mục kết quả.", ""]

    # --- Phần 7: Mapping MITRE ATT&CK có căn cứ (H.8)
    md += ["## 7. Mapping MITRE ATT&CK có căn cứ (H.8)", ""]
    if att_sec1:
        md += [
            f"Trích trực tiếp từ `{rel_results}/attack_mapping.md` (**{len(att_tech_rows)} kỹ thuật** có căn cứ):",
            "",
            *att_sec1,
            "",
        ]
        if att_sec2:
            md += [
                "### Chưa đủ căn cứ hoặc không quan sát",
                "",
                *att_sec2,
                "",
            ]
    else:
        md += ["Chưa có `attack_mapping.md` trong thư mục kết quả.", ""]

    # --- Phần 8: Deception và điểm lộ (WP-13, O7)
    md += ["## 8. Deception và điểm lộ (WP-13, O7)", ""]
    if diem_lo_rows:
        md += [
            f"Tổng hợp **{len(diem_lo_rows)} điểm lộ** từ `{rel_results}/diem_lo.md`:",
            "",
            "| # | Điểm lộ | Độ dễ nhận ra |",
            "| --- | --- | --- |",
        ]
        for row_line in diem_lo_rows:
            cols = [c.strip() for c in row_line.strip("|").split("|")]
            if len(cols) >= 7:
                md.append(f"| {cols[0]} | {cols[1]} | {cols[6]} |")
        md.append("")
    else:
        md += ["Chưa có bảng điểm lộ `diem_lo.md` trong thư mục kết quả.", ""]

    # --- Phần 9: Giới hạn
    md += [
        "## 9. Giới hạn",
        "",
        f"- **Nguồn và cỡ mẫu:** `data_origin={data_origin}`, **{n_sessions} phiên**, **{n_logins} lần đăng nhập**, **{n_commands_o1} lệnh**, **{n_events} sự kiện**. Không suy rộng ra tần suất hay xu hướng tấn công ngoài Internet.",
        "- **Shell giả lập:** đầu ra lệnh do Cowrie mô phỏng; hành vi Execution/Persistence/Stealth chỉ phản ánh thao tác phía kết nối, không có tác động lên máy thật.",
        f"- **Bảng O3 lệnh:** giữ 1 dòng `command.input` = 1 lệnh (tổng O3 = {n_commands_o3} = O1); cột `compound_count` đánh dấu **{n_compound_cmds}** dòng có ghép/pipe, còn tách lệnh con chi tiết thực hiện ở `analysis.classify`.",
    ]
    if beh_counts["B4"] == 0:
        md.append(
            "- **Chưa quan sát B4/T1105:** không có sự kiện tải tệp qua mạng (`KB-04` chưa chạy trong lượt này)."
        )
    md.append("")

    # --- Phần 10: Khuyến nghị phòng vệ (chỉ gắn với hành vi đã quan sát)
    md += [
        "## 10. Khuyến nghị phòng vệ (gắn với hành vi đã quan sát)",
        "",
        "| Hành vi quan sát | Khuyến nghị |",
        "| --- | --- |",
    ]
    recs: list[tuple[str, str]] = []
    if beh_counts["B2"] > 0:
        recs.append(
            (
                f"Thử đăng nhập thất bại / đoán và rải mật khẩu (B2: {beh_counts['B2']} phiên)",
                "Tắt đăng nhập SSH bằng mật khẩu (dùng khóa), tắt Telnet, đổi mật khẩu mặc định, giới hạn nguồn kết nối và bật cảnh báo nhiều `login.failed` theo username/password.",
            )
        )
    if beh_counts["B3"] > 0:
        recs.append(
            (
                f"Lệnh khám phá sau đăng nhập (B3: {beh_counts['B3']} phiên)",
                "Ghi nhận và cảnh báo chuỗi lệnh trinh sát ngay sau khi đăng nhập (đặc biệt phiên SSH exec không mở PTY nếu xuất hiện `tu_dong=exec_khong_pty`).",
            )
        )
    if beh_counts["B4"] > 0:
        recs.append(
            (
                f"Tải tệp từ bên ngoài (B4: {beh_counts['B4']} phiên)",
                "Chặn kết nối chiều ra (egress filtering) từ máy chủ dịch vụ và kiểm tra hash/URL tải xuống.",
            )
        )
    if beh_counts["B5"] > 0:
        recs.append(
            (
                f"Duy trì truy cập và xóa dấu vết (B5: {beh_counts['B5']} phiên)",
                "Giám sát toàn vẹn `~/.ssh/authorized_keys` và `crontab`; đẩy log lệnh ra máy chủ tập trung để việc xóa history cục bộ không xóa được dấu vết.",
            )
        )
    if not recs:
        recs.append(
            (
                "Chưa có nhóm hành vi B2–B5 trong dữ liệu",
                "Duy trì cấu hình cách ly và ghi log tối thiểu.",
            )
        )
    for beh_desc, rec_desc in recs:
        md.append(f"| {beh_desc} | {rec_desc} |")

    resolved_out.parent.mkdir(parents=True, exist_ok=True)
    resolved_out.write_text("\n".join(md) + "\n", encoding="utf-8")
    return resolved_out


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Tự sinh Security Report mẫu H.9 trực tiếp từ results/<RUN-ID>/."
    )
    parser.add_argument(
        "--results-dir",
        required=True,
        type=Path,
        help="Thư mục kết quả (ví dụ results/RUN-01).",
    )
    parser.add_argument(
        "--out-report",
        required=True,
        type=Path,
        help="Đường dẫn file báo cáo Markdown đầu ra (ví dụ report/security_report.md).",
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
        out_path = generate_security_report(
            args.results_dir,
            out_report=args.out_report,
            allow_minh_hoa=args.allow_minh_hoa,
        )
    except ReportError as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 2
    print(out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
