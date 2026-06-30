import uuid
import string
import random
from sqlalchemy import Column, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.models.base import Base

def generate_uuid():
    return str(uuid.uuid4())

def generate_room_id():
    return "".join(random.choices(string.ascii_lowercase + string.digits, k=10))

class Room(Base):
    __tablename__ = "rooms"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    room_id = Column(String, unique=True, index=True, default=generate_room_id)
    title = Column(String, nullable=False, default="Untitled Room")
    owner_id = Column(String, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    owner = relationship("User", back_populates="rooms")
    members = relationship("RoomMember", back_populates="room", cascade="all, delete-orphan")
    code_files = relationship("CodeFile", back_populates="room", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="room", cascade="all, delete-orphan")

class RoomMember(Base):
    __tablename__ = "room_members"

    id = Column(String, primary_key=True, default=generate_uuid, index=True)
    room_id = Column(String, ForeignKey("rooms.id"), nullable=False)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    joined_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint('room_id', 'user_id', name='uq_room_user'),
    )

    room = relationship("Room", back_populates="members")
    user = relationship("User", back_populates="room_memberships")
