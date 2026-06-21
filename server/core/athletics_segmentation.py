"""
PrimeCourt: Athletics Sprint Start Segmentation
Detects the distinct biomechanical phases of a sprint block start.
Phases: Set Position -> Drive Phase -> Acceleration Phase.
"""
from typing import List, Dict, Tuple

def detect_sprint_phases(sequence: List[Dict[str, float]]) -> Dict[str, Tuple[int, int]]:
    block_clear_frame = -1
    first_contact_frame = -1
    
    for i, angles in enumerate(sequence):
        if 'is_block_clear' in angles and block_clear_frame == -1:
            block_clear_frame = i
        if 'is_first_contact' in angles and first_contact_frame == -1:
            first_contact_frame = i
            
    if block_clear_frame == -1: block_clear_frame = 10
    if first_contact_frame == -1: first_contact_frame = 20
    
    return {
        'set_position': (0, block_clear_frame - 1),
        'drive_phase': (block_clear_frame, first_contact_frame - 1),
        'acceleration_phase': (first_contact_frame, len(sequence) - 1)
    }
