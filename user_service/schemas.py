from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List
from datetime import datetime

class UserBase(BaseModel):
    """
    Schema cơ bản cho User - chứa các trường chung
    """
    email: EmailStr = Field(..., description="Email của người dùng")
    username: str = Field(..., min_length=3, max_length=50, description="Tên đăng nhập")
    full_name: str = Field(..., min_length=1, max_length=100, description="Họ và tên đầy đủ")
    phone_number: Optional[str] = Field(None, max_length=10, description="Số điện thoại")
    address: Optional[str] = Field(None, description="Địa chỉ")

class UserCreate(UserBase):
    """
    Schema để tạo User mới
    """
    password: str = Field(..., min_length=6, description="Mật khẩu (tối thiểu 6 ký tự)")
    
    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Mật khẩu phải có ít nhất 6 ký tự')
        return v



class UserUpdate(BaseModel):
    """
    Schema để cập nhật User
    """
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone_number: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = None
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    role: Optional[str] = Field(None, max_length=20)

class UserResponse(UserBase):
    """
    Schema để trả về thông tin User (không bao gồm password)
    """
    id: int
    is_active: bool
    is_verified: bool
    role: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None
    
    class Config:
        from_attributes = True  # Cho phép tạo từ SQLAlchemy model

class UserListResponse(BaseModel):
    """
    Schema để trả về danh sách User với phân trang
    """
    users: List[UserResponse]
    total: int
    skip: int
    limit: int

class UserLogin(BaseModel):
    """
    Schema để đăng nhập
    """
    email: EmailStr = Field(..., description="Email đăng nhập")
    password: str = Field(..., description="Mật khẩu")

class UserLoginResponse(BaseModel):
    """
    Schema để trả về kết quả đăng nhập
    """
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class UserSearch(BaseModel):
    """
    Schema để tìm kiếm User
    """
    query: str = Field(..., min_length=1, description="Từ khóa tìm kiếm")
    skip: int = Field(0, ge=0, description="Số bản ghi bỏ qua")
    limit: int = Field(10, ge=1, le=100, description="Số bản ghi trả về")

class UserChangePassword(BaseModel):
    """
    Schema để đổi mật khẩu
    """
    current_password: str = Field(..., description="Mật khẩu hiện tại")
    new_password: str = Field(..., min_length=6, description="Mật khẩu mới")
    
    @validator('new_password')
    def validate_new_password(cls, v):
        if len(v) < 6:
            raise ValueError('Mật khẩu mới phải có ít nhất 6 ký tự')
        return v