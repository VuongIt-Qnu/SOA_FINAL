# room_service/seed_data.py
import logging
from .database import SessionLocal, init_database
from .models import Room, RoomType, RoomStatus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_rooms():
    init_database()
    db = SessionLocal()
    try:
        logger.info("--- BẮT ĐẦU SEED ROOM SERVICE ---")

        # 1. Xóa dữ liệu cũ (Xóa Room trước vì Room phụ thuộc RoomType)
        db.query(Room).delete()
        db.query(RoomType).delete()
        db.commit()
        logger.info("Đã xóa dữ liệu cũ.")

        # 2. Tạo Room Types
        types = [
            RoomType(
                name="Standard Single",
                base_price=500000,
                capacity=1,
                amenities=["Wifi", "TV", "Air Conditioner"],
                description="Phòng đơn tiêu chuẩn, đầy đủ tiện nghi cơ bản."
            ),
            RoomType(
                name="Deluxe Double",
                base_price=1200000,
                capacity=2,
                amenities=["Wifi", "TV 4K", "Bathtub", "City View", "Mini Bar"],
                description="Phòng đôi sang trọng với bồn tắm và view thành phố."
            ),
            RoomType(
                name="President Suite",
                base_price=5000000,
                capacity=4,
                amenities=["Wifi", "Smart Home", "Jacuzzi", "Ocean View", "Kitchen", "Butler Service"],
                description="Căn hộ tổng thống đẳng cấp 5 sao."
            )
        ]
        db.add_all(types)
        db.commit()
        # Refresh để lấy ID của các RoomType vừa tạo
        for t in types: db.refresh(t)
        
        logger.info("Đã tạo 3 loại phòng.")

        # 3. Tạo Rooms (Phòng vật lý)
        # Giả sử types[0] là Standard, types[1] là Deluxe...
        rooms = [
            # Tầng 1: Standard
            Room(room_number="101", floor=1, room_type_id=types[0].id, status=RoomStatus.AVAILABLE),
            Room(room_number="102", floor=1, room_type_id=types[0].id, status=RoomStatus.DIRTY),
            Room(room_number="103", floor=1, room_type_id=types[0].id, status=RoomStatus.MAINTENANCE),
            
            # Tầng 2: Deluxe
            Room(room_number="201", floor=2, room_type_id=types[1].id, status=RoomStatus.AVAILABLE),
            Room(room_number="202", floor=2, room_type_id=types[1].id, status=RoomStatus.AVAILABLE),
            
            # Tầng 3: Suite
            Room(room_number="301", floor=3, room_type_id=types[2].id, status=RoomStatus.AVAILABLE),
        ]

        db.add_all(rooms)
        db.commit()
        logger.info(f"✅ Đã tạo {len(rooms)} phòng vật lý thành công!")

    except Exception as e:
        logger.error(f"❌ Lỗi seed data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_rooms()