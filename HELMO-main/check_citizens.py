from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017')
db = client['helmet_system']

print("\n=== Citizens in MongoDB ===\n")
citizens = list(db.citizens.find())
if not citizens:
    print("No citizens found in database")
else:
    for c in citizens:
        print(f"Aadhaar: {c.get('aadhar')}")
        print(f"  Name: {c.get('name')}")
        print(f"  Email: {c.get('email')}")
        print(f"  Phone: {c.get('phone')}")
        print(f"  PAN: {c.get('pan')}")
        print(f"  Plate: {c.get('plate')}")
        print(f"  Updated: {c.get('updated_at')}")
        print()

print(f"\nTotal citizens: {len(citizens)}")
