#!/usr/bin/env python3
"""Quick test of detection endpoint"""
import requests
import json

# Test detection endpoint
video_path = r"d:\3-2\mern stack project\project\data\videos\22.mp4"

print("🎬 Testing detection endpoint...")
print(f"📁 Video file: {video_path}")

try:
    with open(video_path, 'rb') as f:
        files = {'video': f}
        resp = requests.post('http://127.0.0.1:5000/api/detect-video', files=files)
    
    print(f"\n✅ Status: {resp.status_code}")
    print(f"\n📊 Response:")
    data = resp.json()
    print(json.dumps(data, indent=2))
    
    if 'detections' in data:
        print(f"\n🎯 Detection count: {len(data['detections'])}")
        for i, det in enumerate(data['detections'], 1):
            print(f"   [{i}] {det.get('name')} - Plate: {det.get('plate')}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
