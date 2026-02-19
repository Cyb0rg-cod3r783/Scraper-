# Design Document: Admission Scraper System

## Overview

The Admission Scraper System is a modular Python application that extracts admission requirements for MS in Computer Science programs from US universities. The system uses a hybrid fetching strategy (requests + Playwright fallback), processes HTML to extract structured data, and stores results in PostgreSQL. The architecture emphasizes clean separation of concerns with distinct modules for fetching, extraction, parsing, and database operations.

## Architecture

### High-Level Architecture

```
┌─────────────┐
│   main.py   │  Orchestrator
└──────┬──────┘
       │
       ├──────> Seed Reader (CSV)
       │
       ├──────> Fetcher (requests/Playwright)
       │
       ├──────> Extractor (BeautifulSoup)
       │
       ├──────> Parser (regex/LLM fallback)
       │
       └──────> Database (SQLAlchemy + PostgreSQL)
```

### Module Responsibilities

1. **main.py**: Orchestrates the scraping workflow
   - Reads seed data
   - Coordinates fetching, extraction, parsing
   - Handles database persistence
   - Manages error handling and logging

2. **scraper/fetcher.py**: HTML retrieval with hybrid strategy
   - Primary: requests-based static HTML fetch
   - Fallback: Playwright for JS-rendered content
   - Returns raw HTML string

3. **scraper/extractor.py**: Data extraction from HTML
   - Uses BeautifulSoup for DOM traversal
   - Extracts specific fields (tuition, deadlines, raw requirements)
   - Returns structured dictionary

4. **scraper/parser.py**: Structured signal extraction
   - Regex-based parsing for admission signals
   - LLM fallback placeholder for complex cases
   - Returns JSON-compatible dictionary

5. **db/models.py**: SQLAlchemy ORM models
   - University, Program, AdmissionRequirementsStructured models
   - Defines relationships and constraints

6. **db/database.py**: Database operations
   - Connection management
   - CRUD operations
   - Transaction handling

7. **config.py**: Configuration management
   - Database connection string
   - Playwright settings
   - Thresholds and timeouts

8. **utils/helpers.py**: Utility functions
   - CSV reading
   - Common validation logic
   - Logging setup

## Components and Interfaces

### Fetcher Component

```python
class Fetcher:
    """Handles HTML retrieval with hybrid fetch strategy."""
    
    def __init__(self, config: Config):
        """Initialize with configuration."""
        pass
    
    def fetch_html(self, url: str) -> str:
        """
        Fetch HTML from URL using hybrid strategy.
        
        Args:
            url: Target URL to fetch
            
        Returns:
            HTML content as string
            
        Raises:
            FetchError: If both requests and Playwright fail
        """
        pass
    
    def _fetch_with_requests(self, url: str) -> tuple[str, bool]:
        """
        Attempt static HTML fetch with requests.
        
        Returns:
            Tuple of (html_content, should_fallback)
        """
        pass
    
    def _fetch_with_playwright(self, url: str) -> str:
        """
        Fetch HTML using Playwright headless browser.
        
        Returns:
            Fully rendered HTML content
        """
        pass
    
    def _should_use_playwright(self, html: str, url: str) -> bool:
        """
        Determine if Playwright fallback is needed.
        
        Checks:
        - Content length threshold
        - Presence of key sections
        """
        pass
```

### Extractor Component

```python
class Extractor:
    """Extracts structured data from HTML."""
    
    def extract_program_data(self, html: str, url: str) -> dict:
        """
        Extract admission data fields from HTML.
        
        Args:
            html: HTML content
            url: Source URL for context
            
        Returns:
            Dictionary with keys:
            - university_name
            - program_name
            - tuition_per_year_usd
            - fall_deadline
            - spring_deadline
            - raw_requirements_text
        """
        pass
    
    def _extract_university_name(self, soup: BeautifulSoup) -> str | None:
        """Extract university name from HTML."""
        pass
    
    def _extract_tuition(self, soup: BeautifulSoup) -> float | None:
        """Extract tuition amount in USD."""
        pass
    
    def _extract_deadlines(self, soup: BeautifulSoup) -> dict:
        """Extract fall and spring deadlines."""
        pass
    
    def _extract_raw_requirements(self, soup: BeautifulSoup) -> str | None:
        """Extract complete raw admission requirements text."""
        pass
```

### Parser Component

```python
class LLMParser:
    """Parses raw requirements text into structured signals using LLM."""
    
    def __init__(self):
        """
        Initialize LLM parser with OpenAI, Anthropic, and Ollama clients.
        Automatically detects available providers and sets up fallback chain.
        """
        pass
    
    def parse(self, raw_text: str, university_name: str, html: str = None) -> dict:
        """
        Parse raw requirements into structured signals using LLM.
        
        Tries providers in order: OpenAI → Anthropic → Ollama
        
        Args:
            raw_text: Raw admission requirements text
            university_name: Name of university for context
            html: Optional HTML for additional context
            
        Returns:
            Dictionary with keys:
            - min_gpa
            - gpa_scale
            - gre_required
            - gre_min_verbal
            - gre_min_quant
            - gre_min_total
            - ielts_min
            - toefl_min
            - work_experience_required
            - min_work_experience_years
            - tuition_per_year_usd
            - fall_deadline
            - spring_deadline
        """
        pass
    
    def _parse_with_openai(self, raw_text: str, university_name: str) -> dict:
        """
        Parse using OpenAI GPT-4o-mini API.
        
        Uses JSON mode for structured output.
        """
        pass
    
    def _parse_with_anthropic(self, raw_text: str, university_name: str) -> dict:
        """
        Parse using Anthropic Claude API.
        
        Extracts JSON from response text.
        """
        pass
    
    def _parse_with_ollama(self, raw_text: str, university_name: str) -> dict:
        """
        Parse using Ollama local LLM (e.g., llama3.1, deepseek-coder).
        
        Uses Ollama's JSON format mode.
        """
        pass
    
    def _create_prompt(self, raw_text: str, university_name: str) -> str:
        """
        Create detailed prompt for LLM with extraction instructions.
        
        Includes:
        - Field definitions and valid ranges
        - Format requirements (JSON)
        - Examples of expected output
        - Validation rules
        """
        pass
    
    def _validate_and_clean(self, result: dict) -> dict:
        """
        Validate and clean LLM output.
        
        Checks:
        - GPA: 0.0-4.0 (or 0.0-10.0 for scale)
        - GRE scores: 130-170 (verbal/quant), 260-340 (total)
        - TOEFL: 0-120
        - IELTS: 0.0-9.0
        - Work experience: 0-20 years
        - Tuition: 1000-150000 USD
        - Dates: YYYY-MM-DD format
        """
        pass
    
    def _validate_float(self, value: Any, min_val: float, max_val: float) -> float | None:
        """Validate float value within range."""
        pass
    
    def _validate_int(self, value: Any, min_val: int, max_val: int) -> int | None:
        """Validate integer value within range."""
        pass
    
    def _validate_bool(self, value: Any) -> bool | None:
        """Validate boolean value."""
        pass
    
    def _validate_date(self, value: Any) -> str | None:
        """Validate date string in YYYY-MM-DD format."""
        pass
    
    def _empty_structure(self) -> dict:
        """Return empty structure with all fields set to None."""
        pass
```

### Database Models

```python
from sqlalchemy import Column, Integer, String, Float, Boolean, Text, ForeignKey, Date
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class University(Base):
    """University entity."""
    __tablename__ = 'universities'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    city = Column(String(100))  # City where university is located
    state = Column(String(100))  # State abbreviation (e.g., CA, MA)
    type = Column(String(50))  # public/private
    website = Column(String(500))
    
    programs = relationship("Program", back_populates="university")

class Program(Base):
    """Academic program entity."""
    __tablename__ = 'programs'
    
    id = Column(Integer, primary_key=True)
    university_id = Column(Integer, ForeignKey('universities.id'), nullable=False)
    program_name = Column(String(255), nullable=False)
    degree_type = Column(String(50))  # MS, PhD, etc.
    tuition_usd = Column(Float)
    fall_deadline = Column(Date)
    spring_deadline = Column(Date)
    raw_requirements_text = Column(Text)
    
    university = relationship("University", back_populates="programs")
    structured_requirements = relationship("AdmissionRequirementsStructured", 
                                          back_populates="program", 
                                          uselist=False)

class AdmissionRequirementsStructured(Base):
    """Structured admission requirements."""
    __tablename__ = 'admission_requirements_structured'
    
    id = Column(Integer, primary_key=True)
    program_id = Column(Integer, ForeignKey('programs.id'), nullable=False)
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
    
    program = relationship("Program", back_populates="structured_requirements")
```

### Database Operations

```python
class DatabaseManager:
    """Manages database operations."""
    
    def __init__(self, connection_string: str):
        """Initialize database connection."""
        pass
    
    def create_tables(self):
        """Create all tables if they don't exist."""
        pass
    
    def save_university(self, university_data: dict) -> int:
        """
        Save university and return ID.
        
        Returns:
            University ID
        """
        pass
    
    def save_program(self, program_data: dict, university_id: int) -> int:
        """
        Save program and return ID.
        
        Args:
            program_data: Program fields
            university_id: Foreign key to university
            
        Returns:
            Program ID
        """
        pass
    
    def save_structured_requirements(self, requirements: dict, program_id: int):
        """
        Save structured requirements.
        
        Args:
            requirements: Structured admission signals
            program_id: Foreign key to program
        """
        pass
```

## Data Models

### Seed Data Format (CSV)

```csv
university_name,program_url,city,state,type
Stanford University,https://cs.stanford.edu/admissions/ms,Stanford,CA,private
MIT,https://www.eecs.mit.edu/academics/graduate-programs/admission/,Cambridge,MA,private
```

Note: city, state, and type columns are optional. If not provided, values will be stored as null in the database.

### Extracted Data Format

```python
{
    "university_name": "Stanford University",
    "program_name": "MS in Computer Science",
    "tuition_per_year_usd": 58416.0,
    "fall_deadline": "2024-12-15",
    "spring_deadline": None,
    "raw_requirements_text": "Applicants must have a bachelor's degree..."
}
```

### Structured Requirements Format

```python
{
    "min_gpa": 3.0,
    "gpa_scale": 4.0,
    "gre_required": True,
    "gre_min_verbal": 155,
    "gre_min_quant": 165,
    "gre_min_total": 320,
    "ielts_min": 7.0,
    "toefl_min": 100,
    "work_experience_required": False,
    "min_work_experience_years": None
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Property 1: Playwright Fallback Activation on Small Content

*For any* HTML content returned by requests, if the content length is below the configured threshold, then Playwright fallback should be activated.

**Validates: Requirements 1.2**

### Property 2: Playwright Fallback Activation on Missing Sections

*For any* HTML content returned by requests, if key sections (such as "admission requirements") are missing, then Playwright fallback should be activated.

**Validates: Requirements 1.3**

### Property 3: Fetch Logging Completeness

*For any* fetch attempt (successful or failed), the system should log the attempt with URL and status information.

**Validates: Requirements 1.6**

### Property 4: Extraction Field Completeness

*For any* valid HTML content containing program information, the extractor should return a dictionary containing all expected keys (university_name, program_name, tuition_per_year_usd, fall_deadline, spring_deadline, raw_requirements_text), even if some values are None.

**Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.8**

### Property 5: Extraction Resilience to Field Failures

*For any* HTML content where extraction fails for one field, the extractor should continue processing and extract remaining fields successfully.

**Validates: Requirements 2.7**

### Property 6: Parser Output Structure

*For any* raw requirements text, the parser should return a JSON-serializable dictionary containing all expected admission signal keys (min_gpa, gpa_scale, gre_required, gre_min_verbal, gre_min_quant, gre_min_total, ielts_min, toefl_min, work_experience_required, min_work_experience_years).

**Validates: Requirements 3.10**

### Property 7: GPA Parsing Accuracy

*For any* text containing GPA requirements in common formats (e.g., "3.0 on a 4.0 scale", "minimum GPA: 3.5", "3.0/4.0"), the parser should correctly extract both the minimum GPA value and the scale.

**Validates: Requirements 3.1, 3.2**

### Property 8: Test Score Parsing Accuracy

*For any* text containing standardized test scores (GRE, IELTS, TOEFL) in common formats, the parser should correctly extract the minimum required scores.

**Validates: Requirements 3.3, 3.4, 3.5, 3.6**

### Property 9: Work Experience Parsing Accuracy

*For any* text mentioning work experience requirements, the parser should correctly determine if work experience is required and extract the minimum years if specified.

**Validates: Requirements 3.7, 3.8**

### Property 10: Database Referential Integrity

*For any* program data stored in the database, the program record should maintain a valid foreign key relationship to an existing university record, and any structured requirements should maintain a valid foreign key to an existing program record.

**Validates: Requirements 4.5, 4.6, 4.8**

### Property 11: CSV Processing Order Preservation

*For any* valid CSV file with multiple university entries, the system should process entries in the order they appear in the file.

**Validates: Requirements 5.4**

### Property 12: Error Isolation in Batch Processing

*For any* batch of universities being processed, if processing fails for one university, the system should continue processing all remaining universities in the batch.

**Validates: Requirements 5.5**

### Property 13: Comprehensive Event Logging

*For any* significant system event (successful scrape, fetch failure, Playwright fallback activation, parsing failure, exception), the system should log the event with contextual information (university name, URL, error details, etc.).

**Validates: Requirements 6.3, 6.4, 6.5, 6.6**

### Property 14: Exception Recovery

*For any* exception that occurs during university processing, the system should catch the exception, log it with details, and continue processing without terminating.

**Validates: Requirements 6.7**

## Error Handling

### Fetch Errors

1. **Network Failures**: Retry with exponential backoff (configurable)
2. **Timeout Errors**: Log and skip to next university
3. **Invalid URLs**: Log error and continue
4. **Playwright Failures**: Log error, mark as failed, continue

### Extraction Errors

1. **Missing Fields**: Set field value to None, log warning, continue
2. **Malformed HTML**: Log error with URL, continue with available data
3. **Encoding Issues**: Attempt multiple encodings, log if all fail

### Parsing Errors

1. **Regex Match Failures**: Set field to None, log warning
2. **Invalid Data Formats**: Log warning with example text, set to None
3. **LLM Fallback Failures**: Log error, return partial results

### Database Errors

1. **Connection Failures**: Retry with backoff, fail fast if persistent
2. **Constraint Violations**: Log error with details, skip record
3. **Transaction Failures**: Rollback, log error, continue

### Configuration Errors

1. **Missing Config Values**: Log error and fail fast at startup
2. **Invalid Config Values**: Validate at startup, fail with clear message
3. **Database Connection Issues**: Test connection at startup, fail fast

## Testing Strategy

### Dual Testing Approach

The system will employ both unit testing and property-based testing for comprehensive coverage:

- **Unit tests**: Verify specific examples, edge cases, and error conditions
- **Property tests**: Verify universal properties across all inputs
- Together these provide comprehensive coverage where unit tests catch concrete bugs and property tests verify general correctness

### Property-Based Testing

**Library**: Use `hypothesis` for Python property-based testing

**Configuration**:
- Minimum 100 iterations per property test
- Each test must reference its design document property
- Tag format: `# Feature: admission-scraper, Property {number}: {property_text}`

**Property Test Coverage**:
- Each correctness property listed above must be implemented as a single property-based test
- Tests should generate random valid inputs to verify properties hold universally
- Focus on testing invariants and universal behaviors

### Unit Testing

**Focus Areas**:
- Specific examples of successful extraction (e.g., Stanford, MIT pages)
- Edge cases: empty HTML, missing fields, malformed data
- Error conditions: network failures, invalid URLs, database errors
- Integration points: fetcher → extractor → parser → database flow
- Configuration validation at startup

**Balance**:
- Avoid writing too many unit tests for cases covered by property tests
- Focus unit tests on concrete examples and integration scenarios
- Use unit tests to document expected behavior with real-world examples

### Test Organization

```
tests/
├── unit/
│   ├── test_fetcher.py
│   ├── test_extractor.py
│   ├── test_parser.py
│   ├── test_database.py
│   └── test_integration.py
└── property/
    ├── test_fetcher_properties.py
    ├── test_extractor_properties.py
    ├── test_parser_properties.py
    └── test_database_properties.py
```

### Example Property Test

```python
from hypothesis import given, strategies as st
import hypothesis

@given(st.text(min_size=1))
@hypothesis.settings(max_examples=100)
def test_parser_output_structure(raw_text: str):
    """
    Feature: admission-scraper, Property 6: Parser Output Structure
    
    For any raw requirements text, the parser should return a 
    JSON-serializable dictionary containing all expected admission 
    signal keys.
    """
    parser = Parser()
    result = parser.parse_requirements(raw_text)
    
    # Verify structure
    assert isinstance(result, dict)
    expected_keys = {
        'min_gpa', 'gpa_scale', 'gre_required', 'gre_min_verbal',
        'gre_min_quant', 'gre_min_total', 'ielts_min', 'toefl_min',
        'work_experience_required', 'min_work_experience_years'
    }
    assert set(result.keys()) == expected_keys
    
    # Verify JSON serializable
    import json
    json.dumps(result)  # Should not raise
```

### Example Unit Test

```python
def test_extract_stanford_program():
    """Test extraction with real Stanford CS program page."""
    with open('tests/fixtures/stanford_cs.html') as f:
        html = f.read()
    
    extractor = Extractor()
    result = extractor.extract_program_data(html, 'https://cs.stanford.edu/admissions/ms')
    
    assert result['university_name'] == 'Stanford University'
    assert result['program_name'] == 'MS in Computer Science'
    assert result['tuition_per_year_usd'] > 0
    assert result['raw_requirements_text'] is not None
```

## Implementation Notes

### Hybrid Fetch Decision Logic

```python
def _should_use_playwright(self, html: str, url: str) -> bool:
    """
    Decision criteria for Playwright fallback:
    1. Content length < MIN_CONTENT_LENGTH (e.g., 5000 chars)
    2. Missing key indicators like "admission" or "requirements"
    3. Excessive JavaScript framework markers (React, Vue, Angular)
    """
    if len(html) < self.config.min_content_length:
        return True
    
    soup = BeautifulSoup(html, 'html.parser')
    text_content = soup.get_text().lower()
    
    # Check for key sections
    key_terms = ['admission', 'requirements', 'apply', 'deadline']
    if not any(term in text_content for term in key_terms):
        return True
    
    return False
```

### LLM-Based Parsing with Fallback

```python
def parse(self, raw_text: str, university_name: str) -> dict:
    """
    Parse using LLM with automatic fallback.
    
    Fallback chain: OpenAI → Anthropic → Ollama
    """
    providers = []
    if self.openai_client:
        providers.append("openai")
    if self.anthropic_client:
        providers.append("anthropic")
    if self.ollama_available:
        providers.append("ollama")
    
    for provider in providers:
        try:
            if provider == "openai":
                result = self._parse_with_openai(raw_text, university_name)
            elif provider == "anthropic":
                result = self._parse_with_anthropic(raw_text, university_name)
            else:  # ollama
                result = self._parse_with_ollama(raw_text, university_name)
            
            return self._validate_and_clean(result)
        except Exception as e:
            logger.error(f"{provider} failed: {e}")
            if provider == providers[-1]:
                return self._empty_structure()
            continue
```

### LLM Prompt Engineering

The LLM prompt includes:
- Clear field definitions with valid ranges
- JSON format requirements
- Specific extraction rules for each field
- Examples of expected output
- Instructions to return null for missing data

Key prompt sections:
```
Extract admission requirements for MS in Computer Science at {university_name}.

Return ONLY valid JSON with these exact fields:
{
  "min_gpa": <float or null>,
  "gpa_scale": <float or null>,
  "gre_required": <true/false/null>,
  "gre_min_verbal": <integer or null>,
  "gre_min_quant": <integer or null>,
  "gre_min_total": <integer or null>,
  ...
}

IMPORTANT RULES:
1. Use null if information is not found
2. For GPA: Extract minimum required GPA (e.g., 3.0, 3.5)
3. For GRE scores: Extract minimum scores (Verbal: 130-170, Quant: 130-170)
4. For TOEFL: Minimum score (0-120)
5. For IELTS: Minimum score (0.0-9.0)
...
```

### Environment Variable Configuration

```python
# .env file
DATABASE_URL=postgresql://user:password@localhost:5432/admission_database
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
OLLAMA_ENABLED=true
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1

# config.py
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv('DATABASE_URL')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
OLLAMA_ENABLED = os.getenv('OLLAMA_ENABLED', 'false').lower() == 'true'
OLLAMA_BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
OLLAMA_MODEL = os.getenv('OLLAMA_MODEL', 'llama3.1')
```

### Logging Configuration

```python
# config.py
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        },
    },
    'handlers': {
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'scraper.log',
            'formatter': 'standard',
            'level': 'INFO',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'formatter': 'standard',
            'level': 'INFO',
        }
    },
    'root': {
        'handlers': ['file', 'console'],
        'level': 'INFO',
    }
}
```

### Main Orchestration Flow

```python
def main():
    """Main scraping orchestration."""
    # Setup
    setup_logging()
    config = load_config()
    db = DatabaseManager(config.db_connection_string)
    db.create_tables()
    
    # Initialize components
    fetcher = Fetcher(config)
    extractor = Extractor()
    llm_parser = LLMParser()  # LLM-based parser with fallback
    
    # Load seed data
    universities = read_seed_csv('seed/universities.csv')
    
    # Process each university
    for univ in universities:
        try:
            # Fetch
            html = fetcher.fetch_html(univ['program_url'])
            
            # Extract
            program_data = extractor.extract_program_data(html, univ['program_url'])
            
            # Parse with LLM
            structured_reqs = llm_parser.parse(
                program_data['raw_requirements_text'],
                univ['university_name'],
                html
            )
            
            # Store
            univ_id = db.save_university({
                'name': univ['university_name'],
                'city': univ.get('city'),  # Optional
                'state': univ.get('state'),  # Optional
                'type': univ.get('type'),  # Optional
                'website': univ['program_url']
            })
            
            program_id = db.save_program(program_data, univ_id)
            db.save_structured_requirements(structured_reqs, program_id)
            
            logging.info(f"Successfully scraped {univ['university_name']}")
            
        except Exception as e:
            logging.error(f"Failed to process {univ['university_name']}: {e}")
            continue
```
