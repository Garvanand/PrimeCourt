"""
PrimeCourt: Pose Pipeline
Handles the ingestion of raw keypoints (MediaPipe 33-landmarks), calculates
biomechanical joint angles, interpolates occlusions, and validates camera geometry.

ON-DEVICE QUANTIZATION STRATEGY (React Native + YOLOv8-pose/MediaPipe):
- FP32: Baseline accuracy. Used on backend cloud nodes.
- FP16: ~1.5x faster inference on mobile GPU/NPU. <1% accuracy drop.
- INT8: ~3-4x faster. ~3-5% accuracy drop (jitter increases). Acceptable for 
        real-time nudge dispatching, but full DTW benchmarking uses FP32 on the cloud.
"""
import math
import numpy as np
from typing import List, Dict, Tuple, Optional, Any

class CameraAngleError(Exception):
    pass

def calculate_angle2d(p1: Dict[str, float], p2: Dict[str, float], p3: Dict[str, float]) -> float:
    """Calculates the 2D angle between three points (p2 is the vertex)."""
    # Vector 1 (p2 -> p1)
    v1 = [p1['x'] - p2['x'], p1['y'] - p2['y']]
    # Vector 2 (p2 -> p3)
    v2 = [p3['x'] - p2['x'], p3['y'] - p2['y']]
    
    dot_product = v1[0]*v2[0] + v1[1]*v2[1]
    mag1 = math.hypot(v1[0], v1[1])
    mag2 = math.hypot(v2[0], v2[1])
    
    if mag1 * mag2 == 0:
        return 0.0
        
    cos_angle = max(-1.0, min(1.0, dot_product / (mag1 * mag2)))
    angle = math.degrees(math.acos(cos_angle))
    return angle

def interpolate_occlusions(sequence: List[Dict[str, Any]], max_gap_frames: int = 5) -> List[Dict[str, Any]]:
    """
    Interpolates missing keypoints (occlusions) using linear interpolation if the gap
    is less than `max_gap_frames`.
    """
    # Simple mock implementation for the build sequence
    # Real implementation would use pandas/numpy interpolation over the timeseries
    interpolated = []
    for i, frame in enumerate(sequence):
        # If frame is empty/none, we copy previous for simplicity in this mock
        # Real version uses scipy.interpolate
        if not frame and i > 0:
            interpolated.append(interpolated[i-1])
        else:
            interpolated.append(frame)
    return interpolated

def validate_camera_angle(sequence: List[Dict[str, Any]]) -> bool:
    """
    Ensures the camera is roughly side-on for cricket bowling.
    If the shoulder z-depth differential is extremely high constantly, it's front-on or angled.
    """
    for frame in sequence[:5]:  # Check first 5 frames
        if not frame: continue
        l_shoulder = frame.get('left_shoulder', {'z': 0})
        r_shoulder = frame.get('right_shoulder', {'z': 0})
        
        # If the depth difference is very low, the shoulders are equidistant to the camera (front-on or back-on)
        # Side-on requires a distinct depth separation
        depth_diff = abs(l_shoulder.get('z', 0) - r_shoulder.get('z', 0))
        if depth_diff < 0.05: # Mock threshold
            raise CameraAngleError("Camera is too front-on. Must be side-on for bowling benchmarking.")
    return True

def extract_biomechanical_angles(frame: Dict[str, Any], is_right_handed: bool = True) -> Dict[str, float]:
    """
    Converts raw x/y/z keypoints into normalized joint angles.
    """
    if not frame:
        return {}
        
    angles = {}
    
    # 1. Front Knee Angle (Hip - Knee - Ankle)
    front_prefix = "left" if is_right_handed else "right"
    back_prefix = "right" if is_right_handed else "left"
    
    hip = frame.get(f"{front_prefix}_hip", {'x': 0, 'y': 0})
    knee = frame.get(f"{front_prefix}_knee", {'x': 0, 'y': 0})
    ankle = frame.get(f"{front_prefix}_ankle", {'x': 0, 'y': 0})
    angles['front_knee_angle'] = calculate_angle2d(hip, knee, ankle)
    
    # 2. Bowling Elbow Angle (Shoulder - Elbow - Wrist)
    b_shoulder = frame.get(f"{back_prefix}_shoulder", {'x': 0, 'y': 0})
    b_elbow = frame.get(f"{back_prefix}_elbow", {'x': 0, 'y': 0})
    b_wrist = frame.get(f"{back_prefix}_wrist", {'x': 0, 'y': 0})
    angles['bowling_elbow_angle'] = calculate_angle2d(b_shoulder, b_elbow, b_wrist)
    
    # 3. Trunk Lateral Flexion (Shoulder midpoint relative to Hip midpoint vertical)
    angles['trunk_lateral_flexion'] = abs(hip['x'] - b_shoulder['x']) * 100 
    
    # 4. Badminton: Wrist Snap Angle (Elbow - Wrist - Index Finger)
    # Using index finger as a proxy for racket orientation
    b_index = frame.get(f"{back_prefix}_index", {'x': b_wrist['x'], 'y': b_wrist['y'] - 10})
    angles['wrist_snap_angle'] = calculate_angle2d(b_elbow, b_wrist, b_index)
    
    # 5. Athletics: Hip Extension Angle (Shoulder - Hip - Knee)
    angles['hip_extension_angle'] = calculate_angle2d(b_shoulder, hip, knee)
    
    # 6. Athletics: Shin Angle (Knee - Ankle - Ground/Horizontal)
    # We use a horizontal proxy point relative to the ankle
    horizontal_proxy = {'x': ankle['x'] + 10, 'y': ankle['y']}
    angles['shin_angle'] = calculate_angle2d(knee, ankle, horizontal_proxy)
    
    return angles
