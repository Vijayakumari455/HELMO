#!/usr/bin/env python3
"""Detailed test to check MongoDB updates after detection"""
try:
    import requests
except ImportError:
    print("Missing dependency: requests. Install with: pip install requests")
    raise
import json
from pymongo import MongoClient

print("\n" + "="*70)
print("🔍 DETAILED MONGODB TEST - Check Account Updates")
print("="*70 + "\n")

try:
    # Connect to MongoDB
    client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=2000)
    db = client["helmet_system"]
    
    print("[ 1 ] Checking Citizens Collection")
    print("-" * 70)
    citizens = list(db["citizens"].find({}, {"name": 1, "plate": 1, "account_balance": 1}))
    print(f"✅ Found {len(citizens)} citizens:")
    for c in citizens:
        print(f"   • {c.get('name', 'N/A')} - Plate: {c.get('plate', 'N/A')} - Balance: ₹{c.get('account_balance', 'N/A')}")
    
    print()
    
    print("[ 2 ] Checking Government Collection")
    print("-" * 70)
    gov = db["government"].find_one({})
    if gov:
        print(f"✅ Government account found:")
        print(f"   • Total Collected: ₹{gov.get('total_collected', 0)}")
    else:
        print(f"❌ No government account found")
    
    print()
    
    print("[ 3 ] Checking Violations Collection (Last 5)")
    print("-" * 70)
    violations = list(db["violations"].find({}).sort("_id", -1).limit(5))
    for i, v in enumerate(violations, 1):
        print(f"\n   [{i}] Violation Record:")
        print(f"       Plate: {v.get('plate', 'N/A')}")
        print(f"       Citizen: {v.get('citizen_name', 'N/A')}")
        print(f"       Fine: ₹{v.get('fine_amount', 'N/A')}")
        print(f"       Type: {v.get('violation_type', 'N/A')}")
        print(f"       Status: {v.get('status', 'N/A')}")
        print(f"       Time: {v.get('timestamp', 'N/A')}")
    
    print()
    
    print("[ 4 ] Sending Test Detection Request")
    print("-" * 70)
    
    # Get current balances before test
    citizens_before = {}
    for c in db["citizens"].find({}, {"plate": 1, "account_balance": 1}):
        citizens_before[c.get('plate')] = c.get('account_balance', 0)
    
    gov_before = db["government"].find_one({}) or {}
    gov_balance_before = gov_before.get('total_collected', 0)
    
    print(f"BEFORE TEST:")
    print(f"   Citizens: {citizens_before}")
    print(f"   Government: ₹{gov_balance_before}")
    
    # Run detection
    video_path = r"d:\3-2\mern stack project\project\data\videos\22.mp4"
    with open(video_path, 'rb') as f:
        files = {'video': f}
        resp = requests.post('http://127.0.0.1:5000/api/detect-video', files=files)
    
    print(f"\n✅ Detection response: {resp.status_code}")
    
    # Check balances after test
    print(f"\nAFTER TEST:")
    citizens_after = {}
    for c in db["citizens"].find({}, {"plate": 1, "account_balance": 1}):
        citizens_after[c.get('plate')] = c.get('account_balance', 0)
    
    gov_after = db["government"].find_one({}) or {}
    gov_balance_after = gov_after.get('total_collected', 0)
    
    print(f"   Citizens: {citizens_after}")
    print(f"   Government: ₹{gov_balance_after}")
    
    print(f"\nCHANGES:")
    for plate in citizens_before:
        before = citizens_before.get(plate, 0)
        after = citizens_after.get(plate, 0)
        if before != after:
            print(f"   • {plate}: ₹{before} → ₹{after} (Deducted: ₹{before - after})")
    
    gov_change = gov_balance_after - gov_balance_before
    print(f"   • Government: ₹{gov_balance_before} → ₹{gov_balance_after} (Added: ₹{gov_change})")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print()
print("="*70 + "\n")
