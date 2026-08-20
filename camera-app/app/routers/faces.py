from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Contact
from app.services import face_service

router = APIRouter()


@router.post("/contacts")
async def add_contact(
    name: str = Form(...),
    notes: str | None = Form(None),
    image: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Explicitly register a person you know, with a clear photo of their face."""
    image_bytes = await image.read()
    contact = face_service.add_contact(db, name=name, image_bytes=image_bytes, notes=notes)
    if contact is None:
        raise HTTPException(status_code=400, detail="No face detected in the uploaded image.")
    return {"id": contact.id, "name": contact.name, "notes": contact.notes}


@router.get("/contacts")
def list_contacts(db: Session = Depends(get_db)):
    contacts = db.query(Contact).all()
    return [{"id": c.id, "name": c.name, "notes": c.notes} for c in contacts]


@router.delete("/contacts/{contact_id}")
def delete_contact(contact_id: int, db: Session = Depends(get_db)):
    contact = db.query(Contact).get(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found.")
    db.delete(contact)
    db.commit()
    return {"deleted": contact_id}


@router.post("/scan")
async def scan_face(image: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    Scan a face from the camera and check it against your PRIVATE contacts
    only. Unknown faces are reported as unknown, never looked up online.
    """
    image_bytes = await image.read()
    result = face_service.match_face(db, image_bytes)
    return result
