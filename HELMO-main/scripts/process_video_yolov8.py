#!/usr/bin/env python3
"""
process_video_yolov8.py

Simple processing pipeline using YOLOv8 + OpenCV with a lightweight
CentroidTracker to detect helmets, persons and motorcycles, annotate frames,
save violation images, log details to CSV and write a processed MJPG .avi
so it's broadly playable in browsers.

Usage:
  python scripts/process_video_yolov8.py --model path/to/best.pt --input data/uploads/12.mp4 --output output_processed.avi

Requirements:
  pip install ultralytics opencv-python-headless numpy

Notes:
  - Assumes the provided YOLOv8 model is trained with classes including
    'person', 'motorcycle' and 'helmet'. Adjust class names if different.
  - The script uses a centroid tracker to maintain vehicle IDs for motorcycles.
"""
import argparse
import os
import csv
from datetime import datetime
import time
import cv2
import numpy as np

try:
    from ultralytics import YOLO
except Exception:
    YOLO = None


class CentroidTracker:
    """A lightweight centroid tracker for bounding boxes.
    Keeps track of object IDs and their centroids.
    """
    def __init__(self, maxDisappeared=30, maxDistance=60):
        self.nextObjectID = 0
        self.objects = {}  # objectID -> centroid
        self.disappeared = {}  # objectID -> frames disappeared
        self.maxDisappeared = maxDisappeared
        self.maxDistance = maxDistance

    def register(self, centroid):
        self.objects[self.nextObjectID] = centroid
        self.disappeared[self.nextObjectID] = 0
        self.nextObjectID += 1

    def deregister(self, objectID):
        del self.objects[objectID]
        del self.disappeared[objectID]

    def update(self, rects):
        """rects: list of bounding boxes [x1,y1,x2,y2]
        Returns dict: objectID -> bbox (the most recent bbox)
        """
        if len(rects) == 0:
            # mark all disappeared
            for oid in list(self.disappeared.keys()):
                self.disappeared[oid] += 1
                if self.disappeared[oid] > self.maxDisappeared:
                    self.deregister(oid)
            return {}

        inputCentroids = []
        for (x1, y1, x2, y2) in rects:
            cX = int((x1 + x2) / 2.0)
            cY = int((y1 + y2) / 2.0)
            inputCentroids.append((cX, cY))

        if len(self.objects) == 0:
            for c in inputCentroids:
                self.register(c)
            # return mapping from id -> rect
            return {oid: rects[i] for i, oid in enumerate(range(0, len(rects)))}

        # build arrays
        objectIDs = list(self.objects.keys())
        objectCentroids = list(self.objects.values())

        # distance matrix
        D = np.linalg.norm(np.array(objectCentroids)[:, None] - np.array(inputCentroids)[None, :], axis=2)

        rows = D.min(axis=1).argsort()
        cols = D.argmin(axis=1)[rows]

        usedRows = set()
        usedCols = set()
        assignments = {}

        for (r, c) in zip(rows, cols):
            if r in usedRows or c in usedCols:
                continue
            if D[r, c] > self.maxDistance:
                continue
            oid = objectIDs[r]
            self.objects[oid] = inputCentroids[c]
            self.disappeared[oid] = 0
            assignments[oid] = rects[c]
            usedRows.add(r)
            usedCols.add(c)

        # unmatched input -> register
        for i in range(len(inputCentroids)):
            if i not in usedCols:
                self.register(inputCentroids[i])

        # unmatched objects -> increase disappeared
        for i in range(len(objectCentroids)):
            if i not in usedRows:
                oid = objectIDs[i]
                self.disappeared[oid] += 1
                if self.disappeared[oid] > self.maxDisappeared:
                    self.deregister(oid)

        # build result mapping current ids to nearest rect
        results = {}
        for oid, centroid in self.objects.items():
            # find closest rect
            dists = [np.linalg.norm(np.array(centroid) - np.array(((x1 + x2) / 2.0, (y1 + y2) / 2.0))) for (x1, y1, x2, y2) in rects]
            if len(dists) == 0:
                continue
            idx = int(np.argmin(dists))
            results[oid] = rects[idx]
        return results


def iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    interW = max(0, xB - xA)
    interH = max(0, yB - yA)
    interArea = interW * interH
    boxAArea = max(0, boxA[2] - boxA[0]) * max(0, boxA[3] - boxA[1])
    boxBArea = max(0, boxB[2] - boxB[0]) * max(0, boxB[3] - boxB[1])
    if boxAArea + boxBArea - interArea == 0:
        return 0.0
    return interArea / float(boxAArea + boxBArea - interArea)


def ensure_dir(p):
    if not os.path.exists(p):
        os.makedirs(p, exist_ok=True)


def run(args):
    if YOLO is None:
        print("Please install ultralytics: pip install ultralytics")
        return

    model = YOLO(args.model)

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        print("Failed to open input video:", args.input)
        return

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0

    # Writer - MJPG for browser compatibility
    fourcc = cv2.VideoWriter_fourcc(*'MJPG')
    out = cv2.VideoWriter(args.output, fourcc, fps, (width, height))

    ensure_dir(args.violations_dir)
    csv_file = args.log_csv
    is_new_csv = not os.path.exists(csv_file)
    csv_handle = open(csv_file, 'a', newline='', encoding='utf-8')
    csv_writer = csv.writer(csv_handle)
    if is_new_csv:
        csv_writer.writerow(['vehicle_id', 'timestamp', 'frame_number', 'violation_type'])

    tracker = CentroidTracker(maxDisappeared=50, maxDistance=120)
    violation_cooldown = {}  # vehicle_id -> last_frame_logged

    frame_no = 0
    start = time.time()
    print(f"Processing {args.input} -> {args.output} ({width}x{height} @ {fps}fps)")

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_no += 1

        # Run inference (YOLOv8)
        results = model.predict(frame, imgsz=args.imgsz, conf=args.confidence, verbose=False)
        # ultralytics returns a list; take first
        dets = results[0]

        person_boxes = []
        motorcycle_boxes = []
        helmet_boxes = []

        # Parse detections
        for r in dets.boxes:
            cls = int(r.cls.cpu().numpy()) if hasattr(r, 'cls') else int(r.cls)
            conf = float(r.conf.cpu().numpy()) if hasattr(r, 'conf') else float(r.conf)
            x1, y1, x2, y2 = map(int, r.xyxy[0].cpu().numpy()) if hasattr(r, 'xyxy') else map(int, r.xyxy[0])
            name = dets.names.get(cls, str(cls))
            bbox = [x1, y1, x2, y2, conf]
            if name.lower() == 'person':
                person_boxes.append(bbox)
            elif name.lower() in ('motorcycle', 'motorbike', 'bike'):
                motorcycle_boxes.append(bbox)
            elif name.lower() == 'helmet':
                helmet_boxes.append(bbox)

        # tracker expects boxes without confidences
        moto_rects = [[b[0], b[1], b[2], b[3]] for b in motorcycle_boxes]
        tracked = tracker.update(moto_rects)

        # Build quick lookups
        person_list = [p[:4] for p in person_boxes]
        helmet_list = [h[:4] for h in helmet_boxes]

        # Annotate frame
        annotated = frame.copy()

        # Draw helmets (green)
        for hb in helmet_boxes:
            x1, y1, x2, y2, conf = hb
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (25, 200, 25), 2)
            cv2.putText(annotated, f"Helmet {conf:.2f}", (x1, y1-6), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (25,200,25), 2)

        # Draw persons (will show status later)
        for pb in person_boxes:
            x1, y1, x2, y2, conf = pb
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (200,200,200), 1)
            cv2.putText(annotated, f"Person {conf:.2f}", (x1, y2+14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200,200,200), 1)

        # Process tracked motorcycles and detect violations
        for vid, bbox in tracked.items():
            x1, y1, x2, y2 = map(int, bbox)
            # draw motorcycle box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), (180,140,255), 2)
            cv2.putText(annotated, f"VehID:{vid}", (x1, y1-6), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (180,140,255), 2)

            # find overlapping person
            overlapping_person = None
            for p in person_list:
                if iou(bbox, p) > 0.1:
                    overlapping_person = p
                    break

            helmet_present = False
            if overlapping_person is not None:
                for h in helmet_list:
                    if iou(overlapping_person, h) > 0.25:
                        helmet_present = True
                        break

            if helmet_present:
                # show green label on person region
                px1, py1, px2, py2 = map(int, overlapping_person)
                cv2.rectangle(annotated, (px1, py1), (px2, py2), (25,200,25), 2)
                cv2.putText(annotated, f"Helmet Detected", (px1, py1-8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (25,200,25), 2)
            else:
                # Violation: No Helmet
                if overlapping_person is not None:
                    px1, py1, px2, py2 = map(int, overlapping_person)
                    cv2.rectangle(annotated, (px1, py1), (px2, py2), (0,0,255), 3)
                    cv2.putText(annotated, f"No Helmet", (px1, py1-8), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)

                # Log violation only if cooldown passed
                last_logged = violation_cooldown.get(vid, -9999)
                if frame_no - last_logged > args.cooldown_frames:
                    ts = datetime.now().isoformat()
                    # save crop image
                    crop = annotated[max(0,y1-20):min(height,y2+20), max(0,x1-20):min(width,x2+20)]
                    vname = f"violation_f{frame_no}_v{vid}.jpg"
                    cv2.imwrite(os.path.join(args.violations_dir, vname), crop)
                    csv_writer.writerow([vid, ts, frame_no, 'No Helmet'])
                    csv_handle.flush()
                    violation_cooldown[vid] = frame_no
                    print(f"Logged violation: vehicle={vid} frame={frame_no} ts={ts}")

        # Write annotated frame to output
        out.write(annotated)

        # Optional: show preview window (disabled by default)
        if args.preview:
            cv2.imshow('processed', annotated)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    out.release()
    csv_handle.close()
    if args.preview:
        cv2.destroyAllWindows()
    elapsed = time.time() - start
    print(f"Processing completed in {elapsed:.1f}s, frames={frame_no}, avg fps={frame_no/elapsed:.2f}" )


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument('--model', required=True, help='Path to YOLOv8 model (.pt)')
    p.add_argument('--input', required=True, help='Input video path')
    p.add_argument('--output', default='output_processed.avi', help='Output processed video path (.avi recommended)')
    p.add_argument('--violations-dir', default='violations', help='Directory to save violation images')
    p.add_argument('--log-csv', default='violations_log.csv', help='CSV file to append violation logs')
    p.add_argument('--imgsz', type=int, default=640)
    p.add_argument('--confidence', type=float, default=0.35)
    p.add_argument('--preview', action='store_true')
    p.add_argument('--cooldown-frames', type=int, default=90, help='Frames to wait before logging same vehicle again')
    return p.parse_args()


if __name__ == '__main__':
    args = parse_args()
    run(args)
