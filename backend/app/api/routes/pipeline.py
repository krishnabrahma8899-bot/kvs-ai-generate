"""One-click full video API."""
from fastapi import APIRouter, HTTPException, Request
from app.providers.video import get_video_provider
from app.schemas.pipeline import PipelineRequest
from app.services import pipeline, spend, payments, credits, users as user_service

router = APIRouter(prefix="/api/pipeline", tags=["pipeline"])


@router.post("/start")
def start(req: PipelineRequest, request: Request):
    token = request.headers.get("authorization", "").replace("Bearer ", "")
    user = user_service.user_for_token(token)
    if user and req.duration_seconds > 20 and not payments.plan_active(user):
        raise HTTPException(402, "Long videos are a Premium feature. Please upgrade your plan.")
    scene_count_pre = max(1, round(req.duration_seconds / req.scene_duration_seconds))
    credit_cost = credits.cost_for_clips(scene_count_pre)
    if user and credits.balance(user) < credit_cost:
        raise HTTPException(402, f"Not enough credits. This video needs {credit_cost} credits, "
                                 f"you have {credits.balance(user)}. Buy more credits or upgrade.")
    if user:
        credits.deduct(user["id"], credit_cost)
    scene_count = max(1, round(req.duration_seconds / req.scene_duration_seconds))
    provider, _ = get_video_provider(req.provider)
    projected = provider.estimate_usd(req.scene_duration_seconds, scene_count)
    cap_error = spend.check_cap(projected)
    if cap_error:
        raise HTTPException(402, cap_error)
    job_id = pipeline.start_pipeline(req)
    return {"job_id": job_id, "scene_count": scene_count, "estimated_cost_usd": projected}


@router.get("/{job_id}")
def status(job_id: str):
    job = pipeline.get_pipeline(job_id)
    if job is None:
        raise HTTPException(404, "Kaam nahi mila (server restart hua hoga)")
    return job


@router.post("/{job_id}/pause")
def pause(job_id: str):
    if not pipeline.set_paused(job_id, True):
        raise HTTPException(404, "Kaam nahi mila")
    return pipeline.get_pipeline(job_id)


@router.post("/{job_id}/resume")
def resume(job_id: str):
    if not pipeline.set_paused(job_id, False):
        raise HTTPException(404, "Kaam nahi mila")
    return pipeline.get_pipeline(job_id)
