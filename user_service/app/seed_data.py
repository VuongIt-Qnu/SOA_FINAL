# seed_data.py
import logging
from .database import SessionLocal, init_database
from .models import User, UserRole, UserStatus
from .crud import user_crud

# Cấu hình log để dễ theo dõi
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_users():
    """
    Hàm khởi tạo dữ liệu mẫu cho bảng Users
    """
    # 1. Đảm bảo bảng đã được tạo
    init_database()
    
    db = SessionLocal()
    try:
        logger.info("---------- BẮT ĐẦU SEED DATA ----------")
        
        # 2. Xóa dữ liệu cũ để tránh lỗi Duplicate Entry
        # Lưu ý: Chỉ dùng cho môi trường Dev/Test
        deleted_rows = db.query(User).delete()
        db.commit()
        logger.info(f"Đã xóa sạch {deleted_rows} user cũ.")

        # 3. Tạo password hash chung (Mật khẩu: 123456)
        # Sử dụng hàm tiện ích từ UserCRUD để đảm bảo đúng thuật toán Bcrypt
        common_password_hash = user_crud.get_password_hash("123456")

        # 4. Danh sách dữ liệu mẫu
        users = [
            # --- ADMIN ---
            User(
                email="admin@hotel.com",
                password_hash=common_password_hash,
                full_name="Quản Trị Viên Hệ Thống",
                phone="0909000001",
                role=UserRole.ADMIN,
                status=UserStatus.ACTIVE,
                tags=["ADMIN", "ROOT", "IT_DEPT"]
            ),
            
            # --- STAFF (Nhân viên lễ tân) ---
            User(
                email="staff@hotel.com",
                password_hash=common_password_hash,
                full_name="Nguyễn Văn Lễ Tân",
                phone="0909000002",
                role=UserRole.STAFF,
                status=UserStatus.ACTIVE,
                tags=["SHIFT_MORNING", "RECEPTION"]
            ),
            
            # --- CUSTOMER (Khách VIP) ---
            User(
                email="vip@gmail.com",
                password_hash=common_password_hash,
                full_name="Trần Thị VIP",
                phone="0912345678",
                role=UserRole.CUSTOMER,
                status=UserStatus.ACTIVE,
                tags=["VIP", "LOYAL_CUSTOMER", "HIGH_SPENDING"]
            ),
            
            # --- CUSTOMER (Khách Thường) ---
            User(
                email="customer@gmail.com",
                password_hash=common_password_hash,
                full_name="Lê Văn Khách",
                phone="0987654321",
                role=UserRole.CUSTOMER,
                status=UserStatus.ACTIVE,
                tags=["NEW_USER"]
            ),

            # --- CUSTOMER (Bị khóa) ---
            User(
                email="banned@gmail.com",
                password_hash=common_password_hash,
                full_name="Khách Hàng Xấu",
                phone="0113113113",
                role=UserRole.CUSTOMER,
                status=UserStatus.BANNED,
                tags=["BLACKLIST", "DAMAGED_PROPERTY"]
            ),
        ]

        # 5. Lưu vào Database
        db.add_all(users)
        db.commit()
        
        logger.info(f"✅ Đã tạo thành công {len(users)} user mẫu!")
        logger.info("---------------------------------------")

    except Exception as e:
        logger.error(f"❌ Lỗi khi seed data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_users()