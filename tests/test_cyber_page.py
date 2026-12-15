"""Text the cyber HTML page computes for itself (not the model's text)."""


def test_incident_chart_caption_counts_the_weekly_file_the_chart_plots(cyber_context):
    # The chart plots security_metrics.csv; the 13-record incident log is a different file.
    assert cyber_context["weekly_incident_summary"] == {"weeks": 8, "detected": 64, "resolved": 58}
    assert cyber_context["computed_kpis"]["incident_kpis"]["total_incidents"] == 13


def test_no_placeholder_is_shown_for_a_technique_the_incident_file_lacks(cyber_context):
    assert cyber_context["threat_cards"]
    assert all(card["mitre_id"] == "" for card in cyber_context["threat_cards"])
