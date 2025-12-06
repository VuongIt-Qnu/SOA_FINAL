from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
import random
import string
from datetime import datetime

# Cấu hình DB (Giữ nguyên của bạn)
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:Vuong19092004@localhost:3306/booking_db"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    # SỬA: Import trực tiếp để tránh lỗi ModuleNotFoundError khi chạy seed
    from . import models 
    models.Base.metadata.create_all(bind=engine)
    print("✅ Booking Service Database initialized successfully!")

# --- BỔ SUNG CÁC HÀM HELPER ---
def generate_booking_reference():
    """Tạo mã đặt phòng: BK-YYYYMMDD-XXXX"""
    timestamp = datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"BK-{timestamp}-{random_str}"

def generate_payment_reference():
    """Tạo mã thanh toán: PAY-YYYYMMDD-XXXX"""
    timestamp = datetime.now().strftime("%Y%m%d")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
    return f"PAY-{timestamp}-{random_str}"