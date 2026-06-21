import os
from server.api.agentos_integration import push_profile_to_shared_memory

def setup_module(module):
    os.environ["ENV"] = "TEST"

def test_push_profile_to_shared_memory():
    # Simulate writing the athlete profile after a session
    # We DO NOT share flaws or injury risks with NarrateNow, only trend descriptors.
    trend_descriptors = ["release point trending more side-on", "front knee block improving"]
    
    payload = push_profile_to_shared_memory("ath_123", 82.5, trend_descriptors)
    
    assert payload["athlete_id"] == "ath_123"
    assert payload["latest_technique_score"] == 82.5
    assert "release point trending more side-on" in payload["trend_descriptors"]
    assert "current_flaws" not in payload # Strict data boundary enforcement
    assert "injury_risks_monitored" not in payload # Strict data boundary enforcement
