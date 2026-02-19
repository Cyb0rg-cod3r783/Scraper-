"""
Test scraper with a small sample of universities.
"""
import logging
from utils.helpers import setup_logging, read_seed_csv
from scraper.fetcher import Fetcher
from scraper.extractor import Extractor
from scraper.llm_parser import LLMParser
from db.database import Database
import config

# Setup logging
setup_logging(config.LOG_LEVEL, config.LOG_FORMAT)
logger = logging.getLogger(__name__)

# Initialize components
fetcher = Fetcher()
extractor = Extractor()
llm_parser = LLMParser()
database = Database(config.DATABASE_URL)

# Create tables
database.create_tables()

# Read seed data and take only first 3 universities
universities = read_seed_csv(config.SEED_CSV_PATH)[:3]

print(f"\nTesting with {len(universities)} universities:\n")

for entry in universities:
    university_name = entry['university_name']
    program_url = entry['program_url']
    
    print(f"{'='*80}")
    print(f"Processing: {university_name}")
    print(f"URL: {program_url}")
    print(f"City: {entry.get('city', 'N/A')}, State: {entry.get('state', 'N/A')}, Type: {entry.get('type', 'N/A')}")
    print(f"{'='*80}\n")
    
    try:
        # Fetch HTML
        print("Fetching HTML...")
        html = fetcher.fetch(program_url)
        if not html:
            print(f"❌ Failed to fetch HTML\n")
            continue
        print(f"✓ Fetched {len(html)} characters\n")
        
        # Extract data
        print("Extracting data...")
        extracted_data = extractor.extract(html, university_name, program_url)
        print(f"✓ Program: {extracted_data.get('program_name', 'N/A')}")
        print(f"✓ Raw requirements: {len(extracted_data.get('raw_requirements_text', ''))} chars\n")
        
        # Parse with LLM
        print("Parsing with LLM...")
        raw_requirements = extracted_data.get('raw_requirements_text', '')
        structured_requirements = llm_parser.parse(raw_requirements, university_name, html)
        
        print(f"✓ GPA: {structured_requirements.get('min_gpa')} / {structured_requirements.get('gpa_scale')}")
        print(f"✓ GRE Required: {structured_requirements.get('gre_required')}")
        print(f"✓ GRE Verbal: {structured_requirements.get('gre_min_verbal')}")
        print(f"✓ GRE Quant: {structured_requirements.get('gre_min_quant')}")
        print(f"✓ GRE Total: {structured_requirements.get('gre_min_total')}")
        print(f"✓ TOEFL: {structured_requirements.get('toefl_min')}")
        print(f"✓ IELTS: {structured_requirements.get('ielts_min')}")
        print(f"✓ Tuition: ${structured_requirements.get('tuition_per_year_usd')}")
        print(f"✓ Fall Deadline: {structured_requirements.get('fall_deadline')}")
        
        # Save to database
        print("\nSaving to database...")
        session = database.get_session()
        try:
            university = database.save_university(
                session, 
                university_name, 
                program_url,
                city=entry.get('city'),
                state=entry.get('state'),
                university_type=entry.get('type')
            )
            
            # Merge tuition and deadlines from LLM
            if structured_requirements.get('tuition_per_year_usd'):
                extracted_data['tuition_per_year_usd'] = structured_requirements['tuition_per_year_usd']
            if structured_requirements.get('fall_deadline'):
                extracted_data['fall_deadline'] = structured_requirements['fall_deadline']
            if structured_requirements.get('spring_deadline'):
                extracted_data['spring_deadline'] = structured_requirements['spring_deadline']
            
            program = database.save_program(session, university.id, extracted_data)
            database.save_structured_requirements(session, program.id, structured_requirements)
            
            session.commit()
            print(f"✓ Successfully saved to database\n")
        except Exception as e:
            session.rollback()
            print(f"❌ Database error: {e}\n")
        finally:
            session.close()
            
    except Exception as e:
        print(f"❌ Error processing {university_name}: {e}\n")
        continue

print("\n" + "="*80)
print("Test completed!")
print("="*80)
