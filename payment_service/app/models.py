from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, Enum as SQLAlchemyEnum
from sqlalchemy.sql import func
from .database import Base
import enum

# Enum khớp với SQL: ENUM('CASH', 'CREDIT_CARD', 'TRANSFER', 'E_WALLET')
class PaymentMethod(str, enum.Enum):
    CASH = "CASH"
    CREDIT_CARD = "CREDIT_CARD"
    TRANSFER = "TRANSFER"
    E_WALLET = "E_WALLET"

# Enum khớp với SQL: ENUM('PENDING', 'SUCCESS', 'FAILED')
class PaymentStatus(str, enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    
    # Logical Reference tới Booking Service (CHAR 36)
    booking_id = Column(String(36), nullable=False, index=True)
    
    amount = Column(DECIMAL(15, 2), nullable=False)
    
    method = Column(SQLAlchemyEnum(PaymentMethod), nullable=False)
    
    status = Column(SQLAlchemyEnum(PaymentStatus), default=PaymentStatus.PENDING)
    
    transaction_id = Column(String(100), nullable=True) # Mã từ Stripe/VNPAY
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())