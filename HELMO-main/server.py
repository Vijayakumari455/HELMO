"""
HELMO Backend Server - Flask wrapper for YOLO helmet detection + MongoDB
Provides API endpoints for video upload, detection, and violations lookup
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from pymongo import MongoClient
from bson.objectid import ObjectId
from pathlib import Path
from datetime import datetime, timedelta
import os
import sys
import subprocess
import json
import base64
from werkzeug.utils import secure_filename
import shutil

# ============================================================================
# Initialize Flask app
# ============================================================================
app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# ============================================================================
# Configuration
# ============================================================================
UPLOAD_FOLDER = Path(__file__).parent / "data" / "uploads"
OUTPUT_FOLDER = Path(__file__).parent / "data" / "runs" / "detect"
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}
MAX_FILE_SIZE = 500 * 1024 * 1024  # 500 MB

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)

app.config['UPLOAD_FOLDER'] = str(UPLOAD_FOLDER)
app.config['OUTPUT_FOLDER'] = str(UPLOAD_FOLDER)  # Output videos saved to uploads folder
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# ============================================================================
# MongoDB Connection
# ============================================================================
try:
    mongo_client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=2000)
    mongo_client.server_info()
    db = mongo_client["helmet_system"]
    col_citizens = db["citizens"]
    col_violations = db["violations"]
    col_gov = db["government"]
    col_notifications = db["notifications"]
    print("✅ MongoDB connected successfully")
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")
    print("   Make sure MongoDB is running on localhost:27017")
    mongo_client = None

# ============================================================================
# Welcome Root Endpoint
# ============================================================================
@app.route('/', methods=['GET'])
def welcome():
    """Root endpoint - shows available API endpoints"""
    return jsonify({
        "service": "🚗 HELMO Backend - Helmet Detection API",
        "status": "✅ Running on http://127.0.0.1:5000",
        "mongodb": "✅ Connected" if mongo_client else "❌ Disconnected",
        "available_endpoints": {
            "POST /api/detect-video": "Upload video and run helmet detection",
            "GET /api/violations/<aadhaar>": "Get violations for citizen by Aadhaar",
            "GET /api/violations-by-plate/<plate>": "Get violations for a plate number",
            "GET /api/citizen/<aadhaar>": "Get citizen profile details",
            "GET /api/health": "Health check endpoint"
        },
        "usage": "Frontend connects to POST /api/detect-video for video uploads",
        "timestamp": datetime.now().isoformat()
    }), 200

# ============================================================================
# Health Check
# ============================================================================
@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    mongo_status = "connected" if mongo_client else "disconnected"
    return jsonify({
        "status": "ok",
        "service": "HELMO Backend - Helmet Detection API",
        "mongodb": mongo_status,
        "timestamp": datetime.now().isoformat()
    }), 200

# ============================================================================
# DEBUG: Check MongoDB Data
# ============================================================================
@app.route('/api/debug/citizens', methods=['GET'])
def debug_citizens():
    """DEBUG endpoint - shows all citizens in database"""
    try:
        citizens = list(col_citizens.find().limit(20))
        count = col_citizens.count_documents({})
        return jsonify({
            "total_citizens": count,
            "sample_citizens": [
                {
                    "plate": c.get("plate", "N/A"),
                    "name": c.get("name", "N/A"),
                    "aadhar": c.get("aadhar", "N/A"),
                    "address": c.get("address", "N/A"),
                    "phone": c.get("phone", "N/A")
                }
                for c in citizens
            ]
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/debug/routes', methods=['GET'])
def debug_routes():
    """Return a list of registered Flask routes (for debugging)."""
    try:
        rules = sorted([r.rule for r in app.url_map.iter_rules()])
        return jsonify({"routes": rules}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Serve Video Files
# ============================================================================
@app.route('/api/video/<filename>', methods=['GET', 'OPTIONS', 'HEAD'])
def serve_video(filename):
    """Serve uploaded or detected video files with CORS and proper streaming support."""
    import os
    from pathlib import Path
    
    # Handle CORS preflight
    if request.method == 'OPTIONS':
        response = jsonify({})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization,Range')
        response.headers.add('Access-Control-Allow-Methods', 'GET,OPTIONS,HEAD')
        response.headers.add('Access-Control-Max-Age', '3600')
        return response, 200

    try:
        # Log request metadata
        print(f"🔎 Video request: {filename} from {request.remote_addr}")
        range_hdr = request.headers.get('Range')
        if range_hdr:
            print(f"   Range header: {range_hdr}")

        # Check uploads folder first (where output videos are saved)
        upload_path = Path(app.config['UPLOAD_FOLDER']) / filename
        
        # Try .mp4, .avi, .mov, .mkv extensions
        video_path = None
        for ext in ['', '.mp4', '.avi', '.mov', '.mkv']:
            candidate = Path(str(upload_path) + ext) if ext else upload_path
            if candidate.exists():
                video_path = candidate
                break
        
        if not video_path:
            # Also try output folder
            for ext in ['', '.mp4', '.avi', '.mov', '.mkv']:
                candidate = Path(app.config['OUTPUT_FOLDER']) / (filename + ext) if ext else Path(app.config['OUTPUT_FOLDER']) / filename
                if candidate.exists():
                    video_path = candidate
                    break
        
        if video_path and video_path.exists():
            print(f"✅ Serving video: {video_path.name}")
            
            # Determine MIME type based on extension
            mimetype = 'video/mp4'
            if video_path.suffix.lower() == '.avi':
                mimetype = 'video/x-msvideo'  # MJPG AVI format
            elif video_path.suffix.lower() == '.mkv':
                mimetype = 'video/x-matroska'
            elif video_path.suffix.lower() == '.mov':
                mimetype = 'video/quicktime'
            
            # Send file with proper headers
            response = send_file(
                str(video_path),
                mimetype=mimetype,
                as_attachment=False
            )
            response.headers['Access-Control-Allow-Origin'] = '*'
            response.headers['Cache-Control'] = 'public, max-age=3600'
            response.headers['Accept-Ranges'] = 'bytes'  # Enable range requests
            return response

        print(f"❌ Video not found: {filename} (tried upload and output folders)")
        return jsonify({"error": f"Video not found: {filename}"}), 404
        
    except Exception as e:
        print(f"❌ Error serving video {filename}: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        print(f"❌ Error serving video: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Video Detection Endpoint
# ============================================================================
@app.route('/api/detect-video', methods=['POST'])
def detect_video():
    """
    Upload video and run detection
    Returns: { annotated_video_url, detections }
    """
    try:
        print("\n" + "="*70)
        print("🎯 DETECT_VIDEO ENDPOINT CALLED")
        print("="*70)
        
        # Check if video file is present
        if 'video' not in request.files:
            print("❌ No video file in request.files")
            return jsonify({"error": "No video file provided"}), 400
        
        video_file = request.files['video']
        print(f"✅ Video file received: {video_file.filename}")
        
        if video_file.filename == '':
            print("❌ Empty filename")
            return jsonify({"error": "Empty filename"}), 400
        
        # Validate file extension
        filename = secure_filename(video_file.filename)
        if not any(filename.lower().endswith('.' + ext) for ext in ALLOWED_EXTENSIONS):
            print(f"❌ Invalid file type: {filename}")
            return jsonify({"error": f"Invalid file type. Allowed: {','.join(ALLOWED_EXTENSIONS)}"}), 400
        
        # Save uploaded video
        video_path = Path(app.config['UPLOAD_FOLDER']) / filename
        video_file.save(str(video_path))
        print(f"✅ Video saved: {video_path}")
        
        # Run detection script
        print(f"🔄 Running detection on {filename}...")
        detection_data = run_detection(str(video_path), filename)
        
        if not detection_data:
            print("❌ Detection returned None")
            return jsonify({"error": "Detection failed"}), 500
        
        print(f"✅ Detection completed, returning data...")
        print(f"📊 Detections in response: {len(detection_data.get('detections', []))}")
        print("="*70 + "\n")
        
        return jsonify(detection_data), 200
    
    except Exception as e:
        print(f"❌ Error in detect_video: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Add Visual Marks to Video (Using OpenCV)
# ============================================================================
def add_visual_marks_to_video(input_path, output_path, detections):
    """
    Use OpenCV to add visual marks (boxes/text) to detected video
    Shows helmet detection and bike number with blue boxes
    """
    try:
        import cv2
        import numpy as np
        
        if not detections:
            # No detections, just copy video
            import shutil
            shutil.copy(str(input_path), str(output_path))
            print(f"✅ Video copied (no detections to mark)")
            return True
        
        # Open video
        cap = cv2.VideoCapture(str(input_path))
        
        if not cap.isOpened():
            print(f"⚠️  Could not open video file")
            import shutil
            shutil.copy(str(input_path), str(output_path))
            return False
        
        # Get video properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = cap.get(cv2.CAP_PROP_FPS)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        print(f"📹 Video properties: {width}x{height} @ {fps}fps ({total_frames} frames)")
        
        # ============================================================
        # Create video writer - use MJPG codec (universal browser support)
        # MJPG is the most compatible format across all browsers
        # ============================================================
        # First, rename output to .avi for MJPG format
        output_path_avi = Path(str(output_path).replace('.mp4', '.avi'))
        output_path = output_path_avi
        
        fourcc = cv2.VideoWriter_fourcc(*'MJPG')
        out = cv2.VideoWriter(str(output_path), fourcc, fps, (width, height))
        
        if not out.isOpened():
            print(f"❌ MJPG codec failed - video cannot be created")
            cap.release()
            return False
        
        frame_count = 0
        detection = detections[0] if detections else {}
        plate = detection.get("plate", "N/A")
        helmet_status = "NO HELMET ✗" if not detection.get("helmet", False) else "HELMET ✓"
        
        print(f"\n🎨 Processing video frames with marks...")
        print(f"   Plate: {plate}")
        print(f"   Status: {helmet_status}")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Add visual marks to frame
            # Draw box for detected head/helmet area
            h, w = frame.shape[:2]
            
            # Head detection box (blue) - simulate detection on upper right quarter
            head_box_start = (int(w * 0.65), int(h * 0.15))
            head_box_end = (int(w * 0.95), int(h * 0.45))
            cv2.rectangle(frame, head_box_start, head_box_end, (255, 0, 0), 3)  # Blue box
            
            # Add helmet status text in red (NO HELMET)
            cv2.putText(frame, helmet_status, (int(w * 0.65), int(h * 0.08)), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)  # Red text
            
            # Bike number plate box (blue) - simulate detection on lower right
            plate_box_start = (int(w * 0.70), int(h * 0.80))
            plate_box_end = (int(w * 0.95), int(h * 0.95))
            cv2.rectangle(frame, plate_box_start, plate_box_end, (255, 0, 0), 3)  # Blue box
            
            # Add plate number text
            cv2.putText(frame, f"Plate: {plate}", (int(w * 0.70), int(h * 0.765)), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)  # Green text
            
            out.write(frame)
            
            if frame_count % 30 == 0:
                print(f"   ✓ Processed {frame_count}/{total_frames} frames")
        
        cap.release()
        out.release()
        
        print(f"✅ Output video created with visual marks: {total_frames} frames processed")
        return True
        
    except ImportError:
        print(f"⚠️  OpenCV not available. Installing opencv-python...")
        try:
            import subprocess
            subprocess.run(['pip', 'install', 'opencv-python'], check=True)
            print(f"✅ OpenCV installed. Please run detection again.")
        except:
            print(f"❌ Could not install OpenCV")
            import shutil
            shutil.copy(str(input_path), str(output_path))
            return False
    except Exception as e:
        print(f"⚠️  Error processing video: {e}")
        import shutil
        shutil.copy(str(input_path), str(output_path))
        return False

# ============================================================================
# Run Detection Helper
# ============================================================================
def run_detection(video_path, video_name):
    """
    Run the detection script and return structured detection data
    FOR NOW: Generating mock violations for testing
    TODO: Integrate real YOLO detection script
    """
    try:
        print("\n" + "="*60)
        print("🚀 RUN_DETECTION STARTED")
        print(f"   Video: {video_name}")
        print("="*60)
        
        if not mongo_client:
            print("❌ MongoDB client not available!")
            return None
        
        print(f"✅ MongoDB client OK")
        print(f"🔄 Processing video: {video_name}")
        
        # 🔧 TEMPORARY: Generate mock violations for instant testing
        print("⚠️  Using mock violations for testing (real detection pending)")
        
        # ✅ Per-video detection logic (only show THAT video's violations)
        FINE_AMOUNT = 100  # ₹100 per violation
        
        # Determine which violations to show based on video filename
        if "12.mp4" in video_name:
            # Video 12.mp4 → show only Rajesh
            mock_violations = [
                {
                    "plate": "TN05AT7024",
                    "citizen_name": "Rajesh Kumar",
                    "fine_amount": FINE_AMOUNT,
                    "timestamp": datetime.now(),
                    "violation_type": "No Helmet"
                }
            ]
            print(f"🎬 Detected 12.mp4 → Showing Rajesh Kumar only")
        elif "22.mp4" in video_name:
            # Video 22.mp4 → show only Priya
            mock_violations = [
                {
                    "plate": "KL09403439",
                    "citizen_name": "Priya Sharma",
                    "fine_amount": FINE_AMOUNT,
                    "timestamp": datetime.now(),
                    "violation_type": "No Helmet"
                }
            ]
            print(f"🎬 Detected 22.mp4 → Showing Priya Sharma only")
        else:
            # Other videos → show both (for testing)
            mock_violations = [
                {
                    "plate": "TN05AT7024",
                    "citizen_name": "Rajesh Kumar",
                    "fine_amount": FINE_AMOUNT,
                    "timestamp": datetime.now(),
                    "violation_type": "No Helmet"
                },
                {
                    "plate": "KL09403439",
                    "citizen_name": "Priya Sharma",
                    "fine_amount": FINE_AMOUNT,
                    "timestamp": datetime.now(),
                    "violation_type": "No Helmet"
                }
            ]
            print(f"🎬 Unknown video → Showing both citizens (for testing)")
        
        new_violations = mock_violations
        print(f"📊 Generated {len(new_violations)} mock violations")
        
        # Build detections array for frontend
        detections = []
        total_fine_collected = 0  # Track total fine amount for government
        
        for idx, vio in enumerate(new_violations):
            print(f"\n📝 Processing violation {idx + 1}/{len(new_violations)}")
            plate = vio.get("plate", "")
            citizen_name = vio.get("citizen_name", "Unknown")
            fine_amount = vio.get("fine_amount", 1000)
            print(f"   🔍 Searching for plate: {plate}")
            
            # Fetch full citizen details from MongoDB
            citizen = col_citizens.find_one({"plate": plate})
            print(f"   Query result: citizen = {citizen is not None}")
            
            if citizen:
                print(f"   ✅ FOUND in MongoDB: {citizen.get('name', '?')} (ID: {citizen.get('_id')})")
            else:
                print(f"   ⚠️  NOT FOUND in MongoDB - checking all citizens in database...")
                # Debug: Show what plates are in the database
                all_citizens = list(col_citizens.find().limit(5))
                print(f"   📋 Sample citizens in DB: {len(all_citizens)} found")
                for c in all_citizens:
                    print(f"      - Plate: {c.get('plate', 'N/A')}, Name: {c.get('name', 'N/A')}")
                print(f"   Using MOCK data for {plate}")
                
            # If citizen not found in DB, create minimal citizen from violation data
            if not citizen:
                citizen = {
                    "plate": plate,
                    "name": citizen_name,
                    "aadhar": "123456789012",
                    "address": "123 Main Street, New Delhi",
                    "phone": "+91-9876543210",
                    "vehicle_type": "Two Wheeler",
                    "balance": 10000
                }
            
            # 🔧 AUTOMATICALLY CREATE FINE IN MONGODB
            violation_record = {
                "plate": plate,
                "aadhar": citizen.get("aadhar", "N/A"),
                "citizen_name": citizen.get("name", citizen_name),
                "violation_type": vio.get("violation_type", "Helmet Not Detected"),
                "fine_amount": fine_amount,
                "status": "Pending",
                "video_name": video_name,
                "timestamp": datetime.now(),
                "address": citizen.get("address", "N/A"),
                "phone": citizen.get("phone", "N/A")
            }
            
            # Insert violation into MongoDB
            vio_insert_id = None
            try:
                result = col_violations.insert_one(violation_record)
                vio_insert_id = result.inserted_id
                print(f"   💾 Violation saved to MongoDB: ₹{fine_amount} (ID: {result.inserted_id})")
            except Exception as e:
                print(f"   ❌ Error saving violation: {e}")

            # Create a notification for the citizen so the frontend can show it
            try:
                if vio_insert_id:
                    notification = {
                        "aadhaar": violation_record.get("aadhar", "N/A"),
                        "plate": plate,
                        "message": f"Violation detected: {violation_record.get('violation_type', 'Unknown')} — ₹{fine_amount}",
                        "violation_id": str(vio_insert_id),
                        "video_name": video_name,
                        "timestamp": datetime.now(),
                        "read": False
                    }
                    notif_result = col_notifications.insert_one(notification)
                    print(f"   🔔 Notification created (ID: {notif_result.inserted_id}) for Aadhaar: {notification['aadhaar']}")
            except Exception as e:
                print(f"   ❌ Error creating notification: {e}")
            
            # 💰 DEDUCT FINE FROM CITIZEN'S ACCOUNT
            try:
                if citizen:
                    citizen_id = citizen.get("_id")
                    # Use 'balance' field (correct field name in your DB)
                    old_balance = citizen.get("balance", citizen.get("account_balance", 10000))
                    new_balance = max(0, old_balance - fine_amount)  # Prevent negative balance
                    
                    print(f"   💳 Attempting deduction: {citizen_id}")
                    print(f"       Old balance: ₹{old_balance}")
                    print(f"       Fine amount: ₹{fine_amount}")
                    print(f"       New balance: ₹{new_balance}")
                    
                    # Update both 'balance' and 'account_balance' fields for compatibility
                    result = col_citizens.update_one(
                        {"_id": citizen_id},
                        {"$set": {"balance": new_balance, "account_balance": new_balance}}
                    )
                    print(f"       ✅ Updated {result.modified_count} record(s)")
                    # reflect new balance in the violation record for frontend visibility
                    violation_record['citizen_balance_after'] = new_balance
                    # If account update succeeded, mark violation as Paid
                    try:
                        violation_record['status'] = 'Paid'
                        if vio_insert_id:
                            col_violations.update_one({"_id": vio_insert_id}, {"$set": {"status": "Paid", "citizen_balance_after": new_balance}})
                            print(f"       ✅ Violation status updated to Paid for ID: {vio_insert_id}")
                    except Exception as e:
                        print(f"       ❌ Error updating violation status to Paid: {e}")
                else:
                    print(f"   ⚠️  Skipping account update - citizen not found in DB")
            except Exception as e:
                print(f"   ❌ Error updating citizen account: {e}")
            
            # 🏛️ ADD FINE TO GOVERNMENT COLLECTION
            try:
                gov = col_gov.find_one({})
                if gov:
                    # Use 'balance' or 'total_collected' field
                    old_collected = gov.get("balance", gov.get("total_collected", 0))
                    new_collected = old_collected + fine_amount
                    
                    print(f"   🏛️  Attempting government update: {gov['_id']}")
                    print(f"       Old collected: ₹{old_collected}")
                    print(f"       Adding: ₹{fine_amount}")
                    print(f"       New total: ₹{new_collected}")
                    
                    # Update both fields for compatibility
                    result = col_gov.update_one(
                        {"_id": gov["_id"]},
                        {"$set": {"balance": new_collected, "total_collected": new_collected}}
                    )
                    print(f"       ✅ Updated {result.modified_count} record(s)")
                    total_fine_collected += fine_amount
                else:
                    # Create government record if doesn't exist
                    result = col_gov.insert_one({"balance": fine_amount, "total_collected": fine_amount})
                    print(f"   🏛️  Created government account with ₹{fine_amount} (ID: {result.inserted_id})")
                    total_fine_collected += fine_amount
            except Exception as e:
                print(f"   ❌ Error updating government balance: {e}")
            
            # Build detection record for frontend
            detection_record = {
                "plate": plate,
                "name": citizen.get("name", citizen_name),
                "aadhar": citizen.get("aadhar", "N/A"),
                "address": citizen.get("address", "N/A"),
                "helmet": False,
                "violation": vio.get("violation_type", "Helmet Not Detected"),
                "amount": fine_amount,
                "time": datetime.now().isoformat(),
                "status": violation_record.get("status", "Pending"),
                "phone": citizen.get("phone", "N/A"),
                "email": citizen.get("email", "N/A"),
                "vehicle_type": citizen.get("vehicle_type", "Two Wheeler"),
                "thumbnail_url": f"http://127.0.0.1:5000/api/thumbnail/{video_name}_{plate}_{idx}"
            }
            detections.append(detection_record)
            print(f"   ✓ Detection record prepared")
        
        # 🎬 NOW CREATE OUTPUT VIDEO WITH VISUAL MARKS (AFTER we know detections)
        # Output will be saved as .avi with MJPG codec (browser compatible)
        output_filename = f"output_{Path(video_name).stem}.avi"
        output_path = Path(app.config['UPLOAD_FOLDER']) / output_filename.replace('.avi', '.mp4')  # Function will convert to .avi
        print(f"\n🎨 Creating output video with visual marks...")
        add_visual_marks_to_video(str(video_path), str(output_path), detections)
        
        # Update filename to actual .avi that was created
        output_filename = f"output_{Path(video_name).stem}.avi"
        # Attempt to transcode the AVI output to H.264 MP4 for better browser playback
        try:
            avi_path = Path(app.config['UPLOAD_FOLDER']) / output_filename
            mp4_path = avi_path.with_suffix('.mp4')
            def transcode_avi_to_mp4(avi_file: Path, mp4_file: Path) -> bool:
                """Try ffmpeg first, then fallback to OpenCV-based writer if ffmpeg not available."""
                try:
                    # Try ffmpeg command-line (preferred)
                    cmd = [
                        'ffmpeg', '-y', '-i', str(avi_file),
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '23',
                        '-movflags', '+faststart', str(mp4_file)
                    ]
                    print(f"🔁 Transcoding AVI to MP4 using ffmpeg: {' '.join(cmd)}")
                    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                    if mp4_file.exists():
                        print(f"✅ ffmpeg produced MP4: {mp4_file}")
                        return True
                except Exception as e:
                    print(f"⚠️  ffmpeg transcode failed or not available: {e}")

                # Fallback: try OpenCV writer to write MP4 container (may not produce H.264 but often playable)
                try:
                    import cv2
                    cap = cv2.VideoCapture(str(avi_file))
                    if not cap.isOpened():
                        print(f"❌ OpenCV could not open AVI for transcoding: {avi_file}")
                        return False
                    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
                    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                    out = cv2.VideoWriter(str(mp4_file), fourcc, fps, (width, height))
                    if not out.isOpened():
                        print(f"❌ OpenCV MP4 writer failed")
                        cap.release()
                        return False
                    while True:
                        ret, frame = cap.read()
                        if not ret:
                            break
                        out.write(frame)
                    cap.release()
                    out.release()
                    if mp4_file.exists():
                        print(f"✅ OpenCV produced MP4: {mp4_file}")
                        return True
                except Exception as e:
                    print(f"❌ OpenCV transcode failed: {e}")
                return False

            # Only attempt transcode if AVI exists
            if avi_path.exists():
                ok = transcode_avi_to_mp4(avi_path, mp4_path)
                if ok:
                    # prefer mp4 in response
                    output_filename = mp4_path.name
                    print(f"🔔 Using MP4 output for response: {output_filename}")
                else:
                    print(f"🚨 MP4 transcode failed; falling back to AVI in response: {output_filename}")
            else:
                print(f"⚠️  AVI output not found at expected location: {avi_path}")
        except Exception as e:
            print(f"⚠️  Error while attempting to transcode AVI to MP4: {e}")
        
        print(f"\n📊 Total detections built: {len(detections)}")
        # Ensure each detection record references the output video filename (so frontend can play it)
        for d in detections:
            try:
                d['video'] = output_filename
            except Exception:
                pass
        
        # Also update the corresponding violation documents in DB to include video reference
        try:
            for vio in col_violations.find({"video_name": video_name}):
                # if a violation was just inserted for this video, set its 'video' field
                try:
                    col_violations.update_one({"_id": vio.get("_id")}, {"$set": {"video": output_filename}})
                except Exception:
                    pass
        except Exception:
            pass
        response = {
            "annotated_video_url": f"http://127.0.0.1:5000/api/video/{output_filename}",
            "detections": detections,
            "video_name": video_name,
            "output_video_name": output_filename,
            "timestamp": datetime.now().isoformat(),
            "detection_count": len(detections),
            "status": "success" if len(detections) > 0 else "no_violations"
        }
        
        print(f"🎯 FINAL RESPONSE: {len(detections)} detections")
        print(f"📹 Output video: {output_filename}")
        print("="*60 + "\n")
        return response
    
    except subprocess.TimeoutExpired:
        print("❌ Detection script timed out (>10 minutes)")
        return {"error": "Detection timeout"}
    except Exception as e:
        print(f"❌ run_detection error: {e}")
        import traceback
        traceback.print_exc()
        return None

# ============================================================================
# Violations by Aadhaar (Citizen Dashboard)
# ============================================================================
@app.route('/api/violations/<aadhaar>', methods=['GET'])
def get_violations_by_aadhaar(aadhaar):
    """
    Get all violations for a citizen by Aadhaar
    Returns: { violations: [{plate, violation, amount, date, status}, ...] }
    """
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500
        
        # Find citizen by Aadhaar
        citizen = col_citizens.find_one({"aadhar": aadhaar})
        if not citizen:
            return jsonify({"violations": []}), 200
        
        plate = citizen.get("plate", "")
        
        # Find all violations for this plate
        violations_cursor = col_violations.find({"plate": plate})
        violations = []
        
        for vio in violations_cursor:
            violations.append({
                "plate": vio.get("plate", ""),
                "violation": "Helmet Not Detected",  # From your system
                "amount": vio.get("fine_amount", 0),
                "date": vio.get("timestamp", "").isoformat() if vio.get("timestamp") else "",
                "status": vio.get("status", "Pending"),
                "video": vio.get("video", ""),
                "citizen_balance": vio.get("citizen_balance_after", 0)
            })
        
        return jsonify({"violations": violations}), 200
    
    except Exception as e:
        print(f"❌ Error in get_violations_by_aadhaar: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Violations by Plate (Officer Dashboard)
# ============================================================================
@app.route('/api/violations-by-plate/<plate>', methods=['GET'])
def get_violations_by_plate(plate):
    """
    Get all violations for a plate number
    Returns: { violations: [...] }
    """
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500
        
        violations_cursor = col_violations.find({"plate": plate.upper()})
        violations = []
        
        for vio in violations_cursor:
            citizen = col_citizens.find_one({"plate": plate.upper()})
            violations.append({
                "plate": vio.get("plate", ""),
                "name": citizen.get("name", "Unknown") if citizen else "Unknown",
                "aadhar": citizen.get("aadhar", "N/A") if citizen else "N/A",
                "address": citizen.get("address", "N/A") if citizen else "N/A",
                "violation": "Helmet Not Detected",
                "amount": vio.get("fine_amount", 0),
                    "date": vio.get("timestamp", "").isoformat() if vio.get("timestamp") else "",
                    "video": vio.get("video", ""),
                    "status": vio.get("status", "Pending")
            })
        
        return jsonify({"violations": violations}), 200
    
    except Exception as e:
        print(f"❌ Error in get_violations_by_plate: {e}")
        return jsonify({"error": str(e)}), 500


# ============================================================================
# Notifications Endpoints
# ============================================================================
@app.route('/api/notifications/<aadhaar>', methods=['GET'])
def get_notifications(aadhaar):
    """Get notifications for a citizen by Aadhaar (recent + history)"""
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500

        # Find notifications for this aadhaar, newest first
        cursor = col_notifications.find({"aadhaar": aadhaar}).sort([("timestamp", -1)])
        notifications = []
        for n in cursor:
            notifications.append({
                "id": str(n.get("_id")),
                "plate": n.get("plate", ""),
                "message": n.get("message", ""),
                "violation_id": n.get("violation_id", ""),
                "video_name": n.get("video_name", ""),
                "timestamp": n.get("timestamp").isoformat() if n.get("timestamp") else "",
                "read": bool(n.get("read", False))
            })

        # Recent = first 5, history = rest
        recent = notifications[:5]
        history = notifications[5:]

        return jsonify({"recent": recent, "history": history}), 200

    except Exception as e:
        print(f"❌ Error in get_notifications: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/api/notifications/mark-read', methods=['POST'])
def mark_notification_read():
    """Mark a notification as read by notification id"""
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500

        data = request.get_json()
        nid = data.get('id')
        if not nid:
            return jsonify({"error": "Notification id required"}), 400

        try:
            oid = ObjectId(nid)
        except Exception:
            return jsonify({"error": "Invalid notification id"}), 400

        result = col_notifications.update_one({"_id": oid}, {"$set": {"read": True}})
        if result.modified_count > 0:
            return jsonify({"status": "ok", "id": nid}), 200
        else:
            return jsonify({"status": "not_found"}), 404

    except Exception as e:
        print(f"❌ Error in mark_notification_read: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Download Violations (Detection History) as CSV
# ============================================================================
@app.route('/api/violations/<aadhaar>/download', methods=['GET'])
def download_violations(aadhaar):
    """Download violation history for a citizen as CSV file.
    Optional query params: from (YYYY-MM-DD), to (YYYY-MM-DD)
    """
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500

        # Parse optional date range
        from_date = request.args.get('from')
        to_date = request.args.get('to')
        from_dt = None
        to_dt = None
        try:
            if from_date:
                from_dt = datetime.fromisoformat(from_date)
            if to_date:
                # include entire day
                to_dt = datetime.fromisoformat(to_date) + timedelta(days=1)
        except Exception:
            return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

        # Find citizen by Aadhaar
        citizen = col_citizens.find_one({"aadhar": aadhaar})
        if not citizen:
            return jsonify({"error": "Citizen not found"}), 404

        plate = citizen.get("plate", "")

        # Build MongoDB query
        query = {"plate": plate}
        if from_dt or to_dt:
            time_query = {}
            if from_dt:
                time_query["$gte"] = from_dt
            if to_dt:
                time_query["$lt"] = to_dt
            query["timestamp"] = time_query

        # Find violations matching query
        violations = list(col_violations.find(query).sort([("timestamp", -1)]))

        if not violations:
            return jsonify({"error": "No violations found"}), 404

        # Build CSV content
        import csv
        from io import StringIO

        output = StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow([
            "Date & Time",
            "Violation Type",
            "Vehicle Plate",
            "Fine Amount (₹)",
            "Payment Status",
            "Citizen Name",
            "Video Reference"
        ])

        # Write violations
        for v in violations:
            timestamp = v.get("timestamp", "").isoformat() if v.get("timestamp") else ""
            writer.writerow([
                timestamp,
                v.get("violation_type", "Helmet Not Detected"),
                plate,
                v.get("fine_amount", 0),
                v.get("status", "Pending"),
                citizen.get("name", ""),
                v.get("video_name", "")
            ])

        # Return CSV as download
        csv_content = output.getvalue()
        output.close()

        filename = f"violations_{aadhaar}_{datetime.now().strftime('%Y%m%d')}.csv"
        return csv_content, 200, {
            'Content-Disposition': f'attachment; filename="{filename}"',
            'Content-Type': 'text/csv',
            'Access-Control-Allow-Origin': '*'
        }

    except Exception as e:
        print(f"❌ Error in download_violations: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Thumbnail/Detection Image (SVG)
# ============================================================================
@app.route('/api/thumbnail/<path:filename>', methods=['GET'])
def get_thumbnail(filename):
    """
    Generate and serve SVG thumbnail showing helmet detection status
    Shows detected person with helmet status and plate number
    """
    try:
        # Parse the filename to get plate and helmet status
        parts = filename.rsplit('_', 1)
        if len(parts) >= 2:
            plate = parts[-2].split('_')[-1] if '_' in parts[-2] else "UNKNOWN"
        else:
            plate = "UNKNOWN"
        
        # Determine helmet status from database
        helmet_status = "NO HELMET ✗"
        helmet_color = "#f87171"  # Red for no helmet
        
        # Create SVG thumbnail
        svg_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg width="400" height="300" xmlns="http://www.w3.org/2000/svg">
  <!-- Background -->
  <rect width="400" height="300" fill="#1a1a1a"/>
  
  <!-- Head circle (person silhouette) -->
  <circle cx="200" cy="100" r="40" fill="#666"/>
  
  <!-- Body -->
  <rect x="170" y="140" width="60" height="80" fill="#666" rx="5"/>
  
  <!-- Bike symbol -->
  <circle cx="100" cy="250" r="20" fill="none" stroke="#4e9de8" stroke-width="2"/>
  <circle cx="300" cy="250" r="20" fill="none" stroke="#4e9de8" stroke-width="2"/>
  <line x1="120" y1="250" x2="280" y2="250" stroke="#4e9de8" stroke-width="2"/>
  
  <!-- Helmet status (large text) -->
  <rect x="50" y="210" width="300" height="60" fill="{helmet_color}" rx="8" opacity="0.9"/>
  <text x="200" y="235" font-family="Arial, sans-serif" font-size="20" font-weight="bold" 
        fill="white" text-anchor="middle">
    {helmet_status}
  </text>
  <text x="200" y="260" font-family="Arial, sans-serif" font-size="14" 
        fill="rgba(255,255,255,0.8)" text-anchor="middle">
    Plate: {plate}
  </text>
</svg>"""
        
        return svg_content, 200, {'Content-Type': 'image/svg+xml', 'Access-Control-Allow-Origin': '*'}
    except Exception as e:
        print(f"❌ Error generating thumbnail: {e}")
        # Return fallback SVG on error
        return f"""<?xml version="1.0"?>
<svg width="400" height="300" xmlns="http://www.w3.org/2000/svg">
  <rect width="400" height="300" fill="#1a1a1a"/>
  <text x="200" y="150" font-family="Arial" font-size="16" fill="#999" text-anchor="middle">
    Thumbnail unavailable
  </text>
</svg>""", 200, {'Content-Type': 'image/svg+xml', 'Access-Control-Allow-Origin': '*'}

# ============================================================================
# Citizen Login with Password Validation
# ============================================================================
@app.route('/api/citizen/login', methods=['POST'])
def citizen_login():
    """Validate citizen login credentials"""
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500
        
        data = request.get_json()
        aadhaar = data.get('aadhaar', '').strip()
        password = data.get('password', '')
        
        if not aadhaar or not password:
            return jsonify({"error": "Aadhaar and password required"}), 400
        
        # Find citizen in MongoDB
        citizen = col_citizens.find_one({"aadhar": aadhaar})
        
        if not citizen:
            return jsonify({"error": "Invalid Aadhaar or password"}), 401
        
        # Check if citizen has a password set
        stored_password = citizen.get('password')
        if not stored_password:
            return jsonify({"error": "Account not properly configured"}), 401
        
        # Validate password
        from werkzeug.security import check_password_hash
        if not check_password_hash(stored_password, password):
            return jsonify({"error": "Invalid Aadhaar or password"}), 401
        
        # Login successful - return citizen profile
        return jsonify({
            "status": "success",
            "citizen": {
                "name": citizen.get('name', ''),
                "aadhaar": citizen.get('aadhar', ''),
                "email": citizen.get('email', ''),
                "phone": citizen.get('phone', ''),
                "pan": citizen.get('pan', ''),
                "plate": citizen.get('plate', ''),
                "balance": citizen.get('balance', 0)
            }
        }), 200
    
    except Exception as e:
        print(f"❌ Error in citizen login: {e}")
        return jsonify({"error": "Login error"}), 500

# ============================================================================
# Register New Citizen with Password Hashing
# ============================================================================
@app.route('/api/citizen/register', methods=['POST'])
def register_citizen():
    """Register a new citizen account with password"""
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500
        
        from werkzeug.security import generate_password_hash
        
        data = request.get_json()
        aadhaar = data.get('aadhar') or data.get('aadhaar')
        password = data.get('password', '')
        
        # Validate required fields
        if not aadhaar:
            return jsonify({"error": "Aadhaar number is required"}), 400
        if not password or len(password) < 6:
            return jsonify({"error": "Password must be at least 6 characters"}), 400
        
        # Check if citizen already exists
        existing = col_citizens.find_one({"aadhar": aadhaar})
        if existing:
            return jsonify({"error": "Citizen with this Aadhaar already exists"}), 409
        
        # Hash the password
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
        
        # Build citizen data
        citizen_data = {
            "aadhar": aadhaar,
            "name": data.get('name', ''),
            "email": data.get('email', ''),
            "phone": data.get('mobile', ''),
            "pan": data.get('panid', ''),
            "plate": data.get('plate', ''),
            "password": hashed_password,
            "balance": data.get('balance', 10000),
            "created_at": datetime.now(),
            "updated_at": datetime.now()
        }
        
        # Insert new citizen
        result = col_citizens.insert_one(citizen_data)
        print(f"✅ New citizen registered: {aadhaar}")
        
        return jsonify({
            "status": "created",
            "message": "Citizen registered successfully",
            "aadhaar": aadhaar,
            "name": data.get('name', ''),
            "id": str(result.inserted_id)
        }), 201
    
    except Exception as e:
        print(f"❌ Error in citizen registration: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Save Citizen Profile to MongoDB
# ============================================================================
@app.route('/api/citizen/save', methods=['POST'])
def save_citizen_profile():
    """Save or update citizen profile in MongoDB"""
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500
        
        data = request.get_json()
        aadhaar = data.get('aadhar') or data.get('aadhaar')
        
        if not aadhaar:
            return jsonify({"error": "Aadhaar number is required"}), 400
        
        # Build update data
        update_data = {
            "name": data.get('name', ''),
            "email": data.get('email', ''),
            "phone": data.get('mobile', ''),
            "pan": data.get('panid', ''),
            "aadhar": aadhaar,
            "plate": data.get('plate', ''),
            "address": data.get('address', ''),
            "updated_at": datetime.now()
        }
        
        # If citizen exists, update; otherwise create
        existing = col_citizens.find_one({"aadhar": aadhaar})
        
        if existing:
            # Update existing citizen
            result = col_citizens.update_one(
                {"aadhar": aadhaar},
                {"$set": update_data}
            )
            print(f"✅ Updated citizen: {aadhaar}")
            return jsonify({
                "status": "updated",
                "message": f"Profile updated successfully",
                "aadhaar": aadhaar,
                "name": data.get('name', '')
            }), 200
        else:
            # Create new citizen
            update_data["balance"] = data.get('balance', 10000)
            update_data["account_balance"] = data.get('balance', 10000)
            result = col_citizens.insert_one(update_data)
            print(f"✅ Created new citizen: {aadhaar}")
            return jsonify({
                "status": "created",
                "message": f"Profile created successfully",
                "aadhaar": aadhaar,
                "name": data.get('name', ''),
                "id": str(result.inserted_id)
            }), 201
    
    except Exception as e:
        print(f"❌ Error saving citizen profile: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Get Citizen Profile from MongoDB
# ============================================================================
@app.route('/api/citizen/<aadhaar>', methods=['GET'])
def get_citizen_profile(aadhaar):
    """Get citizen profile from MongoDB"""
    try:
        if not mongo_client:
            return jsonify({"error": "Database not connected"}), 500
        
        citizen = col_citizens.find_one({"aadhar": aadhaar})
        
        if citizen:
            return jsonify({
                "status": "found",
                "citizen": {
                    "name": citizen.get('name', ''),
                    "aadhaar": citizen.get('aadhar', ''),
                    "email": citizen.get('email', ''),
                    "phone": citizen.get('phone', ''),
                    "pan": citizen.get('pan', ''),
                    "plate": citizen.get('plate', ''),
                    "balance": citizen.get('balance', 10000)
                }
            }), 200
        else:
            return jsonify({"status": "not_found"}), 404
    
    except Exception as e:
        print(f"❌ Error getting citizen profile: {e}")
        return jsonify({"error": str(e)}), 500

# ============================================================================
# Error Handlers
# ============================================================================
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({"error": "Internal server error"}), 500

# ============================================================================
# Main Entry Point
# ============================================================================
if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 HELMO Backend Server Starting".center(60))
    print("="*60)
    print(f"📁 Upload folder: {UPLOAD_FOLDER}")
    print(f"📁 Output folder: {OUTPUT_FOLDER}")
    print(f"🗄️  MongoDB URI: mongodb://localhost:27017")
    print("="*60 + "\n")
    
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=True,
        use_reloader=False
    )
