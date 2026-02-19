"""
Verify data stored in PostgreSQL database.
"""
import logging
from db.database import Database
from db.models import University, Program, AdmissionRequirementsStructured
from utils.helpers import setup_logging
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

def verify_database():
    """Verify data in database."""
    try:
        logger.info("Verifying database contents...")
        db = Database(config.DATABASE_URL)
        session = db.get_session()
        
        # Check universities
        universities = session.query(University).all()
        logger.info(f"✓ Found {len(universities)} universities in database")
        for uni in universities:
            logger.info(f"  - {uni.name}")
        
        # Check programs
        programs = session.query(Program).all()
        logger.info(f"✓ Found {len(programs)} programs in database")
        for prog in programs:
            logger.info(f"  - {prog.program_name} (University ID: {prog.university_id})")
            logger.info(f"    Raw requirements length: {len(prog.raw_requirements_text or '')} chars")
        
        # Check structured requirements
        requirements = session.query(AdmissionRequirementsStructured).all()
        logger.info(f"✓ Found {len(requirements)} structured requirements in database")
        for req in requirements:
            logger.info(f"  - Program ID {req.program_id}:")
            logger.info(f"    GPA: {req.min_gpa}/{req.gpa_scale}")
            logger.info(f"    GRE Required: {req.gre_required}")
            logger.info(f"    TOEFL: {req.toefl_min}, IELTS: {req.ielts_min}")
        
        session.close()
        logger.info("✓ Database verification completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"Database verification failed: {e}")
        return False

if __name__ == "__main__":
    success = verify_database()
    exit(0 if success else 1)
