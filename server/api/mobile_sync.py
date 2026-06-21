"""
PrimeCourt: Mobile Sync API
Handles WebSocket connections for real-time coach-view mirroring of on-device nudges.
Handles Presigned MinIO upload generation.
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List

router = APIRouter()

# Connection manager for mirroring athlete captures to coach devices
class CoachMirrorManager:
    def __init__(self):
        # Maps athlete_id to a list of connected coach WebSockets
        self.coach_connections: Dict[str, List[WebSocket]] = {}

    async def connect_coach(self, athlete_id: str, websocket: WebSocket):
        await websocket.accept()
        if athlete_id not in self.coach_connections:
            self.coach_connections[athlete_id] = []
        self.coach_connections[athlete_id].append(websocket)

    def disconnect_coach(self, athlete_id: str, websocket: WebSocket):
        if athlete_id in self.coach_connections:
            self.coach_connections[athlete_id].remove(websocket)

    async def broadcast_nudge_to_coaches(self, athlete_id: str, message: dict):
        if athlete_id in self.coach_connections:
            for coach_ws in self.coach_connections[athlete_id]:
                await coach_ws.send_json(message)

manager = CoachMirrorManager()

@router.websocket("/ws/capture/{athlete_id}")
async def capture_stream(websocket: WebSocket, athlete_id: str):
    """
    The athlete's React Native app connects here to stream low-bandwidth nudges.
    """
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_json()
            # If the device detected a gross outlier, mirror it to the coach immediately
            if data.get("type") == "outlier_nudge":
                await manager.broadcast_nudge_to_coaches(athlete_id, data)
    except WebSocketDisconnect:
        pass

@router.websocket("/ws/coach/{athlete_id}")
async def coach_mirror_stream(websocket: WebSocket, athlete_id: str):
    """
    The Coach's app connects here to watch multiple athletes simultaneously.
    """
    await manager.connect_coach(athlete_id, websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect_coach(athlete_id, websocket)

@router.get("/upload/presigned")
async def get_presigned_url(athleteId: str):
    """
    Mock MinIO presigned URL generator.
    """
    return {
        "uploadUrl": f"http://minio:9000/primecourt/uploads/{athleteId}_temp.mp4?X-Amz-Signature=mock",
        "fileKey": f"uploads/{athleteId}_temp.mp4"
    }

@router.post("/pipeline/trigger")
async def trigger_pipeline(payload: dict):
    """
    Trigger the heavy DTW backend.
    """
    return {"status": "processing_started", "file": payload.get("fileKey")}
