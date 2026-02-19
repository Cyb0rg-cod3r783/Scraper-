"""Quick API test."""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

try:
    print("Testing OpenAI API key...")
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": "Say 'API works!'"}],
        max_tokens=10
    )
    
    print(f"✓ OpenAI API works! Response: {response.choices[0].message.content}")
    exit(0)
except Exception as e:
    print(f"✗ OpenAI API failed: {e}")
    exit(1)
