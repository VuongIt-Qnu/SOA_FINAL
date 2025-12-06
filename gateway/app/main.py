# api-gateway/app/main.py
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, JSONResponse
import httpx
from .settings import settings 

app = FastAPI(title="API Gateway")

# Hàm chuyển tiếp request (Proxy)
async def forward_request(service_url: str, path: str, method: str, headers: dict, body=None):
    # Dùng AsyncClient để gọi API
    async with httpx.AsyncClient() as client:
        # Xóa host header cũ để tránh lỗi xung đột
        headers.pop("host", None)
        headers.pop("content-length", None)
        
        target_url = f"{service_url}/{path}"
        
        try:
            response = await client.request(
                method=method,
                url=target_url,
                headers=headers,
                json=body,
                timeout=30.0 # Tăng timeout lên nếu máy chậm
            )
            # Trả về kết quả y hệt service con trả về
            try:
                content = response.json()
            except:
                content = response.text
            
            return JSONResponse(content=content, status_code=response.status_code)
            
        except httpx.ConnectError:
            # Lỗi này nghĩa là Gateway không tìm thấy Service con
            raise HTTPException(status_code=503, detail=f"Không thể kết nối tới service: {service_url}")
        except httpx.TimeoutException:
            raise HTTPException(status_code=504, detail=f"Timeout khi kết nối tới service: {service_url}")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

# Serve UI tĩnh
app.mount("/ui", StaticFiles(directory="ui", html=True), name="ui")

@app.get("/")
async def root():
    return RedirectResponse(url="/ui/login.html")


@app.get("/health")
def health():
    return {"gateway": "ok", "services": ["user", "booking", "room", "payment"]}

# --- ROUTING ---

@app.api_route("/users/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_users(path: str, request: Request):
    # Dùng settings.USER_URL thay vì biến os.getenv
    body = None
    if request.method in ["POST", "PUT"]:
        try:
            body = await request.json()
        except:
            body = None
    
    headers = dict(request.headers)
    return await forward_request(settings.USER_URL, f"users/{path}", request.method, headers, body)

@app.api_route("/rooms/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_rooms(path: str, request: Request):
    body = None
    if request.method in ["POST", "PUT"]:
        try:
            body = await request.json()
        except:
            body = None
    
    headers = dict(request.headers)
    return await forward_request(settings.ROOM_URL, f"rooms/{path}", request.method, headers, body)

@app.api_route("/bookings/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_bookings(path: str, request: Request):
    body = None
    if request.method in ["POST", "PUT"]:
        try:
            body = await request.json()
        except:
            body = None
    
    headers = dict(request.headers)
    return await forward_request(settings.BOOKING_URL, f"bookings/{path}", request.method, headers, body)

@app.api_route("/payments/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def proxy_payments(path: str, request: Request):
    body = None
    if request.method in ["POST", "PUT"]:
        try:
            body = await request.json()
        except:
            body = None
    
    headers = dict(request.headers)
    return await forward_request(settings.PAYMENT_URL, f"payments/{path}", request.method, headers, body)