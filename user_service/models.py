from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

# Tạo base class cho tất cả models
Base = declarative_base()

class User(Base):
    """
    Model User - Bảng người dùng trong hệ thống
    """
    __tablename__ = "users"  # Tên bảng trong database
    
    # Các trường chính
    id = Column(Integer, primary_key=True, index=True)  # Khóa chính, tự động tăng
    email = Column(String(255), unique=True, index=True, nullable=False)  # Email duy nhất
    username = Column(String(50), unique=True, index=True, nullable=False)  # Tên đăng nhập duy nhất
    full_name = Column(String(100), nullable=False)  # Họ và tên đầy đủ
    hashed_password = Column(String(255), nullable=False)  # Mật khẩu đã được mã hóa
    
    # Thông tin bổ sung
    phone_number = Column(String(20), nullable=True)  # Số điện thoại
    address = Column(Text, nullable=True)  # Địa chỉ
    
    # Trạng thái tài khoản
    is_active = Column(Boolean, default=True, nullable=False)  # Tài khoản có hoạt động không
    is_verified = Column(Boolean, default=False, nullable=False)  # Email đã được xác thực chưa
    role = Column(String(20), default="user", nullable=False)  # Vai trò: user, admin, staff
    
    # Timestamps - Thời gian tạo và cập nhật
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # Thời gian tạo
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())  # Thời gian cập nhật
    last_login = Column(DateTime(timezone=True), nullable=True)  # Lần đăng nhập cuối
    
    def __repr__(self):
        """
        Hàm hiển thị thông tin User khi in ra console
        """
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"
    
    def to_dict(self):
        """
        Chuyển đổi User object thành dictionary
        """
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "full_name": self.full_name,
            "phone_number": self.phone_number,
            "address": self.address,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "role": self.role,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None
        }
