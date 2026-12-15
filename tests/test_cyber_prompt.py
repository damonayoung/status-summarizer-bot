"""What the cyber model is given: the data block in its prompt, checked against the files."""

import contextlib
import csv
import io

import pytest

import faithfulness as f
from conftest import SAMPLE_DATA

CYBER = SAMPLE_DATA / "day3_cyber"


def read(name):
    with open(CYBER / name, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture(scope="module")
def prompt(cyber_context, config):
    from cyber_prompt_builder import build_data_driven_cyber_prompt
    with contextlib.redirect_stdout(io.StringIO()):
        return build_data_driven_cyber_prompt(cyber_context, config, "sentient_cyber_pmo")


@pytest.fixture(scope="module")
def data(prompt):
    return f.prompt_data(prompt)


def test_prompt_requires_inferred_links_to_be_labelled(prompt):
    assert "LABEL EVERY INFERRED LINK" in prompt
    assert "any risk you attach to it is inferred" in prompt


def test_every_incident_is_given_with_its_date(data):
    rows = read("security_incidents.csv")
    given = data["incident_trends"]["incidents"]

    assert len(given) == len(rows) == 13
    assert {(i["incident_id"], i["date"]) for i in given} == {(r["IncidentID"], r["Date"]) for r in rows}
    assert [i["date"] for i in given] == sorted(i["date"] for i in given)


def test_slowest_to_resolve_is_the_true_maximum(data):
    """A report once called INC-2025-005 (16.2h) the slowest; the model had seen only five incidents."""
    rows = sorted(read("security_incidents.csv"), key=lambda r: float(r["MTTR_Hours"]), reverse=True)
    slowest = data["incident_trends"]["slowest_to_resolve"]
    assert [i["incident_id"] for i in slowest] == [r["IncidentID"] for r in rows[:3]]
    assert slowest[0] == {"incident_id": "INC-2025-012", "severity": "Medium", "mttr_hours": 21.3}


def test_weekly_incident_counts_are_given(data):
    weekly = data["incident_trends"]["weekly_incidents"]
    assert [w["detected"] for w in weekly] == [int(r["incidents_detected"]) for r in read("security_metrics.csv")]


def test_exfiltration_is_listed_by_type_not_counted_from_an_empty_field(data):
    trends = data["incident_trends"]
    assert trends["exfiltration_attempts"] == ["INC-2025-003"]
    assert trends["exfiltrated_volume_recorded"] is False
    assert "data_exfiltration_incidents" not in trends


def test_every_threat_is_given_with_its_mitre_technique(data):
    """The builder used to read lowercase keys the file does not have, and passed an empty list."""
    rows = read("threat_intel.csv")
    threats = data["threat_intelligence"]
    assert len(threats) == len(rows) == 8
    assert [t["mitre_technique"] for t in threats] == [r["TTP"] for r in rows]
    assert all(t["threat_actor"] for t in threats)


def test_control_gaps_carry_audit_dates_and_the_files_description(data):
    rows = {r["ControlID"]: r for r in read("security_controls.csv")}
    for gap in data["control_gaps_by_domain"]["critical_control_gaps"]:
        row = rows[gap["control_id"]]
        assert gap["last_audit_date"] == row["LastAuditDate"]
        assert gap["next_review_date"] == row["NextReviewDate"]
        assert gap["gap_description"] == row["Notes"]
        assert gap["coverage_pct"] == float(row["CoveragePercent"])


def test_at_risk_controls_are_given(data):
    expected = {r["ControlID"] for r in read("security_controls.csv") if r["Status"] == "At Risk"}
    assert {c["control_id"] for c in data["control_gaps_by_domain"]["at_risk_controls"]} == expected


def test_remediation_components_add_up_to_the_stated_total(data):
    """They were rounded to one decimal each: 0.6 + 0.5 + 0.4 = 1.5 against a stated 1.6."""
    finance = data["financial_exposure_breakdown"]
    parts = finance["remediation_breakdown"]
    assert parts["task_completion_cost_millions"] == 0.45
    assert round(sum(parts.values()), 1) == finance["remediation_investment_millions"] == 1.6


def test_weekly_trend_states_its_span(data):
    debt = data["security_debt"]
    assert len(debt["weekly_trend"]) == 8
    assert debt["weekly_trend_span_weeks"] == 7
    assert (debt["weekly_trend_first_week"], debt["weekly_trend_last_week"]) == ("10/07/25", "11/25/25")


def test_aging_counts_match_the_findings_file(data):
    """high_over_60days was never computed and reached the model as 0; all five High findings are over 60 days."""
    rows = read("vulnerability_findings.csv")
    aging = data["vulnerability_aging_stats"]
    assert aging["high_over_60days"] == sum(r["Severity"] == "High" and int(r["Age_Days"]) > 60 for r in rows) == 5
    assert aging["critical_over_30days"] == sum(r["Severity"] == "Critical" and int(r["Age_Days"]) > 30 for r in rows) == 3


def test_no_field_reaches_the_model_as_a_false_zero_or_blank(data):
    """
    Several fields were read under names the context does not use and so
    reached the model as 0, None or empty. Each is checked against the files.
    """
    vulns = read("vulnerability_findings.csv")
    tasks = read("security_program_tasks.csv")
    aging = data["vulnerability_aging_stats"]
    backlog = data["program_backlog_metrics"]

    assert aging["avg_cvss"] == pytest.approx(sum(float(v["CVSS"]) for v in vulns) / len(vulns), abs=0.01)
    assert all(v["cve"] == "not available" for v in aging["sla_breached_vulns"])
    assert backlog["avg_completion_pct"] == pytest.approx(sum(int(t["PercentComplete"]) for t in tasks) / len(tasks), abs=0.05)
    assert [t["task_id"] for t in backlog["overdue_tasks"]] == ["TASK-002", "TASK-005", "TASK-010"]
    assert all(h["vulnerability_count"] for h in data["vulnerability_hotspots"])
    assert data["compliance_summary"]["by_framework"] == "not available"


def test_stakeholder_counts_use_the_files_own_labels(data):
    people = read("security_stakeholders.csv")
    counts = data["stakeholder_sentiment"]["attitude_counts"]
    assert counts == {"Champion": 4, "Blocker": 3, "Advocate": 3, "Neutral": 2}
    assert sum(counts.values()) == len(people)
    assert sum(data["stakeholder_sentiment"]["exec_update_sentiment_counts"].values()) == len(read("security_exec_updates.csv"))


def test_risk_matrix_counts_every_risk(data):
    """total_risks_mapped was 0: the summary looked for cells one level too high."""
    register = {r["RiskID"]: (r["ImpactLevel"], r["LikelihoodLevel"]) for r in read("security_risk_register.csv")}
    matrix = data["cyber_risk_matrix"]
    placed = {risk: (cell["impact"], cell["likelihood"]) for cell in matrix["occupied_cells"].values() for risk in cell["risk_ids"]}

    assert matrix["total_risks_mapped"] == len(register) == 8
    assert placed == register
    assert matrix["highest_exposure_cell"] == "High_High"


def test_findings_are_described_as_having_an_exploit_available_not_as_exploited(data, prompt):
    """The findings file's ExploitAvailable column was once passed on as 'exploit_in_wild'."""
    import json

    vulns = data["vulnerability_aging_stats"]
    expected = sum(r["ExploitAvailable"] == "Yes" for r in read("vulnerability_findings.csv"))
    assert vulns["with_exploit_available"] == expected == 6
    assert "in_wild" not in json.dumps(data)
    assert 'never "exploited", "actively exploited" or "in the wild"' in prompt


def test_task_005_has_no_recorded_risk(data):
    tasks = {t["task_id"]: t for t in data["program_backlog_metrics"]["overdue_tasks"]}
    assert tasks["TASK-005"]["related_risk_id"] == "not recorded"
    assert tasks["TASK-010"]["related_risk_id"] == "SR-002"


def test_every_remediation_part_is_given_and_must_add_up(data, prompt):
    """The 90-day line once allowed 'max 2 actions', so the $0.45M task cost was dropped."""
    parts = data["financial_exposure_breakdown"]["remediation_breakdown"]
    assert len(parts) == 3 and round(sum(parts.values()), 2) == 1.55
    assert "max 2 actions" not in prompt
    assert "must add up to the total you give" in prompt


def test_attaching_a_domain_total_counts_as_a_link(prompt):
    assert "attaching it to a task or control is a link" in prompt
