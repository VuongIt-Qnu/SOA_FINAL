from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List

from .database import get_db, init_database
from .schemas import PaymentCreate, PaymentResponse, PaymentUpdateStatus
from .crud import payment_crud
from .models import PaymentStatus

app = FastAPI(
    title="Payment Service",
    description="Dịch vụ thanh toán (Database riêng)",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    init_database()

# ==================== ENDPOINTS ====================

@app.post("/payments/", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED)
async def create_payment(payment: PaymentCreate, db: Session = Depends(get_db)):
    """
    Tạo yêu cầu thanh toán.
    - Nếu CASH: Trả về SUCCESS ngay.
    - Nếu Online: Trả về PENDING + Transaction ID (để redirect sang cổng thanh toán).
    """
    # TODO: Gọi API Booking Service để kiểm tra Booking có tồn tại và số tiền có khớp không
    # payment.booking_id -> GET http://booking-service/bookings/{id}
    return payment_crud.create_payment(db, payment)

@app.get("/payments/{payment_id}", response_model=PaymentResponse)
async def get_payment_detail(payment_id: int, db: Session = Depends(get_db)):
    payment = payment_crud.get_payment(db, payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    return payment

@app.get("/payments/booking/{booking_id}", response_model=List[PaymentResponse])
async def get_payments_by_booking(booking_id: str, db: Session = Depends(get_db)):
    """Xem lịch sử thanh toán của một Booking"""
    return payment_crud.get_payments_by_booking(db, booking_id)

@app.post("/payments/webhook/ipn", response_model=PaymentResponse)
async def payment_webhook_ipn(
    payment_id: int, 
    update_data: PaymentUpdateStatus, 
    db: Session = Depends(get_db)
):
    """
    Giả lập IPN (Instant Payment Notification) từ cổng thanh toán (VNPAY/Stripe).
    Cổng thanh toán sẽ gọi vào đây để báo kết quả giao dịch.
    """
    payment = payment_crud.update_payment_status(
        db, 
        payment_id, 
        update_data.status, 
        update_data.transaction_id
    )
    if not payment:
        raise HTTPException(status_code=404, detail="Payment transaction not found")
    
    # TODO: Nếu status == SUCCESS -> Bắn Event/API sang Booking Service 
    # để cập nhật trạng thái Booking thành CONFIRMED
    
    return payment

if __name__ == "__main__":
    import uvicorn
    # Chạy trên port 8004
    uvicorn.run(app, host="0.0.0.0", port=8004)