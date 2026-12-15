"""The column adapter that maps the cyber sample files onto the names the pipeline reads."""

import pandas as pd

from cyber_schema import normalize_cyber_source

AS_OF = pd.Timestamp("2025-12-02")


def normalize(source_key, rows, capsys=None):
    new_rows, _ = normalize_cyber_source(source_key, rows, pd.DataFrame(rows), AS_OF)
    return new_rows


def test_open_finding_past_its_own_sla_is_a_breach(capsys):
    rows = normalize("vulnerability_findings", [
        {"VulnID": "V-1", "Status": "Open", "Age_Days": 83, "SLA_Days": 30, "ExploitAvailable": "Yes"},
    ])
    assert rows[0]["SLAStatus"] == "BREACH"
    assert rows[0]["FindingID"] == "V-1"
    assert rows[0]["DaysOpen"] == 83
    assert rows[0]["ExploitAvailable"] == "Yes"
    assert "ExploitInWild" not in rows[0]  # an available exploit is not one seen in use


def test_finding_inside_its_sla_is_not_a_breach(capsys):
    rows = normalize("vulnerability_findings", [
        {"VulnID": "V-2", "Status": "Open", "Age_Days": 30, "SLA_Days": 30},
    ])
    assert rows[0]["SLAStatus"] == "WITHIN_SLA"


def test_closed_finding_is_never_a_breach(capsys):
    rows = normalize("vulnerability_findings", [
        {"VulnID": "V-3", "Status": "Remediated", "Age_Days": 200, "SLA_Days": 30},
    ])
    assert rows[0]["SLAStatus"] == "WITHIN_SLA"


def test_only_a_failed_control_is_a_gap(capsys):
    rows = normalize("security_controls", [
        {"ControlID": "C-1", "Domain": "IAM", "Status": "Fail"},
        {"ControlID": "C-2", "Domain": "IAM", "Status": "At Risk"},
        {"ControlID": "C-3", "Domain": "IAM", "Status": "Healthy"},
    ])
    assert [row["GapFlag"] for row in rows] == ["Yes", "No", "No"]
    assert rows[0]["CISPDomain"] == "IAM"


def test_days_overdue_is_measured_to_the_as_of_date(capsys):
    rows = normalize("security_program_tasks", [
        {"TaskID": "T-1", "Status": "In Progress", "DueDate": "2025-11-30", "BlockerFlag": "No"},
        {"TaskID": "T-2", "Status": "In Progress", "DueDate": "2025-12-15", "BlockerFlag": "Yes"},
        {"TaskID": "T-3", "Status": "Completed", "DueDate": "2025-10-01", "BlockerFlag": "No"},
    ])
    assert [row["DaysOverdue"] for row in rows] == [2, 0, 0]
    assert rows[1]["BlockedBy"] == "Blocker flagged"
    assert rows[0]["BlockedBy"] == "None"


def test_unknown_source_is_returned_unchanged(capsys):
    rows = [{"Anything": 1}]
    assert normalize("threat_intel", rows) == rows


def test_missing_values_are_not_invented(capsys):
    """The files carry no CVE or maturity score; the adapter must not make one up."""
    vuln = normalize("vulnerability_findings", [
        {"VulnID": "V-1", "Status": "Open", "Age_Days": 5, "SLA_Days": 30},
    ])[0]
    control = normalize("security_controls", [
        {"ControlID": "C-1", "Domain": "IAM", "Status": "Fail"},
    ])[0]
    assert "CVE" not in vuln
    assert "MaturityScore" not in control
