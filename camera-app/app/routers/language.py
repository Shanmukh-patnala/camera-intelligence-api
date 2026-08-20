from fastapi import APIRouter, UploadFile, File, Form

from app.services import language_service

router = APIRouter()


@router.post("/scan")
async def scan_language(
    image: UploadFile = File(...),
    target_lang: str = Form("en"),
):
    """
    Scan text from the camera, detect its language, and translate it
    into target_lang (defaults to English).
    """
    image_bytes = await image.read()
    result = language_service.scan_and_translate(image_bytes, target_lang=target_lang)
    return result
