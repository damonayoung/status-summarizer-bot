"""What each chart draws, read back from the figure before it is saved.

The other tests check the numbers that feed the charts. These check the marks
on the chart itself: bar heights, line points, labels and reference lines.
"""

import contextlib
import csv
import io
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pytest

SAMPLE = Path(__file__).resolve().parent.parent / "sample_data"


def read(name, folder="day3_cyber"):
    with open(SAMPLE / folder / name, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def _axes_by_title():
    found = {}
    for number in plt.get_fignums():
        for ax in plt.figure(number).axes:
            if ax.get_title():
                found[ax.get_title()] = ax
    return found


@pytest.fixture(scope="module")
def drawn(main_v2, config, tmp_path_factory):
    """Draw every CX and cyber chart, keeping the figures open so they can be inspected."""
    import cyber_charts
    from charts import generate_ebitda_waterfall_chart, generate_risk_charts
    from context import build_ebitda_context

    out = tmp_path_factory.mktemp("charts")
    real_close, real_save = plt.close, cyber_charts.save_chart
    real_close("all")
    plt.close = lambda *args, **kwargs: None
    # The cyber charts save under output/ by default; send them to the temporary folder.
    cyber_charts.save_chart = lambda fig, filename, output_dir=None: real_save(fig, filename, str(out))
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            cx = main_v2.build_risk_context(config, "sentient_cx_risk_radar")
            generate_risk_charts(cx, str(out))
            sentiment = plt.figure(plt.get_fignums()[0]).axes[0]  # the one chart with no title
            generate_ebitda_waterfall_chart(build_ebitda_context(cx, config), str(out / "waterfall.png"))
            cyber = main_v2.build_cyber_risk_program_context(config, "sentient_cyber_pmo")
        axes = _axes_by_title()
        axes["sentiment"] = sentiment
        yield {"axes": axes, "cyber": cyber}
    finally:
        cyber_charts.save_chart = real_save
        plt.close = real_close
        real_close("all")


def bars(ax):
    return [patch for patch in ax.patches if hasattr(patch, "get_height")]


def labels(ax):
    return [text.get_text() for text in ax.texts]


def line(ax, name):
    return next(list(map(float, ln.get_ydata())) for ln in ax.lines if ln.get_label() == name)


# --- CX charts -----------------------------------------------------------------

def test_sentiment_line_follows_the_weekly_file(drawn):
    weekly = [float(row["avg_sentiment_score"]) for row in read("cx_sentiment_metrics.csv", "day2_sentient_cx")]
    assert line(drawn["axes"]["sentiment"], "Sentiment Index") == weekly == [82, 74, 68, 64, 61]


def test_complaint_and_escalation_bars_match_the_weekly_file(drawn):
    rows = read("cx_sentiment_metrics.csv", "day2_sentient_cx")
    heights = [bar.get_height() for bar in bars(drawn["axes"]["Complaints & Escalations per Week"])]
    assert heights == [int(r["complaints"]) for r in rows] + [int(r["escalations"]) for r in rows]


def test_exposure_bars_are_the_five_largest_risks(drawn):
    ax = drawn["axes"]["Top 5 Financially Exposed Risks"]
    millions = sorted((float(r["ExposureMillions"]) for r in read("risk_financials.csv", "day2_sentient_cx")), reverse=True)
    assert [round(bar.get_width() / 1e6, 2) for bar in bars(ax)] == millions[:5]


def test_heat_map_cells_use_impact_and_likelihood_and_read_correctly(drawn):
    cells = labels(drawn["axes"]["CX Risk Heat Map (Impact x Likelihood)"])
    assert len(cells) == 9
    assert sum(int(cell.split()[0]) for cell in cells) == 6
    assert "1 risk\n$3.9M" in cells      # R1, the only High impact / High likelihood risk
    assert "1 risk\n$1.5M" in cells      # R3 is Medium impact; its High severity must not move it
    assert not any(re.match(r"1 risks", cell) for cell in cells)


def test_cx_waterfall_steps_down_then_up_from_the_running_level(drawn):
    ax = drawn["axes"]["EBITDA Waterfall Analysis"]
    spans = [(round(bar.get_y(), 2), round(bar.get_height(), 2)) for bar in bars(ax)]
    assert spans == [(0.0, 50.0), (50.0, -2.56), (47.44, -1.16), (46.28, -1.0), (45.28, 6.0), (0.0, 51.28)]
    assert labels(ax) == ["$50.0M", "-$2.6M", "-$1.2M", "-$1.0M", "+$6.0M", "$51.3M"]


# --- Cyber charts --------------------------------------------------------------

def test_incident_trend_plots_the_weekly_metrics_file(drawn):
    ax = drawn["axes"]["Security Incident Trend (8-Week View)"]
    rows = read("security_metrics.csv")
    assert line(ax, "Detected") == [float(r["incidents_detected"]) for r in rows]
    assert line(ax, "Resolved") == [float(r["incidents_resolved"]) for r in rows]


def test_vulnerability_bars_count_findings_by_severity(drawn):
    ax = drawn["axes"]["Vulnerability Distribution by Severity"]
    rows = read("vulnerability_findings.csv")
    counts = [sum(r["Severity"] == level for r in rows) for level in ("Critical", "High", "Medium", "Low")]
    assert [bar.get_height() for bar in bars(ax)] == counts == [3, 5, 4, 0]


def test_patch_aging_reference_lines_come_from_the_files_sla_days(drawn):
    ax = drawn["axes"]["Vulnerability Aging Distribution"]
    drawn_days = {int(re.search(r"\((\d+)d\)", ln.get_label()).group(1)) for ln in ax.lines if "SLA" in ln.get_label()}
    assert drawn_days == {int(r["SLA_Days"]) for r in read("vulnerability_findings.csv")} == {30, 45, 60}
    assert sum(bar.get_height() for bar in bars(ax)) == 12  # every finding lands in one bucket


def test_domain_exposure_bars_match_the_financials_file(drawn):
    ax = drawn["axes"]["Financial Exposure by Security Domain"]
    exposure = sorted((float(r["ExposureMillions"]) for r in read("security_financials.csv")), reverse=True)
    assert [round(bar.get_height(), 1) for bar in bars(ax)] == exposure


def test_cyber_waterfall_agrees_with_the_figures_on_the_page(drawn):
    ax = drawn["axes"]["Cyber Financial Exposure: EBITDA Impact Waterfall"]
    model = drawn["cyber"]["cyber_ebitda_detailed"]
    total, final = model["total_impact_millions"], model["risk_adjusted_ebitda_millions"]

    spans = [(round(bar.get_y(), 2), round(bar.get_height(), 2)) for bar in bars(ax)]
    level = spans[0][1]
    for bottom, height in spans[1:-1]:
        assert bottom == round(level, 2) and height < 0   # each cost hangs from the running level
        level += height
    assert spans[-1] == (0.0, final)
    assert round(total + final, 1) == 100.0
    assert f"${final:.1f}M" in labels(ax)
    assert f"Total Impact: ${total:.1f}M\nReduction: {total:.1f}%" in labels(ax)


def test_resolve_time_bars_leave_out_incidents_still_open(drawn):
    ax = drawn["axes"]["Incident MTTR by Severity"]
    resolved = [r for r in read("security_incidents.csv") if r["Status"] == "Resolved"]
    means = {}
    for level in {r["Severity"] for r in resolved}:
        hours = [float(r["MTTR_Hours"]) for r in resolved if r["Severity"] == level]
        means[level] = round(sum(hours) / len(hours), 1)
    assert sorted(round(bar.get_width(), 1) for bar in bars(ax)) == sorted(means.values()) == [9.4, 11.6, 14.0]
    assert not ax.lines   # no hard-coded SLA lines


def test_incident_status_chart_counts_and_shares(drawn):
    texts = labels(drawn["axes"]["Incidents by Status"])
    assert "Detected\n13 incidents" in texts
    assert "Resolved\n11 incidents" in texts
    assert "Still open\n2 incidents" in texts
    shares = [float(text.split("%")[0]) for text in texts if "% of detected" in text]
    assert shares == [84.6, 15.4] and round(sum(shares), 1) == 100.0


def test_no_chart_says_one_risks_or_one_incidents(drawn):
    for title, ax in drawn["axes"].items():
        for text in labels(ax):
            assert not re.search(r"\b1 (risks|incidents)\b", text), (title, text)
