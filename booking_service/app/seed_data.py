from .database import SessionLocal, init_database, generate_booking_reference
from .models import Booking, BookingStatus, BookingType
from datetime import datetime, timedelta

def seed_bookings():
    init_database()
    db = SessionLocal()
    try:
        print("--- BẮT ĐẦU SEED BOOKING SERVICE ---")
        
        # 1. Kiểm tra nếu có dữ liệu rồi thì thôi
        if db.query(Booking).first():
            print('✅ Dữ liệu đã tồn tại, bỏ qua.')
            return

        # 2. Tạo Booking mẫu
        # Lưu ý: Các tên trường phải khớp 100% với models.py (booking_reference, guest_name...)
        b1 = Booking(
            booking_reference=generate_booking_reference(), # Sửa reference_code -> booking_reference
            room_id=1,
            user_id=1,
            check_in_date=datetime.now() + timedelta(days=1),
            check_out_date=datetime.now() + timedelta(days=3),
            number_of_guests=2,
            number_of_adults=2,
            number_of_children=0,
            
            # Giá tiền
            base_price=2000000.0,
            total_price=4000000.0,
            tax_amount=400000.0,
            final_amount=4400000.0,
            
            status=BookingStatus.CONFIRMED,
            booking_type=BookingType.INDIVIDUAL, # Đảm bảo model có Enum này
            
            # Thông tin khách (Sửa customer_name_snapshot -> guest_name)
            guest_name="Nguyen Van A",
            guest_email="nguyenvana@example.com",
            guest_phone="0987654321"
        )

        b2 = Booking(
            booking_reference=generate_booking_reference(),
            room_id=2,
            user_id=2,
            check_in_date=datetime.now() + timedelta(days=5),
            check_out_date=datetime.now() + timedelta(days=6),
            number_of_guests=1,
            number_of_adults=1,
            number_of_children=0,
            base_price=1500000.0,
            total_price=1500000.0,
            tax_amount=150000.0,
            final_amount=1650000.0,
            status=BookingStatus.PENDING,
            booking_type=BookingType.INDIVIDUAL,
            guest_name="Tran Thi B",
            guest_email="tranthib@example.com",
            guest_phone="0912345678"
        )

        db.add(b1)
        db.add(b2)
        db.commit()
        print('✅ Đã tạo 2 booking mẫu thành công!')

    except Exception as e:
        db.rollback()
        print(f'❌ Lỗi seed data: {e}')
    finally:
        db.close()

if __name__ == "__main__":
    seed_bookings()