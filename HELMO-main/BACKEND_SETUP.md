## HELMO Backend Server Setup

The backend server (`server.py`) provides HTTP API endpoints for video detection and violation lookup.

### Prerequisites

- Python 3.8+
- MongoDB running on `localhost:27017`

### Step 1: Create Virtual Environment (Windows)

Open Windows Command Prompt (cmd.exe) in the project root (`d:\3-2\mern stack project\project`) and run:

```bat
python -m venv venv
venv\Scripts\activate
```

After activation, your prompt should show `(venv)` prefix.

### Step 2: Install Dependencies

```bat
pip install -r requirements_backend.txt
```

This installs: Flask, flask-cors, pymongo, and werkzeug

### Step 3: Run the Backend Server

```bat
python server.py
```

Expected output:
```
============================================================
🚀 HELMO Backend Server Starting
============================================================
📁 Upload folder: ...\data\uploads
📁 Output folder: ...\data\runs\detect
🗄️  MongoDB URI: mongodb://localhost:27017
============================================================

 * Running on http://127.0.0.1:5000
 * Warning: This is a development server...
```

The backend is now running on `http://localhost:5000`

### API Endpoints

All endpoints return JSON and accept multipart/form-data (for video) or URL parameters.

#### 1. Health Check
```
GET http://localhost:5000/api/health
```
Returns: `{ status: "ok", mongodb: "connected", ... }`

#### 2. Upload & Detect Video (Officer Dashboard)
```
POST http://localhost:5000/api/detect-video
Content-Type: multipart/form-data

Form field: "video" (file)
```
Returns:
```json
{
  "annotated_video_url": "...",
  "detections": [
    {
      "plate": "KA23BN6786",
      "name": "Katuri Vijayakumari",
      "aadhar": "123456789012",
      "address": "123 Main St",
      "helmet": false,
      "violation": "Helmet Not Detected",
      "amount": 1000,
      "time": "2026-02-13T10:30:45...",
      "status": "Pending"
    }
  ],
  "video_name": "test.mp4",
  "detection_count": 1
}
```

#### 3. Get Violations by Aadhaar (Citizen Dashboard)
```
GET http://localhost:5000/api/violations/123456789012
```
Returns:
```json
{
  "violations": [
    {
      "plate": "KA23BN6786",
      "violation": "Helmet Not Detected",
      "amount": 1000,
      "date": "2026-02-13T...",
      "status": "Pending",
      "video": "test.mp4"
    }
  ]
}
```

#### 4. Get Violations by Plate (Officer Dashboard)
```
GET http://localhost:5000/api/violations-by-plate/KA23BN6786
```

#### 5. Get Citizen Profile
```
GET http://localhost:5000/api/citizen/123456789012
```

### Testing the API

#### Test with curl (from cmd.exe):

1. Health check:
```bat
curl http://localhost:5000/api/health
```

2. Fetch violations for a citizen:
```bat
curl http://localhost:5000/api/violations/123456789012
```

3. Upload a video file for detection (Windows PowerShell):
```powershell
$videoPath = "C:\path\to\video.mp4"
$uri = "http://localhost:5000/api/detect-video"
curl.exe -X POST $uri -F "video=@$videoPath"
```

### Troubleshooting

**"MongoDB connection failed"**
- Make sure MongoDB is running on `localhost:27017`
- Check MongoDB compass or use: `mongosh` in cmd to verify connection

**"Video detection failed"**
- Ensure the video file is in `data/uploads`
- Check that the YOLO model exists at `data/runs/detect/helmet_detector/weights/best.pt`
- Check PYTHONPATH includes the scripts folder

**CORS errors in frontend**
- The server includes `flask-cors` so cross-origin requests are allowed from `http://localhost:3000` (frontend)

### Running Frontend

In a separate terminal (with the backend still running):
1. Open the frontend folder: `Final Frontend File/HELMO_frontend`
2. Open `index.html` in a browser or use VS Code Live Server
3. Navigate to Officer Dashboard → Today's Detection
4. The upload form will POST to `http://localhost:5000/api/detect-video`

### Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

To deactivate the virtual environment:
```bat
deactivate
```
