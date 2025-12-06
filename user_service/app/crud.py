from sqlalchemy.orm import Session
from typing import List, Optional
from .models import User, UserStatus, UserRole
from .schemas import UserCreate, UserUpdate
from passlib.context import CryptContext
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class UserCRUD:
    def get_password_hash(self, password: str) -> str:
        return pwd_context.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    def create_user(self, db: Session, user: UserCreate) -> User:
        try:
            if self.get_user_by_email(db, user.email):
                raise ValueError("Email đã được sử dụng")

            hashed_pw = self.get_password_hash(user.password)

            db_user = User(
                email=user.email,
                full_name=user.full_name,
                phone=user.phone,
                password_hash=hashed_pw,
                role=user.role,
                status=user.status,
                tags=user.tags # SQLAlchemy sẽ tự convert List -> JSON
            )

            db.add(db_user)
            db.commit()
            db.refresh(db_user)
            
            logger.info(f"Created new user: {user.email}")
            return db_user

        except Exception as e:
            db.rollback()
            logger.error(f"Error creating user: {e}")
            raise e

    def get_user(self, db: Session, user_id: int) -> Optional[User]:
        return db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()

    def get_users(self, db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        return db.query(User).offset(skip).limit(limit).all()

    def get_active_users(self, db: Session) -> List[User]:
        return db.query(User).filter(User.status == UserStatus.ACTIVE).all()

    def get_users_by_role(self, db: Session, role: UserRole) -> List[User]:
        return db.query(User).filter(User.role == role).all()

    def update_user(self, db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
        try:
            db_user = db.query(User).filter(User.id == user_id).first()
            if not db_user:
                return None

            update_data = user_update.model_dump(exclude_unset=True) # Pydantic v2 uses model_dump
            
            for field, value in update_data.items():
                setattr(db_user, field, value)

            db.commit()
            db.refresh(db_user)
            return db_user
        except Exception as e:
            db.rollback()
            raise e

    def delete_user(self, db: Session, user_id: int) -> bool:
        try:
            db_user = db.query(User).filter(User.id == user_id).first()
            if not db_user: return False
            db.delete(db_user)
            db.commit()
            return True
        except Exception:
            db.rollback()
            return False

    def authenticate_user(self, db: Session, email: str, password: str) -> Optional[User]:
        user = self.get_user_by_email(db, email)
        if not user:
            return None
        if not self.verify_password(password, user.password_hash):
            return None
        
        user.last_login = datetime.utcnow()
        db.commit()
        return user

    def search_users(self, db: Session, query: str) -> List[User]:
        # Tìm theo Tên hoặc Email (bỏ username)
        return db.query(User).filter(
            (User.full_name.contains(query)) |
            (User.email.contains(query))
        ).all()
    
    def change_password(self, db: Session, user_id: int, current_pass: str, new_pass: str) -> bool:
        user = self.get_user(db, user_id)
        if not user: return False
        
        if not self.verify_password(current_pass, user.password_hash):
            return False
            
        user.password_hash = self.get_password_hash(new_pass)
        db.commit()
        return True

user_crud = UserCRUD()