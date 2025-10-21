
from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from models import BookingStatus, PaymentStatus, PaymentMethod, BookingType

# ==================== BASE SCHEMAS ====================

class BookingBase(BaseModel):
    """Schema cơ bản cho Booking"""
    room_id: int = Field(..., description="ID phòng")
    user_id: int = Field(..., description="ID người dùng")
    check_in_date: datetime = Field(..., description="Ngày check-in")
    check_out_date: datetime = Field(..., description="Ngày check-out")
    number_of_guests: int = Field(1, ge=1, le=10, description="Số khách")
    number_of_adults: int = Field(1, ge=1, le=10, description="Số người lớn")
    number_of_children: int = Field(0, ge=0, le=10, description="Số trẻ em")
    guest_name: str = Field(..., min_length=1, max_length=100, description="Tên khách")
    guest_email: EmailStr = Field(..., description="Email khách")
    guest_phone: Optional[str] = Field(None, max_length=20, description="SĐT khách")
    guest_notes: Optional[str] = Field(None, description="Ghi chú đặc biệt")
    special_requests: Optional[str] = Field(None, description="Yêu cầu đặc biệt")
    booking_type: BookingType = Field(BookingType.INDIVIDUAL, description="Loại đặt phòng")
    
    @validator('check_out_date')
    def validate_dates(cls, v, values):
        if 'check_in_date' in values and v <= values['check_in_date']:
            raise ValueError('Ngày check-out phải sau ngày check-in')
        return v
    
    @validator('number_of_guests')
    def validate_guests(cls, v, values):
        adults = values.get('number_of_adults', 1)
        children = values.get('number_of_children', 0)
        if v != adults + children:
            raise ValueError('Tổng số khách phải bằng số người lớn + số trẻ em')
        return v

class BookingCreate(BookingBase):
    """Schema để tạo Booking mới"""
    pass

class BookingUpdate(BaseModel):
    """Schema để cập nhật Booking"""
    check_in_date: Optional[datetime] = None
    check_out_date: Optional[datetime] = None
    number_of_guests: Optional[int] = Field(None, ge=1, le=10)
    number_of_adults: Optional[int] = Field(None, ge=1, le=10)
    number_of_children: Optional[int] = Field(None, ge=0, le=10)
    guest_name: Optional[str] = Field(None, min_length=1, max_length=100)
    guest_email: Optional[EmailStr] = None
    guest_phone: Optional[str] = Field(None, max_length=20)
    guest_notes: Optional[str] = None
    special_requests: Optional[str] = None
    internal_notes: Optional[str] = None
    status: Optional[BookingStatus] = None

class BookingResponse(BookingBase):
    """Schema để trả về thông tin Booking"""
    id: int
    booking_reference: str
    base_price: float
    total_price: float
    discount_amount: float
    tax_amount: float
    final_amount: float
    status: BookingStatus
    actual_check_in: Optional[datetime] = None
    actual_check_out: Optional[datetime] = None
    early_check_in: bool
    late_check_out: bool
    internal_notes: Optional[str] = None
    cancellation_reason: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    nights_count: int
    is_active: bool
    can_cancel: bool
    
    # Relationships
    payments: List["PaymentResponse"] = []
    guests: List["GuestResponse"] = []
    
    class Config:
        from_attributes = True

# ==================== PAYMENT SCHEMAS ====================

class PaymentBase(BaseModel):
    """Schema cơ bản cho Payment"""
    booking_id: int = Field(..., description="ID booking")
    amount: float = Field(..., gt=0, description="Số tiền")
    payment_method: PaymentMethod = Field(..., description="Phương thức thanh toán")
    
class PaymentCreate(PaymentBase):
    """Schema để tạo Payment mới"""
    pass

class PaymentUpdate(BaseModel):
    """Schema để cập nhật Payment"""
    amount: Optional[float] = Field(None, gt=0)
    payment_method: Optional[PaymentMethod] = None
    payment_status: Optional[PaymentStatus] = None
    transaction_id: Optional[str] = None
    gateway_response: Optional[str] = None

class PaymentResponse(PaymentBase):
    """Schema để trả về thông tin Payment"""
    id: int
    payment_reference: str
    payment_status: PaymentStatus
    transaction_id: Optional[str] = None
    gateway_response: Optional[str] = None
    card_last_four: Optional[str] = None
    card_type: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    paid_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ==================== GUEST SCHEMAS ====================

class GuestBase(BaseModel):
    """Schema cơ bản cho Guest"""
    booking_id: int = Field(..., description="ID booking")
    full_name: str = Field(..., min_length=1, max_length=100, description="Họ và tên")
    date_of_birth: Optional[datetime] = Field(None, description="Ngày sinh")
    gender: Optional[str] = Field(None, max_length=10, description="Giới tính")
    nationality: Optional[str] = Field(None, max_length=50, description="Quốc tịch")
    passport_number: Optional[str] = Field(None, max_length=50, description="Số passport")
    id_card_number: Optional[str] = Field(None, max_length=20, description="Số CMND/CCCD")
    email: Optional[EmailStr] = Field(None, description="Email")
    phone: Optional[str] = Field(None, max_length=20, description="SĐT")
    address: Optional[str] = Field(None, description="Địa chỉ")
    is_primary_guest: bool = Field(False, description="Khách chính")
    special_requests: Optional[str] = Field(None, description="Yêu cầu đặc biệt")

class GuestCreate(GuestBase):
    """Schema để tạo Guest mới"""
    pass

class GuestUpdate(BaseModel):
    """Schema để cập nhật Guest"""
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = Field(None, max_length=10)
    nationality: Optional[str] = Field(None, max_length=50)
    passport_number: Optional[str] = Field(None, max_length=50)
    id_card_number: Optional[str] = Field(None, max_length=20)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    is_primary_guest: Optional[bool] = None
    special_requests: Optional[str] = None

class GuestResponse(GuestBase):
    """Schema để trả về thông tin Guest"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# ==================== BOOKING HISTORY SCHEMAS ====================

class BookingHistoryResponse(BaseModel):
    """Schema để trả về lịch sử booking"""
    id: int
    booking_id: int
    field_name: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    change_reason: Optional[str] = None
    changed_by: Optional[int] = None
    changed_by_name: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# ==================== SEARCH & FILTER SCHEMAS ====================

class BookingSearch(BaseModel):
    """Schema để tìm kiếm booking"""
    booking_reference: Optional[str] = Field(None, description="Mã đặt phòng")
    guest_name: Optional[str] = Field(None, description="Tên khách")
    guest_email: Optional[str] = Field(None, description="Email khách")
    room_id: Optional[int] = Field(None, description="ID phòng")
    user_id: Optional[int] = Field(None, description="ID người dùng")
    status: Optional[BookingStatus] = Field(None, description="Trạng thái")
    check_in_from: Optional[datetime] = Field(None, description="Check-in từ ngày")
    check_in_to: Optional[datetime] = Field(None, description="Check-in đến ngày")
    check_out_from: Optional[datetime] = Field(None, description="Check-out từ ngày")
    check_out_to: Optional[datetime] = Field(None, description="Check-out đến ngày")
    skip: int = Field(0, ge=0, description="Số bản ghi bỏ qua")
    limit: int = Field(10, ge=1, le=100, description="Số bản ghi trả về")

class BookingListResponse(BaseModel):
    """Schema để trả về danh sách booking với phân trang"""
    bookings: List[BookingResponse]
    total: int
    skip: int
    limit: int

# ==================== AVAILABILITY & PRICING SCHEMAS ====================

class RoomAvailabilityCheck(BaseModel):
    """Schema để kiểm tra phòng có sẵn"""
    room_id: int = Field(..., description="ID phòng")
    check_in_date: datetime = Field(..., description="Ngày check-in")
    check_out_date: datetime = Field(..., description="Ngày check-out")
    number_of_guests: int = Field(1, ge=1, description="Số khách")
    
    @validator('check_out_date')
    def validate_dates(cls, v, values):
        if 'check_in_date' in values and v <= values['check_in_date']:
            raise ValueError('Ngày check-out phải sau ngày check-in')
        return v

class RoomAvailabilityResponse(BaseModel):
    """Schema trả về kết quả kiểm tra phòng có sẵn"""
    room_id: int
    available: bool
    check_in_date: datetime
    check_out_date: datetime
    number_of_guests: int
    base_price: Optional[float] = None
    total_price: Optional[float] = None
    nights_count: int
    message: Optional[str] = None

class BookingPriceCalculation(BaseModel):
    """Schema để tính giá booking"""
    room_id: int = Field(..., description="ID phòng")
    check_in_date: datetime = Field(..., description="Ngày check-in")
    check_out_date: datetime = Field(..., description="Ngày check-out")
    number_of_guests: int = Field(1, ge=1, description="Số khách")
    apply_discount: bool = Field(False, description="Áp dụng giảm giá")
    discount_percentage: Optional[float] = Field(None, ge=0, le=100, description="Phần trăm giảm giá")

class BookingPriceResponse(BaseModel):
    """Schema trả về tính toán giá booking"""
    room_id: int
    check_in_date: datetime
    check_out_date: datetime
    number_of_guests: int
    nights_count: int
    base_price: float
    total_price: float
    discount_amount: float
    tax_amount: float
    final_amount: float
    breakdown: dict

# ==================== STATUS UPDATE SCHEMAS ====================

class BookingStatusUpdate(BaseModel):
    """Schema để cập nhật trạng thái booking"""
    status: BookingStatus = Field(..., description="Trạng thái mới")
    reason: Optional[str] = Field(None, description="Lý do thay đổi")
    notes: Optional[str] = Field(None, description="Ghi chú")

class BookingCancellation(BaseModel):
    """Schema để hủy booking"""
    reason: str = Field(..., min_length=1, description="Lý do hủy")
    refund_amount: Optional[float] = Field(None, ge=0, description="Số tiền hoàn")
    refund_method: Optional[PaymentMethod] = Field(None, description="Phương thức hoàn tiền")

# ==================== CHECK-IN/OUT SCHEMAS ====================

class CheckInRequest(BaseModel):
    """Schema để check-in"""
    actual_check_in: Optional[datetime] = Field(None, description="Thời gian check-in thực tế")
    early_check_in: bool = Field(False, description="Check-in sớm")
    notes: Optional[str] = Field(None, description="Ghi chú")

class CheckOutRequest(BaseModel):
    """Schema để check-out"""
    actual_check_out: Optional[datetime] = Field(None, description="Thời gian check-out thực tế")
    late_check_out: bool = Field(False, description="Check-out muộn")
    notes: Optional[str] = Field(None, description="Ghi chú")

# ==================== STATISTICS & REPORTS SCHEMAS ====================

class BookingStatistics(BaseModel):
    """Schema cho thống kê booking"""
    total_bookings: int
    confirmed_bookings: int
    pending_bookings: int
    cancelled_bookings: int
    checked_in_bookings: int
    checked_out_bookings: int
    total_revenue: float
    average_booking_value: float
    occupancy_rate: float
    cancellation_rate: float

class BookingReport(BaseModel):
    """Schema cho báo cáo booking"""
    period: str
    total_bookings: int
    total_revenue: float
    bookings_by_status: dict
    bookings_by_month: dict
    revenue_by_month: dict
    top_room_types: dict
    customer_statistics: dict

# ==================== QUICK BOOKING SCHEMAS ====================

class QuickBookingCreate(BaseModel):
    """Schema để tạo booking nhanh"""
    room_id: int = Field(..., description="ID phòng")
    user_id: int = Field(..., description="ID người dùng")
    check_in_date: datetime = Field(..., description="Ngày check-in")
    check_out_date: datetime = Field(..., description="Ngày check-out")
    number_of_guests: int = Field(1, ge=1, description="Số khách")
    guest_name: str = Field(..., description="Tên khách")
    guest_email: EmailStr = Field(..., description="Email khách")
    guest_phone: Optional[str] = Field(None, description="SĐT khách")
    payment_method: PaymentMethod = Field(..., description="Phương thức thanh toán")
    auto_confirm: bool = Field(False, description="Tự động xác nhận")

class QuickBookingResponse(BaseModel):
    """Schema trả về kết quả booking nhanh"""
    booking: BookingResponse
    payment: PaymentResponse
    message: str