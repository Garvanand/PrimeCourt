import pytest
from server.core.pose_pipeline import (
    calculate_angle2d, validate_camera_angle, extract_biomechanical_angles, CameraAngleError
)
from server.core.cricket_segmentation import detect_phases

# --- 1. POSE PIPELINE TESTS ---

def test_calculate_angle2d():
    # Straight line (180 deg)
    p1 = {'x': 0, 'y': 1}
    p2 = {'x': 0, 'y': 0}
    p3 = {'x': 0, 'y': -1}
    assert round(calculate_angle2d(p1, p2, p3)) == 180

    # Right angle (90 deg)
    p1 = {'x': 1, 'y': 0}
    p2 = {'x': 0, 'y': 0}
    p3 = {'x': 0, 'y': 1}
    assert round(calculate_angle2d(p1, p2, p3)) == 90

def test_camera_validation():
    # Front-on camera (bad for side-on analysis)
    bad_sequence = [{
        'left_shoulder': {'z': 0.1},
        'right_shoulder': {'z': 0.11} # Depth difference is < 0.05
    }]
    with pytest.raises(CameraAngleError):
        validate_camera_angle(bad_sequence)
        
    # Side-on camera (good)
    good_sequence = [{
        'left_shoulder': {'z': 0.5},
        'right_shoulder': {'z': 0.1} # Depth difference is 0.4 (distinctly separated)
    }]
    assert validate_camera_angle(good_sequence) == True

def test_extract_biomechanical_angles():
    # Mock frame of an athlete in delivery stride
    frame = {
        'left_hip': {'x': 10, 'y': 20},
        'left_knee': {'x': 10, 'y': 10},
        'left_ankle': {'x': 10, 'y': 0}, # Front leg is perfectly straight (180 deg)
        'right_shoulder': {'x': 20, 'y': 30},
        'right_elbow': {'x': 10, 'y': 30},
        'right_wrist': {'x': 10, 'y': 40} # Elbow is at 90 degrees
    }
    
    angles = extract_biomechanical_angles(frame, is_right_handed=True)
    assert round(angles['front_knee_angle']) == 180
    assert round(angles['bowling_elbow_angle']) == 90

# --- 2. SEGMENTATION TESTS ---

def test_phase_segmentation():
    # Synthetic sequence of 40 frames
    sequence = []
    for i in range(40):
        frame = {'bowling_elbow_angle': 150} # Default
        if i == 12:
            frame['is_bfc'] = True
        if i == 22:
            frame['is_ffc'] = True
        if i >= 24:
            frame['bowling_elbow_angle'] = 175 # Release point
        sequence.append(frame)
        
    phases = detect_phases(sequence)
    
    assert phases['run_up'] == (0, 11)
    assert phases['delivery_stride'] == (12, 21)
    assert phases['release'] == (22, 24)
    assert phases['follow_through'] == (25, 39)
