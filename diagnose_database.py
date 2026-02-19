"""Diagnose database issues."""
import logging
from sqlalchemy import create_engine, text, inspect
from utils.helpers import setup_logging
import config

setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def diagnose_database():
    """Check database for issues."""
    try:
        engine = create_engine(config.DATABASE_URL)
        inspector = inspect(engine)
        
        print("=" * 60)
        print("DATABASE DIAGNOSIS")
        print("=" * 60)
        print()
        
        # Check tables exist
        print("1. Checking Tables:")
        tables = inspector.get_table_names()
        expected_tables = ['universities', 'programs', 'admission_requirements_structured']
        
        for table in expected_tables:
            if table in tables:
                print(f"   ✓ {table} exists")
            else:
                print(f"   ✗ {table} MISSING!")
        print()
        
        # Check for duplicate universities
        with engine.connect() as conn:
            print("2. Checking for Duplicates:")
            result = conn.execute(text("""
                SELECT name, COUNT(*) as count 
                FROM universities 
                GROUP BY name 
                HAVING COUNT(*) > 1
            """))
            duplicates = result.fetchall()
            
            if duplicates:
                print(f"   ✗ Found {len(duplicates)} duplicate universities:")
                for dup in duplicates:
                    print(f"      - {dup[0]}: {dup[1]} entries")
            else:
                print("   ✓ No duplicate universities")
            print()
            
            # Check for orphaned programs
            print("3. Checking for Orphaned Programs:")
            result = conn.execute(text("""
                SELECT COUNT(*) FROM programs p
                LEFT JOIN universities u ON p.university_id = u.id
                WHERE u.id IS NULL
            """))
            orphaned = result.scalar()
            
            if orphaned > 0:
                print(f"   ✗ Found {orphaned} orphaned programs")
            else:
                print("   ✓ No orphaned programs")
            print()
            
            # Check for orphaned requirements
            print("4. Checking for Orphaned Requirements:")
            result = conn.execute(text("""
                SELECT COUNT(*) FROM admission_requirements_structured r
                LEFT JOIN programs p ON r.program_id = p.id
                WHERE p.id IS NULL
            """))
            orphaned_req = result.scalar()
            
            if orphaned_req > 0:
                print(f"   ✗ Found {orphaned_req} orphaned requirements")
            else:
                print("   ✓ No orphaned requirements")
            print()
            
            # Check data quality
            print("5. Data Quality Check:")
            result = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_programs,
                    COUNT(CASE WHEN raw_requirements_text IS NULL OR LENGTH(raw_requirements_text) < 100 THEN 1 END) as no_raw_text,
                    COUNT(CASE WHEN tuition_usd IS NULL THEN 1 END) as no_tuition,
                    COUNT(CASE WHEN fall_deadline IS NULL AND spring_deadline IS NULL THEN 1 END) as no_deadlines
                FROM programs
            """))
            quality = result.fetchone()
            
            print(f"   Total Programs: {quality[0]}")
            print(f"   Missing Raw Text: {quality[1]} ({quality[1]/quality[0]*100:.1f}%)")
            print(f"   Missing Tuition: {quality[2]} ({quality[2]/quality[0]*100:.1f}%)")
            print(f"   Missing Deadlines: {quality[3]} ({quality[3]/quality[0]*100:.1f}%)")
            print()
            
            # Check for NULL structured data
            print("6. Structured Data Quality:")
            result = conn.execute(text("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN min_gpa IS NULL AND gpa_scale IS NULL AND 
                                    gre_required IS NULL AND toefl_min IS NULL AND 
                                    ielts_min IS NULL THEN 1 END) as completely_empty
                FROM admission_requirements_structured
            """))
            struct_quality = result.fetchone()
            
            print(f"   Total Requirements: {struct_quality[0]}")
            print(f"   Completely Empty: {struct_quality[1]} ({struct_quality[1]/struct_quality[0]*100:.1f}%)")
            print()
            
            # Check for invalid data
            print("7. Checking for Invalid Data:")
            issues = []
            
            # Invalid GPA
            result = conn.execute(text("""
                SELECT COUNT(*) FROM admission_requirements_structured
                WHERE min_gpa IS NOT NULL AND (min_gpa < 0 OR min_gpa > 4.5)
            """))
            invalid_gpa = result.scalar()
            if invalid_gpa > 0:
                issues.append(f"Invalid GPA values: {invalid_gpa}")
            
            # Invalid TOEFL
            result = conn.execute(text("""
                SELECT COUNT(*) FROM admission_requirements_structured
                WHERE toefl_min IS NOT NULL AND (toefl_min < 0 OR toefl_min > 120)
            """))
            invalid_toefl = result.scalar()
            if invalid_toefl > 0:
                issues.append(f"Invalid TOEFL values: {invalid_toefl}")
            
            # Invalid IELTS
            result = conn.execute(text("""
                SELECT COUNT(*) FROM admission_requirements_structured
                WHERE ielts_min IS NOT NULL AND (ielts_min < 0 OR ielts_min > 9)
            """))
            invalid_ielts = result.scalar()
            if invalid_ielts > 0:
                issues.append(f"Invalid IELTS values: {invalid_ielts}")
            
            if issues:
                print("   ✗ Found issues:")
                for issue in issues:
                    print(f"      - {issue}")
            else:
                print("   ✓ No invalid data found")
            print()
            
            # Summary
            print("=" * 60)
            print("SUMMARY")
            print("=" * 60)
            
            if duplicates or orphaned > 0 or orphaned_req > 0 or issues:
                print("✗ Database has issues that need fixing")
                print()
                print("Recommended Actions:")
                if duplicates:
                    print("  1. Remove duplicate universities")
                if orphaned > 0:
                    print("  2. Remove orphaned programs")
                if orphaned_req > 0:
                    print("  3. Remove orphaned requirements")
                if issues:
                    print("  4. Clean invalid data")
            else:
                print("✓ Database structure is healthy")
                print()
                if quality[1] > quality[0] * 0.3:
                    print("⚠ Note: Many programs missing raw text (scraping issue)")
                if struct_quality[1] > struct_quality[0] * 0.5:
                    print("⚠ Note: Many requirements empty (LLM extraction issue)")
            
            print()
            print("=" * 60)
            
    except Exception as e:
        logger.error(f"Error diagnosing database: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    diagnose_database()
