"""
Apply fines from video violations using MongoDB.
Deduplicates by plate + video (only one fine per plate per video).
"""
from pathlib import Path
from ultralytics import YOLO
from pymongo import MongoClient
from datetime import datetime
import re
import sys
import cv2

# Config
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"
COLLECTION_CITIZENS = "citizens"
COLLECTION_GOV = "government"
COLLECTION_VIOLATIONS = "violations"

VIDEOS_FOLDER = Path(__file__).parent.parent / "data" / "videos"
BEST_PT_PATH = Path(__file__).parent.parent / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"
FINE_AMOUNT = 1000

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
    print(f"Error: {e}")
    sys.exit(1)

db = client[DB_NAME]
col_citizens = db[COLLECTION_CITIZENS]
col_gov = db[COLLECTION_GOV]
col_violations = db[COLLECTION_VIOLATIONS]

print("=" * 100)
print("HELMET VIOLATION FINE SYSTEM - MONGODB")
print("=" * 100)
print(f"\n📡 Connected to MongoDB: {MONGO_URI}")
print(f"📁 Database: {DB_NAME}")
print(f"🚗 Model: {BEST_PT_PATH}\n")

# Load YOLO model
print("🔄 Loading YOLO model...")
model = YOLO(str(BEST_PT_PATH))
print(f"✅ Model loaded\n")

# Try OCR
try:
    import easyocr
    reader = easyocr.Reader(['en'])
    OCR = 'easyocr'
except:
    try:
        import pytesseract
        OCR = 'pytesseract'
    except:
        OCR = None

def normalize_plate(s: str) -> str:
    """Normalize plate: uppercase, remove non-alnum, fix O/I confusions"""
    if s is None:
        return ''
    s = s.upper()
    s = re.sub(r'O(?=\d)', '0', s)
    s = re.sub(r'(?<=\d)O', '0', s)
    s = re.sub(r'I', '1', s)
    s = re.sub(r'[^A-Z0-9]', '', s)
    return s

def apply_fine(plate_norm, video_name):
    """Apply fine to citizen if they exist and no duplicate fine for this video"""
    
    # Check if fine already exists for this plate+video
    existing = col_violations.find_one({"plate": plate_norm, "video": video_name})
    if existing:
        return False  # Skip duplicate
    
    # Find citizen
    citizen = col_citizens.find_one({"plate": plate_norm})
    if not citizen:
        return False  # Citizen not found
    
    # Deduct from citizen
    new_balance = citizen["balance"] - FINE_AMOUNT
    col_citizens.update_one(
        {"_id": citizen["_id"]},
        {"$set": {"balance": new_balance}}
    )
    
    # Add to government
    col_gov.update_one(
        {"account": "GOV_ACCOUNT"},
        {"$inc": {"balance": FINE_AMOUNT}}
    )
    
    # Record violation
    violation_record = {
        "plate": plate_norm,
        "citizen_name": citizen["name"],
        "video": video_name,
        "fine_amount": FINE_AMOUNT,
        "timestamp": datetime.now(),
        "citizen_balance_after": new_balance
    }
    col_violations.insert_one(violation_record)
    
    # Print result
    print(f"💸 FINE APPLIED")
    print(f"   Citizen: {citizen['name']} ({citizen['account']})")
    print(f"   Plate: {plate_norm}")
    print(f"   Video: {video_name}")
    print(f"   Fine Amount: ₹{FINE_AMOUNT}")
    print(f"   New Balance: ₹{new_balance}")
    print(f"   Government +₹{FINE_AMOUNT}\n")
    
    return True

# Process videos
video_files = sorted(VIDEOS_FOLDER.glob("*.mp4"))
if not video_files:
    print(f"❌ No .mp4 videos in {VIDEOS_FOLDER}")
    sys.exit(1)

print(f"📹 Found {len(video_files)} video(s)\n")
print("=" * 100)
print("PROCESSING VIDEOS")
print("=" * 100 + "\n")

total_fines = 0

for video_path in video_files:
    print(f"🎬 Processing: {video_path.name}\n")
    
    cap = cv2.VideoCapture(str(video_path))
    frame_idx = 0
    plates_in_video = set()  # Track plates detected in this video
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Run YOLO detection
        results = model.predict(frame, conf=0.5, verbose=False)
        
        if results and hasattr(results[0], 'boxes') and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            
            # Extract detections
            plates_detected = []
            has_without_helmet = False
            
            for b in boxes:
                cls_id = int(b.cls[0])
                x1, y1, x2, y2 = [int(v) for v in b.xyxy[0]]
                
                if cls_id == 3:  # number_plate
                    plate_img = frame[max(0, y1):y2, max(0, x1):x2]
                    plate_text = ''
                    
                    if OCR == 'easyocr' and hasattr(reader, 'readtext'):
                        res = reader.readtext(plate_img)
                        plate_text = ' '.join([r[1] for r in res]) if res else ''
                    elif OCR == 'pytesseract':
                        plate_text = pytesseract.image_to_string(plate_img)
                    
                    plate_norm = normalize_plate(plate_text)
                    if plate_norm:
                        plates_detected.append(plate_norm)
                
                elif cls_id == 1:  # without helmet
                    has_without_helmet = True
            
            # If without helmet detected AND plates found, apply fine to first plate
            if has_without_helmet and plates_detected:
                for plate in plates_detected:
                    if plate not in plates_in_video:
                        if apply_fine(plate, video_path.name):
                            plates_in_video.add(plate)
                            total_fines += 1
        
        frame_idx += 1
    
    cap.release()
    print(f"✅ Completed {video_path.name} - {len(plates_in_video)} unique plate(s) fined\n")

print("=" * 100)
print("FINAL SUMMARY")
print("=" * 100 + "\n")

# Show final balances
print("📊 CITIZENS ACCOUNTS:\n")
for citizen in col_citizens.find():
    print(f"Name: {citizen['name']}")
    print(f"  Plate: {citizen['plate']}")
    print(f"  Account: {citizen['account']}")
    print(f"  Balance: ₹{citizen['balance']}\n")

print("🏛️  GOVERNMENT ACCOUNT:\n")
gov = col_gov.find_one()
if gov:
    print(f"Account: {gov['account']}")
    print(f"  Balance: ₹{gov['balance']}\n")

print("📋 VIOLATIONS RECORDED:\n")
violations = list(col_violations.find())
print(f"Total Violations: {len(violations)}\n")

for v in violations[:10]:  # Show first 10
    print(f"{v['citizen_name']} ({v['plate']})")
    print(f"  Video: {v['video']}")
    print(f"  Fine: ₹{v['fine_amount']}")
    print(f"  Time: {v['timestamp']}\n")

print("=" * 100)
print(f"✅ Processing complete! Total fines applied: {total_fines}")
print("=" * 100)
