# TESTING GUIDE - Complete End-to-End Verification

## 🎯 What to Test

This guide walks you through testing the complete helmet detection system: **Video Upload → Backend Detection → MongoDB Storage → Frontend Display**.

---

## ✅ Pre-Test Checklist

### 1. **Verify Backend is Running**
```bash
# Terminal 1 - Check if server is running
python server.py
```

Expected output:
```
✅ MongoDB connected successfully
Running on http://127.0.0.1:5000
```

### 2. **Verify MongoDB is Running**
```bash
# Terminal 2 - Check MongoDB status
mongosh  # or: mongo (older versions)
```

Expected output:
```
test> _   # MongoDB shell prompt
```

If MongoDB is not running:
- **Windows**: Install MongoDB or use MongoDB Atlas (cloud)
- Start MongoDB Service: `net start MongoDB` (Windows)

### 3. **Verify Frontend Files Exist**
Check these files exist in `Final Frontend File/HELMO_frontend/`:
- `officer-dashboard.html` ✓
- `citizen-dashboard.html` ✓
- `assets/js/officer-dashboard.js` ✓
- `assets/js/citizen-dashboard.js` ✓

---

## 🧪 Test Scenario 1: Officer Uploads a Video

### Step 1: Start the Frontend
```bash
# Terminal 3 - Open frontend in browser
# Option A: Using Live Server (VS Code)
# Open officer-dashboard.html → Right-click → "Open with Live Server"

# Option B: Using Python's built-in server
cd "Final Frontend File/HELMO_frontend"
python -m http.server 8000
# Then open: http://localhost:8000
```

### Step 2: Log in as Officer
1. Go to `http://localhost:8000` (or Live Server URL)
2. Click **"Officer Login"**
3. Use any credentials (demo):
   - Email: `officer@demo.com`
   - Password: `demo123`
4. Click **"Sign In"**

### Step 3: Navigate to Detection Upload
1. After login, click **"Home"** tab (should show)
2. Click **"Profile"** tab (verify officer info displays)
3. Click **"Today's Detection"** tab (this is where we'll upload)

### Step 4: Prepare a Test Video

**Option A: Use a Sample Video (Quick)**
- Find any short MP4 video file (10-30 seconds is best)
- Location examples: `~/Videos/sample.mp4`, `~/Downloads/video.mp4`
- OR download a free video: https://www.pexels.com/search/video/

**Option B: Use Existing Project Videos (If Available)**
- Check: `data/videos/g.txt` - may contain video paths
- Or test with any `.mp4` file

**Option C: Why This Matters**
- Detection script processes videos with YOLO model
- Script expects video in `data/uploads/` folder (backend saves it there)
- Detection takes 30-120 seconds depending on video length and hardware

### Step 5: Upload Video
1. On "Today's Detection" tab, click **"Choose File"**
2. Select your test `.mp4` video
3. Click **"Upload & Detect"** button
4. **WAIT** - Message shows: *"Uploading and processing... This may take 30-120 seconds"*

### Step 6: Monitor Backend Terminal
Watch Terminal 1 (backend) for these logs:
```
📤 Uploading video to backend...
✅ Video saved: d:\...\data\uploads\your_video.mp4
🔄 Running detection script: d:\...\scripts\final_detection_with_details_v2.py
📹 Processing video: your_video.mp4
✅ Detection script completed
STDOUT: [detection output showing detected violations]
🔍 Querying violations created in last 92.3s...
📊 Found 2 violations
✓ Detection: AP1AB1234 - Raj Kumar
✓ Detection: DL2XY5678 - Priya Singh
```

### Step 7: Check Frontend Result

**Expected Result after 30-120 seconds:**

**Left Side - Detection Table:**
| Time | Plate | Violation | Address | Status | Evidence |
|------|-------|-----------|---------|--------|----------|
| 14:33:22 | **AP1AB1234** | Helmet Not Detected | City Center | Detected | View |
| 14:33:25 | **DL2XY5678** | Helmet Not Detected | Main Road | Detected | View |

**Right Side - Violation Details Card:**
```
╔══════════════════════════════════════════════════════╗
║ DETECTION RESULTS                                    ║
║ Total: 2 | Helmet Violations: 2 | Pending: 2       ║
╠══════════════════════════════════════════════════════╣
║ License Plate: AP1AB1234                            ║
║ Rider Name: Raj Kumar                               ║
║ Helmet Status: ✗ Not Detected (RED)                ║
║ Violation: Helmet Not Detected                      ║
║ Aadhaar: 1234-5678-9012                            ║
║ Address: City Center, Mumbai                        ║
║ Phone: +91 98765 43210                              ║
║ Vehicle Type: 2-Wheeler                             ║
║                                                      ║
║ ✓✓ Successfully Detected | Violation Record #1     ║
╚══════════════════════════════════════════════════════╝
```

**If it Works:**
- ✅ Video uploaded successfully
- ✅ Backend detected violations using YOLO model
- ✅ MongoDB stored the violations
- ✅ Frontend displayed results properly

---

## 🧪 Test Scenario 2: Citizen Views Their Violations

### Step 1: Log in as Citizen

1. Go to `http://localhost:8000`
2. Click **"Citizen Login"**
3. Use Aadhaar number from backend test (e.g., `1234567890123`)
4. Password: `pass123`
5. Click **"Sign In"**

### Step 2: Navigate to Violations
1. After login, you're on **"Home"** tab (shows KPIs)
2. Click **"Violations"** tab (second tab)

### Step 3: Expected Result

**Violations Table Should Show:**
| Date | Type | Video | Amount | Status | Evidence |
|------|------|-------|--------|--------|----------|
| 2024-01-15 14:33 | Helmet Not Detected | View | ₹500 | Pending | View |

**Key Points:**
- Amount: `₹500` (or whatever fine is set in MongoDB)
- Status: `"Pending"` (officer hasn't approved yet)
- KPI cards show: Total violations = 1

---

## ❌ Troubleshooting

### Issue 1: "Connection error" on Frontend

**Symptoms:** After upload, frontend shows:
```
⚠️ Connection error: fetch failed
```

**Causes & Fixes:**

| Issue | Fix |
|-------|-----|
| Backend not running | Run `python server.py` in Terminal 1 |
| MongoDB not running | Start MongoDB: `net start MongoDB` (Windows) or `mongod` (Mac/Linux) |
| Wrong backend URL | Check frontend: should be `http://localhost:5000`, not `127.0.0.1` |
| CORS error in console | Clear browser cache: Ctrl+Shift+Del (Windows) or Cmd+Shift+Del (Mac) |

### Issue 2: "No violations detected" after 2 minutes

**Symptoms:** Backend says "✅ Detection script completed" but MongoDB shows 0 violations

**Causes & Fixes:**

| Issue | Fix |
|-------|-----|
| Video has no bikes/helmets | Use a video with motorcycles visible for YOLO to detect |
| Model file missing | Check: `data/runs/detect/helmet_detector/weights/best.pt` exists |
| Script path wrong | Verify: `scripts/final_detection_with_details_v2.py` exists |
| Detection script error | Check backend terminal for `STDERR:` messages |

**Debug Step:**
Run detection script directly:
```bash
cd d:\3-2\mern stack project\project
python scripts/final_detection_with_details_v2.py --video test.mp4
# Check for script errors in output
```

### Issue 3: Upload Button Shows "Processing..." Forever

**Symptoms:** Spinner keeps spinning for > 3 minutes

**Causes & Fixes:**

| Issue | Fix |
|-------|-----|
| Backend crashed silently | Check Terminal 1 for Python errors |
| Subprocess timeout (>600s) | Video is very long; split into smaller files or wait more |
| Network disconnected | Check internet: `ping google.com` |

**Debug Step:**
Check backend terminal for:
```
[ERROR] 🔄 Running detection script: ...
[ERROR] ❌ Detection script timed out (>10 minutes)
```

### Issue 4: Officer Logs In but No "Today's Detection" Tab

**Symptoms:** Navigation shows only Home, Profile tabs (missing Today's Detection)

**Causes & Fixes:**

| Issue | Fix |
|-------|-----|
| JavaScript error | Open browser console: F12 → Console tab → Check for red errors |
| HTML file corrupted | Verify `officer-dashboard.html` is not truncated |
| Session not saved | Clear localStorage: F12 → Application → Clear Site Data |

---

## ✅ Verification Checklist

After each test, verify:

- [ ] Backend Terminal: Shows detection script execution logs
- [ ] MongoDB Compass: `helmet_system.violations` has new records
- [ ] Frontend: Detection results display in right panel
- [ ] Frontend: Table shows all detected plate numbers
- [ ] Frontend KPIs: Update with correct counts
- [ ] Citizen Dashboard: Shows violations with correct Aadhaar
- [ ] Citizen Dashboard: Fine amounts match MongoDB records

---

## 📊 Database Verification

### Check MongoDB Collections

```bash
# Open MongoDB shell
mongosh

# Switch to helmet database
use helmet_system

# Check violations
db.violations.find().pretty()
# Expected output:
# {
#   "_id": ObjectId(...),
#   "plate": "AP1AB1234",
#   "citizen_name": "Raj Kumar",
#   "violation": "No Helmet",
#   "timestamp": ISODate("2024-01-15T14:33:22Z"),
#   "fine_amount": 500,
#   "status": "pending"
# }

# Check citizens
db.citizens.find().pretty()
# Expected: Full citizen profiles with aadhar, address, phone

# Count violations
db.violations.countDocuments()
# Expected: Increases with each test
```

---

## 🚀 Next Steps After Testing

### If Everything Works ✅
1. **Load Real Data**: Upload actual surveillance videos
2. **Approve Violations**: Officers mark violations as "Approved" (future feature)
3. **Collect Fines**: Citizens pay fines in-app (future feature)
4. **Generate Reports**: Monthly helmet violation stats

### If Tests Fail ❌
1. Check all "Troubleshooting" sections above
2. Review backend terminal logs (most informative)
3. Check MongoDB Compass GUI for data
4. Verify file paths match your system (Windows vs Mac/Linux)

---

## 📝 Test Case Template

Use this when testing to document results:

```
📋 TEST CASE: [Date] - Officer Video Upload
================================================
Video File: [filename], Size: [MB], Duration: [seconds]
Test Start Time: [time]
Test End Time: [time]

Backend Log Summary:
- Video saved: ✓
- Detection script ran: ✓ / ✗
- MongoDB violations: [count]

Frontend Result:
- Table shows violations: ✓ / ✗
- Details panel displays: ✓ / ✗
- Citizen can view violations: ✓ / ✗

Issues Found:
[list any problems]

Status: ✅ PASSED / ❌ FAILED
```

---

## 💡 Performance Tips

If detection is taking > 2 minutes:
- **Shorter videos** (< 30 seconds) test faster
- **Lower resolution** MP4s process quicker
- **GPU available?** Model runs on CPU by default (slow)
- **Enable GPU**: Edit `final_detection_with_details_v2.py` line ~50: change `device='cpu'` → `device=0` (if NVIDIA GPU available)

---

## 🎓 What Each Component Does

```
[Video Upload] → [Server.py] → [Detection Script] → [MongoDB] → [Frontend]
     ↑              ↑              ↑                  ↑           ↑
     |              |              |                  |           |
  Officer       Flask API      YOLO Model         Violations   Officer sees
   uploads     receives &       processes          stored       violation
   video.mp4    saves file       video            detections    details
```

---

Questions? Check:
- Backend logs: Terminal running `python server.py`
- Browser logs: F12 → Console tab in browser
- MongoDB: Open MongoDB Compass → `helmet_system` database
- Files: Verify all scripts exist in correct folders

Good luck! 🎉
