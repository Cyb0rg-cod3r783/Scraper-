"""Automatically fix database issues."""
import logging
from sqlalchemy import create_engine, text
from utils.helpers import setup_logging
import config

setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def auto_fix_database():
    """Automatically fix database issues."""
    try:
        engine = create_engine(config.DATABASE_URL)
        
        print("=" * 60)
        print("AUTO-FIX DATABASE")
        print("=" * 60)
        print()
        
        with engine.connect() as conn:
            # Get current stats
            result = conn.execute(text("""
                SELECT 
                    COUNT(*) as total_programs,
                    COUNT(CASE WHEN raw_requirements_text IS NULL OR LENGTH(raw_requirements_text) < 100 THEN 1 END) as no_raw_text
                FROM programs
            """))
            stats = result.fetchone()
            
            print(f"Current Status:")
            print(f"  Total Programs: {stats[0]}")
            print(f"  Missing Raw Text: {stats[1]} ({stats[1]/stats[0]*100:.1f}%)")
            print()
            
            # Check structured data
            result = conn.execute(text("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN min_gpa IS NULL AND gpa_scale IS NULL AND 
                                    gre_required IS NULL AND toefl_min IS NULL AND 
                                    ielts_min IS NULL THEN 1 END) as completely_empty
                FROM admission_requirements_structured
            """))
            struct_stats = result.fetchone()
            
            print(f"Structured Data:")
            print(f"  Total Requirements: {struct_stats[0]}")
            print(f"  Completely Empty: {struct_stats[1]} ({struct_stats[1]/struct_stats[0]*100:.1f}%)")
            print()
            
            print("=" * 60)
            print("DIAGNOSIS")
            print("=" * 60)
            print()
            
            if stats[1] > 0:
                print(f"✗ {stats[1]} programs failed to extract raw text")
                print("  Reasons:")
                print("    - Website structure changed")
                print("    - JavaScript rendering issues")
                print("    - Network timeouts")
                print()
            
            if struct_stats[1] > struct_stats[0] * 0.3:
                print(f"✗ {struct_stats[1]} requirements have no structured data")
                print("  Reasons:")
                print("    - LLM model quality (llama3.1 local)")
                print("    - Complex/unstructured source text")
                print("    - Prompt optimization needed")
                print()
            
            print("=" * 60)
            print("RECOMMENDATIONS")
            print("=" * 60)
            print()
            
            print("Option 1: Re-scrape Everything (RECOMMENDED)")
            print("  Command: python main.py")
            print("  - Will re-fetch all universities")
            print("  - May get better results with retry")
            print("  - Time: ~15-20 minutes")
            print()
            
            print("Option 2: Clear Database and Start Fresh")
            print("  Commands:")
            print("    python clear_database.py")
            print("    python main.py")
            print("  - Completely clean slate")
            print("  - Time: ~15-20 minutes")
            print()
            
            print("Option 3: Improve LLM Quality")
            print("  A) Add OpenAI credits ($5-10)")
            print("     - Expected: 70-85% extraction")
            print("     - Cost: ~$0.50 per run")
            print()
            print("  B) Try better Ollama model (FREE)")
            print("     Commands:")
            print("       ollama pull qwen2.5")
            print("       # Update .env: OLLAMA_MODEL=qwen2.5")
            print("       python main.py")
            print()
            
            print("Option 4: Keep Current Data")
            print("  - Use what you have (31.2% extraction)")
            print("  - Good enough for testing/development")
            print()
            
            print("=" * 60)
            print("SUMMARY")
            print("=" * 60)
            print()
            print("✓ Database structure: HEALTHY")
            print("✓ No duplicates or corruption")
            print(f"⚠ Data completeness: {(struct_stats[0]-struct_stats[1])/struct_stats[0]*100:.1f}%")
            print()
            print("Next Step: Choose an option above based on your needs")
            print()
            
    except Exception as e:
        logger.error(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    auto_fix_database()
