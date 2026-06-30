from pydantic import BaseModel
from datetime import datetime

class CodeFileBase(BaseModel):
    language: str
    code: str

class CodeFileUpdate(CodeFileBase):
    pass

class CodeFileResponse(CodeFileBase):
    id: str
    room_id: str
    updated_at: datetime

    class Config:
        from_attributes = True
