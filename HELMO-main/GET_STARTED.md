# 🎯 GET STARTED - 3 SIMPLE STEPS

## What You Need
1. Python 3.8+ installed
2. MongoDB running
3. A video file (MP4)

---

## Step 1: Start Backend (Do This First!)

Open a terminal and run:
```bash
cd "d:\3-2\mern stack project\project"
python server.py
```

**Wait until you see:**
```
✅ MongoDB connected successfully
Running on http://127.0.0.1:5000
```

✅ **Good!** Leave this terminal open.

---

## Step 2: Start Frontend (Open New Terminal)

Open a NEW terminal and run:
```bash
cd "d:\3-2\mern stack project\project\Final Frontend File\HELMO_frontend"
python -m http.server 8000
```

**You should see:**
```
Serving HTTP on 0.0.0.0 port 8000
```

✅ **Good!** Leave this terminal open too.

---

## Step 3: Open Browser & Test

### Go to: `http://localhost:8000`

### Test as Officer:
1. Click **Officer Login**
2. Use: `officer@demo.com` / `demo123`
3. Click **Sign In**
4. Click **Today's Detection** tab
5. Click **Choose File** → select a video
6. Click **Upload & Detect**
7. **Wait 30-120 seconds...**
8. 👀 **See violations on RIGHT SIDE** with:
   - License plate (green)
   - Rider name
   - Helmet: Yes/No (red if no)
   - Aadhaar
   - Address

### Test as Citizen:
1. Go back: `http://localhost:8000`
2. Click **Citizen Login**
3. Use Aadhaar: `1234567890123` (from detection)
4. Use Password: `pass123`
5. Click **Violations** tab
6. 👀 **See your fines** with amount (₹)

---

## ✅ It Worked!

If you see detections and violations:
- ✅ Everything is running correctly!
- ✅ Backend is working
- ✅ MongoDB has stored violations
- ✅ Frontend is fetching data

---

## ❌ Something Wrong?

### Backend won't start?
```bash
# Make sure Python packages are installed
pip install flask flask-cors pymongo

# Then try again
python server.py
```

### "MongoDB connection failed"?
```bash
# Start MongoDB service
# Windows: mongosh (or check Services > MongoDB)
# Or install from: https://www.mongodb.com/try/download/community
```

### Upload button says "Processing..." forever?
- Wait more (videos can take 1-2 minutes on slow hardware)
- Or check Terminal 1 for errors

### No violations showing?
- Make sure video has bikes/motorcycles visible
- Video must be MP4 format

---

## 📖 Need More Help?

Read these files in order:
1. **`QUICK_START.md`** - More detailed setup
2. **`TESTING_GUIDE.md`** - Complete troubleshooting
3. **`PROJECT_COMPLETION_SUMMARY.md`** - What everything does

---

## 🎓 What's Happening

```
You → Browser (http://localhost:8000)
     ↓
Officer uploads video
     ↓
Backend (http://localhost:5000)
     ↓
Detection script processes video
     ↓
MongoDB stores violations
     ↓
Frontend shows results
```

---

## 🎉 That's It!

You now have a working helmet detection system:
- **Officer**: Upload videos, see detections
- **Citizen**: View violations with fines
- **Backend**: Processes videos with AI
- **Database**: Stores all data

---

**Next:** Follow `TESTING_GUIDE.md` for detailed tests, or start uploading real surveillance videos! 🚀
