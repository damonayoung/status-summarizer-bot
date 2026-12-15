"""Text the cyber HTML page computes for itself (not the model's text)."""


def test_incident_chart_caption_counts_the_weekly_file_the_chart_plots(cyber_context):
    # The chart plots security_metrics.csv; the 13-record incident log is a different file.
    assert cyber_context["weekly_incident_summary"] == {"weeks": 8, "detected": 64, "resolved": 58}
    assert cyber_context["computed_kpis"]["incident_kpis"]["total_incidents"] == 13


def test_no_placeholder_is_shown_for_a_technique_the_incident_file_lacks(cyber_context):
    assert cyber_context["threat_cards"]
    assert all(card["mitre_id"] == "" for card in cyber_context["threat_cards"])


def test_first_recommendation_names_the_cost_item_not_the_risks_exposure(cyber_context):
    """It said 'Highest financial exposure ($3.0M)' for SR-003, whose exposure is $5.2M."""
    first = cyber_context["cyber_ebitda_detailed"]["recommendations_7day"][0]
    assert first["action"].startswith("Mitigate SR-003")
    assert first["rationale"] == "Largest single cost driver in the model: regulatory penalty $3.0M"


def test_rendered_page_wording(main_v2, config, cyber_context, tmp_path):
    import contextlib
    import copy
    import io

    cfg = copy.deepcopy(config)
    cfg["scenarios"]["sentient_cyber_pmo"]["output"]["formats"]["html"]["path"] = str(tmp_path)
    with contextlib.redirect_stdout(io.StringIO()):
        path = main_v2.write_html_output("# Executive Summary\n\n- placeholder", cfg, "sentient_cyber_pmo",
                                         cyber_context=cyber_context)
    page = open(path, encoding="utf-8").read()

    assert "6 findings with a public exploit available" in page
    assert "in the wild" not in page
    assert "Certain" not in page          # no likelihood level of that name exists in the register
    assert "Largest single cost driver in the model: regulatory penalty $3.0M" in page
    assert "Highest financial exposure" not in page
