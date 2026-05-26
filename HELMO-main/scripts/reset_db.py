"""
Reset MongoDB to original state for fresh testing
"""
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
db = client[DB_NAME]

print("Clearing violations collection...\n")
db["violations"].delete_many({})

# Reset balances
db["citizens"].update_many(
    {},
    [{"$set": {"balance": {"$cond": [{"$eq": ["$plate", "TN05AT7024"]}, 5000, 2000]}}}]
)

db["government"].update_one(
    {"account": "GOV_ACCOUNT"},
    {"$set": {"balance": 0}}
)

print("✅ Reset complete!")
print("\nCurrent balances:")
for c in db["citizens"].find():
    print(f"  {c['name']}: ₹{c['balance']}")

gov = db["government"].find_one()
print(f"  Government: ₹{gov['balance']}\n")
