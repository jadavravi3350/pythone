from pydantic import BaseModel
from datetime import datetime
from app.schemas.user import UserResponse

class MessageBase(BaseModel):
    message: str

class MessageCreate(MessageBase):
    room_id: str

class MessageResponse(MessageBase):
    id: str
    room_id: str
    user_id: str
    created_at: datetime
    user: UserResponse

    class Config:
        from_attributes = True
