"""
Test script for HTML fetcher functionality.
"""
import logging
from scraper.fetcher import Fetcher
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_fetcher():
    """Test fetcher with a sample URL."""
    try:
        logger.info("Testing Fetcher...")
        fetcher = Fetcher()
        
        # Test with a simple URL that should work with requests
        test_url = "https://cs.stanford.edu/admissions/masters-admissions"
        
        logger.info(f"Fetching: {test_url}")
        html = fetcher.fetch(test_url)
        
        if html:
            logger.info(f"✓ Successfully fetched HTML ({len(html)} bytes)")
            logger.info(f"✓ Content preview: {html[:200]}...")
            
            # Check if content contains expected keywords
            if 'admission' in html.lower() or 'master' in html.lower():
                logger.info("✓ Content contains expected keywords")
            else:
                logger.warning("⚠ Content may not contain admission information")
            
            logger.info("Fetcher test completed successfully!")
            return True
        else:
            logger.error("✗ Failed to fetch HTML")
            return False
        
    except Exception as e:
        logger.error(f"Fetcher test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_fetcher()
    exit(0 if success else 1)
