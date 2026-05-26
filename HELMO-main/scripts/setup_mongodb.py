"""
Setup MongoDB database with users and government collections.
"""
from pymongo import MongoClient
from datetime import datetime

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"
COLLECTION_USERS = "citizens"
COLLECTION_GOV = "government"
COLLECTION_VIOLATIONS = "violations"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()  # Test connection
except Exception as e:
    print(f"❌ MongoDB not running! Start it with: mongod")
    print(f"Error: {e}")
    exit(1)

db = client[DB_NAME]

# Drop existing collections if you want fresh start (comment out to keep data)
# db[COLLECTION_USERS].drop()
# db[COLLECTION_GOV].drop()
# db[COLLECTION_VIOLATIONS].drop()

print(f"✅ Connected to MongoDB at {MONGO_URI}")
print(f"📁 Database: {DB_NAME}\n")

# Sample citizens data
citizens_data = [
    {
        "plate": "TN05AT7024",
        "name": "Rajesh Kumar",
        "email": "rajesh@example.com",
        "phone": "9876543210",
        "account": "ACC001",
        "balance": 5000,
        "created_at": datetime.now()
    },
    {
        "plate": "KL09403439",
        "name": "Priya Sharma",
        "email": "priya@example.com",
        "phone": "9876543211",
        "account": "ACC002",
        "balance": 2000,
        "created_at": datetime.now()
    }
]

# Government data
government_data = {
    "name": "Traffic Department",
    "account": "GOV_ACCOUNT",
    "balance": 0,
    "created_at": datetime.now()
}

# Insert citizens
col_users = db[COLLECTION_USERS]
col_users.create_index("plate", unique=True)
for citizen in citizens_data:
    try:
        result = col_users.insert_one(citizen)
        print(f"✅ Added citizen: {citizen['name']} (Plate: {citizen['plate']})")
    except Exception as e:
        if "duplicate" in str(e).lower():
            print(f"⚠️  Citizen {citizen['plate']} already exists")
        else:
            raise

# Insert government
col_gov = db[COLLECTION_GOV]
try:
    result = col_gov.insert_one(government_data)
    print(f"\n✅ Added government account: {government_data['account']} (Balance: {government_data['balance']})")
except Exception as e:
    if "duplicate" in str(e).lower():
        print(f"\n⚠️  Government account already exists")
    else:
        # Update if exists
        col_gov.update_one({"account": government_data["account"]}, {"$set": government_data}, upsert=True)
        print(f"\n✅ Updated government account")

# Create violations collection
col_violations = db[COLLECTION_VIOLATIONS]
col_violations.create_index([("plate", 1), ("video", 1)])

print(f"\n📋 CURRENT DATA IN MONGODB:\n")

# Show citizens
print("=" * 80)
print("CITIZENS")
print("=" * 80)
for citizen in col_users.find():
    print(f"Name: {citizen['name']}")
    print(f"  Plate: {citizen['plate']}")
    print(f"  Email: {citizen['email']}")
    print(f"  Phone: {citizen['phone']}")
    print(f"  Account: {citizen['account']}")
    print(f"  Balance: ₹{citizen['balance']}\n")

# Show government
print("=" * 80)
print("GOVERNMENT")
print("=" * 80)
gov = col_gov.find_one()
if gov:
    print(f"Name: {gov['name']}")
    print(f"  Account: {gov['account']}")
    print(f"  Balance: ₹{gov['balance']}\n")

print("=" * 80)
print(f"✅ MongoDB setup complete!")
print(f"📊 Database: {DB_NAME}")
print(f"📚 Collections: {COLLECTION_USERS}, {COLLECTION_GOV}, {COLLECTION_VIOLATIONS}")
print("=" * 80)
