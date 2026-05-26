#!/usr/bin/env python3
"""
Mark violations as Paid in the MongoDB `violations` collection.

Usage:
  python scripts/mark_all_paid.py            # mark all unpaid violations as Paid
  python scripts/mark_all_paid.py --aadhaar 123456789012  # mark unpaid violations for a specific citizen

This script connects to the local MongoDB used by the project ("helmet_system").
"""
import argparse
from pymongo import MongoClient


def main():
    parser = argparse.ArgumentParser(description="Mark violations as Paid")
    parser.add_argument("--aadhaar", help="Optional Aadhaar to limit updates to a single citizen")
    parser.add_argument("--mongo", default="mongodb://localhost:27017", help="MongoDB URI")
    args = parser.parse_args()

    client = MongoClient(args.mongo)
    db = client["helmet_system"]
    col_violations = db["violations"]
    col_citizens = db["citizens"]

    if args.aadhaar:
        citizen = col_citizens.find_one({"aadhar": args.aadhaar})
        if not citizen:
            print(f"❌ Citizen with Aadhaar {args.aadhaar} not found in DB.")
            return
        plate = citizen.get("plate")
        if not plate:
            print(f"❌ Citizen {args.aadhaar} has no plate recorded; aborting.")
            return
        filter_q = {"plate": plate, "status": {"$ne": "Paid"}}
        print(f"🔎 Marking unpaid violations for Aadhaar {args.aadhaar} (plate={plate}) as Paid...")
    else:
        filter_q = {"status": {"$ne": "Paid"}}
        print("🔎 Marking all unpaid violations as Paid...")

    update_q = {"$set": {"status": "Paid"}}

    result = col_violations.update_many(filter_q, update_q)

    print(f"✅ Matched: {result.matched_count}, Modified: {result.modified_count}")


if __name__ == "__main__":
    main()
