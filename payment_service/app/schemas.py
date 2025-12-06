from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from decimal import Decimal
from .models import PaymentMethod, PaymentStatus

class PaymentBase(BaseModel):
    booking_id: str = Field(..., min_length=36, max_length=36, description="UUID của Booking")
    amount: Decimal = Field(..., gt=0, description="Số tiền thanh toán")
    method: PaymentMethod

class PaymentCreate(PaymentBase):
    pass

class PaymentUpdateStatus(BaseModel):
    status: PaymentStatus
    transaction_id: Optional[str] = None # Cập nhật mã giao dịch nếu có

class PaymentResponse(PaymentBase):
    id: int
    status: PaymentStatus
    transaction_id: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True