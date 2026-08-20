"""
Face service.

IMPORTANT DESIGN BOUNDARY:
This service ONLY ever compares a scanned face against the user's own
private `contacts` table (people explicitly added by the user). It does
NOT and MUST NOT perform any open-web / reverse-image / Google search for
faces. That kind of non-consensual facial-recognition lookup is out of
scope for this project by design.
"""

import io
import pickle

import face_recognition
import numpy as np
from sqlalchemy.orm import Session

from app.models import Contact

MATCH_TOLERANCE = 0.5  # lower = stricter match


def get_face_encoding(image_bytes: bytes) -> np.ndarray | None:
    """Extract a single face encoding from raw image bytes. Returns None if no face found."""
    image = face_recognition.load_image_file(io.BytesIO(image_bytes))
    locations = face_recognition.face_locations(image)
    if not locations:
        return None
    encodings = face_recognition.face_encodings(image, known_face_locations=locations)
    return encodings[0] if encodings else None


def add_contact(db: Session, name: str, image_bytes: bytes, notes: str | None = None) -> Contact | None:
    """Register a new person the user has explicitly chosen to add."""
    encoding = get_face_encoding(image_bytes)
    if encoding is None:
        return None

    contact = Contact(
        name=name,
        notes=notes,
        face_encoding=pickle.dumps(encoding),
    )
    db.add(contact)
    db.commit()
    db.refresh(contact)
    return contact


def match_face(db: Session, image_bytes: bytes) -> dict:
    """
    Compare a scanned face against all contacts in the PRIVATE local database.
    Returns a match if found, otherwise flags the face as unknown -- it never
    falls back to an internet search.
    """
    encoding = get_face_encoding(image_bytes)
    if encoding is None:
        return {"found_face": False, "match": None}

    contacts = db.query(Contact).all()
    if not contacts:
        return {"found_face": True, "match": None, "message": "No contacts saved yet."}

    known_encodings = [pickle.loads(c.face_encoding) for c in contacts]
    distances = face_recognition.face_distance(known_encodings, encoding)

    best_idx = int(np.argmin(distances))
    best_distance = float(distances[best_idx])

    if best_distance <= MATCH_TOLERANCE:
        contact = contacts[best_idx]
        return {
            "found_face": True,
            "match": {
                "contact_id": contact.id,
                "name": contact.name,
                "notes": contact.notes,
                "confidence": round(1 - best_distance, 3),
            },
        }

    return {
        "found_face": True,
        "match": None,
        "message": "Face not recognized. Add them as a new contact if you'd like to save them.",
    }
