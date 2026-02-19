"""Clear database for fresh start."""
import logging
from sqlalchemy import create_engine, text
from utils.helpers import setup_logging
import config

setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def clear_database():
    """Clear all data from database."""
    try:
        engine = create_engine(config.DATABASE_URL)
        
        print("=" * 60)
        print("CLEAR DATABASE")
        print("=" * 60)
        print()
        print("⚠ WARNING: This will delete ALL data from the database!")
        print()
        
        with engine.connect() as conn:
            # Show current data
            result = conn.execute(text("SELECT COUNT(*) FROM universities"))
            uni_count = result.scalar()
            result = conn.execute(text("SELECT COUNT(*) FROM programs"))
            prog_count = result.scalar()
            result = conn.execute(text("SELECT COUNT(*) FROM admission_requirements_structured"))
            req_count = result.scalar()
            
            print(f"Current Data:")
            print(f"  Universities: {uni_count}")
            print(f"  Programs: {prog_count}")
            print(f"  Requirements: {req_count}")
            print()
            
            confirm = input("Type 'DELETE' to confirm deletion: ").strip()
            
            if confirm == 'DELETE':
                print("\nDeleting data...")
                conn.execute(text("TRUNCATE TABLE admission_requirements_structured CASCADE"))
                conn.execute(text("TRUNCATE TABLE programs CASCADE"))
                conn.execute(text("TRUNCATE TABLE universities CASCADE"))
                conn.commit()
                
                print("✓ All data deleted successfully")
                print()
                print("Next steps:")
                print("  1. Run: python main.py")
                print("  2. Wait ~15-20 minutes for scraping to complete")
                print("  3. Check results: python check_ollama_results.py")
            else:
                print("\nCancelled. No data was deleted.")
            
            print()
            
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    clear_database()
