# app/settings.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL = "mysql+pymysql://root:Vuong19092004@localhost:3306/payment_db?charset=utf8mb4"
    HOST: str = "0.0.0.0"
    PORT: int = 8004

settings = Settings()

