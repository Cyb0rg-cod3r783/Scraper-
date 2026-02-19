"""
Test script for requirements parser functionality.
"""
import logging
from scraper.parser import Parser
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_parser():
    """Test parser with sample requirements text."""
    try:
        logger.info("Testing Parser...")
        
        # Sample requirements text
        sample_text = """
        Admission Requirements:
        - Minimum GPA of 3.5 on a 4.0 scale
        - GRE required with minimum scores: Verbal 155, Quantitative 165, Total 320
        - TOEFL minimum score of 100 or IELTS minimum score of 7.0
        - Bachelor's degree in Computer Science or related field
        - 2 years of professional work experience preferred
        - Strong programming skills in Python, Java, or C++
        """
        
        parser = Parser()
        logger.info("Parsing sample requirements text...")
        structured = parser.parse(sample_text)
        
        # Display parsed data
        logger.info("Parsed structured data:")
        logger.info(f"  Min GPA: {structured.get('min_gpa')}")
        logger.info(f"  GPA Scale: {structured.get('gpa_scale')}")
        logger.info(f"  GRE Required: {structured.get('gre_required')}")
        logger.info(f"  GRE Verbal: {structured.get('gre_min_verbal')}")
        logger.info(f"  GRE Quant: {structured.get('gre_min_quant')}")
        logger.info(f"  GRE Total: {structured.get('gre_min_total')}")
        logger.info(f"  TOEFL Min: {structured.get('toefl_min')}")
        logger.info(f"  IELTS Min: {structured.get('ielts_min')}")
        logger.info(f"  Work Experience Required: {structured.get('work_experience_required')}")
        logger.info(f"  Min Work Experience Years: {structured.get('min_work_experience_years')}")
        
        # Validate some extractions
        assert structured.get('min_gpa') == 3.5, "GPA not extracted correctly"
        assert structured.get('gpa_scale') == 4.0, "GPA scale not extracted correctly"
        assert structured.get('gre_required') == True, "GRE required not detected"
        assert structured.get('toefl_min') == 100, "TOEFL not extracted correctly"
        assert structured.get('ielts_min') == 7.0, "IELTS not extracted correctly"
        
        logger.info("✓ Parser test completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Parser test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_parser()
    exit(0 if success else 1)
