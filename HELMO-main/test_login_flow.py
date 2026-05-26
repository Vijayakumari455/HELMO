#!/usr/bin/env python3
"""Test the login flow to verify password validation and citizen data"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

# Wait for server to start
print("⏳ Waiting for server to start...")
time.sleep(2)

print("\n" + "="*60)
print("TESTING LOGIN FLOW")
print("="*60)

# Test 1: Login with wrong password
print("\n❌ TEST 1: Login with WRONG password (should return 401)")
print("-" * 60)
response = requests.post(f"{BASE_URL}/api/citizen/login", json={
    "aadhaar": "123456789012",
    "password": "wrongpassword123"
})
print(f"Status code: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")
assert response.status_code == 401, "❌ Wrong password should return 401!"
print("✅ PASSED: Wrong password correctly rejected")

# Test 2: Login with correct password (Rajesh)
print("\n✅ TEST 2: Login with CORRECT password (Rajesh)")
print("-" * 60)
response = requests.post(f"{BASE_URL}/api/citizen/login", json={
    "aadhaar": "123456789012",
    "password": "rajesh123"
})
print(f"Status code: {response.status_code}")
response_data = response.json()
print(f"Response: {json.dumps(response_data, indent=2)}")

assert response.status_code == 200, "❌ Correct password should return 200!"
assert response_data.get("status") == "success", "❌ Status should be 'success'"
assert response_data.get("citizen"), "❌ Should return citizen data"
citizen = response_data.get("citizen", {})
print(f"\nCitizen data returned:")
print(f"  Name: {citizen.get('name')}")
print(f"  Aadhaar: {citizen.get('aadhaar')}")
print(f"  Email: {citizen.get('email')}")
print(f"  Plate: {citizen.get('plate')}")

assert citizen.get("name") == "Rajesh Kumar", f"❌ Name should be 'Rajesh Kumar', got '{citizen.get('name')}'"
print("✅ PASSED: Correct password returns citizen data")

# Test 3: Login with correct password (Priya)
print("\n✅ TEST 3: Login with CORRECT password (Priya)")
print("-" * 60)
response = requests.post(f"{BASE_URL}/api/citizen/login", json={
    "aadhaar": "987654321098",
    "password": "priya456"
})
print(f"Status code: {response.status_code}")
response_data = response.json()
print(f"Response: {json.dumps(response_data, indent=2)}")

assert response.status_code == 200, "❌ Correct password should return 200!"
assert response_data.get("status") == "success", "❌ Status should be 'success'"
assert response_data.get("citizen"), "❌ Should return citizen data"
citizen = response_data.get("citizen", {})
print(f"\nCitizen data returned:")
print(f"  Name: {citizen.get('name')}")
print(f"  Aadhaar: {citizen.get('aadhaar')}")
print(f"  Email: {citizen.get('email')}")
print(f"  Plate: {citizen.get('plate')}")

assert citizen.get("name") == "Priya Sharma", f"❌ Name should be 'Priya Sharma', got '{citizen.get('name')}'"
print("✅ PASSED: Correct password returns citizen data")

# Test 4: Verify fresh profile fetch
print("\n✅ TEST 4: Fetch fresh citizen profile from MongoDB")
print("-" * 60)
response = requests.get(f"{BASE_URL}/api/citizen/123456789012")
print(f"Status code: {response.status_code}")
response_data = response.json()
print(f"Response: {json.dumps(response_data, indent=2)}")

assert response.status_code == 200, "❌ Should return 200"
assert response_data.get("status") == "found", "❌ Status should be 'found'"
citizen = response_data.get("citizen", {})
print(f"\nCitizen data from MongoDB:")
print(f"  Name: {citizen.get('name')}")
print(f"  Aadhaar: {citizen.get('aadhar')}")
print(f"  Plate: {citizen.get('plate')}")

assert citizen.get("name") == "Rajesh Kumar", f"❌ Name should be 'Rajesh Kumar', got '{citizen.get('name')}'"
print("✅ PASSED: Fresh profile fetch works")

print("\n" + "="*60)
print("✅ ALL TESTS PASSED!")
print("="*60)
print("\nSummary:")
print("1. ✅ Wrong password returns 401 status")
print("2. ✅ Correct password returns 200 with citizen data")
print("3. ✅ Citizen names are correct (Rajesh Kumar, Priya Sharma)")
print("4. ✅ Fresh profile fetch returns correct data")
