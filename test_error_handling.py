"""
Test error handling with invalid URLs.
"""
import logging
from main import AdmissionScraper
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_error_handling():
    """Test error handling with invalid URLs."""
    try:
        logger.info("Testing error handling...")
        
        # Create a test CSV with invalid URLs
        test_csv_content = """university_name,program_url
Invalid University,https://invalid-url-that-does-not-exist.com/test
Stanford University,https://cs.stanford.edu/admissions/masters-admissions
Another Invalid,https://another-invalid-url.com/test
"""
        
        with open('test_error_seed.csv', 'w') as f:
            f.write(test_csv_content)
        
        # Update config temporarily
        original_seed_path = config.SEED_CSV_PATH
        config.SEED_CSV_PATH = 'test_error_seed.csv'
        
        # Run scraper - should handle errors gracefully
        scraper = AdmissionScraper()
        scraper.run()
        
        # Restore original config
        config.SEED_CSV_PATH = original_seed_path
        
        logger.info("✓ Error handling test completed - system continued despite failures!")
        return True
        
    except Exception as e:
        logger.error(f"Error handling test failed: {e}")
        config.SEED_CSV_PATH = original_seed_path
        return False

if __name__ == "__main__":
    success = test_error_handling()
    exit(0 if success else 1)
