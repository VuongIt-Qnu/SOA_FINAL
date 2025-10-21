
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base
import os
from typing import Generator
from datetime import datetime, timedelta

# Tạo base class cho database
Base = declarative_base()

# Cấu hình database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./booking_service.db")

# Tạo engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Tạo session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    """
    Dependency để lấy database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    """
    Khởi tạo database và tạo các bảng
    """
    # Import models để đảm bảo chúng được đăng ký với Base
    from models import Booking, Payment, Guest, BookingHistory
    
    # Tạo tất cả bảng
    Base.metadata.create_all(bind=engine)
    
    print("Database initialized successfully!")

def create_sample_data():
    """
    Tạo dữ liệu mẫu cho testing (tùy chọn)
    """
    from models import Booking, Payment, Guest, BookingHistory, BookingStatus, PaymentStatus, PaymentMethod, BookingType
    
    db = SessionLocal()
    try:
        # Kiểm tra xem đã có dữ liệu chưa
        if db.query(Booking).first():
            print("Sample data already exists!")
            return
        
        # Tạo booking mẫu
        sample_booking = Booking(
            booking_reference="BK001",
            room_id=1,
            user_id=1,
            check_in_date=datetime.now() + timedelta(days=1),
            check_out_date=datetime.now() + timedelta(days=3),
            number_of_guests=2,
            number_of_adults=2,
            number_of_children=0,
            base_price=2000000.0,
            total_price=2000000.0,
            final_amount=2000000.0,
            status=BookingStatus.CONFIRMED,
            guest_name="Nguyễn Văn A",
            guest_email="nguyenvana@example.com",
            guest_phone="0123456789",
            booking_type=BookingType.INDIVIDUAL
        )
        
        db.add(sample_booking)
        db.flush()  # Để lấy ID
        
        # Tạo payment mẫu
        sample_payment = Payment(
            booking_id=sample_booking.id,
            payment_reference="PAY001",
            amount=2000000.0,
            payment_method=PaymentMethod.CREDIT_CARD,
            payment_status=PaymentStatus.PAID,
            transaction_id="TXN001",
            paid_at=datetime.now()
        )
        
        db.add(sample_payment)
        
        # Tạo guest mẫu
        sample_guest = Guest(
            booking_id=sample_booking.id,
            full_name="Nguyễn Văn A",
            date_of_birth=datetime(1990, 1, 1),
            gender="male",
            nationality="Vietnamese",
            id_card_number="123456789",
            email="nguyenvana@example.com",
            phone="0123456789",
            is_primary_guest=True
        )
        
        db.add(sample_guest)
        
        # Tạo booking history mẫu
        sample_history = BookingHistory(
            booking_id=sample_booking.id,
            field_name="status",
            old_value="pending",
            new_value="confirmed",
            change_reason="Auto confirmed by system",
            changed_by=1,
            changed_by_name="System"
        )
        
        db.add(sample_history)
        
        db.commit()
        print("Sample data created successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"Error creating sample data: {e}")
    finally:
        db.close()

def reset_database():
    """
    Xóa tất cả bảng và tạo lại (CẢNH BÁO: Xóa toàn bộ dữ liệu!)
    """
    from models import Booking, Payment, Guest, BookingHistory
    
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Database reset successfully!")

def get_booking_by_reference(db: Session, booking_reference: str):
    """
    Lấy booking theo mã đặt phòng
    """
    from models import Booking
    return db.query(Booking).filter(Booking.booking_reference == booking_reference).first()

def get_bookings_by_user(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    """
    Lấy danh sách booking của user
    """
    from models import Booking
    return db.query(Booking).filter(Booking.user_id == user_id).offset(skip).limit(limit).all()

def get_bookings_by_room(db: Session, room_id: int, skip: int = 0, limit: int = 100):
    """
    Lấy danh sách booking của phòng
    """
    from models import Booking
    return db.query(Booking).filter(Booking.room_id == room_id).offset(skip).limit(limit).all()

def get_active_bookings(db: Session):
    """
    Lấy danh sách booking đang hoạt động
    """
    from models import Booking, BookingStatus
    return db.query(Booking).filter(
        Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN])
    ).all()

def get_pending_bookings(db: Session):
    """
    Lấy danh sách booking chờ xác nhận
    """
    from models import Booking, BookingStatus
    return db.query(Booking).filter(Booking.status == BookingStatus.PENDING).all()

def get_cancelled_bookings(db: Session):
    """
    Lấy danh sách booking đã hủy
    """
    from models import Booking, BookingStatus
    return db.query(Booking).filter(Booking.status == BookingStatus.CANCELLED).all()

def check_room_availability(db: Session, room_id: int, check_in: datetime, check_out: datetime):
    """
    Kiểm tra phòng có sẵn trong khoảng thời gian
    """
    from models import Booking, BookingStatus
    
    # Lấy các booking có xung đột thời gian
    conflicting_bookings = db.query(Booking).filter(
        Booking.room_id == room_id,
        Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN]),
        Booking.check_in_date < check_out,
        Booking.check_out_date > check_in
    ).first()
    
    return conflicting_bookings is None

def get_booking_statistics(db: Session):
    """
    Lấy thống kê booking
    """
    from models import Booking, BookingStatus
    from sqlalchemy import func
    
    stats = {}
    
    # Tổng số booking
    stats['total_bookings'] = db.query(Booking).count()
    
    # Booking theo trạng thái
    for status in BookingStatus:
        count = db.query(Booking).filter(Booking.status == status).count()
        stats[f'{status.value}_bookings'] = count
    
    # Tổng doanh thu
    stats['total_revenue'] = db.query(func.sum(Booking.final_amount)).scalar() or 0
    
    # Giá trị booking trung bình
    avg_value = db.query(func.avg(Booking.final_amount)).scalar()
    stats['average_booking_value'] = avg_value or 0
    
    return stats

# Utility functions cho database operations
def generate_booking_reference():
    """
    Tạo mã đặt phòng tự động
    """
    import random
    import string
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"BK{timestamp}{random_suffix}"

def generate_payment_reference():
    """
    Tạo mã thanh toán tự động
    """
    import random
    import string
    timestamp = datetime.now().strftime("%Y%m%d%H%M")
    random_suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"PAY{timestamp}{random_suffix}"

def cleanup_expired_bookings(db: Session):
    """
    Dọn dẹp các booking đã hết hạn
    """
    from models import Booking, BookingStatus
    
    # Tìm các booking pending quá 24h
    expired_time = datetime.now() - timedelta(hours=24)
    expired_bookings = db.query(Booking).filter(
        Booking.status == BookingStatus.PENDING,
        Booking.created_at < expired_time
    ).all()
    
    for booking in expired_bookings:
        booking.status = BookingStatus.CANCELLED
        booking.cancellation_reason = "Expired - No payment within 24 hours"
        booking.cancelled_at = datetime.now()
    
    db.commit()
    return len(expired_bookings)