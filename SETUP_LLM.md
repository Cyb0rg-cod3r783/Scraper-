# LLM-Based Parsing Setup Instructions

## Step 1: Get OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Sign in or create an account
3. Click "Create new secret key"
4. Copy the API key (starts with `sk-...`)

## Step 2: Add API Key to Config

Open `config.py` and replace the placeholder with your actual API key:

```python
# OpenAI API Configuration
OPENAI_API_KEY = "sk-your-actual-api-key-here"  # Replace this!
```

## Step 3: Install OpenAI Package

```bash
pip install openai==1.12.0
```

Or install all dependencies:
```bash
pip install -r requirements.txt
```

## Step 4: Run the Scraper

```bash
python main.py
```

## Cost Estimation

- **Model**: gpt-4o-mini (most cost-effective)
- **Cost per university**: ~$0.01-0.02
- **Total for 50 universities**: ~$0.50-1.00

The gpt-4o-mini model is:
- 15x cheaper than GPT-4
- Still highly accurate for structured data extraction
- Fast response times

## Expected Improvements

With LLM parsing, you should see:

| Field | Before (Regex) | After (LLM) |
|-------|---------------|-------------|
| GPA | 10% | 70-85% |
| GRE Required | 50% | 80-90% |
| GRE Scores | 5% | 60-75% |
| TOEFL | 9% | 70-85% |
| IELTS | 10% | 70-85% |
| Tuition | 5% | 40-60% |
| Deadlines | 0% | 30-50% |

## Troubleshooting

### Error: "Invalid API key"
- Make sure you copied the full API key (starts with `sk-`)
- Check for extra spaces or quotes
- Verify the key is active at https://platform.openai.com/api-keys

### Error: "Rate limit exceeded"
- Add delays between requests (already handled in code)
- Check your OpenAI usage limits
- Consider upgrading your OpenAI plan

### Error: "Insufficient quota"
- Add credits to your OpenAI account
- Go to https://platform.openai.com/account/billing

## Alternative: Use Different LLM

If you prefer a different LLM provider, you can modify `scraper/llm_parser.py`:

### For Anthropic Claude:
```python
from anthropic import Anthropic
client = Anthropic(api_key="your-anthropic-key")
```

### For Google Gemini:
```python
import google.generativeai as genai
genai.configure(api_key="your-google-key")
```

## Testing LLM Parser

Test with a single university first:

```python
python test_llm_parser.py
```

This will test the LLM parser on one university before running the full scraper.
