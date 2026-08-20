import datetime

from sqlalchemy import Column, Integer, String, DateTime, Text, LargeBinary

from app.database import Base


class Contact(Base):
    """
    A person the USER has explicitly chosen to add, along with a face
    embedding used for future matching. This is the ONLY source of
    identity data the face-matching endpoint is allowed to use.
    """
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    notes = Column(Text, nullable=True)
    face_encoding = Column(LargeBinary, nullable=False)  # pickled numpy array
    photo_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class ScanHistory(Base):
    """Optional log of scans performed, useful for an activity feed in the app."""
    __tablename__ = "scan_history"

    id = Column(Integer, primary_key=True, index=True)
    scan_type = Column(String, nullable=False)  # "face" | "object" | "language"
    result_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
