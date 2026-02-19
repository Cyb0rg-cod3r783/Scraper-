"""Migrate database to add city, state, and type columns to universities table."""
import config
from sqlalchemy import create_engine, text

# Create engine
engine = create_engine(config.DATABASE_URL)

# SQL to add columns
migration_sql = """
-- Add city column if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                   WHERE table_name='universities' AND column_name='city') THEN
        ALTER TABLE universities ADD COLUMN city VARCHAR(100);
    END IF;
END $$;

-- Add state column if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                   WHERE table_name='universities' AND column_name='state') THEN
        ALTER TABLE universities ADD COLUMN state VARCHAR(100);
    END IF;
END $$;

-- Add type column if it doesn't exist
DO $$ 
BEGIN
    IF NOT EXISTS (SELECT 1 FROM information_schema.columns 
                   WHERE table_name='universities' AND column_name='type') THEN
        ALTER TABLE universities ADD COLUMN type VARCHAR(50);
    END IF;
END $$;
"""

print("Running database migration...")
print("Adding city, state, and type columns to universities table...")

with engine.connect() as conn:
    conn.execute(text(migration_sql))
    conn.commit()

print("Migration completed successfully!")
print("\nVerifying columns...")

# Verify columns exist
verify_sql = """
SELECT column_name, data_type 
FROM information_schema.columns 
WHERE table_name = 'universities' 
ORDER BY ordinal_position;
"""

with engine.connect() as conn:
    result = conn.execute(text(verify_sql))
    print("\nUniversities table columns:")
    for row in result:
        print(f"  - {row[0]}: {row[1]}")
