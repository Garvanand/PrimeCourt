"""
PrimeCourt: Injury Risk Engine
A zero-tolerance, 100%-recall-biased rule engine that detects known biomechanical and 
workload markers correlated with overuse injury.

FALSE-POSITIVE TRADEOFF:
This engine intentionally over-flags. A false positive means an athlete rests or asks a physio. 
A false negative (missed flag) means a teenager gets a stress fracture. 
We strictly accept the false-positive cost.
"""
from typing import List, Dict, Any

DISCLAIMER = (
    "NON-DIAGNOSTIC NOTICE: PrimeCourt identifies movement patterns associated with elevated "
    "risk in sports-science literature. It does NOT diagnose injury. Always consult a "
    "professional physiotherapist or sports-medicine doctor for any 'caution' or 'stop' flags."
)

class RiskFlag:
    def __init__(self, pattern: str, severity: str, literature_citation: str, message: str):
        self.pattern = pattern
        self.severity = severity # "monitor", "caution", "stop"
        self.literature_citation = literature_citation
        self.message = f"{message}\n\n{DISCLAIMER}"

def evaluate_cricket_fast_bowling_risk(sequence: List[Dict[str, float]], workload_sessions_7d: int) -> List[RiskFlag]:
    flags = []
    
    # 1. Front-Knee Brace Angle (Lumbar Stress Fracture Risk)
    # Literature: Portus et al. (2004) - Knee flexion > 15-20 deg from straight at FFC increases lumbar load.
    # Biased Threshold: Any knee angle < 165 at FFC triggers a flag.
    for frame in sequence:
        if frame.get("is_ffc", False) or frame.get("front_knee_angle", 180) < 165:
            # We check all frames if not perfectly segmented, to ensure 100% recall.
            if frame.get("front_knee_angle", 180) < 165:
                flags.append(RiskFlag(
                    pattern="front_knee_brace_collapse",
                    severity="stop" if frame.get("front_knee_angle") < 150 else "caution",
                    literature_citation="Portus et al. (2004) - Fast bowling kinematics and lumbar stress fractures",
                    message=f"Front knee collapsed to {frame.get('front_knee_angle')}°. This drastically increases lower back stress."
                ))
                break # Only flag once per session

    # 2. Mixed Action / Shoulder Counter-Rotation
    # Biased Threshold: > 15 deg counter-rotation
    for frame in sequence:
        if frame.get("shoulder_counter_rotation", 0) > 15:
            flags.append(RiskFlag(
                pattern="mixed_action_counter_rotation",
                severity="stop",
                literature_citation="Elliott et al. (1992) - The mixed bowling action and back injuries",
                message=f"Shoulder counter-rotated {frame.get('shoulder_counter_rotation')}°. This creates massive torsional stress."
            ))
            break
            
    # 3. Excessive Lateral Trunk Flexion
    for frame in sequence:
        if frame.get("trunk_lateral_flexion", 0) > 35:
            flags.append(RiskFlag(
                pattern="excessive_trunk_lateral_flexion",
                severity="caution",
                literature_citation="Ranson et al. (2008)",
                message=f"Trunk lateral flexion hit {frame.get('trunk_lateral_flexion')}°. Elevated risk of contralateral pars defect."
            ))
            break

    # 4. Workload Overuse
    # Literature: > 4 bowling sessions a week for adolescents drastically spikes injury risk.
    if workload_sessions_7d >= 4:
        flags.append(RiskFlag(
            pattern="workload_overuse",
            severity="stop",
            literature_citation="Orchard et al. (2015) - Fast bowling match workloads",
            message="You have bowled 4+ times in 7 days. Critical overuse risk. Rest immediately."
        ))

    return flags

def evaluate_badminton_risk(sequence: List[Dict[str, float]]) -> List[RiskFlag]:
    flags = []
    # Shoulder Impingement: Elbow dropping below shoulder line during backswing/contact.
    # Biased Threshold: elbow_height_relative < 0
    for frame in sequence:
        if frame.get("is_contact", False) and frame.get("elbow_height_relative", 1) < 0:
            flags.append(RiskFlag(
                pattern="shoulder_impingement_drop",
                severity="caution",
                literature_citation="Phomsoupha & Laffaye (2015) - The science of badminton",
                message="Elbow dropped below shoulder line at contact. High risk of rotator cuff impingement."
            ))
            break
    return flags

def evaluate_athletics_risk(sequence: List[Dict[str, float]]) -> List[RiskFlag]:
    flags = []
    # Landing Knee Valgus: Inward collapse of the knee.
    # Biased Threshold: valgus_angle > 10 deg
    for frame in sequence:
        if frame.get("knee_valgus_angle", 0) > 10:
            flags.append(RiskFlag(
                pattern="landing_knee_valgus",
                severity="stop",
                literature_citation="Hewett et al. (2005) - Biomechanical measures of neuromuscular control and valgus loading",
                message="Significant inward knee collapse detected. High risk of ACL injury."
            ))
            break
    return flags
