"""
Direct test of Anthropic API integration.
"""
import logging
from scraper.llm_parser import LLMParser
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_anthropic():
    """Test Anthropic API with sample text."""
    try:
        logger.info("=" * 60)
        logger.info("TESTING ANTHROPIC API INTEGRATION")
        logger.info("=" * 60)
        
        # Sample admission requirements text
        sample_text = """
        MS in Computer Science Admission Requirements
        
        Academic Requirements:
        - Minimum GPA: 3.5 on a 4.0 scale
        - GRE General Test required (minimum scores: Verbal 160, Quantitative 165)
        
        English Proficiency:
        - TOEFL: Minimum score of 100 (iBT)
        - IELTS: Minimum overall band score of 7.0
        
        Application Deadlines:
        - Fall admission: December 15, 2024
        - Spring admission: September 1, 2024
        
        Tuition and Fees:
        - Annual tuition: $58,000
        
        Work Experience:
        - Not required but preferred
        """
        
        logger.info("Initializing LLM Parser...")
        parser = LLMParser()
        
        logger.info(f"Active provider: {parser.active_provider.upper()}")
        logger.info("")
        logger.info("Parsing sample text...")
        
        result = parser.parse(sample_text, "Test University")
        
        logger.info("")
        logger.info("=" * 60)
        logger.info("EXTRACTED DATA:")
        logger.info("=" * 60)
        for key, value in result.items():
            logger.info(f"{key}: {value}")
        logger.info("=" * 60)
        
        # Count non-null fields
        non_null = sum(1 for v in result.values() if v is not None)
        logger.info(f"\nExtracted {non_null}/{len(result)} fields")
        
        if non_null > 0:
            logger.info("\n✓ Anthropic API is working correctly!")
            logger.info("You can now run: python main.py")
            return True
        else:
            logger.error("\n✗ No data extracted - check API key")
            return False
            
    except Exception as e:
        logger.error(f"Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_anthropic()
    exit(0 if success else 1)
