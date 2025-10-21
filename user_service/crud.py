from sqlalchemy.orm import Session
from typing import List, Optional
from models import User
from schemas import UserCreate, UserUpdate
from passlib.context import CryptContext
from datetime import datetime
import logging
import bcrypt
import hashlib


# Fix lỗi bcrypt thiếu __about__
if not hasattr(bcrypt, "__about__"):
    class About:
        __version__ = "4.0.1"
    bcrypt.__about__ = About()


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserCRUD:
    def get_password_hash(self, password: str) -> str:
        safe_password = hashlib.sha256(password.encode("utf-8")).hexdigest()
        return pwd_context.hash(safe_password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        safe_password = hashlib.sha256(plain_password.encode("utf-8")).hexdigest()
        return pwd_context.verify(safe_password, hashed_password)

    def create_user(self, db: Session, user: UserCreate) -> User:
        try:
            if self.get_user_by_email(db, user.email):
                raise ValueError("Email đã được sử dụng")

            if self.get_user_by_username(db, user.username):
                raise ValueError("Username đã được sử dụng")

            hashed_password = self.get_password_hash(user.password)

            db_user = User(
                email=user.email,
                username=user.username,
                full_name=user.full_name,
                phone_number=user.phone_number,
                address=user.address,
                hashed_password=hashed_password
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

    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    def get_users(self, db: Session, skip: int = 0, limit: int = 100) -> List[User]:
        return db.query(User).offset(skip).limit(limit).all()

    def get_active_users(self, db: Session) -> List[User]:
        return db.query(User).filter(User.is_active == True).all()

    def get_users_by_role(self, db: Session, role: str) -> List[User]:
        return db.query(User).filter(User.role == role).all()

    def update_user(self, db: Session, user_id: int, user_update: UserUpdate) -> Optional[User]:
        try:
            db_user = db.query(User).filter(User.id == user_id).first()
            if not db_user:
                return None

            update_data = user_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_user, field, value)

            db.commit()
            db.refresh(db_user)

            logger.info(f"Updated user: {db_user.email}")
            return db_user

        except Exception as e:
            db.rollback()
            logger.error(f"Error updating user {user_id}: {e}")
            raise e

    def delete_user(self, db: Session, user_id: int) -> bool:
        try:
            db_user = db.query(User).filter(User.id == user_id).first()
            if not db_user:
                return False

            db.delete(db_user)
            db.commit()

            logger.info(f"Deleted user: {db_user.email}")
            return True

        except Exception as e:
            db.rollback()
            logger.error(f"Error deleting user {user_id}: {e}")
            raise e

    def authenticate_user(self, db: Session, email: str, password: str) -> Optional[User]:
        user = self.get_user_by_email(db, identifier)
        if not user:
            return None

        if not self.verify_password(password, user.hashed_password):
            return None

        user.last_login = datetime.utcnow()
        db.commit()
        db.refresh(user)
        return user

    def search_users(self, db: Session, query: str) -> List[User]:
        return db.query(User).filter(
            (User.full_name.contains(query)) |
            (User.username.contains(query)) |
            (User.email.contains(query))
        ).all()

    def change_password(self, db: Session, user_id: int, current_password: str, new_password: str) -> bool:
        try:
            db_user = db.query(User).filter(User.id == user_id).first()
            if not db_user:
                return False

            if not self.verify_password(current_password, db_user.hashed_password):
                return False

            db_user.hashed_password = self.get_password_hash(new_password)
            db.commit()
            db.refresh(db_user)

            logger.info(f"Changed password for user: {db_user.email}")
            return True

        except Exception as e:
            db.rollback()
            logger.error(f"Error changing password for user {user_id}: {e}")
            raise e


user_crud = UserCRUD()
