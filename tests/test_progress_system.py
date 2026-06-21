import pytest
import os
from server.api.progress_dashboard import get_athlete_trend, get_coach_squad_dashboard
from server.api.parent_report import generate_parent_report
from server.tasks.weekly_digest import generate_weekly_digests

def setup_module(module):
    os.environ["ENV"] = "TEST"

def test_athlete_trend_charting():
    trend = get_athlete_trend("ath_1")
    assert trend["athlete_id"] == "ath_1"
    # Ensure it ordered chronologically and collected the right data
    assert trend["chart_data"]["technique_scores"] == [75.0, 78.0, 82.0]
    assert trend["chart_data"]["front_knee_angles"] == [155.0, 158.0, 162.0]

def test_coach_squad_dashboard_permissions():
    dash = get_coach_squad_dashboard("coach_alpha")
    assert dash["coach_id"] == "coach_alpha"
    assert dash["squad_size"] == 2
    
    metrics = dash["aggregate_metrics"]
    assert metrics["total_active_injury_flags"] == 1
    assert "ath_2" in metrics["athletes_at_risk"]
    
    # Test Unauthorized/Empty Coach
    dash_empty = get_coach_squad_dashboard("coach_beta")
    assert dash_empty["squad_size"] == 0

def test_parent_report_injury_surfacing():
    # Test with flags
    flags = [{"message": "Front knee collapsed to 140 deg. High risk."}]
    report_danger = generate_parent_report("John Doe", {}, flags)
    assert "CRITICAL SAFETY FLAGS DETECTED" in report_danger
    assert "140 deg" in report_danger
    
    # Test without flags
    report_safe = generate_parent_report("Jane Doe", {}, [])
    assert "No high-risk movement patterns" in report_safe

def test_weekly_digest_task():
    res = generate_weekly_digests()
    assert res["status"] == "success"
    assert res["digests_sent"] == 2
