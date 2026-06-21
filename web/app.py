from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI()
templates = Jinja2Templates(directory="web/templates")

MOCK_ROSTER = [
    {"athlete_id": "ath_1", "name": "Arjun S.", "technique_score": 82.5, "injury_flags": 0},
    {"athlete_id": "ath_2", "name": "Rahul M.", "technique_score": 60.0, "injury_flags": 1},
]

MOCK_TRIAGE_QUEUE = [
    {
        "flag_id": "flag_892", 
        "athlete_name": "Rahul M.", 
        "severity": "stop", 
        "pattern": "front_knee_brace_collapse",
        "recency": "2 hours ago",
        "consulted": False
    }
]

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    """
    Squad roster view and Risk-flag triage queue.
    """
    return templates.TemplateResponse("dashboard.html", {
        "request": request, 
        "roster": MOCK_ROSTER,
        "triage_queue": [q for q in MOCK_TRIAGE_QUEUE if not q["consulted"]]
    })

@app.get("/session/{athlete_id}", response_class=HTMLResponse)
async def session_review(request: Request, athlete_id: str):
    """
    Session review interface for side-by-side playback.
    """
    return templates.TemplateResponse("session_review.html", {"request": request, "athlete_id": athlete_id})

@app.post("/triage/{flag_id}/mark_consulted")
async def mark_consulted(flag_id: str):
    """
    Risk-flag triage queue 'mark consulted' workflow.
    """
    for q in MOCK_TRIAGE_QUEUE:
        if q["flag_id"] == flag_id:
            q["consulted"] = True
    return {"status": "success"}
