"""
The cyber scenario's computed inputs, checked against counts taken directly
from the sample files.
"""

import csv

from conftest import SAMPLE_DATA

CYBER = SAMPLE_DATA / "day3_cyber"


def read(name):
    with open(CYBER / name, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def test_as_of_date_comes_from_config(cyber_context, config):
    assert cyber_context["as_of_date"] == str(config["scenarios"]["sentient_cyber_pmo"]["as_of_date"])


def test_sla_breaches_match_the_findings_file(cyber_context):
    expected = {
        row["VulnID"] for row in read("vulnerability_findings.csv")
        if row["Status"].lower() not in {"closed", "resolved", "remediated", "fixed"}
        and float(row["Age_Days"]) > float(row["SLA_Days"])
    }
    breached = {v["finding_id"] for v in cyber_context["vulnerabilities"] if v["is_sla_breach"]}

    assert breached == expected
    assert len(breached) == 8
    assert cyber_context["computed_kpis"]["vulnerability_kpis"]["sla_breach_count"] == 8


def test_control_gaps_are_the_failed_controls(cyber_context):
    expected = {row["ControlID"] for row in read("security_controls.csv") if row["Status"] == "Fail"}
    gaps = {gap["control_id"] for gap in cyber_context["control_gaps"]}

    assert gaps == expected == {"CTRL-001", "CTRL-007", "CTRL-012"}


def test_a_control_without_a_score_is_not_given_one(cyber_context):
    assert all(control["maturity_score"] is None for control in cyber_context["controls"])


def test_overdue_and_blocked_tasks(cyber_context):
    tasks = cyber_context["program_tasks"]
    overdue = {task["task_id"] for task in tasks if task["days_overdue"] > 0}
    blocked = {task["task_id"] for task in tasks if task["blocked_by"] == "Blocker flagged"}
    flagged_in_file = {row["TaskID"] for row in read("security_program_tasks.csv") if row["BlockerFlag"] == "Yes"}

    assert overdue == {"TASK-002", "TASK-005", "TASK-010"}
    assert blocked == flagged_in_file
    assert len(blocked) == 4


def test_two_incidents_are_still_open(cyber_context):
    incident_kpis = cyber_context["computed_kpis"]["incident_kpis"]
    assert incident_kpis["total_incidents"] == 13
    assert incident_kpis["open_incident_ids"] == ["INC-2025-010", "INC-2025-013"]


def test_every_incident_cited_by_another_file_is_in_the_log():
    """Threat intel and the exec updates used to cite an incident the log did not hold."""
    import re

    logged = {row["IncidentID"] for row in read("security_incidents.csv")}
    cited = set()
    for name in ("threat_intel.csv", "security_exec_updates.csv"):
        for row in read(name):
            cited |= set(re.findall(r"INC-\d{4}-\d+", " ".join(row.values())))
    assert cited and cited <= logged


def test_every_task_points_at_a_risk_on_the_register_or_at_none():
    risks = {row["RiskID"] for row in read("security_risk_register.csv")}
    links = [row["RelatedRiskID"] for row in read("security_program_tasks.csv")]
    assert all(link == "" or link in risks for link in links)
    assert sum(1 for link in links if link) == 10


def test_gross_exposure_is_the_sum_of_the_financials_file(cyber_context):
    expected = round(sum(float(row["ExposureMillions"]) for row in read("security_financials.csv")), 1)
    assert round(float(cyber_context["ebitda_impact_components"]["gross_exposure_millions"]), 1) == expected


def test_modeled_total_impact(cyber_context):
    components = cyber_context["ebitda_impact_components"]
    assert round(float(components["total_impact_millions"]), 1) == 26.6
    assert round(float(components["baseline_ebitda_millions"]) - float(components["total_impact_millions"]), 1) == \
        round(float(components["risk_adjusted_ebitda_millions"]), 1)


def test_security_debt_counts_agree_with_the_detail(cyber_context):
    debt = cyber_context["security_debt"]
    assert debt["sla_breaches"] == 8
    assert debt["control_gaps"] == 3
    assert debt["overdue_tasks"] == 3


def test_weekly_metrics_agree_with_the_findings_file(cyber_context):
    """The last weekly row and the detail file must tell the same story."""
    last_week = read("security_metrics.csv")[-1]
    by_severity = {}
    for vuln in cyber_context["vulnerabilities"]:
        by_severity[vuln["severity"]] = by_severity.get(vuln["severity"], 0) + 1

    assert int(last_week["sla_breach_count"]) == 8
    assert int(last_week["critical_vulns_open"]) == by_severity["Critical"]
    assert int(last_week["high_vulns_open"]) == by_severity["High"]


def test_waterfall_components_step_down_to_the_final_figure(cyber_context):
    """The chart hangs each deduction from where the previous one ended; the steps must land on the final bar."""
    components = cyber_context["cyber_ebitda_detailed"]["waterfall_components"]
    labels = [component["label"] for component in components]
    level = components[0]["value"]
    for component in components[1:-1]:
        assert component["value"] <= 0
        level += component["value"]

    assert "Reputational Impact" in labels and "Fraud Risk" not in labels
    assert round(level, 1) == round(components[-1]["value"], 1) == 73.4


def test_mttr_is_averaged_over_resolved_incidents_only(cyber_context):
    """The open incident carries 0.0 hours in the file; counting it pulled the High mean from 11.6h to 9.3h."""
    rows = [r for r in read("security_incidents.csv") if r["Status"] == "Resolved"]
    kpis = cyber_context["computed_kpis"]["incident_kpis"]
    high = [float(r["MTTR_Hours"]) for r in rows if r["Severity"] == "High"]

    assert len(rows) == 11
    assert kpis["mttr_hours"] == round(sum(float(r["MTTR_Hours"]) for r in rows) / len(rows), 1) == 12.3
    assert kpis["mttr_by_severity"]["High"] == round(sum(high) / len(high), 1)


def test_stakeholders_keep_the_files_attitude_and_neutrals_are_not_supporters(cyber_context):
    people = {r["Name"]: r["Attitude"] for r in read("security_stakeholders.csv")}
    quadrants = cyber_context["stakeholder_quadrants"]

    for group in quadrants.values():
        for person in group:
            assert person["tag"] == people[person["name"]]
    assert {p["name"] for p in quadrants["neutral"]} == {n for n, a in people.items() if a == "Neutral"}
    assert sum(len(group) for group in quadrants.values()) == len(people)


def test_recommendation_owners_come_from_the_files(cyber_context):
    recs = cyber_context["cyber_ebitda_detailed"]["recommendations_7day"]
    register = {r["RiskID"]: r["Owner"] for r in read("security_risk_register.csv")}
    failing_owners = [r["Owner"] for r in read("security_controls.csv") if r["Status"] == "Fail"]

    assert recs[0]["owner"] == register["SR-003"]
    assert recs[1]["owner"] == ", ".join(failing_owners)
