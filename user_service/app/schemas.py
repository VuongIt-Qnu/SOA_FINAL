from pydantic import BaseModel, Field, EmailStr, validator
from typing import Optional, List
from datetime import datetime
from .models import UserRole, UserStatus

# --- Base Schema ---
class UserBase(BaseModel):
    email: EmailStr = Field(..., description="Email của người dùng")
    full_name: str = Field(..., min_length=1, max_length=100, description="Họ và tên")
    phone: Optional[str] = Field(None, max_length=20, description="Số điện thoại")
    role: Optional[UserRole] = UserRole.CUSTOMER
    status: Optional[UserStatus] = UserStatus.ACTIVE
    tags: Optional[List[str]] = [] # Mapping JSON tags -> List Strings

# --- Create Schema ---
class UserCreate(UserBase):
    password: str = Field(..., min_length=6, description="Mật khẩu (tối thiểu 6 ký tự)")

    @validator('password')
    def validate_password(cls, v):
        if len(v) < 6:
            raise ValueError('Mật khẩu phải có ít nhất 6 ký tự')
        return v

# --- Update Schema ---
class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    phone: Optional[str] = Field(None, max_length=20)
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    tags: Optional[List[str]] = None

# --- Response Schema ---
class UserResponse(UserBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    last_login: Optional[datetime] = None

    class Config:
        from_attributes = True # Pydantic v2 (dùng orm_mode cho v1)

# --- Other Schemas ---
class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

class UserChangePassword(BaseModel):
    current_password: str
    new_password: str
    
    @validator('new_password')
    def validate_new_pw(cls, v):
        if len(v) < 6: raise ValueError("Mật khẩu mới quá ngắn")
        return v