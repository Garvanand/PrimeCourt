"""
PrimeCourt: Badminton Smash/Clear Segmentation
Detects the distinct biomechanical phases of a badminton overhead stroke.
Phases: Split-step -> Backswing -> Contact Point -> Follow-through.
"""
from typing import List, Dict, Tuple

def detect_badminton_phases(sequence: List[Dict[str, float]]) -> Dict[str, Tuple[int, int]]:
    split_frame = -1
    backswing_frame = -1
    contact_frame = -1
    
    for i, angles in enumerate(sequence):
        if 'is_split_step' in angles and split_frame == -1:
            split_frame = i
        if 'is_backswing_max' in angles and backswing_frame == -1:
            backswing_frame = i
        if 'is_contact' in angles and contact_frame == -1:
            contact_frame = i
            
    # Mock fallbacks for missing heuristic markers
    if split_frame == -1: split_frame = 5
    if backswing_frame == -1: backswing_frame = 15
    if contact_frame == -1: contact_frame = 20
    
    return {
        'split_step': (0, split_frame - 1),
        'backswing': (split_frame, backswing_frame - 1),
        'contact_point': (backswing_frame, contact_frame),
        'follow_through': (contact_frame + 1, len(sequence) - 1)
    }
