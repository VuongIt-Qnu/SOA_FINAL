import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:Vuong19092004@localhost:3306/user_db"
)

# pool_pre_ping=True giúp tự động kết nối lại nếu MySQL bị ngắt quãng
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """Dependency để lấy database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    """Khởi tạo database - tạo bảng nếu chưa có"""
    try:
        from . import models
        models.Base.metadata.create_all(bind=engine)
        print(f"✅ Kết nối MySQL thành công tới: {DATABASE_URL.split('@')[1]}")
        print("✅ Đã khởi tạo bảng thành công!")
    except Exception as e:
        print(f"❌ Lỗi kết nối Database: {e}")
        # Gợi ý lỗi thường gặp
        if "Unknown database" in str(e):
            print("👉 GỢI Ý: Bạn chưa tạo database 'user_db'. Hãy vào MySQL Workbench chạy lệnh: CREATE DATABASE user_db;")
        elif "Access denied" in str(e):
            print("👉 GỢI Ý: Sai User hoặc Password MySQL.")
        elif "Can't connect" in str(e):
            print("👉 GỢI Ý: MySQL chưa bật hoặc sai Host/Port.")