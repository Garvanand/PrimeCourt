import pytest
import asyncio
from fastapi import FastAPI
from fastapi.testclient import TestClient
from server.api.mobile_sync import router

app = FastAPI()
app.include_router(router, prefix="/api/v1")

client = TestClient(app)

def test_presigned_url():
    response = client.get("/api/v1/upload/presigned?athleteId=ath_123")
    assert response.status_code == 200
    assert "uploadUrl" in response.json()
    assert "minio:9000" in response.json()["uploadUrl"]

def test_pipeline_trigger():
    response = client.post("/api/v1/pipeline/trigger", json={"fileKey": "mock.mp4", "athleteId": "ath_1"})
    assert response.status_code == 200
    assert response.json()["status"] == "processing_started"

@pytest.mark.asyncio
async def test_websocket_coach_mirroring():
    """
    Tests the real-time GlassRoom pattern (Day 09) adapted for PrimeCourt.
    Ensures an outlier detected on the athlete's device is mirrored to the coach.
    """
    with client.websocket_connect("/api/v1/ws/coach/ath_123") as coach_ws:
        with client.websocket_connect("/api/v1/ws/capture/ath_123") as capture_ws:
            
            # Simulate the athlete's app sending a haptic nudge to the backend
            nudge_payload = {
                "type": "outlier_nudge",
                "message": "Front knee collapsing",
                "timestamp": 123456789
            }
            capture_ws.send_json(nudge_payload)
            
            # The coach's app should immediately receive it
            data = coach_ws.receive_json()
            assert data["message"] == "Front knee collapsing"
            assert data["type"] == "outlier_nudge"
