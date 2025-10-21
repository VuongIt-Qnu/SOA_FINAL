from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import logging

from database import get_db, init_database
from models import User
from schemas import (
    UserCreate, UserUpdate, UserResponse, UserListResponse,
    UserLogin, UserLoginResponse, UserSearch, UserChangePassword
)
from crud import user_crud

# Cấu hình logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Tạo FastAPI app
app = FastAPI(
    title="User Service",
    description="Dịch vụ quản lý người dùng trong hệ thống khách sạn",
    version="1.0.0"
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Khởi tạo database khi start app
@app.on_event("startup")
async def startup_event():
    init_database()

@app.get("/")
async def root():
    """
    Endpoint kiểm tra trạng thái service
    """
    return {
        "message": "User Service đang hoạt động",
        "status": "healthy",
        "version": "1.0.0"
    }
# xóa
@app.get("/health")
async def health_check():
    """
    Endpoint kiểm tra sức khỏe service
    """
    return {"status": "healthy", "service": "user_service"}

# ==================== USER ENDPOINTS ====================

@app.post("/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """
    Tạo User mới
    """
    try:
        db_user = user_crud.create_user(db=db, user=user)
        return db_user
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tạo user")

@app.get("/users/", response_model=List[UserResponse])
async def get_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Lấy danh sách User với phân trang
    """
    try:
        users = user_crud.get_users(db=db, skip=skip, limit=limit)
        return users
    except Exception as e:
        logger.error(f"Error getting users: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách user")

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    """
    Lấy thông tin User theo ID
    """
    try:
        user = user_crud.get_user(db=db, user_id=user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy user")
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin user")

@app.get("/users/email/{email}", response_model=UserResponse)
async def get_user_by_email(email: str, db: Session = Depends(get_db)):
    """
    Lấy thông tin User theo email
    """
    try:
        user = user_crud.get_user_by_email(db=db, email=email)
        if user is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy user với email này")
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user by email {email}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy thông tin user")

@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int, 
    user_update: UserUpdate, 
    db: Session = Depends(get_db)
):
    """
    Cập nhật thông tin User
    """
    try:
        db_user = user_crud.update_user(db=db, user_id=user_id, user_update=user_update)
        if db_user is None:
            raise HTTPException(status_code=404, detail="Không tìm thấy user")
        return db_user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi cập nhật user")

@app.delete("/users/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    """
    Xóa User
    """
    try:
        success = user_crud.delete_user(db=db, user_id=user_id)
        if not success:
            raise HTTPException(status_code=404, detail="Không tìm thấy user")
        return {"message": "Xóa user thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting user {user_id}: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi xóa user")

@app.get("/users/search/{query}", response_model=List[UserResponse])
async def search_users(query: str, db: Session = Depends(get_db)):
    """
    Tìm kiếm User theo tên, username hoặc email
    """
    try:
        users = user_crud.search_users(db=db, query=query)
        return users
    except Exception as e:
        logger.error(f"Error searching users: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi tìm kiếm user")

# ==================== AUTHENTICATION ENDPOINTS ====================

@app.post("/auth/login", response_model=UserLoginResponse)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    """
    Đăng nhập User
    """
    try:
        user = user_crud.authenticate_user(
            db=db, 
            email=user_login.email, 
            password=user_login.password
        )
        if not user:
            raise HTTPException(
                status_code=401, 
                detail="Email hoặc mật khẩu không đúng"
            )
        
        # Tạo access token (đơn giản, trong thực tế nên dùng JWT)
        access_token = f"token_{user.id}_{user.email}"
        
        return UserLoginResponse(
            access_token=access_token,
            token_type="bearer",
            user=user
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during login: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi đăng nhập")

@app.post("/auth/change-password/{user_id}")
async def change_password(
    user_id: int,
    password_data: UserChangePassword,
    db: Session = Depends(get_db)
):
    """
    Đổi mật khẩu
    """
    try:
        success = user_crud.change_password(
            db=db,
            user_id=user_id,
            current_password=password_data.current_password,
            new_password=password_data.new_password
        )
        if not success:
            raise HTTPException(
                status_code=400, 
                detail="Mật khẩu hiện tại không đúng hoặc user không tồn tại"
            )
        return {"message": "Đổi mật khẩu thành công"}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error changing password: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi đổi mật khẩu")

# ==================== UTILITY ENDPOINTS ====================

@app.get("/users/active/", response_model=List[UserResponse])
async def get_active_users(db: Session = Depends(get_db)):
    """
    Lấy danh sách User đang hoạt động
    """
    try:
        users = user_crud.get_active_users(db=db)
        return users
    except Exception as e:
        logger.error(f"Error getting active users: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách user hoạt động")

@app.get("/users/role/{role}", response_model=List[UserResponse])
async def get_users_by_role(role: str, db: Session = Depends(get_db)):
    """
    Lấy danh sách User theo vai trò
    """
    try:
        users = user_crud.get_users_by_role(db=db, role=role)
        return users
    except Exception as e:
        logger.error(f"Error getting users by role: {e}")
        raise HTTPException(status_code=500, detail="Lỗi server khi lấy danh sách user theo vai trò")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)