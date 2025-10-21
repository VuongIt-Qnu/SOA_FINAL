#!/usr/bin/env python3
"""
Script test Room Service
Chạy: python test_room_service.py
"""

import requests
import json
import time
from datetime import datetime, timedelta

# URL của Room Service
BASE_URL = "http://localhost:8002"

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

def test_create_room():
    """Test tạo room mới"""
    print("\n🏨 Testing create room...")
    room_data = {
        "name": "Phòng Deluxe 101",
        "room_number": "101",
        "description": "Phòng deluxe với view thành phố",
        "room_type": "deluxe",
        "floor_number": 1,
        "capacity": 2,
        "bed_type": "king",
        "price_per_night": 1500000,
        "price_per_hour": 200000,
        "amenities": "WiFi, TV, Mini bar, Air conditioning",
        "size_sqm": 35.5,
        "view_type": "city",
        "smoking_allowed": False,
        "pet_friendly": True
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/rooms/",
            json=room_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_create_multiple_rooms():
    """Test tạo nhiều phòng"""
    print("\n🏨 Testing create multiple rooms...")
    rooms_data = [
        {
            "name": "Phòng Single 102",
            "room_number": "102",
            "description": "Phòng đơn tiết kiệm",
            "room_type": "single",
            "floor_number": 1,
            "capacity": 1,
            "bed_type": "single",
            "price_per_night": 800000,
            "amenities": "WiFi, TV, Air conditioning",
            "size_sqm": 20.0,
            "view_type": "garden"
        },
        {
            "name": "Phòng Suite 201",
            "room_number": "201",
            "description": "Phòng suite cao cấp",
            "room_type": "suite",
            "floor_number": 2,
            "capacity": 4,
            "bed_type": "king",
            "price_per_night": 3000000,
            "amenities": "WiFi, TV, Mini bar, Air conditioning, Balcony",
            "size_sqm": 60.0,
            "view_type": "ocean",
            "smoking_allowed": True
        }
    ]
    
    results = []
    for room_data in rooms_data:
        try:
            response = requests.post(
                f"{BASE_URL}/rooms/",
                json=room_data,
                headers={"Content-Type": "application/json"}
            )
            print(f"Room {room_data['room_number']}: Status {response.status_code}")
            results.append(response.status_code == 201)
        except Exception as e:
            print(f"❌ Error creating room {room_data['room_number']}: {e}")
            results.append(False)
    
    return all(results)

def test_get_rooms():
    """Test lấy danh sách rooms"""
    print("\n📋 Testing get rooms...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_room_by_id(room_id=1):
    """Test lấy room theo ID"""
    print(f"\n🔍 Testing get room by ID {room_id}...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/{room_id}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_room_by_number(room_number="101"):
    """Test lấy room theo số phòng"""
    print(f"\n🔍 Testing get room by number {room_number}...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/number/{room_number}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_search_rooms():
    """Test tìm kiếm rooms"""
    print("\n🔍 Testing search rooms...")
    search_data = {
        "query": "deluxe",
        "min_price": 1000000,
        "max_price": 2000000,
        "capacity": 2,
        "available_only": True,
        "skip": 0,
        "limit": 10
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/rooms/search",
            json=search_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_available_rooms():
    """Test lấy phòng có sẵn"""
    print("\n✅ Testing get available rooms...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/available/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_rooms_by_type():
    """Test lấy phòng theo loại"""
    print("\n🏷️ Testing get rooms by type...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/type/deluxe")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_update_room(room_id=1):
    """Test cập nhật room"""
    print(f"\n✏️ Testing update room {room_id}...")
    update_data = {
        "name": "Phòng Deluxe 101 - Updated",
        "description": "Phòng deluxe với view thành phố - đã cập nhật",
        "price_per_night": 1800000
    }
    
    try:
        response = requests.put(
            f"{BASE_URL}/rooms/{room_id}",
            json=update_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_update_room_status(room_id=1):
    """Test cập nhật trạng thái phòng"""
    print(f"\n🔄 Testing update room status {room_id}...")
    status_data = {
        "status": "maintenance",
        "reason": "Bảo trì định kỳ"
    }
    
    try:
        response = requests.put(
            f"{BASE_URL}/rooms/{room_id}/status",
            json=status_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_update_room_price(room_id=1):
    """Test cập nhật giá phòng"""
    print(f"\n💰 Testing update room price {room_id}...")
    price_data = {
        "price_per_night": 2000000,
        "reason": "Tăng giá theo mùa"
    }
    
    try:
        response = requests.put(
            f"{BASE_URL}/rooms/{room_id}/price",
            json=price_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_check_room_availability(room_id=1):
    """Test kiểm tra tính khả dụng phòng"""
    print(f"\n📅 Testing check room availability {room_id}...")
    check_in = datetime.now() + timedelta(days=1)
    check_out = datetime.now() + timedelta(days=3)
    
    availability_data = {
        "room_id": room_id,
        "check_in_date": check_in.isoformat(),
        "check_out_date": check_out.isoformat()
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/rooms/{room_id}/availability",
            json=availability_data,
            headers={"Content-Type": "application/json"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_room_statistics():
    """Test lấy thống kê phòng"""
    print("\n📊 Testing get room statistics...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/statistics")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_room_types():
    """Test lấy danh sách loại phòng"""
    print("\n🏷️ Testing get room types...")
    try:
        response = requests.get(f"{BASE_URL}/rooms/types/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Chạy tất cả tests"""
    print("🚀 Starting Room Service Tests...")
    print("=" * 50)
    
    # Đợi service khởi động
    print("⏳ Waiting for service to start...")
    time.sleep(2)
    
    tests = [
        ("Health Check", test_health_check),
        ("Create Room", test_create_room),
        ("Create Multiple Rooms", test_create_multiple_rooms),
        ("Get Rooms", test_get_rooms),
        ("Get Room by ID", test_get_room_by_id),
        ("Get Room by Number", test_get_room_by_number),
        ("Search Rooms", test_search_rooms),
        ("Get Available Rooms", test_get_available_rooms),
        ("Get Rooms by Type", test_get_rooms_by_type),
        ("Update Room", test_update_room),
        ("Update Room Status", test_update_room_status),
        ("Update Room Price", test_update_room_price),
        ("Check Room Availability", test_check_room_availability),
        ("Get Room Statistics", test_get_room_statistics),
        ("Get Room Types", test_get_room_types),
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
