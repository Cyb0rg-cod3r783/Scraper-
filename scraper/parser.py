"""
Parser module for converting raw requirements text to structured data.
"""
import logging
import re
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class Parser:
    """Parse raw admission requirements into structured signals."""
    
    def parse(self, raw_text: str) -> Dict[str, Any]:
        """
        Parse raw requirements text into structured data.
        
        Args:
            raw_text: Raw admission requirements text
            
        Returns:
            Dictionary containing structured admission signals
        """
        if not raw_text:
            logger.warning("Empty raw text provided for parsing")
            return self._empty_structure()
        
        structured = {
            'min_gpa': self._extract_gpa(raw_text),
            'gpa_scale': self._extract_gpa_scale(raw_text),
            'gre_required': self._extract_gre_required(raw_text),
            'gre_min_verbal': self._extract_gre_score(raw_text, 'verbal'),
            'gre_min_quant': self._extract_gre_score(raw_text, 'quantitative'),
            'gre_min_total': self._extract_gre_score(raw_text, 'total'),
            'ielts_min': self._extract_ielts(raw_text),
            'toefl_min': self._extract_toefl(raw_text),
            'work_experience_required': self._extract_work_experience_required(raw_text),
            'min_work_experience_years': self._extract_work_experience_years(raw_text)
        }
        
        logger.info("Parsed structured requirements")
        return structured
    
    def _empty_structure(self) -> Dict[str, Any]:
        """Return empty structured data."""
        return {
            'min_gpa': None,
            'gpa_scale': None,
            'gre_required': None,
            'gre_min_verbal': None,
            'gre_min_quant': None,
            'gre_min_total': None,
            'ielts_min': None,
            'toefl_min': None,
            'work_experience_required': None,
            'min_work_experience_years': None
        }
    
    def _extract_gpa(self, text: str) -> Optional[float]:
        """Extract minimum GPA."""
        try:
            patterns = [
                r'gpa.*?(\d\.\d{1,2})',
                r'grade point average.*?(\d\.\d{1,2})',
                r'minimum.*?(\d\.\d{1,2}).*?gpa',
                r'(\d\.\d{1,2}).*?gpa'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    gpa = float(match.group(1))
                    if 0.0 <= gpa <= 4.0:
                        logger.info(f"Extracted GPA: {gpa}")
                        return gpa
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract GPA: {e}")
            return None
    
    def _extract_gpa_scale(self, text: str) -> Optional[float]:
        """Extract GPA scale."""
        try:
            patterns = [
                r'(\d\.\d).*?scale',
                r'out of (\d\.\d)',
                r'on a (\d\.\d) scale'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    scale = float(match.group(1))
                    if scale in [4.0, 5.0, 10.0]:
                        logger.info(f"Extracted GPA scale: {scale}")
                        return scale
            
            # Default to 4.0 if GPA found but no scale
            if self._extract_gpa(text):
                return 4.0
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract GPA scale: {e}")
            return None
    
    def _extract_gre_required(self, text: str) -> Optional[bool]:
        """Determine if GRE is required."""
        try:
            text_lower = text.lower()
            
            # Check for explicit requirements
            if 'gre required' in text_lower or 'gre is required' in text_lower:
                return True
            
            if 'gre optional' in text_lower or 'gre not required' in text_lower:
                return False
            
            # If GRE scores are mentioned, assume required
            if 'gre' in text_lower and any(word in text_lower for word in ['score', 'minimum', 'requirement']):
                return True
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract GRE required: {e}")
            return None
    
    def _extract_gre_score(self, text: str, score_type: str) -> Optional[int]:
        """Extract GRE score (verbal, quantitative, or total)."""
        try:
            if score_type == 'verbal':
                patterns = [r'verbal.*?(\d{3})', r'gre.*?verbal.*?(\d{3})']
            elif score_type == 'quantitative':
                patterns = [r'quantitative.*?(\d{3})', r'quant.*?(\d{3})', r'gre.*?quant.*?(\d{3})']
            else:  # total
                patterns = [r'gre.*?total.*?(\d{3})', r'gre.*?score.*?(\d{3})']
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    score = int(match.group(1))
                    if 130 <= score <= 170 or 260 <= score <= 340:
                        logger.info(f"Extracted GRE {score_type}: {score}")
                        return score
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract GRE {score_type}: {e}")
            return None
    
    def _extract_ielts(self, text: str) -> Optional[float]:
        """Extract minimum IELTS score."""
        try:
            patterns = [
                r'ielts.*?(\d\.\d)',
                r'ielts.*?(\d)',
                r'minimum.*?ielts.*?(\d\.\d)'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    score = float(match.group(1))
                    if 0.0 <= score <= 9.0:
                        logger.info(f"Extracted IELTS: {score}")
                        return score
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract IELTS: {e}")
            return None
    
    def _extract_toefl(self, text: str) -> Optional[int]:
        """Extract minimum TOEFL score."""
        try:
            patterns = [
                r'toefl.*?(\d{2,3})',
                r'minimum.*?toefl.*?(\d{2,3})',
                r'toefl.*?score.*?(\d{2,3})'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    score = int(match.group(1))
                    if 0 <= score <= 120:
                        logger.info(f"Extracted TOEFL: {score}")
                        return score
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract TOEFL: {e}")
            return None
    
    def _extract_work_experience_required(self, text: str) -> Optional[bool]:
        """Determine if work experience is required."""
        try:
            text_lower = text.lower()
            
            if 'work experience required' in text_lower or 'professional experience required' in text_lower:
                return True
            
            if 'work experience optional' in text_lower or 'no work experience' in text_lower:
                return False
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract work experience required: {e}")
            return None
    
    def _extract_work_experience_years(self, text: str) -> Optional[int]:
        """Extract minimum work experience years."""
        try:
            patterns = [
                r'(\d+)\s*years?\s*(?:of\s*)?(?:work|professional)\s*experience',
                r'(?:work|professional)\s*experience.*?(\d+)\s*years?'
            ]
            
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    years = int(match.group(1))
                    if 0 <= years <= 10:
                        logger.info(f"Extracted work experience years: {years}")
                        return years
            
            return None
        except Exception as e:
            logger.warning(f"Failed to extract work experience years: {e}")
            return None
    
    def parse_with_llm_fallback(self, raw_text: str) -> Dict[str, Any]:
        """
        Placeholder for LLM-based parsing fallback.
        
        This function can be implemented to use an LLM API
        when regex-based parsing fails to extract structured data.
        
        Args:
            raw_text: Raw admission requirements text
            
        Returns:
            Dictionary containing structured admission signals
        """
        logger.info("LLM fallback parsing not implemented yet")
        return self.parse(raw_text)
