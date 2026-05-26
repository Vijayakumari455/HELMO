"""
Detection script that shows complete citizen details when violation detected.
Final step before frontend: displays all info in terminal nicely formatted.
"""
from pathlib import Path
from ultralytics import YOLO
from pymongo import MongoClient
from datetime import datetime
import re
import sys
import cv2
import argparse
import os

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"
VIDEOS_FOLDER = Path(__file__).parent.parent / "data" / "videos"
BEST_PT_PATH = Path(__file__).parent.parent / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"
FINE_AMOUNT = 1000

# MongoDB
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
    sys.exit(1)

db = client[DB_NAME]
col_citizens = db["citizens"]
col_gov = db["government"]
col_violations = db["violations"]

if not BEST_PT_PATH.exists():
    print(f"❌ Model not found: {BEST_PT_PATH}")
    sys.exit(1)

print("\n" + "=" * 120)
print("HELMET VIOLATION DETECTION SYSTEM - WITH CITIZEN DETAILS".center(120))
print("=" * 120 + "\n")

# Load model
print("🔄 Loading YOLO model...")
model = YOLO(str(BEST_PT_PATH))
print("✅ Model ready\n")

# OCR
try:
    import easyocr
    reader = easyocr.Reader(['en'])
except:
    reader = None

def normalize_plate(s):
    if not s:
        return ''
    s = s.upper()
    s = re.sub(r'O(?=\d)', '0', s)
    s = re.sub(r'(?<=\d)O', '0', s)
    s = re.sub(r'I', '1', s)
    s = re.sub(r'[^A-Z0-9]', '', s)
    return s

def display_citizen_details(citizen, video_name, fine_applied=False):
    """Display citizen details in formatted box"""
    print("\n" + "╔" + "═" * 118 + "╗")
    print("║" + f" VIOLATION DETECTED - CITIZEN DETAILS ".center(118) + "║")
    print("╠" + "═" * 118 + "╣")
    
    print("║" + f" 👤 PERSONAL INFORMATION ".ljust(118) + "║")
    print("║" + "-" * 118 + "║")
    print("║" + f"  Name: {citizen['name']}".ljust(118) + "║")
    print("║" + f"  Aadhar: {citizen.get('aadhar', 'N/A')}".ljust(118) + "║")
    print("║" + f"  PAN: {citizen.get('pan', 'N/A')}".ljust(118) + "║")
    print("║" + f"  Address: {citizen.get('address', 'N/A')}".ljust(118) + "║")
    print("║" + f"  Phone: {citizen['phone']}  |  Email: {citizen['email']}".ljust(118) + "║")
    
    print("║" + f" 🚗 VEHICLE INFORMATION ".ljust(118) + "║")
    print("║" + "-" * 118 + "║")
    print("║" + f"  License Plate: {citizen['plate']}  |  Type: {citizen.get('vehicle_type', 'N/A')}".ljust(118) + "║")
    print("║" + f"  Vehicle Number: {citizen.get('vehicle_number', 'N/A')}".ljust(118) + "║")
    
    print("║" + f" 🏦 BANK & ACCOUNT INFORMATION ".ljust(118) + "║")
    print("║" + "-" * 118 + "║")
    print("║" + f"  Account Number: {citizen.get('account_number', 'N/A')}".ljust(118) + "║")
    print("║" + f"  Bank: {citizen.get('account_holder_bank', 'N/A')}  |  IFSC: {citizen.get('ifsc_code', 'N/A')}".ljust(118) + "║")
    # Do not print balances here for privacy; balances are updated in DB and visible in MongoDB Compass
    
    print("║" + f" ⚠️  VIOLATION DETAILS ".ljust(118) + "║")
    print("║" + "-" * 118 + "║")
    print("║" + f"  Video: {video_name}".ljust(118) + "║")
    print("║" + f"  Violation: WITHOUT HELMET".ljust(118) + "║")
    
    if fine_applied:
        # Fine applied; do not display amounts in terminal. User can verify balances in MongoDB Compass.
        print("║" + f"  ✅ FINE APPLIED: Record saved to DB (check MongoDB Compass)".ljust(118) + "║")
    
    print("╚" + "═" * 118 + "╝\n")

def apply_fine(plate_norm, video_name):
    """Apply fine and return citizen data"""
    existing = col_violations.find_one({"plate": plate_norm, "video": video_name})
    if existing:
        return None
    
    citizen = col_citizens.find_one({"plate": plate_norm})
    if not citizen:
        return None
    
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
        "plate": plate_norm,
        "citizen_name": citizen["name"],
        "video": video_name,
        "fine_amount": FINE_AMOUNT,
        "timestamp": datetime.now(),
        "citizen_balance_after": new_balance
    })
    
    citizen["balance"] = new_balance
    return citizen

# Process videos
parser = argparse.ArgumentParser(description='Run detection on videos (optionally single file)')
parser.add_argument('--video', '-v', help='Video filename to process from data/videos (e.g. 12.mp4). If omitted all mp4 files are processed')
args = parser.parse_args()

videos = []
if args.video:
    candidate = VIDEOS_FOLDER / args.video
    if not candidate.exists():
        print(f"❌ Specified video not found: {candidate}")
        sys.exit(1)
    videos = [candidate]
else:
    videos = sorted(VIDEOS_FOLDER.glob("*.mp4"))

if not videos:
    print(f"❌ No videos in {VIDEOS_FOLDER}")
    sys.exit(1)

print(f"📹 Processing {len(videos)} video(s)...\n")

for video_path in videos:
    print(f"\n{'='*120}")
    print(f"VIDEO: {video_path.name}".center(120))
    print(f"{'='*120}\n")
    
    cap = cv2.VideoCapture(str(video_path))
    frame_idx = 0
    
    # FIXED: Track detections across ALL frames in the video
    all_plates_detected = {}        # plate_norm -> list of frame indices where plate detected
    helmet_status = {}              # plate_norm -> (has_with_helmet, has_without_helmet) across entire video
    plates_fined = set()
    
    # PASS 1: Collect all detections from all frames
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        results = model.predict(frame, conf=0.5, verbose=False)
        
        if results and hasattr(results[0], 'boxes') and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            
            for b in boxes:
                cls_id = int(b.cls[0])
                x1, y1, x2, y2 = [int(v) for v in b.xyxy[0]]
                
                if cls_id == 3:  # number_plate
                    plate_img = frame[max(0, y1):y2, max(0, x1):x2]
                    plate_text = ''
                    
                    if reader:
                        res = reader.readtext(plate_img)
                        plate_text = ' '.join([r[1] for r in res]) if res else ''
                    
                    plate_norm = normalize_plate(plate_text)
                    if plate_norm:
                        if plate_norm not in all_plates_detected:
                            all_plates_detected[plate_norm] = []
                        all_plates_detected[plate_norm].append(frame_idx)
                        
                        if plate_norm not in helmet_status:
                            helmet_status[plate_norm] = {"with": False, "without": False}
                
                elif cls_id == 0:  # with_helmet
                    # Mark that we saw a with_helmet (won't fine if ONLY with_helmet)
                    pass
                elif cls_id == 1:  # without_helmet
                    # We'll need to correlate this with nearby plates
                    # For now, mark all known plates as having without_helmet
                    for plate_norm in all_plates_detected.keys():
                        helmet_status[plate_norm]["without"] = True
        
        frame_idx += 1
    
    cap.release()
    
    # PASS 2: Apply fines based on aggregated detection data
    print(f"📊 Analysis Results for {video_path.name}:")
    print(f"  • Plates detected: {len(all_plates_detected)}")
    print(f"  • Helmet status collected\n")
    
    for plate_norm in all_plates_detected.keys():
        status = helmet_status.get(plate_norm, {"with": False, "without": False})
        
        # If WITHOUT helmet detected for this plate anywhere in video => FINE
        if status["without"]:
            citizen = apply_fine(plate_norm, video_path.name)
            if citizen:
                display_citizen_details(citizen, video_path.name, fine_applied=True)
                print("✅ FINE SUCCESSFULLY DETECTED — DB UPDATED (check Compass)\n")
                plates_fined.add(plate_norm)
            else:
                # Plate not in DB or already fined
                pass
        else:
            # Only with_helmet or no helmet status; show safe message
            citizen = col_citizens.find_one({"plate": plate_norm})
            if citizen:
                display_citizen_details(citizen, video_path.name, fine_applied=False)
                print("✅ SAFE DRIVING - FOLLOW THE RULES\n")

    # After processing, save annotated output for this video and open it (Windows)
    try:
        print(f"\n🔖 Saving annotated output for {video_path.name}...")
        res = model.predict(source=str(video_path), conf=0.5, save=True, verbose=False, device='cpu')
        # find output file in runs/detect/predict
        out_dir = Path.cwd() / 'runs' / 'detect' / 'predict'
        if out_dir.exists():
            # look for file matching video name (different ext possible)
            candidates = list(out_dir.glob(video_path.stem + '.*'))
            if candidates:
                out_file = candidates[-1]
                print(f"📁 Annotated output saved: {out_file}")
                try:
                    if os.name == 'nt':
                        os.startfile(str(out_file))
                    else:
                        os.system(f'xdg-open "{out_file}"')
                except Exception:
                    pass
            else:
                print(f"⚠️  Annotated output not found in {out_dir}")
        else:
            print(f"⚠️  Output directory {out_dir} not found")
    except Exception as e:
        print(f"⚠️  Could not save/open annotated video: {e}")

    # After each video, do not print balances; just note number of violations applied
    print("\n" + "=" * 120)
    print(f"COMPLETED: {video_path.name} — plates processed: {len(all_plates_detected)}, plates fined: {len(plates_fined)}".center(120))
    print("=" * 120 + "\n")

# Final summary (no balances displayed)
print("\n" + "=" * 120)
print("FINAL SUMMARY".center(120))
print("=" * 120 + "\n")

violations = list(col_violations.find())
print(f"📋 Total violations recorded (all time): {len(violations)}")
print("📌 Balances and detailed records are stored in MongoDB — open MongoDB Compass and refresh the collections to view updates.")
print("\n" + "=" * 120)
print(f"✅ DETECTION COMPLETE - Total violations processed this session: {len(violations)}".center(120))
print("=" * 120 + "\n")
