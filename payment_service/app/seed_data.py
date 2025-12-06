# payment_service/seed_data.py
import logging
import uuid
from decimal import Decimal
from .database import SessionLocal, init_database
from .models import Payment, PaymentMethod, PaymentStatus

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_payments():
    init_database()
    db = SessionLocal()
    try:
        logger.info("--- BẮT ĐẦU SEED PAYMENT SERVICE ---")

        # 1. Xóa dữ liệu cũ
        db.query(Payment).delete()
        db.commit()

        # 2. Tạo dữ liệu mẫu
        # Lưu ý: booking_id ở đây nên khớp với booking_id trong Booking Service nếu muốn test tích hợp.
        # Ở đây tôi dùng UUID ngẫu nhiên minh họa.
        
        payments = [
            # Thanh toán thành công bằng thẻ
            Payment(
                booking_id=str(uuid.uuid4()), # Giả lập 1 booking nào đó
                amount=Decimal(1500000),
                method=PaymentMethod.CREDIT_CARD,
                status=PaymentStatus.SUCCESS,
                transaction_id="TX_STRIPE_123456789"
            ),
            # Thanh toán tiền mặt tại quầy
            Payment(
                booking_id=str(uuid.uuid4()),
                amount=Decimal(500000),
                method=PaymentMethod.CASH,
                status=PaymentStatus.SUCCESS,
                transaction_id="TX_CASH_001"
            ),
            # Thanh toán thất bại (Lỗi thẻ)
            Payment(
                booking_id=str(uuid.uuid4()),
                amount=Decimal(3600000),
                method=PaymentMethod.E_WALLET,
                status=PaymentStatus.FAILED,
                transaction_id="TX_MOMO_ERR_002"
            ),
             # Đang chờ thanh toán (Pending)
            Payment(
                booking_id=str(uuid.uuid4()),
                amount=Decimal(2000000),
                method=PaymentMethod.TRANSFER,
                status=PaymentStatus.PENDING,
                transaction_id=None
            )
        ]

        db.add_all(payments)
        db.commit()
        logger.info(f"✅ Đã tạo {len(payments)} giao dịch thanh toán mẫu!")

    except Exception as e:
        logger.error(f"❌ Lỗi seed data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_payments()