"""Check database details to understand the data."""
import logging
from sqlalchemy import create_engine, text
from utils.helpers import setup_logging
import config

setup_logging(config.LOG_LEVEL, config.LOG_LEVEL)
logger = logging.getLogger(__name__)

def check_database():
    """Check database details."""
    try:
        engine = create_engine(config.DATABASE_URL)
        
        with engine.connect() as conn:
            # Count universities
            result = conn.execute(text("SELECT COUNT(*) FROM universities"))
            total_universities = result.scalar()
            
            # Count programs
            result = conn.execute(text("SELECT COUNT(*) FROM programs"))
            total_programs = result.scalar()
            
            # Count programs per university
            result = conn.execute(text("""
                SELECT u.name, COUNT(p.id) as program_count
                FROM universities u
                LEFT JOIN programs p ON u.id = p.university_id
                GROUP BY u.name
                ORDER BY program_count DESC
                LIMIT 10
            """))
            
            print("=" * 70)
            print("DATABASE ANALYSIS")
            print("=" * 70)
            print()
            print(f"Total Universities: {total_universities}")
            print(f"Total Programs: {total_programs}")
            print(f"Average Programs per University: {total_programs/total_universities:.1f}")
            print()
            print("Top 10 Universities by Program Count:")
            print("-" * 70)
            for row in result:
                print(f"  {row[0]}: {row[1]} programs")
            print()
            
            # Check for duplicates
            result = conn.execute(text("""
                SELECT u.name, COUNT(p.id) as program_count
                FROM universities u
                LEFT JOIN programs p ON u.id = p.university_id
                GROUP BY u.name
                HAVING COUNT(p.id) > 1
                ORDER BY program_count DESC
            """))
            
            duplicates = result.fetchall()
            if duplicates:
                print(f"Universities with Multiple Programs: {len(duplicates)}")
                print("-" * 70)
                for row in duplicates:
                    print(f"  {row[0]}: {row[1]} programs")
                print()
            
            # Show program details for a university with multiple programs
            if duplicates:
                uni_name = duplicates[0][0]
                result = conn.execute(text("""
                    SELECT p.id, p.program_name, p.tuition_usd, 
                           LENGTH(p.raw_requirements_text) as text_length
                    FROM programs p
                    JOIN universities u ON p.university_id = u.id
                    WHERE u.name = :name
                    ORDER BY p.id
                """), {"name": uni_name})
                
                print(f"Program Details for '{uni_name}':")
                print("-" * 70)
                for row in result:
                    print(f"  ID: {row[0]}")
                    print(f"  Name: {row[1]}")
                    print(f"  Tuition: ${row[2] if row[2] else 'N/A'}")
                    print(f"  Raw Text Length: {row[3] if row[3] else 0} chars")
                    print()
            
            print("=" * 70)
            print("EXPLANATION:")
            print("=" * 70)
            print()
            print("The database has more than 50 programs because:")
            print("1. We ran the scraper multiple times during testing")
            print("2. Each run creates new program entries (duplicates)")
            print("3. The database doesn't automatically remove old entries")
            print()
            print("To clean up and start fresh:")
            print("  1. Open pgAdmin")
            print("  2. Run these SQL commands:")
            print("     TRUNCATE TABLE admission_requirements_structured CASCADE;")
            print("     TRUNCATE TABLE programs CASCADE;")
            print("     TRUNCATE TABLE universities CASCADE;")
            print("  3. Run: python main.py")
            print()
            print("=" * 70)
            
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_database()
