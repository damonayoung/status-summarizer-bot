"""
A faithfulness check for a model-written report.

The rule: a figure in the report must be traceable to the inputs the model was
given. A dollar amount or percentage passes if it

  * appears in the prompt as written (data values and stated thresholds), or
  * is a sum of risk exposures (dollar amounts), or
  * is a share of total exposure or a change between two values of the same
    weekly metric (percentages).

Record identifiers (risk, Jira, Wrike, HubSpot, Confluence) must exist in the
sample files. Anything that fails is returned with the line it came from, so a
person can decide whether the model invented it or the check is too narrow.

This catches invented figures and wrong arithmetic. It does not judge whether
a correct figure is used to support a sound conclusion.

How strict it is: a figure is compared at the precision the report shows, so
the check is tight for dollar amounts and for percentages given to a decimal
place, and loose for whole-number percentages, where many inputs round to the
same integer. Treat a pass on "63%" as weak evidence and a pass on "38.5%" as
strong evidence.
"""

import itertools
import json
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

MONEY = re.compile(r"\$\s?(\d+(?:\.\d+)?)\s?(M|K)\b")
PERCENT = re.compile(r"(?<![\w.])[-+−]?(\d+(?:\.\d+)?)\s?%")
RECORD_ID = re.compile(r"\b(R\d+|CX-\d+|W-\d+|D-\d+|CONF-\d+)\b")


def _lines(text: str) -> Iterable[Tuple[int, str]]:
    return enumerate(text.splitlines(), start=1)


def subset_sums(values: Sequence[float]) -> Set[float]:
    """Every total that can be made by adding some of the values together."""
    totals = set()
    for size in range(1, len(values) + 1):
        for combo in itertools.combinations(values, size):
            totals.add(round(sum(combo), 4))
    return totals


def _matches(value: float, candidates: Iterable[float], shown_decimals: int) -> bool:
    """True if any candidate rounds to the value at the precision the report used."""
    tolerance = 0.5 * 10 ** (-shown_decimals) + 1e-9
    return any(abs(value - candidate) <= tolerance for candidate in candidates)


def _decimals(number_text: str) -> int:
    return len(number_text.split(".")[1]) if "." in number_text else 0


def money_in_prompt(prompt: str) -> Set[float]:
    """Dollar amounts the prompt states, in millions."""
    found = set()
    for amount, unit in MONEY.findall(prompt):
        found.add(float(amount) if unit == "M" else float(amount) / 1000)
    return found


def percents_in_prompt(prompt: str) -> Set[float]:
    return {float(value) for value in PERCENT.findall(prompt)}


def percent_changes(series: Dict[str, Sequence[float]], baselines: Optional[Dict[str, float]] = None) -> Set[float]:
    """
    The size of the change from an earlier value of a metric to a later one,
    and from a stated baseline to any value of that metric.

    `series` values must be in time order.
    """
    changes = set()
    for name, values in series.items():
        pairs = list(itertools.combinations(values, 2))
        if baselines and name in baselines:
            pairs += [(baselines[name], value) for value in values]
        for start, end in pairs:
            if start:
                changes.add(abs(end - start) / abs(start) * 100)
    return changes


def unsupported_money(report: str, exposures_m: Sequence[float], extra_m: Iterable[float]) -> List[str]:
    allowed = subset_sums(exposures_m) | set(extra_m) | {0.0}
    problems = []
    for number, line in _lines(report):
        for amount, unit in MONEY.findall(line):
            value = float(amount) if unit == "M" else float(amount) / 1000
            decimals = _decimals(amount) + (3 if unit == "K" else 0)
            if not _matches(value, allowed, decimals):
                problems.append(f"line {number}: ${amount}{unit} is not an exposure, a sum of exposures, or in the prompt")
    return problems


def unsupported_percents(report: str, allowed: Iterable[float]) -> List[str]:
    allowed = list(allowed)
    problems = []
    for number, line in _lines(report):
        for value in PERCENT.findall(line):
            if not _matches(float(value), allowed, _decimals(value)):
                problems.append(f"line {number}: {value}% cannot be derived from the inputs")
    return problems


def unknown_record_ids(report: str, known: Set[str]) -> List[str]:
    problems = []
    for number, line in _lines(report):
        for record in RECORD_ID.findall(line):
            if record not in known:
                problems.append(f"line {number}: {record} does not exist in the sample data")
    return problems


LEVEL = re.compile(r"\b(Critical|High|Medium|Low)\b")
RISK_COUNT = re.compile(r"\b(\d+)\s+risks?\b", re.IGNORECASE)
_TAG = re.compile(r"<[^>]+>")


def _table_rows(report: str) -> List[List[str]]:
    """Rows of every table in the report, whether written as Markdown or HTML."""
    rows = []
    for html_row in re.findall(r"<tr[^>]*>(.*?)</tr>", report, flags=re.IGNORECASE | re.DOTALL):
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", html_row, flags=re.IGNORECASE | re.DOTALL)
        rows.append([_TAG.sub("", cell).strip() for cell in cells])
    for line in report.splitlines():
        if line.strip().startswith("|"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
        else:
            rows.append([])  # a break between Markdown tables
    return rows


def heat_map_table(report: str) -> Dict[Tuple[str, str], str]:
    """
    Read the report's impact-by-likelihood table.

    Returns {(impact, likelihood): cell text} for the first such table found.
    """
    table: Dict[Tuple[str, str], str] = {}
    columns: List[str] = []
    for cells in _table_rows(report):
        if not cells:
            if table:
                break
            columns = []
            continue
        header = cells[0].lower()
        if "impact" in header and "likelihood" in header:
            columns = [(LEVEL.search(cell) or [None])[0] for cell in cells[1:]]
            continue
        row_level = LEVEL.search(cells[0])
        if not columns or not row_level:
            continue
        for likelihood, cell in zip(columns, cells[1:]):
            if likelihood:
                table[(row_level.group(1), likelihood)] = cell
    return table


def heat_map_cells(report: str) -> Dict[str, Tuple[str, str]]:
    """{risk id: (impact, likelihood)} for every risk the heat map names in a cell."""
    placements = {}
    for position, cell in heat_map_table(report).items():
        for risk in re.findall(r"\bR\d+\b", cell):
            placements[risk] = position
    return placements


def heat_map_problems(report: str, risks: Sequence[Dict[str, Any]]) -> List[str]:
    """
    Compare each heat-map cell with the register.

    A cell may name its risks, give a count, give a dollar total, or any mix;
    whatever it states is checked against the risks whose impact and likelihood
    put them in that cell.
    """
    table = heat_map_table(report)
    if not table:
        return ["heat map: no impact-by-likelihood table was found"]

    problems = []
    for (impact, likelihood), cell in sorted(table.items()):
        members = [risk for risk in risks if risk.get("impact") == impact and risk.get("likelihood") == likelihood]
        expected_ids = {risk["id"] for risk in members}
        expected_total = sum(float(risk["exposure_millions"]) for risk in members)
        where = f"heat map, {impact} impact / {likelihood} likelihood"
        register = ", ".join(sorted(expected_ids)) or "no risks"

        named = set(re.findall(r"\bR\d+\b", cell))
        if named and named != expected_ids:
            problems.append(f"{where}: shows {', '.join(sorted(named))}; the register puts {register} here")

        count = RISK_COUNT.search(cell)
        if count and int(count.group(1)) != len(members):
            problems.append(f"{where}: says {count.group(1)} risk(s); the register puts {len(members)} here ({register})")

        for amount, unit in MONEY.findall(cell):
            value = float(amount) if unit == "M" else float(amount) / 1000
            # A cell may give its total or list its risks' amounts one by one.
            acceptable = subset_sums([float(risk["exposure_millions"]) for risk in members]) | {expected_total}
            if not _matches(value, acceptable, _decimals(amount) + (3 if unit == "K" else 0)):
                problems.append(f"{where}: says ${amount}{unit}; the register's risks here total ${expected_total:.2f}M")

    placed = {risk for cell in table.values() for risk in re.findall(r"\bR\d+\b", cell)}
    if placed:
        for risk in risks:
            if risk["id"] not in placed:
                problems.append(f"heat map: {risk['id']} is not placed in any cell")
    return problems

# ---------------------------------------------------------------------------
# The CX risk scenario: everything the check needs comes from the computed
# context and the prompt, both of which exist before the model is called.
# ---------------------------------------------------------------------------

CX_WEEKLY_METRICS = ["avg_sentiment_score", "complaints", "escalations", "latency_ms", "blocked_tickets", "trust_index"]


class UnfaithfulReportError(RuntimeError):
    """The report states figures, records or placements that its inputs do not support."""

    def __init__(self, problems: List[str]):
        self.problems = problems
        super().__init__(f"{len(problems)} statement(s) in the report could not be traced to its inputs")


def _to_float(value: Any) -> Optional[float]:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def check_cx_report(report: str, risk_context: Dict[str, Any], prompt: str,
                    sentiment_baseline: Optional[float] = None) -> List[str]:
    """
    Check a CX risk report against the context it was written from.

    Returns a list of problems; an empty list means every checked statement
    traced to an input.
    """
    risks = risk_context.get("risks", [])
    exposures = [float(risk["exposure_millions"]) for risk in risks]
    problems: List[str] = []

    # Heat map: each cell agrees with the register's impact and likelihood.
    problems += heat_map_problems(report, risks)

    # Dollar amounts.
    deals = [amount / 1_000_000 for amount in
             (_to_float(deal.get("AmountUSD")) for deal in risk_context.get("hubspot_raw", [])) if amount is not None]
    problems += unsupported_money(report, exposures, money_in_prompt(prompt) | set(deals))

    # Percentages.
    series: Dict[str, List[float]] = {}
    for metric in CX_WEEKLY_METRICS:
        values = [_to_float(week.get(metric)) for week in risk_context.get("cx_sentiment_trend", [])]
        series[metric] = [value for value in values if value is not None]
    baselines = {"avg_sentiment_score": float(sentiment_baseline)} if sentiment_baseline is not None else None
    total = sum(exposures)
    shares = {amount / total * 100 for amount in subset_sums(exposures)} if total else set()
    problems += unsupported_percents(report, percents_in_prompt(prompt) | percent_changes(series, baselines) | shares)

    # Record identifiers: anything named must appear somewhere in the loaded data.
    raw = json.dumps({key: value for key, value in risk_context.items() if key.endswith("_raw")}, default=str)
    known = set(RECORD_ID.findall(raw)) | {risk["id"] for risk in risks}
    problems += unknown_record_ids(report, known)

    return problems


def find_config_value(node: Any, key: str) -> Any:
    """First value stored under `key` anywhere in a nested config section, or None."""
    if isinstance(node, dict):
        if key in node:
            return node[key]
        children = list(node.values())
    elif isinstance(node, list):
        children = node
    else:
        return None
    for child in children:
        found = find_config_value(child, key)
        if found is not None:
            return found
    return None
