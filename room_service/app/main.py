from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional

from .database import get_db, init_database
from .schemas import (
    RoomCreate, RoomResponse, RoomUpdateStatus,
    RoomTypeCreate, RoomTypeResponse
)
from .models import RoomStatus
from .crud import room_crud

app = FastAPI(
    title="Room Service",
    description="Quản lý phòng và loại phòng (Database riêng)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    init_database()

# ==================== ROOM TYPES ENDPOINTS ====================

@app.post("/room-types/", response_model=RoomTypeResponse, status_code=status.HTTP_201_CREATED)
async def create_room_type(room_type: RoomTypeCreate, db: Session = Depends(get_db)):
    """Tạo loại phòng mới (VD: Deluxe, Standard)"""
    return room_crud.create_room_type(db, room_type)

@app.get("/room-types/", response_model=List[RoomTypeResponse])
async def get_room_types(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return room_crud.get_room_types(db, skip, limit)

@app.get("/room-types/{type_id}", response_model=RoomTypeResponse)
async def get_room_type_detail(type_id: int, db: Session = Depends(get_db)):
    rt = room_crud.get_room_type(db, type_id)
    if not rt:
        raise HTTPException(status_code=404, detail="Room Type not found")
    return rt

# ==================== ROOMS ENDPOINTS ====================

@app.post("/rooms/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(room: RoomCreate, db: Session = Depends(get_db)):
    """Tạo phòng vật lý mới (VD: 101, 102)"""
    try:
        return room_crud.create_room(db, room)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/rooms/", response_model=List[RoomResponse])
async def get_rooms(
    skip: int = 0, 
    limit: int = 100, 
    status: Optional[RoomStatus] = None, 
    db: Session = Depends(get_db)
):
    """Lấy danh sách phòng (Có thể lọc theo status: AVAILABLE, DIRTY...)"""
    return room_crud.get_rooms(db, skip, limit, status)

@app.get("/rooms/{room_id}", response_model=RoomResponse)
async def get_room_detail(room_id: int, db: Session = Depends(get_db)):
    room = room_crud.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room

@app.put("/rooms/{room_id}/status", response_model=RoomResponse)
async def update_room_status(
    room_id: int, 
    status_update: RoomUpdateStatus, 
    db: Session = Depends(get_db)
):
    """Cập nhật trạng thái vật lý (VD: Dọn phòng xong -> AVAILABLE)"""
    room = room_crud.update_room_status(db, room_id, status_update.status)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room

@app.delete("/rooms/{room_id}")
async def delete_room(room_id: int, db: Session = Depends(get_db)):
    success = room_crud.delete_room(db, room_id)
    if not success:
        raise HTTPException(status_code=404, detail="Room not found")
    return {"message": "Room deleted successfully"}

# Endpoint API nội bộ cho Booking Service gọi
@app.get("/internal/rooms/check/{room_id}")
async def check_room_exists_and_price(room_id: int, db: Session = Depends(get_db)):
    """API để Booking Service lấy giá và check phòng tồn tại"""
    room = room_crud.get_room(db, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return {
        "id": room.id,
        "room_number": room.room_number,
        "base_price": room.room_type.base_price,
        "status": room.status
    }

if __name__ == "__main__":
    import uvicorn
    # Chạy trên port 8002 để tránh trùng với Identity Service (8001)
    uvicorn.run(app, host="0.0.0.0", port=8002)