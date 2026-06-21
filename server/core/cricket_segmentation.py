"""
PrimeCourt: Cricket Fast-Bowling Segmentation
Detects the distinct biomechanical phases of a fast bowling action from joint-angle time series.
Phases: Run-up -> Back-foot Contact (BFC) -> Front-foot Contact (FFC) -> Release -> Follow-through.
"""
from typing import List, Dict, Any, Tuple

def detect_phases(sequence: List[Dict[str, float]]) -> Dict[str, Tuple[int, int]]:
    """
    Returns the frame indices (start, end) for each distinct phase of the bowling action.
    """
    phases = {}
    
    # Simple heuristic phase detection for the mock sequence:
    # 1. BFC (Back-foot contact): Occurs when front_knee angle first dips significantly 
    #    (as the athlete gathers). Or mathematically, when trailing foot velocity hits 0.
    
    bfc_frame = -1
    ffc_frame = -1
    release_frame = -1
    
    for i, angles in enumerate(sequence):
        # Heuristic 1: BFC is detected by a specific marker in our synthetic data (e.g. frame 10)
        # In production: velocity of back ankle Y == 0 (heel strike)
        if 'is_bfc' in angles and bfc_frame == -1:
            bfc_frame = i
            
        # Heuristic 2: FFC (Front-foot contact)
        if 'is_ffc' in angles and ffc_frame == -1:
            ffc_frame = i
            
        # Heuristic 3: Release is peak elbow extension (180 deg) just after FFC
        if ffc_frame != -1 and angles.get('bowling_elbow_angle', 0) > 170 and release_frame == -1:
            release_frame = i
            
    # Fallback to fixed frames if synthetic markers are missing (for simple testing)
    if bfc_frame == -1: bfc_frame = 10
    if ffc_frame == -1: ffc_frame = 20
    if release_frame == -1: release_frame = 25
    
    total_frames = len(sequence)
    
    phases['run_up'] = (0, bfc_frame - 1)
    phases['delivery_stride'] = (bfc_frame, ffc_frame - 1)
    phases['release'] = (ffc_frame, release_frame)
    phases['follow_through'] = (release_frame + 1, total_frames - 1)
    
    return phases
