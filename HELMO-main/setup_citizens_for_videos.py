from pymongo import MongoClient
from datetime import datetime

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017')
db = client['helmet_system']
col_citizens = db['citizens']

print("\n" + "="*70)
print("CHECKING CURRENT INDEXES AND FIXING UNIQUE CONSTRAINT")
print("="*70 + "\n")

# Check current indexes
print("Current indexes on citizens collection:")
indexes = col_citizens.list_indexes()
for idx in indexes:
    print(f"  - {idx['name']}: {idx['key']}")

# Drop the unique constraint on plate if it exists
print("\nDropping unique constraint on 'plate' field...")
try:
    col_citizens.drop_index('plate_1')
    print("  ✅ Dropped unique index on plate")
except Exception as e:
    print(f"  ℹ️ {e}")

# Now set up citizens with different plates (since each citizen has one plate)
print("\n" + "="*70)
print("SETTING UP CITIZENS FOR VIDEO INPUTS")
print("="*70 + "\n")

# Delete existing citizens first
col_citizens.delete_many({})
print("Cleared existing citizens\n")

# Video 1: 12.mp4 - Rajesh Kumar
citizen_1 = {
    "aadhar": "123456789012",
    "name": "Rajesh Kumar",
    "email": "rajesh.kumar@email.com",
    "phone": "+91-9876543210",
    "pan": "ABCDE1234F",
    "plate": "TN05AT7024",
    "address": "123 Main Street, Chennai, India",
    "balance": 5000,
    "vehicle_type": "Two Wheeler"
}

# Video 2: 22.mp4 - Priya Sharma (different Aadhaar)
citizen_2 = {
    "aadhar": "987654321098",
    "name": "Priya Sharma",
    "email": "priya.sharma@email.com",
    "phone": "+91-9876543211",
    "pan": "XYZAB5678G",
    "plate": "KL09403439",
    "address": "456 Oak Avenue, Kochi, India",
    "balance": 7500,
    "vehicle_type": "Two Wheeler"
}

# Insert citizens
print("1. Creating citizen for video 12.mp4 (Rajesh Kumar)")
col_citizens.insert_one(citizen_1)
print(f"   ✅ Created")
print(f"   Aadhaar: {citizen_1['aadhar']}")
print(f"   Name: {citizen_1['name']}")
print(f"   Plate: {citizen_1['plate']}")

print("\n2. Creating citizen for video 22.mp4 (Priya Sharma)")
col_citizens.insert_one(citizen_2)
print(f"   ✅ Created")
print(f"   Aadhaar: {citizen_2['aadhar']}")
print(f"   Name: {citizen_2['name']}")
print(f"   Plate: {citizen_2['plate']}")

# Display all citizens
print("\n" + "="*70)
print("LOGIN CREDENTIALS FOR BOTH VIDEOS")
print("="*70 + "\n")

print("VIDEO 12.mp4 - Rajesh Kumar")
print("  Aadhaar: 123456789012")
print("  Password: (any password works - demo)")
print("  Vehicle Plate: TN05AT7024")
print()

print("VIDEO 22.mp4 - Priya Sharma")
print("  Aadhaar: 987654321098")
print("  Password: (any password works - demo)")
print("  Vehicle Plate: KL09403439")

print("\n" + "="*70)
print("ALL CITIZENS IN DATABASE")
print("="*70 + "\n")

all_citizens = list(col_citizens.find())
for i, citizen in enumerate(all_citizens, 1):
    print(f"{i}. {citizen['name']}")
    print(f"   Aadhaar: {citizen['aadhar']}")
    print(f"   Email: {citizen['email']}")
    print(f"   Phone: {citizen['phone']}")
    print(f"   Vehicle Plate: {citizen['plate']}")
    print(f"   PAN: {citizen['pan']}")
    print(f"   Balance: ₹{citizen['balance']}")
    print()

print("="*70)
print("SETUP COMPLETE ✅")
print("="*70 + "\n")
