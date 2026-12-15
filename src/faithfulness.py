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
                    sentiment_baseline: Optional[float] = None,
                    exposure_thresholds_m: Iterable[float] = ()) -> List[str]:
    """
    Check a CX risk report against the context it was written from.

    `exposure_thresholds_m` are the config's exposure thresholds in millions. The
    gap between one risk's exposure and one threshold ("crosses the $1.0M line by
    $50K") is accepted. Gaps between other amounts are not: every exposure is a
    multiple of $50K, so allowing them would let almost any round figure through.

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
    gaps = {round(abs(exposure - threshold), 6) for exposure in exposures for threshold in exposure_thresholds_m}
    problems += unsupported_money(report, exposures, money_in_prompt(prompt) | set(deals) | gaps)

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


# ---------------------------------------------------------------------------
# The weekly status scenario. Its inputs are free text (meeting notes, Jira,
# Slack), so the check works from the text the model was given, not from a
# computed context.
# ---------------------------------------------------------------------------

MONTHS = {name: number for number, names in enumerate(
    [("jan", "january"), ("feb", "february"), ("mar", "march"), ("apr", "april"), ("may",), ("jun", "june"),
     ("jul", "july"), ("aug", "august"), ("sep", "sept", "september"), ("oct", "october"),
     ("nov", "november"), ("dec", "december")], start=1) for name in names}
_MONTH_NAMES = "|".join(sorted(MONTHS, key=len, reverse=True))
WORDED_DATE = re.compile(rf"\b({_MONTH_NAMES})\.?\s+(\d{{1,2}})(?:\s*[-–]\s*(\d{{1,2}}))?\b", re.IGNORECASE)
ISO_DATE = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
TICKET_ID = re.compile(r"\b[A-Z]{2,6}-\d+\b")
ANY_MONEY = re.compile(r"\$\s?(\d+(?:[.,]\d+)*)\s?(K|M|B|k|m|b)?\b")
QUANTITY = re.compile(r"(?<![\w.$-])(\d+(?:,\d{3})*(?:\.\d+)?)(K|k)?(?![\w]|\.\d)")
_DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
_SCALE = {"": 1, "k": 1e3, "m": 1e6, "b": 1e9}


def dates_in(text: str) -> Set[Tuple[int, int]]:
    """Every (month, day) a text mentions, in words or as an ISO date; a range gives both ends."""
    found = set()
    for month, day, range_end in WORDED_DATE.findall(text):
        number = MONTHS[month.lower()]
        for value in (day, range_end):
            if value and 1 <= int(value) <= 31:
                found.add((number, int(value)))
    for _, month, day in ISO_DATE.findall(text):
        found.add((int(month), int(day)))
    return found


def _plus_days(date: Tuple[int, int], days: int) -> Tuple[int, int]:
    month, day = date
    day += days
    while day > _DAYS_IN_MONTH[month - 1]:
        day -= _DAYS_IN_MONTH[month - 1]
        month = month % 12 + 1
    return month, day


def unsupported_dates(report: str, sources: str) -> List[str]:
    """
    Dates the report states that the inputs do not.

    A date exactly one week after a source date is accepted, because a status
    report may restate "could slip a week" as the resulting date.
    """
    known = dates_in(sources)
    allowed = known | {_plus_days(date, 7) for date in known}
    names = [None, "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    problems = []
    for number, line in _lines(report):
        for month, day in sorted(dates_in(line) - allowed):
            problems.append(f"line {number}: {names[month]} {day} is not a date in the inputs, or one week after one")
    return problems


def _quantities(line: str) -> List[float]:
    values = []
    for digits, suffix in QUANTITY.findall(line):
        values.append(float(digits.replace(",", "")) * (1000 if suffix else 1))
    return values


def derivable_percents(sources: str) -> Set[float]:
    """
    Percentages that follow from two numbers stated on the same line of the
    inputs: the change from one to the other, either way round, and one as a
    share of the other ("42 points (up from 38)", "42/76 points").
    """
    derived = set()
    for line in sources.splitlines():
        values = [value for value in _quantities(line) if value > 0][:8]
        for first, second in itertools.permutations(values, 2):
            derived.add(abs(first - second) / second * 100)
            if first <= second:
                derived.add(first / second * 100)
    return derived


def _money_values(text: str) -> Set[float]:
    values = set()
    for digits, suffix in ANY_MONEY.findall(text):
        values.add(round(float(digits.replace(",", "")) * _SCALE[suffix.lower()], 2))
    return values


def unsupported_weekly_money(report: str, sources: str) -> List[str]:
    known = _money_values(sources)
    problems = []
    for number, line in _lines(report):
        for digits, suffix in ANY_MONEY.findall(line):
            value = round(float(digits.replace(",", "")) * _SCALE[suffix.lower()], 2)
            if value not in known:
                problems.append(f"line {number}: ${digits}{suffix} is not an amount in the inputs")
    return problems


def unknown_ticket_ids(report: str, sources: str) -> List[str]:
    known = set(TICKET_ID.findall(sources))
    problems = []
    for number, line in _lines(report):
        for ticket in TICKET_ID.findall(line):
            if ticket not in known:
                problems.append(f"line {number}: {ticket} does not exist in the inputs")
    return problems


PERSON = re.compile(r"(?:@|→\s|Assignee:\s|^\s+-\s)([A-Z][a-z]+) ([A-Z][a-z]+)(?=\s-\s|:|\s*$)", re.MULTILINE)
_ROLE_WORDS = {"Team", "Lead", "Manager", "Leadership", "Scanner", "Officer", "Engineer", "Updates"}


def people_in(sources: str) -> Set[Tuple[str, str]]:
    """Full names the inputs attach to a ticket, a ticket comment or a Slack message."""
    return {(first, last) for first, last in PERSON.findall(sources) if last not in _ROLE_WORDS}


def unknown_surnames(report: str, sources: str) -> List[str]:
    """
    A first name from the inputs followed by a surname the inputs never use.

    The inputs name people in full ("Mike Davis") and by first name ("Mike").
    A report may use either, but must not attach a surname of its own.
    """
    people = people_in(sources)
    first_names = {first for first, _ in people}
    source_words = {word.lower() for word in re.findall(r"[A-Za-z]+", sources)}
    problems = []
    for number, line in _lines(report):
        for first, second in re.findall(r"\b([A-Z][a-z]+) ([A-Z][a-z]+)\b", line):
            if first in first_names and (first, second) not in people and second.lower() not in source_words:
                problems.append(f"line {number}: \"{first} {second}\" is not a name in the inputs")
    return problems


def check_weekly_report(report: str, sources: str, prompt: Optional[str] = None) -> List[str]:
    """
    Check a weekly status report against the text it was written from.

    `sources` is the combined notes, Jira and Slack text given to the model.
    `prompt` is the full prompt; figures stated in its instructions (targets,
    thresholds) count as given.

    Checked: ticket IDs, dates, dollar amounts, percentages, and surnames.
    Not checked: counts and other bare numbers, statuses, and who owns what.
    """
    given = sources + "\n" + (prompt or "")
    # The report's own title line carries the day it was generated.
    # The footer the pipeline appends is not the model's text either.
    body = "\n".join(
        "" if line.startswith("# ") or line.startswith("*Generated automatically") else line
        for line in report.splitlines()
    )

    problems = unknown_ticket_ids(body, given)
    problems += unsupported_dates(body, given)
    problems += unsupported_weekly_money(body, given)
    problems += unsupported_percents(body, percents_in_prompt(given) | derivable_percents(sources))
    problems += unknown_surnames(body, sources)
    return problems


# ---------------------------------------------------------------------------
# The cyber PMO scenario. Its prompt carries the data as one JSON block, so
# the check reads that block and works out from it which figures are given
# and which follow from them.
# ---------------------------------------------------------------------------

CYBER_ID = re.compile(
    r"\b(?:SR|VULN|CTRL|TASK|THR|SH|UPD)-\d+\b"
    r"|\bINC-\d{4}-\d+\b"
    r"|\b[A-Z]{2,8}-[A-Z]{2,4}-\d+\b"
    r"|\bCVE-\d{4}-\d{4,}\b"
    r"|\bT1\d{3}(?:\.\d{3})?\b"
)
SLASH_DATE = re.compile(r"\b(\d{1,2})/(\d{1,2})/(\d{2}|\d{4})\b")
_JSON_BLOCK = re.compile(r"```json\s*(\{.*?\})\s*```", re.DOTALL)
_MAX_GROUP = 12  # subset sums of more values than this are too many and too loose


def prompt_data(prompt: str) -> Dict[str, Any]:
    """The JSON data block embedded in a prompt, or an empty dict."""
    match = _JSON_BLOCK.search(prompt)
    if not match:
        return {}
    try:
        return json.loads(match.group(1))
    except ValueError:
        return {}


def _walk(node: Any, key: str = ""):
    """Yield (key, value, parent) for every leaf of a nested JSON value."""
    if isinstance(node, dict):
        for child_key, child in node.items():
            yield from _walk(child, child_key)
    elif isinstance(node, list):
        for child in node:
            yield from _walk(child, key)
    else:
        yield key, node


def _containers(node: Any):
    """Every dict and list inside a nested JSON value, the value itself included."""
    if isinstance(node, (dict, list)):
        yield node
        for child in (node.values() if isinstance(node, dict) else node):
            yield from _containers(child)


def _number(value: Any) -> Optional[float]:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _is_money_key(key: str) -> bool:
    return "million" in key.lower()


def _is_percent_key(key: str) -> bool:
    lowered = key.lower()
    return "pct" in lowered or "percent" in lowered or lowered.endswith("_rate")


def _is_count_key(key: str) -> bool:
    lowered = key.lower()
    return any(word in lowered for word in ("count", "total", "open", "breach", "gaps", "overdue", "blocked", "critical", "high", "medium", "low")) \
        and not _is_money_key(key) and not _is_percent_key(key)


def cyber_allowed_money(data: Dict[str, Any], prompt: str, sources: str) -> Set[float]:
    """Dollar amounts (in millions) that the cyber inputs state or that are sums of them."""
    allowed = set(money_in_prompt(prompt)) | {0.0}
    # Amounts written in the source files' notes, such as "800K opex" or "1.2M rev/day".
    for amount, unit in re.findall(r"(\d+(?:\.\d+)?)\s?(M|K)\b", sources):
        allowed.add(float(amount) if unit == "M" else float(amount) / 1000)
    for key, value in _walk(data):
        number = _number(value)
        if number is not None and _is_money_key(key):
            allowed.add(number)
    for container in _containers(data):
        if isinstance(container, dict):
            siblings = [_number(v) for k, v in container.items() if _is_money_key(k)]
            siblings = [v for v in siblings if v is not None]
            if 1 < len(siblings) <= _MAX_GROUP:
                allowed |= subset_sums(siblings)
        else:
            by_key: Dict[str, List[float]] = {}
            for item in container:
                if isinstance(item, dict):
                    for k, v in item.items():
                        number = _number(v)
                        if number is not None and _is_money_key(k):
                            by_key.setdefault(k, []).append(number)
            for values in by_key.values():
                if 1 < len(values) <= _MAX_GROUP:
                    allowed |= subset_sums(values)
    return allowed


def _is_total_key(key: str) -> bool:
    lowered = key.lower()
    return any(word in lowered for word in ("total", "gross", "baseline"))


def cyber_allowed_percents(data: Dict[str, Any], prompt: str, sources: str) -> Set[float]:
    """
    Percentages the cyber inputs state, or that follow from them:

      * a change between two values of the same weekly metric;
      * a count as a share of a population (a list's length or a stated total);
      * an amount, or a sum of amounts, as a share of a stated money total.
    """
    allowed = percents_in_prompt(prompt) | percents_in_prompt(sources)
    counts: Set[float] = set()
    populations: Set[float] = set()
    money_totals: Set[float] = set()
    for key, value in _walk(data):
        number = _number(value)
        if number is None:
            continue
        if _is_percent_key(key):
            allowed.add(number)
            if 0 < number <= 1:
                allowed.add(number * 100)
        elif _is_money_key(key):
            if _is_total_key(key) and number > 0:
                money_totals.add(number)
        elif _is_count_key(key) and number == int(number) and 0 < number <= 200:
            counts.add(number)
            if _is_total_key(key):
                populations.add(number)
    for container in _containers(data):
        if isinstance(container, list) and container and all(isinstance(item, dict) for item in container):
            populations.add(float(len(container)))
            series: Dict[str, List[float]] = {}
            for item in container:
                for k, v in item.items():
                    number = _number(v)
                    if number is not None:
                        series.setdefault(k, []).append(number)
            allowed |= percent_changes({k: v for k, v in series.items() if len(v) > 1})
    for whole in populations:
        for part in counts:
            if part < whole:
                allowed.add(part / whole * 100)
    for whole in money_totals:
        for part in cyber_allowed_money(data, prompt, sources):
            if 0 < part < whole:
                allowed.add(part / whole * 100)
    return allowed


def _dated(text: str, default_year: int) -> List[Tuple[int, int, int]]:
    """(year, month, day) for every date in the text; a date written without a year gets `default_year`."""
    found = []
    for month, day, range_end in WORDED_DATE.findall(text):
        for value in (day, range_end):
            if value and 1 <= int(value) <= 31:
                found.append((default_year, MONTHS[month.lower()], int(value)))
    for year, month, day in ISO_DATE.findall(text):
        found.append((int(year), int(month), int(day)))
    for month, day, year in SLASH_DATE.findall(text):
        if 1 <= int(month) <= 12 and 1 <= int(day) <= 31:
            full_year = int(year) + 2000 if len(year) == 2 else int(year)
            found.append((full_year, int(month), int(day)))
    return found


def unsupported_past_dates(report: str, sources: str, as_of: Tuple[int, int, int]) -> List[str]:
    """
    Dates on or before the as-of date that the inputs do not contain.

    A date after the as-of date is read as a proposed deadline, which the
    prompt asks the model to set, and is not checked.
    """
    known = {(month, day) for _, month, day in _dated(sources, as_of[0])}
    names = [None, "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    problems = []
    for number, line in _lines(report):
        for year, month, day in sorted(set(_dated(line, as_of[0]))):
            if (year, month, day) <= as_of and (month, day) not in known:
                problems.append(f"line {number}: {names[month]} {day}, {year} is not a date in the inputs")
    return problems


def check_cyber_report(report: str, prompt: str, sources: str) -> List[str]:
    """
    Check a cyber PMO report against the prompt it was written from and the
    source files behind it.

    `prompt` is the full prompt, including its JSON data block. `sources` is the
    text of the scenario's input files.

    Checked: record IDs (risks, findings, controls, tasks, incidents, threats,
    requirements, CVEs, MITRE techniques), dates up to the report date, dollar
    amounts, percentages.
    Not checked: dates after the report date (read as proposed deadlines),
    counts, statuses, owners, and the scope labelling of estate-wide versus
    watch-list figures.
    """
    data = prompt_data(prompt)
    given = prompt + "\n" + sources
    body = "\n".join(
        "" if line.startswith("# ") or line.startswith("*Generated automatically") else line
        for line in report.splitlines()
    )
    problems: List[str] = []
    if not data:
        problems.append("prompt: no JSON data block was found, so figures could not be checked")

    known_ids = set(CYBER_ID.findall(given))
    for number, line in _lines(body):
        for record in CYBER_ID.findall(line):
            if record not in known_ids:
                problems.append(f"line {number}: {record} does not exist in the inputs")

    as_of_text = str(data.get("report_date", ""))
    as_of_match = ISO_DATE.search(as_of_text)
    if as_of_match:
        as_of = tuple(int(part) for part in as_of_match.groups())
        problems += unsupported_past_dates(body, given, as_of)
    else:
        problems.append("prompt: no report_date in the data block, so dates could not be checked")

    money_allowed = cyber_allowed_money(data, prompt, sources)
    for number, line in _lines(body):
        for amount, unit in MONEY.findall(line):
            value = float(amount) if unit == "M" else float(amount) / 1000
            decimals = _decimals(amount) + (3 if unit == "K" else 0)
            if not _matches(value, money_allowed, decimals):
                problems.append(f"line {number}: ${amount}{unit} is not an amount in the inputs or a sum of them")

    problems += unsupported_percents(body, cyber_allowed_percents(data, prompt, sources))
    return problems
