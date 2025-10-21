# from pydantic import BaseModel, Field, validator
# from typing import Optional, List
# from datetime import datetime
# from models import RoomType, RoomStatus, PricingType

# class RoomBase(BaseModel):
#     """
#     Schema cơ bản cho Room - chứa các trường chung
#     """
#     name: str = Field(..., min_length=1, max_length=100, description="Tên phòng")
#     room_number: str = Field(..., min_length=1, max_length=10, description="Số phòng")
#     description: Optional[str] = Field(None, description="Mô tả phòng")
#     room_type: RoomType = Field(..., description="Loại phòng")
#     floor_number: Optional[int] = Field(None, ge=0, description="Tầng")
#     capacity: int = Field(1, ge=1, le=10, description="Sức chứa (số người)")
#     bed_type: Optional[str] = Field(None, max_length=50, description="Loại giường")
#     price_per_night: float = Field(..., gt=0, description="Giá mỗi đêm")
#     price_per_hour: Optional[float] = Field(None, gt=0, description="Giá mỗi giờ")
#     amenities: Optional[str] = Field(None, description="Tiện ích")
#     size_sqm: Optional[float] = Field(None, gt=0, description="Diện tích (m²)")
#     view_type: Optional[str] = Field(None, max_length=50, description="Loại view")
#     smoking_allowed: bool = Field(False, description="Cho phép hút thuốc")
#     pet_friendly: bool = Field(False, description="Thân thiện với thú cưng")
    
#     # Hình ảnh và media
#     main_image_url: Optional[str] = Field(None, max_length=500, description="URL hình ảnh chính")
#     image_urls: Optional[str] = Field(None, description="JSON string chứa danh sách URL hình ảnh")
#     virtual_tour_url: Optional[str] = Field(None, max_length=500, description="URL tour ảo")
    
#     # Thông tin bổ sung
#     check_in_time: str = Field("14:00", max_length=10, description="Giờ check-in")
#     check_out_time: str = Field("12:00", max_length=10, description="Giờ check-out")
#     max_occupancy: Optional[int] = Field(None, ge=1, description="Số người tối đa")
#     extra_bed_available: bool = Field(False, description="Có giường phụ")
#     extra_bed_price: Optional[float] = Field(None, gt=0, description="Giá giường phụ")

# class RoomCreate(RoomBase):
#     """
#     Schema để tạo Room mới
#     """
#     pass

# class RoomUpdate(BaseModel):
#     """
#     Schema để cập nhật Room
#     """
#     name: Optional[str] = Field(None, min_length=1, max_length=100)
#     room_number: Optional[str] = Field(None, min_length=1, max_length=10)
#     description: Optional[str] = None
#     room_type: Optional[RoomType] = None
#     floor_number: Optional[int] = Field(None, ge=0)
#     capacity: Optional[int] = Field(None, ge=1, le=10)
#     bed_type: Optional[str] = Field(None, max_length=50)
#     price_per_night: Optional[float] = Field(None, gt=0)
#     price_per_hour: Optional[float] = Field(None, gt=0)
#     amenities: Optional[str] = None
#     size_sqm: Optional[float] = Field(None, gt=0)
#     status: Optional[RoomStatus] = None
#     is_active: Optional[bool] = None
#     view_type: Optional[str] = Field(None, max_length=50)
#     smoking_allowed: Optional[bool] = None
#     pet_friendly: Optional[bool] = None
    
#     # Hình ảnh và media
#     main_image_url: Optional[str] = Field(None, max_length=500)
#     image_urls: Optional[str] = None
#     virtual_tour_url: Optional[str] = Field(None, max_length=500)
    
#     # Thông tin bổ sung
#     check_in_time: Optional[str] = Field(None, max_length=10)
#     check_out_time: Optional[str] = Field(None, max_length=10)
#     max_occupancy: Optional[int] = Field(None, ge=1)
#     extra_bed_available: Optional[bool] = None
#     extra_bed_price: Optional[float] = Field(None, gt=0)

# class RoomResponse(RoomBase):
#     """
#     Schema để trả về thông tin Room
#     """
#     id: int
#     status: RoomStatus
#     is_active: bool
#     created_at: datetime
#     updated_at: Optional[datetime] = None
#     formatted_price: str
#     image_list: List[str]
    
#     class Config:
#         from_attributes = True  # Cho phép tạo từ SQLAlchemy model

# class RoomListResponse(BaseModel):
#     """
#     Schema để trả về danh sách Room với phân trang
#     """
#     rooms: List[RoomResponse]
#     total: int
#     skip: int
#     limit: int

# class RoomSearch(BaseModel):
#     """
#     Schema để tìm kiếm Room
#     """
#     query: Optional[str] = Field(None, description="Từ khóa tìm kiếm")
#     room_type: Optional[RoomType] = Field(None, description="Loại phòng")
#     min_price: Optional[float] = Field(None, ge=0, description="Giá tối thiểu")
#     max_price: Optional[float] = Field(None, ge=0, description="Giá tối đa")
#     capacity: Optional[int] = Field(None, ge=1, description="Sức chứa tối thiểu")
#     floor_number: Optional[int] = Field(None, ge=0, description="Tầng")
#     smoking_allowed: Optional[bool] = Field(None, description="Cho phép hút thuốc")
#     pet_friendly: Optional[bool] = Field(None, description="Thân thiện với thú cưng")
#     available_only: bool = Field(True, description="Chỉ lấy phòng có sẵn")
#     skip: int = Field(0, ge=0, description="Số bản ghi bỏ qua")
#     limit: int = Field(10, ge=1, le=100, description="Số bản ghi trả về")
    
#     @validator('max_price')
#     def validate_price_range(cls, v, values):
#         if v and 'min_price' in values and values['min_price'] and v < values['min_price']:
#             raise ValueError('Giá tối đa phải lớn hơn giá tối thiểu')
#         return v

# class RoomAvailability(BaseModel):
#     """
#     Schema để kiểm tra tính khả dụng của phòng
#     """
#     room_id: int = Field(..., description="ID phòng")
#     check_in_date: datetime = Field(..., description="Ngày check-in")
#     check_out_date: datetime = Field(..., description="Ngày check-out")
    
#     @validator('check_out_date')
#     def validate_dates(cls, v, values):
#         if 'check_in_date' in values and v <= values['check_in_date']:
#             raise ValueError('Ngày check-out phải sau ngày check-in')
#         return v

# class RoomStatusUpdate(BaseModel):
#     """
#     Schema để cập nhật trạng thái phòng
#     """
#     status: RoomStatus = Field(..., description="Trạng thái mới")
#     reason: Optional[str] = Field(None, description="Lý do thay đổi trạng thái")

# class RoomStatistics(BaseModel):
#     """
#     Schema để trả về thống kê phòng
#     """
#     total_rooms: int
#     available_rooms: int
#     occupied_rooms: int
#     maintenance_rooms: int
#     out_of_order_rooms: int
#     rooms_by_type: dict
#     average_price: float
#     total_capacity: int

# class RoomPriceUpdate(BaseModel):
#     """
#     Schema để cập nhật giá phòng
#     """
#     price_per_night: Optional[float] = Field(None, gt=0, description="Giá mỗi đêm mới")
#     price_per_hour: Optional[float] = Field(None, gt=0, description="Giá mỗi giờ mới")
#     reason: Optional[str] = Field(None, description="Lý do thay đổi giá")

# class RoomAmenitiesUpdate(BaseModel):
#     """
#     Schema để cập nhật tiện ích phòng
#     """
#     amenities: str = Field(..., description="Danh sách tiện ích mới")
    
#     @validator('amenities')
#     def validate_amenities(cls, v):
#         if not v or len(v.strip()) == 0:
#             raise ValueError('Tiện ích không được để trống')
#         return v

# # ==================== ROOM PRICING SCHEMAS ====================

# class RoomPricingBase(BaseModel):
#     """Schema cơ bản cho Room Pricing"""
#     room_id: int = Field(..., description="ID phòng")
#     pricing_type: PricingType = Field(..., description="Loại giá")
#     price_per_night: float = Field(..., gt=0, description="Giá mỗi đêm")
#     price_per_hour: Optional[float] = Field(None, gt=0, description="Giá mỗi giờ")
#     start_date: datetime = Field(..., description="Ngày bắt đầu áp dụng")
#     end_date: datetime = Field(..., description="Ngày kết thúc áp dụng")
#     min_nights: int = Field(1, ge=1, description="Số đêm tối thiểu")
#     max_nights: Optional[int] = Field(None, ge=1, description="Số đêm tối đa")
#     advance_booking_days: int = Field(0, ge=0, description="Phải đặt trước bao nhiêu ngày")
#     description: Optional[str] = Field(None, description="Mô tả")

# class RoomPricingCreate(RoomPricingBase):
#     """Schema để tạo Room Pricing mới"""
#     pass

# class RoomPricingResponse(RoomPricingBase):
#     """Schema để trả về thông tin Room Pricing"""
#     id: int
#     is_active: bool
#     created_at: datetime
#     updated_at: Optional[datetime] = None
    
#     class Config:
#         from_attributes = True

# # ==================== ROOM INVENTORY SCHEMAS ====================

# class RoomInventoryBase(BaseModel):
#     """Schema cơ bản cho Room Inventory"""
#     room_id: int = Field(..., description="ID phòng")
#     date: datetime = Field(..., description="Ngày")
#     total_rooms: int = Field(1, ge=1, description="Tổng số phòng")
#     available_rooms: int = Field(1, ge=0, description="Số phòng có sẵn")
#     booked_rooms: int = Field(0, ge=0, description="Số phòng đã đặt")
#     blocked_rooms: int = Field(0, ge=0, description="Số phòng bị chặn")
#     price_per_night: Optional[float] = Field(None, gt=0, description="Giá đặc biệt cho ngày này")

# class RoomInventoryCreate(RoomInventoryBase):
#     """Schema để tạo Room Inventory mới"""
#     pass

# class RoomInventoryResponse(RoomInventoryBase):
#     """Schema để trả về thông tin Room Inventory"""
#     id: int
#     created_at: datetime
#     updated_at: Optional[datetime] = None
    
#     class Config:
#         from_attributes = True

# # ==================== ADVANCED SEARCH SCHEMAS ====================

# class AdvancedRoomSearch(BaseModel):
#     """Schema tìm kiếm phòng nâng cao"""
#     check_in_date: datetime = Field(..., description="Ngày check-in")
#     check_out_date: datetime = Field(..., description="Ngày check-out")
#     adults: int = Field(1, ge=1, description="Số người lớn")
#     children: int = Field(0, ge=0, description="Số trẻ em")
#     room_type: Optional[RoomType] = Field(None, description="Loại phòng")
#     min_price: Optional[float] = Field(None, ge=0, description="Giá tối thiểu")
#     max_price: Optional[float] = Field(None, ge=0, description="Giá tối đa")
#     amenities: Optional[List[str]] = Field(None, description="Danh sách tiện ích")
#     smoking_allowed: Optional[bool] = Field(None, description="Cho phép hút thuốc")
#     pet_friendly: Optional[bool] = Field(None, description="Thân thiện với thú cưng")
#     view_type: Optional[str] = Field(None, description="Loại view")
#     floor_number: Optional[int] = Field(None, ge=0, description="Tầng")
    
#     @validator('check_out_date')
#     def validate_dates(cls, v, values):
#         if 'check_in_date' in values and v <= values['check_in_date']:
#             raise ValueError('Ngày check-out phải sau ngày check-in')
#         return v

# class RoomAvailabilityResponse(BaseModel):
#     """Schema trả về kết quả tìm kiếm phòng"""
#     room: RoomResponse
#     available: bool
#     price_per_night: float
#     total_price: float
#     nights: int
#     pricing_type: Optional[str] = None
#     special_offers: Optional[List[str]] = None

# # ==================== ANALYTICS SCHEMAS ====================

# class RoomAnalytics(BaseModel):
#     """Schema cho phân tích phòng"""
#     room_id: int
#     room_number: str
#     room_type: str
#     total_bookings: int
#     total_revenue: float
#     average_occupancy: float
#     average_price: float
#     most_popular_month: str
#     least_popular_month: str

# class RevenueReport(BaseModel):
#     """Schema cho báo cáo doanh thu"""
#     period: str
#     total_revenue: float
#     total_bookings: int
#     average_daily_rate: float
#     occupancy_rate: float
#     revenue_by_room_type: dict
#     revenue_by_month: dict
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from models import RoomType, RoomStatus, PricingType

class RoomBase(BaseModel):
    """
    Schema cơ bản cho Room - chứa các trường chung
    """
    name: str = Field(..., min_length=1, max_length=100, description="Tên phòng")
    room_number: str = Field(..., min_length=1, max_length=10, description="Số phòng")
    description: Optional[str] = Field(None, description="Mô tả phòng")
    room_type: RoomType = Field(..., description="Loại phòng")
    floor_number: Optional[int] = Field(None, ge=0, description="Tầng")
    capacity: int = Field(1, ge=1, le=10, description="Sức chứa (số người)")
    bed_type: Optional[str] = Field(None, max_length=50, description="Loại giường")
    price_per_night: float = Field(..., gt=0, description="Giá mỗi đêm")
    price_per_hour: Optional[float] = Field(None, gt=0, description="Giá mỗi giờ")
    amenities: Optional[str] = Field(None, description="Tiện ích")
    size_sqm: Optional[float] = Field(None, gt=0, description="Diện tích (m²)")
    view_type: Optional[str] = Field(None, max_length=50, description="Loại view")
    smoking_allowed: bool = Field(False, description="Cho phép hút thuốc")
    pet_friendly: bool = Field(False, description="Thân thiện với thú cưng")
    
    # Hình ảnh và media
    main_image_url: Optional[str] = Field(None, max_length=500, description="URL hình ảnh chính")
    image_urls: Optional[str] = Field(None, description="JSON string chứa danh sách URL hình ảnh")
    virtual_tour_url: Optional[str] = Field(None, max_length=500, description="URL tour ảo")
    
    # Thông tin bổ sung
    check_in_time: str = Field("14:00", max_length=10, description="Giờ check-in")
    check_out_time: str = Field("12:00", max_length=10, description="Giờ check-out")
    max_occupancy: Optional[int] = Field(None, ge=1, description="Số người tối đa")
    extra_bed_available: bool = Field(False, description="Có giường phụ")
    extra_bed_price: Optional[float] = Field(None, gt=0, description="Giá giường phụ")

class RoomCreate(RoomBase):
    """
    Schema để tạo Room mới
    """
    pass

class RoomUpdate(BaseModel):
    """
    Schema để cập nhật Room
    """
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    room_number: Optional[str] = Field(None, min_length=1, max_length=10)
    description: Optional[str] = None
    room_type: Optional[RoomType] = None
    floor_number: Optional[int] = Field(None, ge=0)
    capacity: Optional[int] = Field(None, ge=1, le=10)
    bed_type: Optional[str] = Field(None, max_length=50)
    price_per_night: Optional[float] = Field(None, gt=0)
    price_per_hour: Optional[float] = Field(None, gt=0)
    amenities: Optional[str] = None
    size_sqm: Optional[float] = Field(None, gt=0)
    status: Optional[RoomStatus] = None
    is_active: Optional[bool] = None
    view_type: Optional[str] = Field(None, max_length=50)
    smoking_allowed: Optional[bool] = None
    pet_friendly: Optional[bool] = None
    
    # Hình ảnh và media
    main_image_url: Optional[str] = Field(None, max_length=500)
    image_urls: Optional[str] = None
    virtual_tour_url: Optional[str] = Field(None, max_length=500)
    
    # Thông tin bổ sung
    check_in_time: Optional[str] = Field(None, max_length=10)
    check_out_time: Optional[str] = Field(None, max_length=10)
    max_occupancy: Optional[int] = Field(None, ge=1)
    extra_bed_available: Optional[bool] = None
    extra_bed_price: Optional[float] = Field(None, gt=0)

class RoomResponse(RoomBase):
    """
    Schema để trả về thông tin Room
    """
    id: int
    status: RoomStatus
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    formatted_price: str
    image_list: List[str]
    
    class Config:
        from_attributes = True  # Cho phép tạo từ SQLAlchemy model

class RoomListResponse(BaseModel):
    """
    Schema để trả về danh sách Room với phân trang
    """
    rooms: List[RoomResponse]
    total: int
    skip: int
    limit: int

class RoomSearch(BaseModel):
    """
    Schema để tìm kiếm Room
    """
    query: Optional[str] = Field(None, description="Từ khóa tìm kiếm")
    room_type: Optional[RoomType] = Field(None, description="Loại phòng")
    min_price: Optional[float] = Field(None, ge=0, description="Giá tối thiểu")
    max_price: Optional[float] = Field(None, ge=0, description="Giá tối đa")
    capacity: Optional[int] = Field(None, ge=1, description="Sức chứa tối thiểu")
    floor_number: Optional[int] = Field(None, ge=0, description="Tầng")
    smoking_allowed: Optional[bool] = Field(None, description="Cho phép hút thuốc")
    pet_friendly: Optional[bool] = Field(None, description="Thân thiện với thú cưng")
    available_only: bool = Field(True, description="Chỉ lấy phòng có sẵn")
    skip: int = Field(0, ge=0, description="Số bản ghi bỏ qua")
    limit: int = Field(10, ge=1, le=100, description="Số bản ghi trả về")
    
    @validator('max_price')
    def validate_price_range(cls, v, values):
        if v and 'min_price' in values and values['min_price'] and v < values['min_price']:
            raise ValueError('Giá tối đa phải lớn hơn giá tối thiểu')
        return v

class RoomAvailability(BaseModel):
    """
    Schema để kiểm tra tính khả dụng của phòng
    """
    room_id: int = Field(..., description="ID phòng")
    check_in_date: datetime = Field(..., description="Ngày check-in")
    check_out_date: datetime = Field(..., description="Ngày check-out")
    
    @validator('check_out_date')
    def validate_dates(cls, v, values):
        if 'check_in_date' in values and v <= values['check_in_date']:
            raise ValueError('Ngày check-out phải sau ngày check-in')
        return v

class RoomStatusUpdate(BaseModel):
    """
    Schema để cập nhật trạng thái phòng
    """
    status: RoomStatus = Field(..., description="Trạng thái mới")
    reason: Optional[str] = Field(None, description="Lý do thay đổi trạng thái")

class RoomStatistics(BaseModel):
    """
    Schema để trả về thống kê phòng
    """
    total_rooms: int
    available_rooms: int
    occupied_rooms: int
    maintenance_rooms: int
    out_of_order_rooms: int
    rooms_by_type: dict
    average_price: float
    total_capacity: int

class RoomPriceUpdate(BaseModel):
    """
    Schema để cập nhật giá phòng
    """
    price_per_night: Optional[float] = Field(None, gt=0, description="Giá mỗi đêm mới")
    price_per_hour: Optional[float] = Field(None, gt=0, description="Giá mỗi giờ mới")
    reason: Optional[str] = Field(None, description="Lý do thay đổi giá")

class RoomAmenitiesUpdate(BaseModel):
    """
    Schema để cập nhật tiện ích phòng
    """
    amenities: str = Field(..., description="Danh sách tiện ích mới")
    
    @validator('amenities')
    def validate_amenities(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Tiện ích không được để trống')
        return v

# ==================== ROOM PRICING SCHEMAS ====================

class RoomPricingBase(BaseModel):
    """Schema cơ bản cho Room Pricing"""
    room_id: int = Field(..., description="ID phòng")
    pricing_type: PricingType = Field(..., description="Loại giá")
    price_per_night: float = Field(..., gt=0, description="Giá mỗi đêm")
    price_per_hour: Optional[float] = Field(None, gt=0, description="Giá mỗi giờ")
    start_date: datetime = Field(..., description="Ngày bắt đầu áp dụng")
    end_date: datetime = Field(..., description="Ngày kết thúc áp dụng")
    min_nights: int = Field(1, ge=1, description="Số đêm tối thiểu")
    max_nights: Optional[int] = Field(None, ge=1, description="Số đêm tối đa")
    advance_booking_days: int = Field(0, ge=0, description="Phải đặt trước bao nhiêu ngày")
    description: Optional[str] = Field(None, description="Mô tả")

class RoomPricingCreate(RoomPricingBase):
    """Schema để tạo Room Pricing mới"""
    pass

class RoomPricingResponse(RoomPricingBase):
    """Schema để trả về thông tin Room Pricing"""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ==================== ROOM INVENTORY SCHEMAS ====================

class RoomInventoryBase(BaseModel):
    """Schema cơ bản cho Room Inventory"""
    room_id: int = Field(..., description="ID phòng")
    date: datetime = Field(..., description="Ngày")
    total_rooms: int = Field(1, ge=1, description="Tổng số phòng")
    available_rooms: int = Field(1, ge=0, description="Số phòng có sẵn")
    booked_rooms: int = Field(0, ge=0, description="Số phòng đã đặt")
    blocked_rooms: int = Field(0, ge=0, description="Số phòng bị chặn")
    price_per_night: Optional[float] = Field(None, gt=0, description="Giá đặc biệt cho ngày này")

class RoomInventoryCreate(RoomInventoryBase):
    """Schema để tạo Room Inventory mới"""
    pass

class RoomInventoryResponse(RoomInventoryBase):
    """Schema để trả về thông tin Room Inventory"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ==================== ADVANCED SEARCH SCHEMAS ====================

class AdvancedRoomSearch(BaseModel):
    """Schema tìm kiếm phòng nâng cao"""
    check_in_date: datetime = Field(..., description="Ngày check-in")
    check_out_date: datetime = Field(..., description="Ngày check-out")
    adults: int = Field(1, ge=1, description="Số người lớn")
    children: int = Field(0, ge=0, description="Số trẻ em")
    room_type: Optional[RoomType] = Field(None, description="Loại phòng")
    min_price: Optional[float] = Field(None, ge=0, description="Giá tối thiểu")
    max_price: Optional[float] = Field(None, ge=0, description="Giá tối đa")
    amenities: Optional[List[str]] = Field(None, description="Danh sách tiện ích")
    smoking_allowed: Optional[bool] = Field(None, description="Cho phép hút thuốc")
    pet_friendly: Optional[bool] = Field(None, description="Thân thiện với thú cưng")
    view_type: Optional[str] = Field(None, description="Loại view")
    floor_number: Optional[int] = Field(None, ge=0, description="Tầng")
    
    @validator('check_out_date')
    def validate_dates(cls, v, values):
        if 'check_in_date' in values and v <= values['check_in_date']:
            raise ValueError('Ngày check-out phải sau ngày check-in')
        return v

class RoomAvailabilityResponse(BaseModel):
    """Schema trả về kết quả tìm kiếm phòng"""
    room: RoomResponse
    available: bool
    price_per_night: float
    total_price: float
    nights: int
    pricing_type: Optional[str] = None
    special_offers: Optional[List[str]] = None

# ==================== ANALYTICS SCHEMAS ====================

class RoomAnalytics(BaseModel):
    """Schema cho phân tích phòng"""
    room_id: int
    room_number: str
    room_type: str
    total_bookings: int
    total_revenue: float
    average_occupancy: float
    average_price: float
    most_popular_month: str
    least_popular_month: str

class RevenueReport(BaseModel):
    """Schema cho báo cáo doanh thu"""
    period: str
    total_revenue: float
    total_bookings: int
    average_daily_rate: float
    occupancy_rate: float
    revenue_by_room_type: dict
    revenue_by_month: dict
