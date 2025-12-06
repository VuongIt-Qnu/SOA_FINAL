from sqlalchemy.orm import Session
from .models import Payment, PaymentStatus, PaymentMethod
from .schemas import PaymentCreate, PaymentUpdateStatus
import uuid

class PaymentCRUD:
    def create_payment(self, db: Session, payment: PaymentCreate) -> Payment:
        # Logic giả lập: 
        # - Nếu là tiền mặt (CASH), coi như thành công ngay tại quầy.
        # - Nếu là thẻ/online, trạng thái ban đầu là PENDING chờ callback.
        
        initial_status = PaymentStatus.PENDING
        tx_id = None

        if payment.method == PaymentMethod.CASH:
            initial_status = PaymentStatus.SUCCESS
            tx_id = f"CASH-{uuid.uuid4().hex[:8].upper()}"
        else:
            # Giả lập mã giao dịch tạm thời
            tx_id = f"TX-{uuid.uuid4().hex[:12].upper()}"

        db_payment = Payment(
            booking_id=payment.booking_id,
            amount=payment.amount,
            method=payment.method,
            status=initial_status,
            transaction_id=tx_id
        )
        db.add(db_payment)
        db.commit()
        db.refresh(db_payment)
        return db_payment

    def get_payment(self, db: Session, payment_id: int):
        return db.query(Payment).filter(Payment.id == payment_id).first()

    def get_payments_by_booking(self, db: Session, booking_id: str):
        return db.query(Payment).filter(Payment.booking_id == booking_id).all()

    def update_payment_status(self, db: Session, payment_id: int, status: PaymentStatus, transaction_id: str = None):
        payment = self.get_payment(db, payment_id)
        if payment:
            payment.status = status
            if transaction_id:
                payment.transaction_id = transaction_id
            db.commit()
            db.refresh(payment)
        return payment

payment_crud = PaymentCRUD()