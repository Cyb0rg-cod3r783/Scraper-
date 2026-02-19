"""
End-to-end test with a few universities.
"""
import logging
from main import AdmissionScraper
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_end_to_end():
    """Test complete pipeline with 2 universities."""
    try:
        logger.info("Starting end-to-end test...")
        
        # Temporarily modify seed path to use a test CSV
        original_seed_path = config.SEED_CSV_PATH
        
        # Create a test CSV with just 2 universities
        test_csv_content = """university_name,program_url
Stanford University,https://cs.stanford.edu/admissions/masters-admissions
Carnegie Mellon University,https://www.cs.cmu.edu/academics/masters/programs
"""
        
        with open('test_seed.csv', 'w') as f:
            f.write(test_csv_content)
        
        # Update config temporarily
        config.SEED_CSV_PATH = 'test_seed.csv'
        
        # Run scraper
        scraper = AdmissionScraper()
        scraper.run()
        
        # Restore original config
        config.SEED_CSV_PATH = original_seed_path
        
        logger.info("✓ End-to-end test completed!")
        return True
        
    except Exception as e:
        logger.error(f"End-to-end test failed: {e}")
        config.SEED_CSV_PATH = original_seed_path
        return False

if __name__ == "__main__":
    success = test_end_to_end()
    exit(0 if success else 1)
