"""Projects API: save, list, resume, delete."""
from fastapi import APIRouter, HTTPException, Request
from app.services import users as _users

def _owner(request: Request) -> str:
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = _users.user_for_token(token)
    return user["id"] if user else "admin"
from app.schemas.project import ProjectDetail, ProjectSave, ProjectSummary
from app.services import projects

router = APIRouter(prefix="/api/projects", tags=["projects"])


def _detail(p: dict) -> ProjectDetail:
    return ProjectDetail(id=p["id"], name=p["name"], updated_at=p["updated_at"],
                         scene_count=len(p.get("data", {}).get("scenes", [])),
                         data=p.get("data", {}))


@router.get("", response_model=list[ProjectSummary])
def list_all(request: Request):
    return projects.list_projects(_owner(request))


@router.post("", response_model=ProjectDetail)
def create(req: ProjectSave, request: Request):
    return _detail(projects.create_project(req.name, req.data, _owner(request)))


@router.get("/{project_id}", response_model=ProjectDetail)
def get_one(project_id: str):
    p = projects.get_project(project_id)
    if p is None:
        raise HTTPException(404, "Project nahi mila")
    return _detail(p)


@router.put("/{project_id}", response_model=ProjectDetail)
def update(project_id: str, req: ProjectSave):
    p = projects.update_project(project_id, req.name, req.data)
    if p is None:
        raise HTTPException(404, "Project nahi mila")
    return _detail(p)


@router.delete("/{project_id}")
def delete(project_id: str):
    if not projects.delete_project(project_id):
        raise HTTPException(404, "Project nahi mila")
    return {"deleted": True}


@router.post("/{project_id}/duplicate", response_model=ProjectDetail)
def duplicate(project_id: str):
    p = projects.duplicate_project(project_id)
    if p is None:
        raise HTTPException(404, "Project nahi mila")
    return _detail(p)
