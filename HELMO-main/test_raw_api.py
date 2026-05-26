import requests
import json

BASE_URL = "http://127.0.0.1:5000"
TEST_AADHAAR = "1234 5678 9012"

print("\n=== Direct API Response Test ===\n")

print(f"Fetching: {BASE_URL}/api/citizen/{TEST_AADHAAR}")
response = requests.get(f"{BASE_URL}/api/citizen/{TEST_AADHAAR}")
print(f"Status Code: {response.status_code}")
print(f"Response Headers: {dict(response.headers)}")
print(f"Response Text: {response.text}")
print(f"\nParsed JSON: {json.dumps(response.json(), indent=2)}")

data = response.json()
print(f"\nData keys: {list(data.keys())}")
print(f"Status value: {data.get('status')}")
print(f"Citizen value: {data.get('citizen')}")
