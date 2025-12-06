from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Kết nối tới SQLite (File room_service.db)
# Trong thực tế thay bằng: "mysql+pymysql://user:pass@localhost/db_room"
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:Vuong19092004@localhost:3306/room_db"
)

engine = create_engine(DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()

def get_db():
    """Dependency injection cho FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_database():
    """Tạo bảng nếu chưa tồn tại"""
    from . import models as models
    models.Base.metadata.create_all(bind=engine)
    print("✅ Room Service Database initialized successfully!")