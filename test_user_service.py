#!/usr/bin/env python3
"""
Script test User Service
Chạy: python test_user_service.py
"""

import requests
import json
import time

# URL của User Service
BASE_URL = "http://localhost:8001"

def test_health_check():
    """Test health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_create_user():
    """Test tạo user mới"""
    print("\n👤 Testing create user...")
    user_data = {
        "email": "test@example.com",
        "username": "testuser",
        "full_name": "Nguyễn Văn A",
        "password": "password123",
        "phone_number": "0123456789",
        "address": "Hà Nội, Việt Nam"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/users/",
            json=user_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_users():
    """Test lấy danh sách users"""
    print("\n📋 Testing get users...")
    try:
        response = requests.get(f"{BASE_URL}/users/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_user_by_id(user_id=1):
    """Test lấy user theo ID"""
    print(f"\n🔍 Testing get user by ID {user_id}...")
    try:
        response = requests.get(f"{BASE_URL}/users/{user_id}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_login():
    """Test đăng nhập"""
    print("\n🔐 Testing login...")
    login_data = {
        "email": "test@example.com",
        "password": "password123"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_search_users():
    """Test tìm kiếm users"""
    print("\n🔍 Testing search users...")
    try:
        response = requests.get(f"{BASE_URL}/users/search/test")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_update_user(user_id=1):
    """Test cập nhật user"""
    print(f"\n✏️ Testing update user {user_id}...")
    update_data = {
        "full_name": "Nguyễn Văn B",
        "phone_number": "0987654321"
    }
    
    try:
        response = requests.put(
            f"{BASE_URL}/users/{user_id}",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Chạy tất cả tests"""
    print("🚀 Starting User Service Tests...")
    print("=" * 50)
    
    # Đợi service khởi động
    print("⏳ Waiting for service to start...")
    time.sleep(2)
    
    tests = [
        ("Health Check", test_health_check),
        ("Create User", test_create_user),
        ("Get Users", test_get_users),
        ("Get User by ID", test_get_user_by_id),
        ("Login", test_login),
        ("Search Users", test_search_users),
        ("Update User", test_update_user),
    ]

    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        result = test_func()
        results.append((test_name, result))
        time.sleep(1)  # Đợi giữa các test
    
    # Tổng kết
    print("\n" + "="*50)
    print("📊 TEST RESULTS:")
    print("="*50)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Summary: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("🎉 All tests passed!")
    else:
        print("⚠️ Some tests failed. Check the output above.")

if __name__ == "__main__":
    main()
