"""
Run detection on videos and apply fines to fake DB when a WITHOUT HELMET plate is detected.
"""
from pathlib import Path
from ultralytics import YOLO
import sqlite3
import re
import sys
import cv2
import numpy as np

DB_PATH = Path(__file__).parent.parent / "data" / "fake_fines.db"
VIDEOS_FOLDER = Path(__file__).parent.parent / "data" / "videos"
BEST_PT_PATH = Path(__file__).parent.parent / "data" / "runs" / "detect" / "helmet_detector" / "weights" / "best.pt"
FINE_AMOUNT = 1000

if not DB_PATH.exists():
    print(f"❌ Database not found at {DB_PATH}. Run scripts/create_fake_db.py first.")
    sys.exit(1)

if not BEST_PT_PATH.exists():
    print(f"❌ Model not found at {BEST_PT_PATH}")
    sys.exit(1)

# Try to import OCR
try:
    import easyocr
    OCR = 'easyocr'
    reader = easyocr.Reader(['en'])
except Exception:
    try:
        import pytesseract
        OCR = 'pytesseract'
    except Exception:
        OCR = None

model = YOLO(str(BEST_PT_PATH))

# normalize plate: uppercase, remove non-alnum, replace common O/I confusions
def normalize_plate(s: str) -> str:
    if s is None:
        return ''
    s = s.upper()
    # replace O with 0 when adjacent to digits
    s = re.sub(r'O(?=\d)', '0', s)
    s = re.sub(r'(?<=\d)O', '0', s)
    s = re.sub(r'I', '1', s)
    s = re.sub(r'[^A-Z0-9]', '', s)
    return s

conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

# helper to apply fine
def apply_fine(plate_norm, video, frame):
    cur.execute("SELECT id, plate, name, account, balance FROM users WHERE plate = ?", (plate_norm,))
    row = cur.fetchone()
    if not row:
        print(f"No user found for plate {plate_norm} — skipping fine")
        return False
    user_id, plate, name, account, balance = row
    if balance < FINE_AMOUNT:
        print(f"User {name} ({plate}) has insufficient funds: {balance}. Deducting anyway (allow negative).")
    new_balance = balance - FINE_AMOUNT
    cur.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, user_id))

    # update government
    cur.execute("SELECT id, balance FROM government LIMIT 1")
    gov = cur.fetchone()
    if not gov:
        print("No government account found")
        return False
    gov_id, gov_bal = gov
    new_gov_bal = gov_bal + FINE_AMOUNT
    cur.execute("UPDATE government SET balance = ? WHERE id = ?", (new_gov_bal, gov_id))

    # insert violation record
    cur.execute("INSERT INTO violations (plate, video, frame, amount) VALUES (?, ?, ?, ?)",
                (plate_norm, video.name, frame, FINE_AMOUNT))
    conn.commit()

    print(f"💸 Fine applied: {FINE_AMOUNT} from {name}({account}) -> GOV_ACCOUNT")
    print(f"   New user balance: {new_balance}")
    print(f"   New government balance: {new_gov_bal}\n")
    return True

# process videos
video_files = sorted(VIDEOS_FOLDER.glob("*.mp4"))
if not video_files:
    print(f"No videos in {VIDEOS_FOLDER}")
    sys.exit(1)

print("Starting detection+fine application\n")
for video in video_files:
    print(f"Processing: {video.name}")
    cap = cv2.VideoCapture(str(video))
    frame_idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        # run detection on this frame (use streaming or single frame)
        results = model.predict(frame, conf=0.5, verbose=False)
        if results and hasattr(results[0], 'boxes') and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            # collect detections
            plates = []
            helmets = []
            riders = []
            for b in boxes:
                cls_id = int(b.cls[0])
                x1, y1, x2, y2 = [int(v) for v in b.xyxy[0]]
                bbox = (x1, y1, x2, y2)
                if cls_id == 3:  # number_plate
                    # extract region and OCR
                    plate_img = frame[max(0, y1):y2, max(0, x1):x2]
                    plate_text = ''
                    if OCR == 'easyocr':
                        res = reader.readtext(plate_img)
                        plate_text = ' '.join([r[1] for r in res]) if res else ''
                    elif OCR == 'pytesseract':
                        plate_text = pytesseract.image_to_string(plate_img)
                    plate_norm = normalize_plate(plate_text)
                    plates.append((plate_norm, plate_text))
                elif cls_id == 1:  # without helmet
                    helmets.append(('WITHOUT', float(b.conf[0])))
                elif cls_id == 0:  # with helmet
                    helmets.append(('WITH', float(b.conf[0])))
        
            # For every plate detected, if any WITHOUT helmet present, apply fine
            for plate_norm, raw_text in plates:
                if not plate_norm:
                    continue
                # heuristic: if any WITHOUT present, fine
                has_without = any(h[0] == 'WITHOUT' for h in helmets)
                if has_without:
                    apply_fine(plate_norm, video, frame_idx)
        frame_idx += 1
    cap.release()

# final balances
print("Final balances:")
cur.execute("SELECT name, account, balance FROM government LIMIT 1")
g = cur.fetchone()
if g:
    print(f"Government ({g[1]}): {g[2]}")
cur.execute("SELECT plate, name, account, balance FROM users")
for u in cur.fetchall():
    print(f"{u[1]} ({u[2]}) - {u[3]}")

conn.close()
print("Done.")
