"""
Data extraction module for admission requirements.
"""
import logging
import re
from typing import Dict, Any, Optional
from bs4 import BeautifulSoup
from datetime import datetime

logger = logging.getLogger(__name__)


class Extractor:
    """Extract admission data fields from HTML content."""
    
    def extract(self, html: str, university_name: str, url: str) -> Dict[str, Any]:
        """
        Extract admission data from HTML.
        
        Args:
            html: HTML content
            university_name: Name of the university
            url: Source URL
            
        Returns:
            Dictionary containing extracted data
        """
        soup = BeautifulSoup(html, 'html.parser')
        
        data = {
            'university_name': university_name,
            'program_name': self._extract_program_name(soup, university_name),
            'tuition_per_year_usd': self._extract_tuition(soup),
            'fall_deadline': self._extract_deadline(soup, 'fall'),
            'spring_deadline': self._extract_deadline(soup, 'spring'),
            'raw_requirements_text': self._extract_raw_requirements(soup)
        }
        
        logger.info(f"Extracted data for {university_name}")
        return data
    
    def _extract_program_name(self, soup: BeautifulSoup, university_name: str) -> str:
        """Extract program name."""
        try:
            # Look for common patterns
            title = soup.find('title')
            if title:
                title_text = title.get_text()
                if 'master' in title_text.lower() or 'ms' in title_text.lower():
                    return title_text.strip()
            
            # Look for h1 or h2 headers
            for tag in soup.find_all(['h1', 'h2']):
                text = tag.get_text().lower()
                if 'master' in text or 'ms' in text or 'computer science' in text:
                    return tag.get_text().strip()
            
            # Default
            return f"MS in Computer Science - {university_name}"
        except Exception as e:
            logger.warning(f"Failed to extract program name: {e}")
            return f"MS in Computer Science - {university_name}"
    
    def _extract_tuition(self, soup: BeautifulSoup) -> Optional[float]:
        """Extract tuition per year in USD."""
        try:
            text = soup.get_text()
            
            # Pattern: $XX,XXX or $XX XXX
            patterns = [
                r'\$\s*(\d{1,3}(?:,\d{3})+)',
                r'\$\s*(\d{4,6})',
                r'tuition.*?\$\s*(\d{1,3}(?:,\d{3})+)',
                r'cost.*?\$\s*(\d{1,3}(?:,\d{3})+)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    tuition_str = match.group(1).replace(',', '')
                    tuition = float(tuition_str)
                    if 10000 <= tuition <= 100000:  # Sanity check
                        logger.info(f"Extracted tuition: ${tuition}")
                        return tuition
            
            logger.warning("Could not extract tuition")
            return None
        except Exception as e:
            logger.warning(f"Failed to extract tuition: {e}")
            return None
    
    def _extract_deadline(self, soup: BeautifulSoup, semester: str) -> Optional[datetime]:
        """Extract application deadline."""
        try:
            text = soup.get_text()
            
            # Look for semester-specific deadline
            semester_pattern = rf'{semester}.*?deadline.*?(\w+\s+\d{{1,2}})'
            match = re.search(semester_pattern, text, re.IGNORECASE)
            
            if match:
                date_str = match.group(1)
                # Try to parse date (simplified)
                logger.info(f"Found {semester} deadline: {date_str}")
                return None  # Return None for now, can add date parsing
            
            logger.warning(f"Could not extract {semester} deadline")
            return None
        except Exception as e:
            logger.warning(f"Failed to extract {semester} deadline: {e}")
            return None
    
    def _extract_raw_requirements(self, soup: BeautifulSoup) -> str:
        """Extract complete raw admission requirements text."""
        try:
            requirements_text = []
            
            # Find sections containing admission/requirements keywords
            keywords = ['admission', 'requirement', 'eligibility', 'prerequisite', 
                       'application', 'apply', 'deadline', 'tuition', 'fee', 'cost',
                       'gpa', 'gre', 'toefl', 'ielts']
            
            # Get main content area (avoid navigation, footer, header)
            main_content = soup.find('main') or soup.find('article') or soup.find('div', class_=lambda x: x and 'content' in x.lower()) or soup
            
            for tag in main_content.find_all(['div', 'section', 'article', 'p', 'li', 'td']):
                text = tag.get_text(separator=' ', strip=True)
                if any(keyword in text.lower() for keyword in keywords):
                    if len(text) > 30:  # Avoid very short snippets
                        requirements_text.append(text)
            
            # Combine and deduplicate
            combined = ' '.join(requirements_text)
            
            # Remove excessive whitespace
            combined = ' '.join(combined.split())
            
            if combined:
                logger.info(f"Extracted raw requirements ({len(combined)} chars)")
                return combined[:15000]  # Increased limit to 15k chars for LLM
            
            logger.warning("Could not extract raw requirements")
            return ""
        except Exception as e:
            logger.error(f"Failed to extract raw requirements: {e}")
            return ""
