"""
YOLO -> MongoDB integration script
Usage examples:
python scripts\yolo_to_mongo.py --model runs/detect/helmet_detector/weights/best.pt --video input.mp4 --mongo-uri "mongodb://localhost:27017" --db traffic

The script:
- Runs inference with an Ultralytics YOLO model
- When a 'without helmet' detection occurs, crops detected 'number plate' region
  and runs OCR to extract the plate text
- Matches the plate to a `riders` collection, then creates a `violations` record
  and updates rider wallet and government account collections (simulated)

Requirements: ultralytics, pymongo, pillow, numpy, and either pytesseract or easyocr
"""

import argparse
import os
import re
from datetime import datetime

from ultralytics import YOLO
import numpy as np
from PIL import Image

try:
    import pymongo
except Exception:
    pymongo = None

# OCR backends
try:
    import pytesseract
    OCR_BACKEND = 'pytesseract'
except Exception:
    try:
        import easyocr
        OCR_BACKEND = 'easyocr'
    except Exception:
        OCR_BACKEND = None


def ocr_image(pil_img):
    if OCR_BACKEND == 'pytesseract':
        text = pytesseract.image_to_string(pil_img)
        return text
    elif OCR_BACKEND == 'easyocr':
        reader = easyocr.Reader(['en'])
        arr = np.array(pil_img.convert('RGB'))
        results = reader.readtext(arr)
        return ' '.join([r[1] for r in results])
    else:
        return ''


def normalize_plate(s):
    if not s:
        return ''
    s = s.upper()
    s = re.sub(r'[^A-Z0-9]', '', s)
    return s


def connect_mongo(uri):
    if pymongo is None:
        raise RuntimeError('pymongo not installed; run pip install pymongo')
    client = pymongo.MongoClient(uri)
    return client


def process_frame(img_path, results, db, fine_amount, gov_dept):
    # results: ultralytics results object for one image
    detections = results[0].boxes if hasattr(results[0], 'boxes') else None
    if detections is None:
        return

    # map class ids -> list of boxes
    boxes_by_cls = {}
    for box in detections:
        cls = int(box.cls.cpu().numpy()) if hasattr(box, 'cls') else int(box[5])
        xyxy = box.xyxy.cpu().numpy() if hasattr(box, 'xyxy') else box[:4]
        conf = float(box.conf.cpu().numpy()) if hasattr(box, 'conf') else float(box[4])
        boxes_by_cls.setdefault(cls, []).append((xyxy, conf))

    # class mapping assumption: 0=with helmet,1=without helmet,2=rider,3=number plate
    WITHOUT_HELMET = 1
    NUMBER_PLATE = 3

    if WITHOUT_HELMET in boxes_by_cls:
        # if plate detected, run OCR on its bbox
        plate_text = ''
        if NUMBER_PLATE in boxes_by_cls:
            # use highest-conf plate box
            xyxy, conf = sorted(boxes_by_cls[NUMBER_PLATE], key=lambda x: -x[1])[0]
            x1, y1, x2, y2 = map(int, xyxy)
            pil = Image.open(img_path).convert('RGB')
            w, h = pil.size
            # clip coords
            x1 = max(0, min(w - 1, x1))
            x2 = max(0, min(w, x2))
            y1 = max(0, min(h - 1, y1))
            y2 = max(0, min(h, y2))
            if x2 > x1 and y2 > y1:
                crop = pil.crop((x1, y1, x2, y2))
                plate_text_raw = ocr_image(crop)
                plate_text = normalize_plate(plate_text_raw)

        # create violation entry
        violations_col = db.violations
        riders_col = db.riders
        gov_col = db.government

        now = datetime.utcnow()
        record = {
            'vehicle_number': plate_text,
            'fine_amount': fine_amount,
            'datetime': now,
            'status': 'unpaid',
        }

        # find rider
        rider = None
        if plate_text:
            rider = riders_col.find_one({'vehicle_number': {'$regex': plate_text, '$options': 'i'}})

        if rider:
            aadhaar = rider.get('aadhaar')
            wallet = float(rider.get('wallet_balance', 0))
            if wallet >= fine_amount:
                # deduct
                riders_col.update_one({'_id': rider['_id']}, {'$inc': {'wallet_balance': -fine_amount}})
                record['aadhaar'] = aadhaar
                record['status'] = 'paid'
                # credit government
                gov = gov_col.find_one({'department': gov_dept})
                if not gov:
                    gov_col.insert_one({'department': gov_dept, 'balance': fine_amount})
                else:
                    gov_col.update_one({'_id': gov['_id']}, {'$inc': {'balance': fine_amount}})
            else:
                record['aadhaar'] = aadhaar
                record['status'] = 'insufficient_funds'
        else:
            # unknown vehicle
            record['status'] = 'rider_not_found'

        violations_col.insert_one(record)
        print(f"Logged violation: vehicle={plate_text or '<unknown>'} status={record['status']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', required=True, help='path to YOLO model (.pt)')
    parser.add_argument('--video', help='input video file (optional)')
    parser.add_argument('--image', help='process single image (optional)')
    parser.add_argument('--mongo-uri', default='mongodb://localhost:27017', help='MongoDB URI')
    parser.add_argument('--db', default='traffic', help='MongoDB database name')
    parser.add_argument('--fine', type=float, default=1000.0, help='Fine amount')
    parser.add_argument('--gov-dept', default='transport', help='Government department key')
    args = parser.parse_args()

    if OCR_BACKEND is None:
        print('Warning: No OCR backend installed. Install pytesseract or easyocr for plate recognition.')

    model = YOLO(args.model)

    if pymongo is None:
        print('Error: pymongo is not installed. Run `pip install pymongo` and retry.')
        return

    client = connect_mongo(args.mongo_uri)
    db = client[args.db]

    if args.image:
        results = model.predict(source=args.image, imgsz=640)
        process_frame(args.image, results, db, args.fine, args.gov_dept)
    elif args.video:
        # run inference on video frames (stream=True for generator)
        stream = model.predict(source=args.video, stream=True, imgsz=640)
        for res in stream:
            # res.orig_img is a numpy image; save to temp and run process_frame
            img = res.orig_img
            tmp = '._tmp_frame.jpg'
            Image.fromarray(img).save(tmp)
            process_frame(tmp, [res], db, args.fine, args.gov_dept)
            os.remove(tmp)
    else:
        print('Provide --image or --video to process.')


if __name__ == '__main__':
    main()
