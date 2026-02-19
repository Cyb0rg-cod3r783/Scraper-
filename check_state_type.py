"""Check if state and type are being saved to database."""
import config
from db.database import Database
from db.models import University

# Initialize database
db = Database(config.DATABASE_URL)
session = db.get_session()

# Query universities
universities = session.query(University).limit(10).all()

print(f"Found {len(universities)} universities in database\n")
print("Sample universities:")
print("-" * 80)
for univ in universities:
    print(f"Name: {univ.name}")
    print(f"  City: {univ.city}")
    print(f"  State: {univ.state}")
    print(f"  Type: {univ.type}")
    print()

session.close()
