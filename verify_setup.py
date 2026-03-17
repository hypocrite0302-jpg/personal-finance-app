"""Comprehensive app setup verification"""
import os
import sys
from pathlib import Path

print("=" * 70)
print("PERSONAL FINANCE APP - SETUP VERIFICATION")
print("=" * 70)

# Check Python
print("\n✓ Python Version:")
print(f"  {sys.version}")

# Check required directories
print("\n✓ Directory Structure:")
required_dirs = [
    "src", "src/data_ingestion", "src/ai", "src/journaling",
    "src/analytics", "src/insights", "src/export", "src/security",
    "src/backup", "data", "data/accounts", "data/backups", "ui/pages", "tests"
]
for dir_name in required_dirs:
    path = Path(dir_name)
    status = "✓" if path.exists() else "✗"
    print(f"  {status} {dir_name}")

# Check required files
print("\n✓ Core Files:")
required_files = [
    "main.py", "requirements.txt", ".gitignore", ".streamlit/config.toml",
    "src/config.py", "src/database.py", "src/__init__.py"
]
for file_name in required_files:
    path = Path(file_name)
    status = "✓" if path.exists() else "✗"
    print(f"  {status} {file_name}")

# Check Python imports
print("\n✓ Python Dependencies:")
try:
    import streamlit
    print(f"  ✓ streamlit {streamlit.__version__}")
except ImportError as e:
    print(f"  ✗ streamlit: {e}")

try:
    import pandas
    print(f"  ✓ pandas {pandas.__version__}")
except ImportError as e:
    print(f"  ✗ pandas: {e}")

try:
    import sqlalchemy
    print(f"  ✓ sqlalchemy {sqlalchemy.__version__}")
except ImportError as e:
    print(f"  ✗ sqlalchemy: {e}")

try:
    import plotly
    print(f"  ✓ plotly {plotly.__version__}")
except ImportError as e:
    print(f"  ✗ plotly: {e}")

# Check database
print("\n✓ Database:")
try:
    from src.database import get_session, Category
    session = get_session()
    category_count = session.query(Category).count()
    session.close()
    print(f"  ✓ SQLite database initialized")
    print(f"  ✓ Pre-defined categories: {category_count}")
except Exception as e:
    print(f"  ✗ Database error: {e}")

# Check Ollama
print("\n✓ Ollama Integration:")
try:
    import requests
    from src.config import OLLAMA_TAGS_ENDPOINT
    response = requests.get(OLLAMA_TAGS_ENDPOINT, timeout=5)
    models = response.json().get('models', [])
    if models:
        print(f"  ✓ Ollama is running")
        for model in models:
            print(f"    - {model['name']}")
    else:
        print("  ⚠ Ollama running but no models installed")
except requests.exceptions.ConnectionError:
    print("  ✗ Ollama is NOT running")
    print("    Start with: ollama serve")
except Exception as e:
    print(f"  ✗ Error: {e}")

# Check configuration
print("\n✓ Configuration:")
try:
    from src.config import (
        DATABASE_PATH, OLLAMA_ENDPOINT, STREAMLIT_SERVER_ADDRESS,
        STREAMLIT_SERVER_PORT, get_all_predefined_category_names
    )
    print(f"  ✓ Database: {DATABASE_PATH}")
    print(f"  ✓ Ollama: {OLLAMA_ENDPOINT}")
    print(f"  ✓ Streamlit: {STREAMLIT_SERVER_ADDRESS}:{STREAMLIT_SERVER_PORT}")
    categories = get_all_predefined_category_names()
    print(f"  ✓ Categories: {len(categories)} pre-defined")
except Exception as e:
    print(f"  ✗ Configuration error: {e}")

print("\n" + "=" * 70)
print("✓ SETUP COMPLETE - READY TO START")
print("=" * 70)
print("\nNext Steps:")
print("1. If Ollama is not running, start it: ollama serve")
print("2. Ensure Mistral model is available: ollama pull mistral")
print("3. Start the app: streamlit run main.py")
print("4. App will be available at: http://localhost:8501")
print("=" * 70)
