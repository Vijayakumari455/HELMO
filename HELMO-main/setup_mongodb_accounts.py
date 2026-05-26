#!/usr/bin/env python3
"""Initialize MongoDB with proper citizen account data"""
from pymongo import MongoClient
from datetime import datetime

print("\n" + "="*70)
print("🔧 INITIALIZING MONGODB - Adding Account Balances and Government")
print("="*70 + "\n")

try:
    client = MongoClient("mongodb://localhost:27017", serverSelectionTimeoutMS=2000)
    db = client["helmet_system"]
    
    # Add account_balance to citizens
    print("[ 1 ] Adding account_balance to Citizens")
    print("-" * 70)
    result = db["citizens"].update_many(
        {"account_balance": {"$exists": False}},
        {"$set": {"account_balance": 10000}}
    )
    print(f"✅ Updated {result.modified_count} citizens with ₹10000 initial balance")
    
    print()
    
    # Initialize government account
    print("[ 2 ] Initializing Government Account")
    print("-" * 70)
    
    gov = db["government"].find_one({})
    if not gov:
        db["government"].insert_one({
            "total_collected": 0,
            "created_at": datetime.now(),
            "description": "Traffic fine collection account"
        })
        print(f"✅ Created government account with ₹0 initial balance")
    else:
        db["government"].update_one(
            {"_id": gov["_id"]},
            {"$set": {"total_collected": 0} if gov.get("total_collected") == 0 else {}}
        )
        print(f"✅ Government account exists with ₹{gov.get('total_collected', 0)}")
    
    print()
    
    # Show current state
    print("[ 3 ] Verification - Current State")
    print("-" * 70)
    
    citizens = list(db["citizens"].find({}, {"name": 1, "plate": 1, "account_balance": 1}))
    print(f"Citizens ({len(citizens)}):")
    for c in citizens:
        print(f"   • {c.get('name', 'N/A')} ({c.get('plate', 'N/A')}): ₹{c.get('account_balance', 0)}")
    
    gov = db["government"].find_one({})
    print(f"\nGovernment Account:")
    print(f"   • Total Collected: ₹{gov.get('total_collected', 0) if gov else 'N/A'}")
    
    print()
    print("="*70)
    print("✅ MONGODB INITIALIZED SUCCESSFULLY")
    print("="*70 + "\n")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
