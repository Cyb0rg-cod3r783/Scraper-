"""
Test LLM parser with a single university.
"""
import logging
from scraper.fetcher import Fetcher
from scraper.extractor import Extractor
from scraper.llm_parser import LLMParser
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def test_llm_parser():
    """Test LLM parser with Stanford University."""
    try:
        logger.info("=" * 60)
        logger.info("TESTING LLM PARSER")
        logger.info("=" * 60)
        
        # Test university
        university_name = "Stanford University"
        test_url = "https://cs.stanford.edu/admissions/masters-admissions"
        
        logger.info(f"Testing with: {university_name}")
        logger.info(f"URL: {test_url}")
        logger.info("")
        
        # Fetch HTML
        logger.info("Step 1: Fetching HTML...")
        fetcher = Fetcher()
        html = fetcher.fetch(test_url)
        
        if not html:
            logger.error("Failed to fetch HTML")
            return False
        
        logger.info(f"✓ Fetched {len(html)} bytes")
        logger.info("")
        
        # Extract raw requirements
        logger.info("Step 2: Extracting raw requirements...")
        extractor = Extractor()
        extracted_data = extractor.extract(html, university_name, test_url)
        raw_requirements = extracted_data.get('raw_requirements_text', '')
        
        logger.info(f"✓ Extracted {len(raw_requirements)} chars of raw text")
        logger.info(f"Preview: {raw_requirements[:200]}...")
        logger.info("")
        
        # Parse with LLM
        logger.info("Step 3: Parsing with LLM (this may take 5-10 seconds)...")
        llm_parser = LLMParser()
        structured = llm_parser.parse(raw_requirements, university_name, html)
        
        logger.info("")
        logger.info("=" * 60)
        logger.info("EXTRACTED STRUCTURED DATA:")
        logger.info("=" * 60)
        logger.info(f"Min GPA: {structured.get('min_gpa')}")
        logger.info(f"GPA Scale: {structured.get('gpa_scale')}")
        logger.info(f"GRE Required: {structured.get('gre_required')}")
        logger.info(f"GRE Verbal: {structured.get('gre_min_verbal')}")
        logger.info(f"GRE Quant: {structured.get('gre_min_quant')}")
        logger.info(f"GRE Total: {structured.get('gre_min_total')}")
        logger.info(f"TOEFL Min: {structured.get('toefl_min')}")
        logger.info(f"IELTS Min: {structured.get('ielts_min')}")
        logger.info(f"Work Experience Required: {structured.get('work_experience_required')}")
        logger.info(f"Min Work Experience Years: {structured.get('min_work_experience_years')}")
        logger.info(f"Tuition (USD): ${structured.get('tuition_per_year_usd')}")
        logger.info(f"Fall Deadline: {structured.get('fall_deadline')}")
        logger.info(f"Spring Deadline: {structured.get('spring_deadline')}")
        logger.info("=" * 60)
        logger.info("")
        
        # Count non-null fields
        non_null_count = sum(1 for v in structured.values() if v is not None)
        total_fields = len(structured)
        extraction_rate = (non_null_count / total_fields) * 100
        
        logger.info(f"Extraction Rate: {non_null_count}/{total_fields} fields ({extraction_rate:.1f}%)")
        logger.info("")
        logger.info("✓ LLM parser test completed successfully!")
        logger.info("")
        logger.info("If you see structured data above, the LLM parser is working!")
        logger.info("You can now run: python main.py")
        
        return True
        
    except Exception as e:
        logger.error(f"LLM parser test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_llm_parser()
    exit(0 if success else 1)
