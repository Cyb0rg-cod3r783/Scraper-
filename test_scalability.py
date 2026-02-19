"""
Test scalability with 5 universities.
"""
import logging
from main import AdmissionScraper
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_scalability():
    """Test with 5 universities to verify scalability."""
    try:
        logger.info("Testing scalability with 5 universities...")
        
        # Create test CSV with 5 universities
        test_csv_content = """university_name,program_url
Stanford University,https://cs.stanford.edu/admissions/masters-admissions
MIT,https://www.eecs.mit.edu/academics/graduate-programs/master-of-science-in-computer-science/
Carnegie Mellon University,https://www.cs.cmu.edu/academics/masters/programs
UC Berkeley,https://eecs.berkeley.edu/academics/graduate/research-programs/admissions
UIUC,https://cs.illinois.edu/admissions/graduate/ms-program
"""
        
        with open('test_scalability_seed.csv', 'w') as f:
            f.write(test_csv_content)
        
        # Update config temporarily
        original_seed_path = config.SEED_CSV_PATH
        config.SEED_CSV_PATH = 'test_scalability_seed.csv'
        
        # Run scraper
        scraper = AdmissionScraper()
        scraper.run()
        
        # Restore original config
        config.SEED_CSV_PATH = original_seed_path
        
        logger.info("✓ Scalability test completed successfully!")
        logger.info("System can handle multiple universities sequentially.")
        logger.info("For full 50 universities, run: python run_full_scraper.py")
        return True
        
    except Exception as e:
        logger.error(f"Scalability test failed: {e}")
        config.SEED_CSV_PATH = original_seed_path
        return False

if __name__ == "__main__":
    success = test_scalability()
    exit(0 if success else 1)
