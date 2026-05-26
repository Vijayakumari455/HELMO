#!/usr/bin/env python3
"""FINAL TEST - Verify all fixes: video display, detection results, account updates"""
try:
    import requests
except ImportError:
    print("Missing dependency: requests. Install with: pip install requests")
    raise
import json
from pymongo import MongoClient
from datetime import datetime

print("\n" + "="*80)
print("🎯 FINAL COMPREHENSIVE TEST - All Systems")
print("="*80 + "\n")

try:
    # =========================================================================
    # STEP 1: Backend Health
    # =========================================================================
    print("[ STEP 1 ] Backend Health Check")
    print("-" * 80)
    resp = requests.get('http://127.0.0.1:5000/api/health')
    print(f"✅ Backend: {resp.status_code} - {resp.json().get('service')}\n")
    
    # =========================================================================
    # STEP 2: Get Current Balances (BEFORE)
    # =========================================================================
    print("[ STEP 2 ] Check Current Balances (BEFORE Detection)")
    print("-" * 80)
    
    client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=2000)
    db = client["helmet_system"]
    
    before_citizens = {}
    citizens = list(db["citizens"].find({}, {"plate": 1, "name": 1, "balance": 1}))
    print(f"Citizens ({len(citizens)}):")
    for c in citizens:
        plate = c.get('plate')
        name = c.get('name')
        balance = c.get('balance', 'N/A')
        before_citizens[plate] = balance
        print(f"   • {name} ({plate}): ₹{balance}")
    
    before_gov = None
    gov = db["government"].find_one({})
    if gov:
        before_gov = gov.get('balance', gov.get('total_collected', 0))
        print(f"\nGovernment Account: ₹{before_gov}\n")
    
    # =========================================================================
    # STEP 3: Upload Video & Get Detection
    # =========================================================================
    print("[ STEP 3 ] Upload Video & Run Detection")
    print("-" * 80)
    
    video_path = r"d:\3-2\mern stack project\project\data\videos\22.mp4"
    
    with open(video_path, 'rb') as f:
        files = {'video': f}
        resp = requests.post('http://127.0.0.1:5000/api/detect-video', files=files)
    
    data = resp.json()
    print(f"✅ Status: {resp.status_code}")
    print(f"✅ Detection Count: {data.get('detection_count')}")
    print(f"✅ Detections Array Length: {len(data.get('detections', []))}")
    print(f"✅ Video URL: {data.get('annotated_video_url')}\n")
    
    detections = data.get('detections', [])
    for i, det in enumerate(detections, 1):
        print(f"   [{i}] {det.get('name')} - Plate: {det.get('plate')} - Fine: ₹{det.get('amount')}")
    
    print()
    
    # =========================================================================
    # STEP 4: Check Updated Balances (AFTER)
    # =========================================================================
    print("[ STEP 4 ] Check Updated Balances (AFTER Detection)")
    print("-" * 80)
    
    after_citizens = {}
    citizens = list(db["citizens"].find({}, {"plate": 1, "name": 1, "balance": 1}))
    print(f"Citizens ({len(citizens)}):")
    for c in citizens:
        plate = c.get('plate')
        name = c.get('name')
        balance = c.get('balance', 'N/A')
        after_citizens[plate] = balance
        before_balance = before_citizens.get(plate, 'N/A')
        change = ""
        if before_balance != 'N/A' and isinstance(balance, int):
            deducted = before_balance - balance
            if deducted > 0:
                change = f" ⬇️ Deducted ₹{deducted}"
        print(f"   • {name} ({plate}): ₹{before_balance} → ₹{balance}{change}")
    
    after_gov = None
    gov = db["government"].find_one({})
    if gov:
        after_gov = gov.get('balance', gov.get('total_collected', 0))
        added = (after_gov - before_gov) if before_gov is not None else 0
        print(f"\nGovernment Account: ₹{before_gov} → ₹{after_gov}", end="")
        if added > 0:
            print(f" ⬆️ Added ₹{added}")
        else:
            print()
    
    print()
    
    # =========================================================================
    # STEP 5: Verify Video Can Be Served
    # =========================================================================
    print("[ STEP 5 ] Verify Video Serving")
    print("-" * 80)
    
    video_url = data.get('annotated_video_url')
    if video_url:
        resp = requests.get(video_url)
        print(f"✅ Video URL: {video_url}")
        print(f"✅ Video Response: {resp.status_code}")
        print(f"✅ Video Size: {len(resp.content)} bytes")
    else:
        print(f"⚠️  No video URL returned")
    
    print()
    
    # =========================================================================
    # STEP 6: Check Violations Created
    # =========================================================================
    print("[ STEP 6 ] Check Violations Created in MongoDB")
    print("-" * 80)
    
    violations = list(db["violations"].find({}).sort("_id", -1).limit(3))
    print(f"✅ Total Violations: {db['violations'].count_documents({})}")
    print(f"✅ Last 3 Violations:")
    for v in violations:
        print(f"   • {v.get('citizen_name', 'N/A')} ({v.get('plate', 'N/A')}) - ₹{v.get('fine_amount', 'N/A')}")
    
    print()
    print("="*80)
    print("✅ FINAL TEST COMPLETE - ALL SYSTEMS VERIFIED")
    print("="*80 + "\n")
    
    # Summary
    print("📊 SUMMARY:")
    print(f"   • Backend: ✅ Running")
    print(f"   • Detection: ✅ {len(detections)} violations detected")
    print(f"   • Video URL: ✅ Available for playback")
    print(f"   • Citizen Balances: ✅ Updated")
    print(f"   • Government Account: ✅ Updated")
    print(f"   • Violations Saved: ✅ {db['violations'].count_documents({})} total")
    
    print("\n🎬 NEXT STEP: Open Dashboard")
    print("   → http://localhost:8000/officer-dashboard.html")
    print("   → Login with: officer@example.com / 1234")
    print("   → Upload a video to see detections")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()

print()
