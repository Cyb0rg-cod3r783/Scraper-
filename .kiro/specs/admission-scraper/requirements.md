# Requirements Document

## Introduction

The Admission Scraper System is a production-ready MVP that extracts admission requirements data for MS in Computer Science programs from US universities. The system collects structured admission requirement signals suitable for ML training as part of an admission prediction pipeline. It employs a hybrid scraping approach using both static HTML parsing and JavaScript rendering fallback, stores data in PostgreSQL, and provides clean separation between fetching, extraction, parsing, and database operations.

## Glossary

- **Scraper**: The system that retrieves and processes admission data from university websites
- **Fetcher**: Component responsible for retrieving HTML content from URLs
- **Extractor**: Component that locates and extracts specific data fields from HTML
- **Parser**: Component that converts raw text into structured data formats
- **Hybrid_Fetch**: Strategy that attempts static HTML parsing first, then falls back to JavaScript rendering
- **Admission_Signals**: Structured data points about admission requirements (GPA, GRE, TOEFL, etc.)
- **Raw_Requirements**: Unstructured text containing admission requirements
- **Seed_Data**: Initial CSV file containing university names and program URLs

## Requirements

### Requirement 1: Hybrid HTML Fetching

**User Story:** As a scraper system, I want to fetch HTML content using a hybrid approach, so that I can handle both static and JavaScript-rendered pages efficiently.

#### Acceptance Criteria

1. WHEN a program URL is provided, THE Fetcher SHALL attempt to retrieve HTML using the requests library first
2. WHEN the requests-based fetch returns content with length below a threshold, THE Fetcher SHALL activate Playwright fallback
3. WHEN the requests-based fetch returns content missing key sections, THE Fetcher SHALL activate Playwright fallback
4. WHEN Playwright fallback is activated, THE Fetcher SHALL launch a headless browser and wait for DOM content to load
5. WHEN Playwright fallback completes, THE Fetcher SHALL return fully rendered HTML
6. THE Fetcher SHALL log each fetch attempt with success or failure status
7. THE Fetcher SHALL log when Playwright fallback is activated

### Requirement 2: Admission Data Extraction

**User Story:** As a data extraction system, I want to extract specific admission data fields from HTML, so that I can collect structured information for ML training.

#### Acceptance Criteria

1. WHEN HTML content is provided, THE Extractor SHALL locate and extract university_name
2. WHEN HTML content is provided, THE Extractor SHALL locate and extract program_name
3. WHEN HTML content is provided, THE Extractor SHALL locate and extract tuition_per_year_usd
4. WHEN HTML content is provided, THE Extractor SHALL locate and extract fall_deadline
5. WHEN HTML content is provided, THE Extractor SHALL locate and extract spring_deadline
6. WHEN HTML content is provided, THE Extractor SHALL locate and extract the complete raw admission requirements text
7. WHEN extraction fails for a field, THE Extractor SHALL log the failure and continue processing remaining fields
8. THE Extractor SHALL return extracted data as a structured dictionary

### Requirement 3: Structured Requirements Parsing with LLM

**User Story:** As a parsing system, I want to convert raw admission requirements text into structured signals using LLM-based parsing, so that the data can be used for ML model training with high accuracy.

#### Acceptance Criteria

1. WHEN raw requirements text is provided, THE Parser SHALL use LLM (OpenAI/Anthropic/Ollama) to extract min_gpa
2. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract gpa_scale
3. WHEN raw requirements text is provided, THE Parser SHALL use LLM to determine gre_required as a boolean
4. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract gre_min_verbal, gre_min_quant, and gre_min_total
5. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract ielts_min
6. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract toefl_min
7. WHEN raw requirements text is provided, THE Parser SHALL use LLM to determine work_experience_required as a boolean
8. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract min_work_experience_years
9. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract tuition_per_year_usd
10. WHEN raw requirements text is provided, THE Parser SHALL use LLM to extract fall_deadline and spring_deadline
11. WHEN OpenAI API fails or is unavailable, THE Parser SHALL automatically fallback to Anthropic API
12. WHEN both OpenAI and Anthropic fail, THE Parser SHALL automatically fallback to Ollama (local LLM)
13. WHEN all LLM providers fail, THE Parser SHALL return an empty structure with null values
14. THE Parser SHALL validate and clean LLM output to ensure values are within valid ranges
15. THE Parser SHALL return structured data as JSON-compatible dictionary

### Requirement 4: Database Storage

**User Story:** As a data persistence system, I want to store both raw and structured admission data in PostgreSQL, so that the data is available for ML pipeline processing.

#### Acceptance Criteria

1. THE Database SHALL maintain a universities table with columns: id, name, state, type, website
2. THE Database SHALL maintain a programs table with columns: id, university_id, program_name, degree_type, tuition_usd, fall_deadline, spring_deadline, raw_requirements_text
3. THE Database SHALL maintain an admission_requirements_structured table with columns: id, program_id, min_gpa, gpa_scale, gre_required, gre_min_verbal, gre_min_quant, gre_min_total, ielts_min, toefl_min, work_experience_required, min_work_experience_years
4. WHEN a university is scraped, THE Database SHALL store the university record in the universities table
5. WHEN a program is scraped, THE Database SHALL store the program record with foreign key to universities table
6. WHEN structured requirements are parsed, THE Database SHALL store them with foreign key to programs table
7. THE Database SHALL use SQLAlchemy ORM for all database operations
8. THE Database SHALL enforce foreign key constraints between tables

### Requirement 5: Seed Data Processing

**User Story:** As a scraper orchestrator, I want to read university URLs from a CSV file, so that I can process multiple universities systematically.

#### Acceptance Criteria

1. WHEN the scraper starts, THE System SHALL read seed data from seed/universities.csv
2. THE System SHALL parse CSV columns: university_name and program_url
3. WHEN CSV parsing fails, THE System SHALL log the error and terminate gracefully
4. THE System SHALL process each university entry sequentially
5. WHEN processing one university fails, THE System SHALL continue processing remaining universities

### Requirement 6: Error Handling and Logging

**User Story:** As a production system, I want comprehensive error handling and logging, so that failures can be diagnosed and the system remains resilient.

#### Acceptance Criteria

1. THE System SHALL use the Python logging module for all logging output
2. THE System SHALL NOT use print statements for any output
3. WHEN a scrape succeeds, THE System SHALL log the success with university name and program name
4. WHEN a fetch fails, THE System SHALL log the failure with URL and error details
5. WHEN Playwright fallback is activated, THE System SHALL log the activation with reason
6. WHEN parsing fails, THE System SHALL log the failure with field name and error details
7. WHEN an exception occurs during processing, THE System SHALL catch it, log it, and continue processing
8. THE System SHALL configure logging level and format in config.py

### Requirement 7: Configuration Management and Security

**User Story:** As a deployment system, I want all configuration values externalized and API keys secured, so that the system can be configured without code changes and credentials are protected.

#### Acceptance Criteria

1. THE System SHALL store database connection string in environment variables (.env file)
2. THE System SHALL store API keys (OpenAI, Anthropic) in environment variables (.env file)
3. THE System SHALL store Playwright settings in config.py
4. THE System SHALL store timeout values in config.py
5. THE System SHALL store content length threshold for Playwright fallback in config.py
6. THE System SHALL store Ollama configuration (base URL, model name) in environment variables
7. THE System SHALL use python-dotenv to load environment variables from .env file
8. THE System SHALL include .env in .gitignore to prevent credential leakage
9. THE System SHALL provide .env.example as a template with placeholder values
10. THE System SHALL NOT contain hardcoded API keys or credentials in any code files
11. WHEN configuration is invalid, THE System SHALL log an error and fail fast at startup

### Requirement 8: Code Quality Standards

**User Story:** As a maintainable codebase, I want consistent code quality standards, so that the system is easy to understand and extend.

#### Acceptance Criteria

1. THE System SHALL use Python type hints for all function parameters and return values
2. THE System SHALL include docstrings for all public functions and classes
3. THE System SHALL keep functions focused on single responsibilities
4. THE System SHALL organize code into modules: fetcher.py, extractor.py, parser.py, models.py, database.py, helpers.py
5. THE System SHALL separate concerns between fetching, extraction, parsing, and database operations

### Requirement 9: MS Computer Science Focus

**User Story:** As a specialized scraper, I want to focus exclusively on MS in Computer Science programs, so that the data collection remains targeted and relevant.

#### Acceptance Criteria

1. THE System SHALL assume all provided URLs point to MS in Computer Science program pages
2. THE System SHALL extract data only for MS in Computer Science programs
3. THE System SHALL NOT implement multi-program or multi-degree support
4. THE System SHALL NOT implement ranking scraping
5. THE System SHALL NOT implement acceptance rate scraping
6. THE System SHALL NOT implement multi-country support beyond USA universities

### Requirement 10: University Metadata Extraction

**User Story:** As a data collection system, I want to extract or store university metadata (city, state, type), so that the database contains complete university information for analysis.

#### Acceptance Criteria

1. THE System SHALL store university city information in the database
2. THE System SHALL store university state information in the database
3. THE System SHALL store university type (public/private) in the database
4. WHEN seed CSV contains city, state, and type columns, THE System SHALL read and store these values
5. WHEN seed CSV does not contain metadata columns, THE System SHALL accept null values for city, state, and type
6. THE Database models SHALL support city, state, and type fields in the University table
7. THE System SHALL log when university metadata is missing or incomplete
