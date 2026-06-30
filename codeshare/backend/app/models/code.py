import uuid
from sqlalchemy import Column, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

def generate_uuid():
    return str(uuid.uuid4())

class CodeFile(Base):
    __tablename__ = "code_files"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    room_id = Column(String, ForeignKey("rooms.id"), nullable=False)
    language = Column(String, default="javascript")
    code = Column(Text, default="")
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    room = relationship("Room", back_populates="code_files")
