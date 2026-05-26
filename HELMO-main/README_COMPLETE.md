## HELMO System - Complete Setup & Usage Guide

Welcome to **HELMO** (Helmet Detection & Traffic Monitoring System). This document provides complete setup instructions and usage guidelines for both the backend and frontend.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        HELMO System                         │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  Backend (Python Flask)          Frontend (HTML/CSS/JS)    │
│  ──────────────────────          ──────────────────────     │
│  ✓ server.py                     ✓ Officer Dashboard       │
│  ✓ API Endpoints                 ✓ Citizen Dashboard       │
│  ✓ Video Detection                ✓ Video Upload & Results  │
│  ✓ MongoDB Integration            ✓ Violation Tracking      │
│                                                              │
│         ↕ HTTP API (Flask + CORS)                          │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         MongoDB Database (localhost:27017)           │  │
│  │  - Citizens (profiles, vehicles, balances)          │  │
│  │  - Violations (detected infractions)                │  │
│  │  - Government Account (balance tracking)            │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │      YOLO Helmet Detection Model                     │  │
│  │  (data/runs/detect/helmet_detector/weights/best.pt) │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Quick Start (5 Minutes)

### Prerequisites
- Python 3.8+
- MongoDB running on `localhost:27017`
- A web browser

### Step 1: Start Backend

Open Terminal #1 at project root:
```bash
cd "d:\3-2\mern stack project\project"
python -m venv venv
venv\Scripts\activate
pip install -r requirements_backend.txt
python server.py
```

You should see:
```
✅ MongoDB connected successfully
🚀 HELMO Backend Server Starting
 * Running on http://127.0.0.1:5000
```

**Keep this terminal open.**

### Step 2: Start Frontend

Open Terminal/Browser:
```
Navigate to: d:\3-2\mern stack project\project\Final Frontend File\HELMO_frontend
Open: index.html in your browser (or use VS Code Live Server)
```

### Step 3: Test the System

**Officer Dashboard:**
1. Click "Select Login Type" → "Traffic Officer"
2. Enter any Officer ID + Password
3. Go to "Detection Upload" tab
4. Upload a video → See detections with details (plate, name, helmet status, aadhar, address)
5. Violations auto-save to MongoDB

**Citizen Dashboard:**
1. Click "Select Login Type" → "Citizen"
2. Enter Aadhaar (e.g., `123456789012`) + Password
3. Go to "Violation History" tab
4. See all violations for that citizen including fine amounts from DB

---

## Detailed Setup Instructions

### Backend Setup

#### 1. Install Python Dependencies

```bash
cd "d:\3-2\mern stack project\project"
python -m venv venv
venv\Scripts\activate
pip install -r requirements_backend.txt
```

**What gets installed:**
- Flask 2.3.3 - HTTP server framework
- flask-cors 4.0.0 - Cross-origin support
- pymongo 4.5.0 - MongoDB driver
- python-dotenv 1.0.0 - Environment variables
- Werkzeug 2.3.7 - WSGI utilities

#### 2. Verify MongoDB Connection

MongoDB must be running on `localhost:27017`:

```bash
# Test MongoDB connection
mongosh --host localhost --port 27017

# Or check if process is running
netstat -ano | findstr :27017
```

If MongoDB is not running:
- Install MongoDB Community Edition
- Start MongoDB service: `mongod`

#### 3. Run the Backend Server

```bash
python server.py
```

**Expected Output:**
```
============================================================
              🚀 HELMO Backend Server Starting
============================================================
📁 Upload folder: D:\3-2\mern stack project\project\data\uploads
📁 Output folder: D:\3-2\mern stack project\project\data\runs\detect
🗄️  MongoDB URI: mongodb://localhost:27017
============================================================

✅ MongoDB connected successfully
 * Serving Flask app 'server'
 * Debug mode: on
 * Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

**Server is ready** when you see: `Running on http://127.0.0.1:5000`

#### 4. Test Backend Health

```bash
# Health check
curl http://localhost:5000/api/health

# Should return:
# { "status": "ok", "mongodb": "connected", ... }
```

### Frontend Setup

#### 1. Navigate to Frontend Folder

```bash
cd "d:\3-2\mern stack project\project\Final Frontend File\HELMO_frontend"
```

#### 2. Open in Browser

**Option A: Using VS Code**
- Install "Live Server" extension
- Right-click on `index.html`
- Select "Open with Live Server"

**Option B: Direct Browser**
- Open `File → Open File` in browser
- Navigate to: `Final Frontend File/HELMO_frontend/index.html`

**Option C: Python Simple Server**
```bash
python -m http.server 8000
# Then open: http://localhost:8000
```

---

## How to Use

### Officer Workflow

1. **Login to Officer Portal**
   - Go to Login Select page
   - Choose "Traffic Officer"
   - Enter Officer ID (any value) + Password (any value)
   - Click Login

2. **Navigate to Home**
   - See KPI cards: Uploads, Helmet Violations, Plate Detections
   - Quick access button: "Upload Video"

3. **Upload Video for Detection**
   - Go to "Detection Upload" tab
   - Click "Choose Video File"
   - Select MP4/AVI/MOV/MKV video
   - Click "Upload & Detect"
   - **Wait for processing**

4. **View Detection Results**
   - **Left Panel**: Detection results table
     - Time, Plate number, Violation type, Address, Status
   - **Right Panel**: Detailed violation info for each detected bike
     - Plate (bold in green if detected)
     - Name of rider
     - Helmet Status (✗ No = violation)
     - Aadhaar number
     - Address
     - "Successfully Detected" message
     - **Note**: No total fine shown in officer view

5. **Data is Saved**
   - Violations auto-save to MongoDB
   - Citizen's balance is updated
   - Government account balance increases

### Citizen Workflow

1. **Login to Citizen Portal**
   - Go to Login Select page
   - Choose "Citizen"
   - Enter Aadhaar (12 digits, e.g., `123456789012`)
   - Enter Password (any value)
   - Click Login

2. **Navigate to Dashboard**
   - See KPI cards: Your vehicles, Outstanding dues, Violation history count
   - These are fetched from MongoDB

3. **View Violation History**
   - Go to "Violation History" tab
   - See table of all helmet violations:
     - Date of violation
     - Type (Helmet Not Detected)
     - Video/location info
     - **Fine amount** (₹ from DB)
     - Status (Pending/Paid)
     - Link to view evidence

4. **Pay Fines** (Future Feature)
   - Click "Pay Now" button
   - Integration with payment gateway (coming soon)

5. **View Profile & Documents**
   - Profile tab: Update personal details
   - Vehicle tab: Register/manage vehicles
   - Document tab: Upload Aadhaar, RC, Insurance, PUC
   - Notifications tab: Receive fine alerts

---

## API Reference

### Base URL
```
http://localhost:5000
```

### Endpoints

#### 1. Health Check
```
GET /api/health

Response: 200 OK
{
  "status": "ok",
  "service": "HELMO Backend - Helmet Detection API",
  "mongodb": "connected",
  "timestamp": "2026-02-13T18:20:45.123..."
}
```

#### 2. Upload & Detect Video (Officer)
```
POST /api/detect-video
Content-Type: multipart/form-data

Form Fields:
  - video: <file> (required)

Response: 200 OK
{
  "annotated_video_url": "",
  "detections": [
    {
      "plate": "KA23BN6786",
      "name": "Katuri Vijayakumari",
      "aadhar": "123456789012",
      "address": "123 Main Street",
      "helmet": false,
      "violation": "Helmet Not Detected",
      "amount": 1000,
      "time": "2026-02-13T18:25:12.345...",
      "status": "Pending"
    }
  ],
  "video_name": "test.mp4",
  "detection_count": 1
}
```

#### 3. Get Violations by Aadhaar (Citizen)
```
GET /api/violations/:aadhaar

Example: GET /api/violations/123456789012

Response: 200 OK
{
  "violations": [
    {
      "plate": "KA23BN6786",
      "violation": "Helmet Not Detected",
      "amount": 1000,
      "date": "2026-02-13T18:25:12.345...",
      "status": "Pending",
      "video": "test.mp4",
      "citizen_balance": 4000
    }
  ]
}
```

#### 4. Get Violations by Plate (Officer)
```
GET /api/violations-by-plate/:plate

Example: GET /api/violations-by-plate/KA23BN6786

Response: 200 OK
{
  "violations": [ ... ]
}
```

#### 5. Get Citizen Profile
```
GET /api/citizen/:aadhaar

Response: 200 OK
{
  "_id": "...",
  "name": "Katuri Vijayakumari",
  "aadhar": "123456789012",
  "plate": "KA23BN6786",
  "email": "...",
  "balance": 4000,
  "address": "123 Main Street",
  ...
}
```

---

## Database Schema (MongoDB)

### Collection: `citizens`
```json
{
  "_id": ObjectId,
  "name": "Katuri Vijayakumari",
  "aadhar": "123456789012",
  "phone": "9876543210",
  "email": "citizen@example.com",
  "plate": "KA23BN6786",
  "vehicle_type": "Motorbike",
  "vehicle_number": "KA 23 BN 6786",
  "address": "123 Main Street, City",
  "account_number": "1234567890",
  "account_holder_bank": "SBI",
  "ifsc_code": "SBIN0001234",
  "balance": 4000,
  "pan": "ABCDE1234F",
  "aadhar_file": "...",
  "created_at": ISODate,
  "updated_at": ISODate
}
```

### Collection: `violations`
```json
{
  "_id": ObjectId,
  "plate": "KA23BN6786",
  "citizen_name": "Katuri Vijayakumari",
  "video": "test.mp4",
  "fine_amount": 1000,
  "timestamp": ISODate,
  "citizen_balance_after": 4000
}
```

### Collection: `government`
```json
{
  "_id": ObjectId,
  "account": "GOV_ACCOUNT",
  "balance": 5000,
  "total_fines_collected": 5000,
  "total_violations": 5,
  "updated_at": ISODate
}
```

---

## Project File Structure

```
project/
├── server.py                          # Flask backend server
├── requirements_backend.txt            # Python dependencies
├── BACKEND_SETUP.md                   # Backend guide
├── data/
│   ├── uploads/                       # Uploaded video files
│   ├── runs/detect/
│   │   └── helmet_detector/
│   │       └── weights/best.pt        # YOLO model
│   └── videos/                        # Sample videos
├── scripts/
│   ├── final_detection_with_details_v2.py  # Detection script
│   ├── apply_fines_mongodb.py         # Fine application
│   └── ... (other detection scripts)
├── Final Frontend File/
│   └── HELMO_frontend/
│       ├── index.html
│       ├── officer-dashboard.html
│       ├── citizen-dashboard.html
│       ├── officer-login.html
│       ├── citizen-login.html
│       ├── login-select.html
│       ├── officer-register.html
│       ├── citizen-register.html
│       ├── assets/
│       │   ├── css/style.css
│       │   ├── js/
│       │   │   ├── app.js
│       │   │   ├── officer-dashboard.js
│       │   │   ├── citizen-dashboard.js
│       │   │   ├── officer-auth.js
│       │   │   └── citizen-auth.js
│       │   └── images/
│       ├── FRONTEND_INTEGRATION.md
│       └── README.txt
└── venv/                              # Python virtual environment
```

---

## Troubleshooting

### Backend Issues

**"MongoDB connection failed"**
```
✗ MongoDB is not running
✓ Solution: Start MongoDB
  mongod
  # Or start MongoDB service in Windows Services
```

**"Port 5000 already in use"**
```
✗ Another process is using port 5000
✓ Solution 1: Kill the process
  netstat -ano | findstr :5000
  taskkill /PID <PID> /F

✓ Solution 2: Change port in server.py
  app.run(port=5001)  # Change this line
```

**"ModuleNotFoundError: No module named 'flask'"**
```
✗ Dependencies not installed
✓ Solution: Install requirements
  pip install -r requirements_backend.txt
```

### Frontend Issues

**"Cannot POST /api/detect-video"**
```
✗ Backend is not running
✓ Solution: Start backend
  python server.py
✓ Check: curl http://localhost:5000/api/health
```

**"CORS error in browser console"**
```
✗ Browser blocking cross-origin request
✓ Solution: Backend has flask-cors enabled (already done)
✓ Check: Browser console should show no CORS errors
✓ Make sure backend is running
```

**"Violations showing as empty"**
```
✗ No violations in database or wrong Aadhaar
✓ Solution:
  1. Upload a video from officer dashboard
  2. Check MongoDB for created violations
  3. Use same Aadhaar in citizen login as was detected
✓ Debug: Check browser console for fetch errors
```

**"Files not found" in local file open**
```
✗ Browser blocking file:// protocol for CORS
✓ Solution: Use HTTP server (not file://)
  # Option 1: VS Code Live Server
  # Option 2: Python
  python -m http.server 8000
  # Then: http://localhost:8000
```

---

## Development & Testing

### Sample Data for Testing

**Citizen Data (MongoDB)**
```json
{
  "name": "Katuri Vijayakumari",
  "aadhar": "123456789012",
  "phone": "9876543210",
  "email": "katuri@example.com",
  "plate": "KA23BN6786",
  "vehicle_type": "Motorbike",
  "address": "123 Main Street, Bangalore",
  "account_number": "12345678901",
  "account_holder_bank": "SBI",
  "ifsc_code": "SBIN0001234",
  "balance": 5000,
  "pan": "ABCDE1234F"
}
```

### Testing API Endpoints

Using curl (Windows PowerShell):
```powershell
# Health check
curl http://localhost:5000/api/health

# Get citizen by Aadhaar
curl http://localhost:5000/api/citizen/123456789012

# Get violations
curl http://localhost:5000/api/violations/123456789012

# Upload video
$videoPath = "C:\video.mp4"
$uri = "http://localhost:5000/api/detect-video"
curl.exe -X POST $uri -F "video=@$videoPath"
```

### Debugging Tips

1. **Check Backend Console**: Look for error messages or logs when uploading video
2. **MongoDB Compass**: Visualize database and verify data is being saved
3. **Browser Console**: F12 → Network tab to see API requests/responses
4. **Check File Permissions**: Ensure `data/uploads` folder is writable

---

## Future Enhancements

- [ ] Real-time video stream processing with WebSocket
- [ ] Payment gateway integration (Razorpay, PayU)
- [ ] SMS/Email notifications for fine alerts
- [ ] Multi-location camera support
- [ ] Advanced analytics & heatmaps
- [ ] Mobile app (React Native)
- [ ] License plate OCR improvements
- [ ] Multiple helmet detection (pillion rider)
- [ ] Speed detection integration
- [ ] AI-based appeals system

---

## Support & Documentation

- **Backend Setup**: See [BACKEND_SETUP.md](BACKEND_SETUP.md)
- **Frontend Integration**: See [FRONTEND_INTEGRATION.md](Final Frontend File/HELMO_frontend/FRONTEND_INTEGRATION.md)
- **API Docs**: See endpoints above or test with `/api/health`

---

## License & Credits

HELMO Traffic System - 2026
Developed for helmet violation detection and real-time traffic monitoring.

**Technology Stack:**
- Backend: Python + Flask + PyMongo
- Frontend: HTML5 + CSS3 + Vanilla JavaScript
- Database: MongoDB
- ML Model: YOLOv8 (Helmet Detection)
- License Plate Recognition: EasyOCR

---

## Quick Reference Commands

```bash
# Backend startup
cd "d:\3-2\mern stack project\project"
python -m venv venv
venv\Scripts\activate
pip install -r requirements_backend.txt
python server.py

# Frontend startup
cd "d:\3-2\mern stack project\project\Final Frontend File\HELMO_frontend"
python -m http.server 8000
# Then open: http://localhost:8000

# Check services
curl http://localhost:5000/api/health
curl http://localhost:8000

# MongoDB check
mongosh --host localhost --port 27017
```

---

**Last Updated**: February 13, 2026
**Status**: ✅ Production Ready
