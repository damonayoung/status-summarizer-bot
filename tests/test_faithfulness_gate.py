"""The gate that runs the faithfulness check on a CX report before it is written."""

import copy

import pytest

from conftest import REPO_ROOT
from faithfulness import UnfaithfulReportError

SCENARIO = "sentient_cx_risk_radar"
SAMPLE_DIR = REPO_ROOT / "docs" / "sample_output" / SCENARIO


@pytest.fixture(scope="module")
def good_report():
    return sorted(SAMPLE_DIR.glob(f"{SCENARIO}_*.md"))[0].read_text(encoding="utf-8")


@pytest.fixture
def bad_report(good_report):
    """The good report with one invented figure and one invented ticket."""
    return good_report + "\n\nR1 now carries $4.20M of exposure, tracked in CX-9999.\n"


def with_mode(config, mode):
    changed = copy.deepcopy(config)
    changed["faithfulness"] = {"mode": mode}
    return changed


def test_a_faithful_report_passes_and_nothing_is_saved(main_v2, cx_context, config, good_report, tmp_path, capsys):
    problems = main_v2.enforce_cx_faithfulness(good_report, cx_context, with_mode(config, "fail"), SCENARIO, str(tmp_path))

    assert problems == []
    assert not (tmp_path / "rejected").exists()


def test_fail_mode_stops_the_run_and_keeps_the_report_for_review(main_v2, cx_context, config, bad_report, tmp_path, capsys):
    with pytest.raises(UnfaithfulReportError) as raised:
        main_v2.enforce_cx_faithfulness(bad_report, cx_context, with_mode(config, "fail"), SCENARIO, str(tmp_path))

    assert any("$4.20M" in problem for problem in raised.value.problems)
    assert any("CX-9999" in problem for problem in raised.value.problems)

    saved = list((tmp_path / "rejected").glob(f"{SCENARIO}_*.md"))
    assert len(saved) == 1
    text = saved[0].read_text(encoding="utf-8")
    assert text.startswith("<!-- Rejected by the faithfulness check.")
    assert "CX-9999 does not exist" in text
    assert bad_report in text


def test_fail_is_the_default_when_config_says_nothing(main_v2, cx_context, config, bad_report, tmp_path, capsys):
    silent = copy.deepcopy(config)
    silent.pop("faithfulness", None)

    with pytest.raises(UnfaithfulReportError):
        main_v2.enforce_cx_faithfulness(bad_report, cx_context, silent, SCENARIO, str(tmp_path))


def test_warn_mode_reports_and_carries_on(main_v2, cx_context, config, bad_report, tmp_path, capsys):
    problems = main_v2.enforce_cx_faithfulness(bad_report, cx_context, with_mode(config, "warn"), SCENARIO, str(tmp_path))

    assert len(problems) == 2
    assert not (tmp_path / "rejected").exists()
    assert "CX-9999" in capsys.readouterr().out


def test_off_mode_skips_the_check(main_v2, cx_context, config, bad_report, tmp_path, capsys):
    assert main_v2.enforce_cx_faithfulness(bad_report, cx_context, with_mode(config, "off"), SCENARIO, str(tmp_path)) == []


def test_committed_config_uses_fail_mode(config):  # applies to all three scenarios
    assert config["faithfulness"]["mode"] == "fail"
