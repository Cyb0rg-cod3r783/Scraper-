# Implementation Plan: Admission Scraper System

## Overview

This implementation plan breaks down the admission scraper system into incremental coding tasks. Each task builds on previous work, starting with core infrastructure, then implementing the scraping pipeline (fetch → extract → parse), adding database persistence, and finally integrating everything with comprehensive error handling and logging.

## Tasks

- [x] 1. Set up project infrastructure and configuration
  - [x] 1.1 Create config.py with database connection string, Playwright settings, timeout values, and content length threshold (Requirement 7)
  - [x] 1.2 Create utils/helpers.py with logging setup function (Requirement 6)
  - [x] 1.3 Create utils/helpers.py with CSV reading function (Requirement 5)
  - [x] 1.4 Create package __init__.py files for db/, scraper/, and utils/ modules (Requirement 8)
  - [x] 1.5 Create requirements.txt with all dependencies (requests, beautifulsoup4, playwright, sqlalchemy, psycopg2-binary)

- [x] 2. Implement database layer
  - [x] 2.1 Create db/models.py with University model (Requirement 4.1)
  - [x] 2.2 Create db/models.py with Program model and foreign key to University (Requirement 4.2, 4.5)
  - [x] 2.3 Create db/models.py with AdmissionRequirementsStructured model and foreign key to Program (Requirement 4.3, 4.6)
  - [x] 2.4 Create db/database.py with Database class and create_tables method (Requirement 4.7)
  - [x] 2.5 Implement save_university method in Database class (Requirement 4.4)
  - [x] 2.6 Implement save_program method in Database class (Requirement 4.5)
  - [x] 2.7 Implement save_structured_requirements method in Database class (Requirement 4.6)
  - [x] 2.8 Add error handling and logging to all database operations (Requirement 6)

- [x] 3. Implement HTML fetcher with hybrid approach
  - [x] 3.1 Create scraper/fetcher.py with Fetcher class (Requirement 1)
  - [x] 3.2 Implement _fetch_with_requests method using requests library (Requirement 1.1)
  - [x] 3.3 Implement _fetch_with_playwright method with headless browser (Requirement 1.4, 1.5)
  - [x] 3.4 Implement _is_content_valid method to check content length threshold (Requirement 1.2)
  - [x] 3.5 Implement _is_content_valid method to check for key sections (Requirement 1.3)
  - [x] 3.6 Implement fetch method with requests-first, Playwright-fallback logic (Requirement 1)
  - [x] 3.7 Add logging for fetch attempts, successes, failures, and fallback activations (Requirement 1.6, 1.7, 6.4, 6.5)

- [x] 4. Implement data extractor
  - [x] 4.1 Create scraper/extractor.py with Extractor class (Requirement 2)
  - [x] 4.2 Implement _extract_program_name method (Requirement 2.2)
  - [x] 4.3 Implement _extract_tuition method (Requirement 2.3)
  - [x] 4.4 Implement _extract_deadline method for fall and spring deadlines (Requirement 2.4, 2.5)
  - [x] 4.5 Implement _extract_raw_requirements method to extract complete requirements text (Requirement 2.6)
  - [x] 4.6 Implement extract method that calls all extraction methods and returns structured dictionary (Requirement 2.8)
  - [x] 4.7 Add error handling and logging for extraction failures (Requirement 2.7, 6.6)

- [x] 5. Implement requirements parser
  - [x] 5.1 Create scraper/parser.py with Parser class (Requirement 3)
  - [x] 5.2 Implement _extract_gpa method using regex patterns (Requirement 3.1)
  - [x] 5.3 Implement _extract_gpa_scale method using regex patterns (Requirement 3.2)
  - [x] 5.4 Implement _extract_gre_required method to determine boolean (Requirement 3.3)
  - [x] 5.5 Implement _extract_gre_score method for verbal, quant, and total scores (Requirement 3.4)
  - [x] 5.6 Implement _extract_ielts method using regex patterns (Requirement 3.5)
  - [x] 5.7 Implement _extract_toefl method using regex patterns (Requirement 3.6)
  - [x] 5.8 Implement _extract_work_experience_required method (Requirement 3.7)
  - [x] 5.9 Implement _extract_work_experience_years method using regex patterns (Requirement 3.8)
  - [x] 5.10 Implement parse method that calls all parsing methods and returns JSON-compatible dictionary (Requirement 3.10)
  - [x] 5.11 Add placeholder parse_with_llm_fallback method for future LLM integration (Requirement 3.9)

- [x] 6. Implement main orchestrator
  - [x] 6.1 Create main.py with AdmissionScraper class (Requirement 5, 6, 8)
  - [x] 6.2 Implement __init__ method to initialize Fetcher, Extractor, Parser, and Database (Requirement 8.5)
  - [x] 6.3 Implement run method to read seed CSV and process universities (Requirement 5.1, 5.2, 5.4)
  - [x] 6.4 Implement _process_university method with fetch → extract → parse → save pipeline (Requirement 5.4)
  - [x] 6.5 Add error handling to continue processing on individual university failures (Requirement 5.5, 6.7)
  - [x] 6.6 Add logging for successful scrapes and failures (Requirement 6.3, 6.4)
  - [x] 6.7 Implement main function as entry point with logging setup (Requirement 6.8)
  - [x] 6.8 Add graceful termination on CSV parsing failure (Requirement 5.3)

- [x] 7. Create documentation and supporting files
  - [x] 7.1 Create README.md with setup instructions, architecture overview, and usage guide
  - [x] 7.2 Create .gitignore file for Python project
  - [x] 7.3 Verify all modules use type hints (Requirement 8.1)
  - [x] 7.4 Verify all functions have docstrings (Requirement 8.2)
  - [x] 7.5 Verify no print statements exist, only logging (Requirement 6.2)

- [x] 8. Testing and validation
  - [x] 8.1 Test database connection and table creation
  - [x] 8.2 Test CSV reading with seed/universities.csv
  - [x] 8.3 Test fetcher with a sample university URL (both requests and Playwright paths)
  - [x] 8.4 Test extractor with sample HTML content
  - [x] 8.5 Test parser with sample raw requirements text
  - [x] 8.6 Run end-to-end test with 2-3 universities from seed data
  - [x] 8.7 Verify data is correctly stored in PostgreSQL
  - [x] 8.8 Test error handling by providing invalid URLs
  - [x] 8.9 Review logs for proper error reporting and fallback activations

- [x] 9. Production readiness checks
  - [x] 9.1 Verify all configuration values are in config.py (Requirement 7.5)
  - [x] 9.2 Verify logging configuration is correct (Requirement 6.8)
  - [x] 9.3 Test with full seed data (50 universities)
  - [x] 9.4 Monitor and optimize performance if needed
  - [x] 9.5 Document any known limitations or edge cases in README.md

- [ ] 10. Implement LLM-based parsing system
  - [x] 10.1 Create scraper/llm_parser.py with LLMParser class (Requirement 3)
  - [x] 10.2 Implement OpenAI API integration with GPT-4o-mini (Requirement 3.1-3.10)
  - [x] 10.3 Implement Anthropic API integration with Claude (Requirement 3.11)
  - [x] 10.4 Implement Ollama local LLM integration (Requirement 3.12)
  - [x] 10.5 Implement automatic fallback logic: OpenAI → Anthropic → Ollama (Requirement 3.11-3.13)
  - [x] 10.6 Implement validation and cleaning of LLM output (Requirement 3.14)
  - [x] 10.7 Update main.py to use LLMParser instead of regex Parser
  - [x] 10.8 Test LLM parsing with sample universities
  - [x] 10.9 Verify extraction rates and data quality

- [ ] 11. Secure API keys with environment variables
  - [x] 11.1 Create .env file for API keys and sensitive configuration (Requirement 7.1, 7.2)
  - [x] 11.2 Update config.py to load from environment variables using python-dotenv (Requirement 7.7)
  - [x] 11.3 Create .env.example as template with placeholder values (Requirement 7.9)
  - [x] 11.4 Update .gitignore to exclude .env files (Requirement 7.8)
  - [x] 11.5 Remove any hardcoded API keys from code (Requirement 7.10)
  - [x] 11.6 Add Ollama configuration to .env (Requirement 7.6)
  - [x] 11.7 Test configuration loading and validation

- [ ] 12. Add university metadata support
  - [x] 12.1 Update seed/universities.csv to include city, state, and type columns (Requirement 10.4)
  - [x] 12.2 Verify db/models.py University model has city field (Requirement 10.1, 10.6)
  - [x] 12.3 Update CSV reading logic to parse city, state, and type columns (Requirement 10.4)
  - [x] 12.4 Update database save logic to store city, state, and type (Requirement 10.1-10.3)
  - [x] 12.5 Add logging for missing university metadata (Requirement 10.7)
  - [ ] 12.6 Test with updated seed CSV

- [ ] 13. Improve GRE score extraction
  - [ ] 13.1 Review LLM prompt in llm_parser.py for GRE extraction clarity (Requirement 3.4)
  - [ ] 13.2 Review validation logic in _validate_int for GRE scores (Requirement 3.14)
  - [ ] 13.3 Test GRE extraction with sample universities that have GRE requirements
  - [ ] 13.4 Verify GRE verbal and quant scores are being extracted correctly
  - [ ] 13.5 Add additional logging for GRE extraction debugging
