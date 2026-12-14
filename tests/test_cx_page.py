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
