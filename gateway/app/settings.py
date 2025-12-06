from pydantic import BaseSettings

class Settings(BaseSettings):
    SERVICE_NAME: str = "api-gateway"
    # Use localhost for local development (not Docker)
    USER_URL: str = "http://localhost:8001"
    ROOM_URL: str = "http://localhost:8002"
    BOOKING_URL: str = "http://localhost:8003"
    PAYMENT_URL: str = "http://localhost:8004"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

settings = Settings()
