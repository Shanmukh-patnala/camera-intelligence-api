"""
Language service: OCR the scanned text, detect its language, translate it.
"""

import io

import pytesseract
from PIL import Image
from langdetect import detect, DetectorFactory
from deep_translator import GoogleTranslator

DetectorFactory.seed = 0  # deterministic langdetect results


def extract_text(image_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    text = pytesseract.image_to_string(image)
    return text.strip()


def detect_language(text: str) -> str | None:
    if not text:
        return None
    try:
        return detect(text)
    except Exception:
        return None


def translate_text(text: str, target_lang: str = "en") -> str | None:
    if not text:
        return None
    try:
        return GoogleTranslator(source="auto", target=target_lang).translate(text)
    except Exception:
        return None


def scan_and_translate(image_bytes: bytes, target_lang: str = "en") -> dict:
    text = extract_text(image_bytes)
    if not text:
        return {
            "found_text": False,
            "original_text": None,
            "detected_language": None,
            "translated_text": None,
        }

    lang = detect_language(text)
    translated = None
    if lang and lang != target_lang:
        translated = translate_text(text, target_lang)

    return {
        "found_text": True,
        "original_text": text,
        "detected_language": lang,
        "translated_text": translated,
    }
