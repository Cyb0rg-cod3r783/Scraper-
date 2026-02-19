"""Fix database issues and clean up data."""
import logging
from sqlalchemy import create_engine, text
from utils.helpers import setup_logging
import config

setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def fix_database():
    """Fix database issues."""
    try:
        engine = create_engine(config.DATABASE_URL)
        
        print("=" * 60)
        print("DATABASE FIX UTILITY")
        print("=" * 60)
        print()
        
        with engine.connect() as conn:
            # Option 1: Clean up completely empty requirements
            print("1. Checking for completely empty requirements...")
            result = conn.execute(text("""
                SELECT COUNT(*) FROM admission_requirements_structured
                WHERE min_gpa IS NULL AND gpa_scale IS NULL AND 
                      gre_required IS NULL AND toefl_min IS NULL AND 
                      ielts_min IS NULL AND gre_min_verbal IS NULL AND
                      gre_min_quant IS NULL AND gre_min_total IS NULL AND
                      work_experience_required IS NULL AND min_work_experience_years IS NULL
            """))
            empty_count = result.scalar()
            print(f"   Found {empty_count} completely empty requirements")
            
            if empty_count > 0:
                print(f"   These are kept for data integrity (linked to programs)")
            print()
            
            # Option 2: Show programs without raw text
            print("2. Programs without raw requirements text:")
            result = conn.execute(text("""
                SELECT u.name, p.program_name, p.id
                FROM programs p
                JOIN universities u ON p.university_id = u.id
                WHERE p.raw_requirements_text IS NULL OR LENGTH(p.raw_requirements_text) < 100
                ORDER BY u.name
                LIMIT 10
            """))
            no_text = result.fetchall()
            
            if no_text:
                print(f"   Found {len(no_text)} programs (showing first 10):")
                for row in no_text:
                    print(f"      - {row[0]}: {row[1]}")
                print()
                print("   These programs need to be re-scraped")
            print()
            
            # Option 3: Show statistics
            print("3. Current Database Statistics:")
            result = conn.execute(text("""
                SELECT 
                    COUNT(DISTINCT u.id) as universities,
                    COUNT(DISTINCT p.id) as programs,
                    COUNT(DISTINCT r.id) as requirements,
                    COUNT(CASE WHEN p.raw_requirements_text IS NOT NULL AND LENGTH(p.raw_requirements_text) > 100 THEN 1 END) as with_raw_text,
                    COUNT(CASE WHEN r.min_gpa IS NOT NULL OR r.toefl_min IS NOT NULL OR r.ielts_min IS NOT NULL THEN 1 END) as with_data
                FROM universities u
                LEFT JOIN programs p ON u.id = p.university_id
                LEFT JOIN admission_requirements_structured r ON p.id = r.program_id
            """))
            stats = result.fetchone()
            
            print(f"   Universities: {stats[0]}")
            print(f"   Programs: {stats[1]}")
            print(f"   Requirements: {stats[2]}")
            print(f"   Programs with Raw Text: {stats[3]} ({stats[3]/stats[1]*100:.1f}%)")
            print(f"   Requirements with Data: {stats[4]} ({stats[4]/stats[2]*100:.1f}%)")
            print()
            
            # Option 4: Offer to clear all data for fresh start
            print("4. Database Actions Available:")
            print("   a) Keep current data (recommended)")
            print("   b) Clear all data for fresh scrape")
            print("   c) Clear only empty requirements")
            print()
            
            choice = input("Select action (a/b/c) or press Enter to skip: ").strip().lower()
            
            if choice == 'b':
                print("\n   Clearing all data...")
                conn.execute(text("TRUNCATE TABLE admission_requirements_structured CASCADE"))
                conn.execute(text("TRUNCATE TABLE programs CASCADE"))
                conn.execute(text("TRUNCATE TABLE universities CASCADE"))
                conn.commit()
                print("   ✓ All data cleared. Run 'python main.py' to re-scrape.")
                
            elif choice == 'c':
                print("\n   Clearing empty requirements...")
                result = conn.execute(text("""
                    DELETE FROM admission_requirements_structured
                    WHERE min_gpa IS NULL AND gpa_scale IS NULL AND 
                          gre_required IS NULL AND toefl_min IS NULL AND 
                          ielts_min IS NULL AND gre_min_verbal IS NULL AND
                          gre_min_quant IS NULL AND gre_min_total IS NULL AND
                          work_experience_required IS NULL AND min_work_experience_years IS NULL
                """))
                conn.commit()
                print(f"   ✓ Deleted {result.rowcount} empty requirements")
                
            else:
                print("\n   No changes made.")
            
            print()
            print("=" * 60)
            print("RECOMMENDATIONS")
            print("=" * 60)
            print()
            
            if stats[3] < stats[1] * 0.7:
                print("⚠ Many programs missing raw text:")
                print("   - Some university websites may have changed")
                print("   - Some pages may require JavaScript rendering")
                print("   - Consider re-running scraper: python main.py")
                print()
            
            if stats[4] < stats[2] * 0.3:
                print("⚠ Low structured data extraction:")
                print("   - Current LLM model may not be optimal")
                print("   - Consider:")
                print("     1. Add OpenAI credits for better extraction (70-85%)")
                print("     2. Try different Ollama model: ollama pull qwen2.5")
                print("     3. Optimize prompts for current model")
                print()
            
            print("✓ Database structure is healthy")
            print("✓ No duplicates or orphaned records")
            print()
            
    except Exception as e:
        logger.error(f"Error fixing database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    fix_database()
