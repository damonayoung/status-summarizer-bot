"""The faithfulness check for the cyber PMO report, and its gate."""

import contextlib
import copy
import io

import pytest

import faithfulness as f
from faithfulness import UnfaithfulReportError

SCENARIO = "sentient_cyber_pmo"

GOOD = """# Sentient Cyber PMO (2026-12-14)

# Executive Summary

- Modeled EBITDA impact: **$26.6M** on a $100.0M baseline; raw exposure across 8 risks is $23.6M.
- SR-003 (Cloud Misconfigurations) carries $5.2M; SR-001 carries $4.5M.
- SLA breach rate: 66.7% (8 of 12 findings). VULN-1001 on db-core-payments-01 is 83 days open.
- Failing key controls: CTRL-001, CTRL-007 and CTRL-012. Overdue tasks include TASK-005.
- Compliance (estate-wide) 76%; controls effective 72%.
- Approve remediation by 12/16/25 (proposed deadline).

*Generated automatically by Status Summarizer Bot | 2026-12-14 02:00:00*
"""


@pytest.fixture(scope="module")
def prompt(cyber_context, config):
    from cyber_prompt_builder import build_data_driven_cyber_prompt
    with contextlib.redirect_stdout(io.StringIO()):
        return build_data_driven_cyber_prompt(cyber_context, config, SCENARIO)


@pytest.fixture(scope="module")
def sources(main_v2, config):
    return main_v2._scenario_source_text(config, SCENARIO)


def test_the_prompt_carries_a_data_block(prompt):
    data = f.prompt_data(prompt)
    assert data["report_date"] == "2025-12-02"


def test_a_report_built_from_the_inputs_passes(prompt, sources):
    assert f.check_cyber_report(GOOD, prompt, sources) == []


@pytest.mark.parametrize("line, expected", [
    ("- CTL-IAM-02 (PAM) has no audit in 120 days.", "CTL-IAM-02 does not exist"),
    ("- INC-2024-047: API keys exfiltrated.", "INC-2024-047 does not exist"),
    ("- Patch CVE-2025-1234 within 48 hours.", "CVE-2025-1234 does not exist"),
    ("- Total EBITDA impact: $27.7M.", "$27.7M is not an amount"),
    ("- Cloud Security maturity is 52.0%.", "52.0% cannot be derived"),
    ("- The network segment was last audited 08/03/25.", "Aug 3, 2025 is not a date"),
])
def test_an_invented_statement_is_caught(line, expected, prompt, sources):
    """The first five appeared in reports generated before the gate existed."""
    problems = f.check_cyber_report(GOOD + "\n" + line + "\n", prompt, sources)
    assert len(problems) == 1
    assert expected in problems[0]


def test_a_date_after_the_report_date_is_read_as_a_proposal(prompt, sources):
    assert f.check_cyber_report(GOOD + "\n- Decide by 01/13/26.\n", prompt, sources) == []


def test_sums_of_stated_amounts_are_allowed(prompt, sources):
    # $0.6M control gaps + $0.5M vulnerability remediation
    assert f.check_cyber_report(GOOD + "\n- Controllable spend: $1.1M.\n", prompt, sources) == []


def with_mode(config, mode):
    changed = copy.deepcopy(config)
    changed["faithfulness"] = {"mode": mode}
    return changed


def test_gate_passes_a_faithful_report(main_v2, cyber_context, config, tmp_path, capsys):
    assert main_v2.enforce_cyber_faithfulness(GOOD, cyber_context, with_mode(config, "fail"), SCENARIO, str(tmp_path)) == []


def test_gate_stops_the_run_and_keeps_the_report(main_v2, cyber_context, config, tmp_path, capsys):
    bad = GOOD + "\n- Patch CVE-2025-1234; total impact $27.7M.\n"
    with pytest.raises(UnfaithfulReportError) as raised:
        main_v2.enforce_cyber_faithfulness(bad, cyber_context, with_mode(config, "fail"), SCENARIO, str(tmp_path))

    assert len(raised.value.problems) == 2
    assert len(list((tmp_path / "rejected").glob(f"{SCENARIO}_*.md"))) == 1


def test_gate_off_mode(main_v2, cyber_context, config, tmp_path, capsys):
    bad = GOOD + "\n- Patch CVE-2025-1234.\n"
    assert main_v2.enforce_cyber_faithfulness(bad, cyber_context, with_mode(config, "off"), SCENARIO, str(tmp_path)) == []
