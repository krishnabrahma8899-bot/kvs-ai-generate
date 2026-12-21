"""Script generator API."""
from fastapi import APIRouter, HTTPException
from app.providers.script import get_script_provider
from app.schemas.script import ScriptRequest, ScriptResponse

router = APIRouter(prefix="/api/scripts", tags=["scripts"])


@router.post("/generate", response_model=ScriptResponse)
def generate_script(request: ScriptRequest):
    try:
        return get_script_provider().generate(request)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Script generation failed: {exc}") from exc
