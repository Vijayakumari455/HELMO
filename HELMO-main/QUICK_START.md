# QUICK START GUIDE - Run & Test HELMO System

## 🚀 Start Everything in 2 Minutes

### **Step 1: Start Backend (Terminal 1)**
```bash
cd "d:\3-2\mern stack project\project"
python server.py
```

Expected output:
```
✅ MongoDB connected successfully
Running on http://127.0.0.1:5000
Press CTRL+C to quit
```

If you see an error:
- **MongoDB error**: Start MongoDB Service first
  - Windows: `net start MongoDB` or check Services app
  - Or install: https://www.mongodb.com/try/download/community
- **Python error**: Install dependencies: `pip install flask flask-cors pymongo`

---

### **Step 2: Start Frontend (Terminal 2)**
```bash
cd "d:\3-2\mern stack project\project\Final Frontend File\HELMO_frontend"
python -m http.server 8000
```

Expected output:
```
Serving HTTP on 0.0.0.0 port 8000 (http://0.0.0.0:8000/)
```

Or use **Live Server** in VS Code:
- Right-click `index.html` → **Open with Live Server**
- Frontend opens automatically

---

### **Step 3: Open in Browser**
```
http://localhost:8000
```

---

## 🎯 Test as Officer

### Login
1. Click **"Officer Login"**
2. Email: `officer@demo.com`
3. Password: `demo123`
4. Click **Sign In**

### Upload Video & See Detection
1. Click **"Today's Detection"** tab
2. Click **"Choose File"** → select any `.mp4` video
3. Click **"Upload & Detect"**
4. **WAIT 30-120 seconds...**
5. See results in right panel:
   - License Plate (green)
   - Rider Name
   - Helmet Yes/No (red if no helmet)
   - Aadhaar
   - Address
   - Phone
   - Vehicle Type

**Backend logs will show:**
```
✅ Video saved
🔄 Running detection script
📊 Found 2 violations
✓ Detection: AP1AB1234 - Raj Kumar
```

---

## 🎯 Test as Citizen

### Login
1. Click **"Citizen Login"**
2. Enter Aadhaar: `1234567890123` (from detected violations)
3. Password: `pass123`
4. Click **Sign In**

### View Violations
1. Click **"Violations"** tab
2. See table:
   - Date of violation
   - Type: "Helmet Not Detected"
   - Fine Amount: `₹500` (from MongoDB)
   - Status: "Pending"

---

## 🔍 Check Database (MongoDB)

### Open MongoDB Compass
1. Run: `mongosh` (or open MongoDB Compass GUI)
2. Connect: `mongodb://localhost:27017`
3. Database: `helmet_system`
4. Collections to explore:
   - `citizens` - Officer and citizen profiles
   - `violations` - All detected violations
   - `government` - Gov account balance

### Example Query:
```javascript
// Find all violations
db.violations.find().pretty()

// Find violations for a specific plate
db.violations.find({plate: "AP1AB1234"}).pretty()

// Count total violations
db.violations.countDocuments()
```

---

## 📊 What Gets Created

**When officer uploads video:**

### In MongoDB:
- 1 new document in `violations` collection:
  ```json
  {
    "plate": "AP1AB1234",
    "citizen_name": "Raj Kumar",
    "violation": "No Helmet",
    "timestamp": "2024-01-15T14:33:22Z",
    "fine_amount": 500,
    "video": "uploaded_video.mp4"
  }
  ```

### On Disk:
- Video saved: `data/uploads/video.mp4`
- Detection output: `data/runs/detect/helmet_detector/[auto-folder]/`

### In Frontend:
- Officer sees: Detection table + violation details
- Citizen sees: Fine in violations list with amount

---

## ⚠️ Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| "Connection error" | Make sure backend running (`python server.py`) |
| "MongoDB connection failed" | Start MongoDB: `net start MongoDB` |
| Upload button "Processing..." forever | Backend may have crashed; check Terminal 1 |
| No violations detected | Video has no bikes/helmets visible to YOLO |
| Citizen sees 0 violations | Upload a video first; backend must detect violations |
| Both times out | Increase timeout; video processing is slow on first run |

---

## 🎮 Demo Data

### Pre-made Citizens in MongoDB:
```
Aadhaar: 1234567890123 → Plate: AP1AB1234 → Name: Raj Kumar
Aadhaar: 1234567890124 → Plate: DL2XY5678 → Name: Priya Singh
```

To add more: Run `python scripts/create_fake_db.py`

---

## 🎯 Full Workflow

```
1. START
   ↓
2. Officer uploads MP4 video
   ↓
3. Backend runs YOLO detection script
   ↓
4. Script detects helmets/plates
   ↓
5. Violations saved to MongoDB
   ↓
6. Frontend displays results (Officer sees immediately)
   ↓
7. Citizen logs in
   ↓
8. Citizen sees violations with amounts
   ↓
9. END
```

---

## 🛠️ File Locations

| File | Purpose |
|------|---------|
| `server.py` | Flask backend (Main API) |
| `data/uploads/` | Uploaded videos go here |
| `scripts/final_detection_with_details_v2.py` | YOLO detection script |
| `data/runs/detect/helmet_detector/weights/best.pt` | YOLO model weights |
| `Final Frontend File/HELMO_frontend/` | Frontend files |
| `.../officer-dashboard.html` | Officer UI |
| `.../citizen-dashboard.html` | Citizen UI |
| `.../assets/js/officer-dashboard.js` | Officer logic |
| `.../assets/js/citizen-dashboard.js` | Citizen logic |

---

## 📞 Support

**Check logs in this order:**

1. **Backend terminal** (Python errors):
   ```
   ✅ MongoDB connected
   🔄 Running detection
   ✓ Detection complete
   ```

2. **Browser console** (F12 → Console):
   ```javascript
   📤 Uploading video
   ✅ Backend response
   // Red errors show issues
   ```

3. **MongoDB Compass**:
   - Check if violations collection has data
   - Verify citizen profiles exist

4. **File Explorer**:
   - Check `data/uploads/` for saved videos
   - Check `scripts/` folder for all scripts

---

## ✅ Success Indicators

After running 1 complete test:
- [ ] Backend running without errors
- [ ] Video uploads without error
- [ ] Officer dashboard shows detection results
- [ ] MongoDB has violation record
- [ ] Citizen can see violation in violations table
- [ ] Fine amount displays correctly

---

## 🎓 What To Do Next

1. **Test with different videos** (various bike types, lighting)
2. **Test with multiple violations** (upload videos with 5+ helmets)
3. **Check database** (MongoDB Compass) for all recorded data
4. **Test citizen payment** (not yet implemented; future feature)
5. **Generate reports** (not yet implemented; future feature)

---

## 📋 Quick Command Reference

```bash
# Start everything
Terminal 1: python server.py
Terminal 2: cd "Final Frontend File/HELMO_frontend" && python -m http.server 8000
Browser: http://localhost:8000

# Check MongoDB
mongosh
use helmet_system
db.violations.find().pretty()

# Reset database (WARNING: deletes all data)
python scripts/reset_db.py

# Create demo citizens
python scripts/create_fake_db.py

# View backend logs (already running - check Terminal 1)
# (just watch the terminal output)
```

---

**Ready? Start Terminal 1 with `python server.py` and go!** 🎉
