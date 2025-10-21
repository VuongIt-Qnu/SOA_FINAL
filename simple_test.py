import requests

# Test tạo user
response = requests.post("http://localhost:8001/users/", json={
    "email": "demo@example.com",
    "username": "demo",
    "full_name": "Demo User",
    "password": "123456"
})

print("Create User:", response.json())

# Test lấy users
response = requests.get("http://localhost:8001/users/")
print("Get Users:", response.json())
