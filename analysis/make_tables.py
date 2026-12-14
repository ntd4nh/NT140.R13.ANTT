from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import tempfile
from collections import Counter
from datetime import datetime
from pathlib import Path


SCRIPT_NAME = "analysis.make_tables"
DISCLAIMER = "DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ"
NON_LAB_ORIGINS = {"minh_hoa", "tham_khao"}
UNASSIGNED_STATUSES = {"unmatched", "ambiguous", "needs_review"}
COMPOUND_CMD_RE = re.compile(r";|&&|\|\||\|")

SESSION_REQUIRED = {
    "session_id",
    "run_id",
    "scenario_id",
    "scenario_match_status",
    "scenario_candidates",
    "src_ip",
    "protocol",
    "start_utc",
    "duration_ms",
    "n_login_failed",
    "n_login_success",
    "n_commands",
    "data_origin",
}
EVENT_REQUIRED = {
    "event_time_utc",
    "event_type",
    "session_id",
    "src_ip",
    "protocol",
    "username",
    "password",
    "login_result",
    "command",
    "scenario_id",
    "run_id",
    "data_origin",
    "raw_ref",
}


class TableError(Exception):
    """Input or output contract error safe to show in the command line."""


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _read_csv(path: Path, required: set[str]) -> list[dict[str, str]]:
    try:
        with path.open(encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            fields = set(reader.fieldnames or [])
            missing = sorted(required - fields)
            if missing:
                raise TableError(
                    f"{path.name} thiếu cột bắt buộc: {', '.join(missing)}"
                )
            return [
                {key: value or "" for key, value in row.items() if key is not None}
                for row in reader
            ]
    except FileNotFoundError as error:
        raise TableError(f"Không tìm thấy đầu vào: {path}") from error


def _source_identity(
    events: list[dict[str, str]], sessions: list[dict[str, str]]
) -> tuple[str, str]:
    run_ids = {
        row["run_id"]
        for row in events + sessions
        if row.get("run_id")
    }
    origins = {
        row["data_origin"]
        for row in events + sessions
        if row.get("data_origin")
    }
    if len(run_ids) != 1 or len(origins) != 1:
        raise TableError(
            "events.csv và sessions.csv phải cùng một run_id/data_origin không rỗng."
        )
    run_id = next(iter(run_ids))
    origin = next(iter(origins))
    if origin not in {"lab", "minh_hoa", "tham_khao"}:
        raise TableError(f"data_origin không được hỗ trợ: {origin}")
    if any(row.get("run_id") != run_id for row in events + sessions):
        raise TableError("run_id không nhất quán trong đầu vào.")
    if any(row.get("data_origin") != origin for row in events + sessions):
        raise TableError("data_origin không nhất quán trong đầu vào.")
    if not sessions:
        raise TableError("sessions.csv không có phiên để tổng hợp.")
    session_ids = [row["session_id"] for row in sessions]
    if any(not session_id for session_id in session_ids) or len(set(session_ids)) != len(session_ids):
        raise TableError("sessions.csv có session_id rỗng hoặc trùng.")
    return run_id, origin


def _validate_output_path(
    run_dir: Path, output_dir: Path, project_root: Path, data_origin: str
) -> None:
    raw_dir = (project_root / "data" / "raw").resolve()
    if _is_within(output_dir, raw_dir):
        raise TableError("Không được ghi bảng vào data/raw/.")
    if _is_within(output_dir, run_dir):
        raise TableError("Không được ghi bảng vào thư mục đầu vào.")
    if data_origin in NON_LAB_ORIGINS:
        temp_dir = Path(tempfile.gettempdir()).resolve()
        if (
            not _is_within(output_dir, temp_dir)
            or _is_within(output_dir, project_root)
        ):
            raise TableError(
                "Dữ liệu không phải lab chỉ được ghi ra thư mục tạm ngoài workspace."
            )


def _count(value: str) -> int:
    try:
        return int(value or 0)
    except ValueError as error:
        raise TableError(f"Giá trị đếm không phải số nguyên: {value!r}") from error


def _scenario_candidates(value: str) -> list[str]:
    if not value:
        return []
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError as error:
        raise TableError(f"scenario_candidates không phải JSON hợp lệ: {value!r}") from error
    if not isinstance(parsed, list) or any(not isinstance(item, str) for item in parsed):
        raise TableError("scenario_candidates phải là một mảng chuỗi.")
    return parsed


def _unassigned_sessions(sessions: list[dict[str, str]]) -> int:
    return sum(
        row["scenario_match_status"] in UNASSIGNED_STATUSES
        or not row["scenario_id"]
        for row in sessions
    )


def _o1_rows(sessions: list[dict[str, str]]) -> list[dict[str, str]]:
    for row in sessions:
        _scenario_candidates(row["scenario_candidates"])
    rows = [
        {
            "session_id": row["session_id"],
            "scenario_id": row["scenario_id"],
            "scenario_match_status": row["scenario_match_status"],
            "scenario_candidates": row["scenario_candidates"],
            "src_ip": row["src_ip"],
            "protocol": row["protocol"],
            "start_utc": row["start_utc"],
            "duration_ms": row["duration_ms"],
            "n_login_failed": row["n_login_failed"],
            "n_login_success": row["n_login_success"],
            "n_commands": row["n_commands"],
        }
        for row in sessions
    ]
    return sorted(rows, key=lambda row: (row["start_utc"], row["session_id"]))


def _o2_rows(events: list[dict[str, str]]) -> list[dict[str, str]]:
    counts = Counter((row["event_type"], row["scenario_id"]) for row in events)
    return [
        {
            "event_type": event_type,
            "scenario_id": scenario_id,
            "event_count": str(count),
        }
        for (event_type, scenario_id), count in sorted(counts.items())
    ]


def _o3_login_rows(
    events: list[dict[str, str]], data_origin: str
) -> list[dict[str, str]]:
    display_password = data_origin in {"lab", "minh_hoa"}
    counts: Counter[tuple[str, str, str]] = Counter()
    for row in events:
        if row["event_type"] not in {"cowrie.login.failed", "cowrie.login.success"}:
            continue
        result = row["login_result"]
        if not result:
            result = row["event_type"].rsplit(".", maxsplit=1)[-1]
        password = row["password"] if display_password else "[ĐÃ ẨN]"
        counts[(row["username"], password, result)] += 1
    return [
        {
            "username": username,
            "password": password,
            "login_result": result,
            "login_count": str(count),
        }
        for (username, password, result), count in sorted(counts.items())
    ]


def _command_root(command: str) -> str:
    # Cắt tại dấu phân cách lệnh ghép/pipe trước khi lấy từ đầu tiên (ISS-07).
    first_segment = COMPOUND_CMD_RE.split(command, maxsplit=1)[0]
    parts = first_segment.split(maxsplit=1)
    return parts[0] if parts else "(trống)"


def _o3_command_rows(events: list[dict[str, str]]) -> list[dict[str, str]]:
    # Chỉ đếm command.input: command.failed đi kèm đúng lệnh đó nên không phải
    # lệnh mới (ISS-05). Tổng O3 vì vậy bằng tổng n_commands của O1.
    # compound_count đếm các dòng có dấu ghép/pipe (;, &&, ||, |) (ISS-07).
    counts: Counter[str] = Counter()
    compound_counts: Counter[str] = Counter()
    for row in events:
        if row["event_type"] != "cowrie.command.input":
            continue
        command = row["command"]
        root = _command_root(command)
        counts[root] += 1
        if COMPOUND_CMD_RE.search(command):
            compound_counts[root] += 1
    return [
        {
            "command_root": root,
            "command_count": str(count),
            "compound_count": str(compound_counts[root]),
        }
        for root, count in sorted(counts.items())
    ]


def _timestamp(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise TableError(f"Timestamp không hợp lệ trong timeline: {value!r}") from error
    if parsed.tzinfo is None:
        raise TableError(f"Timestamp timeline thiếu múi giờ: {value!r}")
    return parsed


def _o4_rows(
    events: list[dict[str, str]], session_id: str
) -> list[dict[str, str]]:
    session_events = [
        (index, row)
        for index, row in enumerate(events)
        if row["session_id"] == session_id
    ]
    if not session_events:
        raise TableError(f"Không có event cho session_id={session_id}.")
    timed = [
        (index, row, _timestamp(row["event_time_utc"]))
        for index, row in session_events
    ]
    connect_times = [
        timestamp
        for _, row, timestamp in timed
        if row["event_type"] == "cowrie.session.connect"
    ]
    if not connect_times:
        raise TableError(
            f"Không có cowrie.session.connect cho session_id={session_id}."
        )
    connection_time = min(connect_times)
    if any(timestamp < connection_time for _, _, timestamp in timed):
        raise TableError(
            f"Có event trước cowrie.session.connect trong session_id={session_id}."
        )
    timed.sort(
        key=lambda item: (
            item[2],
            item[1]["event_type"] != "cowrie.session.connect",
            item[0],
        )
    )
    rows: list[dict[str, str]] = []
    previous_seconds = -1.0
    for _, row, timestamp in timed:
        relative = (timestamp - connection_time).total_seconds()
        if relative < previous_seconds:
            raise TableError("Timeline không tăng theo thời gian.")
        previous_seconds = relative
        rows.append(
            {
                "session_id": session_id,
                "event_time_utc": row["event_time_utc"],
                "relative_seconds": f"{relative:.6f}".rstrip("0").rstrip("."),
                "event_type": row["event_type"],
                "login_result": row["login_result"],
                "command": row["command"],
                "protocol": row["protocol"],
                "src_ip": row["src_ip"],
                "raw_ref": row["raw_ref"],
            }
        )
    return rows


def _o6_rows(
    sessions: list[dict[str, str]],
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    session_counts: Counter[tuple[str, str]] = Counter()
    login_counts: Counter[tuple[str, str]] = Counter()
    unassigned_counts: Counter[tuple[str, str]] = Counter()
    for row in sessions:
        key = (row["src_ip"] or "(không rõ)", row["protocol"] or "(không rõ)")
        session_counts[key] += 1
        login_counts[key] += _count(row["n_login_failed"]) + _count(
            row["n_login_success"]
        )
        if (
            row["scenario_match_status"] in UNASSIGNED_STATUSES
            or not row["scenario_id"]
        ):
            unassigned_counts[key] += 1
    session_rows = [
        {
            "src_ip": src_ip,
            "protocol": protocol,
            "session_count": str(count),
            "unassigned_sessions": str(unassigned_counts[(src_ip, protocol)]),
        }
        for (src_ip, protocol), count in sorted(session_counts.items())
    ]
    login_rows = [
        {
            "src_ip": src_ip,
            "protocol": protocol,
            "login_attempt_count": str(count),
            "unassigned_sessions": str(unassigned_counts[(src_ip, protocol)]),
        }
        for (src_ip, protocol), count in sorted(login_counts.items())
    ]
    return session_rows, login_rows


def _metadata_lines(
    unit: str, run_id: str, data_origin: str, unassigned_count: int
) -> list[str]:
    source = f"run_id={run_id}; data_origin={data_origin}"
    lines = []
    if data_origin in NON_LAB_ORIGINS:
        lines.append(DISCLAIMER)
    lines.extend(
        [
            f"ĐƠN VỊ ĐẾM: {unit}",
            f"NGUỒN DỮ LIỆU: {source}",
            f"SCRIPT: {SCRIPT_NAME}",
            f"Số phiên chưa gắn kịch bản: {unassigned_count}",
        ]
    )
    return lines


def _markdown_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def _write_csv(
    path: Path,
    columns: list[str],
    rows: list[dict[str, str]],
    metadata: list[str],
) -> None:
    with path.open("w", encoding="utf-8", newline="") as output:
        for line in metadata:
            output.write(f"# {line}\n")
        writer = csv.DictWriter(output, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown(
    path: Path,
    title: str,
    columns: list[str],
    rows: list[dict[str, str]],
    metadata: list[str],
) -> None:
    lines = ["<!-- " + " | ".join(metadata) + " -->", "", f"# {title}", ""]
    lines.append("| " + " | ".join(columns) + " |")
    lines.append("| " + " | ".join("---" for _ in columns) + " |")
    for row in rows:
        lines.append(
            "| "
            + " | ".join(_markdown_cell(row.get(column, "")) for column in columns)
            + " |"
        )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def make_tables(
    run_dir: Path,
    *,
    out_results: Path | None = None,
    session_id: str | None = None,
    scenario_id: str | None = None,
    allow_minh_hoa: bool = False,
) -> list[Path]:
    run_dir = run_dir.resolve()
    if not run_dir.is_dir():
        raise TableError(f"Không tìm thấy thư mục đã xử lý: {run_dir}")
    events = _read_csv(run_dir / "events.csv", EVENT_REQUIRED)
    sessions = _read_csv(run_dir / "sessions.csv", SESSION_REQUIRED)
    run_id, data_origin = _source_identity(events, sessions)
    if data_origin != "lab" and not allow_minh_hoa:
        raise TableError(
            "data_origin khác lab; chỉ tiếp tục với --allow-minh-hoa."
        )

    project_root = Path(__file__).resolve().parents[1]
    output_dir = (
        out_results.resolve()
        if out_results is not None
        else (project_root / "results" / run_id).resolve()
    )
    _validate_output_path(run_dir, output_dir, project_root, data_origin)

    selected_session = session_id
    if scenario_id is not None:
        matching = [
            row["session_id"]
            for row in sessions
            if row["scenario_id"] == scenario_id
        ]
        if not matching:
            raise TableError(f"Không tìm thấy phiên scenario_id={scenario_id}.")
        if len(matching) > 1:
            ids = ", ".join(sorted(matching))
            raise TableError(
                f"scenario_id={scenario_id} khớp nhiều phiên ({ids}); "
                "chọn một phiên bằng --session."
            )
        selected_session = matching[0]
    if selected_session is not None and not any(
        row["session_id"] == selected_session for row in sessions
    ):
        raise TableError(f"Không tìm thấy session_id={selected_session}.")

    unassigned = _unassigned_sessions(sessions)
    o1 = _o1_rows(sessions)
    o2 = _o2_rows(events)
    o3_logins = _o3_login_rows(events, data_origin)
    o3_commands = _o3_command_rows(events)
    o6_sessions, o6_logins = _o6_rows(sessions)
    tables: list[tuple[str, str, list[str], list[dict[str, str]], str]] = [
        (
            "O1_sessions",
            "Bảng theo phiên (O1)",
            [
                "session_id",
                "scenario_id",
                "scenario_match_status",
                "scenario_candidates",
                "src_ip",
                "protocol",
                "start_utc",
                "duration_ms",
                "n_login_failed",
                "n_login_success",
                "n_commands",
            ],
            o1,
            "phiên",
        ),
        (
            "O2_events_by_scenario",
            "Sự kiện theo loại và kịch bản (O2)",
            ["event_type", "scenario_id", "event_count"],
            o2,
            "sự kiện",
        ),
        (
            "O3_logins",
            "Tần suất lần đăng nhập (O3)",
            ["username", "password", "login_result", "login_count"],
            o3_logins,
            "lần đăng nhập",
        ),
        (
            "O3_commands",
            "Tần suất lệnh theo lệnh gốc (O3)",
            ["command_root", "command_count", "compound_count"],
            o3_commands,
            "lệnh",
        ),
        (
            "O6_sessions_by_source_protocol",
            "Ma trận số phiên theo nguồn và dịch vụ (O6)",
            ["src_ip", "protocol", "session_count", "unassigned_sessions"],
            o6_sessions,
            "phiên",
        ),
        (
            "O6_logins_by_source_protocol",
            "Ma trận số lần đăng nhập theo nguồn và dịch vụ (O6)",
            ["src_ip", "protocol", "login_attempt_count", "unassigned_sessions"],
            o6_logins,
            "lần đăng nhập",
        ),
    ]
    if selected_session is not None:
        o4 = _o4_rows(events, selected_session)
        tables.append(
            (
                "O4_timeline",
                f"Timeline phiên {selected_session} (O4)",
                [
                    "session_id",
                    "event_time_utc",
                    "relative_seconds",
                    "event_type",
                    "login_result",
                    "command",
                    "protocol",
                    "src_ip",
                    "raw_ref",
                ],
                o4,
                "sự kiện",
            )
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    prefix = "MINH_HOA_" if data_origin in NON_LAB_ORIGINS else ""
    outputs: list[Path] = []
    for name, title, columns, rows, unit in tables:
        metadata = _metadata_lines(unit, run_id, data_origin, unassigned)
        if "src_ip" in columns:
            metadata.append("IP nguồn là máy trong lab")
        if name == "O3_logins":
            if data_origin in {"lab", "minh_hoa"}:
                metadata.append("Mật khẩu giả của lab")
            else:
                metadata.append("Password được ẩn với nguồn dữ liệu này")
        csv_path = output_dir / f"{prefix}{name}.csv"
        markdown_path = output_dir / f"{prefix}{name}.md"
        _write_csv(csv_path, columns, rows, metadata)
        _write_markdown(markdown_path, title, columns, rows, metadata)
        outputs.extend((csv_path, markdown_path))
    return outputs


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Sinh các bảng phân tích từ events.csv và sessions.csv."
    )
    parser.add_argument("--run-dir", required=True, type=Path)
    parser.add_argument("--out-results", type=Path)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--session")
    selection.add_argument("--scenario")
    parser.add_argument("--allow-minh-hoa", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    args = _parse_args(argv)
    try:
        outputs = make_tables(
            args.run_dir,
            out_results=args.out_results,
            session_id=args.session,
            scenario_id=args.scenario,
            allow_minh_hoa=args.allow_minh_hoa,
        )
    except (TableError, OSError, UnicodeError, csv.Error) as error:
        print(f"Lỗi: {error}", file=sys.stderr)
        return 2
    for path in outputs:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
