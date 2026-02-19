"""
Test script for CSV reading functionality.
"""
import logging
from utils.helpers import read_seed_csv, setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_csv_reading():
    """Test reading seed CSV file."""
    try:
        logger.info(f"Testing CSV reading from {config.SEED_CSV_PATH}...")
        universities = read_seed_csv(config.SEED_CSV_PATH)
        
        logger.info(f"✓ Successfully read {len(universities)} universities")
        
        # Display first 3 entries
        logger.info("Sample entries:")
        for i, entry in enumerate(universities[:3], 1):
            logger.info(f"  {i}. {entry['university_name']}")
            logger.info(f"     URL: {entry['program_url']}")
        
        # Validate data structure
        for entry in universities:
            assert 'university_name' in entry, "Missing university_name"
            assert 'program_url' in entry, "Missing program_url"
            assert entry['university_name'], "Empty university_name"
            assert entry['program_url'], "Empty program_url"
        
        logger.info("✓ All entries have valid structure")
        logger.info("CSV reading test completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"CSV reading test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_csv_reading()
    exit(0 if success else 1)
