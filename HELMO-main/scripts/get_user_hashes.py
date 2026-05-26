#!/usr/bin/env python3
"""
Print stored auth fields for test users (Rajesh, Priya).

This script prints: name, aadhar, plate, and any password/password_hash fields.
It does NOT attempt to reverse hashes.
"""
from pymongo import MongoClient


def fetch_users(names):
    client = MongoClient("mongodb://localhost:27017")
    db = client["helmet_system"]
    col = db["citizens"]

    for name in names:
        doc = col.find_one({"name": name})
        print("-"*60)
        if not doc:
            print(f"User not found: {name}")
            continue
        # Show common fields
        print(f"Name: {doc.get('name')}")
        print(f"Aadhaar: {doc.get('aadhar')}")
        print(f"Plate: {doc.get('plate')}")
        # Print any possible password fields
        if 'password' in doc:
            print(f"Stored field 'password': {doc.get('password')}")
        if 'password_hash' in doc:
            print(f"Stored field 'password_hash': {doc.get('password_hash')}")
        if 'pw_hash' in doc:
            print(f"Stored field 'pw_hash': {doc.get('pw_hash')}")
        # Print other keys that might be relevant
        for k in ['email', 'phone', 'balance', 'account_balance']:
            if k in doc:
                print(f"{k}: {doc.get(k)}")


if __name__ == '__main__':
    users = ['Rajesh Kumar', 'Priya Sharma']
    fetch_users(users)
