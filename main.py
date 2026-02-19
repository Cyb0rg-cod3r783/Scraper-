"""
Main orchestrator for the Admission Scraper System.
"""
import logging
from typing import Dict, Any

import config
from utils.helpers import read_seed_csv, setup_logging
from scraper.fetcher import Fetcher
from scraper.extractor import Extractor
from scraper.parser import Parser
from scraper.llm_parser import LLMParser
from db.database import Database

logger = logging.getLogger(__name__)


class AdmissionScraper:
    """Main scraper orchestrator."""
    
    def __init__(self):
        """Initialize scraper components."""
        self.fetcher = Fetcher()
        self.extractor = Extractor()
        self.parser = Parser()
        self.llm_parser = LLMParser()  # Add LLM parser
        self.database = Database(config.DATABASE_URL)
    
    def run(self) -> None:
        """Execute the scraping pipeline."""
        logger.info("Starting Admission Scraper System")
        
        # Initialize database
        try:
            self.database.create_tables()
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            return
        
        # Read seed data
        try:
            universities = read_seed_csv(config.SEED_CSV_PATH)
        except Exception as e:
            logger.error(f"Failed to read seed data: {e}")
            return
        
        # Process each university
        success_count = 0
        failure_count = 0
        
        for entry in universities:
            try:
                self._process_university(entry)
                success_count += 1
            except Exception as e:
                logger.error(f"Failed to process {entry['university_name']}: {e}")
                failure_count += 1
                continue
        
        logger.info(f"Scraping completed. Success: {success_count}, Failures: {failure_count}")
    
    def _process_university(self, entry: Dict[str, str]) -> None:
        """
        Process a single university.
        
        Args:
            entry: Dictionary containing university_name and program_url
        """
        university_name = entry['university_name']
        program_url = entry['program_url']
        
        logger.info(f"Processing: {university_name}")
        
        # Fetch HTML
        html = self.fetcher.fetch(program_url)
        if not html:
            raise Exception(f"Failed to fetch HTML for {university_name}")
        
        # Extract data
        extracted_data = self.extractor.extract(html, university_name, program_url)
        
        # Parse structured requirements using LLM
        raw_requirements = extracted_data.get('raw_requirements_text', '')
        structured_requirements = self.llm_parser.parse(raw_requirements, university_name, html)
        
        # Merge tuition and deadlines from LLM into extracted_data
        if structured_requirements.get('tuition_per_year_usd'):
            extracted_data['tuition_per_year_usd'] = structured_requirements['tuition_per_year_usd']
        if structured_requirements.get('fall_deadline'):
            extracted_data['fall_deadline'] = structured_requirements['fall_deadline']
        if structured_requirements.get('spring_deadline'):
            extracted_data['spring_deadline'] = structured_requirements['spring_deadline']
        
        # Save to database
        session = self.database.get_session()
        try:
            # Log missing metadata
            if not entry.get('city'):
                logger.warning(f"Missing city metadata for {university_name}")
            if not entry.get('state'):
                logger.warning(f"Missing state metadata for {university_name}")
            if not entry.get('type'):
                logger.warning(f"Missing type metadata for {university_name}")
            
            # Save university with metadata
            university = self.database.save_university(
                session, 
                university_name, 
                program_url,
                city=entry.get('city'),
                state=entry.get('state'),
                university_type=entry.get('type')
            )
            
            # Save program
            program = self.database.save_program(
                session,
                university.id,
                extracted_data
            )
            
            # Save structured requirements
            self.database.save_structured_requirements(
                session,
                program.id,
                structured_requirements
            )
            
            session.commit()
            logger.info(f"Successfully saved data for {university_name}")
        
        except Exception as e:
            session.rollback()
            logger.error(f"Database error for {university_name}: {e}")
            raise
        finally:
            session.close()


def main():
    """Entry point for the scraper."""
    # Setup logging
    setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
    
    # Run scraper
    scraper = AdmissionScraper()
    scraper.run()


if __name__ == "__main__":
    main()
