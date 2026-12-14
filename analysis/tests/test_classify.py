import csv
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUN01_PROCESSED = PROJECT_ROOT / "data" / "processed" / "RUN-01"
RUN01_RESULTS = PROJECT_ROOT / "results" / "RUN-01"


def _read_csv_skip_comments(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(line for line in source if not line.startswith("#")))


def _run_classify(run_dir: Path, out_dir: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "analysis.classify",
            "--run-dir",
            str(run_dir),
            "--out-results",
            str(out_dir),
            *extra,
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_classify_matches_run01_reference_outputs(tmp_path):
    """Tích hợp WP-12 vào analysis.classify phải cho cùng kết quả với WP-11 trên RUN-01."""
    out_dir = tmp_path / "run01-classify"
    res = _run_classify(RUN01_PROCESSED, out_dir)
    assert res.returncode == 0, res.stderr

    actual_beh = _read_csv_skip_comments(out_dir / "behavior.csv")
    expected_beh = _read_csv_skip_comments(RUN01_RESULTS / "behavior.csv")
    assert actual_beh == expected_beh

    actual_obs = _read_csv_skip_comments(out_dir / "observable.csv")
    expected_obs = _read_csv_skip_comments(RUN01_RESULTS / "observable.csv")
    assert actual_obs == expected_obs

    eval_text = (out_dir / "danh_gia_phan_loai.md").read_text(encoding="utf-8")
    assert "**13/13**" in eval_text

    att_text = (out_dir / "attack_mapping.md").read_text(encoding="utf-8")
    for tech in [
        "T1110",
        "T1110.001",
        "T1110.003",
        "T1033",
        "T1082",
        "T1016",
        "T1083",
        "T1057",
        "T1087.001",
        "T1098.004",
        "T1053.003",
        "T1070.003",
        "T1059.004",
    ]:
        assert f"| {tech} |" in att_text


def test_classify_does_not_use_scenario_id_for_labeling(tmp_path):
    """Xóa scenario_id không làm thay đổi nhãn B1–B5 hay thuộc tính gán cho phiên."""
    copy_dir = tmp_path / "run01-no-scenario"
    shutil.copytree(RUN01_PROCESSED, copy_dir)
    for name in ("sessions.csv", "events.csv"):
        path = copy_dir / name
        rows = _read_csv_skip_comments(path)
        for row in rows:
            row["scenario_id"] = ""
        with path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    out_dir = tmp_path / "out-no-scenario"
    res = _run_classify(copy_dir, out_dir)
    assert res.returncode == 0, res.stderr

    actual = _read_csv_skip_comments(out_dir / "behavior.csv")
    expected = _read_csv_skip_comments(RUN01_RESULTS / "behavior.csv")
    assert [(r["session_id"], r["nhan"], r["thuoc_tinh"]) for r in actual] == [
        (r["session_id"], r["nhan"], r["thuoc_tinh"]) for r in expected
    ]


def test_classify_byte_reproducible(tmp_path):
    out_dir = tmp_path / "repro"
    first = _run_classify(RUN01_PROCESSED, out_dir)
    assert first.returncode == 0, first.stderr
    before = {p.name: p.read_bytes() for p in out_dir.iterdir() if p.is_file()}

    second = _run_classify(RUN01_PROCESSED, out_dir)
    assert second.returncode == 0, second.stderr
    after = {p.name: p.read_bytes() for p in out_dir.iterdir() if p.is_file()}
    assert after == before


def test_classify_guards_raw_and_non_lab_origins(tmp_path):
    raw_out = PROJECT_ROOT / "data" / "raw" / "MUST-NOT-EXIST"
    res_raw = _run_classify(RUN01_PROCESSED, raw_out)
    assert res_raw.returncode == 2
    assert not raw_out.exists()

    tham_khao_dir = tmp_path / "tham-khao-proc"
    shutil.copytree(RUN01_PROCESSED, tham_khao_dir)
    for name in ("sessions.csv", "events.csv"):
        path = tham_khao_dir / name
        rows = _read_csv_skip_comments(path)
        for row in rows:
            row["data_origin"] = "tham_khao"
        with path.open("w", encoding="utf-8", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

    out_no_flag = tmp_path / "out-no-flag"
    res_no_flag = _run_classify(tham_khao_dir, out_no_flag)
    assert res_no_flag.returncode == 2
    assert not out_no_flag.exists()

    out_ok = tmp_path / "out-tham-khao"
    res_ok = _run_classify(tham_khao_dir, out_ok, "--allow-minh-hoa")
    assert res_ok.returncode == 0, res_ok.stderr
    obs_path = out_ok / "MINH_HOA_observable.csv"
    assert obs_path.is_file()
    obs_text = obs_path.read_text(encoding="utf-8")
    assert "[ĐÃ ẨN]" in obs_text
    assert "LabOnly-2026" not in obs_text
