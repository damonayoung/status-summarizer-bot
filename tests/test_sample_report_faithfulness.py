"""
Checks the committed, model-written CX sample report against the inputs the
model was given. See src/faithfulness.py for the rule being applied.
"""

import csv
import re

import pytest

import faithfulness as f
from conftest import REPO_ROOT, SAMPLE_DATA

CX = SAMPLE_DATA / "day2_sentient_cx"
SAMPLE_DIR = REPO_ROOT / "docs" / "sample_output" / "sentient_cx_risk_radar"
METRICS = ["avg_sentiment_score", "complaints", "escalations", "latency_ms", "blocked_tickets", "trust_index"]


def read(name):
    with open(CX / name, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


@pytest.fixture(scope="module")
def report():
    reports = sorted(SAMPLE_DIR.glob("sentient_cx_risk_radar_*.md"))
    assert len(reports) == 1, "expected exactly one committed sample report"
    return reports[0].read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def prompt(main_v2, cx_context, config):
    return main_v2._build_platinum_risk_prompt(cx_context, config, "sentient_cx_risk_radar")


@pytest.fixture(scope="module")
def exposures(cx_context):
    return [risk["exposure_millions"] for risk in cx_context["risks"]]


def test_heat_map_places_every_risk_where_the_register_does(report):
    register = {row["RiskID"]: (row["ImpactLevel"], row["LikelihoodLevel"]) for row in read("risk_register_day2.csv")}
    assert f.heat_map_cells(report) == register


def test_every_dollar_amount_is_traceable(report, prompt, exposures):
    deals = [float(row["AmountUSD"]) / 1_000_000 for row in read("hubspot_deals_day2.csv")]
    problems = f.unsupported_money(report, exposures, f.money_in_prompt(prompt) | set(deals))
    assert problems == []


def test_every_percentage_is_traceable(report, prompt, exposures, config):
    weekly = read("cx_sentiment_metrics.csv")
    series = {metric: [float(row[metric]) for row in weekly] for metric in METRICS}
    # The report also measures sentiment against the configured program baseline.
    baseline = float(f.find_config_value(config["scenarios"]["sentient_cx_risk_radar"], "baseline_index"))

    total = sum(exposures)
    shares = {amount / total * 100 for amount in f.subset_sums(exposures)}
    allowed = f.percents_in_prompt(prompt) | f.percent_changes(series, {"avg_sentiment_score": baseline}) | shares

    assert f.unsupported_percents(report, allowed) == []


def test_every_record_id_exists(report):
    known = {row["RiskID"] for row in read("risk_register_day2.csv")}
    known |= {row["IssueKey"] for row in read("jira_issues_day2.csv")}
    known |= {row["TaskID"] for row in read("wrike_tasks_day2.csv")}
    known |= {row["DealID"] for row in read("hubspot_deals_day2.csv")}
    known |= set(re.findall(r"CONF-\d+", (CX / "confluence_pages_day2.csv").read_text(encoding="utf-8-sig")))

    assert f.unknown_record_ids(report, known) == []


def test_trend_table_repeats_the_weekly_file(report):
    for row in read("cx_sentiment_metrics.csv"):
        expected = f"| {row['week_start']} | {row['avg_sentiment_score']} | {row['complaints']} | {row['escalations']} | {row['trust_index']} |"
        assert expected in report


def test_the_whole_report_passes_the_pipeline_check(report, prompt, cx_context):
    assert f.check_cx_report(report, cx_context, prompt, sentiment_baseline=75) == []


def test_the_check_catches_a_misplaced_risk(report, cx_context):
    """The defect this test exists for: R3 shown as High impact because its severity is High."""
    moved = report.replace("1 risk / $1.50M (R3)", "0 risks / $0").replace("1 risk / $3.85M (R1)", "2 risks / $5.35M (R1, R3)")
    assert moved != report
    assert f.heat_map_cells(moved)["R3"] == ("High", "High")

    problems = f.heat_map_problems(moved, cx_context["risks"])
    assert any("shows R1, R3" in problem for problem in problems)
    assert any("$5.35M" in problem for problem in problems)


def test_heat_map_written_as_html_with_counts_only_is_still_checked(cx_context):
    """An earlier model wrote the heat map as an HTML table with no risk IDs in the cells."""
    html = """
<table class="risk-heatmap">
  <thead><tr><th>Impact \\ Likelihood</th><th>High</th><th>Medium</th><th>Low</th></tr></thead>
  <tbody>
    <tr><th>High</th><td class="risk-cell-critical">2 risks / $5.35M</td><td>1 risk / $2.45M</td><td>0 risks / $0</td></tr>
    <tr><th>Medium</th><td>0 risks / $0</td><td>1 risk / $1.05M</td><td>1 risk / $0.65M</td></tr>
    <tr><th>Low</th><td>0 risks / $0</td><td>1 risk / $0.50M</td><td>0 risks / $0</td></tr>
  </tbody>
</table>"""
    problems = f.heat_map_problems(html, cx_context["risks"])

    assert any("High impact / High likelihood: says 2 risk(s)" in problem for problem in problems)
    assert any("Medium impact / High likelihood: says 0 risk(s)" in problem for problem in problems)
    assert not any("High impact / Medium likelihood" in problem for problem in problems)


def test_a_report_with_no_heat_map_is_a_problem(cx_context):
    assert f.heat_map_problems("# Executive Summary\n\nNo table here.", cx_context["risks"]) == [
        "heat map: no impact-by-likelihood table was found"
    ]


def test_the_check_catches_an_invented_figure(prompt, exposures):
    """Guard against a check so loose it passes anything."""
    invented = "R1 carries $4.20M of exposure, up 37.3% on last week, tracked in CX-9999."
    assert f.unsupported_money(invented, exposures, f.money_in_prompt(prompt))
    assert f.unsupported_percents(invented, f.percents_in_prompt(prompt))
    assert f.unknown_record_ids(invented, {"R1"})
