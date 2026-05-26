"""
Simple verification script that checks balances without unicode characters
"""
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()
except Exception as e:
    print(f"MongoDB connection failed: {e}")
    exit(1)

db = client[DB_NAME]

# Check citizens
citizens = list(db.citizens.find())
print("CITIZENS BALANCES:")
for c in citizens:
    print(f"  {c['name']:20} ({c['plate']}): Rs {c.get('balance', 'N/A')}")

# Check government
gov = db.government.find_one()
print(f"\nGOVERNMENT ACCOUNT: Rs {gov.get('balance', 0)}")

# Check violations
violations = list(db.violations.find())
print(f"\nVIOLATIONS RECORDED: {len(violations)}")
for v in violations:
    print(f"  {v['plate']} in {v['video']}: Rs {v['fine_amount']}")
