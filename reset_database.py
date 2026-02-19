"""
Reset database by dropping and recreating all tables.
"""
from db.models import Base
from db.database import Database
import config

print("Resetting database...")

# Initialize database
database = Database(config.DATABASE_URL)

# Drop all tables
print("Dropping all tables...")
Base.metadata.drop_all(database.engine)
print("✓ Tables dropped")

# Recreate all tables
print("Creating tables with new schema...")
database.create_tables()
print("✓ Tables created with city column")

print("\nDatabase reset complete!")
