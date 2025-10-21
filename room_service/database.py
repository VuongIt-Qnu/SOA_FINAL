# from sqlalchemy import create_engine
# from sqlalchemy.ext.declarative import declarative_base
# from sqlalchemy.orm import sessionmaker
# import os
# from typing import Generator

# # URL kết nối database - có thể override bằng biến môi trường
# DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./room_service.db")

# # Tạo engine kết nối database
# engine = create_engine(
#     DATABASE_URL,
#     connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
# )

# # Tạo session factory
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# # Tạo base class cho models
# Base = declarative_base()

# def get_db() -> Generator:
#     """
#     Dependency để lấy database session
#     Sử dụng trong FastAPI endpoints
#     """
#     db = SessionLocal()
#     try:
#         yield db
#     finally:
#         db.close()

# def create_tables():
#     """
#     Tạo tất cả các bảng trong database
#     """
#     from models import Base
#     Base.metadata.create_all(bind=engine)

# def drop_tables():
#     """
#     Xóa tất cả các bảng trong database
#     """
#     from models import Base
#     Base.metadata.drop_all(bind=engine)

# def init_database():
#     """
#     Khởi tạo database - tạo bảng nếu chưa có
#     """
#     create_tables()
#     print("✅ Room Service Database initialized successfully!")

# # Khởi tạo database khi import module
# if __name__ == "__main__":
#     init_database()

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from typing import Generator

# URL kết nối database - có thể override bằng biến môi trường
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./room_service.db")

# Tạo engine kết nối database
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Tạo session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Tạo base class cho models
Base = declarative_base()

def get_db() -> Generator:
    """
    Dependency để lấy database session
    Sử dụng trong FastAPI endpoints
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_tables():
    """
    Tạo tất cả các bảng trong database
    """
    from models import Base
    Base.metadata.create_all(bind=engine)

def drop_tables():
    """
    Xóa tất cả các bảng trong database
    """
    from models import Base
    Base.metadata.drop_all(bind=engine)

def init_database():
    """
    Khởi tạo database - tạo bảng nếu chưa có
    """
    create_tables()
    print("✅ Room Service Database initialized successfully!")

# Khởi tạo database khi import module
if __name__ == "__main__":
    init_database()