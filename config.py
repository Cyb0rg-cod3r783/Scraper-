"""
Configuration settings for the Admission Scraper System.
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Database Configuration
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/admission_database")

# Playwright Configuration
PLAYWRIGHT_HEADLESS = True
PLAYWRIGHT_TIMEOUT = 30000  # milliseconds

# Fetcher Configuration
REQUEST_TIMEOUT = 10  # seconds
MIN_CONTENT_LENGTH = 5000  # bytes - threshold for Playwright fallback
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# Logging Configuration
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Seed Data Configuration
SEED_CSV_PATH = "seed/universities.csv"

# OpenAI API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # Loaded from .env file
OPENAI_MODEL = "gpt-4o-mini"  # Using gpt-4o-mini for cost efficiency (cheaper than gpt-4)
OPENAI_TEMPERATURE = 0  # Deterministic output for structured data

# Anthropic API Configuration (for future use)
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")  # Loaded from .env file
ANTHROPIC_MODEL = "claude-3-haiku-20240307"  # Cost-efficient Claude model

# Ollama Configuration (local LLM - FREE!)
OLLAMA_ENABLED = os.getenv("OLLAMA_ENABLED", "true").lower() == "true"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")  # or "mistral", "gemma2", etc.
