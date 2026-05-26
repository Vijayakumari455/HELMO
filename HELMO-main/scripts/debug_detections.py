"""
Debug script: Show what classes are being detected in each frame of 12.mp4
"""
from pathlib import Path
from ultralytics import YOLO
import cv2

VIDEOS_FOLDER = Path(__file__).parent.parent / "data" / "videos"
BEST_PT_PATH = Path(__file__).parent.parent / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"

model = YOLO(str(BEST_PT_PATH))

video_path = VIDEOS_FOLDER / "12.mp4"
cap = cv2.VideoCapture(str(video_path))

frame_num = 0
detected_classes = {}

print("Analyzing 12.mp4 frame by frame...\n")

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    results = model.predict(frame, conf=0.5, verbose=False)
    
    if results and hasattr(results[0], 'boxes') and len(results[0].boxes) > 0:
        boxes = results[0].boxes
        
        for b in boxes:
            cls_id = int(b.cls[0])
            cls_name = model.names.get(cls_id, "Unknown")
            conf = float(b.conf[0])
            
            if cls_name not in detected_classes:
                detected_classes[cls_name] = []
            detected_classes[cls_name].append((frame_num, conf))
            
            print(f"Frame {frame_num:3d}: {cls_name:20s} (conf: {conf:.2%})")
    
    frame_num += 1

cap.release()

print("\n" + "="*80)
print("SUMMARY - Classes detected in 12.mp4:")
print("="*80)

for cls_name, detections in detected_classes.items():
    print(f"\n{cls_name}: {len(detections)} times")
    print(f"  Frames: {[d[0] for d in detections[:10]]} {'...' if len(detections) > 10 else ''}")
    avg_conf = sum(d[1] for d in detections) / len(detections)
    print(f"  Avg confidence: {avg_conf:.2%}")
