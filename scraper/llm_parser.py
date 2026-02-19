"""
LLM-based parser for extracting structured admission requirements.
Supports OpenAI, Anthropic, and Ollama (local) with automatic fallback.
"""
import logging
import json
from typing import Dict, Any, Optional
from openai import OpenAI
from anthropic import Anthropic
import requests
import config

logger = logging.getLogger(__name__)


class LLMParser:
    """Parse admission requirements using LLM with OpenAI/Anthropic/Ollama fallback."""
    
    def __init__(self):
        """Initialize LLM parser with OpenAI, Anthropic, and Ollama clients."""
        self.openai_client = None
        self.anthropic_client = None
        self.ollama_available = False
        self.active_provider = None
        
        # Try OpenAI
        if config.OPENAI_API_KEY:
            try:
                self.openai_client = OpenAI(api_key=config.OPENAI_API_KEY)
                self.active_provider = "openai"
                logger.info("OpenAI client initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")
        
        # Try Anthropic
        if config.ANTHROPIC_API_KEY:
            try:
                self.anthropic_client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
                if not self.active_provider:
                    self.active_provider = "anthropic"
                logger.info("Anthropic client initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Anthropic client: {e}")
        
        # Try Ollama (local)
        if config.OLLAMA_ENABLED:
            try:
                response = requests.get(f"{config.OLLAMA_BASE_URL}/api/tags", timeout=2)
                if response.status_code == 200:
                    models = response.json().get('models', [])
                    model_names = [m['name'] for m in models]
                    if config.OLLAMA_MODEL in model_names or any(config.OLLAMA_MODEL in m for m in model_names):
                        self.ollama_available = True
                        if not self.active_provider:
                            self.active_provider = "ollama"
                        logger.info(f"Ollama available with model: {config.OLLAMA_MODEL}")
                    else:
                        logger.warning(f"Ollama model '{config.OLLAMA_MODEL}' not found. Available: {model_names}")
            except Exception as e:
                logger.warning(f"Ollama not available: {e}")
        
        if not self.active_provider:
            raise ValueError("No LLM providers available. Install Ollama or provide API keys in .env")
        
        logger.info(f"Using {self.active_provider.upper()} as primary LLM provider")
    
    def parse(self, raw_text: str, university_name: str, html: Optional[str] = None) -> Dict[str, Any]:
        """
        Parse raw requirements text using LLM with automatic fallback.
        
        Args:
            raw_text: Raw admission requirements text
            university_name: Name of the university
            html: Optional HTML content for additional context
            
        Returns:
            Dictionary containing structured admission signals
        """
        if not raw_text or len(raw_text.strip()) < 50:
            logger.warning(f"Insufficient text for LLM parsing: {len(raw_text)} chars")
            return self._empty_structure()
        
        # Try providers in order: OpenAI -> Anthropic -> Ollama
        providers = []
        if self.openai_client:
            providers.append("openai")
        if self.anthropic_client:
            providers.append("anthropic")
        if self.ollama_available:
            providers.append("ollama")
        
        for provider in providers:
            try:
                logger.info(f"Using {provider.upper()} to parse requirements for {university_name}")
                
                if provider == "openai":
                    result = self._parse_with_openai(raw_text, university_name)
                elif provider == "anthropic":
                    result = self._parse_with_anthropic(raw_text, university_name)
                else:  # ollama
                    result = self._parse_with_ollama(raw_text, university_name)
                
                # Validate and clean result
                cleaned_result = self._validate_and_clean(result)
                
                logger.info(f"{provider.upper()} parsing successful for {university_name}")
                logger.info(f"Extracted: GPA={cleaned_result.get('min_gpa')}, "
                           f"GRE={cleaned_result.get('gre_required')}, "
                           f"TOEFL={cleaned_result.get('toefl_min')}, "
                           f"IELTS={cleaned_result.get('ielts_min')}")
                
                return cleaned_result
                
            except Exception as e:
                logger.error(f"{provider.upper()} parsing failed for {university_name}: {e}")
                if provider == providers[-1]:  # Last provider
                    logger.error("All LLM providers failed, returning empty structure")
                    return self._empty_structure()
                else:
                    logger.info(f"Trying fallback provider...")
                    continue
        
        return self._empty_structure()
    
    def _parse_with_openai(self, raw_text: str, university_name: str) -> Dict[str, Any]:
        """Parse using OpenAI API."""
        prompt = self._create_prompt(raw_text, university_name)
        
        response = self.openai_client.chat.completions.create(
            model=config.OPENAI_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at extracting structured admission requirements data from university websites. Always return valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=config.OPENAI_TEMPERATURE,
            response_format={"type": "json_object"}
        )
        
        return json.loads(response.choices[0].message.content)
    
    def _parse_with_anthropic(self, raw_text: str, university_name: str) -> Dict[str, Any]:
        """Parse using Anthropic API."""
        prompt = self._create_prompt(raw_text, university_name)
        
        response = self.anthropic_client.messages.create(
            model=config.ANTHROPIC_MODEL,
            max_tokens=1024,
            temperature=0,
            system="You are an expert at extracting structured admission requirements data from university websites. Always return valid JSON.",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )
        
        # Extract JSON from response
        content = response.content[0].text
        
        # Try to parse JSON directly
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # If response contains markdown code blocks, extract JSON
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                raise
    
    def _parse_with_ollama(self, raw_text: str, university_name: str) -> Dict[str, Any]:
        """Parse using Ollama (local LLM)."""
        prompt = self._create_prompt(raw_text, university_name)
        
        response = requests.post(
            f"{config.OLLAMA_BASE_URL}/api/generate",
            json={
                "model": config.OLLAMA_MODEL,
                "prompt": f"You are an expert at extracting structured admission requirements data. Always return valid JSON.\n\n{prompt}",
                "stream": False,
                "format": "json"
            },
            timeout=120  # Increased timeout for larger models like llama3.1
        )
        
        if response.status_code != 200:
            raise Exception(f"Ollama API error: {response.status_code} - {response.text}")
        
        result = response.json()
        content = result.get('response', '')
        
        # Try to parse JSON
        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # If response contains markdown code blocks, extract JSON
            if "```json" in content:
                json_str = content.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in content:
                json_str = content.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            else:
                raise
    
    def _create_prompt(self, raw_text: str, university_name: str) -> str:
        """Create prompt for LLM."""
        # Limit text to avoid token limits (keep first 6000 chars)
        limited_text = raw_text[:6000]
        
        prompt = f"""
Extract admission requirements for the MS in Computer Science program at {university_name}.

Analyze this text and extract the following information. Return ONLY valid JSON with these exact fields:

{{
  "min_gpa": <float or null>,
  "gpa_scale": <float or null>,
  "gre_required": <true/false/null>,
  "gre_min_verbal": <integer or null>,
  "gre_min_quant": <integer or null>,
  "gre_min_total": <integer or null>,
  "toefl_min": <integer or null>,
  "ielts_min": <float or null>,
  "work_experience_required": <true/false/null>,
  "min_work_experience_years": <integer or null>,
  "tuition_per_year_usd": <float or null>,
  "fall_deadline": <"YYYY-MM-DD" or null>,
  "spring_deadline": <"YYYY-MM-DD" or null>
}}

IMPORTANT RULES:
1. Use null if information is not found or unclear
2. For GPA: Extract minimum required GPA (e.g., 3.0, 3.5)
3. For gpa_scale: Usually 4.0 in US universities
4. For gre_required: true if GRE is required/recommended, false if explicitly waived, null if not mentioned
5. For GRE scores: 
   - Look for phrases like "GRE verbal 150", "quantitative 160", "combined score 310"
   - Verbal and Quantitative scores range from 130-170 (extract as integers)
   - Total/Combined score ranges from 260-340 (extract as integer)
   - If only total score is mentioned, extract it to gre_min_total
   - If verbal and quant are mentioned separately, extract both
   - Common patterns: "GRE V+Q of 310", "verbal 155, quantitative 165", "minimum 300 combined"
6. For TOEFL: Minimum score (0-120)
7. For IELTS: Minimum score (0.0-9.0)
8. For tuition: Annual tuition in USD (extract numbers like $50,000 or 50000)
9. For deadlines: Convert to YYYY-MM-DD format (e.g., "December 15" → "2024-12-15", use current year if not specified)
10. For work experience: true if required, false if not required, null if not mentioned

TEXT TO ANALYZE:
{limited_text}

Return ONLY the JSON object, no additional text or explanation.
"""
        return prompt
    
    def _validate_and_clean(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and clean LLM output."""
        cleaned = {}
        
        # GPA
        cleaned['min_gpa'] = self._validate_float(result.get('min_gpa'), 0.0, 4.0)
        cleaned['gpa_scale'] = self._validate_float(result.get('gpa_scale'), 0.0, 10.0)
        
        # GRE - with detailed logging
        cleaned['gre_required'] = self._validate_bool(result.get('gre_required'))
        
        # Log raw GRE values before validation
        raw_verbal = result.get('gre_min_verbal')
        raw_quant = result.get('gre_min_quant')
        raw_total = result.get('gre_min_total')
        
        if raw_verbal is not None or raw_quant is not None or raw_total is not None:
            logger.debug(f"Raw GRE values from LLM: verbal={raw_verbal}, quant={raw_quant}, total={raw_total}")
        
        cleaned['gre_min_verbal'] = self._validate_int(raw_verbal, 130, 170)
        cleaned['gre_min_quant'] = self._validate_int(raw_quant, 130, 170)
        cleaned['gre_min_total'] = self._validate_int(raw_total, 260, 340)
        
        # Log if GRE values were rejected during validation
        if raw_verbal is not None and cleaned['gre_min_verbal'] is None:
            logger.warning(f"GRE verbal score {raw_verbal} rejected (valid range: 130-170)")
        if raw_quant is not None and cleaned['gre_min_quant'] is None:
            logger.warning(f"GRE quant score {raw_quant} rejected (valid range: 130-170)")
        if raw_total is not None and cleaned['gre_min_total'] is None:
            logger.warning(f"GRE total score {raw_total} rejected (valid range: 260-340)")
        
        # English tests
        cleaned['toefl_min'] = self._validate_int(result.get('toefl_min'), 0, 120)
        cleaned['ielts_min'] = self._validate_float(result.get('ielts_min'), 0.0, 9.0)
        
        # Work experience
        cleaned['work_experience_required'] = self._validate_bool(result.get('work_experience_required'))
        cleaned['min_work_experience_years'] = self._validate_int(result.get('min_work_experience_years'), 0, 20)
        
        # Tuition
        cleaned['tuition_per_year_usd'] = self._validate_float(result.get('tuition_per_year_usd'), 1000, 150000)
        
        # Deadlines
        cleaned['fall_deadline'] = self._validate_date(result.get('fall_deadline'))
        cleaned['spring_deadline'] = self._validate_date(result.get('spring_deadline'))
        
        return cleaned
    
    def _validate_float(self, value: Any, min_val: float, max_val: float) -> Optional[float]:
        """Validate float value within range."""
        if value is None:
            return None
        try:
            val = float(value)
            if min_val <= val <= max_val:
                return val
            logger.warning(f"Float value {val} out of range [{min_val}, {max_val}]")
            return None
        except (ValueError, TypeError):
            return None
    
    def _validate_int(self, value: Any, min_val: int, max_val: int) -> Optional[int]:
        """Validate integer value within range."""
        if value is None:
            return None
        try:
            val = int(value)
            if min_val <= val <= max_val:
                return val
            logger.warning(f"Int value {val} out of range [{min_val}, {max_val}]")
            return None
        except (ValueError, TypeError):
            return None
    
    def _validate_bool(self, value: Any) -> Optional[bool]:
        """Validate boolean value."""
        if value is None:
            return None
        if isinstance(value, bool):
            return value
        return None
    
    def _validate_date(self, value: Any) -> Optional[str]:
        """Validate date string in YYYY-MM-DD format."""
        if value is None or value == "null":
            return None
        if isinstance(value, str) and len(value) == 10:
            # Basic validation for YYYY-MM-DD format
            try:
                parts = value.split('-')
                if len(parts) == 3 and len(parts[0]) == 4:
                    return value
            except:
                pass
        return None
    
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
            'min_work_experience_years': None,
            'tuition_per_year_usd': None,
            'fall_deadline': None,
            'spring_deadline': None
        }
