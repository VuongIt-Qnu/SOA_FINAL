from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func, desc, asc
from typing import List, Optional
from datetime import datetime, timedelta
import logging

from .models import Booking, Payment, Guest, BookingHistory, BookingStatus, PaymentStatus, PaymentMethod
from .schemas import (
    BookingCreate, BookingUpdate, PaymentCreate, PaymentUpdate,
    GuestCreate, GuestUpdate, BookingSearch
)
from .database import generate_booking_reference, generate_payment_reference

logger = logging.getLogger(__name__)

class BookingCRUD:
    """CRUD operations cho Booking"""
    
    def create_booking(self, db: Session, booking: BookingCreate) -> Booking:
        """Tạo booking mới"""
        try:
            # Tạo booking reference
            booking_reference = generate_booking_reference()
            
            # Tính giá (giả sử giá cơ bản từ room_service)
            # Trong thực tế, cần gọi API room_service để lấy giá
            base_price = 2000000.0  # Giá mặc định
            nights = (booking.check_out_date - booking.check_in_date).days
            total_price = base_price * nights
            tax_amount = total_price * 0.1  # Thuế 10%
            final_amount = total_price + tax_amount
            
            db_booking = Booking(
                booking_reference=booking_reference,
                room_id=booking.room_id,
                user_id=booking.user_id,
                check_in_date=booking.check_in_date,
                check_out_date=booking.check_out_date,
                number_of_guests=booking.number_of_guests,
                number_of_adults=booking.number_of_adults,
                number_of_children=booking.number_of_children,
                base_price=base_price,
                total_price=total_price,
                tax_amount=tax_amount,
                final_amount=final_amount,
                status=BookingStatus.PENDING,
                guest_name=booking.guest_name,
                guest_email=booking.guest_email,
                guest_phone=booking.guest_phone,
                guest_notes=booking.guest_notes,
                special_requests=booking.special_requests,
                booking_type=booking.booking_type
            )
            
            db.add(db_booking)
            db.flush()  # Để lấy ID
            
            # Tạo lịch sử booking
            self._create_booking_history(
                db, db_booking.id, "status", None, "pending", 
                "Booking created", None, "System"
            )
            
            db.commit()
            db.refresh(db_booking)
            return db_booking
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating booking: {e}")
            raise e
    
    def get_booking(self, db: Session, booking_id: int) -> Optional[Booking]:
        """Lấy booking theo ID"""
        return db.query(Booking).filter(Booking.id == booking_id).first()
    
    def get_booking_by_reference(self, db: Session, booking_reference: str) -> Optional[Booking]:
        """Lấy booking theo mã đặt phòng"""
        return db.query(Booking).filter(Booking.booking_reference == booking_reference).first()
    
    def get_bookings(self, db: Session, skip: int = 0, limit: int = 100) -> List[Booking]:
        """Lấy danh sách booking"""
        return db.query(Booking).offset(skip).limit(limit).all()
    
    def get_bookings_by_user(self, db: Session, user_id: int, skip: int = 0, limit: int = 100) -> List[Booking]:
        """Lấy danh sách booking của user"""
        return db.query(Booking).filter(Booking.user_id == user_id).offset(skip).limit(limit).all()
    
    def get_bookings_by_room(self, db: Session, room_id: int, skip: int = 0, limit: int = 100) -> List[Booking]:
        """Lấy danh sách booking của phòng"""
        return db.query(Booking).filter(Booking.room_id == room_id).offset(skip).limit(limit).all()
    
    def search_bookings(self, db: Session, search_params: BookingSearch) -> List[Booking]:
        """Tìm kiếm booking"""
        query = db.query(Booking)
        
        if search_params.booking_reference:
            query = query.filter(Booking.booking_reference.ilike(f"%{search_params.booking_reference}%"))
        
        if search_params.guest_name:
            query = query.filter(Booking.guest_name.ilike(f"%{search_params.guest_name}%"))
        
        if search_params.guest_email:
            query = query.filter(Booking.guest_email.ilike(f"%{search_params.guest_email}%"))
        
        if search_params.room_id:
            query = query.filter(Booking.room_id == search_params.room_id)
        
        if search_params.user_id:
            query = query.filter(Booking.user_id == search_params.user_id)
        
        if search_params.status:
            query = query.filter(Booking.status == search_params.status)
        
        if search_params.check_in_from:
            query = query.filter(Booking.check_in_date >= search_params.check_in_from)
        
        if search_params.check_in_to:
            query = query.filter(Booking.check_in_date <= search_params.check_in_to)
        
        if search_params.check_out_from:
            query = query.filter(Booking.check_out_date >= search_params.check_out_from)
        
        if search_params.check_out_to:
            query = query.filter(Booking.check_out_date <= search_params.check_out_to)
        
        return query.offset(search_params.skip).limit(search_params.limit).all()
    
    def update_booking(self, db: Session, booking_id: int, booking_update: BookingUpdate) -> Optional[Booking]:
        """Cập nhật booking"""
        try:
            db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not db_booking:
                return None
            
            # Lưu giá trị cũ để tạo history
            old_values = {}
            for field, value in booking_update.dict(exclude_unset=True).items():
                old_values[field] = getattr(db_booking, field)
                setattr(db_booking, field, value)
            
            # Tạo lịch sử thay đổi
            for field, old_value in old_values.items():
                new_value = getattr(db_booking, field)
                if old_value != new_value:
                    self._create_booking_history(
                        db, booking_id, field, str(old_value), str(new_value),
                        f"Updated {field}", None, "System"
                    )
            
            db.commit()
            db.refresh(db_booking)
            return db_booking
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating booking {booking_id}: {e}")
            raise e
    
    def delete_booking(self, db: Session, booking_id: int) -> bool:
        """Xóa booking"""
        try:
            db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not db_booking:
                return False
            
            db.delete(db_booking)
            db.commit()
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting booking {booking_id}: {e}")
            raise e
    
    def update_booking_status(self, db: Session, booking_id: int, status: BookingStatus, 
                            reason: str = None, changed_by: int = None, changed_by_name: str = None) -> Optional[Booking]:
        """Cập nhật trạng thái booking"""
        try:
            db_booking = db.query(Booking).filter(Booking.id == booking_id).first()
            if not db_booking:
                return None
            
            old_status = db_booking.status
            db_booking.status = status
            
            # Cập nhật thời gian xác nhận/hủy
            if status == BookingStatus.CONFIRMED:
                db_booking.confirmed_at = datetime.now()
            elif status == BookingStatus.CANCELLED:
                db_booking.cancelled_at = datetime.now()
            
            # Tạo lịch sử thay đổi
            self._create_booking_history(
                db, booking_id, "status", old_status.value, status.value,
                reason or f"Status changed to {status.value}", changed_by, changed_by_name
            )
            
            db.commit()
            db.refresh(db_booking)
            return db_booking
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating booking status {booking_id}: {e}")
            raise e
    
    def check_room_availability(self, db: Session, room_id: int, check_in: datetime, check_out: datetime) -> bool:
        """Kiểm tra phòng có sẵn"""
        conflicting_bookings = db.query(Booking).filter(
            Booking.room_id == room_id,
            Booking.status.in_([BookingStatus.CONFIRMED, BookingStatus.CHECKED_IN]),
            Booking.check_in_date < check_out,
            Booking.check_out_date > check_in
        ).first()
        
        return conflicting_bookings is None
    
    def get_booking_statistics(self, db: Session) -> dict:
        """Lấy thống kê booking"""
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
        
        # Tỷ lệ hủy
        total_bookings = stats['total_bookings']
        cancelled_bookings = stats['cancelled_bookings']
        stats['cancellation_rate'] = (cancelled_bookings / total_bookings * 100) if total_bookings > 0 else 0
        
        return stats
    
    def _create_booking_history(self, db: Session, booking_id: int, field_name: str, 
                              old_value: str, new_value: str, reason: str = None,
                              changed_by: int = None, changed_by_name: str = None):
        """Tạo lịch sử thay đổi booking"""
        history = BookingHistory(
            booking_id=booking_id,
            field_name=field_name,
            old_value=old_value,
            new_value=new_value,
            change_reason=reason,
            changed_by=changed_by,
            changed_by_name=changed_by_name
        )
        db.add(history)

class PaymentCRUD:
    """CRUD operations cho Payment"""
    
    def create_payment(self, db: Session, payment: PaymentCreate) -> Payment:
        """Tạo payment mới"""
        try:
            payment_reference = generate_payment_reference()
            
            db_payment = Payment(
                booking_id=payment.booking_id,
                payment_reference=payment_reference,
                amount=payment.amount,
                payment_method=payment.payment_method,
                payment_status=PaymentStatus.PENDING
            )
            
            db.add(db_payment)
            db.commit()
            db.refresh(db_payment)
            return db_payment
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating payment: {e}")
            raise e
    
    def get_payment(self, db: Session, payment_id: int) -> Optional[Payment]:
        """Lấy payment theo ID"""
        return db.query(Payment).filter(Payment.id == payment_id).first()
    
    def get_payments_by_booking(self, db: Session, booking_id: int) -> List[Payment]:
        """Lấy danh sách payment của booking"""
        return db.query(Payment).filter(Payment.booking_id == booking_id).all()
    
    def update_payment(self, db: Session, payment_id: int, payment_update: PaymentUpdate) -> Optional[Payment]:
        """Cập nhật payment"""
        try:
            db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
            if not db_payment:
                return None
            
            for field, value in payment_update.dict(exclude_unset=True).items():
                setattr(db_payment, field, value)
            
            # Cập nhật thời gian thanh toán nếu status = PAID
            if payment_update.payment_status == PaymentStatus.PAID:
                db_payment.paid_at = datetime.now()
            
            db.commit()
            db.refresh(db_payment)
            return db_payment
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating payment {payment_id}: {e}")
            raise e
    
    def process_payment(self, db: Session, payment_id: int, transaction_id: str = None, 
                       gateway_response: str = None) -> Optional[Payment]:
        """Xử lý thanh toán"""
        try:
            db_payment = db.query(Payment).filter(Payment.id == payment_id).first()
            if not db_payment:
                return None
            
            db_payment.payment_status = PaymentStatus.PAID
            db_payment.transaction_id = transaction_id
            db_payment.gateway_response = gateway_response
            db_payment.paid_at = datetime.now()
            
            # Cập nhật trạng thái booking nếu payment thành công
            booking = db.query(Booking).filter(Booking.id == db_payment.booking_id).first()
            if booking and booking.status == BookingStatus.PENDING:
                booking.status = BookingStatus.CONFIRMED
                booking.confirmed_at = datetime.now()
            
            db.commit()
            db.refresh(db_payment)
            return db_payment
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error processing payment {payment_id}: {e}")
            raise e

class GuestCRUD:
    """CRUD operations cho Guest"""
    
    def create_guest(self, db: Session, guest: GuestCreate) -> Guest:
        """Tạo guest mới"""
        try:
            db_guest = Guest(**guest.dict())
            db.add(db_guest)
            db.commit()
            db.refresh(db_guest)
            return db_guest
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error creating guest: {e}")
            raise e
    
    def get_guest(self, db: Session, guest_id: int) -> Optional[Guest]:
        """Lấy guest theo ID"""
        return db.query(Guest).filter(Guest.id == guest_id).first()
    
    def get_guests_by_booking(self, db: Session, booking_id: int) -> List[Guest]:
        """Lấy danh sách guest của booking"""
        return db.query(Guest).filter(Guest.booking_id == booking_id).all()
    
    def update_guest(self, db: Session, guest_id: int, guest_update: GuestUpdate) -> Optional[Guest]:
        """Cập nhật guest"""
        try:
            db_guest = db.query(Guest).filter(Guest.id == guest_id).first()
            if not db_guest:
                return None
            
            for field, value in guest_update.dict(exclude_unset=True).items():
                setattr(db_guest, field, value)
            
            db.commit()
            db.refresh(db_guest)
            return db_guest
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error updating guest {guest_id}: {e}")
            raise e
    
    def delete_guest(self, db: Session, guest_id: int) -> bool:
        """Xóa guest"""
        try:
            db_guest = db.query(Guest).filter(Guest.id == guest_id).first()
            if not db_guest:
                return False
            
            db.delete(db_guest)
            db.commit()
            return True
            
        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting guest {guest_id}: {e}")
            raise e

# Khởi tạo các CRUD instances
booking_crud = BookingCRUD()
payment_crud = PaymentCRUD()
guest_crud = GuestCRUD()
