import enum
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Boolean, Text, JSON, Enum as SQLAlchemyEnum
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"         # Quản trị
    STAFF = "STAFF"         # Nhân Viên
    CUSTOMER = "CUSTOMER"   # khách hàng

class UserStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"       # Hoạt động bình thường
    INACTIVE = "INACTIVE"   # Chưa kích hoạt email
    BANNED = "BANNED"       # Bị khóa

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    
    # Bỏ username, dùng email làm định danh duy nhất
    email = Column(String(255), unique=True, index=True, nullable=False)
    
    password_hash = Column(String(255), nullable=False)
    
    full_name = Column(String(255), nullable=False) # Tên hiển thị chính
    
    phone = Column(String(20), nullable=True)
    
    role = Column(SQLAlchemyEnum(UserRole), default=UserRole.CUSTOMER, nullable=False)
    
    status = Column(SQLAlchemyEnum(UserStatus), default=UserStatus.ACTIVE, nullable=False)
    
    # Tags: Lưu danh sách nhãn ["VIP", "NEW"] - Quan trọng
    tags = Column(JSON, nullable=True)
    
    # Refresh Token (Optional - nếu muốn lưu trực tiếp trong bảng user, 
    # nhưng thiết kế chuẩn nên tách bảng tokens riêng như SQL trước đó)
    # refresh_token = Column(String(500), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    # Helper method để xem user có phải admin không
    @property
    def is_admin(self):
        return self.role == UserRole.ADMIN

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"