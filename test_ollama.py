"""Test Ollama connectivity"""
import requests
from src.config import OLLAMA_TAGS_ENDPOINT

try:
    response = requests.get(OLLAMA_TAGS_ENDPOINT, timeout=5)
    models = response.json().get('models', [])
    
    print("✓ Ollama is running")
    print("\nAvailable Ollama Models:")
    
    if models:
        for model in models:
            print(f"  ✓ {model['name']}")
    else:
        print("  ⚠ No models found")
        print("  Install Mistral: ollama pull mistral")
        
except requests.exceptions.ConnectionError:
    print("⚠ Ollama is not running")
    print("  Start Ollama: ollama serve")
except Exception as e:
    print(f"⚠ Error: {e}")
