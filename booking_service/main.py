
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
from datetime import datetime

from database import get_db, init_database, create_sample_data
from models import Booking, Payment, Guest, BookingStatus, PaymentStatus, PaymentMethod
from schemas import (
    BookingCreate, BookingUpdate, BookingResponse, BookingListResponse,
    PaymentCreate, PaymentUpdate, PaymentResponse,
    GuestCreate, GuestUpdate, GuestResponse,
    BookingSearch, BookingStatusUpdate, BookingCancellation,
    CheckInRequest, CheckOutRequest, BookingStatistics,
    RoomAvailabilityCheck, RoomAvailabilityResponse,
    BookingPriceCalculation, BookingPriceResponse,
    QuickBookingCreate, QuickBookingResponse
)
from crud import booking_crud, payment_crud, guest_crud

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
    # Tạo dữ liệu mẫu cho testing
    # create_sample_data()

@app.get("/")
async def root():
    """
    Endpoint kiểm tra trạng thái service
    """
    return {
        "message": "Booking Service đang hoạt động",
        "status": "healthy",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """
    Endpoint kiểm tra sức khỏe service
    """
    return {"status": "healthy", "service": "booking_service"}

# ==================== BOOKING ENDPOINTS ====================

@app.post("/bookings/", response_model=BookingResponse, status_code=status.HTTP_201_CREATED)
async def create_booking(booking: BookingCreate, db: Session = Depends(get_db)):
    """
    Tạo Booking mới
    """
    try:
        # Kiểm tra phòng có sẵn
        if not booking_crud.check_room_availability(db, booking.room_id, booking.check_in_date, booking.check_out_date):
            raise HTTPException(
                status_code=400, 
                detail="Phòng không có sẵn trong khoảng thời gian này"
            )
        
        db_booking = booking_crud.create_booking(db=db, booking=booking)
        return db_booking
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo booking")

@app.get("/bookings/", response_model=List[BookingResponse])
async def get_bookings(
    skip: int = Query(0, ge=0, description="Số bản ghi bỏ qua"),
    limit: int = Query(100, ge=1, le=100, description="Số bản ghi trả về"),
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách Booking với phân trang
    """
    try:
        bookings = booking_crud.get_bookings(db=db, skip=skip, limit=limit)
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách booking")

@app.get("/bookings/{booking_id}", response_model=BookingResponse)
async def get_booking(booking_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin Booking theo ID
    """
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin booking")

@app.get("/bookings/reference/{booking_reference}", response_model=BookingResponse)
async def get_booking_by_reference(booking_reference: str, db: Session = Depends(get_db)):
    """
    Lấy thông tin Booking theo mã đặt phòng
    """
    try:
        booking = booking_crud.get_booking_by_reference(db=db, booking_reference=booking_reference)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking với mã này")
        return booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting booking by reference {booking_reference}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin booking")

@app.put("/bookings/{booking_id}", response_model=BookingResponse)
async def update_booking(
    booking_id: int, 
    booking_update: BookingUpdate, 
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin Booking
    """
    try:
        db_booking = booking_crud.update_booking(db=db, booking_id=booking_id, booking_update=booking_update)
        if db_booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return db_booking
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật booking")

@app.delete("/bookings/{booking_id}")
async def delete_booking(booking_id: int, db: Session = Depends(get_db)):
    """
    Xóa Booking
    """
    try:
        success = booking_crud.delete_booking(db=db, booking_id=booking_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        return {"message": "Xóa booking thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi xóa booking")

# ==================== SEARCH & FILTER ENDPOINTS ====================

@app.post("/bookings/search", response_model=List[BookingResponse])
async def search_bookings(search_params: BookingSearch, db: Session = Depends(get_db)):
    """
    Tìm kiếm Booking theo nhiều tiêu chí
    """
    try:
        bookings = booking_crud.search_bookings(db=db, search_params=search_params)
        return bookings
    except Exception as e:
        logger.error(f"Error searching bookings: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tìm kiếm booking")

@app.get("/bookings/user/{user_id}", response_model=List[BookingResponse])
async def get_bookings_by_user(
    user_id: int,
    skip: int = Query(0, ge=0, description="Số bản ghi bỏ qua"),
    limit: int = Query(100, ge=1, le=100, description="Số bản ghi trả về"),
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách Booking của user
    """
    try:
        bookings = booking_crud.get_bookings_by_user(db=db, user_id=user_id, skip=skip, limit=limit)
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings by user: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách booking của user")

@app.get("/bookings/room/{room_id}", response_model=List[BookingResponse])
async def get_bookings_by_room(
    room_id: int,
    skip: int = Query(0, ge=0, description="Số bản ghi bỏ qua"),
    limit: int = Query(100, ge=1, le=100, description="Số bản ghi trả về"),
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách Booking của phòng
    """
    try:
        bookings = booking_crud.get_bookings_by_room(db=db, room_id=room_id, skip=skip, limit=limit)
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings by room: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách booking của phòng")

@app.get("/bookings/status/{status}", response_model=List[BookingResponse])
async def get_bookings_by_status(status: BookingStatus, db: Session = Depends(get_db)):
    """
    Lấy danh sách Booking theo trạng thái
    """
    try:
        bookings = db.query(Booking).filter(Booking.status == status).all()
        return bookings
    except Exception as e:
        logger.error(f"Error getting bookings by status: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách booking theo trạng thái")

# ==================== BOOKING MANAGEMENT ENDPOINTS ====================

@app.put("/bookings/{booking_id}/status", response_model=BookingResponse)
async def update_booking_status(
    booking_id: int,
    status_update: BookingStatusUpdate,
    db: Session = Depends(get_db)
):
    """
    Cập nhật trạng thái booking
    """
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
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật trạng thái booking")

@app.post("/bookings/{booking_id}/cancel")
async def cancel_booking(
    booking_id: int,
    cancellation: BookingCancellation,
    db: Session = Depends(get_db)
):
    """
    Hủy booking
    """
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        
        if not booking.can_cancel:
            raise HTTPException(status_code=400, detail="Không thể hủy booking này")
        
        # Cập nhật trạng thái
        booking_crud.update_booking_status(
            db=db, 
            booking_id=booking_id, 
            status=BookingStatus.CANCELLED,
            reason=cancellation.reason
        )
        
        return {"message": "Hủy booking thành công", "refund_amount": cancellation.refund_amount}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error cancelling booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi hủy booking")

@app.post("/bookings/{booking_id}/check-in")
async def check_in_booking(
    booking_id: int,
    check_in_request: CheckInRequest,
    db: Session = Depends(get_db)
):
    """
    Check-in booking
    """
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        
        if booking.status != BookingStatus.CONFIRMED:
            raise HTTPException(status_code=400, detail="Chỉ có thể check-in booking đã được xác nhận")
        
        # Cập nhật trạng thái và thời gian check-in
        booking_crud.update_booking_status(
            db=db, 
            booking_id=booking_id, 
            status=BookingStatus.CHECKED_IN,
            reason="Customer checked in"
        )
        
        # Cập nhật thời gian check-in thực tế
        booking_update = BookingUpdate(
            actual_check_in=check_in_request.actual_check_in or datetime.now(),
            early_check_in=check_in_request.early_check_in,
            internal_notes=check_in_request.notes
        )
        booking_crud.update_booking(db=db, booking_id=booking_id, booking_update=booking_update)
        
        return {"message": "Check-in thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking in booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi check-in")

@app.post("/bookings/{booking_id}/check-out")
async def check_out_booking(
    booking_id: int,
    check_out_request: CheckOutRequest,
    db: Session = Depends(get_db)
):
    """
    Check-out booking
    """
    try:
        booking = booking_crud.get_booking(db=db, booking_id=booking_id)
        if booking is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy booking")
        
        if booking.status != BookingStatus.CHECKED_IN:
            raise HTTPException(status_code=400, detail="Chỉ có thể check-out booking đã check-in")
        
        # Cập nhật trạng thái và thời gian check-out
        booking_crud.update_booking_status(
            db=db, 
            booking_id=booking_id, 
            status=BookingStatus.CHECKED_OUT,
            reason="Customer checked out"
        )
        
        # Cập nhật thời gian check-out thực tế
        booking_update = BookingUpdate(
            actual_check_out=check_out_request.actual_check_out or datetime.now(),
            late_check_out=check_out_request.late_check_out,
            internal_notes=check_out_request.notes
        )
        booking_crud.update_booking(db=db, booking_id=booking_id, booking_update=booking_update)
        
        return {"message": "Check-out thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking out booking {booking_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi check-out")

# ==================== PAYMENT ENDPOINTS ====================

@app.post("/payments/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    """
    Tạo Payment mới
    """
    try:
        db_payment = payment_crud.create_payment(db=db, payment=payment)
        return db_payment
    except Exception as e:
        logger.error(f"Error creating payment: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo payment")

@app.get("/payments/{payment_id}", response_model=PaymentResponse)
async def get_payment(payment_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin Payment theo ID
    """
    try:
        payment = payment_crud.get_payment(db=db, payment_id=payment_id)
        if payment is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy payment")
        return payment
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting payment {payment_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin payment")

@app.get("/bookings/{booking_id}/payments", response_model=List[PaymentResponse])
async def get_payments_by_booking(booking_id: int, db: Session = Depends(get_db)):
    """
    Lấy danh sách Payment của booking
    """
    try:
        payments = payment_crud.get_payments_by_booking(db=db, booking_id=booking_id)
        return payments
    except Exception as e:
        logger.error(f"Error getting payments by booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách payment")

@app.put("/payments/{payment_id}/process")
async def process_payment(
    payment_id: int,
    transaction_id: str = None,
    gateway_response: str = None,
    db: Session = Depends(get_db)
):
    """
    Xử lý thanh toán
    """
    try:
        db_payment = payment_crud.process_payment(
            db=db, 
            payment_id=payment_id, 
            transaction_id=transaction_id,
            gateway_response=gateway_response
        )
        if db_payment is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy payment")
        return {"message": "Thanh toán thành công", "payment": db_payment}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing payment {payment_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi xử lý thanh toán")

# ==================== GUEST ENDPOINTS ====================

@app.post("/guests/", response_model=GuestResponse, status_code=status.HTTP_201_CREATED)
async def create_guest(guest: GuestCreate, db: Session = Depends(get_db)):
    """
    Tạo Guest mới
    """
    try:
        db_guest = guest_crud.create_guest(db=db, guest=guest)
        return db_guest
    except Exception as e:
        logger.error(f"Error creating guest: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo guest")

@app.get("/guests/{guest_id}", response_model=GuestResponse)
async def get_guest(guest_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin Guest theo ID
    """
    try:
        guest = guest_crud.get_guest(db=db, guest_id=guest_id)
        if guest is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy guest")
        return guest
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting guest {guest_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin guest")

@app.get("/bookings/{booking_id}/guests", response_model=List[GuestResponse])
async def get_guests_by_booking(booking_id: int, db: Session = Depends(get_db)):
    """
    Lấy danh sách Guest của booking
    """
    try:
        guests = guest_crud.get_guests_by_booking(db=db, booking_id=booking_id)
        return guests
    except Exception as e:
        logger.error(f"Error getting guests by booking: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách guest")

@app.put("/guests/{guest_id}", response_model=GuestResponse)
async def update_guest(
    guest_id: int, 
    guest_update: GuestUpdate, 
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin Guest
    """
    try:
        db_guest = guest_crud.update_guest(db=db, guest_id=guest_id, guest_update=guest_update)
        if db_guest is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy guest")
        return db_guest
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating guest {guest_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật guest")

@app.delete("/guests/{guest_id}")
async def delete_guest(guest_id: int, db: Session = Depends(get_db)):
    """
    Xóa Guest
    """
    try:
        success = guest_crud.delete_guest(db=db, guest_id=guest_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy guest")
        return {"message": "Xóa guest thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting guest {guest_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi xóa guest")

# ==================== AVAILABILITY & PRICING ENDPOINTS ====================

@app.post("/rooms/availability", response_model=RoomAvailabilityResponse)
async def check_room_availability(
    availability_check: RoomAvailabilityCheck,
    db: Session = Depends(get_db)
):
    """
    Kiểm tra phòng có sẵn
    """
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
        raise HTTPException(status_code=500, detail="Lỗi server khi kiểm tra tính khả dụng phòng")

# ==================== QUICK BOOKING ENDPOINT ====================

@app.post("/bookings/quick", response_model=QuickBookingResponse)
async def quick_booking(
    quick_booking: QuickBookingCreate,
    db: Session = Depends(get_db)
):
    """
    Tạo booking nhanh với thanh toán
    """
    try:
        # Kiểm tra phòng có sẵn
        if not booking_crud.check_room_availability(
            db, quick_booking.room_id, quick_booking.check_in_date, quick_booking.check_out_date
        ):
            raise HTTPException(status_code=400, detail="Phòng không có sẵn")
        
        # Tạo booking
        booking_data = BookingCreate(
            room_id=quick_booking.room_id,
            user_id=quick_booking.user_id,
            check_in_date=quick_booking.check_in_date,
            check_out_date=quick_booking.check_out_date,
            number_of_guests=quick_booking.number_of_guests,
            number_of_adults=quick_booking.number_of_guests,
            number_of_children=0,
            guest_name=quick_booking.guest_name,
            guest_email=quick_booking.guest_email,
            guest_phone=quick_booking.guest_phone
        )
        
        db_booking = booking_crud.create_booking(db=db, booking=booking_data)
        
        # Tạo payment
        payment_data = PaymentCreate(
            booking_id=db_booking.id,
            amount=db_booking.final_amount,
            payment_method=quick_booking.payment_method
        )
        
        db_payment = payment_crud.create_payment(db=db, payment=payment_data)
        
        # Auto confirm nếu được yêu cầu
        if quick_booking.auto_confirm:
            booking_crud.update_booking_status(
                db=db, booking_id=db_booking.id, status=BookingStatus.CONFIRMED
            )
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

# ==================== STATISTICS & REPORTS ENDPOINTS ====================

@app.get("/statistics", response_model=BookingStatistics)
async def get_booking_statistics(db: Session = Depends(get_db)):
    """
    Lấy thống kê booking
    """
    try:
        stats = booking_crud.get_booking_statistics(db=db)
        return BookingStatistics(**stats)
    except Exception as e:
        logger.error(f"Error getting booking statistics: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thống kê booking")

# ==================== UTILITY ENDPOINTS ====================

@app.get("/statuses/", response_model=List[str])
async def get_booking_statuses():
    """
    Lấy danh sách các trạng thái booking
    """
    return [status.value for status in BookingStatus]

@app.get("/payment-methods/", response_model=List[str])
async def get_payment_methods():
    """
    Lấy danh sách các phương thức thanh toán
    """
    return [method.value for method in PaymentMethod]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
