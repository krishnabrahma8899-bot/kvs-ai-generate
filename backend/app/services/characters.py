"""Locked character description ko scene prompt mein ghusao,
taaki hero har scene mein ek jaisa dikhe."""
from app.schemas.character import Character
from app.schemas.script import Scene


def apply_characters(scene: Scene, characters: list[Character]) -> tuple[Scene, int | None, str]:
    """(naya scene, seed, reference image url) lautata hai."""
    text = f"{scene.visual_prompt} {scene.dialogue} {scene.speaker}".lower()
    matched = [c for c in characters if c.name.lower() in text]
    if not matched:
        return scene, None, ""
    locks = "; ".join(
        f"{c.name}: {c.locked_description}" for c in matched if c.locked_description)
    new_scene = scene.model_copy(update={
        "visual_prompt": scene.visual_prompt.rstrip(". ")
        + f". Character consistency (same face, same outfit, same hairstyle in every scene): {locks}."
    }) if locks else scene
    seed = matched[0].seed
    reference = next((c.reference_image_url for c in matched if c.reference_image_url), "")
    return new_scene, seed, reference


def reference_image_path(reference_image_url: str):
    """Reference image ka asal file path, agar maujood ho."""
    import pathlib
    from app.services.storage import storage_dir
    if not reference_image_url.startswith("/media/"):
        return None
    base = storage_dir().resolve()
    path = (base / reference_image_url.removeprefix("/media/")).resolve()
    if base in path.parents and path.exists():
        return path
    return None
