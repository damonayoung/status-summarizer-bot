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


GAP_LINE = "\n\n- R4 ($1.05M) crosses the $1.0M High threshold by $50K.\n"


def money_problems(problems):
    """Only the dollar-amount findings (a one-line report has no heat map to check)."""
    return [problem for problem in problems if "$" in problem]


def test_the_gap_between_an_exposure_and_a_config_threshold_passes(main_v2, cx_context, config, good_report, tmp_path):
    """A live run was blocked for this true statement: $1.05M - $1.0M = $50K."""
    problems = main_v2.enforce_cx_faithfulness(good_report + GAP_LINE, cx_context, with_mode(config, "fail"),
                                               SCENARIO, str(tmp_path))
    assert problems == []


def test_the_gap_is_only_accepted_against_the_thresholds(cx_context):
    import faithfulness as f

    prompt = ""  # nothing in the prompt to fall back on
    assert money_problems(f.check_cx_report(GAP_LINE, cx_context, prompt, exposure_thresholds_m=[3.0, 1.0, 0.25])) == []
    assert money_problems(f.check_cx_report(GAP_LINE, cx_context, prompt)) == [
        "line 3: $50K is not an exposure, a sum of exposures, or in the prompt"
    ]


def test_a_gap_between_two_exposures_is_still_rejected(cx_context):
    """R2 ($2.45M) minus R4 ($1.05M) = $1.40M: true, but too many such gaps exist to allow them."""
    import faithfulness as f

    line = "\n\n- R2 exceeds R4 by $1.40M.\n"
    problems = money_problems(f.check_cx_report(line, cx_context, "", exposure_thresholds_m=[3.0, 1.0, 0.25]))
    assert problems == ["line 3: $1.40M is not an exposure, a sum of exposures, or in the prompt"]
