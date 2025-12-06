from pydantic import BaseModel, Field
from typing import List, Optional
from .models import RoomStatus
from decimal import Decimal

# ==================== ROOM TYPE SCHEMAS ====================
class RoomTypeBase(BaseModel):
    name: str = Field(..., min_length=2, description="Tên loại phòng")
    base_price: float = Field(..., gt=0, description="Giá cơ bản")
    capacity: int = Field(..., gt=0, description="Số người tối đa")
    amenities: Optional[List[str]] = [] # Client gửi lên List, DB lưu JSON
    description: Optional[str] = None

class RoomTypeCreate(RoomTypeBase):
    pass

class RoomTypeResponse(RoomTypeBase):
    id: int
    class Config:
        from_attributes = True

# ==================== ROOM SCHEMAS ====================
class RoomBase(BaseModel):
    room_number: str = Field(..., min_length=1, max_length=10)
    floor: int
    status: Optional[RoomStatus] = RoomStatus.AVAILABLE
    room_type_id: int

class RoomCreate(RoomBase):
    pass

class RoomUpdateStatus(BaseModel):
    status: RoomStatus

class RoomResponse(RoomBase):
    id: int
    # Nested Object: Trả về chi tiết loại phòng kèm theo
    room_type: Optional[RoomTypeResponse] = None

    class Config:
        from_attributes = True