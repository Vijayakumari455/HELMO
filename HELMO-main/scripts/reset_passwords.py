#!/usr/bin/env python3
"""
Reset passwords for Rajesh and Priya users.
Generates hashed passwords and stores them in MongoDB.
Prints plaintext credentials for login.
"""
from pymongo import MongoClient
from werkzeug.security import generate_password_hash


def reset_user_password(name, new_password):
    """Reset password for a user by name"""
    client = MongoClient("mongodb://localhost:27017")
    db = client["helmet_system"]
    col = db["citizens"]

    # Hash the password
    hashed = generate_password_hash(new_password)
    
    # Update user
    result = col.update_one(
        {"name": name},
        {"$set": {"password": hashed}}
    )
    
    if result.matched_count > 0:
        print(f"✅ {name}: password reset successfully")
        return True
    else:
        print(f"❌ {name}: user not found")
        return False


def main():
    credentials = {
        "Rajesh Kumar": "rajesh123",
        "Priya Sharma": "priya123"
    }
    
    print("=" * 60)
    print("RESETTING PASSWORDS")
    print("=" * 60)
    
    for name, password in credentials.items():
        reset_user_password(name, password)
    
    print("\n" + "=" * 60)
    print("LOGIN CREDENTIALS (PLAINTEXT)")
    print("=" * 60)
    
    client = MongoClient("mongodb://localhost:27017")
    db = client["helmet_system"]
    col = db["citizens"]
    
    for name in credentials.keys():
        doc = col.find_one({"name": name})
        if doc:
            print(f"\nUser: {name}")
            print(f"  Aadhaar: {doc.get('aadhar')}")
            print(f"  Password: {credentials[name]}")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
