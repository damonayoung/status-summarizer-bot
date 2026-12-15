"""Figures the CX HTML page computes for itself (not the model's text)."""

import contextlib
import io

import pytest


@pytest.fixture(scope="module")
def dashboard(main_v2, config):
    with contextlib.redirect_stdout(io.StringIO()):
        return main_v2.build_dashboard_context(config, "sentient_cx_risk_radar")


def test_shares_always_add_to_100(main_v2):
    # Rounded separately these are 33, 33, 33.
    assert main_v2._shares_adding_to_100({"a": 1, "b": 1, "c": 1}) == {"a": 34, "b": 33, "c": 33}
    # The sample data's rows: rounded separately from rounded cells they gave 64 + 33 + 5 = 102.
    shares = main_v2._shares_adding_to_100({"high": 6.30, "med": 3.20, "low": 0.50})
    assert shares == {"high": 63, "med": 32, "low": 5}
    assert main_v2._shares_adding_to_100({"a": 0, "b": 0}) == {"a": 0, "b": 0}


def test_exposure_breakdown_adds_to_100(dashboard):
    parts = [dashboard["high_crit_share"], dashboard["med_share"], dashboard["low_share"]]
    assert sum(int(part.rstrip("%")) for part in parts) == 100
    assert parts == ["63%", "32%", "5%"]


def test_heat_map_cells_are_not_summed_from_rounded_figures(dashboard):
    # R3 (1.50) alone, and the High/High cell holding R1 (3.85) only.
    assert dashboard["risk_heatmap"]["med_high"] == "$1.5M"
    assert dashboard["risk_heatmap"]["high_high"] == "$3.9M"


def test_stakeholders_are_grouped_by_the_influence_the_file_records(dashboard):
    groups = {group["influence"]: group["people"] for group in dashboard["stakeholder_groups"]}
    assert sorted(groups) == ["High", "Medium"]
    assert len(groups["High"]) == 5 and len(groups["Medium"]) == 4

    renee = next(person for person in groups["High"] if person["name"] == "Renée Park")
    assert renee["type"] == "Govern"
    assert renee["support"] == ""  # the file has no support rating, so none is invented


def test_no_support_level_is_inferred(dashboard):
    assert dashboard["stakeholders_support_recorded"] is False
    assert dashboard["stakeholders_high_influence_low_support"] == []


def test_heat_map_chart_places_risks_by_impact_not_severity(main_v2, cx_context, tmp_path):
    """The chart used severity as impact, so it showed 2 risks in High/High where the register has 1."""
    import csv
    from charts import risk_charts
    from conftest import SAMPLE_DATA

    with open(SAMPLE_DATA / "day2_sentient_cx" / "risk_register_day2.csv", newline="", encoding="utf-8-sig") as handle:
        register = {row["RiskID"]: row["ImpactLevel"] for row in csv.DictReader(handle)}
    for risk in cx_context["risks"]:
        assert risk["impact"] == register[risk["id"]]
    assert risk_charts._generate_risk_heatmap(cx_context["risks"], str(tmp_path))


def test_weekly_page_counts_note_sections_not_the_title(main_v2, config):
    tiles = {tile["label"]: tile for tile in main_v2._weekly_kpis(config)}
    assert tiles["Meeting notes"]["value"] == "8 sections"


def test_timeline_lists_each_risk_from_the_register_in_date_order(dashboard):
    phases = dashboard["timeline_phases"]
    assert [phase["label"] for phase in phases] == [
        "11/18/25", "11/22/25", "11/25/25", "11/28/25", "11/30/25", "12/05/25",
    ]
    first = phases[0]
    assert first["status"] == "High"
    assert first["actions"][0] == "R3 Bot misrouting high-value CX cases"
    # The plan is given whole (it used to be cut at 100 characters) and nothing is added to it.
    assert first["actions"][1].endswith("create clear fallback to live agents.")
    assert first["actions"][2] == "Owner: Director of Customer Operations"
    assert all(len(phase["actions"]) == 3 for phase in phases)


def test_risk_cards_name_the_waterfall_line_each_risk_is_counted_in(dashboard):
    """The cards once said 'Revenue leakage' for R2 and R3 by position; the model counts them in OpEx."""
    lines = {risk["id"]: risk["ebitda_line"] for risk in dashboard["top_risks"]}
    assert lines["R1"] == "Compliance penalties"
    assert lines["R2"] == "OpEx inefficiency"
    assert lines["R3"] == "OpEx inefficiency"

    from context import ebitda_line_for_risk
    assert ebitda_line_for_risk("R5") is None     # R5 feeds no line of the waterfall


def test_rendered_cx_page_wording(main_v2, config, cx_context, tmp_path):
    import copy

    from context import build_ebitda_context

    risk_context = dict(cx_context)
    risk_context["ebitda"] = build_ebitda_context(risk_context, config)
    cfg = copy.deepcopy(config)
    cfg["scenarios"]["sentient_cx_risk_radar"]["output"]["formats"]["html"]["path"] = str(tmp_path)
    with contextlib.redirect_stdout(io.StringIO()):
        path = main_v2.write_html_output("# Executive Summary\n\n- placeholder", cfg, "sentient_cx_risk_radar",
                                         risk_context=risk_context)
    page = open(path, encoding="utf-8").read()

    assert "Revenue leakage</div>" not in page
    assert page.count("Counted in the EBITDA waterfall under: OpEx inefficiency") == 2   # R2 and R3
    assert "Counted in the EBITDA waterfall under: Compliance penalties" in page          # R1
    assert "darker cells" not in page
    assert "revenue and penalty exposure" not in page
    assert "rated Critical in the risk register" in page
    assert "High severity, urgent mitigation required" not in page
