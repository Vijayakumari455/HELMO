#!/usr/bin/env python3
"""
Diagnostic script for video detection issue.
Checks OpenCV installation, file creation, and video serving paths.
"""
import os
import sys
from pathlib import Path

# 1. Check OpenCV
try:
    import cv2
    print(f"✅ OpenCV installed: {cv2.__version__}")
except ImportError:
    print("❌ OpenCV NOT installed!")
    sys.exit(1)

# 2. Check workspace paths
project_root = Path(__file__).parent.parent
uploads_folder = project_root / "data" / "uploads"
print(f"\n📁 Project root: {project_root}")
print(f"📁 Uploads folder: {uploads_folder}")
print(f"📁 Uploads folder exists: {uploads_folder.exists()}")

if uploads_folder.exists():
    files = list(uploads_folder.glob("*"))
    print(f"📋 Files in uploads folder ({len(files)} total):")
    for f in sorted(files, key=lambda x: x.stat().st_mtime, reverse=True)[:10]:
        size_mb = f.stat().st_size / (1024*1024)
        print(f"   - {f.name} ({size_mb:.2f} MB)")

# 3. Test video creation with MinimalVideoWriter
print("\n" + "="*60)
print("Testing minimal video creation...")
print("="*60)

test_output = uploads_folder / "test_output.mp4"
try:
    # Create a tiny test video
    width, height, fps = 320, 240, 30
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(str(test_output), fourcc, fps, (width, height))
    
    if not out.isOpened():
        print("❌ VideoWriter failed to open!")
        print("   May be a codec issue. Trying alternative codec...")
        # Try h264 / avc1
        for fourcc_name in ['h264', 'avc1', 'H264', 'AVC1', 'MJPG']:
            try_fourcc = cv2.VideoWriter_fourcc(*fourcc_name)
            out = cv2.VideoWriter(str(test_output), try_fourcc, fps, (width, height))
            if out.isOpened():
                print(f"   ✅ Alternative codec works: {fourcc_name}")
                break
            out.release()
    
    # Write 30 frames of solid color
    import numpy as np
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:] = (0, 255, 0)  # Green
    for i in range(30):
        out.write(frame)
    
    out.release()
    
    if test_output.exists():
        size = test_output.stat().st_size / 1024
        print(f"✅ Test video created successfully: {test_output.name} ({size:.2f} KB)")
    else:
        print(f"❌ Test video not created at {test_output}")
except Exception as e:
    print(f"❌ Error creating test video: {e}")
    import traceback
    traceback.print_exc()

print("\n✅ Diagnostic complete. If OpenCV is installed and test video exists, the issue is in backend logic.")
