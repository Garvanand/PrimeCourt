import pytest
from server.core.injury_risk_engine import (
    evaluate_cricket_fast_bowling_risk, evaluate_badminton_risk, evaluate_athletics_risk, DISCLAIMER
)

def test_cricket_injury_recall():
    """
    Validates 100% recall on known positive injury markers.
    We inject known dangerous angles and assert the engine flags them without fail.
    """
    # 1. Front-knee collapse (< 165)
    seq_knee = [{"is_ffc": True, "front_knee_angle": 145.0}] # 145 is dangerous (stop tier)
    flags = evaluate_cricket_fast_bowling_risk(seq_knee, workload_sessions_7d=1)
    assert len(flags) == 1
    assert flags[0].pattern == "front_knee_brace_collapse"
    assert flags[0].severity == "stop"
    assert DISCLAIMER in flags[0].message
    
    # 2. Mixed Action / Counter Rotation (> 15)
    seq_mixed = [{"shoulder_counter_rotation": 20.0}]
    flags = evaluate_cricket_fast_bowling_risk(seq_mixed, workload_sessions_7d=1)
    assert len(flags) == 1
    assert flags[0].pattern == "mixed_action_counter_rotation"
    assert flags[0].severity == "stop"
    
    # 3. Workload Overuse
    seq_safe = [{"front_knee_angle": 180.0}]
    flags = evaluate_cricket_fast_bowling_risk(seq_safe, workload_sessions_7d=5) # 5 sessions is dangerous
    assert len(flags) == 1
    assert flags[0].pattern == "workload_overuse"
    assert flags[0].severity == "stop"

def test_badminton_injury_recall():
    # Elbow drops below shoulder line
    seq = [{"is_contact": True, "elbow_height_relative": -5.0}]
    flags = evaluate_badminton_risk(seq)
    assert len(flags) == 1
    assert flags[0].pattern == "shoulder_impingement_drop"
    assert flags[0].severity == "caution"
    assert DISCLAIMER in flags[0].message

def test_athletics_injury_recall():
    # Knee inward collapse > 10 deg
    seq = [{"knee_valgus_angle": 15.0}]
    flags = evaluate_athletics_risk(seq)
    assert len(flags) == 1
    assert flags[0].pattern == "landing_knee_valgus"
    assert flags[0].severity == "stop"
