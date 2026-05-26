"""
Complete workflow test to verify profile persistence works correctly.
This simulates:
1. Login with an Aadhaar
2. Update profile with new data
3. Verify data saved to MongoDB
4. Logout/refresh session
5. Login again and verify new data loads
"""

import requests
import json
import time
from urllib.parse import urlencode

BASE_URL = "http://127.0.0.1:5000"
TEST_AADHAAR = "1234 5678 9012"
TEST_NAME_1 = "Original Name"
TEST_NAME_2 = "Updated New Name"

def test_workflow():
    print("\n" + "="*60)
    print("COMPLETE WORKFLOW TEST - Profile Persistence")
    print("="*60 + "\n")
    
    # Step 1: Get current profile
    print("Step 1: Get current profile from MongoDB")
    print(f"  Aadhaar: {TEST_AADHAAR}")
    response = requests.get(f"{BASE_URL}/api/citizen/{TEST_AADHAAR}")
    current_data = response.json()
    if current_data.get("status") == "found":
        current_name = current_data["citizen"]["name"]
        print(f"  Current name in DB: {current_name}")
    else:
        print(f"  ERROR: Could not fetch profile")
        return
    
    # Step 2: Update profile with new name
    print(f"\nStep 2: Update profile with new name: {TEST_NAME_2}")
    update_data = {
        "name": TEST_NAME_2,
        "aadhar": TEST_AADHAAR,
        "email": "updated@example.com",
        "mobile": "+91-9999999999",
        "panid": "UPDATED123",
        "plate": "TN05AT7024"
    }
    response = requests.post(
        f"{BASE_URL}/api/citizen/save",
        json=update_data,
        headers={"Content-Type": "application/json"}
    )
    save_result = response.json()
    print(f"  Save status: {save_result.get('status')}")
    print(f"  Server message: {save_result.get('message')}")
    
    # Step 3: Verify save in MongoDB
    print("\nStep 3: Verify data saved in MongoDB")
    time.sleep(0.5)  # Small delay to ensure DB write
    response = requests.get(f"{BASE_URL}/api/citizen/{TEST_AADHAAR}")
    verified_data = response.json()
    if verified_data.get("status") == "found":
        citizen = verified_data["citizen"]
        verified_name = citizen["name"]
        verified_email = citizen.get("email")
        verified_phone = citizen.get("phone")
        verified_pan = citizen.get("pan")
        
        print(f"  Name in DB: {verified_name}")
        print(f"  Email in DB: {verified_email}")
        print(f"  Phone in DB: {verified_phone}")
        print(f"  PAN in DB: {verified_pan}")
        
        if verified_name == TEST_NAME_2:
            print(f"  ✅ SUCCESS: Name updated correctly!")
        else:
            print(f"  ❌ FAIL: Name not updated (expected {TEST_NAME_2}, got {verified_name})")
    else:
        print(f"  ❌ ERROR: Could not verify saved profile")
    
    # Step 4: Simulate page reload (fresh fetch)
    print("\nStep 4: Simulate page reload (fresh API fetch)")
    response = requests.get(f"{BASE_URL}/api/citizen/{TEST_AADHAAR}")
    reloaded_data = response.json()
    if reloaded_data.get("status") == "found":
        reloaded_name = reloaded_data["citizen"]["name"]
        print(f"  Name after reload: {reloaded_name}")
        if reloaded_name == TEST_NAME_2:
            print(f"  ✅ SUCCESS: Name persisted correctly after reload!")
        else:
            print(f"  ❌ FAIL: Name lost after reload (got {reloaded_name})")
    else:
        print(f"  ❌ ERROR: Could not fetch after reload")
    
    # Step 5: Update back to original for cleanup
    print(f"\nStep 5: Restoring original profile for next test")
    restore_data = {
        "name": "Rajesh Kumar",
        "aadhar": TEST_AADHAAR,
        "email": "rajesh@example.com",
        "mobile": "9876543210",
        "panid": "ABCDE1234F",
        "plate": "TN05AT7024"
    }
    response = requests.post(
        f"{BASE_URL}/api/citizen/save",
        json=restore_data,
        headers={"Content-Type": "application/json"}
    )
    restore_result = response.json()
    print(f"  Restore status: {restore_result.get('status')}")
    
    print("\n" + "="*60)
    print("TEST COMPLETE")
    print("="*60 + "\n")

if __name__ == "__main__":
    test_workflow()
