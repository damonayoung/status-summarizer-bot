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
import re
from typing import Dict, Iterable, List, Sequence, Set, Tuple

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


def percent_changes(series: Dict[str, Sequence[float]], baselines: Dict[str, float] = None) -> Set[float]:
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


def heat_map_cells(report: str) -> Dict[str, Tuple[str, str]]:
    """
    Read the report's impact-by-likelihood table.

    Returns {risk id: (impact, likelihood)} for every risk named in a cell.
    """
    placements = {}
    columns: List[str] = []
    for line in report.splitlines():
        if not line.strip().startswith("|"):
            if placements:
                break
            columns = []
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if "Likelihood" in cells[0] and "Impact" in cells[0]:
            columns = cells[1:]
            continue
        if not columns or set(cells[0]) <= {"-", ":", " "}:
            continue
        impact = cells[0].strip("* ")
        for likelihood, cell in zip(columns, cells[1:]):
            for risk in re.findall(r"\bR\d+\b", cell):
                placements[risk] = (impact, likelihood)
    return placements
