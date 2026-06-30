import socketio
import json
from sqlalchemy.future import select
from app.database.session import AsyncSessionLocal
from app.models.code import CodeFile
from app.models.message import Message
from app.models.room import RoomMember
from app.config import settings

# Configure Socket.IO Server
# We use AsyncServer with ASGIApp for FastAPI
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins=settings.BACKEND_CORS_ORIGINS)

socket_app = socketio.ASGIApp(sio)

@sio.event
async def connect(sid, environ):
    # Depending on auth implementation we can parse JWT from headers or query string
    print(f"Client connected: {sid}")

@sio.event
async def disconnect(sid):
    print(f"Client disconnected: {sid}")

@sio.event
async def join_room(sid, data):
    room_id = data.get("room_id")
    user_id = data.get("user_id")
    user_name = data.get("user_name")
    
    if room_id and user_id:
        await sio.enter_room(sid, room_id)
        
        async with AsyncSessionLocal() as db:
            from app.models.room import Room
            room_result = await db.execute(select(Room).where(Room.room_id == room_id))
            room_db = room_result.scalars().first()
            if not room_db:
                return
            
            # Fetch current code file state
            result = await db.execute(select(CodeFile).where(CodeFile.room_id == room_db.id))
            code_file = result.scalars().first()
            if code_file:
                await sio.emit("code_state", {"code": code_file.code, "language": code_file.language}, to=sid)
                
            # Add to RoomMember if not exists
            from app.models.room import RoomMember
            member_result = await db.execute(
                select(RoomMember).where(RoomMember.room_id == room_db.id, RoomMember.user_id == user_id)
            )
            if not member_result.scalars().first():
                new_member = RoomMember(room_id=room_db.id, user_id=user_id)
                db.add(new_member)
                await db.commit()
        
        # Notify others in the room
        await sio.emit("user_joined", {"user_id": user_id, "user_name": user_name}, room=room_id, skip_sid=sid)
        print(f"User {user_name} ({user_id}) joined room {room_id} with sid {sid}")

@sio.event
async def leave_room(sid, data):
    room_id = data.get("room_id")
    user_id = data.get("user_id")
    user_name = data.get("user_name")
    
    if room_id:
        await sio.leave_room(sid, room_id)
        await sio.emit("user_left", {"user_id": user_id, "user_name": user_name}, room=room_id)
        print(f"User {user_name} ({user_id}) left room {room_id} with sid {sid}")

@sio.event
async def code_change(sid, data):
    room_id = data.get("room_id")
    code = data.get("code")
    language = data.get("language")
    
    # Broadcast to other users in the room
    await sio.emit("code_update", {"code": code, "language": language, "sid": sid}, room=room_id, skip_sid=sid)
    
    # Save code to database periodically or directly depending on load
    async with AsyncSessionLocal() as db:
        from app.models.room import Room
        room_result = await db.execute(select(Room).where(Room.room_id == room_id))
        room_db = room_result.scalars().first()
        if not room_db:
            return
            
        result = await db.execute(select(CodeFile).where(CodeFile.room_id == room_db.id))
        code_file = result.scalars().first()
        if code_file:
            code_file.code = code
            code_file.language = language
        else:
            new_file = CodeFile(room_id=room_db.id, code=code, language=language)
            db.add(new_file)
        await db.commit()

@sio.event
async def cursor_move(sid, data):
    room_id = data.get("room_id")
    # Broadcast cursor position to other users
    await sio.emit("cursor_update", data, room=room_id, skip_sid=sid)

@sio.event
async def send_message(sid, data):
    room_id = data.get("room_id")
    user_id = data.get("user_id")
    user_name = data.get("user_name")
    message = data.get("message")
    
    # Save message to database
    async with AsyncSessionLocal() as db:
        from app.models.room import Room
        room_result = await db.execute(select(Room).where(Room.room_id == room_id))
        room_db = room_result.scalars().first()
        if not room_db:
            return
            
        new_msg = Message(room_id=room_db.id, user_id=user_id, message=message)
        db.add(new_msg)
        await db.commit()
    
    # Broadcast message
    await sio.emit("new_message", {
        "user_id": user_id,
        "user_name": user_name,
        "message": message,
        "created_at": new_msg.created_at.isoformat() if new_msg.created_at else None
    }, room=room_id)

@sio.event
async def typing_status(sid, data):
    room_id = data.get("room_id")
    await sio.emit("typing_update", data, room=room_id, skip_sid=sid)
