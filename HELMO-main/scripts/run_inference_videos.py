"""
Inference script: Test trained YOLO model on videos
Runs detection on 12.mp4 and 22.mp4 in data/videos/
Saves annotated outputs to runs/detect/inference_videos_<timestamp>
"""

from pathlib import Path
from ultralytics import YOLO
import cv2
import os

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
VIDEOS_FOLDER = PROJECT_ROOT / "data" / "videos"
BEST_PT_PATH = PROJECT_ROOT / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"
OUTPUT_BASE = PROJECT_ROOT / "runs" / "detect"

print("=" * 80)
print("HELMET DETECTION INFERENCE ON VIDEOS")
print("=" * 80)
print(f"\n📁 Project Root: {PROJECT_ROOT}")
print(f"📁 Videos Folder: {VIDEOS_FOLDER}")
print(f"📁 Model Path: {BEST_PT_PATH}")
print(f"📁 Output Base: {OUTPUT_BASE}")

# Verify model exists
if not BEST_PT_PATH.exists():
    print(f"❌ ERROR: Model not found at {BEST_PT_PATH}")
    exit(1)

print(f"\n✅ Model loaded from: {BEST_PT_PATH}")

# Load YOLO model
print("\n🔄 Loading YOLO model...")
model = YOLO(str(BEST_PT_PATH))
print(f"✅ Model loaded successfully")
print(f"   Classes: {model.names}")

# Find all MP4 videos
video_files = sorted(VIDEOS_FOLDER.glob("*.mp4"))

if not video_files:
    print(f"\n❌ No .mp4 videos found in {VIDEOS_FOLDER}")
    exit(1)

print(f"\n📹 Found {len(video_files)} video(s):")
for v in video_files:
    print(f"   - {v.name}")

# Run inference on each video
print("\n" + "=" * 80)
print("STARTING INFERENCE ON VIDEOS")
print("=" * 80)

for idx, video_path in enumerate(video_files, 1):
    print(f"\n📹 [{idx}/{len(video_files)}] Processing: {video_path.name}")
    print(f"   Size: {video_path.stat().st_size / (1024*1024):.2f} MB")
    
    try:
        # Run detection on video using model.predict()
        print(f"   🔍 Running detection...")
        results = model.predict(source=str(video_path), device='cpu', conf=0.5, iou=0.5, save=True, verbose=False)
        
        print(f"   ✅ Detection completed")
        print(f"      Frames processed: {len(results)}")
        
        # Print sample detections from first frame
        if results and hasattr(results[0], 'boxes'):
            print(f"      Detections in frame 1: {len(results[0].boxes)} objects")
            for box in results[0].boxes[:3]:  # Show first 3 detections
                cls_id = int(box.cls[0])
                conf = box.conf[0]
                class_name = model.names.get(cls_id, "Unknown")
                print(f"         - {class_name} (confidence: {conf:.2%})")
    
    except Exception as e:
        print(f"   ❌ ERROR: {str(e)}")
        continue

print("\n" + "=" * 80)
print("INFERENCE COMPLETE")
print("=" * 80)
print(f"✅ Annotated videos saved in: {OUTPUT_BASE}")
print(f"   Check 'runs/detect/predict*' folders for results")
print("=" * 80)
