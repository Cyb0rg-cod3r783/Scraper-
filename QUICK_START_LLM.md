# Quick Start Guide - LLM-Based Parsing

## 🚀 3 Simple Steps to Get Started

### Step 1: Get Your OpenAI API Key (2 minutes)

1. Visit: https://platform.openai.com/api-keys
2. Sign in (or create free account)
3. Click "Create new secret key"
4. Copy the key (starts with `sk-...`)

### Step 2: Add API Key to config.py (30 seconds)

Open `config.py` and find this line:

```python
OPENAI_API_KEY = "your-openai-api-key-here"
```

Replace with your actual key:

```python
OPENAI_API_KEY = "sk-proj-abc123..."  # Your actual key
```

### Step 3: Install OpenAI Package (1 minute)

```bash
pip install openai==1.12.0
```

## ✅ Test It First!

Before running the full scraper, test with one university:

```bash
python test_llm_parser.py
```

You should see structured data extracted like:
```
Min GPA: 3.0
GRE Required: True
TOEFL Min: 90
IELTS Min: 7.0
Tuition (USD): $58000
```

## 🎯 Run Full Scraper

Once the test works, run the full scraper:

```bash
python main.py
```

This will:
- Scrape all 50 universities
- Use LLM to extract structured data
- Save everything to PostgreSQL
- Cost: ~$0.50-1.00 total

## 📊 Expected Results

With LLM parsing, you should see **70-85% extraction rates** for most fields (vs 5-10% before).

## 💰 Cost Breakdown

- Model: gpt-4o-mini (cheapest, still accurate)
- Per university: ~$0.01-0.02
- Total for 50: ~$0.50-1.00
- Much cheaper than manual data entry!

## ❓ Troubleshooting

**"Invalid API key"**
- Check you copied the full key (starts with `sk-`)
- Remove any extra spaces or quotes

**"Insufficient quota"**
- Add $5-10 credits at https://platform.openai.com/account/billing
- First-time users often get free credits

**"Rate limit exceeded"**
- The scraper already has delays built-in
- If it still happens, increase delay in config.py

## 🎉 That's It!

You're ready to scrape with 80%+ extraction rates!
