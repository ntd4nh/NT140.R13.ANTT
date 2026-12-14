import csv
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

from analysis.process_run import process_run


PROJECT_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_DIR = Path(__file__).parent / "fixtures" / "minh_hoa_RUN-TEST"
SMOKE_DIR = PROJECT_ROOT / "evidence" / "smoke_test"


def _write_manifest(run_dir):
    files = sorted(
        path
        for path in run_dir.rglob("*")
        if path.is_file() and path.name != "SHA256SUMS"
    )
    text = "".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  "
        f"./{path.relative_to(run_dir).as_posix()}\n"
        for path in files
    )
    (run_dir / "SHA256SUMS").write_text(text, encoding="ascii")


def _processed_fixture(tmp_path):
    run_dir = tmp_path / FIXTURE_DIR.name
    shutil.copytree(FIXTURE_DIR, run_dir)
    _write_manifest(run_dir)
    processed_dir = tmp_path / "processed-fixture"
    process_run(run_dir, out_processed=processed_dir)
    return processed_dir


def _processed_smoke(tmp_path, data_origin="tham_khao"):
    run_dir = tmp_path / "SMOKE-TEST"
    shutil.copytree(SMOKE_DIR, run_dir, ignore=shutil.ignore_patterns("README.md"))
    processed_dir = tmp_path / "processed-smoke"
    process_run(
        run_dir,
        data_origin=data_origin,
        out_processed=processed_dir,
    )
    return processed_dir


def _run_tables(run_dir, output_dir, *arguments):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "analysis.make_tables",
            "--run-dir",
            str(run_dir),
            "--out-results",
            str(output_dir),
            *map(str, arguments),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def _read_output_csv(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    data_start = next(
        index for index, line in enumerate(lines) if not line.startswith("# ")
    )
    return list(csv.DictReader(lines[data_start:]))


def _read_source_csv(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def test_fixture_tables_counts_and_metadata(tmp_path):
    processed_dir = _processed_fixture(tmp_path)
    sessions_path = processed_dir / "sessions.csv"
    source_sessions = _read_source_csv(sessions_path)
    source_sessions[0]["scenario_match_status"] = "ambiguous"
    source_sessions[0]["scenario_candidates"] = json.dumps(
        ["KB-03", "KB-04"], separators=(",", ":")
    )
    source_sessions[1]["scenario_match_status"] = "needs_review"
    with sessions_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(
            output, fieldnames=source_sessions[0].keys(), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(source_sessions)
    output_dir = tmp_path / "tables"
    result = _run_tables(
        processed_dir,
        output_dir,
        "--allow-minh-hoa",
    )
    assert result.returncode == 0, result.stderr

    source_events = _read_source_csv(processed_dir / "events.csv")
    source_sessions = _read_source_csv(sessions_path)
    o1 = _read_output_csv(output_dir / "MINH_HOA_O1_sessions.csv")
    o2 = _read_output_csv(output_dir / "MINH_HOA_O2_events_by_scenario.csv")
    o3_logins = _read_output_csv(output_dir / "MINH_HOA_O3_logins.csv")
    o6_sessions = _read_output_csv(
        output_dir / "MINH_HOA_O6_sessions_by_source_protocol.csv"
    )
    o6_logins = _read_output_csv(
        output_dir / "MINH_HOA_O6_logins_by_source_protocol.csv"
    )
    assert len(o1) == len(source_sessions)
    assert {row["session_id"] for row in o1} == {
        row["session_id"] for row in source_sessions
    }
    assert any(row["scenario_match_status"] == "ambiguous" for row in o1)
    assert any(row["scenario_match_status"] == "needs_review" for row in o1)
    ambiguous = next(
        row for row in o1 if row["scenario_match_status"] == "ambiguous"
    )
    assert json.loads(ambiguous["scenario_candidates"]) == ["KB-03", "KB-04"]
    assert sum(int(row["event_count"]) for row in o2) == len(source_events)
    assert sum(int(row["session_count"]) for row in o6_sessions) == len(source_sessions)
    assert sum(int(row["login_attempt_count"]) for row in o6_logins) == sum(
        int(row["n_login_failed"]) + int(row["n_login_success"])
        for row in source_sessions
    )
    assert sum(int(row["login_count"]) for row in o3_logins) == sum(
        int(row["n_login_failed"]) + int(row["n_login_success"])
        for row in source_sessions
    )

    metadata = (output_dir / "MINH_HOA_O1_sessions.csv").read_text(
        encoding="utf-8"
    ).splitlines()[:6]
    assert metadata[0] == "# DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ"
    assert metadata[1] == "# ĐƠN VỊ ĐẾM: phiên"
    assert "# NGUỒN DỮ LIỆU: run_id=minh_hoa_RUN-TEST; data_origin=minh_hoa" in metadata
    assert "# SCRIPT: analysis.make_tables" in metadata
    assert "# IP nguồn là máy trong lab" in metadata
    login_metadata = (
        output_dir / "MINH_HOA_O3_logins.csv"
    ).read_text(encoding="utf-8")
    assert "Mật khẩu giả của lab" in login_metadata
    markdown_metadata = (
        output_dir / "MINH_HOA_O1_sessions.md"
    ).read_text(encoding="utf-8").splitlines()[0]
    assert markdown_metadata.startswith("<!-- DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ")
    o6_metadata = (output_dir / "MINH_HOA_O6_sessions_by_source_protocol.csv").read_text(
        encoding="utf-8"
    )
    assert "IP nguồn là máy trong lab" in o6_metadata
    assert all(row["password"] for row in o3_logins)
    assert "password" not in result.stdout.lower()
    assert all(row["password"] not in result.stdout for row in o3_logins)
    for path in output_dir.iterdir():
        text = path.read_text(encoding="utf-8")
        metadata_text = (
            text.splitlines()[0]
            if path.suffix == ".md"
            else "\n".join(line for line in text.splitlines() if line.startswith("# "))
        )
        assert "ĐƠN VỊ ĐẾM:" in metadata_text
        assert "NGUỒN DỮ LIỆU:" in metadata_text
        assert "SCRIPT:" in metadata_text


def test_smoke_matrix_is_split_by_sessions_and_logins_and_redacts_passwords(
    tmp_path,
):
    processed_dir = _processed_smoke(tmp_path)
    output_dir = tmp_path / "tables"
    result = _run_tables(
        processed_dir,
        output_dir,
        "--allow-minh-hoa",
    )
    assert result.returncode == 0, result.stderr

    session_rows = _read_output_csv(
        output_dir / "MINH_HOA_O6_sessions_by_source_protocol.csv"
    )
    login_rows = _read_output_csv(
        output_dir / "MINH_HOA_O6_logins_by_source_protocol.csv"
    )
    expected_sessions = {
        (row["src_ip"], row["protocol"]): int(row["session_count"])
        for row in session_rows
    }
    assert expected_sessions == {
        ("192.168.239.10", "ssh"): 3,
        ("192.168.239.10", "telnet"): 2,
        ("192.168.239.1", "ssh"): 2,
        ("192.168.239.1", "telnet"): 1,
    }
    assert sum(int(row["session_count"]) for row in session_rows) == 8
    protocol_counts = {}
    for row in session_rows:
        protocol_counts[row["protocol"]] = (
            protocol_counts.get(row["protocol"], 0) + int(row["session_count"])
        )
    assert protocol_counts == {"ssh": 5, "telnet": 3}
    assert sum(int(row["login_attempt_count"]) for row in login_rows) == 8
    assert all(row["unassigned_sessions"] for row in session_rows)

    login_rows_o3 = _read_output_csv(output_dir / "MINH_HOA_O3_logins.csv")
    assert login_rows_o3
    assert {row["password"] for row in login_rows_o3} == {"[ĐÃ ẨN]"}
    assert "LabOnly-2026" not in result.stdout


def test_lab_o3_marks_passwords_as_fake_and_never_prints_them(tmp_path):
    processed_dir = _processed_smoke(tmp_path, data_origin="lab")
    output_dir = tmp_path / "lab-tables"
    result = _run_tables(processed_dir, output_dir)
    assert result.returncode == 0, result.stderr
    o3_path = output_dir / "O3_logins.csv"
    o3_text = o3_path.read_text(encoding="utf-8")
    o3_rows = _read_output_csv(o3_path)
    assert "Mật khẩu giả của lab" in o3_text
    assert o3_rows
    assert all(row["password"] != "[ĐÃ ẨN]" for row in o3_rows)
    assert all(row["password"] not in result.stdout for row in o3_rows)
    assert all(
        path.name.startswith(("O1_", "O2_", "O3_", "O4_", "O5_", "O6_"))
        for path in output_dir.iterdir()
    )
    assert "LabOnly-2026" not in result.stdout


def test_timeline_starts_at_connect_and_scenario_selects_unique_session(tmp_path):
    processed_dir = _processed_smoke(tmp_path)
    sessions = _read_source_csv(processed_dir / "sessions.csv")
    events = _read_source_csv(processed_dir / "events.csv")
    first_session = next(
        row["session_id"]
        for row in sessions
        if any(
            event["session_id"] == row["session_id"]
            and event["event_type"] == "cowrie.session.connect"
            for event in events
        )
    )
    output_dir = tmp_path / "timeline"
    by_session = _run_tables(
        processed_dir,
        output_dir,
        "--session",
        first_session,
        "--allow-minh-hoa",
    )
    assert by_session.returncode == 0, by_session.stderr
    timeline_path = output_dir / "MINH_HOA_O4_timeline.csv"
    timeline = _read_output_csv(timeline_path)
    connect_index = next(
        index
        for index, row in enumerate(timeline)
        if row["event_type"] == "cowrie.session.connect"
    )
    assert timeline[connect_index]["relative_seconds"] == "0"
    relative = [float(row["relative_seconds"]) for row in timeline]
    assert relative == sorted(relative)
    assert "password" not in by_session.stdout.lower()

    source_sessions = processed_dir / "sessions.csv"
    rows = _read_source_csv(source_sessions)
    rows[0]["scenario_id"] = "KB-03"
    rows[0]["scenario_match_status"] = "matched"
    rows[0]["scenario_candidates"] = ""
    with source_sessions.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    by_scenario = _run_tables(
        processed_dir,
        tmp_path / "timeline-scenario",
        "--scenario",
        "KB-03",
        "--allow-minh-hoa",
    )
    assert by_scenario.returncode == 0, by_scenario.stderr
    assert (tmp_path / "timeline-scenario" / "MINH_HOA_O4_timeline.csv").is_file()


def test_ambiguous_scenario_requires_session_id(tmp_path):
    processed_dir = _processed_fixture(tmp_path)
    sessions_path = processed_dir / "sessions.csv"
    rows = _read_source_csv(sessions_path)
    rows[0]["scenario_id"] = "KB-03"
    rows[1]["scenario_id"] = "KB-03"
    with sessions_path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    output_dir = tmp_path / "ambiguous"
    result = _run_tables(
        processed_dir,
        output_dir,
        "--scenario",
        "KB-03",
        "--allow-minh-hoa",
    )
    assert result.returncode == 2
    assert "khớp nhiều phiên" in result.stderr
    assert "--session" in result.stderr
    assert not output_dir.exists()


def test_non_lab_requires_flag_and_cannot_write_into_results(tmp_path):
    processed_dir = _processed_fixture(tmp_path)
    without_flag_dir = tmp_path / "without-flag"
    result = _run_tables(processed_dir, without_flag_dir)
    assert result.returncode == 2
    assert "--allow-minh-hoa" in result.stderr
    assert not without_flag_dir.exists()

    results_dir = PROJECT_ROOT / "results" / "MINH_HOA_TEST"
    result = _run_tables(
        processed_dir,
        results_dir,
        "--allow-minh-hoa",
    )
    assert result.returncode == 2
    assert "thư mục tạm ngoài workspace" in result.stderr
    assert not results_dir.exists()


def test_output_under_raw_is_rejected_without_creating_directory(tmp_path):
    processed_dir = _processed_fixture(tmp_path)
    raw_output = PROJECT_ROOT / "data" / "raw" / "TABLES-MUST-NOT-EXIST"
    result = _run_tables(
        processed_dir,
        raw_output,
        "--allow-minh-hoa",
    )
    assert result.returncode == 2
    assert "data/raw" in result.stderr
    assert not raw_output.exists()


def test_table_outputs_are_byte_reproducible(tmp_path):
    processed_dir = _processed_fixture(tmp_path)
    output_dir = tmp_path / "reproducible"
    first = _run_tables(
        processed_dir,
        output_dir,
        "--allow-minh-hoa",
    )
    assert first.returncode == 0, first.stderr
    before = {
        path.name: path.read_bytes()
        for path in output_dir.iterdir()
        if path.is_file()
    }
    second = _run_tables(
        processed_dir,
        output_dir,
        "--allow-minh-hoa",
    )
    assert second.returncode == 0, second.stderr
    after = {
        path.name: path.read_bytes()
        for path in output_dir.iterdir()
        if path.is_file()
    }
    assert after == before


def test_o3_counts_each_command_once_and_matches_o1(tmp_path):
    """ISS-05: command.failed đi kèm command.input không làm lệnh bị đếm hai lần."""
    processed_dir = _processed_fixture(tmp_path)
    output_dir = tmp_path / "tables"
    result = _run_tables(processed_dir, output_dir, "--allow-minh-hoa")
    assert result.returncode == 0, result.stderr

    events = _read_source_csv(processed_dir / "events.csv")
    assert any(row["event_type"] == "cowrie.command.failed" for row in events)
    o3 = {
        row["command_root"]: int(row["command_count"])
        for row in _read_output_csv(output_dir / "MINH_HOA_O3_commands.csv")
    }
    assert o3["no-such-command"] == 1
    sessions = _read_source_csv(processed_dir / "sessions.csv")
    assert sum(o3.values()) == sum(int(row["n_commands"]) for row in sessions)


def test_o3_command_root_strips_compound_separators_and_counts_compound():
    """ISS-07: gốc lệnh cắt trước ;/&&/||/| và đếm riêng số dòng lệnh ghép/pipe."""
    from analysis.make_tables import _command_root, _o3_command_rows

    assert _command_root("whoami; uname -a; hostname; id") == "whoami"
    assert _command_root("echo 'test' | crontab -") == "echo"
    assert _command_root("id&&pwd") == "id"
    assert _command_root("ls||true") == "ls"

    events = [
        {"event_type": "cowrie.command.input", "command": "whoami"},
        {"event_type": "cowrie.command.input", "command": "whoami; uname -a; hostname; id"},
        {"event_type": "cowrie.command.input", "command": "echo 'line' >> ~/.ssh/authorized_keys"},
        {"event_type": "cowrie.command.input", "command": "echo '* * * * * true' | crontab -"},
        {"event_type": "cowrie.command.input", "command": "id&&pwd"},
        {"event_type": "cowrie.command.failed", "command": "whoami; uname -a; hostname; id"},
    ]
    rows = {row["command_root"]: row for row in _o3_command_rows(events)}
    assert "whoami;" not in rows
    assert rows["whoami"] == {
        "command_root": "whoami",
        "command_count": "2",
        "compound_count": "1",
    }
    assert rows["echo"] == {
        "command_root": "echo",
        "command_count": "2",
        "compound_count": "1",
    }
    assert rows["id"] == {
        "command_root": "id",
        "command_count": "1",
        "compound_count": "1",
    }
    assert sum(int(row["command_count"]) for row in rows.values()) == 5
