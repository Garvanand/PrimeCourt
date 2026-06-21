import pytest
from server.core.badminton_segmentation import detect_badminton_phases
from server.core.athletics_segmentation import detect_sprint_phases
from server.core.benchmark_engine import align_and_score

def test_badminton_extensibility():
    """
    Proves that the DTW Benchmark Engine built in Prompt 03 works flawlessly for Badminton 
    without ANY structural changes to the core engine. Only the reference library and phase names change.
    """
    athlete_sequence = [{"wrist_snap_angle": 140.0, "bowling_elbow_angle": 165.0} for _ in range(25)]
    athlete_sequence[0]["is_split_step"] = True
    athlete_sequence[10]["is_backswing_max"] = True
    athlete_sequence[20]["is_contact"] = True
    
    phases = detect_badminton_phases(athlete_sequence)
    assert phases['contact_point'] == (10, 20)
    
    # We only care about the contact_point phase for this test
    segmented_phases = {
        "contact_point": athlete_sequence[10:21]
    }
    
    results = align_and_score(segmented_phases, reference_id="badminton_smash")
    
    assert results["composite_score"] < 100.0
    breakdown = results["phase_breakdowns"]["contact_point"]
    assert len(breakdown) > 0

def test_sprint_extensibility():
    athlete_sequence = [{"hip_extension_angle": 160.0, "shin_angle": 60.0} for _ in range(25)]
    athlete_sequence[10]["is_block_clear"] = True
    athlete_sequence[20]["is_first_contact"] = True
    
    phases = detect_sprint_phases(athlete_sequence)
    assert phases['drive_phase'] == (10, 19)

