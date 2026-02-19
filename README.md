# Admission Scraper System

Production-ready MVP for scraping MS in Computer Science admission requirements from US universities.

## Architecture

```
admission_scraper/
│
├── main.py                 # Main orchestrator
├── config.py               # Configuration settings
├── requirements.txt        # Python dependencies
│
├── seed/
│   └── universities.csv    # Input data (50 universities)
│
├── scraper/
│   ├── fetcher.py         # Hybrid HTML fetching (requests + Playwright)
│   ├── extractor.py       # Data extraction from HTML
│   └── parser.py          # Raw text to structured data parsing
│
├── db/
│   ├── models.py          # SQLAlchemy ORM models
│   └── database.py        # Database operations
│
└── utils/
    └── helpers.py         # Utility functions
```

## Features

- **Hybrid Fetching**: Tries requests first, falls back to Playwright for JS-rendered pages
- **Structured Data Extraction**: Extracts GPA, GRE, TOEFL, IELTS, work experience requirements
- **PostgreSQL Storage**: Stores both raw and structured admission data
- **Production-Ready**: Comprehensive logging, error handling, modular design

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Playwright Browsers

```bash
playwright install chromium
```

### 3. Configure Database

Update `config.py` with your PostgreSQL connection string:

```python
DATABASE_URL = "postgresql://user:password@localhost:5432/admission_database"
```

### 4. Prepare Seed Data

Ensure `seed/universities.csv` contains:
- `university_name`: Name of the university
- `program_url`: URL to the MS CS program page

## Usage

Run the scraper:

```bash
python main.py
```

The scraper will:
1. Read universities from `seed/universities.csv`
2. Fetch HTML for each program page
3. Extract admission requirements
4. Parse structured data (GPA, GRE, TOEFL, etc.)
5. Store in PostgreSQL database

## Database Schema

### universities
- id, name, state, type, website

### programs
- id, university_id, program_name, degree_type, tuition_usd, fall_deadline, spring_deadline, raw_requirements_text

### admission_requirements_structured
- id, program_id, min_gpa, gpa_scale, gre_required, gre_min_verbal, gre_min_quant, gre_min_total, ielts_min, toefl_min, work_experience_required, min_work_experience_years

## Configuration

Edit `config.py` to customize:
- Database connection
- Request timeout
- Playwright settings
- Content length threshold for fallback
- Logging level

## Logging

All operations are logged using Python's logging module. Check console output for:
- Successful scrapes
- Failed fetch attempts
- Fallback activations
- Parsing failures

## Error Handling

The scraper continues processing even if individual universities fail. Check logs for detailed error information.

## Extending the Parser

To add LLM-based fallback parsing, implement the `parse_with_llm_fallback` method in `scraper/parser.py`.

## Known Limitations

### Data Extraction
- **Tuition**: May not be extracted if not explicitly mentioned on the program page or in a different format
- **Deadlines**: Date parsing is simplified; complex date formats may not be extracted
- **Structured Requirements**: Regex-based parsing depends on specific text patterns; unusual formats may not be captured

### Performance
- **Sequential Processing**: Universities are processed one at a time (not parallel)
- **Estimated Time**: ~4-5 minutes for 50 universities
- **Playwright Overhead**: Fallback adds 10-15 seconds per page

### Scope
- **MS CS Only**: Designed specifically for Master's in Computer Science programs
- **US Universities**: Optimized for US university website structures
- **No Change Detection**: Does not track changes over time
- **No Ranking Data**: Does not scrape university rankings or acceptance rates

### Reliability
- **Website Changes**: Scraper may break if university websites change structure
- **Rate Limiting**: No built-in rate limiting; may be blocked by aggressive scraping
- **Network Errors**: Transient network issues may cause failures

## Recommendations for Production

1. **Add Rate Limiting**: Implement delays between requests to avoid being blocked
2. **Add Retry Logic**: Retry failed requests with exponential backoff
3. **Monitor Extraction Success**: Track which fields are successfully extracted
4. **Regular Updates**: Review and update extraction patterns as websites change
5. **Parallel Processing**: Consider async/parallel processing for better performance
6. **Caching**: Cache fetched HTML to avoid re-fetching during development/testing
