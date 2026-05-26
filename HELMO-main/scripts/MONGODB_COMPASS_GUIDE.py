"""
MONGODB COMPASS - CONNECTION & DATA VIEWING GUIDE
"""

print("""
╔════════════════════════════════════════════════════════════════════════════════════════════════════╗
║                    MONGODB COMPASS - COMPLETE SETUP & VIEWING GUIDE                              ║
╚════════════════════════════════════════════════════════════════════════════════════════════════════╝

📌 STEP 1: OPEN MONGODB COMPASS
═════════════════════════════════════════════════════════════════════════════════════════════════════
• Search for "MongoDB Compass" on Windows
• Click to open
• Wait for it to start

📌 STEP 2: CONNECTION STRING
═════════════════════════════════════════════════════════════════════════════════════════════════════
Copy and paste this connection string:

   ┌─────────────────────────────────────────┐
   │ mongodb://localhost:27017               │
   └─────────────────────────────────────────┘

Steps:
1. In MongoDB Compass, click "New Connection" button
2. Paste the connection string above
3. Click "Connect"

📌 STEP 3: VIEW DATABASES & COLLECTIONS
═════════════════════════════════════════════════════════════════════════════════════════════════════
Once connected, you'll see:

  📊 helmet_system (database)
    ├── 👥 citizens          → All bike owners with complete details
    │   ├── name             (e.g., "Rajesh Kumar")
    │   ├── plate            (e.g., "TN05AT7024")
    │   ├── aadhar           (e.g., "1234 5678 9012")
    │   ├── pan              (e.g., "ABCDE1234F")
    │   ├── account_number   (e.g., "ACC001")
    │   ├── account_holder_bank (e.g., "ICICI Bank")
    │   ├── ifsc_code        (e.g., "ICIC0000001")
    │   ├── balance          (Current ₹ amount - DECREASES when fine applied)
    │   ├── address          (Complete address)
    │   ├── email            (Email ID)
    │   ├── phone            (Phone number)
    │   ├── vehicle_number   (e.g., "KA-02-AB-1234")
    │   └── vehicle_type     (e.g., "Two Wheeler")
    │
    ├── 🏛️  government       → Traffic Department Account
    │   ├── name             (e.g., "Traffic Department")
    │   ├── account          (e.g., "GOV_ACCOUNT")
    │   └── balance          (₹ amount - INCREASES when fine applied)
    │
    └── ⚠️  violations       → Fine Records
        ├── plate            (License plate of violator)
        ├── citizen_name     (Name of citizen fined)
        ├── video            (Which video detected violation)
        ├── fine_amount      (₹1000 for each violation)
        ├── timestamp        (When fine was applied)
        └── citizen_balance_after (Balance after deduction)

📌 STEP 4: REAL-TIME VIEWING
═════════════════════════════════════════════════════════════════════════════════════════════════════
To see live updates:

1. Open MongoDB Compass
2. Go to: helmet_system → citizens
3. You'll see citizen data in table format

When you run detection script:
✓ Citizens' balance DECREASES by ₹1000 for without helmet violation
✓ Government balance INCREASES by ₹1000
✓ New violation record created in violations collection

You can refresh Compass to see updated data in real-time!

📌 EXAMPLE - BEFORE & AFTER FINE
═════════════════════════════════════════════════════════════════════════════════════════════════════

BEFORE Detection:
┌────────────┬─────────────────────┬─────────────┐
│ Citizen    │ Account             │ Balance     │
├────────────┼─────────────────────┼─────────────┤
│ Rajesh K.  │ ACC001 (ICICI Bank) │ ₹5000       │
│ Priya S.   │ ACC002 (HDFC Bank)  │ ₹2000       │
│ Government │ GOV_ACCOUNT         │ ₹0          │
└────────────┴─────────────────────┴─────────────┘

AFTER Detection (WITHOUT HELMET):
┌────────────┬─────────────────────┬─────────────┐
│ Citizen    │ Account             │ Balance     │
├────────────┼─────────────────────┼─────────────┤
│ Rajesh K.  │ ACC001 (ICICI Bank) │ ₹4000 ⬇    │
│ Priya S.   │ ACC002 (HDFC Bank)  │ ₹2000       │
│ Government │ GOV_ACCOUNT         │ ₹1000 ⬆    │
└────────────┴─────────────────────┴─────────────┘

📌 QUICK COMMANDS (MongoDB Shell)
═════════════════════════════════════════════════════════════════════════════════════════════════════
Open PowerShell and run:

   mongosh
   use helmet_system
   
   # View all citizens
   db.citizens.find().pretty()
   
   # View government account
   db.government.find()
   
   # View all violations
   db.violations.find()
   
   # View specific citizen
   db.citizens.findOne({plate: "TN05AT7024"})

═════════════════════════════════════════════════════════════════════════════════════════════════════
✅ Now you can see all data in MongoDB Compass in real-time!
═════════════════════════════════════════════════════════════════════════════════════════════════════
""")
