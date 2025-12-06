from sqlalchemy import Column, Integer, String, Float, ForeignKey, JSON, Enum as SQLAlchemyEnum
from sqlalchemy.orm import relationship
from .database import Base
import enum

# Enum trạng thái vật lý của phòng
class RoomStatus(str, enum.Enum):
    AVAILABLE = "AVAILABLE"       # Sẵn sàng đón khách
    MAINTENANCE = "MAINTENANCE"   # Đang bảo trì
    DIRTY = "DIRTY"               # Khách vừa trả, chưa dọn

class RoomType(Base):
    __tablename__ = "room_types"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False) # VD: Deluxe Ocean View
    base_price = Column(Float, nullable=False) # Giá gốc
    capacity = Column(Integer, nullable=False, default=2)
    
    # Lưu tiện ích dạng JSON (VD: ["Wifi", "AC", "Bathtub"])
    amenities = Column(JSON, nullable=True) 
    description = Column(String(500), nullable=True)

    # Quan hệ 1-N với Room
    rooms = relationship("Room", back_populates="room_type")

class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(20), unique=True, index=True, nullable=False) # VD: 101, 202
    floor = Column(Integer, nullable=False)
    
    # Khóa ngoại sang RoomType
    room_type_id = Column(Integer, ForeignKey("room_types.id"), nullable=False)
    
    status = Column(SQLAlchemyEnum(RoomStatus), default=RoomStatus.AVAILABLE, nullable=False)

    # Quan hệ N-1 với RoomType
    room_type = relationship("RoomType", back_populates="rooms")