from fastapi import APIRouter, UploadFile, File

from app.services import object_service

router = APIRouter()


@router.post("/scan")
async def scan_object(image: UploadFile = File(...)):
    """
    Identify an object or clothing item from a camera frame.
    Always returns a local classification; also returns a web/visual
    search result if SERPAPI_KEY is configured in the environment.
    """
    image_bytes = await image.read()
    result = object_service.identify_object(image_bytes)
    return result
