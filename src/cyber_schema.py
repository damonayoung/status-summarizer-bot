"""
Column adapter for the cyber scenario's source files.

The cyber pipeline in main_v2.py reads one set of column names (FindingID,
DaysOpen, GapFlag, DaysOverdue, ...). The sample exports use another (VulnID,
Age_Days, Status, DueDate, ...). This module maps the second onto the first.

It only copies or derives values the file states. A column the file does not
carry (CVE IDs, control maturity scores, task priority) is left absent and
reported, never filled with a default.
"""

from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

CLOSED_VULN_STATUSES = {"closed", "resolved", "remediated", "fixed"}
DONE_TASK_STATUSES = {"completed", "complete", "done", "closed"}
RESOLVED_INCIDENT_STATUSES = {"resolved", "closed"}

# Fields the pipeline can use but the per-row sample files do not carry.
_NOT_CARRIED = {
    "vulnerability_findings": {"CVE": "CVE IDs"},
    "security_controls": {"MaturityScore": "control maturity scores"},
    "security_program_tasks": {"Priority": "task priority"},
}


def _num(value: Any) -> Optional[float]:
    try:
        if value is None or str(value).strip() == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _status(row: Dict[str, Any]) -> str:
    return str(row.get("Status", "")).strip().lower()


def _vulnerability(row: Dict[str, Any], as_of: pd.Timestamp) -> Dict[str, Any]:
    if "FindingID" not in row and "VulnID" in row:
        row["FindingID"] = row["VulnID"]
    age = _num(row.get("Age_Days"))
    if "DaysOpen" not in row and age is not None:
        row["DaysOpen"] = int(age)
    # The findings file says whether a public exploit is available. It does not say
    # whether the exploit has been used, so the field keeps that narrower meaning.
    if "ExploitAvailable" not in row and "ExploitInWild" in row:
        row["ExploitAvailable"] = row["ExploitInWild"]
    # The file states each finding's own SLA; use it instead of a fixed threshold.
    sla = _num(row.get("SLA_Days"))
    if not row.get("SLAStatus") and age is not None and sla is not None:
        still_open = _status(row) not in CLOSED_VULN_STATUSES
        row["SLAStatus"] = "BREACH" if (still_open and age > sla) else "WITHIN_SLA"
    return row


def _control(row: Dict[str, Any], as_of: pd.Timestamp) -> Dict[str, Any]:
    if "CISPDomain" not in row and "Domain" in row:
        row["CISPDomain"] = row["Domain"]
    # A control the audit marked "Fail" is a gap. "At Risk" is counted separately.
    if "GapFlag" not in row and "Status" in row:
        row["GapFlag"] = "Yes" if _status(row) == "fail" else "No"
    return row


def _task(row: Dict[str, Any], as_of: pd.Timestamp) -> Dict[str, Any]:
    if "Title" not in row and "Description" in row:
        row["Title"] = row["Description"]
    if "Workstream" not in row and "Program" in row:
        row["Workstream"] = row["Program"]
    if "CompletionPct" not in row and "PercentComplete" in row:
        row["CompletionPct"] = row["PercentComplete"]
    if "BlockedBy" not in row and "BlockerFlag" in row:
        flagged = str(row["BlockerFlag"]).strip().lower() == "yes"
        row["BlockedBy"] = "Blocker flagged" if flagged else "None"
    if "DaysOverdue" not in row and "DueDate" in row:
        due = pd.to_datetime(row["DueDate"], errors="coerce")
        not_done = _status(row) not in DONE_TASK_STATUSES
        row["DaysOverdue"] = int((as_of - due).days) if (pd.notna(due) and not_done and due < as_of) else 0
    return row


def _compliance(row: Dict[str, Any], as_of: pd.Timestamp) -> Dict[str, Any]:
    if "FrameworkID" not in row and "Framework" in row:
        row["FrameworkID"] = row["Framework"]
    return row


_HANDLERS = {
    "vulnerability_findings": _vulnerability,
    "security_controls": _control,
    "security_program_tasks": _task,
    "compliance_status": _compliance,
}


def normalize_cyber_source(
    source_key: str,
    rows: List[Dict[str, Any]],
    df: pd.DataFrame,
    as_of: pd.Timestamp,
) -> Tuple[List[Dict[str, Any]], pd.DataFrame]:
    """
    Add the column names the cyber pipeline reads to one loaded source.

    Args:
        source_key: Config key of the source (e.g. 'vulnerability_findings')
        rows: Rows as loaded from the CSV
        df: The same rows as a DataFrame
        as_of: The date the data describes; used for days-overdue arithmetic

    Returns:
        (rows, df) with the derived columns added to both
    """
    handler = _HANDLERS.get(source_key)
    if handler is None or not rows:
        return rows, df

    new_rows = [handler(dict(row), as_of) for row in rows]
    added = [key for key in new_rows[0] if key not in rows[0]]

    if df is not None and not df.empty and len(df) == len(new_rows):
        df = df.copy()
        for key in added:
            df[key] = [row.get(key) for row in new_rows]

    for column, label in _NOT_CARRIED.get(source_key, {}).items():
        if column not in new_rows[0]:
            print(f"  ℹ {source_key}: the file has no {column} column, so {label} are reported as not available")

    return new_rows, df
