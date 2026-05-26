import requests
import json

BASE_URL = "http://127.0.0.1:5000"

print("\n" + "="*70)
print("TESTING ACTUAL PASSWORD AUTHENTICATION")
print("="*70 + "\n")

# Test 1: Login with correct password for Rajesh Kumar
print("Test 1: Login with correct password - Rajesh Kumar")
print("  Aadhaar: 123456789012")
print("  Password: rajesh123")

response = requests.post(
    f"{BASE_URL}/api/citizen/login",
    json={
        "aadhaar": "123456789012",
        "password": "rajesh123"
    }
)
data = response.json()
print(f"  Status Code: {response.status_code}")
print(f"  Response: {json.dumps(data, indent=4)}")

if data.get("status") == "success":
    print("  ✅ LOGIN SUCCESSFUL\n")
else:
    print("  ❌ LOGIN FAILED\n")

# Test 2: Login with incorrect password
print("Test 2: Login with WRONG password - Rajesh Kumar")
print("  Aadhaar: 123456789012")
print("  Password: wrongpassword")

response = requests.post(
    f"{BASE_URL}/api/citizen/login",
    json={
        "aadhaar": "123456789012",
        "password": "wrongpassword"
    }
)
data = response.json()
print(f"  Status Code: {response.status_code}")
print(f"  Response: {json.dumps(data, indent=4)}")

if response.status_code == 401:
    print("  ✅ CORRECTLY REJECTED\n")
else:
    print("  ❌ SHOULD HAVE BEEN REJECTED\n")

# Test 3: Login with correct password for Priya Sharma
print("Test 3: Login with correct password - Priya Sharma")
print("  Aadhaar: 987654321098")
print("  Password: priya456")

response = requests.post(
    f"{BASE_URL}/api/citizen/login",
    json={
        "aadhaar": "987654321098",
        "password": "priya456"
    }
)
data = response.json()
print(f"  Status Code: {response.status_code}")
print(f"  Response: {json.dumps(data, indent=4)}")

if data.get("status") == "success":
    print("  ✅ LOGIN SUCCESSFUL\n")
else:
    print("  ❌ LOGIN FAILED\n")

# Test 4: Login with non-existent Aadhaar
print("Test 4: Login with non-existent Aadhaar")
print("  Aadhaar: 999999999999")
print("  Password: anypassword")

response = requests.post(
    f"{BASE_URL}/api/citizen/login",
    json={
        "aadhaar": "999999999999",
        "password": "anypassword"
    }
)
data = response.json()
print(f"  Status Code: {response.status_code}")
print(f"  Response: {json.dumps(data, indent=4)}")

if response.status_code == 401:
    print("  ✅ CORRECTLY REJECTED\n")
else:
    print("  ❌ SHOULD HAVE BEEN REJECTED\n")

print("="*70)
print("AUTHENTICATION TESTS COMPLETE")
print("="*70 + "\n")
