"""
Complete Detection + Fine + Display Citizen Details Script
One video input → Detection → Fine applied → Citizen info displayed
"""
from pathlib import Path
from ultralytics import YOLO
from pymongo import MongoClient
from datetime import datetime
import re
import sys
import cv2
import os

# Config
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"

VIDEOS_FOLDER = Path(__file__).parent.parent / "data" / "videos"
BEST_PT_PATH = Path(__file__).parent.parent / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"
OUTPUT_FOLDER = Path(__file__).parent.parent / "runs" / "detect" / "violations"
FINE_AMOUNT = 1000

# Create output folder
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

# Check files
if not BEST_PT_PATH.exists():
    print(f"❌ Model not found at {BEST_PT_PATH}")
    sys.exit(1)

# Connect to MongoDB
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()
except Exception as e:
    print(f"❌ MongoDB not running! Start MongoDB first with: mongod")
    sys.exit(1)

db = client[DB_NAME]
col_citizens = db["citizens"]
col_gov = db["government"]
col_violations = db["violations"]

# Load YOLO model
print("🔄 Loading model...")
model = YOLO(str(BEST_PT_PATH))
print("✅ Model loaded\n")

# OCR
try:
    import easyocr
    reader = easyocr.Reader(['en'])
except:
    reader = None

def normalize_plate(s: str) -> str:
    if s is None:
        return ''
    s = s.upper()
    s = re.sub(r'O(?=\d)', '0', s)
    s = re.sub(r'(?<=\d)O', '0', s)
    s = re.sub(r'I', '1', s)
    s = re.sub(r'[^A-Z0-9]', '', s)
    return s

def process_single_video(video_path):
    """Process one video: detect, apply fine, show details"""
    
    print("=" * 100)
    print(f"🎬 PROCESSING VIDEO: {video_path.name}")
    print("=" * 100 + "\n")
    
    cap = cv2.VideoCapture(str(video_path))
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    # Output video
    output_path = OUTPUT_FOLDER / f"detected_{video_path.stem}.avi"
    fourcc = cv2.VideoWriter_fourcc(*'XVID')
    out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
    
    print(f"📊 Video Info:")
    print(f"   Frames: {total_frames}")
    print(f"   FPS: {fps}")
    print(f"   Size: {width}x{height}\n")
    
    frame_idx = 0
    detected_plates = set()
    violations_in_video = []
    
    print("🔍 Scanning frames...\n")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Run YOLO detection
        results = model.predict(frame, conf=0.5, verbose=False)
        annotated_frame = frame.copy()
        
        if results and hasattr(results[0], 'boxes'):
            boxes = results[0].boxes
            
            plates_in_frame = []
            has_without_helmet = False
            
            for box in boxes:
                cls_id = int(box.cls[0])
                conf = float(box.conf[0])
                x1, y1, x2, y2 = [int(v) for v in box.xyxy[0]]
                
                # Draw bounding boxes
                color = (0, 255, 0) if cls_id == 0 else (0, 0, 255)  # Green=with helmet, Red=without
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
                
                class_name = model.names.get(cls_id, "Unknown")
                cv2.putText(annotated_frame, f"{class_name} {conf:.2%}", 
                           (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                if cls_id == 3:  # number_plate
                    plate_img = frame[max(0, y1):y2, max(0, x1):x2]
                    plate_text = ''
                    
                    if reader:
                        res = reader.readtext(plate_img)
                        plate_text = ' '.join([r[1] for r in res]) if res else ''
                    
                    plate_norm = normalize_plate(plate_text)
                    if plate_norm:
                        plates_in_frame.append(plate_norm)
                
                elif cls_id == 1:  # without helmet
                    has_without_helmet = True
            
            # Apply fine if without helmet and plate detected
            if has_without_helmet and plates_in_frame:
                for plate in plates_in_frame:
                    if plate not in detected_plates:
                        # Check if already fined in this video
                        existing = col_violations.find_one({"plate": plate, "video": video_path.name})
                        if not existing:
                            # Apply fine
                            citizen = col_citizens.find_one({"plate": plate})
                            if citizen:
                                new_balance = citizen["balance"] - FINE_AMOUNT
                                col_citizens.update_one(
                                    {"_id": citizen["_id"]},
                                    {"$set": {"balance": new_balance}}
                                )
                                col_gov.update_one(
                                    {"account": "GOV_ACCOUNT"},
                                    {"$inc": {"balance": FINE_AMOUNT}}
                                )
                                col_violations.insert_one({
                                    "plate": plate,
                                    "citizen_name": citizen["name"],
                                    "video": video_path.name,
                                    "frame": frame_idx,
                                    "fine_amount": FINE_AMOUNT,
                                    "timestamp": datetime.now(),
                                    "citizen_balance_after": new_balance
                                })
                                
                                detected_plates.add(plate)
                                violations_in_video.append({
                                    "name": citizen["name"],
                                    "plate": plate,
                                    "frame": frame_idx,
                                    "new_balance": new_balance
                                })
                                
                                print(f"⚠️  VIOLATION DETECTED at frame {frame_idx}")
                                print(f"   Plate: {plate}")
                                print(f"   Citizen: {citizen['name']}")
                                print(f"   Fine: ₹{FINE_AMOUNT}")
                                print(f"   New Balance: ₹{new_balance}\n")
        
        # Write annotated frame to output video
        out.write(annotated_frame)
        frame_idx += 1
    
    cap.release()
    out.release()
    
    print(f"\n✅ Detection complete!")
    print(f"📹 Annotated video saved: {output_path}\n")
    
    return violations_in_video

def display_citizen_details(violations):
    """Display citizen details for all violations"""
    
    if not violations:
        print("\n✅ No violations detected in this video!\n")
        return
    
    print("=" * 100)
    print("📋 VIOLATION DETAILS & CITIZEN INFORMATION")
    print("=" * 100 + "\n")
    
    for violation in violations:
        plate = violation["plate"]
        citizen = col_citizens.find_one({"plate": plate})
        
        if citizen:
            print(f"{'─' * 100}")
            print(f"✅ FINE SUCCESSFULLY DETECTED & APPLIED\n")
            
            print(f"👤 CITIZEN INFORMATION:")
            print(f"   Name: {citizen.get('name', 'N/A')}")
            print(f"   Aadhar: {citizen.get('aadhar', 'N/A')}")
            print(f"   Phone: {citizen.get('phone', 'N/A')}")
            print(f"   Email: {citizen.get('email', 'N/A')}")
            print(f"   Address: {citizen.get('address', 'N/A')}\n")
            
            print(f"🚗 VEHICLE INFORMATION:")
            print(f"   License Plate: {citizen.get('plate', 'N/A')}")
            print(f"   Account ID: {citizen.get('account', 'N/A')}\n")
            
            print(f"💸 FINE DETAILS:")
            print(f"   Fine Amount: ₹{FINE_AMOUNT}")
            print(f"   Previous Balance: ₹{citizen.get('balance', 0) + FINE_AMOUNT}")
            print(f"   Current Balance: ₹{violation['new_balance']}")
            print(f"   Detected at Frame: {violation['frame']}\n")
            
            print(f"🏛️  GOVERNMENT ACCOUNT:")
            gov = col_gov.find_one()
            print(f"   Total Fine Collected: ₹{gov.get('balance', 0)}\n")

def main():
    video_files = sorted(VIDEOS_FOLDER.glob("*.mp4"))
    
    if not video_files:
        print(f"❌ No .mp4 videos in {VIDEOS_FOLDER}")
        sys.exit(1)
    
    print("\n" + "=" * 100)
    print("HELMET VIOLATION DETECTION SYSTEM")
    print("=" * 100 + "\n")
    
    for video_path in video_files:
        violations = process_single_video(video_path)
        display_citizen_details(violations)
        
        # Optionally open the detection video
        output_video = OUTPUT_FOLDER / f"detected_{video_path.stem}.avi"
        if output_video.exists():
            response = input(f"\n🎬 Open annotated video? (y/n): ").strip().lower()
            if response == 'y':
                os.startfile(str(output_video))
    
    print("\n" + "=" * 100)
    print("PROCESSING COMPLETE")
    print("=" * 100)
    print(f"📁 Detection videos saved in: {OUTPUT_FOLDER}\n")

if __name__ == '__main__':
    main()
