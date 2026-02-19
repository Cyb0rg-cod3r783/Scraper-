"""Test Ollama availability and models."""
import requests
import json

def test_ollama():
    """Check if Ollama is running and list available models."""
    try:
        print("=" * 60)
        print("TESTING OLLAMA")
        print("=" * 60)
        print()
        
        # Check if Ollama is running
        print("1. Checking if Ollama is running...")
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        
        if response.status_code == 200:
            print("✓ Ollama is running!")
            print()
            
            # List available models
            data = response.json()
            models = data.get('models', [])
            
            if models:
                print(f"2. Available models ({len(models)}):")
                for model in models:
                    name = model.get('name', 'unknown')
                    size = model.get('size', 0) / (1024**3)  # Convert to GB
                    print(f"   - {name} ({size:.1f} GB)")
                print()
                
                # Check for recommended models
                model_names = [m['name'] for m in models]
                recommended = ['llama3.1', 'llama3.2', 'mistral', 'gemma2', 'qwen2.5']
                
                print("3. Recommended models for this task:")
                for rec in recommended:
                    if any(rec in m for m in model_names):
                        matching = [m for m in model_names if rec in m][0]
                        print(f"   ✓ {matching} (available)")
                    else:
                        print(f"   ✗ {rec} (not installed)")
                print()
                
                # Test a simple generation
                print("4. Testing generation with first available model...")
                test_model = models[0]['name']
                
                test_response = requests.post(
                    "http://localhost:11434/api/generate",
                    json={
                        "model": test_model,
                        "prompt": "Say 'Hello!' in JSON format: {\"message\": \"...\"}",
                        "stream": False,
                        "format": "json"
                    },
                    timeout=30
                )
                
                if test_response.status_code == 200:
                    result = test_response.json()
                    output = result.get('response', '')
                    print(f"✓ Generation test successful!")
                    print(f"   Model: {test_model}")
                    print(f"   Output: {output[:100]}...")
                    print()
                    print("=" * 60)
                    print("✓ OLLAMA IS READY TO USE!")
                    print("=" * 60)
                    print()
                    print("You can now run: python main.py")
                    print("The scraper will use Ollama (FREE) for parsing.")
                    return True
                else:
                    print(f"✗ Generation test failed: {test_response.status_code}")
                    return False
            else:
                print("✗ No models installed!")
                print()
                print("To install a model, run:")
                print("   ollama pull llama3.1")
                print("   or")
                print("   ollama pull mistral")
                return False
        else:
            print(f"✗ Ollama returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to Ollama!")
        print()
        print("Make sure Ollama is running:")
        print("   1. Open Ollama app")
        print("   2. Or run: ollama serve")
        print()
        print("If Ollama is not installed:")
        print("   Download from: https://ollama.com/download")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_ollama()
    exit(0 if success else 1)
