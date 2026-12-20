from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from devpulse_db import DevPulseDB, ProjectNotFoundError, LogNotFoundError, LogAlreadyResolvedError
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="DevPulse Bug Triage API")
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ErrorLogRequest(BaseModel):
    project_id: int
    raw_traceback: str

class ResolveRequest(BaseModel):
    fix_summary: str
    fixed_by: str

@app.post("/logs/analyze", status_code=201)
def analyze_error(payload: ErrorLogRequest):
    db = DevPulseDB()
    try:
        result = db.log_error(payload.project_id, payload.raw_traceback)
        return {"message": "Error logged and classified", "data": result}
    except ProjectNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    finally:
        db.close()


@app.patch("/logs/{log_id}/resolve")
def resolve_log(log_id: int, payload: ResolveRequest):
    db = DevPulseDB()
    try:
        result = db.resolve_error(log_id, payload.fix_summary, payload.fixed_by)
        return {"message": "Error marked as resolved", "data": result}
    except LogNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except LogAlreadyResolvedError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        db.close()

@app.get("/analytics/summary")
def analytics_summary():
    db = DevPulseDB()
    try:
        rows = db.get_project_analytics()
        return[
            {
                "project_id": row[0],
                "project_name": row[1],
                "total_errors": int(row[2]),
                "open_errors": int(row[3]),
                "resolved_errors": int(row[4]),
            }
            for row in rows
        ]
    finally:
        db.close()


    