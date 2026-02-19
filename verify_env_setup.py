"""
Verify that .env file is set up correctly.
"""
import os
from dotenv import load_dotenv

print("=" * 60)
print("ENVIRONMENT VARIABLES VERIFICATION")
print("=" * 60)
print()

# Load .env file
load_dotenv()

# Check if .env file exists
if os.path.exists('.env'):
    print("✓ .env file exists")
else:
    print("✗ .env file NOT found!")
    print("  Create .env file from .env.example")
    exit(1)

print()

# Check each required variable
required_vars = {
    'OPENAI_API_KEY': 'OpenAI API Key',
    'ANTHROPIC_API_KEY': 'Anthropic API Key',
    'DATABASE_URL': 'Database URL'
}

all_good = True

for var_name, description in required_vars.items():
    value = os.getenv(var_name)
    
    if value and value != f"your-{var_name.lower().replace('_', '-')}-here":
        # Mask the key for security
        if 'KEY' in var_name:
            masked = value[:10] + "..." + value[-4:] if len(value) > 14 else "***"
            print(f"✓ {description}: {masked}")
        else:
            print(f"✓ {description}: Set")
    else:
        print(f"✗ {description}: NOT SET or using placeholder")
        all_good = False

print()
print("=" * 60)

if all_good:
    print("✓ All environment variables are configured!")
    print()
    print("You can now run:")
    print("  python test_llm_parser.py")
    print("  python main.py")
else:
    print("✗ Some environment variables are missing!")
    print()
    print("Please update your .env file with actual values.")
    print("See .env.example for the required format.")

print("=" * 60)
