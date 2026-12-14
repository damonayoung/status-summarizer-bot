"""The faithfulness check for the weekly status report, and its gate."""

import contextlib
import copy
import io

import pytest

import faithfulness as f
from faithfulness import UnfaithfulReportError

GOOD = """# Weekly Program Status (2026-12-14)

## 1. AT-A-GLANCE DASHBOARD

| Area | Status | Key Metric |
|---|---|---|
| Platform | 🟢 On Track | 10K concurrent users (target 8K, +25%); 99.97% uptime |
| Features | 🟠 At Risk | Sprint 42 at 42/76 pts (55%) |

## 3. TOP RISKS & MITIGATIONS

- Okta SSO (ENG-1234, Sarah Chen) is due Nov 15 and may slip a week to Nov 22.
- Read replicas (ENG-1235, Mike Davis) are due Oct 30.
- Mike is also fixing AWS costs, up 25% month over month, by Oct 31.

## 7. METRICS SNAPSHOT

- Velocity 42 pts, up from 38 (+10.5%). Open bugs 23, down from 31 (-25.8%).
- Code coverage 78% against an 80% target. Support tickets down 15%.

*Generated automatically by Status Summarizer Bot | 2026-12-14 02:00:00*
"""


@pytest.fixture(scope="module")
def sources(main_v2, config):
    with contextlib.redirect_stdout(io.StringIO()):
        return main_v2.ingest_all_sources(config, None)


@pytest.fixture(scope="module")
def prompt(main_v2, config, sources):
    return main_v2.build_prompt(sources, config, None)


def problems_for(extra_line, sources, prompt):
    return f.check_weekly_report(GOOD + "\n" + extra_line + "\n", sources, prompt)


def test_a_report_built_from_the_inputs_passes(sources, prompt):
    assert f.check_weekly_report(GOOD, sources, prompt) == []


def test_title_and_footer_dates_are_not_the_models_claims(sources, prompt):
    """The run date in the title and footer is added by the pipeline."""
    assert (12, 14) not in f.dates_in(sources)
    assert f.check_weekly_report(GOOD, sources, prompt) == []


def test_people_are_read_from_tickets_and_messages(sources):
    assert {("Sarah", "Chen"), ("Mike", "Davis")} <= f.people_in(sources)
    assert not any(last == "Team" for _, last in f.people_in(sources))


@pytest.mark.parametrize("line, expected", [
    ("- Tracked in ENG-9999.", "ENG-9999 does not exist"),
    ("- The CDN cutover is set for Dec 25.", "Dec 25 is not a date in the inputs"),
    ("- The AWS overrun is $48K this month.", "$48K is not an amount in the inputs"),
    ("- Churn rose 37.3% this week.", "37.3% cannot be derived"),
    ("- Owner: Mike Johnson.", '"Mike Johnson" is not a name in the inputs'),
])
def test_an_invented_statement_is_caught(line, expected, sources, prompt):
    problems = problems_for(line, sources, prompt)
    assert len(problems) == 1
    assert expected in problems[0]


@pytest.mark.parametrize("line", [
    "- Okta may slip one week, to Nov 22.",          # a week after the Nov 15 due date
    "- Production rollout is proposed for Oct 28.",  # from a Slack reply
    "- Google and Microsoft SSO ship November 1.",   # month written in full
    "- Sales estimates $2M ARR from white-label.",
    "- Sarah and Mike are both stretched.",          # first names alone
    "- Sprint progress is 42/76, or 55%.",
])
def test_a_supported_statement_is_not_flagged(line, sources, prompt):
    assert problems_for(line, sources, prompt) == []


def test_percentages_follow_only_from_numbers_on_the_same_line():
    sources = "Sprint Velocity: 42 story points (up from 38 last sprint)\nBug Backlog: 23 open bugs (down from 31)"
    derived = f.derivable_percents(sources)

    assert any(abs(value - 10.53) < 0.01 for value in derived)       # 38 -> 42
    assert any(abs(value - 25.81) < 0.01 for value in derived)       # 31 -> 23
    assert not any(abs(value - 45.24) < 0.01 for value in derived)   # 42 -> 23, different lines


def with_mode(config, mode):
    changed = copy.deepcopy(config)
    changed["faithfulness"] = {"mode": mode}
    return changed


def test_gate_passes_a_faithful_report(main_v2, config, sources, tmp_path, capsys):
    assert main_v2.enforce_weekly_faithfulness(GOOD, sources, with_mode(config, "fail"), None, str(tmp_path)) == []
    assert not (tmp_path / "rejected").exists()


def test_gate_stops_the_run_and_keeps_the_report(main_v2, config, sources, tmp_path, capsys):
    bad = GOOD + "\n- Owner: Mike Johnson, tracked in ENG-9999.\n"

    with pytest.raises(UnfaithfulReportError) as raised:
        main_v2.enforce_weekly_faithfulness(bad, sources, with_mode(config, "fail"), None, str(tmp_path))

    assert len(raised.value.problems) == 2
    saved = list((tmp_path / "rejected").glob("weekly_summary_*.md"))
    assert len(saved) == 1
    assert "ENG-9999 does not exist" in saved[0].read_text(encoding="utf-8")


def test_gate_warn_and_off_modes(main_v2, config, sources, tmp_path, capsys):
    bad = GOOD + "\n- Tracked in ENG-9999.\n"

    assert len(main_v2.enforce_weekly_faithfulness(bad, sources, with_mode(config, "warn"), None, str(tmp_path))) == 1
    assert main_v2.enforce_weekly_faithfulness(bad, sources, with_mode(config, "off"), None, str(tmp_path)) == []
    assert not (tmp_path / "rejected").exists()
