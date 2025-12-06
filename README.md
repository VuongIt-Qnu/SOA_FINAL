-----Khởi động các MySQL containers:
docker compose down
docker compose up -d --build
docker compose up
-----kiểm tra contianer:
docker ps

-----thêm csdl:
# bước đầu vào mysql thêm các database 
# create database <user_db><room_db>,...>
cd name_service
python -m app.seed_data

---chạy từng cổng:

# Cú pháp: python -m uvicorn <tên_thư_mục>.<tên_file>:app --reload --port <cổng>
python -m uvicorn app.main:app --reload --port 8001
python -m uvicorn app.main:app --reload --port 8002
python -m uvicorn app.main:app --reload --port 8003
python -m uvicorn app.main:app --reload --port 8004


cd gateway
python -m uvicorn app.main:app --reload --port 8000
