import pytest
import os
from server.core.benchmark_engine import align_and_score
from server.core.feedback_generator import generate_coaching_feedback

def setup_module(module):
    os.environ["ENV"] = "TEST"

def test_benchmark_alignment_and_scoring():
    # Mock athlete sequence for 'release' phase
    # The elite reference expects ~175 deg for knee and ~178 deg for elbow
    athlete_phases = {
        "release": [
            # Frame 0: Knee collapsed (155 deg), Elbow straight (178)
            {"front_knee_angle": 155.0, "bowling_elbow_angle": 178.0},
            # Frame 1: Knee slightly better (160 deg), Elbow bent (160)
            {"front_knee_angle": 160.0, "bowling_elbow_angle": 160.0}
        ]
    }
    
    results = align_and_score(athlete_phases)
    
    # Verify Composite Score is impacted
    assert results["composite_score"] < 100.0
    
    # Verify phase breakdowns exist and severity is correctly banded
    release_breakdown = results["phase_breakdowns"]["release"]
    
    # Frame 0, Knee -> 155 vs 175 = 20 deg dev -> significant
    knee_f0 = [b for b in release_breakdown if b["frame_idx"] == 0 and b["joint"] == "front_knee_angle"][0]
    assert knee_f0["deviation"] == 20.0
    assert knee_f0["severity"] == "significant_deviation"
    
    # Frame 0, Elbow -> 178 vs 178 = 0 deg dev -> normal
    elbow_f0 = [b for b in release_breakdown if b["frame_idx"] == 0 and b["joint"] == "bowling_elbow_angle"][0]
    assert elbow_f0["deviation"] == 0.0
    assert elbow_f0["severity"] == "normal_variance"

def test_feedback_generation():
    # Create mock result with a significant deviation
    mock_results = {
        "composite_score": 85.0,
        "phase_breakdowns": {
            "release": [
                {"joint": "front_knee_angle", "athlete_deg": 155.0, "elite_deg": 175.0, "deviation": 20.0, "severity": "significant_deviation", "frame_idx": 0}
            ]
        }
    }
    
    feedback = generate_coaching_feedback(mock_results)
    
    # Verify constraints: specific joints, phases, and degrees cited.
    assert "front knee" in feedback.lower()
    assert "155.0°" in feedback
    assert "175.0°" in feedback
    assert "braking force" in feedback # Checks biomechanical consequence
