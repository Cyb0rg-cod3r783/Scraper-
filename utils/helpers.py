"""
Helper utilities for the Admission Scraper System.
"""
import logging
import csv
from typing import List, Dict, Any

logger = logging.getLogger(__name__)


def read_seed_csv(csv_path: str) -> List[Dict[str, str]]:
    """
    Read seed data from CSV file.
    
    Args:
        csv_path: Path to CSV file
        
    Returns:
        List of dictionaries containing university_name, program_url, and optionally city, state, type
        
    Raises:
        FileNotFoundError: If CSV file doesn't exist
        ValueError: If CSV format is invalid
    """
    try:
        universities = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            
            # Validate required headers
            if 'university_name' not in reader.fieldnames or 'program_url' not in reader.fieldnames:
                raise ValueError("CSV must contain 'university_name' and 'program_url' columns")
            
            for row in reader:
                if row['university_name'] and row['program_url']:
                    entry = {
                        'university_name': row['university_name'].strip(),
                        'program_url': row['program_url'].strip()
                    }
                    
                    # Add optional metadata fields if present
                    if 'city' in reader.fieldnames and row.get('city'):
                        entry['city'] = row['city'].strip()
                    if 'state' in reader.fieldnames and row.get('state'):
                        entry['state'] = row['state'].strip()
                    if 'type' in reader.fieldnames and row.get('type'):
                        entry['type'] = row['type'].strip()
                    
                    universities.append(entry)
        
        logger.info(f"Read {len(universities)} universities from {csv_path}")
        return universities
    
    except FileNotFoundError:
        logger.error(f"Seed CSV file not found: {csv_path}")
        raise
    except Exception as e:
        logger.error(f"Failed to read seed CSV: {e}")
        raise


def setup_logging(log_level: str, log_format: str) -> None:
    """
    Configure logging for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_format: Format string for log messages
    """
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=log_format,
        handlers=[
            logging.StreamHandler()
        ]
    )
    logger.info(f"Logging configured with level: {log_level}")
