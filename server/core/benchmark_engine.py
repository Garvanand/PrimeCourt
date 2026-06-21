"""
PrimeCourt: Biomechanical Benchmarking Engine
Aligns an athlete's action against an elite reference using DTW and computes
frame-by-frame joint deviations.

SOURCING CONSTRAINTS:
Do NOT use broadcast match footage for the `reference_action_library` without explicit
legal rights clearance. Broadcast footage is heavily copyrighted.
For production, utilize:
1. Open biomechanics research datasets (e.g., academic kinematics papers).
2. Federation-provided coaching archives with open/coaching-use licensing.
"""
from typing import List, Dict, Any, Tuple
import math

try:
    from fastdtw import fastdtw
    from scipy.spatial.distance import euclidean
    HAS_FASTDTW = True
except ImportError:
    HAS_FASTDTW = False

# --- MOCK ELITE REFERENCE LIBRARY ---
REFERENCE_LIBRARY = {
    "cricket_fast_bowling_pace": {
        "phases": {
            "release": [
                {"front_knee_angle": 175.0, "bowling_elbow_angle": 178.0}, 
                {"front_knee_angle": 172.0, "bowling_elbow_angle": 179.0}
            ]
        }
    },
    "badminton_smash": {
        "phases": {
            "contact_point": [
                {"wrist_snap_angle": 160.0, "bowling_elbow_angle": 178.0} # Elbow full extension, wrist snapping
            ]
        }
    },
    "athletics_sprint_start": {
        "phases": {
            "drive_phase": [
                {"hip_extension_angle": 180.0, "shin_angle": 45.0} # Full triple extension, 45 deg shin angle
            ]
        }
    }
}

def compute_dtw_alignment(athlete_seq: List[float], reference_seq: List[float]) -> Tuple[float, List[Tuple[int, int]]]:
    """
    Uses fastdtw to temporally align two sequences. 
    E.g. aligns a 15-frame delivery stride to an 8-frame reference stride.
    Returns (distance, path).
    """
    if HAS_FASTDTW and len(athlete_seq) > 0 and len(reference_seq) > 0:
        distance, path = fastdtw(athlete_seq, reference_seq, dist=euclidean)
        return distance, path
    
    # Fallback/Mock for test environments without fastdtw installed
    path = []
    for i in range(len(athlete_seq)):
        # Linear scaling mapping
        ref_idx = min(len(reference_seq) - 1, int(i * len(reference_seq) / max(1, len(athlete_seq))))
        path.append((i, ref_idx))
    return 0.0, path

def get_severity_band(deviation: float) -> str:
    if deviation <= 5.0:
        return "normal_variance"
    elif deviation <= 15.0:
        return "moderate_deviation"
    else:
        return "significant_deviation"

def align_and_score(athlete_phases: Dict[str, List[Dict[str, float]]], reference_id: str = "cricket_fast_bowling_pace") -> Dict[str, Any]:
    """
    Aligns the athlete's segmented phases against the elite reference and computes deviation.
    """
    ref_data = REFERENCE_LIBRARY.get(reference_id, {"phases": {}})
    
    results = {
        "composite_score": 100.0,
        "phase_breakdowns": {}
    }
    
    total_penalty = 0.0
    joints_checked = 0
    
    for phase_name, ath_sequence in athlete_phases.items():
        ref_sequence = ref_data["phases"].get(phase_name)
        if not ref_sequence:
            continue
            
        phase_results = []
        
        # We'll align based on the first key available in the ref sequence
        tracking_joint = list(ref_sequence[0].keys())[0] if ref_sequence else "front_knee_angle"
        
        ath_1d = [f.get(tracking_joint, 0) for f in ath_sequence]
        ref_1d = [f.get(tracking_joint, 0) for f in ref_sequence]
        
        _, path = compute_dtw_alignment(ath_1d, ref_1d)
        
        # Calculate deviations using the DTW mapping
        for ath_idx, ref_idx in path:
            ath_frame = ath_sequence[ath_idx]
            ref_frame = ref_sequence[ref_idx]
            
            # Check all joints dynamically present in the reference
            for joint in ref_frame.keys():
                if joint in ath_frame and joint in ref_frame:
                    dev = abs(ath_frame[joint] - ref_frame[joint])
                    severity = get_severity_band(dev)
                    
                    phase_results.append({
                        "frame_idx": ath_idx,
                        "joint": joint,
                        "athlete_deg": ath_frame[joint],
                        "elite_deg": ref_frame[joint],
                        "deviation": dev,
                        "severity": severity
                    })
                    
                    # Score penalty logic
                    if severity == "moderate_deviation":
                        total_penalty += 2.0
                    elif severity == "significant_deviation":
                        total_penalty += 5.0
                    joints_checked += 1
                        
        results["phase_breakdowns"][phase_name] = phase_results
        
    # Cap score at 0-100
    if joints_checked > 0:
        results["composite_score"] = max(0.0, min(100.0, 100.0 - (total_penalty / joints_checked * 10))) # Scaling mock factor
        
    return results
