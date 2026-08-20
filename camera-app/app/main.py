"""
Camera Intelligence API
------------------------
A FastAPI backend that powers a camera app capable of:
  1. Face matching against a PRIVATE, user-managed contacts database
     (no open-web / Google face search - by design, for privacy reasons)
  2. Object identification (local classifier) + optional reverse-image
     search via a pluggable provider (e.g. SerpApi) for objects/clothing
  3. Text scanning -> language detection -> translation

Run with:
    uvicorn app.main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import faces, objects, language

app = FastAPI(
    title="Camera Intelligence API",
    description="Face matching (private DB only), object/clothing search, "
                 "and language detection/translation from camera input.",
    version="1.0.0",
)

# Allow the mobile/web frontend to call this API during development.
# Lock this down to your real frontend origin(s) before deploying.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(faces.router, prefix="/faces", tags=["Faces (private contacts only)"])
app.include_router(objects.router, prefix="/objects", tags=["Objects & Clothing"])
app.include_router(language.router, prefix="/language", tags=["Language & Translation"])


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def root():
    return {
        "status": "ok",
        "service": "Camera Intelligence API",
        "docs": "/docs",
        "note": "Face search is limited to your own private contacts DB. "
                "No open-web face lookup is performed, by design.",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
