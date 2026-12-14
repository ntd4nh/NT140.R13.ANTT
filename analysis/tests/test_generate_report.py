import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RUN01_RESULTS = PROJECT_ROOT / "results" / "RUN-01"


def _run_report(results_dir: Path, out_report: Path, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "analysis.generate_report",
            "--results-dir",
            str(results_dir),
            "--out-report",
            str(out_report),
            *extra,
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )


def test_generate_report_has_all_h9_sections_and_run01_numbers(tmp_path):
    out_report = tmp_path / "security_report.md"
    res = _run_report(RUN01_RESULTS, out_report)
    assert res.returncode == 0, res.stderr

    text = out_report.read_text(encoding="utf-8")
    for heading in [
        "## 1. Tóm tắt",
        "## 2. Phạm vi và phương pháp",
        "## 3. Thống kê tổng quan (O2, O3, O6)",
        "## 4. Diễn biến sự kiện chính (O4)",
        "## 5. Phân loại hành vi (H.6)",
        "## 6. Observable / IOC có ngữ cảnh (H.7)",
        "## 7. Mapping MITRE ATT&CK có căn cứ (H.8)",
        "## 8. Deception và điểm lộ (WP-13, O7)",
        "## 9. Giới hạn",
        "## 10. Khuyến nghị phòng vệ (gắn với hành vi đã quan sát)",
    ]:
        assert heading in text

    assert "**13 phiên**" in text
    assert "**19 lần đăng nhập**" in text
    assert "**27 lệnh**" in text
    assert "**121 sự kiện**" in text
    assert "**41 observable**" in text
    assert "**13 kỹ thuật ATT&CK**" in text
    assert "**11 điểm lộ**" in text
    assert "B1=2, B2=8, B3=4, B4=0, B5=1" in text


def test_generate_report_is_byte_reproducible(tmp_path):
    out_report = tmp_path / "repro_report.md"
    first = _run_report(RUN01_RESULTS, out_report)
    assert first.returncode == 0, first.stderr
    before = out_report.read_bytes()

    second = _run_report(RUN01_RESULTS, out_report)
    assert second.returncode == 0, second.stderr
    after = out_report.read_bytes()
    assert after == before


def test_generate_report_guards_raw_and_non_lab(tmp_path):
    raw_out = PROJECT_ROOT / "data" / "raw" / "must_not_exist.md"
    res_raw = _run_report(RUN01_RESULTS, raw_out)
    assert res_raw.returncode == 2
    assert not raw_out.exists()

    minh_hoa_res = tmp_path / "minh_hoa_results"
    shutil.copytree(RUN01_RESULTS, minh_hoa_res)
    o1 = minh_hoa_res / "O1_sessions.csv"
    o1.write_text(
        o1.read_text(encoding="utf-8").replace("data_origin=lab", "data_origin=minh_hoa"),
        encoding="utf-8",
    )

    out_no_flag = tmp_path / "no_flag.md"
    res_no_flag = _run_report(minh_hoa_res, out_no_flag)
    assert res_no_flag.returncode == 2
    assert not out_no_flag.exists()

    out_in_ws = PROJECT_ROOT / "report" / "MUST_NOT_EXIST_MINH_HOA.md"
    res_in_ws = _run_report(minh_hoa_res, out_in_ws, "--allow-minh-hoa")
    assert res_in_ws.returncode == 2
    assert not out_in_ws.exists()

    out_ok = tmp_path / "minh_hoa_report.md"
    res_ok = _run_report(minh_hoa_res, out_ok, "--allow-minh-hoa")
    assert res_ok.returncode == 0, res_ok.stderr
    assert "DỮ LIỆU MINH HỌA – KHÔNG DÙNG TRONG KẾT QUẢ" in out_ok.read_text(encoding="utf-8")
