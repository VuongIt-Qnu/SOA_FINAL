# from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, Enum
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.sql import func
# from datetime import datetime
# import enum

# # Tạo base class cho tất cả models
# Base = declarative_base()

# class RoomType(str, enum.Enum):
#     """
#     Enum cho các loại phòng
#     """
#     SINGLE = "single"          # Phòng đơn
#     DOUBLE = "double"          # Phòng đôi
#     TWIN = "twin"              # Phòng 2 giường đơn
#     SUITE = "suite"            # Phòng suite
#     DELUXE = "deluxe"          # Phòng deluxe
#     PRESIDENTIAL = "presidential"  # Phòng tổng thống

# class RoomStatus(str, enum.Enum):
#     """
#     Enum cho trạng thái phòng
#     """
#     AVAILABLE = "available"    # Có sẵn
#     OCCUPIED = "occupied"      # Đang sử dụng
#     MAINTENANCE = "maintenance" # Đang bảo trì
#     OUT_OF_ORDER = "out_of_order" # Hỏng

# class PricingType(str, enum.Enum):
#     """
#     Enum cho loại giá
#     """
#     BASE = "base"              # Giá cơ bản
#     SEASONAL = "seasonal"      # Giá theo mùa
#     WEEKEND = "weekend"        # Giá cuối tuần
#     HOLIDAY = "holiday"        # Giá ngày lễ
#     PROMOTION = "promotion"    # Giá khuyến mãi

# class Room(Base):
#     """
#     Model Room - Bảng phòng trong hệ thống khách sạn
#     """
#     __tablename__ = "rooms"  # Tên bảng trong database
    
#     # Các trường chính
#     id = Column(Integer, primary_key=True, index=True)  # Khóa chính, tự động tăng
#     name = Column(String(100), nullable=False, index=True)  # Tên phòng
#     room_number = Column(String(10), nullable=False, unique=True, index=True)  # Số phòng (duy nhất)
#     description = Column(Text, nullable=True)  # Mô tả phòng
    
#     # Thông tin phòng
#     room_type = Column(Enum(RoomType), nullable=False, default=RoomType.SINGLE)  # Loại phòng
#     floor_number = Column(Integer, nullable=True)  # Tầng
#     capacity = Column(Integer, nullable=False, default=1)  # Sức chứa (số người)
#     bed_type = Column(String(50), nullable=True)  # Loại giường (single, double, king, etc.)
    
#     # Giá cả
#     price_per_night = Column(Float, nullable=False)  # Giá mỗi đêm
#     price_per_hour = Column(Float, nullable=True)  # Giá mỗi giờ (nếu có)
    
#     # Tiện ích
#     amenities = Column(Text, nullable=True)  # Tiện ích (JSON string)
#     size_sqm = Column(Float, nullable=True)  # Diện tích (m²)
    
#     # Trạng thái
#     status = Column(Enum(RoomStatus), nullable=False, default=RoomStatus.AVAILABLE)  # Trạng thái phòng
#     is_active = Column(Boolean, default=True, nullable=False)  # Phòng có hoạt động không
    
#     # Thông tin bổ sung
#     view_type = Column(String(50), nullable=True)  # Loại view (city, ocean, garden, etc.)
#     smoking_allowed = Column(Boolean, default=False, nullable=False)  # Cho phép hút thuốc
#     pet_friendly = Column(Boolean, default=False, nullable=False)  # Thân thiện với thú cưng
    
#     # Hình ảnh và media
#     main_image_url = Column(String(500), nullable=True)  # URL hình ảnh chính
#     image_urls = Column(Text, nullable=True)  # JSON string chứa danh sách URL hình ảnh
#     virtual_tour_url = Column(String(500), nullable=True)  # URL tour ảo
    
#     # Thông tin bổ sung cho khách sạn
#     check_in_time = Column(String(10), default="14:00", nullable=False)  # Giờ check-in
#     check_out_time = Column(String(10), default="12:00", nullable=False)  # Giờ check-out
#     max_occupancy = Column(Integer, nullable=True)  # Số người tối đa (có thể khác capacity)
#     extra_bed_available = Column(Boolean, default=False, nullable=False)  # Có giường phụ
#     extra_bed_price = Column(Float, nullable=True)  # Giá giường phụ
    
#     # Timestamps
#     created_at = Column(DateTime(timezone=True), server_default=func.now())  # Thời gian tạo
#     updated_at = Column(DateTime(timezone=True), onupdate=func.now())  # Thời gian cập nhật
    
#     def __repr__(self):
#         """
#         Hàm hiển thị thông tin Room khi in ra console
#         """
#         return f"<Room(id={self.id}, name='{self.name}', room_number='{self.room_number}', type='{self.room_type}')>"
    
#     def to_dict(self):
#         """
#         Chuyển đổi Room object thành dictionary
#         """
#         return {
#             "id": self.id,
#             "name": self.name,
#             "room_number": self.room_number,
#             "description": self.description,
#             "room_type": self.room_type.value if self.room_type else None,
#             "floor_number": self.floor_number,
#             "capacity": self.capacity,
#             "bed_type": self.bed_type,
#             "price_per_night": self.price_per_night,
#             "price_per_hour": self.price_per_hour,
#             "amenities": self.amenities,
#             "size_sqm": self.size_sqm,
#             "status": self.status.value if self.status else None,
#             "is_active": self.is_active,
#             "view_type": self.view_type,
#             "smoking_allowed": self.smoking_allowed,
#             "pet_friendly": self.pet_friendly,
#             "created_at": self.created_at.isoformat() if self.created_at else None,
#             "updated_at": self.updated_at.isoformat() if self.updated_at else None
#         }
    
#     @property
#     def is_available(self) -> bool:
#         """
#         Kiểm tra phòng có sẵn không
#         """
#         return self.status == RoomStatus.AVAILABLE and self.is_active
    
#     @property
#     def formatted_price(self) -> str:
#         """
#         Định dạng giá tiền
#         """
#         return f"{self.price_per_night:,.0f} VND/đêm"
    
#     @property
#     def image_list(self) -> list:
#         """
#         Lấy danh sách hình ảnh dưới dạng list
#         """
#         if self.image_urls:
#             try:
#                 import json
#                 return json.loads(self.image_urls)
#             except:
#                 return []
#         return []

# class RoomPricing(Base):
#     """
#     Model RoomPricing - Bảng giá động cho phòng
#     """
#     __tablename__ = "room_pricing"
    
#     id = Column(Integer, primary_key=True, index=True)
#     room_id = Column(Integer, nullable=False, index=True)  # Foreign key to Room
    
#     # Thông tin giá
#     pricing_type = Column(Enum(PricingType), nullable=False, default=PricingType.BASE)
#     price_per_night = Column(Float, nullable=False)
#     price_per_hour = Column(Float, nullable=True)
    
#     # Thời gian áp dụng
#     start_date = Column(DateTime, nullable=False)
#     end_date = Column(DateTime, nullable=False)
    
#     # Điều kiện áp dụng
#     min_nights = Column(Integer, default=1, nullable=False)  # Số đêm tối thiểu
#     max_nights = Column(Integer, nullable=True)  # Số đêm tối đa
#     advance_booking_days = Column(Integer, default=0, nullable=False)  # Phải đặt trước bao nhiêu ngày
    
#     # Mô tả
#     description = Column(Text, nullable=True)
#     is_active = Column(Boolean, default=True, nullable=False)
    
#     # Timestamps
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
#     updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
#     def __repr__(self):
#         return f"<RoomPricing(id={self.id}, room_id={self.room_id}, type='{self.pricing_type}', price={self.price_per_night})>"

# class RoomInventory(Base):
#     """
#     Model RoomInventory - Quản lý tồn kho phòng theo ngày
#     """
#     __tablename__ = "room_inventory"
    
#     id = Column(Integer, primary_key=True, index=True)
#     room_id = Column(Integer, nullable=False, index=True)
#     date = Column(DateTime, nullable=False, index=True)
    
#     # Tồn kho
#     total_rooms = Column(Integer, nullable=False, default=1)  # Tổng số phòng
#     available_rooms = Column(Integer, nullable=False, default=1)  # Số phòng có sẵn
#     booked_rooms = Column(Integer, nullable=False, default=0)  # Số phòng đã đặt
#     blocked_rooms = Column(Integer, nullable=False, default=0)  # Số phòng bị chặn
    
#     # Giá cho ngày này
#     price_per_night = Column(Float, nullable=True)  # Giá đặc biệt cho ngày này
    
#     # Timestamps
#     created_at = Column(DateTime(timezone=True), server_default=func.now())
#     updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
#     def __repr__(self):
#         return f"<RoomInventory(room_id={self.room_id}, date={self.date}, available={self.available_rooms})>"
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime
import enum

# Tạo base class cho tất cả models
Base = declarative_base()

class RoomType(str, enum.Enum):
    """
    Enum cho các loại phòng
    """
    SINGLE = "single"          # Phòng đơn
    DOUBLE = "double"          # Phòng đôi
    TWIN = "twin"              # Phòng 2 giường đơn
    SUITE = "suite"            # Phòng suite
    DELUXE = "deluxe"          # Phòng deluxe
    PRESIDENTIAL = "presidential"  # Phòng tổng thống

class RoomStatus(str, enum.Enum):
    """
    Enum cho trạng thái phòng
    """
    AVAILABLE = "available"    # Có sẵn
    OCCUPIED = "occupied"      # Đang sử dụng
    MAINTENANCE = "maintenance" # Đang bảo trì
    OUT_OF_ORDER = "out_of_order" # Hỏng

class PricingType(str, enum.Enum):
    """
    Enum cho loại giá
    """
    BASE = "base"              # Giá cơ bản
    SEASONAL = "seasonal"      # Giá theo mùa
    WEEKEND = "weekend"        # Giá cuối tuần
    HOLIDAY = "holiday"        # Giá ngày lễ
    PROMOTION = "promotion"    # Giá khuyến mãi

class Room(Base):
    """
    Model Room - Bảng phòng trong hệ thống khách sạn
    """
    __tablename__ = "rooms"  # Tên bảng trong database
    
    # Các trường chính
    id = Column(Integer, primary_key=True, index=True)  # Khóa chính, tự động tăng
    name = Column(String(100), nullable=False, index=True)  # Tên phòng
    room_number = Column(String(10), nullable=False, unique=True, index=True)  # Số phòng (duy nhất)
    description = Column(Text, nullable=True)  # Mô tả phòng
    
    # Thông tin phòng
    room_type = Column(Enum(RoomType), nullable=False, default=RoomType.SINGLE)  # Loại phòng
    floor_number = Column(Integer, nullable=True)  # Tầng
    capacity = Column(Integer, nullable=False, default=1)  # Sức chứa (số người)
    bed_type = Column(String(50), nullable=True)  # Loại giường (single, double, king, etc.)
    
    # Giá cả
    price_per_night = Column(Float, nullable=False)  # Giá mỗi đêm
    price_per_hour = Column(Float, nullable=True)  # Giá mỗi giờ (nếu có)
    
    # Tiện ích
    amenities = Column(Text, nullable=True)  # Tiện ích (JSON string)
    size_sqm = Column(Float, nullable=True)  # Diện tích (m²)
    
    # Trạng thái
    status = Column(Enum(RoomStatus), nullable=False, default=RoomStatus.AVAILABLE)  # Trạng thái phòng
    is_active = Column(Boolean, default=True, nullable=False)  # Phòng có hoạt động không
    
    # Thông tin bổ sung
    view_type = Column(String(50), nullable=True)  # Loại view (city, ocean, garden, etc.)
    smoking_allowed = Column(Boolean, default=False, nullable=False)  # Cho phép hút thuốc
    pet_friendly = Column(Boolean, default=False, nullable=False)  # Thân thiện với thú cưng
    
    # Hình ảnh và media
    main_image_url = Column(String(500), nullable=True)  # URL hình ảnh chính
    image_urls = Column(Text, nullable=True)  # JSON string chứa danh sách URL hình ảnh
    virtual_tour_url = Column(String(500), nullable=True)  # URL tour ảo
    
    # Thông tin bổ sung cho khách sạn
    check_in_time = Column(String(10), default="14:00", nullable=False)  # Giờ check-in
    check_out_time = Column(String(10), default="12:00", nullable=False)  # Giờ check-out
    max_occupancy = Column(Integer, nullable=True)  # Số người tối đa (có thể khác capacity)
    extra_bed_available = Column(Boolean, default=False, nullable=False)  # Có giường phụ
    extra_bed_price = Column(Float, nullable=True)  # Giá giường phụ
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # Thời gian tạo
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())  # Thời gian cập nhật
    
    def __repr__(self):
        """
        Hàm hiển thị thông tin Room khi in ra console
        """
        return f"<Room(id={self.id}, name='{self.name}', room_number='{self.room_number}', type='{self.room_type}')>"
    
    def to_dict(self):
        """
        Chuyển đổi Room object thành dictionary
        """
        return {
            "id": self.id,
            "name": self.name,
            "room_number": self.room_number,
            "description": self.description,
            "room_type": self.room_type.value if self.room_type else None,
            "floor_number": self.floor_number,
            "capacity": self.capacity,
            "bed_type": self.bed_type,
            "price_per_night": self.price_per_night,
            "price_per_hour": self.price_per_hour,
            "amenities": self.amenities,
            "size_sqm": self.size_sqm,
            "status": self.status.value if self.status else None,
            "is_active": self.is_active,
            "view_type": self.view_type,
            "smoking_allowed": self.smoking_allowed,
            "pet_friendly": self.pet_friendly,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
    
    @property
    def is_available(self) -> bool:
        """
        Kiểm tra phòng có sẵn không
        """
        return self.status == RoomStatus.AVAILABLE and self.is_active
    
    @property
    def formatted_price(self) -> str:
        """
        Định dạng giá tiền
        """
        return f"{self.price_per_night:,.0f} VND/đêm"
    
    @property
    def image_list(self) -> list:
        """
        Lấy danh sách hình ảnh dưới dạng list
        """
        if self.image_urls:
            try:
                import json
                return json.loads(self.image_urls)
            except:
                return []
        return []

class RoomPricing(Base):
    """
    Model RoomPricing - Bảng giá động cho phòng
    """
    __tablename__ = "room_pricing"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, nullable=False, index=True)  # Foreign key to Room
    
    # Thông tin giá
    pricing_type = Column(Enum(PricingType), nullable=False, default=PricingType.BASE)
    price_per_night = Column(Float, nullable=False)
    price_per_hour = Column(Float, nullable=True)
    
    # Thời gian áp dụng
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    
    # Điều kiện áp dụng
    min_nights = Column(Integer, default=1, nullable=False)  # Số đêm tối thiểu
    max_nights = Column(Integer, nullable=True)  # Số đêm tối đa
    advance_booking_days = Column(Integer, default=0, nullable=False)  # Phải đặt trước bao nhiêu ngày
    
    # Mô tả
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<RoomPricing(id={self.id}, room_id={self.room_id}, type='{self.pricing_type}', price={self.price_per_night})>"

class RoomInventory(Base):
    """
    Model RoomInventory - Quản lý tồn kho phòng theo ngày
    """
    __tablename__ = "room_inventory"
    
    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, nullable=False, index=True)
    date = Column(DateTime, nullable=False, index=True)
    
    # Tồn kho
    total_rooms = Column(Integer, nullable=False, default=1)  # Tổng số phòng
    available_rooms = Column(Integer, nullable=False, default=1)  # Số phòng có sẵn
    booked_rooms = Column(Integer, nullable=False, default=0)  # Số phòng đã đặt
    blocked_rooms = Column(Integer, nullable=False, default=0)  # Số phòng bị chặn
    
    # Giá cho ngày này
    price_per_night = Column(Float, nullable=True)  # Giá đặc biệt cho ngày này
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    def __repr__(self):
        return f"<RoomInventory(room_id={self.room_id}, date={self.date}, available={self.available_rooms})>"