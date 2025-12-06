from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import logging

from .database import get_db, init_database
from .schemas import (
    UserCreate, UserUpdate, UserResponse,
    UserLogin, UserLoginResponse, UserChangePassword
)
from .crud import user_crud
from .models import UserRole # Import Enum để validate query param

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Identity Service",
    description="Dịch vụ quản lý người dùng và xác thực (Database riêng)",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    init_database()

# ==================== CORE ENDPOINTS ====================

@app.post("/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    try:
        return user_crud.create_user(db=db, user=user)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

@app.get("/users/", response_model=List[UserResponse])
async def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return user_crud.get_users(db=db, skip=skip, limit=limit)

@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    user = user_crud.get_user(db=db, user_id=user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users/email/{email}", response_model=UserResponse)
async def get_user_by_email(email: str, db: Session = Depends(get_db)):
    user = user_crud.get_user_by_email(db=db, email=email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user(user_id: int, user_update: UserUpdate, db: Session = Depends(get_db)):
    user = user_crud.update_user(db=db, user_id=user_id, user_update=user_update)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.delete("/users/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    success = user_crud.delete_user(db=db, user_id=user_id)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"message": "User deleted successfully"}

# ==================== SEARCH & FILTERS ====================

@app.get("/users/search/{query}", response_model=List[UserResponse])
async def search_users(query: str, db: Session = Depends(get_db)):
    """Tìm kiếm theo Tên hoặc Email"""
    return user_crud.search_users(db=db, query=query)

@app.get("/users/active/", response_model=List[UserResponse])
async def get_active_users(db: Session = Depends(get_db)):
    return user_crud.get_active_users(db=db)

@app.get("/users/role/{role}", response_model=List[UserResponse])
async def get_users_by_role(role: UserRole, db: Session = Depends(get_db)):
    """Lấy danh sách user theo Role (ADMIN, STAFF, CUSTOMER)"""
    return user_crud.get_users_by_role(db=db, role=role)

# ==================== AUTHENTICATION ====================

@app.post("/auth/login", response_model=UserLoginResponse)
async def login(user_login: UserLogin, db: Session = Depends(get_db)):
    user = user_crud.authenticate_user(db=db, email=user_login.email, password=user_login.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # Giả lập token (Thực tế nên dùng JWT Library)
    access_token = f"fake-jwt-token-{user.id}"
    
    return UserLoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=user
    )

@app.post("/auth/change-password/{user_id}")
async def change_password(
    user_id: int, 
    data: UserChangePassword, 
    db: Session = Depends(get_db)
):
    success = user_crud.change_password(
        db=db, 
        user_id=user_id, 
        current_pass=data.current_password, 
        new_pass=data.new_password
    )
    if not success:
        raise HTTPException(status_code=400, detail="Password change failed")
    return {"message": "Password updated successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)