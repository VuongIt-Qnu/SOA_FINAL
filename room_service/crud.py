# from sqlalchemy.orm import Session
# from sqlalchemy import and_, or_, func
# from typing import List, Optional
# from models import Room, RoomType, RoomStatus, RoomPricing, RoomInventory, PricingType
# from schemas import RoomCreate, RoomUpdate, RoomSearch
# from datetime import datetime, timedelta
# import logging
# import json

# # Cấu hình logging
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)

# class RoomCRUD:
#     """
#     Class chứa các thao tác CRUD cho Room
#     """
    
#     def create_room(self, db: Session, room: RoomCreate) -> Room:
#         """
#         Tạo Room mới
#         """
#         try:
#             # Kiểm tra room_number đã tồn tại chưa
#             if self.get_room_by_number(db, room.room_number):
#                 raise ValueError("Số phòng đã được sử dụng")
            
#             # Tạo Room object
#             db_room = Room(**room.dict())
            
#             # Lưu vào database
#             db.add(db_room)
#             db.commit()
#             db.refresh(db_room)
            
#             logger.info(f"Created new room: {room.room_number}")
#             return db_room
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error creating room: {e}")
#             raise e
    
#     def get_room(self, db: Session, room_id: int) -> Optional[Room]:
#         """
#         Lấy Room theo ID
#         """
#         return db.query(Room).filter(Room.id == room_id).first()
    
#     def get_room_by_number(self, db: Session, room_number: str) -> Optional[Room]:
#         """
#         Lấy Room theo số phòng
#         """
#         return db.query(Room).filter(Room.room_number == room_number).first()
    
#     def get_rooms(self, db: Session, skip: int = 0, limit: int = 100) -> List[Room]:
#         """
#         Lấy danh sách Room với phân trang
#         """
#         return db.query(Room).offset(skip).limit(limit).all()
    
#     def get_available_rooms(self, db: Session) -> List[Room]:
#         """
#         Lấy danh sách Room có sẵn
#         """
#         return db.query(Room).filter(
#             and_(
#                 Room.status == RoomStatus.AVAILABLE,
#                 Room.is_active == True
#             )
#         ).all()
    
#     def get_rooms_by_type(self, db: Session, room_type: RoomType) -> List[Room]:
#         """
#         Lấy danh sách Room theo loại
#         """
#         return db.query(Room).filter(Room.room_type == room_type).all()
    
#     def get_rooms_by_floor(self, db: Session, floor_number: int) -> List[Room]:
#         """
#         Lấy danh sách Room theo tầng
#         """
#         return db.query(Room).filter(Room.floor_number == floor_number).all()
    
#     def get_rooms_by_status(self, db: Session, status: RoomStatus) -> List[Room]:
#         """
#         Lấy danh sách Room theo trạng thái
#         """
#         return db.query(Room).filter(Room.status == status).all()
    
#     def search_rooms(self, db: Session, search_params: RoomSearch) -> List[Room]:
#         """
#         Tìm kiếm Room theo nhiều tiêu chí
#         """
#         query = db.query(Room)
        
#         # Tìm kiếm theo từ khóa
#         if search_params.query:
#             query = query.filter(
#                 or_(
#                     Room.name.contains(search_params.query),
#                     Room.room_number.contains(search_params.query),
#                     Room.description.contains(search_params.query)
#                 )
#             )
        
#         # Lọc theo loại phòng
#         if search_params.room_type:
#             query = query.filter(Room.room_type == search_params.room_type)
        
#         # Lọc theo giá
#         if search_params.min_price:
#             query = query.filter(Room.price_per_night >= search_params.min_price)
#         if search_params.max_price:
#             query = query.filter(Room.price_per_night <= search_params.max_price)
        
#         # Lọc theo sức chứa
#         if search_params.capacity:
#             query = query.filter(Room.capacity >= search_params.capacity)
        
#         # Lọc theo tầng
#         if search_params.floor_number:
#             query = query.filter(Room.floor_number == search_params.floor_number)
        
#         # Lọc theo hút thuốc
#         if search_params.smoking_allowed is not None:
#             query = query.filter(Room.smoking_allowed == search_params.smoking_allowed)
        
#         # Lọc theo thú cưng
#         if search_params.pet_friendly is not None:
#             query = query.filter(Room.pet_friendly == search_params.pet_friendly)
        
#         # Lọc theo trạng thái có sẵn
#         if search_params.available_only:
#             query = query.filter(
#                 and_(
#                     Room.status == RoomStatus.AVAILABLE,
#                     Room.is_active == True
#                 )
#             )
        
#         # Phân trang
#         return query.offset(search_params.skip).limit(search_params.limit).all()
    
#     def update_room(self, db: Session, room_id: int, room_update: RoomUpdate) -> Optional[Room]:
#         """
#         Cập nhật thông tin Room
#         """
#         try:
#             db_room = db.query(Room).filter(Room.id == room_id).first()
#             if not db_room:
#                 return None
            
#             # Cập nhật các trường được cung cấp
#             update_data = room_update.dict(exclude_unset=True)
#             for field, value in update_data.items():
#                 setattr(db_room, field, value)
            
#             db.commit()
#             db.refresh(db_room)
            
#             logger.info(f"Updated room: {db_room.room_number}")
#             return db_room
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error updating room {room_id}: {e}")
#             raise e
    
#     def delete_room(self, db: Session, room_id: int) -> bool:
#         """
#         Xóa Room
#         """
#         try:
#             db_room = db.query(Room).filter(Room.id == room_id).first()
#             if not db_room:
#                 return False
            
#             db.delete(db_room)
#             db.commit()
            
#             logger.info(f"Deleted room: {db_room.room_number}")
#             return True
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error deleting room {room_id}: {e}")
#             raise e
    
#     def update_room_status(self, db: Session, room_id: int, status: RoomStatus, reason: str = None) -> Optional[Room]:
#         """
#         Cập nhật trạng thái phòng
#         """
#         try:
#             db_room = db.query(Room).filter(Room.id == room_id).first()
#             if not db_room:
#                 return None
            
#             db_room.status = status
#             db.commit()
#             db.refresh(db_room)
            
#             logger.info(f"Updated room {db_room.room_number} status to {status}")
#             return db_room
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error updating room status {room_id}: {e}")
#             raise e
    
#     def update_room_price(self, db: Session, room_id: int, price_per_night: float = None, price_per_hour: float = None) -> Optional[Room]:
#         """
#         Cập nhật giá phòng
#         """
#         try:
#             db_room = db.query(Room).filter(Room.id == room_id).first()
#             if not db_room:
#                 return None
            
#             if price_per_night is not None:
#                 db_room.price_per_night = price_per_night
#             if price_per_hour is not None:
#                 db_room.price_per_hour = price_per_hour
            
#             db.commit()
#             db.refresh(db_room)
            
#             logger.info(f"Updated room {db_room.room_number} price")
#             return db_room
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error updating room price {room_id}: {e}")
#             raise e
    
#     def get_room_statistics(self, db: Session) -> dict:
#         """
#         Lấy thống kê phòng
#         """
#         try:
#             total_rooms = db.query(Room).count()
#             available_rooms = db.query(Room).filter(Room.status == RoomStatus.AVAILABLE).count()
#             occupied_rooms = db.query(Room).filter(Room.status == RoomStatus.OCCUPIED).count()
#             maintenance_rooms = db.query(Room).filter(Room.status == RoomStatus.MAINTENANCE).count()
#             out_of_order_rooms = db.query(Room).filter(Room.status == RoomStatus.OUT_OF_ORDER).count()
            
#             # Thống kê theo loại phòng
#             rooms_by_type = {}
#             for room_type in RoomType:
#                 count = db.query(Room).filter(Room.room_type == room_type).count()
#                 rooms_by_type[room_type.value] = count
            
#             # Giá trung bình
#             avg_price = db.query(func.avg(Room.price_per_night)).scalar() or 0
            
#             # Tổng sức chứa
#             total_capacity = db.query(func.sum(Room.capacity)).scalar() or 0
            
#             return {
#                 "total_rooms": total_rooms,
#                 "available_rooms": available_rooms,
#                 "occupied_rooms": occupied_rooms,
#                 "maintenance_rooms": maintenance_rooms,
#                 "out_of_order_rooms": out_of_order_rooms,
#                 "rooms_by_type": rooms_by_type,
#                 "average_price": round(avg_price, 2),
#                 "total_capacity": total_capacity
#             }
            
#         except Exception as e:
#             logger.error(f"Error getting room statistics: {e}")
#             raise e
    
#     def check_room_availability(self, db: Session, room_id: int, check_in: datetime, check_out: datetime) -> bool:
#         """
#         Kiểm tra phòng có sẵn trong khoảng thời gian không
#         (Cần tích hợp với Booking Service)
#         """
#         try:
#             db_room = db.query(Room).filter(Room.id == room_id).first()
#             if not db_room:
#                 return False
            
#             # Kiểm tra trạng thái phòng
#             if db_room.status != RoomStatus.AVAILABLE or not db_room.is_active:
#                 return False
            
#             # TODO: Kiểm tra booking conflicts với Booking Service
#             # Hiện tại chỉ kiểm tra trạng thái phòng
            
#             return True
            
#         except Exception as e:
#             logger.error(f"Error checking room availability {room_id}: {e}")
#             return False

#     # ==================== PRICING METHODS ====================
    
#     def create_room_pricing(self, db: Session, pricing_data: dict) -> RoomPricing:
#         """
#         Tạo giá động cho phòng
#         """
#         try:
#             db_pricing = RoomPricing(**pricing_data)
#             db.add(db_pricing)
#             db.commit()
#             db.refresh(db_pricing)
            
#             logger.info(f"Created pricing for room {pricing_data['room_id']}")
#             return db_pricing
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error creating room pricing: {e}")
#             raise e
    
#     def get_room_pricing(self, db: Session, room_id: int, date: datetime) -> Optional[RoomPricing]:
#         """
#         Lấy giá phòng cho ngày cụ thể
#         """
#         return db.query(RoomPricing).filter(
#             and_(
#                 RoomPricing.room_id == room_id,
#                 RoomPricing.start_date <= date,
#                 RoomPricing.end_date >= date,
#                 RoomPricing.is_active == True
#             )
#         ).first()
    
#     def get_room_price_for_date(self, db: Session, room_id: int, date: datetime) -> float:
#         """
#         Lấy giá phòng cho ngày cụ thể (ưu tiên pricing động, fallback về giá cơ bản)
#         """
#         # Kiểm tra pricing động
#         dynamic_pricing = self.get_room_pricing(db, room_id, date)
#         if dynamic_pricing:
#             return dynamic_pricing.price_per_night
        
#         # Fallback về giá cơ bản của phòng
#         room = self.get_room(db, room_id)
#         return room.price_per_night if room else 0
    
#     # ==================== INVENTORY METHODS ====================
    
#     def create_room_inventory(self, db: Session, inventory_data: dict) -> RoomInventory:
#         """
#         Tạo tồn kho phòng cho ngày cụ thể
#         """
#         try:
#             db_inventory = RoomInventory(**inventory_data)
#             db.add(db_inventory)
#             db.commit()
#             db.refresh(db_inventory)
            
#             logger.info(f"Created inventory for room {inventory_data['room_id']} on {inventory_data['date']}")
#             return db_inventory
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error creating room inventory: {e}")
#             raise e
    
#     def get_room_inventory(self, db: Session, room_id: int, date: datetime) -> Optional[RoomInventory]:
#         """
#         Lấy tồn kho phòng cho ngày cụ thể
#         """
#         return db.query(RoomInventory).filter(
#             and_(
#                 RoomInventory.room_id == room_id,
#                 func.date(RoomInventory.date) == func.date(date)
#             )
#         ).first()
    
#     def update_room_inventory(self, db: Session, room_id: int, date: datetime, 
#                             available_rooms: int = None, booked_rooms: int = None, 
#                             blocked_rooms: int = None) -> Optional[RoomInventory]:
#         """
#         Cập nhật tồn kho phòng
#         """
#         try:
#             inventory = self.get_room_inventory(db, room_id, date)
#             if not inventory:
#                 # Tạo mới nếu chưa có
#                 room = self.get_room(db, room_id)
#                 if not room:
#                     return None
                
#                 inventory = RoomInventory(
#                     room_id=room_id,
#                     date=date,
#                     total_rooms=1,
#                     available_rooms=1,
#                     booked_rooms=0,
#                     blocked_rooms=0
#                 )
#                 db.add(inventory)
            
#             # Cập nhật các trường
#             if available_rooms is not None:
#                 inventory.available_rooms = available_rooms
#             if booked_rooms is not None:
#                 inventory.booked_rooms = booked_rooms
#             if blocked_rooms is not None:
#                 inventory.blocked_rooms = blocked_rooms
            
#             db.commit()
#             db.refresh(inventory)
            
#             logger.info(f"Updated inventory for room {room_id} on {date}")
#             return inventory
            
#         except Exception as e:
#             db.rollback()
#             logger.error(f"Error updating room inventory: {e}")
#             raise e
    
#     def check_room_availability_advanced(self, db: Session, room_id: int, 
#                                        check_in: datetime, check_out: datetime) -> dict:
#         """
#         Kiểm tra tính khả dụng phòng nâng cao với tồn kho
#         """
#         try:
#             room = self.get_room(db, room_id)
#             if not room or not room.is_active:
#                 return {"available": False, "reason": "Room not found or inactive"}
            
#             # Kiểm tra từng ngày trong khoảng thời gian
#             current_date = check_in.date()
#             end_date = check_out.date()
            
#             while current_date <= end_date:
#                 inventory = self.get_room_inventory(db, room_id, datetime.combine(current_date, datetime.min.time()))
                
#                 if inventory and inventory.available_rooms <= 0:
#                     return {
#                         "available": False, 
#                         "reason": f"No rooms available on {current_date}",
#                         "date": current_date
#                     }
                
#                 current_date = datetime.combine(current_date, datetime.min.time()) + timedelta(days=1)
#                 current_date = current_date.date()
            
#             return {"available": True, "reason": "Room is available"}
            
#         except Exception as e:
#             logger.error(f"Error checking room availability: {e}")
#             return {"available": False, "reason": "Error checking availability"}
    
#     def get_room_analytics(self, db: Session, room_id: int, start_date: datetime, end_date: datetime) -> dict:
#         """
#         Lấy phân tích phòng trong khoảng thời gian
#         """
#         try:
#             room = self.get_room(db, room_id)
#             if not room:
#                 return {}
            
#             # TODO: Tích hợp với Booking Service để lấy dữ liệu booking
#             # Hiện tại chỉ trả về thông tin cơ bản
            
#             return {
#                 "room_id": room_id,
#                 "room_number": room.room_number,
#                 "room_type": room.room_type.value,
#                 "total_bookings": 0,  # Sẽ được cập nhật khi có Booking Service
#                 "total_revenue": 0,   # Sẽ được cập nhật khi có Booking Service
#                 "average_occupancy": 0,  # Sẽ được cập nhật khi có Booking Service
#                 "average_price": room.price_per_night,
#                 "most_popular_month": "N/A",
#                 "least_popular_month": "N/A"
#             }
            
#         except Exception as e:
#             logger.error(f"Error getting room analytics: {e}")
#             return {}

# # Tạo instance của RoomCRUD
# room_crud = RoomCRUD()

from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from typing import List, Optional
from models import Room, RoomType, RoomStatus, RoomPricing, RoomInventory, PricingType
from schemas import RoomCreate, RoomUpdate, RoomSearch
from datetime import datetime, timedelta
import logging
import json

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RoomCRUD:
    """
    Class chứa các thao tác CRUD cho Room
    """
    
    def create_room(self, db: Session, room: RoomCreate) -> Room:
        """
        Tạo Room mới
        """
        try:
            # Kiểm tra room_number đã tồn tại chưa
            if self.get_room_by_number(db, room.room_number):
                raise ValueError("Số phòng đã được sử dụng")
            
            # Tạo Room object
            db_room = Room(**room.dict())
            
            # Lưu vào database
            db.add(db_room)
            db.commit()
            db.refresh(db_room)
            
            logger.info(f"Created new room: {room.room_number}")
            return db_room
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating room: {e}")
            raise e
    
    def get_room(self, db: Session, room_id: int) -> Optional[Room]:
        """
        Lấy Room theo ID
        """
        return db.query(Room).filter(Room.id == room_id).first()
    
    def get_room_by_number(self, db: Session, room_number: str) -> Optional[Room]:
        """
        Lấy Room theo số phòng
        """
        return db.query(Room).filter(Room.room_number == room_number).first()
    
    def get_rooms(self, db: Session, skip: int = 0, limit: int = 100) -> List[Room]:
        """
        Lấy danh sách Room với phân trang
        """
        return db.query(Room).offset(skip).limit(limit).all()
    
    def get_available_rooms(self, db: Session) -> List[Room]:
        """
        Lấy danh sách Room có sẵn
        """
        return db.query(Room).filter(
            and_(
                Room.status == RoomStatus.AVAILABLE,
                Room.is_active == True
            )
        ).all()
    
    def get_rooms_by_type(self, db: Session, room_type: RoomType) -> List[Room]:
        """
        Lấy danh sách Room theo loại
        """
        return db.query(Room).filter(Room.room_type == room_type).all()
    
    def get_rooms_by_floor(self, db: Session, floor_number: int) -> List[Room]:
        """
        Lấy danh sách Room theo tầng
        """
        return db.query(Room).filter(Room.floor_number == floor_number).all()
    
    def get_rooms_by_status(self, db: Session, status: RoomStatus) -> List[Room]:
        """
        Lấy danh sách Room theo trạng thái
        """
        return db.query(Room).filter(Room.status == status).all()
    
    def search_rooms(self, db: Session, search_params: RoomSearch) -> List[Room]:
        """
        Tìm kiếm Room theo nhiều tiêu chí
        """
        query = db.query(Room)
        
        # Tìm kiếm theo từ khóa
        if search_params.query:
            query = query.filter(
                or_(
                    Room.name.contains(search_params.query),
                    Room.room_number.contains(search_params.query),
                    Room.description.contains(search_params.query)
                )
            )
        
        # Lọc theo loại phòng
        if search_params.room_type:
            query = query.filter(Room.room_type == search_params.room_type)
        
        # Lọc theo giá
        if search_params.min_price:
            query = query.filter(Room.price_per_night >= search_params.min_price)
        if search_params.max_price:
            query = query.filter(Room.price_per_night <= search_params.max_price)
        
        # Lọc theo sức chứa
        if search_params.capacity:
            query = query.filter(Room.capacity >= search_params.capacity)
        
        # Lọc theo tầng
        if search_params.floor_number:
            query = query.filter(Room.floor_number == search_params.floor_number)
        
        # Lọc theo hút thuốc
        if search_params.smoking_allowed is not None:
            query = query.filter(Room.smoking_allowed == search_params.smoking_allowed)
        
        # Lọc theo thú cưng
        if search_params.pet_friendly is not None:
            query = query.filter(Room.pet_friendly == search_params.pet_friendly)
        
        # Lọc theo trạng thái có sẵn
        if search_params.available_only:
            query = query.filter(
                and_(
                    Room.status == RoomStatus.AVAILABLE,
                    Room.is_active == True
                )
            )
        
        # Phân trang
        return query.offset(search_params.skip).limit(search_params.limit).all()
    
    def update_room(self, db: Session, room_id: int, room_update: RoomUpdate) -> Optional[Room]:
        """
        Cập nhật thông tin Room
        """
        try:
            db_room = db.query(Room).filter(Room.id == room_id).first()
            if not db_room:
                return None
            
            # Cập nhật các trường được cung cấp
            update_data = room_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_room, field, value)
            
            db.commit()
            db.refresh(db_room)
            
            logger.info(f"Updated room: {db_room.room_number}")
            return db_room
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating room {room_id}: {e}")
            raise e
    
    def delete_room(self, db: Session, room_id: int) -> bool:
        """
        Xóa Room
        """
        try:
            db_room = db.query(Room).filter(Room.id == room_id).first()
            if not db_room:
                return False
            
            db.delete(db_room)
            db.commit()
            
            logger.info(f"Deleted room: {db_room.room_number}")
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting room {room_id}: {e}")
            raise e
    
    def update_room_status(self, db: Session, room_id: int, status: RoomStatus, reason: str = None) -> Optional[Room]:
        """
        Cập nhật trạng thái phòng
        """
        try:
            db_room = db.query(Room).filter(Room.id == room_id).first()
            if not db_room:
                return None
            
            db_room.status = status
            db.commit()
            db.refresh(db_room)
            
            logger.info(f"Updated room {db_room.room_number} status to {status}")
            return db_room
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating room status {room_id}: {e}")
            raise e
    
    def update_room_price(self, db: Session, room_id: int, price_per_night: float = None, price_per_hour: float = None) -> Optional[Room]:
        """
        Cập nhật giá phòng
        """
        try:
            db_room = db.query(Room).filter(Room.id == room_id).first()
            if not db_room:
                return None
            
            if price_per_night is not None:
                db_room.price_per_night = price_per_night
            if price_per_hour is not None:
                db_room.price_per_hour = price_per_hour
            
            db.commit()
            db.refresh(db_room)
            
            logger.info(f"Updated room {db_room.room_number} price")
            return db_room
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating room price {room_id}: {e}")
            raise e
    
    def get_room_statistics(self, db: Session) -> dict:
        """
        Lấy thống kê phòng
        """
        try:
            total_rooms = db.query(Room).count()
            available_rooms = db.query(Room).filter(Room.status == RoomStatus.AVAILABLE).count()
            occupied_rooms = db.query(Room).filter(Room.status == RoomStatus.OCCUPIED).count()
            maintenance_rooms = db.query(Room).filter(Room.status == RoomStatus.MAINTENANCE).count()
            out_of_order_rooms = db.query(Room).filter(Room.status == RoomStatus.OUT_OF_ORDER).count()
            
            # Thống kê theo loại phòng
            rooms_by_type = {}
            for room_type in RoomType:
                count = db.query(Room).filter(Room.room_type == room_type).count()
                rooms_by_type[room_type.value] = count
            
            # Giá trung bình
            avg_price = db.query(func.avg(Room.price_per_night)).scalar() or 0
            
            # Tổng sức chứa
            total_capacity = db.query(func.sum(Room.capacity)).scalar() or 0
            
            return {
                "total_rooms": total_rooms,
                "available_rooms": available_rooms,
                "occupied_rooms": occupied_rooms,
                "maintenance_rooms": maintenance_rooms,
                "out_of_order_rooms": out_of_order_rooms,
                "rooms_by_type": rooms_by_type,
                "average_price": round(avg_price, 2),
                "total_capacity": total_capacity
            }
            
        except Exception as e:
            logger.error(f"Error getting room statistics: {e}")
            raise e
    
    def check_room_availability(self, db: Session, room_id: int, check_in: datetime, check_out: datetime) -> bool:
        """
        Kiểm tra phòng có sẵn trong khoảng thời gian không
        (Cần tích hợp với Booking Service)
        """
        try:
            db_room = db.query(Room).filter(Room.id == room_id).first()
            if not db_room:
                return False
            
            # Kiểm tra trạng thái phòng
            if db_room.status != RoomStatus.AVAILABLE or not db_room.is_active:
                return False
            
            # TODO: Kiểm tra booking conflicts với Booking Service
            # Hiện tại chỉ kiểm tra trạng thái phòng
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking room availability {room_id}: {e}")
            return False

    # ==================== PRICING METHODS ====================
    
    def create_room_pricing(self, db: Session, pricing_data: dict) -> RoomPricing:
        """
        Tạo giá động cho phòng
        """
        try:
            db_pricing = RoomPricing(**pricing_data)
            db.add(db_pricing)
            db.commit()
            db.refresh(db_pricing)
            
            logger.info(f"Created pricing for room {pricing_data['room_id']}")
            return db_pricing
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating room pricing: {e}")
            raise e
    
    def get_room_pricing(self, db: Session, room_id: int, date: datetime) -> Optional[RoomPricing]:
        """
        Lấy giá phòng cho ngày cụ thể
        """
        return db.query(RoomPricing).filter(
            and_(
                RoomPricing.room_id == room_id,
                RoomPricing.start_date <= date,
                RoomPricing.end_date >= date,
                RoomPricing.is_active == True
            )
        ).first()
    
    def get_room_price_for_date(self, db: Session, room_id: int, date: datetime) -> float:
        """
        Lấy giá phòng cho ngày cụ thể (ưu tiên pricing động, fallback về giá cơ bản)
        """
        # Kiểm tra pricing động
        dynamic_pricing = self.get_room_pricing(db, room_id, date)
        if dynamic_pricing:
            return dynamic_pricing.price_per_night
        
        # Fallback về giá cơ bản của phòng
        room = self.get_room(db, room_id)
        return room.price_per_night if room else 0
    
    # ==================== INVENTORY METHODS ====================
    
    def create_room_inventory(self, db: Session, inventory_data: dict) -> RoomInventory:
        """
        Tạo tồn kho phòng cho ngày cụ thể
        """
        try:
            db_inventory = RoomInventory(**inventory_data)
            db.add(db_inventory)
            db.commit()
            db.refresh(db_inventory)
            
            logger.info(f"Created inventory for room {inventory_data['room_id']} on {inventory_data['date']}")
            return db_inventory
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating room inventory: {e}")
            raise e
    
    def get_room_inventory(self, db: Session, room_id: int, date: datetime) -> Optional[RoomInventory]:
        """
        Lấy tồn kho phòng cho ngày cụ thể
        """
        return db.query(RoomInventory).filter(
            and_(
                RoomInventory.room_id == room_id,
                func.date(RoomInventory.date) == func.date(date)
            )
        ).first()
    
    def update_room_inventory(self, db: Session, room_id: int, date: datetime, 
                            available_rooms: int = None, booked_rooms: int = None, 
                            blocked_rooms: int = None) -> Optional[RoomInventory]:
        """
        Cập nhật tồn kho phòng
        """
        try:
            inventory = self.get_room_inventory(db, room_id, date)
            if not inventory:
                # Tạo mới nếu chưa có
                room = self.get_room(db, room_id)
                if not room:
                    return None
                
                inventory = RoomInventory(
                    room_id=room_id,
                    date=date,
                    total_rooms=1,
                    available_rooms=1,
                    booked_rooms=0,
                    blocked_rooms=0
                )
                db.add(inventory)
            
            # Cập nhật các trường
            if available_rooms is not None:
                inventory.available_rooms = available_rooms
            if booked_rooms is not None:
                inventory.booked_rooms = booked_rooms
            if blocked_rooms is not None:
                inventory.blocked_rooms = blocked_rooms
            
            db.commit()
            db.refresh(inventory)
            
            logger.info(f"Updated inventory for room {room_id} on {date}")
            return inventory
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating room inventory: {e}")
            raise e
    
    def check_room_availability_advanced(self, db: Session, room_id: int, 
                                       check_in: datetime, check_out: datetime) -> dict:
        """
        Kiểm tra tính khả dụng phòng nâng cao với tồn kho
        """
        try:
            room = self.get_room(db, room_id)
            if not room or not room.is_active:
                return {"available": False, "reason": "Room not found or inactive"}
            
            # Kiểm tra từng ngày trong khoảng thời gian
            current_date = check_in.date()
            end_date = check_out.date()
            
            while current_date <= end_date:
                inventory = self.get_room_inventory(db, room_id, datetime.combine(current_date, datetime.min.time()))
                
                if inventory and inventory.available_rooms <= 0:
                    return {
                        "available": False, 
                        "reason": f"No rooms available on {current_date}",
                        "date": current_date
                    }
                
                current_date = datetime.combine(current_date, datetime.min.time()) + timedelta(days=1)
                current_date = current_date.date()
            
            return {"available": True, "reason": "Room is available"}
            
        except Exception as e:
            logger.error(f"Error checking room availability: {e}")
            return {"available": False, "reason": "Error checking availability"}
    
    def get_room_analytics(self, db: Session, room_id: int, start_date: datetime, end_date: datetime) -> dict:
        """
        Lấy phân tích phòng trong khoảng thời gian
        """
        try:
            room = self.get_room(db, room_id)
            if not room:
                return {}
            
            # TODO: Tích hợp với Booking Service để lấy dữ liệu booking
            # Hiện tại chỉ trả về thông tin cơ bản
            
            return {
                "room_id": room_id,
                "room_number": room.room_number,
                "room_type": room.room_type.value,
                "total_bookings": 0,  # Sẽ được cập nhật khi có Booking Service
                "total_revenue": 0,   # Sẽ được cập nhật khi có Booking Service
                "average_occupancy": 0,  # Sẽ được cập nhật khi có Booking Service
                "average_price": room.price_per_night,
                "most_popular_month": "N/A",
                "least_popular_month": "N/A"
            }
            
        except Exception as e:
            logger.error(f"Error getting room analytics: {e}")
            return {}

# Tạo instance của RoomCRUD
room_crud = RoomCRUD()