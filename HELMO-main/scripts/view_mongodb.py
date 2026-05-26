"""
Query and display MongoDB data for citizens and government in a formatted table.
"""
from pymongo import MongoClient
from tabulate import tabulate
import sys

MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "helmet_system"

try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=2000)
    client.server_info()
except Exception as e:
    print(f"❌ MongoDB not running! Start it with: mongod")
    sys.exit(1)

db = client[DB_NAME]

print("\n" + "=" * 100)
print("HELMET VIOLATION DATABASE - MONGODB DATA VIEW")
print("=" * 100 + "\n")

# Display Citizens
print("👥 CITIZENS ACCOUNTS")
print("-" * 100)

citizens = list(db.citizens.find())
if citizens:
    table_data = []
    for c in citizens:
        table_data.append([
            c.get("name", "N/A"),
            c.get("plate", "N/A"),
            c.get("email", "N/A"),
            c.get("phone", "N/A"),
            c.get("account", "N/A"),
            f"₹{c.get('balance', 0)}"
        ])
    
    print(tabulate(table_data, 
                   headers=["Name", "License Plate", "Email", "Phone", "Account ID", "Balance"],
                   tablefmt="grid"))
else:
    print("No citizens found")

print("\n")

# Display Government
print("🏛️  GOVERNMENT ACCOUNT")
print("-" * 100)

gov = db.government.find_one()
if gov:
    gov_data = [[
        gov.get("name", "N/A"),
        gov.get("account", "N/A"),
        f"₹{gov.get('balance', 0)}"
    ]]
    
    print(tabulate(gov_data, 
                   headers=["Department", "Account ID", "Total Fine Collection"],
                   tablefmt="grid"))
else:
    print("No government account found")

print("\n")

# Display Violations
print("⚠️  VIOLATIONS & FINES APPLIED")
print("-" * 100)

violations = list(db.violations.find().sort("timestamp", -1))
if violations:
    table_data = []
    for v in violations:
        table_data.append([
            v.get("citizen_name", "N/A"),
            v.get("plate", "N/A"),
            v.get("video", "N/A"),
            f"₹{v.get('fine_amount', 0)}",
            f"₹{v.get('citizen_balance_after', 0)}",
            v.get("timestamp", "N/A")
        ])
    
    print(tabulate(table_data, 
                   headers=["Citizen Name", "Plate", "Video", "Fine Amount", "Balance After", "Time"],
                   tablefmt="grid"))
    
    print(f"\n📊 Total Violations: {len(violations)}")
    total_fines = sum(v.get("fine_amount", 0) for v in violations)
    print(f"💰 Total Fine Amount: ₹{total_fines}")
else:
    print("No violations found")

print("\n" + "=" * 100)
print("END OF REPORT")
print("=" * 100 + "\n")
