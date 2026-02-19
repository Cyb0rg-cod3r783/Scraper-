"""
Verify final scraping results.
"""
import logging
from db.database import Database
from db.models import University, Program, AdmissionRequirementsStructured
from sqlalchemy import func
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def verify_results():
    """Verify final scraping results."""
    try:
        logger.info("=" * 60)
        logger.info("FINAL SCRAPING RESULTS")
        logger.info("=" * 60)
        
        db = Database(config.DATABASE_URL)
        session = db.get_session()
        
        # Count totals
        total_universities = session.query(func.count(University.id)).scalar()
        total_programs = session.query(func.count(Program.id)).scalar()
        total_requirements = session.query(func.count(AdmissionRequirementsStructured.id)).scalar()
        
        logger.info(f"Total Universities: {total_universities}")
        logger.info(f"Total Programs: {total_programs}")
        logger.info(f"Total Structured Requirements: {total_requirements}")
        logger.info("")
        
        # Check programs with extracted data
        programs_with_tuition = session.query(func.count(Program.id)).filter(Program.tuition_usd.isnot(None)).scalar()
        programs_with_requirements = session.query(func.count(Program.id)).filter(Program.raw_requirements_text.isnot(None)).scalar()
        
        logger.info(f"Programs with tuition data: {programs_with_tuition}")
        logger.info(f"Programs with raw requirements: {programs_with_requirements}")
        logger.info("")
        
        # Check structured requirements with data
        reqs_with_gpa = session.query(func.count(AdmissionRequirementsStructured.id)).filter(
            AdmissionRequirementsStructured.min_gpa.isnot(None)
        ).scalar()
        reqs_with_gre = session.query(func.count(AdmissionRequirementsStructured.id)).filter(
            AdmissionRequirementsStructured.gre_required == True
        ).scalar()
        reqs_with_toefl = session.query(func.count(AdmissionRequirementsStructured.id)).filter(
            AdmissionRequirementsStructured.toefl_min.isnot(None)
        ).scalar()
        reqs_with_ielts = session.query(func.count(AdmissionRequirementsStructured.id)).filter(
            AdmissionRequirementsStructured.ielts_min.isnot(None)
        ).scalar()
        
        logger.info(f"Requirements with GPA: {reqs_with_gpa}")
        logger.info(f"Requirements with GRE required: {reqs_with_gre}")
        logger.info(f"Requirements with TOEFL: {reqs_with_toefl}")
        logger.info(f"Requirements with IELTS: {reqs_with_ielts}")
        logger.info("")
        
        # Show some examples
        logger.info("Sample universities with structured data:")
        programs_with_data = session.query(Program, AdmissionRequirementsStructured, University).join(
            AdmissionRequirementsStructured
        ).join(University).filter(
            AdmissionRequirementsStructured.min_gpa.isnot(None)
        ).limit(5).all()
        
        for prog, req, uni in programs_with_data:
            logger.info(f"  {uni.name}:")
            logger.info(f"    GPA: {req.min_gpa}/{req.gpa_scale}")
            logger.info(f"    GRE: {req.gre_required}")
            logger.info(f"    TOEFL: {req.toefl_min}, IELTS: {req.ielts_min}")
        
        session.close()
        logger.info("")
        logger.info("=" * 60)
        logger.info("✓ Verification complete!")
        logger.info("=" * 60)
        return True
        
    except Exception as e:
        logger.error(f"Verification failed: {e}")
        return False

if __name__ == "__main__":
    success = verify_results()
    exit(0 if success else 1)
