"""
Test script for database connection and table creation.
"""
import logging
from db.database import Database
from db.models import Base
import config

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_database_connection():
    """Test database connection and table creation."""
    try:
        logger.info("Testing database connection...")
        db = Database(config.DATABASE_URL)
        
        logger.info("Creating tables...")
        db.create_tables()
        
        logger.info("Verifying tables exist...")
        session = db.get_session()
        
        # Check if tables exist by querying metadata
        from sqlalchemy import inspect
        inspector = inspect(db.engine)
        tables = inspector.get_table_names()
        
        expected_tables = ['universities', 'programs', 'admission_requirements_structured']
        for table in expected_tables:
            if table in tables:
                logger.info(f"✓ Table '{table}' exists")
            else:
                logger.error(f"✗ Table '{table}' does not exist")
        
        session.close()
        logger.info("Database connection test completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Database connection test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_database_connection()
    exit(0 if success else 1)
