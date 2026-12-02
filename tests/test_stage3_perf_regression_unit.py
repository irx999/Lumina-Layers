"""Exercise the performance checker through its command-line entry point."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_perf_regression.py"


def _report() -> dict:
    metrics = dict(total_s=10, s06_s=1, s07_s=2, s11_s=3, peak_memory_mb=100)
    return {
        "datasets": [{
            "name": "small",
            "target_width_mm": 60,
            "image_sha256": "a" * 64,
            "lut_sha256": "b" * 64,
            "cold_start": metrics,
            "summary": {name: {"median": value, "warm_median": value}
                        for name, value in metrics.items()},
        }]
    }


def _compare(tmp_path: Path, baseline: dict, current: dict, *args: str) -> subprocess.CompletedProcess:
    baseline_path = tmp_path / "baseline.json"
    current_path = tmp_path / "current.json"
    baseline_path.write_text(json.dumps(baseline), encoding="utf-8")
    current_path.write_text(json.dumps(current), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--baseline", str(baseline_path),
         "--current", str(current_path), *args],
        capture_output=True, text=True, timeout=10, check=False,
    )


@pytest.mark.parametrize(("seconds", "expected_code"), [(10, 0), (12, 1), (14, 2)])
def test_reports_same_workload_regressions(tmp_path: Path, seconds: int, expected_code: int) -> None:
    current = _report()
    current["datasets"][0]["summary"]["total_s"]["warm_median"] = seconds
    assert _compare(tmp_path, _report(), current).returncode == expected_code


@pytest.mark.parametrize("side", ["baseline", "current"])
def test_missing_warm_sample_does_not_pass(tmp_path: Path, side: str) -> None:
    reports = {"baseline": _report(), "current": _report()}
    # An all-run median is not a warm measurement.
    del reports[side]["datasets"][0]["summary"]["s11_s"]["warm_median"]
    result = _compare(tmp_path, **reports)
    assert result.returncode == 2
    assert f"small.s11_s: missing or invalid {side} warm measurement" in result.stdout


def test_missing_cold_sample_does_not_fall_back_to_warm(tmp_path: Path) -> None:
    current = _report()
    del current["datasets"][0]["cold_start"]["total_s"]
    result = _compare(tmp_path, _report(), current, "--use-cold-start")
    assert result.returncode == 2
    assert "small.total_s: missing or invalid current cold measurement" in result.stdout


@pytest.mark.parametrize("value", [None, True, -1, float("nan"), "0"])
def test_invalid_metrics_are_rejected(tmp_path: Path, value: object) -> None:
    current = _report()
    current["datasets"][0]["summary"]["peak_memory_mb"]["warm_median"] = value
    result = _compare(tmp_path, _report(), current)
    assert result.returncode == 2
    assert "small.peak_memory_mb: missing or invalid current warm measurement" in result.stdout


@pytest.mark.parametrize("field", ["image_sha256", "lut_sha256", "target_width_mm"])
@pytest.mark.parametrize("legacy", [False, True])
def test_different_or_unverified_workloads_do_not_compare(
    tmp_path: Path, field: str, legacy: bool,
) -> None:
    baseline = _report()
    if legacy:
        del baseline["datasets"][0][field]
    else:
        baseline["datasets"][0][field] = 120 if field == "target_width_mm" else "c" * 64
    result = _compare(tmp_path, baseline, _report())
    assert result.returncode == 2
    assert "workload differs or is unverified" in result.stdout
