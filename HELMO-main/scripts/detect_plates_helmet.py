"""
Number Plate Detection + Helmet Status Recognition
Processes videos, extracts plates, runs OCR, and displays helmet status
"""

from pathlib import Path
from ultralytics import YOLO
import cv2
import numpy as np
from collections import defaultdict
import sys

# Try to import OCR libraries
try:
    import easyocr
    OCR_BACKEND = 'easyocr'
    print("✅ Using EasyOCR backend")
except ImportError:
    try:
        import pytesseract
        OCR_BACKEND = 'pytesseract'
        print("✅ Using Tesseract backend")
    except ImportError:
        OCR_BACKEND = None
        print("⚠️  No OCR backend found. Install: pip install easyocr")

# Paths
PROJECT_ROOT = Path(__file__).parent.parent
VIDEOS_FOLDER = PROJECT_ROOT / "data" / "videos"
BEST_PT_PATH = PROJECT_ROOT / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"

print("=" * 100)
print("NUMBER PLATE + HELMET STATUS DETECTION")
print("=" * 100)
print(f"\n📁 Model: {BEST_PT_PATH}")
print(f"📁 Videos: {VIDEOS_FOLDER}")

# Verify model exists
if not BEST_PT_PATH.exists():
    print(f"❌ ERROR: Model not found at {BEST_PT_PATH}")
    sys.exit(1)

# Load YOLO model
print("\n🔄 Loading YOLO model...")
model = YOLO(str(BEST_PT_PATH))
print(f"✅ Model loaded. Classes: {model.names}")

# Initialize OCR reader if available
reader = None
if OCR_BACKEND == 'easyocr':
    print("\n🔄 Initializing EasyOCR reader...")
    reader = easyocr.Reader(['en'])
    print("✅ EasyOCR reader ready")
elif OCR_BACKEND == 'pytesseract':
    print("✅ Pytesseract ready (install Tesseract on system)")

# Class indices
CLASS_IDS = {
    'with_helmet': 0,
    'without_helmet': 1,
    'rider': 2,
    'number_plate': 3
}

def extract_plate_text(plate_image):
    """Extract text from number plate using OCR"""
    if OCR_BACKEND == 'easyocr' and reader:
        results = reader.readtext(plate_image)
        plate_text = ' '.join([text[1] for text in results])
        confidence = np.mean([text[2] for text in results]) if results else 0
        return plate_text.strip(), confidence
    elif OCR_BACKEND == 'pytesseract':
        plate_text = pytesseract.image_to_string(plate_image)
        return plate_text.strip(), 0.8
    return "", 0

def process_frame(frame, detections, frame_num):
    """Process detections in a frame: find plates and helmet status"""
    h, w = frame.shape[:2]
    
    # Organize detections by class
    detections_by_class = defaultdict(list)
    for box in detections:
        cls_id = int(box.cls[0])
        conf = float(box.conf[0])
        x1, y1, x2, y2 = [int(v) for v in box.xyxy[0]]
        detections_by_class[cls_id].append({
            'bbox': (x1, y1, x2, y2),
            'conf': conf,
            'cls_id': cls_id
        })
    
    results = []
    
    # Look for number plates
    for plate_det in detections_by_class.get(CLASS_IDS['number_plate'], []):
        x1, y1, x2, y2 = plate_det['bbox']
        
        # Extract plate region
        plate_region = frame[max(0, y1):min(h, y2), max(0, x1):min(w, x2)]
        
        if plate_region.size == 0:
            continue
        
        # Run OCR
        plate_text, ocr_conf = extract_plate_text(plate_region)
        
        # Find associated rider and helmet status
        helmet_status = "Unknown"
        helmet_conf = 0
        
        # Look for riders near this plate
        for rider_det in detections_by_class.get(CLASS_IDS['rider'], []):
            rider_bbox = rider_det['bbox']
            # Simple proximity check: plate should be below/near rider
            if abs(rider_bbox[0] - x1) < 150:  # Horizontal proximity
                # Check for helmet status in same region
                for helmet_cls_id, status_name in [(CLASS_IDS['with_helmet'], 'WITH HELMET'), 
                                                      (CLASS_IDS['without_helmet'], 'WITHOUT HELMET')]:
                    for helmet_det in detections_by_class.get(helmet_cls_id, []):
                        # Helmet should be near rider's head (above)
                        helmet_bbox = helmet_det['bbox']
                        if abs(helmet_bbox[0] - rider_bbox[0]) < 150:
                            helmet_status = status_name
                            helmet_conf = helmet_det['conf']
                            break
                break
        
        # If helmet status not found, check standalone detections
        if helmet_status == "Unknown":
            for helmet_det in detections_by_class.get(CLASS_IDS['with_helmet'], []):
                helmet_status = "WITH HELMET"
                helmet_conf = helmet_det['conf']
                break
            if helmet_status == "Unknown":
                for helmet_det in detections_by_class.get(CLASS_IDS['without_helmet'], []):
                    helmet_status = "WITHOUT HELMET"
                    helmet_conf = helmet_det['conf']
                    break
        
        results.append({
            'frame': frame_num,
            'plate': plate_text,
            'plate_conf': plate_det['conf'],
            'ocr_conf': ocr_conf,
            'helmet_status': helmet_status,
            'helmet_conf': helmet_conf
        })
    
    return results

def process_video(video_path):
    """Process video file: extract frames and detect plates + helmets"""
    print(f"\n{'='*100}")
    print(f"📹 PROCESSING: {video_path.name}")
    print(f"{'='*100}\n")
    
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"📊 Video Info:")
    print(f"   - Total Frames: {total_frames}")
    print(f"   - FPS: {fps:.2f}")
    print(f"   - Duration: {total_frames/fps:.2f}s\n")
    
    frame_num = 0
    violations = []
    
    print(f"{'Frame':<8} {'Plate Number':<20} {'OCR Conf':<12} {'Helmet Status':<20} {'Helmet Conf':<12}")
    print(f"{'-'*100}")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Run YOLO detection
        results = model.predict(frame, conf=0.5, verbose=False)
        
        if results and hasattr(results[0], 'boxes') and len(results[0].boxes) > 0:
            detections = results[0].boxes
            
            # Process frame
            frame_results = process_frame(frame, detections, frame_num)
            
            # Print results
            for res in frame_results:
                plate_text = res['plate'] if res['plate'] else "NOT_READABLE"
                helmet_status = res['helmet_status']
                
                print(f"{res['frame']:<8} {plate_text:<20} {res['ocr_conf']:<12.2%} {helmet_status:<20} {res['helmet_conf']:<12.2%}")
                
                violations.append(res)
        
        frame_num += 1
    
    cap.release()
    
    return violations

# Main execution
print("\n🔄 Starting video processing...\n")

video_files = sorted(VIDEOS_FOLDER.glob("*.mp4"))

if not video_files:
    print(f"❌ No .mp4 videos found in {VIDEOS_FOLDER}")
    sys.exit(1)

all_violations = []

for video_path in video_files:
    violations = process_video(video_path)
    all_violations.extend(violations)

# Summary
print(f"\n{'='*100}")
print("DETECTION SUMMARY")
print(f"{'='*100}")
print(f"\n✅ Total Violations Detected: {len(all_violations)}")

if all_violations:
    print(f"\n📋 VIOLATIONS LIST:\n")
    print(f"{'Video':<15} {'Frame':<8} {'Plate':<20} {'Helmet Status':<20} {'Confidence':<12}")
    print(f"{'-'*100}")
    
    for v in all_violations:
        plate = v['plate'] if v['plate'] else "NOT_READABLE"
        print(f"{'Video':<15} {v['frame']:<8} {plate:<20} {v['helmet_status']:<20} {v['helmet_conf']:<12.2%}")

print(f"\n{'='*100}\n")
