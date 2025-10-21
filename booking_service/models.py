
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, Enum, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

# Tạo base class cho tất cả models
Base = declarative_base()

class BookingStatus(str, enum.Enum):
    """
    Enum cho trạng thái đặt phòng
    """
    PENDING = "pending"          # Chờ xác nhận
    CONFIRMED = "confirmed"      # Đã xác nhận
    CHECKED_IN = "checked_in"    # Đã check-in
    CHECKED_OUT = "checked_out"  # Đã check-out
    CANCELLED = "cancelled"      # Đã hủy
    NO_SHOW = "no_show"          # Không đến

class PaymentStatus(str, enum.Enum):
    """
    Enum cho trạng thái thanh toán
    """
    PENDING = "pending"          # Chờ thanh toán
    PAID = "paid"               # Đã thanh toán
    PARTIAL = "partial"         # Thanh toán một phần
    REFUNDED = "refunded"       # Đã hoàn tiền
    FAILED = "failed"           # Thanh toán thất bại

class PaymentMethod(str, enum.Enum):
    """
    Enum cho phương thức thanh toán
    """
    CASH = "cash"               # Tiền mặt
    CREDIT_CARD = "credit_card" # Thẻ tín dụng
    DEBIT_CARD = "debit_card"   # Thẻ ghi nợ
    BANK_TRANSFER = "bank_transfer" # Chuyển khoản
    PAYPAL = "paypal"           # PayPal
    MOMO = "momo"               # MoMo
    ZALOPAY = "zalopay"         # ZaloPay
    VNPAY = "vnpay"             # VNPay

class BookingType(str, enum.Enum):
    """
    Enum cho loại đặt phòng
    """
    INDIVIDUAL = "individual"    # Cá nhân
    GROUP = "group"             # Nhóm
    CORPORATE = "corporate"     # Doanh nghiệp
    TRAVEL_AGENT = "travel_agent" # Đại lý du lịch

class Booking(Base):
    """
    Model Booking - Bảng đặt phòng trong hệ thống khách sạn
    """
    __tablename__ = "bookings"
    
    # Các trường chính
    id = Column(Integer, primary_key=True, index=True)
    booking_reference = Column(String(20), unique=True, index=True, nullable=False)  # Mã đặt phòng
    room_id = Column(Integer, nullable=False, index=True)  # ID phòng (tham chiếu đến room_service)
    user_id = Column(Integer, nullable=False, index=True)  # ID người dùng (tham chiếu đến user_service)
    
    # Thông tin đặt phòng
    check_in_date = Column(DateTime, nullable=False)  # Ngày check-in
    check_out_date = Column(DateTime, nullable=False)  # Ngày check-out
    number_of_guests = Column(Integer, nullable=False, default=1)  # Số khách
    number_of_adults = Column(Integer, nullable=False, default=1)  # Số người lớn
    number_of_children = Column(Integer, nullable=False, default=0)  # Số trẻ em
    
    # Giá cả
    base_price = Column(Float, nullable=False)  # Giá cơ bản
    total_price = Column(Float, nullable=False)  # Tổng giá
    discount_amount = Column(Float, nullable=False, default=0)  # Số tiền giảm giá
    tax_amount = Column(Float, nullable=False, default=0)  # Thuế
    final_amount = Column(Float, nullable=False)  # Số tiền cuối cùng
    
    # Trạng thái
    status = Column(Enum(BookingStatus), nullable=False, default=BookingStatus.PENDING)
    booking_type = Column(Enum(BookingType), nullable=False, default=BookingType.INDIVIDUAL)
    
    # Thông tin khách
    guest_name = Column(String(100), nullable=False)  # Tên khách
    guest_email = Column(String(255), nullable=False)  # Email khách
    guest_phone = Column(String(20), nullable=True)  # SĐT khách
    guest_notes = Column(Text, nullable=True)  # Ghi chú đặc biệt
    
    # Thông tin check-in/out
    actual_check_in = Column(DateTime, nullable=True)  # Thời gian check-in thực tế
    actual_check_out = Column(DateTime, nullable=True)  # Thời gian check-out thực tế
    early_check_in = Column(Boolean, default=False, nullable=False)  # Check-in sớm
    late_check_out = Column(Boolean, default=False, nullable=False)  # Check-out muộn
    
    # Thông tin bổ sung
    special_requests = Column(Text, nullable=True)  # Yêu cầu đặc biệt
    internal_notes = Column(Text, nullable=True)  # Ghi chú nội bộ
    cancellation_reason = Column(Text, nullable=True)  # Lý do hủy
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    confirmed_at = Column(DateTime(timezone=True), nullable=True)  # Thời gian xác nhận
    cancelled_at = Column(DateTime(timezone=True), nullable=True)  # Thời gian hủy
    
    # Relationships
    payments = relationship("Payment", back_populates="booking", cascade="all, delete-orphan")
    guests = relationship("Guest", back_populates="booking", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Booking(id={self.id}, reference='{self.booking_reference}', status='{self.status}')>"
    
    @property
    def nights_count(self) -> int:
        """Tính số đêm ở"""
        if self.check_in_date and self.check_out_date:
            return (self.check_out_date - self.check_in_date).days
        return 0
    
    @property
    def is_active(self) -> bool:
        """Kiểm tra booking có đang hoạt động không"""
        return self.status in [BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN]
    
    @property
    def can_cancel(self) -> bool:
        """Kiểm tra có thể hủy booking không"""
        return self.status in [BookingStatus.PENDING, BookingStatus.CONFIRMED]

class Payment(Base):
    """
    Model Payment - Bảng thanh toán
    """
    __tablename__ = "payments"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False, index=True)
    payment_reference = Column(String(50), unique=True, index=True, nullable=False)
    
    # Thông tin thanh toán
    amount = Column(Float, nullable=False)  # Số tiền
    payment_method = Column(Enum(PaymentMethod), nullable=False)
    payment_status = Column(Enum(PaymentStatus), nullable=False, default=PaymentStatus.PENDING)
    
    # Thông tin giao dịch
    transaction_id = Column(String(100), nullable=True)  # ID giao dịch từ gateway
    gateway_response = Column(Text, nullable=True)  # Response từ gateway thanh toán
    
    # Thông tin thẻ (nếu có)
    card_last_four = Column(String(4), nullable=True)  # 4 số cuối thẻ
    card_type = Column(String(20), nullable=True)  # Loại thẻ
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    paid_at = Column(DateTime(timezone=True), nullable=True)  # Thời gian thanh toán
    
    # Relationships
    booking = relationship("Booking", back_populates="payments")
    
    def __repr__(self):
        return f"<Payment(id={self.id}, booking_id={self.booking_id}, amount={self.amount}, status='{self.payment_status}')>"

class Guest(Base):
    """
    Model Guest - Bảng thông tin khách lưu trú
    """
    __tablename__ = "guests"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False, index=True)
    
    # Thông tin cá nhân
    full_name = Column(String(100), nullable=False)
    date_of_birth = Column(DateTime, nullable=True)
    gender = Column(String(10), nullable=True)  # male, female, other
    nationality = Column(String(50), nullable=True)  # Quốc tịch
    passport_number = Column(String(50), nullable=True)  # Số passport
    id_card_number = Column(String(20), nullable=True)  # Số CMND/CCCD
    
    # Thông tin liên lạc
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    address = Column(Text, nullable=True)
    
    # Thông tin bổ sung
    is_primary_guest = Column(Boolean, default=False, nullable=False)  # Khách chính
    special_requests = Column(Text, nullable=True)  # Yêu cầu đặc biệt
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    booking = relationship("Booking", back_populates="guests")
    
    def __repr__(self):
        return f"<Guest(id={self.id}, name='{self.full_name}', booking_id={self.booking_id})>"

class BookingHistory(Base):
    """
    Model BookingHistory - Lịch sử thay đổi booking
    """
    __tablename__ = "booking_history"
    
    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, nullable=False, index=True)
    
    # Thông tin thay đổi
    field_name = Column(String(50), nullable=False)  # Tên trường thay đổi
    old_value = Column(Text, nullable=True)  # Giá trị cũ
    new_value = Column(Text, nullable=True)  # Giá trị mới
    change_reason = Column(Text, nullable=True)  # Lý do thay đổi
    
    # Người thực hiện
    changed_by = Column(Integer, nullable=True)  # ID người thay đổi (user_id)
    changed_by_name = Column(String(100), nullable=True)  # Tên người thay đổi
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<BookingHistory(id={self.id}, booking_id={self.booking_id}, field='{self.field_name}')>"