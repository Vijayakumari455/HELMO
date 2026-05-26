# HELMO Citizen Dashboard - QUICK START GUIDE

## What's New ✨

Your citizen dashboard now has **TWO dedicated sections** for managing fines:

1. **🔔 Automatic Fine Detection** - Recently detected fines (NEWEST FIRST)
2. **📜 Violation History** - All past fines (OLDEST FIRST)

## How Citizens See Detected Fines

### The Flow:
```
OFFICER                          BACKEND                    CITIZEN
uploads video  ──────────────▶  detects helmet ──────────▶  auto-updates
                               violation &                  dashboard with
                               creates fine in MongoDB      new fine data
```

### What Citizen Sees:

**Tab 1: Automatic Fine Detection** (Most Recent)
```
Detection Time       | Plate    | Violation      | Amount | Status    | Action
─────────────────────┼──────────┼────────────────┼────────┼───────────┼────────
2/16 3:45:00 PM     | TN05AT7024| No Helmet ✗   | ₹100   | Pending   | 🔔 NEW
2/16 2:30:00 PM     | TN05AT7024| No Helmet ✗   | ₹100   | Pending   | Acknowledge
```

**Tab 2: Violation History** (All Time)
```
Detection Date & Time | Violation Type | Plate    | Amount | Status  | View
──────────────────────┼────────────────┼──────────┼────────┼─────────┼─────
2/16 1:15:00 PM     | No Helmet ✗    | TN05AT7024| ₹100   | Pending | View Video
2/16 2:30:00 PM     | No Helmet ✗    | TN05AT7024| ₹100   | Pending | View Video
2/16 3:45:00 PM     | No Helmet ✗    | TN05AT7024| ₹100   | Pending | View Video
```

## How to Test It

### Step 1: Officer Detects Violation
```
1. Go to http://localhost:8000/officer-dashboard.html
2. Upload video: 22.mp4
3. Click "Detect Violations"
4. See: ✅ Detection complete, ₹100 fine created
```

### Step 2: Citizen Sees Fine
```
1. Go to http://localhost:8000/citizen-dashboard.html
2. Login with Aadhaar: 123456789012
3. Click "Automatic Fine Detection" tab
4. See: 🔔 NEW fine showing immediately with date/time/amount
```

### Step 3: Check History
```
1. Click "Violation History" tab
2. See: All detected violations in chronological order
3. Can view video evidence
```

## Key Features

✅ **Auto-Detection**: Fines appear instantly when officer detects violation
✅ **Date & Time**: Full timestamp of when violation was detected
✅ **Video Evidence**: Link to view detected video with blue boxes
✅ **Real-Time KPI**: Dashboard shows "Outstanding Dues: X" count
✅ **Status Tracking**: See if fine is Pending or Paid
✅ **Newest First**: Auto-detection tab sorts newest violations on top
✅ **History View**: Violation history tab keeps chronological record

## Database Updates (Automatic)

When violation is detected:

1. **Citizen Account** - Deducted ₹100
2. **Government Account** - Credited ₹100  
3. **Violation Record** - Created with timestamp and video link

## API Endpoint

```
GET http://127.0.0.1:5000/api/violations/<aadhaar>

Response:
{
  "violations": [
    {
      "plate": "TN05AT7024",
      "violation": "Helmet Not Detected",
      "amount": 100,
      "date": "2026-02-16T15:45:00.000000",
      "status": "Pending",
      "video": "output_22.mp4"
    }
  ]
}
```

## File Changes

✅ citizen-dashboard.html - Updated navigation and tabs
✅ citizen-dashboard.js - Implemented auto-fines & history display
✅ server.py - Already creates fines and returns violation data

## Status: ✅ READY TO USE

- Backend servers running ✅
- Frontend updated ✅
- API working ✅
- Database integration ✅

**Simply**: Login as citizen → See automatically detected fines with date/time → View evidence videos

---

For detailed documentation, see: CITIZEN_DASHBOARD_UPDATE.md
