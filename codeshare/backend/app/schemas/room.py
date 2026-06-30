from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional
from app.schemas.user import UserResponse

class RoomBase(BaseModel):
    title: str

class RoomCreate(RoomBase):
    pass

class RoomResponse(RoomBase):
    id: str
    room_id: str
    owner_id: str
    created_at: datetime
    owner: Optional[UserResponse] = None

    class Config:
        from_attributes = True

class RoomMemberResponse(BaseModel):
    id: str
    room_id: str
    user_id: str
    joined_at: datetime
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True

class RoomDetailResponse(RoomResponse):
    members: List[RoomMemberResponse] = []
