"""
Test script for data extractor functionality.
"""
import logging
from scraper.fetcher import Fetcher
from scraper.extractor import Extractor
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_extractor():
    """Test extractor with sample HTML."""
    try:
        logger.info("Testing Extractor...")
        
        # Fetch real HTML
        fetcher = Fetcher()
        test_url = "https://cs.stanford.edu/admissions/masters-admissions"
        html = fetcher.fetch(test_url)
        
        if not html:
            logger.error("Failed to fetch HTML for testing")
            return False
        
        # Test extractor
        extractor = Extractor()
        university_name = "Stanford University"
        
        logger.info(f"Extracting data from {university_name}...")
        extracted_data = extractor.extract(html, university_name, test_url)
        
        # Validate extracted data
        logger.info("Extracted data:")
        logger.info(f"  University: {extracted_data.get('university_name')}")
        logger.info(f"  Program: {extracted_data.get('program_name')}")
        logger.info(f"  Tuition: ${extracted_data.get('tuition_per_year_usd')}")
        logger.info(f"  Fall Deadline: {extracted_data.get('fall_deadline')}")
        logger.info(f"  Spring Deadline: {extracted_data.get('spring_deadline')}")
        logger.info(f"  Raw Requirements Length: {len(extracted_data.get('raw_requirements_text', ''))} chars")
        
        # Check required fields
        assert extracted_data.get('university_name'), "Missing university_name"
        assert extracted_data.get('program_name'), "Missing program_name"
        assert extracted_data.get('raw_requirements_text'), "Missing raw_requirements_text"
        
        logger.info("✓ Extractor test completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Extractor test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_extractor()
    exit(0 if success else 1)
