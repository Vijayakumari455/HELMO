#!/usr/bin/env python3
"""
Test the detection endpoint and verify the output video URL in response.
"""
import requests
from pathlib import Path

# Use existing 12.mp4 from uploads
video_file = Path("data/uploads/12.mp4")

if not video_file.exists():
    print(f"❌ Video file not found: {video_file}")
    exit(1)

print(f"📹 Testing detection with: {video_file.name}")
print(f"   Size: {video_file.stat().st_size / (1024*1024):.2f} MB\n")

# Upload video
with open(video_file, 'rb') as f:
    files = {'video': f}
    try:
        print("📤 Uploading to http://127.0.0.1:5000/api/detect-video...")
        response = requests.post(
            'http://127.0.0.1:5000/api/detect-video',
            files=files,
            timeout=120
        )
        print(f"✅ Status: {response.status_code}\n")
        
        data = response.json()
        
        # Check for annotated_video_url
        if 'annotated_video_url' in data:
            url = data['annotated_video_url']
            print(f"✅ annotated_video_url in response: {url}")
            
            # Try to fetch it
            print(f"\n🔍 Testing if we can fetch the video URL...")
            head_resp = requests.head(url, timeout=10)
            print(f"   Status: {head_resp.status_code}")
            print(f"   Content-Type: {head_resp.headers.get('Content-Type')}")
            print(f"   Content-Length: {head_resp.headers.get('Content-Length')} bytes")
            print(f"   CORS header: {head_resp.headers.get('Access-Control-Allow-Origin')}")
        else:
            print(f"❌ annotated_video_url NOT in response!")
            print(f"   Response keys: {list(data.keys())}")
            
        # Print summary
        print(f"\n📊 Detection Response Summary:")
        print(f"   Detections: {data.get('detection_count', 0)}")
        print(f"   Status: {data.get('status')}")
        print(f"   Video name: {data.get('output_video_name', 'N/A')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
