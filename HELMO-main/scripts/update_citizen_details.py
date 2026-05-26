"""
Update MongoDB citizens with complete details (Aadhar, Address, etc.)
"""
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()
except Exception as e:
    print(f"❌ MongoDB not running!")
    exit(1)

db = client[DB_NAME]
col_citizens = db["citizens"]

# Update with complete details
updates = [
    {
        "plate": "TN05AT7024",
        "aadhar": "9876 5432 1098",
        "address": "45, Nungambakkam High Road, Chennai - 600034, Tamil Nadu",
        "vehicle_type": "Two Wheeler - Motorcycle"
    },
    {
        "plate": "KL09403439",
        "aadhar": "8765 4321 0987",
        "address": "123, MG Road, Kochi - 682031, Kerala",
        "vehicle_type": "Two Wheeler - Scooter"
    }
]

print("=" * 80)
print("UPDATING CITIZEN DETAILS IN MONGODB")
print("=" * 80 + "\n")

for update in updates:
    plate = update["plate"]
    col_citizens.update_one(
        {"plate": plate},
        {"$set": update}
    )
    citizen = col_citizens.find_one({"plate": plate})
    print(f"✅ Updated: {citizen['name']}")
    print(f"   Plate: {citizen['plate']}")
    print(f"   Aadhar: {citizen.get('aadhar', 'N/A')}")
    print(f"   Address: {citizen.get('address', 'N/A')}")
    print(f"   Vehicle: {citizen.get('vehicle_type', 'N/A')}\n")

print("=" * 80)
print("✅ All citizens updated with complete details!")
print("=" * 80)
