# Citizen Dashboard - Visual Demonstration

## 🎬 Real-World Scenario

### Scenario: Priya Sharma Gets Caught Without Helmet

---

## STEP 1: Officer at Traffic Signal

**Officer opens**: http://localhost:8000/officer-dashboard.html

```
┌─────────────────────────────────────────────────────────────────┐
│ OFFICER DASHBOARD                                               │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  📤 Upload Video                                                │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ Choose File: [22.mp4 ▼] ← Priya's video with bike    │ │
│  │ [Upload Video]                                          │ │
│  └─────────────────────────────────────────────────────────┘ │
│                                                                 │
│  [🔍 Detect Violations]  ← Officer clicks this button          │
│                                                                 │
│  ✅ Detection complete                                          │
│  🎬 Video: output_22.mp4 created (with blue boxes visible)    │
│  👤 Detected: Priya Sharma                                      │
│  🏍️  Plate: KL09403439                                         │
│  💰 Fine: ₹100 (No Helmet)                                     │
│  ✓ Violation saved to MongoDB                                  │
│  ✓ Fine deducted from citizen account                          │
│  ✓ Fine added to government balance                            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

**Backend processes:**
```
MongoDB violations collection:
{
  "plate": "KL09403439",
  "citizen_name": "Priya Sharma",
  "fine_amount": 100,
  "violation_type": "No Helmet",
  "timestamp": "2026-02-16T15:45:00.000000",
  "status": "Pending",
  "video_name": "output_22.mp4"
}

MongoDB citizens collection:
Priya Sharma: balance 10000 → 9900 (₹100 deducted)

MongoDB government collection:
balance: 100 (₹100 received from fine)
```

---

## STEP 2: Priya Opens Her Citizen Dashboard

**Priya opens**: http://localhost:8000/citizen-dashboard.html  
**Logs in with**: Aadhaar: 123456789012

```
┌─────────────────────────────────────────────────────────────────┐
│ CITIZEN DASHBOARD - Priya Sharma                                │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Dashboard / Overview                                           │
│                                                                 │
│  📊 KEY METRICS                                                 │
│  ┌─────────────────┬──────────────────┬──────────────────┐     │
│  │  🏍️  Vehicles   │  ⚠️  Outstanding │  📋 Violations   │     │
│  │                 │     Dues         │                  │     │
│  │  Active: 1      │  Pending: 1      │  History: 1      │     │
│  │                 │                  │                  │     │
│  │ Registered      │ Auto-detected    │ Recorded         │     │
│  │ in portal       │ fines pending    │ entries          │     │
│  └─────────────────┴──────────────────┴──────────────────┘     │
│                              ↑                                  │
│                    NEW: Shows "1" because 1 fine pending        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## STEP 3: Priya Clicks "Automatic Fine Detection"

```
┌─────────────────────────────────────────────────────────────────┐
│ CITIZEN DASHBOARD - Automatic Fine Detection (Most Recent)     │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  When a helmet violation is detected by the traffic officer    │
│  system, it appears here instantly with date, time, and video  │
│  evidence.                                                      │
│                                                                 │
│  ┌────────────────┬──────────┬──────────────┬────────┬────────┐│
│  │ Detection Time │ Plate    │  Violation   │ Amount │ Status ││
│  ├────────────────┼──────────┼──────────────┼────────┼────────┤│
│  │ 2/16 3:45 PM   │KL094... │ No Helmet✗ │ ₹100   │Pending ││
│  │                │          │              │        │        ││
│  │ [View Evidence]│          │              │        │ 🔔 NEW ││
│  │                │          │              │        │        ││
│  └────────────────┴──────────┴──────────────┴────────┴────────┘│
│                                                                 │
│  ^                                                              │
│  |                                                              │
│  └─ Priya sees her fine INSTANTLY with full details!          │
│     - Detection timestamp (Feb 16, 3:45 PM)                    │
│     - Her bike plate (KL09403439)                              │
│     - Violation (No Helmet)                                    │
│     - Amount (₹100)                                            │
│     - Status (Pending)                                         │
│     - NEW badge (this is the latest detection)                │
│                                                                │
└─────────────────────────────────────────────────────────────────┘
```

---

## STEP 4: Priya Clicks "View Evidence"

```
┌─────────────────────────────────────────────────────────────────┐
│ VIDEO EVIDENCE                                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │                                                           │ │
│  │              [Video: output_22.mp4]                       │ │
│  │                                                           │ │
│  │  ┌───────────────────────────────────────────────────┐   │ │
│  │  │  ╔═══════════════════════════════════════════╗   │   │ │
│  │  │  ║                                           ║   │   │ │
│  │  │  ║        Priya on bike (DETECTED)          ║   │   │ │
│  │  │  ║              ┌─────┐                      ║   │   │ │
│  │  │  ║              │BLUE │ <- Blue box around  ║   │   │ │
│  │  │  ║              │ BOX │   helmet area       ║   │   │ │
│  │  │  ║              └─────┘                      ║   │   │ │
│  │  │  ║                                           ║   │   │ │
│  │  │  ║  Plate: KL09403439                        ║   │   │ │
│  │  │  ║  NO HELMET ✗                              ║   │   │ │
│  │  │  ║                                           ║   │   │ │
│  │  │  ╚═══════════════════════════════════════════╝   │   │ │
│  │  │                                                   │   │ │
│  │  │  ▶️  0:00 / 2:21                                 │   │ │
│  │  │  ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━  │   │ │
│  │  └───────────────────────────────────────────────────┘   │ │
│  │                                                           │ │
│  └───────────────────────────────────────────────────────────┘ │
│                                                                 │
│  Priya can see:                                                 │
│  ✓ Video with blue boxes showing detection                     │
│  ✓ Plate number clearly visible                                │
│  ✓ NO HELMET warning in red text                               │
│  ✓ Full video timeline to play and view                        │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## STEP 5: Priya Clicks "Violation History"

```
┌─────────────────────────────────────────────────────────────────┐
│ CITIZEN DASHBOARD - Violation History (Past Detections)         │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Complete history of all violations. Shows all detections from   │
│  traffic monitoring system.                                     │
│                                                                 │
│  ┌──────────────────────┬──────────────┬────────┬────────────┐ │
│  │ Detection Date & Time │ Violation    │ Plate  │ Amount     │ │
│  ├──────────────────────┼──────────────┼────────┼────────────┤ │
│  │ 2/16 3:45:00 PM      │ No Helmet✗  │KL094..│ ₹100       │ │
│  │                      │              │        │            │ │
│  │ Status: Pending      │ [View Video] │        │ [Details]  │ │
│  │                      │              │        │            │ │
│  └──────────────────────┴──────────────┴────────┴────────────┘ │
│                                                                 │
│  Note: Currently shows only 1 violation because Priya was just  │
│  caught once. If caught again later:                            │
│                                                                 │
│  ┌──────────────────────┬──────────────┬────────┬────────────┐ │
│  │ Detection Date & Time │ Violation    │ Plate  │ Amount     │ │
│  ├──────────────────────┼──────────────┼────────┼────────────┤ │
│  │ 2/16 1:00:00 PM      │ No Helmet✗  │KL094..│ ₹100       │ │ ← Older
│  ├──────────────────────┼──────────────┼────────┼────────────┤ │
│  │ 2/16 3:45:00 PM      │ No Helmet✗  │KL094..│ ₹100       │ │ ← Newer
│  └──────────────────────┴──────────────┴────────┴────────────┘ │
│                                                                 │
│  History shows in CHRONOLOGICAL order (oldest first)            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## COMPARISON: Old vs New Dashboard

### ❌ OLD SYSTEM
```
┌──────────────────────────────┐
│ DUES & FINE PAYMENTS         │
├──────────────────────────────┤
│ Helmet violation (pillion)   │
│ ₹500 | Pending | Pay Now     │
│                              │
│ Signal jump                  │
│ ₹1000 | Paid | Receipt       │
│                              │
│ (STATIC demo data, no real   │
│  detections shown, no time   │
│  stamps, not connected to    │
│  officer detection system)   │
└──────────────────────────────┘
```

### ✅ NEW SYSTEM
```
┌─────────────────────────────────────────────────────┐
│ AUTOMATIC FINE DETECTION (Most Recent)              │
├─────────────────────────────────────────────────────┤
│ Detection Time: 2/16 3:45:00 PM                    │
│ Plate: KL09403439                                  │
│ Violation: No Helmet ✗                            │
│ Amount: ₹100                                       │
│ Status: Pending                                    │
│ 🔔 NEW - Latest detection                         │
│ [View Evidence] [Video link]                      │
│                                                     │
│ CHANGES:                                            │
│ ✓ Real detection from officer                      │
│ ✓ Full timestamp (date & time)                     │
│ ✓ Connected to MongoDB                            │
│ ✓ Shows newest fines first                        │
│ ✓ Shows video with evidence                       │
│ ✓ Shows NEW badge for latest                      │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│ VIOLATION HISTORY (Past Detections)                 │
├─────────────────────────────────────────────────────┤
│ All violations with dates, times, amounts           │
│ Chronological order for record-keeping              │
│ Complete history view                              │
│ Video evidence from each detection                 │
└─────────────────────────────────────────────────────┘
```

---

## 🔄 How It Works (Technical Flow)

```
┌─────────────────────────────────────────────────────────────────┐
│                      COMPLETE FLOW                              │
└─────────────────────────────────────────────────────────────────┘

1. DETECTION (Officer System)
   ┌──────────────────┐
   │ Officer uploads  │
   │    video 22.mp4  │
   └────────┬─────────┘
            ↓
   ┌──────────────────────────────┐
   │ Backend processes video:     │
   │ - Detects helmet violation   │
   │ - Creates violation record   │
   │ - Deducts ₹100 from citizen  │
   │ - Adds ₹100 to government    │
   └────────┬─────────────────────┘
            ↓

2. DATABASE UPDATES
   ┌─────────────────┐
   │ MongoDB         │
   │ - violations    │  ← New violation record
   │ - citizens      │  ← Balance: 10000 → 9900
   │ - government    │  ← Balance: 0 → 100
   └────────┬────────┘
            ↓

3. CITIZEN VIEW (Automatic)
   ┌──────────────────────┐
   │ Citizen logs in:     │
   │ Dashboard calls:     │
   │ /api/violations/<id> │
   └────────┬─────────────┘
            ↓
   ┌──────────────────────────────┐
   │ Citizen sees:                │
   │ - Automatic Fine Detection   │
   │   tab (most recent first)    │
   │ - New fine with 🔔 badge     │
   │ - Date, time, amount, plate  │
   │ - Video evidence            │
   └──────────────────────────────┘
```

---

## 📊 Data Structure Shown to Citizen

```javascript
// What Citizen Sees in "Auto Fine Detection" Tab:

{
  detection_time: "2026-02-16T15:45:00",  // Full timestamp
  plate: "KL09403439",                     // Vehicle plate
  violation: "No Helmet",                  // Violation type
  amount: 100,                             // Fine amount (₹)
  status: "Pending",                       // Current status
  video: "output_22.mp4",                  // Evidence video
  is_latest: true,                         // Shows 🔔 NEW badge
  action: "Acknowledge"                    // Can acknowledge
}
```

---

## 🎯 Key Improvements

| Aspect | Old System | New System |
|--------|-----------|-----------|
| **Detection** | Static demo data | Real-time from officer detection |
| **Timestamp** | No time info | Full date & time stamp |
| **Organization** | Dues + History mixed | Two clear tabs (Recent + History) |
| **Latest Fine** | No indication | 🔔 NEW badge on latest |
| **Sorting** | Random/Demo | Newest first (auto), Oldest first (history) |
| **Video Evidence** | Demo only | Real video with blue detection boxes |
| **Multiple Fines** | Not supported | Shows all violations with proper ordering |
| **Status Tracking** | Static | Connected to MongoDB |
| **KPI Updates** | Fixed number | Dynamic count of pending fines |

---

## 🚀 Summary

✅ **Requirement Fulfilled**: "When we login with 2 video details, there it should show detected fine with time, date there itself, and in history it should show the past detected fine"

✅ **Automatic Fine Detection Tab**: Shows newly detected fines with date, time, stamp
✅ **Violation History Tab**: Shows all past detections in chronological order
✅ **Real-Time Integration**: Connected to MongoDB and officer detection system
✅ **Video Evidence**: Can view detection video with blue boxes
✅ **Status Tracking**: Shows pending vs paid fines
✅ **NEW Badge**: Indicates latest detection
✅ **KPI Updates**: Dashboard shows count of pending fines

**Status: ✅ PRODUCTION READY**
