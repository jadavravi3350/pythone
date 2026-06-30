from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List

from app.database.session import get_db
from app.models.user import User
from app.models.room import Room, RoomMember
from app.schemas.room import RoomCreate, RoomResponse, RoomDetailResponse
from app.services.auth import get_current_user

router = APIRouter()

@router.post("/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(
    room_in: RoomCreate, 
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    new_room = Room(
        title=room_in.title,
        owner_id=current_user.id
    )
    db.add(new_room)
    await db.commit()
    await db.refresh(new_room)

    # Add owner as a member
    member = RoomMember(room_id=new_room.id, user_id=current_user.id)
    db.add(member)
    
    # Create empty code file
    from app.models.code import CodeFile
    code_file = CodeFile(room_id=new_room.id, code="// Start coding here\n", language="javascript")
    db.add(code_file)
    
    await db.commit()
    
    # We need to reload to get owner relationship if needed
    result = await db.execute(select(Room).options(selectinload(Room.owner)).where(Room.id == new_room.id))
    return result.scalars().first()

@router.get("/", response_model=List[RoomResponse])
async def list_rooms(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Room).join(RoomMember).where(RoomMember.user_id == current_user.id).options(selectinload(Room.owner))
    )
    return result.scalars().all()

@router.get("/{room_id}", response_model=RoomDetailResponse)
async def get_room(
    room_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(Room)
        .where(Room.room_id == room_id)
        .options(selectinload(Room.owner), selectinload(Room.members).selectinload(RoomMember.user))
    )
    room = result.scalars().first()
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
        
    return room

@router.delete("/{room_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_room(
    room_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Room).where(Room.room_id == room_id))
    room = result.scalars().first()
    
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
        
    if room.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this room")
        
    await db.delete(room)
    await db.commit()
    return None
