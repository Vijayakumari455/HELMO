"""
Bulk update script: mark violations as Paid when `citizen_balance_after` exists.
Run inside project venv: python scripts/bulk_mark_paid.py
"""
from pymongo import MongoClient
from datetime import datetime

client = MongoClient('mongodb://localhost:27017')
db = client['helmet_system']
col_violations = db['violations']

# Find violations that have citizen_balance_after and status != 'Paid'
query = {"citizen_balance_after": {"$exists": True}, "status": {"$ne": "Paid"}}
update = {"$set": {"status": "Paid", "updated_at": datetime.now()}}

result = col_violations.update_many(query, update)
print(f"Matched: {result.matched_count}, Modified: {result.modified_count}")
