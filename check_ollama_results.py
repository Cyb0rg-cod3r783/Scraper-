"""Check Ollama scraping results in database."""
import logging
from sqlalchemy import create_engine, text
from utils.helpers import setup_logging
import config

setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def check_results():
    """Check extraction results from database."""
    try:
        engine = create_engine(config.DATABASE_URL)
        
        with engine.connect() as conn:
            # Count total programs
            result = conn.execute(text("SELECT COUNT(*) FROM programs"))
            total_programs = result.scalar()
            
            # Count programs with raw requirements
            result = conn.execute(text("""
                SELECT COUNT(*) FROM programs 
                WHERE raw_requirements_text IS NOT NULL 
                AND LENGTH(raw_requirements_text) > 100
            """))
            with_raw = result.scalar()
            
            # Count structured requirements with data
            result = conn.execute(text("""
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN min_gpa IS NOT NULL THEN 1 ELSE 0 END) as gpa_count,
                    SUM(CASE WHEN gpa_scale IS NOT NULL THEN 1 ELSE 0 END) as gpa_scale_count,
                    SUM(CASE WHEN gre_required IS NOT NULL THEN 1 ELSE 0 END) as gre_count,
                    SUM(CASE WHEN toefl_min IS NOT NULL THEN 1 ELSE 0 END) as toefl_count,
                    SUM(CASE WHEN ielts_min IS NOT NULL THEN 1 ELSE 0 END) as ielts_count
                FROM admission_requirements_structured
            """))
            stats = result.fetchone()
            
            # Count tuition from programs table
            result = conn.execute(text("""
                SELECT COUNT(*) FROM programs WHERE tuition_usd IS NOT NULL
            """))
            tuition_count = result.scalar()
            
            print("=" * 60)
            print("OLLAMA SCRAPING RESULTS")
            print("=" * 60)
            print()
            print(f"Total Programs: {total_programs}")
            print(f"Programs with Raw Requirements: {with_raw} ({with_raw/total_programs*100:.1f}%)")
            print()
            print("Structured Data Extraction Rates:")
            print(f"  GPA: {stats[1]}/{stats[0]} ({stats[1]/stats[0]*100:.1f}%)")
            print(f"  GPA Scale: {stats[2]}/{stats[0]} ({stats[2]/stats[0]*100:.1f}%)")
            print(f"  GRE Required: {stats[3]}/{stats[0]} ({stats[3]/stats[0]*100:.1f}%)")
            print(f"  TOEFL: {stats[4]}/{stats[0]} ({stats[4]/stats[0]*100:.1f}%)")
            print(f"  IELTS: {stats[5]}/{stats[0]} ({stats[5]/stats[0]*100:.1f}%)")
            print(f"  Tuition: {tuition_count}/{total_programs} ({tuition_count/total_programs*100:.1f}%)")
            print()
            
            # Sample some extracted data
            result = conn.execute(text("""
                SELECT u.name, p.program_name, p.tuition_usd,
                       r.min_gpa, r.gpa_scale, r.gre_required, 
                       r.toefl_min, r.ielts_min
                FROM universities u
                JOIN programs p ON u.id = p.university_id
                JOIN admission_requirements_structured r ON p.id = r.program_id
                WHERE r.min_gpa IS NOT NULL OR r.toefl_min IS NOT NULL
                LIMIT 10
            """))
            
            print("Sample Extracted Data:")
            print("-" * 60)
            for row in result:
                print(f"\n{row[0]}:")
                if row[2]: print(f"  Tuition: ${row[2]:,.0f}")
                if row[3]: print(f"  GPA: {row[3]}/{row[4]}")
                if row[5] is not None: print(f"  GRE: {'Required' if row[5] else 'Not Required'}")
                if row[6]: print(f"  TOEFL: {row[6]}")
                if row[7]: print(f"  IELTS: {row[7]}")
            
            print()
            print("=" * 60)
            
    except Exception as e:
        logger.error(f"Error checking results: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    check_results()
