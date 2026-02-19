"""
SQLAlchemy ORM models for the Admission Scraper System.
"""
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, Date, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class University(Base):
    """University entity."""
    __tablename__ = 'universities'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False, unique=True)
    city = Column(String(100))
    state = Column(String(100))
    type = Column(String(50))
    website = Column(String(500))
    
    # Relationship
    programs = relationship("Program", back_populates="university", cascade="all, delete-orphan")
    
    def __repr__(self) -> str:
        return f"<University(id={self.id}, name='{self.name}')>"


class Program(Base):
    """Program entity."""
    __tablename__ = 'programs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    university_id = Column(Integer, ForeignKey('universities.id'), nullable=False)
    program_name = Column(String(255), nullable=False)
    degree_type = Column(String(50))
    tuition_usd = Column(Float)
    fall_deadline = Column(String(50))  # Changed to String to support YYYY-MM-DD format
    spring_deadline = Column(String(50))  # Changed to String to support YYYY-MM-DD format
    raw_requirements_text = Column(Text)
    
    # Relationships
    university = relationship("University", back_populates="programs")
    structured_requirements = relationship(
        "AdmissionRequirementsStructured", 
        back_populates="program", 
        cascade="all, delete-orphan",
        uselist=False
    )
    
    def __repr__(self) -> str:
        return f"<Program(id={self.id}, name='{self.program_name}', university_id={self.university_id})>"


class AdmissionRequirementsStructured(Base):
    """Structured admission requirements entity."""
    __tablename__ = 'admission_requirements_structured'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    program_id = Column(Integer, ForeignKey('programs.id'), nullable=False, unique=True)
    min_gpa = Column(Float)
    gpa_scale = Column(Float)
    gre_required = Column(Boolean)
    gre_min_verbal = Column(Integer)
    gre_min_quant = Column(Integer)
    gre_min_total = Column(Integer)
    ielts_min = Column(Float)
    toefl_min = Column(Integer)
    work_experience_required = Column(Boolean)
    min_work_experience_years = Column(Integer)
    
    # Relationship
    program = relationship("Program", back_populates="structured_requirements")
    
    def __repr__(self) -> str:
        return f"<AdmissionRequirementsStructured(id={self.id}, program_id={self.program_id})>"
