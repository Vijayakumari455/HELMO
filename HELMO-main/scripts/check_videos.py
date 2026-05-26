#!/usr/bin/env python3
"""
Check generated H.264/mp4v video files with OpenCV.
"""
import cv2
from pathlib import Path

uploads = Path("data/uploads")
output_files = sorted(uploads.glob("output_*.mp4"), key=lambda x: x.stat().st_mtime, reverse=True)

print(f"Found {len(output_files)} output video files\n")

for vid in output_files[:5]:  # Check last 5
    size_mb = vid.stat().st_size / (1024*1024)
    print(f"📹 {vid.name} ({size_mb:.2f} MB)")
    
    cap = cv2.VideoCapture(str(vid))
    if cap.isOpened():
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        print(f"   ✅ {width}x{height} @ {fps}fps, {frame_count} frames")
        cap.release()
    else:
        print(f"   ❌ Cannot open - may be corrupted or unsupported codec")
