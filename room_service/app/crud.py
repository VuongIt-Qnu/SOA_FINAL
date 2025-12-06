from sqlalchemy.orm import Session
from .models import Room, RoomType, RoomStatus
from .schemas import RoomCreate, RoomTypeCreate, RoomUpdateStatus
from typing import List, Optional

class RoomCRUD:
    # --- ROOM TYPE LOGIC ---
    def create_room_type(self, db: Session, room_type: RoomTypeCreate):
        db_obj = RoomType(
            name=room_type.name,
            base_price=room_type.base_price,
            capacity=room_type.capacity,
            amenities=room_type.amenities, # SQLAlchemy tự convert List -> JSON
            description=room_type.description
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_room_types(self, db: Session, skip: int = 0, limit: int = 100):
        return db.query(RoomType).offset(skip).limit(limit).all()

    def get_room_type(self, db: Session, type_id: int):
        return db.query(RoomType).filter(RoomType.id == type_id).first()

    # --- ROOM LOGIC ---
    def create_room(self, db: Session, room: RoomCreate):
        # 1. Kiểm tra loại phòng có tồn tại không
        if not self.get_room_type(db, room.room_type_id):
            raise ValueError("Loại phòng (Room Type ID) không tồn tại")

        # 2. Kiểm tra số phòng đã trùng chưa
        if db.query(Room).filter(Room.room_number == room.room_number).first():
            raise ValueError(f"Số phòng {room.room_number} đã tồn tại")

        db_room = Room(
            room_number=room.room_number,
            floor=room.floor,
            room_type_id=room.room_type_id,
            status=room.status
        )
        db.add(db_room)
        db.commit()
        db.refresh(db_room)
        return db_room

    def get_rooms(self, db: Session, skip: int = 0, limit: int = 100, status: Optional[RoomStatus] = None):
        query = db.query(Room)
        if status:
            query = query.filter(Room.status == status)
        return query.offset(skip).limit(limit).all()

    def get_room(self, db: Session, room_id: int):
        return db.query(Room).filter(Room.id == room_id).first()
    
    def get_room_by_number(self, db: Session, room_number: str):
        return db.query(Room).filter(Room.room_number == room_number).first()

    def update_room_status(self, db: Session, room_id: int, status: RoomStatus):
        room = self.get_room(db, room_id)
        if room:
            room.status = status
            db.commit()
            db.refresh(room)
        return room
    
    def delete_room(self, db: Session, room_id: int):
        room = self.get_room(db, room_id)
        if room:
            db.delete(room)
            db.commit()
            return True
        return False

room_crud = RoomCRUD()