from fastapi import FastAPI
from room_service.main import app as room_app
from user_service.main import app as user_app
from booking_service.main import app as booking_app

app = FastAPI(title="Hotel Management API Gateway")

# Gắn các service vào đường dẫn riêng
app.mount("/rooms", room_app)
app.mount("/users", user_app)
app.mount("/bookings", booking_app)

@app.get("/")
def root():
    return {"message": "Welcome to Hotel Management System Gateway (port 8000)"}
