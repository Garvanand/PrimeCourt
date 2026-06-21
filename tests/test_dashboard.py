import pytest
import os
from fastapi.testclient import TestClient
from web.app import app
from server.api.export import generate_physio_pdf_report

client = TestClient(app)

def test_dashboard_load():
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert "PrimeCourt Coach Dashboard" in response.text
    assert "Rahul M." in response.text # Roster check
    assert "front_knee_brace_collapse" in response.text # Triage check

def test_triage_mark_consulted():
    # Mark the mock flag as consulted
    response = client.post("/triage/flag_892/mark_consulted")
    assert response.status_code == 200
    assert response.json() == {"status": "success"}
    
    # Reload dashboard, ensure triage queue is empty for that flag
    dash = client.get("/dashboard")
    assert "No active flags requiring consultation." in dash.text

def test_session_review_load():
    response = client.get("/session/ath_1")
    assert response.status_code == 200
    assert "Session Review: ath_1" in response.text
    assert "Elite Reference Model" in response.text
    assert "Delivery Stride" in response.text

def test_pdf_export_generation():
    file_path = generate_physio_pdf_report("Rahul M", {"injury_flags": "front_knee_brace_collapse"})
    assert os.path.exists(file_path)
    with open(file_path, "r") as f:
        content = f.read()
        assert "Rahul M" in content
        assert "front_knee_brace_collapse" in content
        assert "NON-DIAGNOSTIC NOTICE" in content
