"""Privacy: download my data, delete my data, delete my account."""
import json
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from app.services import payments, projects, users as user_service
from app.api.routes import research as research_routes

router = APIRouter(prefix="/api/privacy", tags=["privacy"])

def _user(request: Request) -> dict:
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if not user:
        raise HTTPException(401, "Please sign in.")
    return user

@router.get("/export")
def export_data(request: Request):
    user = _user(request)
    return {"account": user,
            "projects": projects.list_projects(user["id"]),
            "payments": payments.history(user["id"]),
            "research_history": [r for r in research_routes._load() if r["user_id"] == user["id"]]}

@router.delete("/data")
def delete_data(request: Request):
    user = _user(request)
    for p in projects.list_projects(user["id"]):
        projects.delete_project(p["id"])
    with research_routes._lock:
        research_routes._save([r for r in research_routes._load() if r["user_id"] != user["id"]])
    return {"message": "All your projects and research history have been deleted."}

class ConfirmRequest(BaseModel):
    confirm: str = ""

@router.post("/delete-account")
def delete_account(req: ConfirmRequest, request: Request):
    user = _user(request)
    if req.confirm != "DELETE":
        raise HTTPException(400, "Please type DELETE to confirm account deletion.")
    for p in projects.list_projects(user["id"]):
        projects.delete_project(p["id"])
    with research_routes._lock:
        research_routes._save([r for r in research_routes._load() if r["user_id"] != user["id"]])
    user_service.delete_user(user["id"])
    return {"message": "Your account and data have been permanently deleted."}
