from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
from datetime import datetime

# ==================== IMPORT TƯƠNG ĐỐI (QUAN TRỌNG) ====================
from .database import get_db, init_database
from .models import Booking, Payment, Guest, BookingStatus, PaymentStatus, PaymentMethod
from .schemas import (
    # Booking
    BookingCreate, BookingUpdate, BookingResponse, BookingListResponse,
    BookingSearch, BookingStatusUpdate, BookingCancellation,
    
    # Payment
    PaymentCreate, PaymentUpdate, PaymentResponse,
    
    # Guest
    GuestCreate, GuestUpdate, GuestResponse,
    
    # Operations
    CheckInRequest, CheckOutRequest,
    
    # Advanced Features (Đã thêm ở Bước 1)
    BookingStatistics,
    RoomAvailabilityCheck, RoomAvailabilityResponse,
    # BookingPriceCalculation, BookingPriceResponse, # (Bỏ comment nếu dùng)
    QuickBookingCreate, QuickBookingResponse
)
from .crud import booking_crud, payment_crud, guest_crud

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Tạo FastAPI app
app = FastAPI(
    title="Booking Service",
    description="Dịch vụ quản lý đặt phòng trong hệ thống khách sạn",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo database khi start app
@app.on_event("startup")
async def startup_event():
    init_database()

@app.get("/")
async def root():
    return {
        "message": "Booking Service đang hoạt động",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "booking_service"}

# ==================== BOOKING ENDPOINTS ====================

@app.post("/bookings/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    try:
        # Kiểm tra phòng có sẵn
        if not booking_crud.check_room_availability(db, booking.room_id, booking.check_in_date, booking.check_out_date):
            raise HTTPException(status_code=400, detail="Phòng không có sẵn trong khoảng thời gian này")
        
        db_booking = booking_crud.create_booking(db=db, booking=booking)
        return db_booking
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo booking")

@app.get("/bookings/", response_model=BookingListResponse) # Dùng schema bọc kết quả
async def get_bookings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    try:
        # Lấy danh sách
        bookings = booking_crud.get_bookings(db=db, skip=skip, limit=limit)
        # Đếm tổng số (Giả sử crud chưa có hàm count, ta đếm tạm hoặc cần viết thêm hàm count)
        total = db.query(Booking).count() 
        
        # Trả về theo cấu trúc BookingListResponse
        return {
            "bookings": bookings,
            "total": total,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        logger.error(f"Error getting bookings: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách booking")

@app.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking(booking_id: int, db: Session = Depends(get_db)):
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/bookings/reference/{booking_reference}", response_model=BookingResponse)
async def get_booking_by_reference(booking_reference: str, db: Session = Depends(get_db)):
    try:
        booking = booking_crud.get_booking_by_reference(db=db, booking_reference=booking_reference)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking với mã này")
        return booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting booking by reference {booking_reference}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.put("/bookings/{booking_id}", response_model=BookingResponse)
async def update_booking(booking_id: int, booking_update: BookingUpdate, db: Session = Depends(get_db)):
    try:
        db_booking = booking_crud.update_booking(db=db, booking_id=booking_id, booking_update=booking_update)
        if db_booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return db_booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.delete("/bookings/{booking_id}")
async def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    try:
        success = booking_crud.delete_booking(db=db, booking_id=booking_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return {"message": "Xóa booking thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

# ==================== SEARCH & FILTER ENDPOINTS ====================

@app.post("/bookings/search", response_model=List[BookingResponse])
async def search_bookings(search_params: BookingSearch, db: Session = Depends(get_db)):
    try:
        bookings = booking_crud.search_bookings(db=db, search_params=search_params)
        return bookings
    except Exception as e:
        logger.error(f"Error searching bookings: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tìm kiếm booking")

@app.get("/bookings/user/{user_id}", response_model=List[BookingResponse])
async def get_bookings_by_user(user_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    try:
        bookings = booking_crud.get_bookings_by_user(db=db, user_id=user_id, skip=skip, limit=limit)
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings by user: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/bookings/room/{room_id}", response_model=List[BookingResponse])
async def get_bookings_by_room(room_id: int, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    try:
        bookings = booking_crud.get_bookings_by_room(db=db, room_id=room_id, skip=skip, limit=limit)
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings by room: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/bookings/status/{status}", response_model=List[BookingResponse])
async def get_bookings_by_status(status: BookingStatus, db: Session = Depends(get_db)):
    try:
        bookings = db.query(Booking).filter(Booking.status == status).all()
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings by status: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

# ==================== BOOKING MANAGEMENT (Status, Check-in/out) ====================

@app.put("/bookings/{booking_id}/status", response_model=BookingResponse)
async def update_booking_status(booking_id: int, status_update: BookingStatusUpdate, db: Session = Depends(get_db)):
    try:
        db_booking = booking_crud.update_booking_status(
            db=db, 
            booking_id=booking_id, 
            status=status_update.status,
            reason=status_update.reason
        )
        if db_booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return db_booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating booking status {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.post("/bookings/{booking_id}/cancel")
async def cancel_booking(booking_id: int, cancellation: BookingCancellation, db: Session = Depends(get_db)):
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        
        # Logic can_cancel nên được cài đặt trong model hoặc crud
        # if not booking.can_cancel: ...
        
        booking_crud.update_booking_status(
            db=db, 
            booking_id=booking_id, 
            status=BookingStatus.CANCELLED,
            reason=cancellation.reason
        )
        return {"message": "Hủy booking thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.post("/bookings/{booking_id}/check-in")
async def check_in_booking(booking_id: int, check_in_request: CheckInRequest, db: Session = Depends(get_db)):
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        
        if booking.status != BookingStatus.CONFIRMED:
            raise HTTPException(status_code=400, detail="Chỉ check-in booking đã xác nhận")
        
        booking_crud.update_booking_status(
            db=db, booking_id=booking_id, status=BookingStatus.CHECKED_IN, reason="Check-in"
        )
        # Có thể thêm logic update actual_check_in vào đây nếu Model hỗ trợ
        
        return {"message": "Check-in thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking in {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.post("/bookings/{booking_id}/check-out")
async def check_out_booking(booking_id: int, check_out_request: CheckOutRequest, db: Session = Depends(get_db)):
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        
        if booking.status != BookingStatus.CHECKED_IN:
            raise HTTPException(status_code=400, detail="Chỉ check-out booking đã check-in")
        
        booking_crud.update_booking_status(
            db=db, booking_id=booking_id, status=BookingStatus.CHECKED_OUT, reason="Check-out"
        )
        return {"message": "Check-out thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking out {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

# ==================== PAYMENT ENDPOINTS ====================

@app.post("/payments/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    try:
        db_payment = payment_crud.create_payment(db=db, payment=payment)
        return db_payment
    except Exception as e:
        logger.error(f"Error creating payment: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo payment")

@app.get("/payments/{payment_id}", response_model=PaymentResponse)
async def get_payment(payment_id: int, db: Session = Depends(get_db)):
    try:
        payment = payment_crud.get_payment(db=db, payment_id=payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy payment")
        return payment
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting payment {payment_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/bookings/{booking_id}/payments", response_model=List[PaymentResponse])
async def get_payments_by_booking(booking_id: int, db: Session = Depends(get_db)):
    try:
        payments = payment_crud.get_payments_by_booking(db=db, booking_id=booking_id)
        return payments
    except Exception as e:
        logger.error(f"Error getting payments by booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.put("/payments/{payment_id}/process")
async def process_payment(payment_id: int, transaction_id: str = None, gateway_response: str = None, db: Session = Depends(get_db)):
    try:
        db_payment = payment_crud.process_payment(
            db=db, payment_id=payment_id, transaction_id=transaction_id, gateway_response=gateway_response
        )
        if db_payment is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy payment")
        return {"message": "Thanh toán thành công", "payment": db_payment}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing payment {payment_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

# ==================== GUEST ENDPOINTS ====================

@app.post("/guests/", response_model=GuestResponse, status_code=status.HTTP_201_CREATED)
async def create_guest(guest: GuestCreate, db: Session = Depends(get_db)):
    try:
        db_guest = guest_crud.create_guest(db=db, guest=guest)
        return db_guest
    except Exception as e:
        logger.error(f"Error creating guest: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/guests/{guest_id}", response_model=GuestResponse)
async def get_guest(guest_id: int, db: Session = Depends(get_db)):
    try:
        guest = guest_crud.get_guest(db=db, guest_id=guest_id)
        if guest is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy guest")
        return guest
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting guest {guest_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/bookings/{booking_id}/guests", response_model=List[GuestResponse])
async def get_guests_by_booking(booking_id: int, db: Session = Depends(get_db)):
    try:
        guests = guest_crud.get_guests_by_booking(db=db, booking_id=booking_id)
        return guests
    except Exception as e:
        logger.error(f"Error getting guests by booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.put("/guests/{guest_id}", response_model=GuestResponse)
async def update_guest(guest_id: int, guest_update: GuestUpdate, db: Session = Depends(get_db)):
    try:
        db_guest = guest_crud.update_guest(db=db, guest_id=guest_id, guest_update=guest_update)
        if db_guest is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy guest")
        return db_guest
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating guest {guest_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.delete("/guests/{guest_id}")
async def delete_guest(guest_id: int, db: Session = Depends(get_db)):
    try:
        success = guest_crud.delete_guest(db=db, guest_id=guest_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy guest")
        return {"message": "Xóa guest thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting guest {guest_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

# ==================== ADVANCED ENDPOINTS (AVAILABILITY, QUICK BOOKING, STATS) ====================

@app.post("/rooms/availability", response_model=RoomAvailabilityResponse)
async def check_room_availability(availability_check: RoomAvailabilityCheck, db: Session = Depends(get_db)):
    try:
        is_available = booking_crud.check_room_availability(
            db=db,
            room_id=availability_check.room_id,
            check_in=availability_check.check_in_date,
            check_out=availability_check.check_out_date
        )
        
        nights = (availability_check.check_out_date - availability_check.check_in_date).days
        
        return RoomAvailabilityResponse(
            room_id=availability_check.room_id,
            available=is_available,
            check_in_date=availability_check.check_in_date,
            check_out_date=availability_check.check_out_date,
            number_of_guests=availability_check.number_of_guests,
            nights_count=nights,
            message="Phòng có sẵn" if is_available else "Phòng không có sẵn"
        )
    except Exception as e:
        logger.error(f"Error checking room availability: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.post("/bookings/quick", response_model=QuickBookingResponse)
async def quick_booking(quick_booking: QuickBookingCreate, db: Session = Depends(get_db)):
    try:
        # Check phòng
        if not booking_crud.check_room_availability(
            db, quick_booking.room_id, quick_booking.check_in_date, quick_booking.check_out_date
        ):
            raise HTTPException(status_code=400, detail="Phòng không có sẵn")
        
        # 1. Tạo Booking
        # Lưu ý: Cần map dữ liệu từ QuickBookingCreate sang BookingCreate
        # Ở đây ta phải tạo GuestCreate trước
        guest_data = GuestCreate(
            full_name=quick_booking.guest_name,
            is_primary=True
        )
        
        booking_data = BookingCreate(
            room_id=quick_booking.room_id,
            check_in_date=quick_booking.check_in_date,
            check_out_date=quick_booking.check_out_date,
            guest_count=quick_booking.number_of_guests,
            guests=[guest_data], # List guest
            user_id=quick_booking.user_id,
            # Các trường bổ sung (nếu model hỗ trợ)
            guest_name=quick_booking.guest_name,
            guest_email=quick_booking.guest_email,
            guest_phone=quick_booking.guest_phone
        )
        
        db_booking = booking_crud.create_booking(db=db, booking=booking_data)
        
        # 2. Tạo Payment
        payment_data = PaymentCreate(
            booking_id=db_booking.id,
            amount=db_booking.final_amount, # Giả sử booking có trường này sau khi tạo
            payment_method=quick_booking.payment_method
        )
        db_payment = payment_crud.create_payment(db=db, payment=payment_data)
        
        # 3. Auto confirm
        if quick_booking.auto_confirm:
            booking_crud.update_booking_status(db=db, booking_id=db_booking.id, status=BookingStatus.CONFIRMED)
            payment_crud.process_payment(db=db, payment_id=db_payment.id)
        
        return QuickBookingResponse(
            booking=db_booking,
            payment=db_payment,
            message="Booking nhanh thành công"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in quick booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo booking nhanh")

@app.get("/statistics", response_model=BookingStatistics)
async def get_booking_statistics(db: Session = Depends(get_db)):
    try:
        stats = booking_crud.get_booking_statistics(db=db)
        return BookingStatistics(**stats)
    except Exception as e:
        logger.error(f"Error getting booking statistics: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server")

@app.get("/statuses/", response_model=List[str])
async def get_booking_statuses():
    return [status.value for status in BookingStatus]

@app.get("/payment-methods/", response_model=List[str])
async def get_payment_methods():
    return [method.value for method in PaymentMethod]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)