import requests
import json

BASE_URL = "http://127.0.0.1:5000"
AADHAAR = "1234 5678 9012"

print("\n=== Testing Citizen API Endpoints ===\n")

# Test 1: Get citizen profile
print("1. Testing GET /api/citizen/<aadhaar>")
print(f"   Fetching profile for Aadhaar: {AADHAAR}")
try:
    response = requests.get(f"{BASE_URL}/api/citizen/{AADHAAR}")
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Response: {json.dumps(data, indent=4)}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 2: Save/update citizen profile
print("\n2. Testing POST /api/citizen/save")
save_data = {
    "name": "Test Updated Name",
    "aadhar": AADHAAR,
    "email": "test@example.com",
    "mobile": "+91-9876543210",
    "panid": "ABCDE1234F",
    "plate": "TN05AT7024"
}
print(f"   Sending: {json.dumps(save_data, indent=4)}")
try:
    response = requests.post(
        f"{BASE_URL}/api/citizen/save",
        json=save_data,
        headers={"Content-Type": "application/json"}
    )
    print(f"   Status: {response.status_code}")
    data = response.json()
    print(f"   Response: {json.dumps(data, indent=4)}")
except Exception as e:
    print(f"   ERROR: {e}")

# Test 3: Verify save worked
print("\n3. Verifying save - fetching profile again")
try:
    response = requests.get(f"{BASE_URL}/api/citizen/{AADHAAR}")
    print(f"   Status: {response.status_code}")
    data = response.json()
    if data.get("status") == "found":
        citizen = data.get("citizen", {})
        print(f"   Name: {citizen.get('name')}")
        print(f"   Email: {citizen.get('email')}")
        print(f"   Phone: {citizen.get('phone')}")
        print(f"   PAN: {citizen.get('pan')}")
except Exception as e:
    print(f"   ERROR: {e}")

print("\n=== Test Complete ===\n")
