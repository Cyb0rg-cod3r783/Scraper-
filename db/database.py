"""
Database operations for the Admission Scraper System.
"""
import logging
from typing import Optional, Dict, Any
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

from db.models import Base, University, Program, AdmissionRequirementsStructured
import config

logger = logging.getLogger(__name__)


class Database:
    """Database manager for admission scraper."""
    
    def __init__(self, connection_string: str):
        """
        Initialize database connection.
        
        Args:
            connection_string: PostgreSQL connection string
        """
        self.engine = create_engine(connection_string)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
    def create_tables(self) -> None:
        """Create all tables in the database."""
        try:
            Base.metadata.create_all(self.engine)
            logger.info("Database tables created successfully")
        except SQLAlchemyError as e:
            logger.error(f"Failed to create database tables: {e}")
            raise
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.SessionLocal()
    
    def save_university(
        self, 
        session: Session, 
        name: str, 
        website: Optional[str] = None,
        city: Optional[str] = None,
        state: Optional[str] = None,
        university_type: Optional[str] = None
    ) -> University:
        """
        Save or retrieve university record.
        
        Args:
            session: Database session
            name: University name
            website: University website URL
            city: City where university is located
            state: State abbreviation (e.g., CA, MA)
            university_type: Type of university (public/private)
            
        Returns:
            University object
        """
        try:
            # Check if university exists
            university = session.query(University).filter_by(name=name).first()
            if university:
                # Update metadata if provided
                if city:
                    university.city = city
                if state:
                    university.state = state
                if university_type:
                    university.type = university_type
                if website:
                    university.website = website
                session.flush()
                logger.info(f"University '{name}' already exists, updated metadata")
                return university
            
            # Create new university
            university = University(
                name=name, 
                website=website,
                city=city,
                state=state,
                type=university_type
            )
            session.add(university)
            session.flush()
            logger.info(f"Saved university: {name} (city={city}, state={state}, type={university_type})")
            return university
        except SQLAlchemyError as e:
            logger.error(f"Failed to save university '{name}': {e}")
            raise
    
    def save_program(
        self, 
        session: Session, 
        university_id: int, 
        program_data: Dict[str, Any]
    ) -> Program:
        """
        Save program record.
        
        Args:
            session: Database session
            university_id: Foreign key to university
            program_data: Dictionary containing program fields
            
        Returns:
            Program object
        """
        try:
            program = Program(
                university_id=university_id,
                program_name=program_data.get('program_name'),
                degree_type=program_data.get('degree_type', 'MS'),
                tuition_usd=program_data.get('tuition_per_year_usd'),
                fall_deadline=program_data.get('fall_deadline'),
                spring_deadline=program_data.get('spring_deadline'),
                raw_requirements_text=program_data.get('raw_requirements_text')
            )
            session.add(program)
            session.flush()
            logger.info(f"Saved program: {program_data.get('program_name')} for university_id={university_id}")
            return program
        except SQLAlchemyError as e:
            logger.error(f"Failed to save program: {e}")
            raise
    
    def save_structured_requirements(
        self, 
        session: Session, 
        program_id: int, 
        requirements_data: Dict[str, Any]
    ) -> AdmissionRequirementsStructured:
        """
        Save structured admission requirements.
        
        Args:
            session: Database session
            program_id: Foreign key to program
            requirements_data: Dictionary containing structured requirements
            
        Returns:
            AdmissionRequirementsStructured object
        """
        try:
            requirements = AdmissionRequirementsStructured(
                program_id=program_id,
                min_gpa=requirements_data.get('min_gpa'),
                gpa_scale=requirements_data.get('gpa_scale'),
                gre_required=requirements_data.get('gre_required'),
                gre_min_verbal=requirements_data.get('gre_min_verbal'),
                gre_min_quant=requirements_data.get('gre_min_quant'),
                gre_min_total=requirements_data.get('gre_min_total'),
                ielts_min=requirements_data.get('ielts_min'),
                toefl_min=requirements_data.get('toefl_min'),
                work_experience_required=requirements_data.get('work_experience_required'),
                min_work_experience_years=requirements_data.get('min_work_experience_years')
            )
            session.add(requirements)
            session.flush()
            logger.info(f"Saved structured requirements for program_id={program_id}")
            return requirements
        except SQLAlchemyError as e:
            logger.error(f"Failed to save structured requirements: {e}")
            raise
