"""Character reference image upload."""
import uuid
from fastapi import APIRouter, File, HTTPException, UploadFile
from app.schemas.character import Character
from app.services import character_library
from app.services.storage import storage_dir

router = APIRouter(prefix="/api/characters", tags=["characters"])
ALLOWED = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}


@router.post("/reference-image")
async def upload_reference_image(file: UploadFile = File(...)):
    suffix = "." + (file.filename or "").rsplit(".", 1)[-1].lower()
    if suffix not in ALLOWED:
        raise HTTPException(400, "Sirf PNG, JPG ya WEBP image chalegi")
    data = await file.read()
    if len(data) > 10 * 1024 * 1024:
        raise HTTPException(400, "Image 10 MB se badi hai")
    uploads = storage_dir() / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    name = f"character_{uuid.uuid4().hex[:8]}{suffix}"
    (uploads / name).write_bytes(data)
    return {"reference_image_url": f"/media/uploads/{name}"}


@router.get("/library", response_model=list[Character])
def library():
    return character_library.list_characters()


@router.post("/library", response_model=Character)
def save_to_library(character: Character):
    return character_library.save_character(character.model_dump())


@router.delete("/library/{name}")
def delete_from_library(name: str):
    if not character_library.delete_character(name):
        raise HTTPException(404, "Character library mein nahi mila")
    return {"deleted": True}
