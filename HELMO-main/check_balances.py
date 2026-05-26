from pymongo import MongoClient

client = MongoClient('mongodb://localhost:27017')
db = client['helmet_system']

# Check citizen balances
rajesh = db['citizens'].find_one({'plate': 'TN05AT7024'})
priya = db['citizens'].find_one({'plate': 'KL09403439'})

print('=== CITIZEN BALANCES ===')
print('Rajesh - Plate: TN05AT7024, Balance:', rajesh.get('balance', 'N/A') if rajesh else 'Not found')
print('Priya - Plate: KL09403439, Balance:', priya.get('balance', 'N/A') if priya else 'Not found')

# Check government balance
gov = db['government'].find_one({})
print('\n=== GOVERNMENT BALANCE ===')
if gov:
    print('Total Collected:', gov.get('total_collected', 'N/A'))
    print('Balance:', gov.get('balance', 'N/A'))
else:
    print('No government record found')

# Count violations
violation_count = db['violations'].count_documents({})
print('\n=== VIOLATIONS ===')
print('Total Violations in DB:', violation_count)
