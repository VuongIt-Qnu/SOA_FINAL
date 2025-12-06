from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal
from .models import BookingStatus, PaymentStatus, PaymentMethod, BookingType


# ==================== GUEST SCHEMAS ====================
class GuestBase(BaseModel):
    full_name: str
    identity_card: Optional[str] = None
    is_primary: bool = False

class GuestCreate(GuestBase):
    pass

class GuestUpdate(BaseModel): # <--- Bổ sung class này
    full_name: Optional[str] = None
    identity_card: Optional[str] = None
    is_primary: Optional[bool] = None

class GuestResponse(GuestBase):
    id: int
    class Config:
        from_attributes = True

# ==================== BOOKING SCHEMAS ====================
class BookingBase(BaseModel):
    room_id: int
    check_in_date: datetime
    check_out_date: datetime
    guest_count: int = 1
    note: Optional[str] = None
    
    # Các trường bổ sung nếu có trong model
    number_of_guests: int = 1
    number_of_adults: int = 1
    number_of_children: int = 0
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    guest_phone: Optional[str] = None
    guest_notes: Optional[str] = None
    special_requests: Optional[str] = None
    booking_type: Optional[BookingType] = None

    @validator('check_out_date')
    def check_dates(cls, v, values):
        if 'check_in_date' in values and v <= values['check_in_date']:
            raise ValueError('Ngày check-out phải sau ngày check-in')
        return v

class BookingCreate(BookingBase):
    user_id: Optional[int] = None 
    guests: List[GuestCreate] 

class BookingUpdate(BaseModel): # <--- Bổ sung class này (Nguyên nhân lỗi ImportError)
    room_id: Optional[int] = None
    check_in_date: Optional[datetime] = None
    check_out_date: Optional[datetime] = None
    guest_count: Optional[int] = None
    note: Optional[str] = None
    status: Optional[BookingStatus] = None

class BookingUpdateStatus(BaseModel):
    status: BookingStatus

class BookingSearch(BaseModel):
    booking_reference: Optional[str] = None # Sửa tên cho khớp crud.py
    guest_name: Optional[str] = None
    guest_email: Optional[str] = None
    room_id: Optional[int] = None
    status: Optional[BookingStatus] = None
    user_id: Optional[int] = None
    check_in_from: Optional[datetime] = None
    check_in_to: Optional[datetime] = None
    check_out_from: Optional[datetime] = None
    check_out_to: Optional[datetime] = None
    skip: int = 0
    limit: int = 100

class BookingResponse(BookingBase):
    id: int # Hoặc str nếu dùng UUID
    booking_reference: str # Sửa tên cho khớp model
    user_id: int
    total_price: Decimal
    status: BookingStatus
    guests: List[GuestResponse] = []
    created_at: datetime

    class Config:
        from_attributes = True

class BookingListResponse(BaseModel):
    """
    Schema trả về danh sách Booking có phân trang
    """
    bookings: List[BookingResponse]
    total: int
    skip: int
    limit: int

# --- BỔ SUNG CLASS THIẾU ---
class BookingStatusUpdate(BaseModel):
    status: BookingStatus
    reason: Optional[str] = None 

class BookingCancellation(BaseModel):
    reason: Optional[str] = None
    
class CheckInRequest(BaseModel):
    """Schema dữ liệu khi thực hiện Check-in"""
    note: Optional[str] = None
    actual_check_in_time: Optional[datetime] = None

class CheckOutRequest(BaseModel):
    """Schema dữ liệu khi thực hiện Check-out"""
    note: Optional[str] = None
    actual_check_out_time: Optional[datetime] = None
# ==================== PAYMENT SCHEMAS ====================
class PaymentCreate(BaseModel): # <--- Bổ sung class này
    booking_id: int
    amount: Decimal
    payment_method: PaymentMethod

class PaymentUpdate(BaseModel): # <--- Bổ sung class này
    payment_status: Optional[PaymentStatus] = None
    transaction_id: Optional[str] = None

class PaymentResponse(BaseModel):
    id: int
    booking_id: int
    amount: Decimal
    payment_method: PaymentMethod
    payment_status: PaymentStatus
    transaction_id: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

        # 1. Schemas cho tính năng Thống kê (Statistics)
class BookingStatistics(BaseModel):
    total_bookings: int
    confirmed_bookings: int = 0
    pending_bookings: int = 0
    cancelled_bookings: int = 0
    total_revenue: Decimal = Decimal(0)
    average_booking_value: Decimal = Decimal(0)
    cancellation_rate: float = 0.0

# 2. Schemas cho tính năng Kiểm tra phòng trống (Availability)
class RoomAvailabilityCheck(BaseModel):
    room_id: int
    check_in_date: datetime
    check_out_date: datetime
    number_of_guests: int = 1

class RoomAvailabilityResponse(BaseModel):
    room_id: int
    available: bool
    check_in_date: datetime
    check_out_date: datetime
    number_of_guests: int
    nights_count: int
    message: str

# 3. Schemas cho tính toán giá (Pricing - Nếu cần dùng)
class BookingPriceCalculation(BaseModel):
    room_id: int
    check_in_date: datetime
    check_out_date: datetime

class BookingPriceResponse(BaseModel):
    base_price: Decimal
    total_price: Decimal
    tax: Decimal
    final_amount: Decimal

# 4. Schemas cho Booking Nhanh (Quick Booking - Gộp tạo khách + book + thanh toán)
class QuickBookingCreate(BaseModel):
    # Thông tin phòng
    room_id: int
    check_in_date: datetime
    check_out_date: datetime
    number_of_guests: int = 1
    user_id: Optional[int] = None
    
    # Thông tin khách hàng (Tạo nhanh guest)
    guest_name: str
    guest_email: Optional[str] = None
    guest_phone: Optional[str] = None
    
    # Thông tin thanh toán
    payment_method: PaymentMethod
    auto_confirm: bool = True

class QuickBookingResponse(BaseModel):
    booking: BookingResponse
    payment: PaymentResponse
    message: str