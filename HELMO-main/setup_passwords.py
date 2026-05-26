from pymongo import MongoClient
from werkzeug.security import generate_password_hash

# Connect to MongoDB
client = MongoClient('mongodb://localhost:27017')
db = client['helmet_system']
col_citizens = db['citizens']

print("\n" + "="*70)
print("SETTING UP ACTUAL PASSWORDS FOR CITIZENS")
print("="*70 + "\n")

# Define passwords for each citizen
citizens_data = [
    {
        "aadhar": "123456789012",
        "password": "rajesh123",
        "name": "Rajesh Kumar"
    },
    {
        "aadhar": "987654321098",
        "password": "priya456",
        "name": "Priya Sharma"
    }
]

print("Creating hashed passwords...\n")

for citizen in citizens_data:
    # Hash the password using werkzeug
    password = citizen["password"]
    hashed = generate_password_hash(password, method='pbkdf2:sha256', salt_length=16)
    
    # Update citizen record with password hash
    result = col_citizens.update_one(
        {"aadhar": citizen["aadhar"]},
        {"$set": {"password": hashed}},
        upsert=False
    )
    
    if result.modified_count > 0 or result.matched_count > 0:
        print(f"✅ {citizen['name']} ({citizen['aadhar']})")
        print(f"   Password: {password}")
        print(f"   Status: Updated with hashed password")
    else:
        print(f"❌ {citizen['name']} - Not found in database")
    print()

print("="*70)
print("LOGIN CREDENTIALS (WITH ACTUAL PASSWORDS)")
print("="*70 + "\n")

print("VIDEO 12.mp4 - Rajesh Kumar")
print("  Aadhaar: 123456789012")
print("  Password: rajesh123")
print()

print("VIDEO 22.mp4 - Priya Sharma")
print("  Aadhaar: 987654321098")
print("  Password: priya456")

print("\n" + "="*70)
print("SETUP COMPLETE ✅")
print("="*70 + "\n")
