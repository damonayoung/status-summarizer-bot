"""The CX scenario's computed inputs, checked against the risk register and financials."""

import csv

import pytest

from conftest import SAMPLE_DATA

CX = SAMPLE_DATA / "day2_sentient_cx"


def read(name):
    with open(CX / name, newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def test_every_register_risk_is_present(cx_context):
    assert [risk["id"] for risk in cx_context["risks"]] == [row["RiskID"] for row in read("risk_register_day2.csv")]


def test_impact_and_likelihood_come_from_the_register_not_severity(cx_context):
    """The model is given each risk's impact; it must not have to guess it from severity."""
    register = {row["RiskID"]: row for row in read("risk_register_day2.csv")}
    for risk in cx_context["risks"]:
        assert risk["impact"] == register[risk["id"]]["ImpactLevel"]
        assert risk["likelihood"] == register[risk["id"]]["LikelihoodLevel"]

    # R3 and R6 are the two risks where severity and impact differ.
    by_id = {risk["id"]: risk for risk in cx_context["risks"]}
    assert (by_id["R3"]["severity"], by_id["R3"]["impact"]) == ("High", "Medium")
    assert (by_id["R6"]["severity"], by_id["R6"]["impact"]) == ("Medium", "Low")


def test_exposure_matches_the_financials_file(cx_context):
    financials = {row["RiskID"]: float(row["ExposureMillions"]) for row in read("risk_financials.csv")}
    for risk in cx_context["risks"]:
        assert risk["exposure_millions"] == pytest.approx(financials[risk["id"]])
        assert risk["total_exposure"] == pytest.approx(financials[risk["id"]] * 1_000_000)

    assert sum(risk["exposure_millions"] for risk in cx_context["risks"]) == pytest.approx(10.0)


def test_sentiment_trend_is_passed_through_unchanged(cx_context):
    rows = read("cx_sentiment_metrics.csv")
    trend = cx_context["cx_sentiment_trend"]

    assert len(trend) == len(rows) == 5
    assert [float(week["avg_sentiment_score"]) for week in trend] == [82, 74, 68, 64, 61]


def test_prompt_tells_the_model_to_use_the_impact_field(main_v2, cx_context, config):
    prompt = main_v2._build_platinum_risk_prompt(cx_context, config, "sentient_cx_risk_radar")
    assert "Do not derive impact from `severity`" in prompt
    assert '"impact"' in prompt


def test_prompt_requires_inferred_links_to_be_labelled(main_v2, cx_context, config):
    prompt = main_v2._build_platinum_risk_prompt(cx_context, config, "sentient_cx_risk_radar")
    assert "LABEL EVERY INFERRED LINK" in prompt
    assert 'mark it "(inferred)"' in prompt
