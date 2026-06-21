"""
PrimeCourt: Progress Dashboard API
Generates session-over-session trend charts and Coach team-view aggregates.
"""
from typing import List, Dict, Any

# Mock Database
MOCK_SESSIONS = [
    {"session_id": "s1", "athlete_id": "ath_1", "date": "2026-06-10", "technique_score": 75.0, "front_knee_angle": 155.0},
    {"session_id": "s2", "athlete_id": "ath_1", "date": "2026-06-12", "technique_score": 78.0, "front_knee_angle": 158.0},
    {"session_id": "s3", "athlete_id": "ath_1", "date": "2026-06-15", "technique_score": 82.0, "front_knee_angle": 162.0},
    
    {"session_id": "s4", "athlete_id": "ath_2", "date": "2026-06-15", "technique_score": 60.0, "front_knee_angle": 140.0, "injury_flags": ["front_knee_brace_collapse"]},
]

MOCK_COACH_ROSTER = {
    "coach_alpha": ["ath_1", "ath_2"]
}

def get_athlete_trend(athlete_id: str, limit: int = 10) -> Dict[str, Any]:
    """
    Returns session-over-session trend data for charting.
    """
    sessions = [s for s in MOCK_SESSIONS if s["athlete_id"] == athlete_id]
    sessions = sorted(sessions, key=lambda x: x["date"])[-limit:]
    
    return {
        "athlete_id": athlete_id,
        "chart_data": {
            "dates": [s["date"] for s in sessions],
            "technique_scores": [s["technique_score"] for s in sessions],
            "front_knee_angles": [s.get("front_knee_angle", 0) for s in sessions]
        }
    }

def get_coach_squad_dashboard(coach_id: str) -> Dict[str, Any]:
    """
    Aggregate squad-level technique and injury-risk dashboards.
    Respects per-athlete data access permissions (coach sees their own squad only).
    """
    allowed_athletes = MOCK_COACH_ROSTER.get(coach_id, [])
    
    squad_sessions = [s for s in MOCK_SESSIONS if s["athlete_id"] in allowed_athletes]
    
    # Calculate squad aggregates
    total_flags = 0
    active_flag_athletes = set()
    avg_score = 0
    
    if squad_sessions:
        avg_score = sum(s["technique_score"] for s in squad_sessions) / len(squad_sessions)
        for s in squad_sessions:
            if s.get("injury_flags"):
                total_flags += len(s["injury_flags"])
                active_flag_athletes.add(s["athlete_id"])
                
    return {
        "coach_id": coach_id,
        "squad_size": len(allowed_athletes),
        "aggregate_metrics": {
            "squad_average_technique": round(avg_score, 1),
            "total_active_injury_flags": total_flags,
            "athletes_at_risk": list(active_flag_athletes)
        }
    }
