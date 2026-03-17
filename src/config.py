"""
Global configuration for Personal Finance App
"""

import os
from pathlib import Path
from typing import Dict, List, Tuple

# ============================================================================
# PATHS
# ============================================================================

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "finance.db"
ACCOUNTS_DIR = DATA_DIR / "accounts"
BACKUPS_DIR = DATA_DIR / "backups"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
ACCOUNTS_DIR.mkdir(exist_ok=True)
BACKUPS_DIR.mkdir(exist_ok=True)

# ============================================================================
# OLLAMA CONFIGURATION
# ============================================================================

OLLAMA_ENDPOINT = "http://localhost:11434"
OLLAMA_API_ENDPOINT = f"{OLLAMA_ENDPOINT}/api/generate"
OLLAMA_TAGS_ENDPOINT = f"{OLLAMA_ENDPOINT}/api/tags"
# Use available model: gemma3:4b (or mistral if preferred)
# To use Mistral: ollama pull mistral
OLLAMA_MODEL = "gemma3:4b"
OLLAMA_TEMPERATURE = 0.3  # Low temp for consistent categorization
OLLAMA_TIMEOUT = 30  # seconds
OLLAMA_RETRY_ATTEMPTS = 3
OLLAMA_RETRY_DELAY = 2  # seconds

# ============================================================================
# CATEGORIZATION & AI SETTINGS
# ============================================================================

# Cache settings for Ollama responses
OLLAMA_CACHE_TTL = 7 * 24 * 60 * 60  # 7 days in seconds
OLLAMA_BATCH_RATE_LIMIT = 200  # ms between transactions when batch processing

# Confidence score thresholds
CONFIDENCE_THRESHOLD_HIGH = 0.85
CONFIDENCE_THRESHOLD_LOW = 0.70
TRANSACTIONS_FLAGGED_FOR_REVIEW = CONFIDENCE_THRESHOLD_LOW

# ============================================================================
# PRE-DEFINED CATEGORIES (Pillar 2: Categorization)
# ============================================================================

PREDEFINED_CATEGORIES = {
    "expense": [
        ("Food & Dining", "🍔"),
        ("Groceries", "🛒"),
        ("Transportation", "🚗"),
        ("Utilities", "💡"),
        ("Healthcare", "🏥"),
        ("Entertainment", "🎬"),
        ("Shopping", "💳"),
        ("Subscriptions", "📱"),
        ("Insurance", "🛡️"),
        ("Other", "📌"),
    ],
    "income": [
        ("Salary", "💰"),
        ("Freelance", "💼"),
        ("Investment Returns", "📈"),
        ("Other Income", "➕"),
    ]
}

# Categories can be extended with user-defined customs (max 5-10)
MAX_CUSTOM_CATEGORIES = 5

# ============================================================================
# STREAMLIT CONFIGURATION
# ============================================================================

STREAMLIT_SERVER_ADDRESS = "localhost"
STREAMLIT_SERVER_PORT = 8501
STREAMLIT_LOGGER_LEVEL = "error"

# ============================================================================
# DATA INGESTION SETTINGS (Pillar 1: Normalization)
# ============================================================================

# PDF extraction
PDF_EXTRACT_TABLE_CHARS = " "
PDF_EXTRACT_LAYOUT = True

# Excel parsing
EXCEL_HEADER_ROW_THRESHOLD = 5  # Max rows to search for headers
EXCEL_DATE_FORMATS = [
    "%m/%d/%Y",
    "%d/%m/%Y",
    "%Y-%m-%d",
    "%d-%m-%Y",
    "%m-%d-%Y",
    "%B %d, %Y",
    "%b %d, %Y",
]

# Amount validation (prevent unrealistic transactions)
MAX_SINGLE_TRANSACTION = 10000000.0  # INR (₹1 crore limit)
MIN_SINGLE_TRANSACTION = -10000000.0  # INR (large refunds in Rupees)

# Date validation
HISTORICAL_DATA_YEARS = 5  # Allow up to 5 years of historical data
FUTURE_DATE_TOLERANCE_DAYS = 30  # Allow future-dated transactions up to 30 days

# Duplicate detection confidence threshold
DUPLICATE_DETECTION_THRESHOLD = 0.95

# ============================================================================
# SECURITY & ENCRYPTION (Pillar 3: Journaling)
# ============================================================================

# Encryption key storage
ENCRYPTION_KEY_FILE = PROJECT_ROOT / ".env_key"  # Should NOT be committed

# Journal entry encryption
ENCRYPT_SENSITIVE_ENTRIES = True

# ============================================================================
# ANALYTICS SETTINGS (Pillar 2B: Visualization)
# ============================================================================

# Budget alert thresholds
BUDGET_ALERT_YELLOW = 0.70  # 70% of budget
BUDGET_ALERT_RED = 0.90     # 90% of budget

# Anomaly detection (spending spikes)
SPENDING_SPIKE_STD_DEVS = 2  # Flag transactions >2 std devs from mean

# Merchant analysis
TOP_MERCHANTS_COUNT = 20
TOP_CATEGORIES_COUNT = 10

# ============================================================================
# DATABASE
# ============================================================================

# SQLAlchemy connection string
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"
DB_ECHO = False  # Set to True for SQL debugging

# ============================================================================
# JOURNALING SETTINGS (Pillar 3)
# ============================================================================

# Journaling context max tokens for AI prompts
MAX_CONTEXT_TOKENS = 500

# Pattern detection period
PATTERN_DETECTION_PERIOD_DAYS = 30

# ============================================================================
# EXPORT & REPORTING SETTINGS
# ============================================================================

# PDF report settings
PDF_MARGIN_TOP = 1.0  # cm
PDF_MARGIN_BOTTOM = 1.0
PDF_PAGE_SIZE = "A4"

# CSV export encoding
CSV_ENCODING = "utf-8-sig"  # UTF-8 with BOM for Excel compatibility

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_category_emoji(category_name: str) -> str:
    """Get emoji for a category."""
    for category_type in ["expense", "income"]:
        for name, emoji in PREDEFINED_CATEGORIES[category_type]:
            if name == category_name:
                return emoji
    return "📌"  # Default emoji


def get_all_predefined_category_names() -> List[str]:
    """Get list of all pre-defined category names."""
    names = []
    for category_type in ["expense", "income"]:
        for name, _ in PREDEFINED_CATEGORIES[category_type]:
            names.append(name)
    return names


def get_categories_by_type(category_type: str) -> List[str]:
    """Get category names filtered by type (expense/income)."""
    return [name for name, _ in PREDEFINED_CATEGORIES.get(category_type, [])]


# ============================================================================
# VALIDATION & STARTUP CHECKS
# ============================================================================

def validate_config() -> Dict[str, bool]:
    """Validate that configuration is correct."""
    checks = {
        "database_path_exists": DATA_DIR.exists(),
        "accounts_dir_exists": ACCOUNTS_DIR.exists(),
        "backups_dir_exists": BACKUPS_DIR.exists(),
    }
    return checks


if __name__ == "__main__":
    print("Personal Finance App - Configuration")
    print(f"Database: {DATABASE_PATH}")
    print(f"Ollama Endpoint: {OLLAMA_ENDPOINT} (model: {OLLAMA_MODEL})")
    print(f"Streamlit: {STREAMLIT_SERVER_ADDRESS}:{STREAMLIT_SERVER_PORT}")
    print(f"Pre-defined Categories: {len(get_all_predefined_category_names())}")
    
    checks = validate_config()
    print("\nConfiguration Checks:")
    for check, passed in checks.items():
        status = "✓" if passed else "✗"
        print(f"  {status} {check}")
