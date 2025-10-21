# from fastapi import FastAPI, Depends, HTTPException, status, Query
# from fastapi.middleware.cors import CORSMiddleware
# from sqlalchemy.orm import Session
# from typing import List, Optional
# import logging

# from database import get_db, init_database
# from models import Room, RoomType, RoomStatus
# from schemas import (
#     RoomCreate, RoomUpdate, RoomResponse, RoomListResponse,
#     RoomSearch, RoomAvailability, RoomStatusUpdate, 
#     RoomStatistics, RoomPriceUpdate, RoomAmenitiesUpdate
# )
# from crud import room_crud

# # Cấu hình logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# # Tạo FastAPI app
# app = FastAPI(
#     title="Room Service",
#     description="Dịch vụ quản lý phòng trong hệ thống khách sạn",
#     version="1.0.0"
# )

# # Cấu hình CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Khởi tạo database khi start app
# @app.on_event("startup")
# async def startup_event():
#     init_database()

# @app.get("/")
# async def root():
#     """
#     Endpoint kiểm tra trạng thái service
#     """
#     return {
#         "message": "Room Service đang hoạt động",
#         "status": "healthy",
#         "version": "1.0.0"
#     }

# @app.get("/health")
# async def health_check():
#     """
#     Endpoint kiểm tra sức khỏe service
#     """
#     return {"status": "healthy", "service": "room_service"}

# # ==================== ROOM ENDPOINTS ====================

# @app.post("/rooms/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
# async def create_room(room: RoomCreate, db: Session = Depends(get_db)):
#     """
#     Tạo Room mới
#     """
#     try:
#         db_room = room_crud.create_room(db=db, room=room)
#         return db_room
#     except ValueError as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     except Exception as e:
#         logger.error(f"Error creating room: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi tạo phòng")

# @app.get("/rooms/", response_model=List[RoomResponse])
# async def get_rooms(
#     skip: int = Query(0, ge=0, description="Số bản ghi bỏ qua"),
#     limit: int = Query(100, ge=1, le=100, description="Số bản ghi trả về"),
#     db: Session = Depends(get_db)
# ):
#     """
#     Lấy danh sách Room với phân trang
#     """
#     try:
#         rooms = room_crud.get_rooms(db=db, skip=skip, limit=limit)
#         return rooms
#     except Exception as e:
#         logger.error(f"Error getting rooms: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng")

# @app.get("/rooms/{room_id}", response_model=RoomResponse)
# async def get_room(room_id: int, db: Session = Depends(get_db)):
#     """
#     Lấy thông tin Room theo ID
#     """
#     try:
#         room = room_crud.get_room(db=db, room_id=room_id)
#         if room is None:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
#         return room
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error getting room {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin phòng")

# @app.get("/rooms/number/{room_number}", response_model=RoomResponse)
# async def get_room_by_number(room_number: str, db: Session = Depends(get_db)):
#     """
#     Lấy thông tin Room theo số phòng
#     """
#     try:
#         room = room_crud.get_room_by_number(db=db, room_number=room_number)
#         if room is None:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng với số phòng này")
#         return room
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error getting room by number {room_number}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin phòng")

# @app.put("/rooms/{room_id}", response_model=RoomResponse)
# async def update_room(
#     room_id: int, 
#     room_update: RoomUpdate, 
#     db: Session = Depends(get_db)
# ):
#     """
#     Cập nhật thông tin Room
#     """
#     try:
#         db_room = room_crud.update_room(db=db, room_id=room_id, room_update=room_update)
#         if db_room is None:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
#         return db_room
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error updating room {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật phòng")

# @app.delete("/rooms/{room_id}")
# async def delete_room(room_id: int, db: Session = Depends(get_db)):
#     """
#     Xóa Room
#     """
#     try:
#         success = room_crud.delete_room(db=db, room_id=room_id)
#         if not success:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
#         return {"message": "Xóa phòng thành công"}
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error deleting room {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi xóa phòng")

# # ==================== SEARCH & FILTER ENDPOINTS ====================

# @app.post("/rooms/search", response_model=List[RoomResponse])
# async def search_rooms(search_params: RoomSearch, db: Session = Depends(get_db)):
#     """
#     Tìm kiếm Room theo nhiều tiêu chí
#     """
#     try:
#         rooms = room_crud.search_rooms(db=db, search_params=search_params)
#         return rooms
#     except Exception as e:
#         logger.error(f"Error searching rooms: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi tìm kiếm phòng")

# @app.get("/rooms/available/", response_model=List[RoomResponse])
# async def get_available_rooms(db: Session = Depends(get_db)):
#     """
#     Lấy danh sách Room có sẵn
#     """
#     try:
#         rooms = room_crud.get_available_rooms(db=db)
#         return rooms
#     except Exception as e:
#         logger.error(f"Error getting available rooms: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng có sẵn")

# @app.get("/rooms/type/{room_type}", response_model=List[RoomResponse])
# async def get_rooms_by_type(room_type: RoomType, db: Session = Depends(get_db)):
#     """
#     Lấy danh sách Room theo loại
#     """
#     try:
#         rooms = room_crud.get_rooms_by_type(db=db, room_type=room_type)
#         return rooms
#     except Exception as e:
#         logger.error(f"Error getting rooms by type: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng theo loại")

# @app.get("/rooms/floor/{floor_number}", response_model=List[RoomResponse])
# async def get_rooms_by_floor(floor_number: int, db: Session = Depends(get_db)):
#     """
#     Lấy danh sách Room theo tầng
#     """
#     try:
#         rooms = room_crud.get_rooms_by_floor(db=db, floor_number=floor_number)
#         return rooms
#     except Exception as e:
#         logger.error(f"Error getting rooms by floor: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng theo tầng")

# @app.get("/rooms/status/{status}", response_model=List[RoomResponse])
# async def get_rooms_by_status(status: RoomStatus, db: Session = Depends(get_db)):
#     """
#     Lấy danh sách Room theo trạng thái
#     """
#     try:
#         rooms = room_crud.get_rooms_by_status(db=db, status=status)
#         return rooms
#     except Exception as e:
#         logger.error(f"Error getting rooms by status: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng theo trạng thái")

# # ==================== ROOM MANAGEMENT ENDPOINTS ====================

# @app.put("/rooms/{room_id}/status", response_model=RoomResponse)
# async def update_room_status(
#     room_id: int,
#     status_update: RoomStatusUpdate,
#     db: Session = Depends(get_db)
# ):
#     """
#     Cập nhật trạng thái phòng
#     """
#     try:
#         db_room = room_crud.update_room_status(
#             db=db, 
#             room_id=room_id, 
#             status=status_update.status,
#             reason=status_update.reason
#         )
#         if db_room is None:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
#         return db_room
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error updating room status {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật trạng thái phòng")

# @app.put("/rooms/{room_id}/price", response_model=RoomResponse)
# async def update_room_price(
#     room_id: int,
#     price_update: RoomPriceUpdate,
#     db: Session = Depends(get_db)
# ):
#     """
#     Cập nhật giá phòng
#     """
#     try:
#         db_room = room_crud.update_room_price(
#             db=db,
#             room_id=room_id,
#             price_per_night=price_update.price_per_night,
#             price_per_hour=price_update.price_per_hour
#         )
#         if db_room is None:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
#         return db_room
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error updating room price {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật giá phòng")

# @app.put("/rooms/{room_id}/amenities", response_model=RoomResponse)
# async def update_room_amenities(
#     room_id: int,
#     amenities_update: RoomAmenitiesUpdate,
#     db: Session = Depends(get_db)
# ):
#     """
#     Cập nhật tiện ích phòng
#     """
#     try:
#         room_update = RoomUpdate(amenities=amenities_update.amenities)
#         db_room = room_crud.update_room(db=db, room_id=room_id, room_update=room_update)
#         if db_room is None:
#             raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
#         return db_room
#     except HTTPException:
#         raise
#     except Exception as e:
#         logger.error(f"Error updating room amenities {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật tiện ích phòng")

# # ==================== AVAILABILITY & STATISTICS ENDPOINTS ====================

# @app.post("/rooms/{room_id}/availability")
# async def check_room_availability(
#     room_id: int,
#     availability: RoomAvailability,
#     db: Session = Depends(get_db)
# ):
#     """
#     Kiểm tra phòng có sẵn trong khoảng thời gian
#     """
#     try:
#         is_available = room_crud.check_room_availability(
#             db=db,
#             room_id=room_id,
#             check_in=availability.check_in_date,
#             check_out=availability.check_out_date
#         )
#         return {
#             "room_id": room_id,
#             "available": is_available,
#             "check_in_date": availability.check_in_date,
#             "check_out_date": availability.check_out_date
#         }
#     except Exception as e:
#         logger.error(f"Error checking room availability {room_id}: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi kiểm tra tính khả dụng phòng")

# @app.get("/rooms/statistics", response_model=RoomStatistics)
# async def get_room_statistics(db: Session = Depends(get_db)):
#     """
#     Lấy thống kê phòng
#     """
#     try:
#         stats = room_crud.get_room_statistics(db=db)
#         return stats
#     except Exception as e:
#         logger.error(f"Error getting room statistics: {e}")
#         raise HTTPException(status_code=500, detail="Lỗi server khi lấy thống kê phòng")

# # ==================== UTILITY ENDPOINTS ====================

# @app.get("/rooms/types/", response_model=List[str])
# async def get_room_types():
#     """
#     Lấy danh sách các loại phòng
#     """
#     return [room_type.value for room_type in RoomType]

# @app.get("/rooms/statuses/", response_model=List[str])
# async def get_room_statuses():
#     """
#     Lấy danh sách các trạng thái phòng
#     """
#     return [status.value for status in RoomStatus]

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(app, host="0.0.0.0", port=8002)
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import logging

from database import get_db, init_database
from models import Room, RoomType, RoomStatus
from schemas import (
    RoomCreate, RoomUpdate, RoomResponse, RoomListResponse,
    RoomSearch, RoomAvailability, RoomStatusUpdate, 
    RoomStatistics, RoomPriceUpdate, RoomAmenitiesUpdate
)
from crud import room_crud

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Tạo FastAPI app
app = FastAPI(
    title="Room Service",
    description="Dịch vụ quản lý phòng trong hệ thống khách sạn",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo database khi start app
@app.on_event("startup")
async def startup_event():
    init_database()

@app.get("/")
async def root():
    """
    Endpoint kiểm tra trạng thái service
    """
    return {
        "message": "Room Service đang hoạt động",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """
    Endpoint kiểm tra sức khỏe service
    """
    return {"status": "healthy", "service": "room_service"}

# ==================== ROOM ENDPOINTS ====================

@app.post("/rooms/", response_model=RoomResponse, status_code=status.HTTP_201_CREATED)
async def create_room(room: RoomCreate, db: Session = Depends(get_db)):
    """
    Tạo Room mới
    """
    try:
        db_room = room_crud.create_room(db=db, room=room)
        return db_room
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating room: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo phòng")

@app.get("/rooms/", response_model=List[RoomResponse])
async def get_rooms(
    skip: int = Query(0, ge=0, description="Số bản ghi bỏ qua"),
    limit: int = Query(100, ge=1, le=100, description="Số bản ghi trả về"),
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách Room với phân trang
    """
    try:
        rooms = room_crud.get_rooms(db=db, skip=skip, limit=limit)
        return rooms
    except Exception as e:
        logger.error(f"Error getting rooms: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng")

@app.get("/rooms/{room_id}", response_model=RoomResponse)
async def get_room(room_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin Room theo ID
    """
    try:
        room = room_crud.get_room(db=db, room_id=room_id)
        if room is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
        return room
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting room {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin phòng")

@app.get("/rooms/number/{room_number}", response_model=RoomResponse)
async def get_room_by_number(room_number: str, db: Session = Depends(get_db)):
    """
    Lấy thông tin Room theo số phòng
    """
    try:
        room = room_crud.get_room_by_number(db=db, room_number=room_number)
        if room is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng với số phòng này")
        return room
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting room by number {room_number}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin phòng")

@app.put("/rooms/{room_id}", response_model=RoomResponse)
async def update_room(
    room_id: int, 
    room_update: RoomUpdate, 
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin Room
    """
    try:
        db_room = room_crud.update_room(db=db, room_id=room_id, room_update=room_update)
        if db_room is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
        return db_room
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating room {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật phòng")

@app.delete("/rooms/{room_id}")
async def delete_room(room_id: int, db: Session = Depends(get_db)):
    """
    Xóa Room
    """
    try:
        success = room_crud.delete_room(db=db, room_id=room_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
        return {"message": "Xóa phòng thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting room {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi xóa phòng")

# ==================== SEARCH & FILTER ENDPOINTS ====================

@app.post("/rooms/search", response_model=List[RoomResponse])
async def search_rooms(search_params: RoomSearch, db: Session = Depends(get_db)):
    """
    Tìm kiếm Room theo nhiều tiêu chí
    """
    try:
        rooms = room_crud.search_rooms(db=db, search_params=search_params)
        return rooms
    except Exception as e:
        logger.error(f"Error searching rooms: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tìm kiếm phòng")

@app.get("/rooms/available/", response_model=List[RoomResponse])
async def get_available_rooms(db: Session = Depends(get_db)):
    """
    Lấy danh sách Room có sẵn
    """
    try:
        rooms = room_crud.get_available_rooms(db=db)
        return rooms
    except Exception as e:
        logger.error(f"Error getting available rooms: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng có sẵn")

@app.get("/rooms/type/{room_type}", response_model=List[RoomResponse])
async def get_rooms_by_type(room_type: RoomType, db: Session = Depends(get_db)):
    """
    Lấy danh sách Room theo loại
    """
    try:
        rooms = room_crud.get_rooms_by_type(db=db, room_type=room_type)
        return rooms
    except Exception as e:
        logger.error(f"Error getting rooms by type: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng theo loại")

@app.get("/rooms/floor/{floor_number}", response_model=List[RoomResponse])
async def get_rooms_by_floor(floor_number: int, db: Session = Depends(get_db)):
    """
    Lấy danh sách Room theo tầng
    """
    try:
        rooms = room_crud.get_rooms_by_floor(db=db, floor_number=floor_number)
        return rooms
    except Exception as e:
        logger.error(f"Error getting rooms by floor: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng theo tầng")

@app.get("/rooms/status/{status}", response_model=List[RoomResponse])
async def get_rooms_by_status(status: RoomStatus, db: Session = Depends(get_db)):
    """
    Lấy danh sách Room theo trạng thái
    """
    try:
        rooms = room_crud.get_rooms_by_status(db=db, status=status)
        return rooms
    except Exception as e:
        logger.error(f"Error getting rooms by status: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách phòng theo trạng thái")

# ==================== ROOM MANAGEMENT ENDPOINTS ====================

@app.put("/rooms/{room_id}/status", response_model=RoomResponse)
async def update_room_status(
    room_id: int,
    status_update: RoomStatusUpdate,
    db: Session = Depends(get_db)
):
    """
    Cập nhật trạng thái phòng
    """
    try:
        db_room = room_crud.update_room_status(
            db=db, 
            room_id=room_id, 
            status=status_update.status,
            reason=status_update.reason
        )
        if db_room is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
        return db_room
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating room status {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật trạng thái phòng")

@app.put("/rooms/{room_id}/price", response_model=RoomResponse)
async def update_room_price(
    room_id: int,
    price_update: RoomPriceUpdate,
    db: Session = Depends(get_db)
):
    """
    Cập nhật giá phòng
    """
    try:
        db_room = room_crud.update_room_price(
            db=db,
            room_id=room_id,
            price_per_night=price_update.price_per_night,
            price_per_hour=price_update.price_per_hour
        )
        if db_room is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
        return db_room
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating room price {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật giá phòng")

@app.put("/rooms/{room_id}/amenities", response_model=RoomResponse)
async def update_room_amenities(
    room_id: int,
    amenities_update: RoomAmenitiesUpdate,
    db: Session = Depends(get_db)
):
    """
    Cập nhật tiện ích phòng
    """
    try:
        room_update = RoomUpdate(amenities=amenities_update.amenities)
        db_room = room_crud.update_room(db=db, room_id=room_id, room_update=room_update)
        if db_room is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy phòng")
        return db_room
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating room amenities {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật tiện ích phòng")

# ==================== AVAILABILITY & STATISTICS ENDPOINTS ====================

@app.post("/rooms/{room_id}/availability")
async def check_room_availability(
    room_id: int,
    availability: RoomAvailability,
    db: Session = Depends(get_db)
):
    """
    Kiểm tra phòng có sẵn trong khoảng thời gian
    """
    try:
        is_available = room_crud.check_room_availability(
            db=db,
            room_id=room_id,
            check_in=availability.check_in_date,
            check_out=availability.check_out_date
        )
        return {
            "room_id": room_id,
            "available": is_available,
            "check_in_date": availability.check_in_date,
            "check_out_date": availability.check_out_date
        }
    except Exception as e:
        logger.error(f"Error checking room availability {room_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi kiểm tra tính khả dụng phòng")

@app.get("/rooms/statistics", response_model=RoomStatistics)
async def get_room_statistics(db: Session = Depends(get_db)):
    """
    Lấy thống kê phòng
    """
    try:
        stats = room_crud.get_room_statistics(db=db)
        return stats
    except Exception as e:
        logger.error(f"Error getting room statistics: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thống kê phòng")

# ==================== UTILITY ENDPOINTS ====================

@app.get("/rooms/types/", response_model=List[str])
async def get_room_types():
    """
    Lấy danh sách các loại phòng
    """
    return [room_type.value for room_type in RoomType]

@app.get("/rooms/statuses/", response_model=List[str])
async def get_room_statuses():
    """
    Lấy danh sách các trạng thái phòng
    """
    return [status.value for status in RoomStatus]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)