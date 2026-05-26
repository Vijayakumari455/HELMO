"""
Update MongoDB citizens collection with complete details:
PAN, Account Number, Balance, Aadhar, Address, etc.
"""
from pymongo import MongoClient
from datetime import datetime

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()
except Exception as e:
    print(f"❌ MongoDB not running! Error: {e}")
    exit(1)

db = client[DB_NAME]
col_citizens = db["citizens"]

print("=" * 100)
print("UPDATING CITIZENS COLLECTION WITH COMPLETE DETAILS")
print("=" * 100 + "\n")

# Update citizen 1: Rajesh Kumar
update1 = col_citizens.update_one(
    {"plate": "TN05AT7024"},
    {"$set": {
        "name": "Rajesh Kumar",
        "plate": "TN05AT7024",
        "aadhar": "1234 5678 9012",
        "pan": "ABCDE1234F",
        "account_number": "ACC001",
        "account_holder_bank": "ICICI Bank",
        "ifsc_code": "ICIC0000001",
        "balance": 5000,
        "address": "123, MG Road, Bangalore-560001, Karnataka",
        "email": "rajesh@example.com",
        "phone": "9876543210",
        "vehicle_number": "KA-02-AB-1234",
        "vehicle_type": "Two Wheeler",
        "created_at": datetime.now()
    }}
)

# Update citizen 2: Priya Sharma
update2 = col_citizens.update_one(
    {"plate": "KL09403439"},
    {"$set": {
        "name": "Priya Sharma",
        "plate": "KL09403439",
        "aadhar": "9876 5432 1098",
        "pan": "XYZAB5678G",
        "account_number": "ACC002",
        "account_holder_bank": "HDFC Bank",
        "ifsc_code": "HDFC0000002",
        "balance": 2000,
        "address": "456, Brigade Road, Kochi-682001, Kerala",
        "email": "priya@example.com",
        "phone": "9876543211",
        "vehicle_number": "KL-01-CD-5678",
        "vehicle_type": "Two Wheeler",
        "created_at": datetime.now()
    }}
)

print("✅ Updated Rajesh Kumar")
print("✅ Updated Priya Sharma\n")

# Display updated data
print("=" * 100)
print("UPDATED CITIZENS DATA IN MONGODB")
print("=" * 100 + "\n")

for citizen in col_citizens.find():
    print(f"{'─' * 100}")
    print(f"👤 NAME: {citizen.get('name')}")
    print(f"{'─' * 100}")
    print(f"  📋 Aadhar: {citizen.get('aadhar')}")
    print(f"  🆔 PAN: {citizen.get('pan')}")
    print(f"  🚗 Vehicle: {citizen.get('vehicle_number')} ({citizen.get('vehicle_type')})")
    print(f"  📍 Address: {citizen.get('address')}")
    print(f"  📧 Email: {citizen.get('email')}")
    print(f"  📱 Phone: {citizen.get('phone')}")
    print(f"  🏦 Bank Account: {citizen.get('account_number')} ({citizen.get('account_holder_bank')})")
    print(f"  💰 Balance: ₹{citizen.get('balance')}")
    print()

print("=" * 100)
print("✅ MongoDB Collections Updated!")
print("=" * 100 + "\n")

print("📌 HOW TO VIEW IN MONGODB COMPASS:\n")
print("1. Open MongoDB Compass")
print("2. Connection String: mongodb://localhost:27017")
print("3. Click 'Connect'")
print("4. Database: helmet_system")
print("5. Collections:")
print("   - citizens (bike owners with all details)")
print("   - government (traffic department account)")
print("   - violations (fine records)")
print("\n✅ Done!\n")
